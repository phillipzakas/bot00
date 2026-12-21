# bot00 relay client — the Pico dials OUT to the relay as a WebSocket client.
# Runs as main.py on boot (battery, untethered) OR via `mpremote run`.
# Speaks BOTH body lanes over the relay, reusing the motor driver + act_engine
# (so gestures glide exactly like the LAN firmware).
#
# ===== CANONICAL WIRE PROTOCOL (keep identical to relay-transport.js) =====
#   phone -> chip:
#     {"t":"attach","id","code"}                      handshake (sent by the app/tester)
#     {"t":"pose","lr":"L,R"}                          WALK lane: latest-wins ~30Hz, L,R int deg 0..180
#     {"t":"act","rid","steps":[{l,r,ms}],"mode"}      GESTURE lane: keyframes; mode "replace"|"append"
#     {"t":"routine","rid","name"}                     canned gesture (e.g. "wiggle")
#     {"t":"stop","rid"}                               halt gesture + limp (the arm too, when there is one)
#     {"t":"arm",...}                                  ARM lane (1026): only on a robot carrying arm_body.py,
#                                                      which documents it; every other robot ignores it
#   chip -> phone:
#     {"t":"hello","id","boot","caps"}                 chip handshake to the relay (boot = reset cause,
#                                                      uptime, build; caps ["hb"] = I send heartbeats)
#     '{"t":"hb"}' every HB_MS, exactly this text       the relay's edge answers '{"t":"hb_ack"}' itself
#     {"t":"ack","rid","ok","queued_ms"}               reply to act/routine/stop
#     {"t":"status","awake"}                           emitted by the RELAY (chip presence), not the chip
#   (a pose carrying "seq"/"ts" gets a {"t":"ack","seq","ts"} echo — latency tools only.)
#
# ===== LINK SELF-HEAL =====
# Field failure: a servo-current brownout can kill the WiFi/relay link while the Pico
# keeps running — LED lit, robot deaf, only a power cycle brought it back. The link now
# heals itself, in escalating layers:
#   1. every socket op carries a timeout — no connect/read/write can block forever
#   2. link heartbeat: once the socket goes quiet the chip PINGs the relay (Cloudflare's
#      edge pongs back on its own; the traffic also keeps home-router NAT entries alive);
#      nothing received for LINK_DEAD_MS -> tear down and re-dial
#   3. wifi watch: WLAN drop -> reassociate + re-dial, exponential backoff between tries
#   4. escalation: every WIFI_RESET_EVERY straight failures power-cycle the radio
#      (active False/True); after HARD_RESET_AFTER failures, machine.reset() = an
#      automatic power cycle (boot skips the calibration stretch on self-heal resets)
#   5. a hardware watchdog — armed at the FIRST relay connect, unarmed before that so a
#      no-wifi boot idles calmly — reboots the chip if the firmware itself ever freezes
# The walk dead-man below is a FEATURE (limp on pose silence) and is separate from this.
#
# ===== bot00 DIRECT LINK (secrets.py: DIRECT = True) =====
# No server in the body link: the chip LISTENS on port 443 of your own Wi-Fi and the phone app dials
# it straight, at wss://<pairing code>.local/d/<pairing code>. The page the phone runs is https (it
# must be, for the microphone), and a browser lets an https page open only a SECURE socket to a
# certificate the phone trusts, so the chip carries a certificate (direct_cert.der, direct_key.der)
# signed by your own authority, whose profile is installed on the phone once. firmware/install-chip.sh
# makes all of that. The frames are the same ones as above. What the relay used to say, the chip
# says itself: {"t":"status","awake":1,"boot"} when the phone connects or attaches, and
# {"t":"alive","quiet_ms":0} every HB_MS. One phone at a time: when a second connection arrives the
# chip pings the first, and the newcomer takes over only if no answer comes. Only a page from your own site may connect (the Origin header), so no other website
# open on a phone in the house can move the legs; other DEVICES on your Wi-Fi are not kept out.
# Without DIRECT, or if the certificate will not load, everything below is the relay client as before.
import network, socket, ssl, os, json, time, binascii, select, machine, hashlib
import PicoRobotics
from act_engine import ActEngine
try:
    from wheel_drive import WheelDrive
except ImportError:                                     # an older install without the file: legs only
    WheelDrive = None

# bot00: the relay is your own server (server/server.mjs). secrets.py may set RELAY_HOST and
# must set RELAY_KEY (the same value as RELAY_KEY in the server's .env).
try:
    import secrets as _sec
except ImportError:
    _sec = None
HOST = getattr(_sec, "RELAY_HOST", None) or "bot.container23.com"
RELAY_KEY = getattr(_sec, "RELAY_KEY", "") or ""
DIRECT = bool(getattr(_sec, "DIRECT", False))
# ===== bot00 WHEELS (secrets.py: WHEELS = True) =====
# A body on four continuous-rotation servos, one per wheel, in place of the two legs. The wire does
# not change: the app (opened with ?wheels=1) sends the same pose / act / stop frames, but the two
# numbers are now SPEEDS (90 = stopped). wheel_drive.py turns them into ramped servo signals, switches
# the signal off at a stop so nothing creeps, and cuts the wheels if this program stops ticking.
# Sockets on the Waveshare board: 0 = left front, 1 = right front, 2 = left rear, 3 = right rear.
# If "forward" rolls backward, set WHEELS_INVERT = True.
WHEELS = bool(getattr(_sec, "WHEELS", False))
WHEELS_INVERT = bool(getattr(_sec, "WHEELS_INVERT", False))
WHEEL_L = tuple(getattr(_sec, "WHEEL_PORTS_L", (1, 5)))  # driver ports: front, rear
WHEEL_R = tuple(getattr(_sec, "WHEEL_PORTS_R", (3, 6)))
WHEEL_REAR_PINS = getattr(_sec, "WHEEL_REAR_PINS", {5: 2, 6: 3})   # direct-wire boards: port -> GPIO
if WHEELS and WheelDrive is None:
    print("WHEELS off: wheel_drive.py is not on the chip")
    WHEELS = False
DIRECT_ORIGIN = getattr(_sec, "DIRECT_ORIGIN", None) or ("https://" + HOST)   # the one website allowed to connect
DIRECT_CERT, DIRECT_KEY = "direct_cert.der", "direct_key.der"
DIRECT_PORT = 443
_tls = None
if DIRECT:
    try:
        with open(DIRECT_CERT, "rb") as _f:
            _c = _f.read()
        with open(DIRECT_KEY, "rb") as _f:
            _k = _f.read()
        _tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        _tls.load_cert_chain(_c, _k)
        del _c, _k
    except Exception as e:
        print("DIRECT off: the certificate did not load (%r); using the relay" % (e,))
        DIRECT = False; _tls = None
if not RELAY_KEY and not DIRECT:
    print("WARNING: no RELAY_KEY in secrets.py; the relay will refuse this robot")
# Each board self-assigns a stable, unique pairing code from its hardware id, so two
# robots never collide on the relay. To pin a custom code, set DEVID = "yourcode" instead.
DEVID = "gb-" + binascii.hexlify(machine.unique_id()).decode()[-6:]
PATH = "/d/" + DEVID + "?k=" + "".join(c if (c.isalpha() or c.isdigit() or c in "-_.~") else "%%%02X" % ord(c) for c in RELAY_KEY)

print("\n========================================")
print("  PAIRING CODE:  " + DEVID)
print("  Enter this code in the bot00 app.")
if DIRECT:
    print("  DIRECT LINK: https://%s.local" % DEVID)
print("========================================\n")

try:
    board = PicoRobotics.KitronikPicoRobotics()
except Exception:
    board = None
    print("motor driver unavailable; motion disabled")  # recovery must still be reachable
L_PORT, R_PORT = 1, 3
DEADMAN_MS = 300 if WHEELS else 500   # legs: limp if no pose arrives for this long. Wheels: stop sooner,
                                      # since a stale speed is a runaway (the app sends one every 100 ms)
if WHEELS and board is not None and hasattr(board, "add_port"):
    for _port, _gp in WHEEL_REAR_PINS.items():          # direct-wire boards only claim GP0 and GP1 by default
        board.add_port(_port, _gp)
POLL_MS = 20              # main-loop cadence: ticks the act engine ~50Hz and polls for frames

NET_TIMEOUT_S = 6         # bound on every socket op; must stay well under WDT_MS
PING_MS = 10000           # heartbeat cadence once the link has been quiet this long
# 0923 RELAY GHOST: a robot that lost power kept "connected" on the relay for 14-17 minutes, because
# nothing tells a relay that a socket died without a close. The hello now promises a heartbeat and
# says why this boot happened; the relay drops a chip that goes 45 s without one (relay/worker.js).
HB_MS = 15000
HB = '{"t":"hb"}'         # byte-exact: the relay's edge auto-answers only this exact text
FW_TAG = "travel-1026"
LINK_DEAD_MS = 25000      # quiet this long (= 2 unanswered pings) -> wedged, re-dial
WIFI_RESET_EVERY = 3      # straight failures between radio power-cycles
HARD_RESET_AFTER = 10     # straight failures before machine.reset() (~3-5 min of trying)
WDT_MS = 8000             # hardware watchdog period (rp2 hardware caps near 8.3s)
# 0923 HANG A/B. The radio's default power-saving can let an idle link miss frames while it still
# reports itself associated. Build A leaves the radio at its DEFAULT (what shipped before this);
# build B sets this False and turns power-saving off. It is the only line the two builds differ
# by, so a change in hangs between them can be put on this and nothing else. 1021: ships False
# (Brit's robot over USB: power save stalled 2 of 4 connects ~3 s on a lost SYN; off, 22-81 ms).
WIFI_POWERSAVE = False

if DIRECT:
    try:
        network.hostname(DEVID)   # before the radio starts: the name it answers to on your Wi-Fi, <code>.local
    except Exception as e:
        print("hostname err:", e)
wlan = network.WLAN(network.STA_IF)

try:
    _RESET_CAUSE = machine.reset_cause()
except Exception:
    _RESET_CAUSE = -1
# Counted since boot and reported in wifi_status. up_ms going DOWN between two replies means the
# chip rebooted; these tell a watcher what happened in between without a USB cable.
_link = {"joins": 0, "wifi_drops": 0, "link_dead": 0, "redials": 0}

def radio_pm():
    # Config does not survive the radio powering off, so this runs after EVERY start and every
    # join. Every relay session is preceded by ensure_wifi(), which calls it, so no session can
    # open with the setting unapplied. Build A (WIFI_POWERSAVE True) changes nothing at all.
    if WIFI_POWERSAVE:
        return
    try:
        wlan.config(pm=network.WLAN.PM_NONE)
    except Exception as e:
        print("pm config err:", e)

_wdt = None               # armed once in serve(); machine.WDT can NEVER be disarmed after
                          # that, so every path below must keep the feed()s flowing

def feed():
    if _wdt:
        _wdt.feed()

def sleep_fed(ms):        # sleep that keeps the hardware watchdog fed
    while ms > 0:
        feed(); time.sleep_ms(min(ms, 200)); ms -= 200

def _wifi_list():
    # 0830 MULTI-NETWORK (Brit, from the cafe where his robot sat wifi-homesick):
    # secrets.py may now carry  WIFI_NETWORKS = [("home-ssid","pw"), ("hotspot","pw"), ...]
    # Old single-network files (every flashed robot + the build-page writer) keep working:
    # WIFI_SSID + WIFI_PASSWORD/WIFI_PASS becomes a one-entry list. Order = preference.
    try:
        import secrets
    except Exception as e:
        print("wifi err", e); return []
    nets = []
    for pair in getattr(secrets, 'WIFI_NETWORKS', []) or []:
        try:
            nets.append((str(pair[0]), str(pair[1])))
        except Exception:
            pass
    _ss = getattr(secrets, 'WIFI_SSID', None)
    if _ss:
        _pw = getattr(secrets, 'WIFI_PASSWORD', None) or getattr(secrets, 'WIFI_PASS', '')
        if not any(n[0] == _ss for n in nets):
            nets.append((str(_ss), str(_pw)))
    return nets

def _visible_ssids():
    # one scan, watchdog-fed; returns {ssid: rssi}. A failed scan returns None (1022: so "could
    # not look" never reads as "nothing saved in sight") and ensure_wifi just tries the list in
    # order — scan is an optimization, never a gate.
    seen = {}
    try:
        feed()
        for ap in wlan.scan():
            try:
                name = ap[0].decode() if isinstance(ap[0], bytes) else str(ap[0])
                if name and (name not in seen or ap[3] > seen[name]):
                    seen[name] = ap[3]
            except Exception:
                pass
        feed()
    except Exception as e:
        print("scan err", e)
        return None
    return seen

def ensure_wifi(timeout_ms=None, scan_allowed=True, preferred=None, only=None):
    started = time.ticks_ms()
    wlan.active(True)
    radio_pm()
    if not wlan.isconnected():
        nets = _wifi_list()
        if nets:
            # CYW43 scan can block 10s, exceeding the armed 8s watchdog. Optional
            # scan only before arming; setup always permits exact manual SSIDs.
            vis = (_visible_ssids() if scan_allowed and _wdt is None else None) or {}
            # visible networks first (strongest first), invisible ones after (hidden SSIDs still get a shot)
            order = sorted([n for n in nets if n[0] in vis], key=lambda n: -vis[n[0]])                   + [n for n in nets if n[0] not in vis]
            if preferred is not None:
                order = [n for n in order if n[0] == preferred] + [n for n in order if n[0] != preferred]
            if only:                                    # 1022 home grace: knock only on saved names in sight
                order = [n for n in order if n[0] in only] or order
            for index, (ssid, pw) in enumerate(order):
                if timeout_ms is not None and time.ticks_diff(time.ticks_ms(), started) >= timeout_ms:
                    break
                attempt_started = time.ticks_ms()
                budget = 15000 if timeout_ms is None else min(15000, max(100,
                    (timeout_ms - time.ticks_diff(attempt_started, started)) // (len(order) - index)))
                try:
                    wlan.connect(ssid, pw)
                except Exception as e:
                    print("wifi err", e); continue
                for _ in range(150):                    # up to ~15s each (cold-boot radio is slow)
                    if timeout_ms is not None and time.ticks_diff(time.ticks_ms(), started) >= timeout_ms:
                        break
                    if time.ticks_diff(time.ticks_ms(), attempt_started) >= budget:
                        break
                    if wlan.isconnected():
                        break
                    feed(); time.sleep_ms(100)
                if wlan.isconnected():
                    print("wifi: joined", ssid)
                    _link["joins"] += 1
                    radio_pm()
                    break
                try:
                    wlan.disconnect()                   # clean slate before the next candidate
                except Exception:
                    pass
    ok = wlan.isconnected()
    # distinct one-line tokens the build-page flasher scans for, so "flashed OK" never masks "Wi-Fi didn't join"
    if ok:
        print("WIFI_OK", wlan.ifconfig()[0])
    else:
        print("WIFI_FAIL")
    print("wifi:", ok, wlan.ifconfig()[0] if ok else "-")
    return ok

def wifi_reset():
    # power the radio down and back up — recovers a brownout-wedged CYW43 that still
    # CLAIMS to be associated (or won't reassociate) without a full chip reset
    print("wifi: bouncing the radio")
    try:
        wlan.disconnect()
    except Exception:
        pass
    try:
        wlan.active(False)
    except Exception:
        pass
    sleep_fed(1000)
    wlan.active(True)
    radio_pm()

def ws_open():
    feed()
    ai = socket.getaddrinfo(HOST, 443)[0][-1]
    raw = socket.socket()
    raw.settimeout(NET_TIMEOUT_S)   # lwIP timeout rides under the SSL layer too: every later
    feed()                          # read/write errors out instead of blocking forever
    try:
        raw.connect(ai)
        feed()
        s = ssl.wrap_socket(raw, server_hostname=HOST)  # SNI: Caddy picks the certificate by it
    except Exception:
        raw.close()
        raise
    # keep `raw` so it can be closed; serve() polls the TLS object itself (see serve)
    key = binascii.b2a_base64(os.urandom(16)).strip().decode()
    req = ("GET %s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
           "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n") % (PATH, HOST, key)
    s.write(req.encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        feed()
        c = s.read(1)
        if not c:
            break
        resp += c
    ok = b" 101 " in resp
    print("handshake:", "OK" if ok else "FAIL", resp.split(b"\r\n")[0])
    if not ok:
        for x in (s, raw):
            try:
                x.close()
            except Exception:
                pass
        return (None, None)
    return (s, raw)

def send_text(s, txt):
    p = txt.encode()
    n = len(p)
    if DIRECT:                          # the chip is the SERVER here: its frames go out unmasked (a browser
        s.write((bytes([0x81, n]) if n < 126 else bytes([0x81, 126, (n >> 8) & 0xFF, n & 0xFF])) + p)   # drops a masked one)
        return
    mask = os.urandom(4)
    if n < 126:
        hdr = bytes([0x81, 0x80 | n])
    else:
        hdr = bytes([0x81, 0x80 | 126, (n >> 8) & 0xFF, n & 0xFF])
    mp = bytearray(n)
    for i in range(n):
        mp[i] = p[i] ^ mask[i & 3]
    s.write(hdr + mask + bytes(mp))

def send_ctl(s, op):                    # an empty ping (0x9) or pong (0xA)
    s.write(bytes([0x80 | op, 0x00]) if DIRECT else bytes([0x80 | op, 0x80]) + os.urandom(4))

def recvn(s, n):
    b = b""
    while len(b) < n:
        feed()
        c = s.read(n - len(b))
        if not c:
            return None
        b += c
    return b

def _frame_after(s, b0):                # read the rest of a frame given its already-read first byte (blocking)
    b1 = recvn(s, 1)
    if not b1:
        return (None, None)
    op = b0[0] & 0x0F
    ln = b1[0] & 0x7F
    if ln == 126:
        e = recvn(s, 2); ln = (e[0] << 8) | e[1]
    elif ln == 127:
        e = recvn(s, 8); ln = 0
        for b in e:
            ln = (ln << 8) | b
    masked = b1[0] & 0x80
    mask = recvn(s, 4) if masked else None
    pl = recvn(s, ln) if ln else b""
    if masked and pl:
        pl = bytes(pl[i] ^ mask[i & 3] for i in range(ln))
    return (op, pl)

# ---- motor lanes ----
drive = None                            # WHEELS: every lane below hands its numbers to this
if WHEELS:
    def _side_write(side, deg):
        if board is None:
            return
        for p in (WHEEL_R if side else WHEEL_L):
            board.servoWrite(p, deg)
    def _side_release(side):
        if board is None:
            return
        for p in (WHEEL_R if side else WHEEL_L):
            board.release(p)
    drive = WheelDrive(_side_write, _side_release, time.ticks_ms, time.ticks_diff, invert=WHEELS_INVERT)
    try:                                # the cut: a timer outside the main loop, so a stalled read cannot leave
        _wheel_timer = machine.Timer(-1)                # the wheels turning (never Timer(0): it stops a Pico booting)
        _wheel_timer.init(period=100, mode=machine.Timer.PERIODIC, callback=lambda _t: drive.watchdog())
    except Exception as e:
        print("wheels: no cut timer (%r); only the main loop stops the wheels" % (e,))

def apply_pose(l, r):                   # WALK lane: direct latest-wins write
    if drive is not None:
        drive.set(l, r); return
    if board is None:
        return
    board.servoWrite(L_PORT, int(max(0, min(180, l))))
    board.servoWrite(R_PORT, int(max(0, min(180, r))))

def _act_write(l, r):                   # GESTURE lane: act_engine's hands
    if drive is not None:
        drive.set(l, r); return
    if board is None:
        return
    board.servoWrite(L_PORT, l); board.servoWrite(R_PORT, r)
def _act_release():
    if drive is not None:
        drive.stop(); return            # wheels: "limp" means come to rest
    if board is None:
        return
    board.release(L_PORT); board.release(R_PORT)
eng = ActEngine(_act_write, _act_release, time.ticks_ms, time.ticks_diff)
ROUTINES = {"wiggle": [{"l": 60, "r": 120, "ms": 400}, {"l": 120, "r": 60, "ms": 400},
                       {"l": 60, "r": 120, "ms": 400}, {"l": 120, "r": 60, "ms": 400},
                       {"l": 90, "r": 90, "ms": 300}]}
if WHEELS:                              # the leg wiggle would roll forward and back; on wheels it turns on the spot
    ROUTINES = {"wiggle": [{"l": 75, "r": 75, "ms": 300}, {"l": 105, "r": 105, "ms": 300},
                           {"l": 75, "r": 75, "ms": 300}, {"l": 105, "r": 105, "ms": 300},
                           {"l": 90, "r": 90, "ms": 300}]}

# 1026 ARM (optional). A robot carrying arm_body.py + arm_config.py (copied by hand; the USB installer never
# writes them) drives a servo arm on its own sockets, default 2-5. Every other robot gets ImportError here, arm
# stays None, and nothing below touches a socket past the legs: every use of it is under `if arm is not None`.
arm = None
try:
    import arm_body
    arm = arm_body.for_firmware(board, time.ticks_ms, time.ticks_diff)
except ImportError:
    pass
except Exception as e:
    print("arm off:", e)                                # a broken arm file never takes the legs or Wi-Fi down

def _handle(s, pl):
    """Dispatch one text frame. Returns the lane kind so serve() can manage the dead-man."""
    try:
        m = json.loads(pl)
    except Exception:
        return None
    t = m.get("t")
    if t == "attach":
        if DIRECT:
            send_text(s, status_msg())                  # what the relay answers an attach with
        return None
    if t == "wifi_status":
        rid = m.get("rid")
        if not isinstance(rid, int) or isinstance(rid, bool) or not 0 <= rid <= 2147483647:
            return None
        result = None
        try:
            from wifi_store import Store
            result = Store().result(wlan)
        except Exception:
            pass
        try:
            rssi = wlan.status("rssi")
        except Exception:
            rssi = None
        link = {"up_ms": time.ticks_ms(), "reset": _RESET_CAUSE, "pm": "default" if WIFI_POWERSAVE else "off", "rssi": rssi}
        link.update(_link)
        send_text(s, json.dumps({"t": "wifi_status", "rid": rid, "result": result, "link": link}))
        return None
    if t == "arm" and arm is not None:                  # 1026: the arm lane (no arm = ignored, as before)
        reply = arm.handle(m)                           # never raises; None = a stream frame with no rid
        if reply is not None:
            send_text(s, json.dumps(reply))
        return "arm"
    if board is None and t in ("pose", "act", "routine"):
        send_text(s, json.dumps({"t": "ack", "rid": m.get("rid"), "ok": 0, "error": "motor_unavailable"}))
        return None
    if t == "pose":
        eng.clear()                                     # walk owns the legs; next gesture cold-starts
        try:
            ls, rs = m.get("lr", "90,90").split(",")
            apply_pose(float(ls), float(rs))
        except Exception:
            pass
        if "seq" in m:                                  # latency-probe echo (tools only)
            send_text(s, json.dumps({"t": "ack", "seq": m["seq"], "ts": m.get("ts", 0)}))
        return "pose"
    if t == "act":
        ok, q = eng.enqueue(m.get("steps", []), m.get("mode", "replace"))
        send_text(s, json.dumps({"t": "ack", "rid": m.get("rid"), "ok": 1 if ok else 0,
                                 "queued_ms": (q if ok else 0)}))
        return "act"
    if t == "routine":
        ok, q = eng.enqueue(ROUTINES.get(m.get("name", ""), []), "replace")
        send_text(s, json.dumps({"t": "ack", "rid": m.get("rid"), "ok": 1 if ok else 0,
                                 "queued_ms": (q if ok else 0)}))
        return "act"
    if t == "stop":
        eng.clear(); _act_release()
        if arm is not None:
            arm.limp()                                  # 1026: STOP limps the arm too
        send_text(s, json.dumps({"t": "ack", "rid": m.get("rid"), "ok": 1, "queued_ms": 0}))
        return "stop"
    return None

def hello_msg():
    return json.dumps({"t": "hello", "id": DEVID, "caps": ["hb"],
                       "boot": {"reset": _RESET_CAUSE, "up_ms": time.ticks_ms(), "fw": FW_TAG}})

def status_msg():                                       # DIRECT: the chip says what the relay said for it
    return json.dumps({"t": "status", "awake": 1,
                       "boot": {"reset": _RESET_CAUSE, "up_ms": time.ticks_ms(), "fw": FW_TAG}})

ALIVE = '{"t":"alive","quiet_ms":0}'
TAKEOVER_QUIET_MS = 2000  # DIRECT: a newcomer takes over when the current phone leaves a ping unanswered this long
TAKEOVER_ASK_MS = 5000    # ...and while a newcomer waits, the current phone is asked again this often

# 0923 TLS POLL (Codex review; MOTION BENCH read the v1.28.0 source). The RAW fd used to be polled and
# the TLS object read. A TLS record carrying TWO WebSocket frames leaves the second one decrypted inside
# mbedTLS while the raw fd reads empty, so it waited for the next packet, possibly forever. The TLS
# object's own poll counts that pending data (modtls_mbedtls.c, mbedtls_ssl_check_pending), so poll it.
# Once TLS has failed it answers NVAL on every poll: NVAL, ERR and HUP mean re-dial, never "readable".
POLL_DEAD = select.POLLERR | select.POLLHUP | getattr(select, "POLLNVAL", 0x20)

def serve(s, raw, ls=None):
    try:
        _serve(s, raw, ls)
    finally:
        if drive is not None:
            drive.halt()                # the link is gone and nothing will tick the ramp: the wheels stop here

def _serve(s, raw, ls=None):
    # ls: DIRECT only, the listening socket. When a second connection is waiting on it (the page was
    # reloaded, or the phone slept and came back without closing), this one is pinged: a live phone's
    # browser answers at once and keeps the link; no answer in TAKEOVER_QUIET_MS hands over. So a stray
    # connection never throws a working phone off, and a dead link is replaced in about 2 s, not 25.
    global _wdt
    poll = select.poll(); poll.register(s, select.POLLIN)
    waiting = False; probe_t = None
    if ls is not None:
        poll.register(ls, select.POLLIN)
    send_text(s, status_msg() if DIRECT else hello_msg())
    print("hello sent; walk + gesture lanes ready (dead-man %dms)" % DEADMAN_MS)
    if _wdt is None:
        _wdt = machine.WDT(timeout=WDT_MS)              # last-resort self-heal: reboots a truly frozen
        print("hw watchdog armed (%dms)" % WDT_MS)      # chip; from here on every path must feed()
    eng.clear()
    walk_on = False
    now = time.ticks_ms()
    last_pose = now; last_rx = now; last_ping = now; last_hb = now
    n = 0; nlast = 0; last = now
    while True:
        feed()
        # wait up to POLL_MS for a frame to START (so the act engine keeps ticking between frames).
        # Reads stay blocking under the raw socket's NET_TIMEOUT_S, so a half-arrived frame costs at
        # most that long and then errors into a re-dial.
        b0 = None
        try:
            ready = poll.poll(POLL_MS)
            ev = 0
            for r in ready:
                if ls is not None and r[0] is ls:
                    waiting = True
                    poll.unregister(ls)                 # it stays readable until accepted: stop asking
                else:
                    ev = r[1]
            if ev & POLL_DEAD:
                print("read err: poll", ev); return
            if ev:
                b0 = s.read(1)
            if waiting and not b0:
                t = time.ticks_ms()
                if probe_t is None or time.ticks_diff(t, probe_t) > TAKEOVER_ASK_MS:
                    send_ctl(s, 0x9); probe_t = t       # still there?
                elif time.ticks_diff(t, probe_t) > TAKEOVER_QUIET_MS and time.ticks_diff(last_rx, probe_t) < 0:
                    print("another connection is waiting and this one did not answer: handing over"); return
            if time.ticks_diff(time.ticks_ms(), last_hb) >= HB_MS:
                send_text(s, ALIVE if DIRECT else HB); last_hb = time.ticks_ms()
        except OSError as e:                            # a real socket/ssl error → drop & let main() re-dial
            print("read err:", e); return
        if b0 == b"":                                   # empty read = the other end closed the socket
            print("conn closed by relay"); return
        if b0:
            op, pl = _frame_after(s, b0)                # rest of the frame: blocking (s is always blocking now)
            if op is None or op == 0x8:
                print("conn closed by relay"); return
            last_rx = time.ticks_ms()                   # any frame (incl. pongs) proves the link is alive
            if op == 0x9:                               # ping -> pong
                send_ctl(s, 0xA)
            elif op == 0x1:
                kind = _handle(s, pl)
                if kind == "pose":
                    walk_on = True; last_pose = time.ticks_ms()
                    n += 1
                    now = time.ticks_ms()
                    if time.ticks_diff(now, last) >= 1000:
                        print("poses", n, "rate", n - nlast, "Hz"); nlast = n; last = now
                elif kind in ("act", "stop"):
                    walk_on = False                     # the gesture lane owns the legs now
        else:
            # quiet tick: watch the LINK (the dead-man below guards the LEGS; this guards the SOCKET).
            # a brownout can drop WiFi with no FIN/RST — without this, serve() would spin forever deaf.
            now = time.ticks_ms()
            if not wlan.isconnected():
                _link["wifi_drops"] += 1
                print("wifi dropped"); return
            if time.ticks_diff(now, last_rx) > LINK_DEAD_MS:
                _link["link_dead"] += 1
                print("link dead: nothing heard for %ds, re-dialing" % (LINK_DEAD_MS // 1000)); return
            if time.ticks_diff(now, last_rx) > PING_MS and time.ticks_diff(now, last_ping) > PING_MS:
                send_ctl(s, 0x9)                        # ping; the pong refreshes last_rx
                last_ping = now
        eng.tick()                                      # glide any queued gesture (~50Hz)
        if drive is not None:
            drive.tick()                                # WHEELS: the ramp, the true stop
        if arm is not None:
            arm.tick()                                  # 1026: the arm's slew + idle limp (never blocks or raises)
        if walk_on and not eng.active and time.ticks_diff(time.ticks_ms(), last_pose) > DEADMAN_MS:
            _act_release(); walk_on = False             # WALK dead-man: relax on silence
            print("dead-man: walk limp (silence)")

# ---- DIRECT: the phone dials the chip ----
_WS_GUID = b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

def _http(s, code, body):
    b = body.encode()
    s.write(("HTTP/1.1 %s\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: %d\r\n"
             "Connection: close\r\n\r\n" % (code, len(b))).encode() + b)

def direct_upgrade(s):
    """Read the phone's request on a fresh secure socket. True = it is now a WebSocket."""
    req = b""
    t0 = time.ticks_ms()
    while b"\r\n\r\n" not in req:
        feed()
        if len(req) > 2048 or time.ticks_diff(time.ticks_ms(), t0) > 8000:
            return False
        c = s.read(1)
        if not c:
            return False
        req += c
    lines = req.decode("utf-8", "ignore").split("\r\n")
    first = lines[0].split(" ")
    h = {}
    for ln in lines[1:]:
        i = ln.find(":")
        if i > 0:
            h[ln[:i].strip().lower()] = ln[i + 1:].strip()
    path = first[1].split("?")[0] if len(first) > 1 else ""
    if h.get("upgrade", "").lower() != "websocket" or "sec-websocket-key" not in h:
        # a plain visit (https://<code>.local in the phone's browser): proof the phone trusts the certificate
        _http(s, "200 OK", "bot00 body %s: the secure link works.\n" % DEVID)
        print("direct: plain visit answered")
        return False
    origin = h.get("origin")
    if origin is not None and origin != DIRECT_ORIGIN:
        _http(s, "403 Forbidden", "only %s may connect\n" % DIRECT_ORIGIN)
        print("direct: refused a page from", origin[:60])
        return False
    if path.lower() != "/d/" + DEVID.lower():
        _http(s, "404 Not Found", "this body is %s\n" % DEVID)
        print("direct: refused the wrong pairing code")
        return False
    acc = binascii.b2a_base64(hashlib.sha1(h["sec-websocket-key"].encode() + _WS_GUID).digest()).strip().decode()
    s.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
             "Sec-WebSocket-Accept: %s\r\n\r\n" % acc).encode())
    return True

def direct_session():
    """Own the link while Wi-Fi is up: wait for the phone, serve it, wait again. Returns when Wi-Fi drops
    or the listening socket breaks; main() then heals Wi-Fi and comes back, exactly as after a lost relay."""
    ls = socket.socket()
    try:
        ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        ls.bind(("0.0.0.0", DIRECT_PORT))
        ls.listen(2)
        lp = select.poll(); lp.register(ls, select.POLLIN)
        print("direct: waiting for the phone at https://%s.local (%s)" % (DEVID, wlan.ifconfig()[0]))
        while True:
            feed()
            if not wlan.isconnected():
                _link["wifi_drops"] += 1
                print("wifi dropped"); return
            ready = lp.poll(250)
            if not ready:
                continue
            if ready[0][1] & POLL_DEAD:
                print("listen err: poll", ready[0][1]); return
            s = raw = None
            try:
                raw = ls.accept()[0]
                raw.settimeout(NET_TIMEOUT_S)           # bounds the handshake and every later read/write
                feed()
                s = _tls.wrap_socket(raw, server_side=True)
                feed()
                if direct_upgrade(s):
                    print("direct: phone connected")
                    serve(s, raw, ls)                   # returns when this phone's link ends
            except Exception as e:                      # a refused certificate (profile not installed yet) lands here
                print("direct: link ended:", e)
            for x in (s, raw):
                try:
                    if x:
                        x.close()
                except Exception:
                    pass
            eng.clear()
            try:
                _act_release()                          # no phone = limp
            except Exception:
                pass
            if arm is not None:
                arm.limp()
    finally:
        try:
            ls.close()
        except Exception:
            pass

_recovery = None
_recovery_initialized = False
WIFI_RECOVERY_AFTER_MS = 75000
# 1021 (Brit's robot, a whole day at home): when the 75 s run out and a SAVED network is in sight,
# the router is there but saying no (or still waking up), so keep knocking on it until this long
# after power-on before opening setup. One extension per boot; the travel case (nothing saved in
# sight) opens setup at 75 s exactly as before.
WIFI_RECOVERY_HOME_MS = 180000
_home_grace = False       # this outage is in the home grace (1022: ends when it joins or setup opens)
_home_grace_used = False  # ...one per boot
_home_seen = None         # 1022: the saved names that scan saw when the grace started
_scan_cache = None        # (ticks_ms, {ssid: rssi} or None) from the in-sight check, reused by _prepare_recovery

def _recovery_after_ms():
    # 0923: a robot installed with NO Wi-Fi (set it up from the phone) has nothing to wait 75 s
    # for, so its setup network opens straight away.
    if not _wifi_list():
        return 0
    return WIFI_RECOVERY_HOME_MS if _home_grace else WIFI_RECOVERY_AFTER_MS

def _scan_now():
    global _scan_cache
    wlan.active(True)
    radio_pm()
    seen = _visible_ssids()
    _scan_cache = (time.ticks_ms(), seen)
    return seen

def _saved_in_sight():
    # True/False from a fresh scan; None when no scan is allowed (the watchdog is armed: a scan can
    # block ~10 s) or the scan failed. Also the setup window's quick look before a retry (1021).
    if _wdt is not None:
        return None
    try:
        seen = _scan_now()
        if seen is None:
            return None
        return any(n[0] in seen for n in _wifi_list())
    except Exception as e:
        print("scan err:", e)
        return None

def _in_sight():
    # 1022: the saved names a scan saw in the last 10 s (None = no such scan, or it failed). The home grace
    # and the setup retries knock only on these, so one in-sight home gets the whole join budget instead
    # of a share split across every saved name (ensure_wifi falls back to all of them if none).
    # 1022 review: an older scan (the power-on one; any scan once armed) narrows nothing. Otherwise a
    # saved hotspot switched on later, or a hidden home, gets no knock for the whole setup window.
    try:
        if _wdt is None and time.ticks_diff(time.ticks_ms(), _scan_cache[0]) < 10000:
            return [n[0] for n in _wifi_list() if n[0] in _scan_cache[1]]
    except Exception:
        pass
    return None

def _prepare_recovery():
    # The setup page lists the names the robot can see, so nobody has to type one. The scan can
    # block ~10 s, longer than the watchdog allows, so it only runs while the watchdog is unarmed
    # (a power-on that never reached the relay: the cafe case). Armed = type the name, as before.
    _recovery.nearby = None
    if _wdt is None:
        try:
            fresh = _scan_cache is not None and time.ticks_diff(time.ticks_ms(), _scan_cache[0]) < 10000
            seen = _scan_cache[1] if fresh else _scan_now()   # the in-sight check's scan, when it just ran
            ranked = sorted((seen or {}).items(), key=lambda kv: -kv[1])
            _recovery.nearby = [n for n, _ in ranked if not n.startswith("bot00-Setup-")][:15]
        except Exception as e:
            print("nearby scan err:", e)
    _recovery.retry = lambda ms: ensure_wifi(ms, scan_allowed=False, only=_in_sight())
    _recovery.look = _saved_in_sight if _wdt is None else None   # 1021: setup checks for home every minute
    print("setup network opening; nearby names:", -1 if _recovery.nearby is None else len(_recovery.nearby))

def main():
    global _recovery, _recovery_initialized, _home_grace, _home_grace_used, _home_seen
    if not _recovery_initialized:
        _recovery_initialized = True
        try:
            from wifi_recovery import for_firmware
            _recovery = for_firmware(wlan, DEVID, feed, _act_release)
        except ImportError:
            pass  # legacy installation: no recovery module, existing retries remain
        except Exception:
            print("protected recovery unavailable")  # fail closed, no raw setup errors
    sleep_fed(2000)                                     # let the WiFi radio settle on cold boot
    fails = 0
    wifi_cycle = None
    route_fails = 0
    route_cursor = 0
    preferred = None
    while True:                                         # never give up: re-ensure wifi, re-dial the relay
        s = raw = None
        t0 = time.ticks_ms()
        try:
            eligible = _recovery is not None and _recovery.allowed
            if wlan.isconnected():
                wifi_cycle = None
            elif wifi_cycle is None:
                wifi_cycle = time.ticks_ms()
            after = _recovery_after_ms() if eligible else WIFI_RECOVERY_AFTER_MS
            remaining = None if not eligible else max(0, after - time.ticks_diff(time.ticks_ms(), wifi_cycle if wifi_cycle is not None else time.ticks_ms()))
            if remaining != 0 and ensure_wifi(remaining, scan_allowed=not eligible, preferred=preferred,
                                             only=_home_seen if _home_grace else None):
                preferred = None
                wifi_cycle = None
                if _home_grace:
                    fails = 0                           # 1022 review: the grace's knocks are not relay failures
                _home_grace = False                     # 1022: the grace ends with the outage it extended
                _home_seen = None
                if DIRECT:
                    direct_session()                    # only returns when Wi-Fi dropped or the listener broke
                else:
                    s, raw = ws_open()
                    if s:
                        serve(s, raw)                   # only returns when the link died
                if (DIRECT or s) and time.ticks_diff(time.ticks_ms(), t0) > 30000:
                    fails = 0                           # a session that lived a while = healthy link
                    route_fails = -1
        except Exception as e:
            print("loop err:", e)
        for x in (s, raw):                              # re-dialing is routine now — never leak sockets
            try:
                if x:
                    x.close()
            except Exception:
                pass
        eng.clear()
        try:
            _act_release()                              # offline = limp: no held torque on a stale pose
        except Exception:
            pass
        if arm is not None:
            arm.limp()                                  # 1026: link gone = the arm limps too (never raises)
        if _recovery is not None and wlan.isconnected():
            # Stage-2 firmware: three failed relay attempts, with ordinary
            # backoff, earn one alternate saved route first on the next dial.
            # A healthy session resets this counter; relay loss alone never
            # opens the setup AP. Keep a working candidate saved throughout.
            route_fails += 1
            if route_fails >= 3:
                route_fails = 0
                try:
                    current = wlan.config("ssid")
                    if isinstance(current, bytes):
                        current = current.decode("utf-8")
                    alternatives = [n[0] for n in _wifi_list() if n[0] != current]
                    if alternatives:
                        preferred = alternatives[route_cursor % len(alternatives)]
                        route_cursor += 1
                        wlan.disconnect()
                except Exception:
                    pass
        if (_recovery is not None and _recovery.allowed and not wlan.isconnected()
                and wifi_cycle is not None and time.ticks_diff(time.ticks_ms(), wifi_cycle) >= _recovery_after_ms()):
            # This owns the radio, WDT and motor-limp interval. Ordinary bounce /
            # hard-reset escalation is suspended until the absolute window ends.
            if not _home_grace_used and _saved_in_sight() is True:
                _home_grace = _home_grace_used = True
                _home_seen = _in_sight()
                fails = 0                               # 1022: the grace never runs into the self-heal reset
                print("home Wi-Fi in sight; trying it until %ds before opening setup" % (WIFI_RECOVERY_HOME_MS // 1000))
            else:
                _home_grace = False
                _home_seen = None
                _prepare_recovery()
                _recovery.run()
                fails = 0
                wifi_cycle = None
                continue
        fails += 1
        if fails >= HARD_RESET_AFTER and not _home_grace:   # 1022: a reset here is WDT-class: it would lose setup
            print("self-heal: machine.reset()")         # = the power cycle users did by hand
            sleep_fed(200)
            machine.reset()
        if fails % WIFI_RESET_EVERY == 0:
            try:
                wifi_reset()
            except Exception as e:
                print("wifi reset err:", e)
        wait = min(30000, 1000 << min(fails, 5))        # backoff 2s,4s,8s,16s,30s cap
        if _home_grace and not wlan.isconnected():
            wait = 5000                                 # 1022: in the home grace, knock again soon (not 30 s)
        _link["redials"] += 1
        print("re-dial in %ds (fail %d)" % (wait // 1000, fails))
        sleep_fed(wait)

def boot_calibration():
    if board is None:
        return
    if drive is not None:
        print("wheels: no boot stretch (it would roll the robot)")
        return
    # One-firmware build aid: a quick leg-check that ENDS with both legs at 90 (straight),
    # so on a first build you can glue the legs on straight. Confirms both legs move + the
    # L/R mapping, then leaves them at 90. Runs once on boot, before we dial the relay
    # (~8s; harmless on an already-built robot — it just stretches on power-up).
    board.servoWrite(L_PORT, 90); board.servoWrite(R_PORT, 90); sleep_fed(500)           # center
    for _ in range(2):                                                                   # RIGHT leg only
        board.servoWrite(R_PORT, 60); sleep_fed(220); board.servoWrite(R_PORT, 120); sleep_fed(220)
    board.servoWrite(R_PORT, 90)
    for _ in range(2):                                                                   # LEFT leg only
        board.servoWrite(L_PORT, 60); sleep_fed(220); board.servoWrite(L_PORT, 120); sleep_fed(220)
    board.servoWrite(L_PORT, 90)
    for _ in range(2):                                                                   # BOTH at once
        board.servoWrite(L_PORT, 55); board.servoWrite(R_PORT, 55); sleep_fed(260)
        board.servoWrite(L_PORT, 125); board.servoWrite(R_PORT, 125); sleep_fed(260)
    board.servoWrite(L_PORT, 90); board.servoWrite(R_PORT, 90); sleep_fed(2000)          # show straight (2s glue window on a first build)
    board.release(L_PORT); board.release(R_PORT)                                          # then LIMP — no held torque = no idle battery drain while it dials the relay

def _cold_boot():
    # machine.reset() and the hardware watchdog BOTH report WDT_RESET on rp2, so this
    # skips the calibration stretch on self-heal reboots and keeps it for real power-ups.
    try:
        return machine.reset_cause() != machine.WDT_RESET
    except Exception:
        return True

if _cold_boot():
    boot_calibration()
    if arm is not None:
        arm.park(sleep_fed)                             # 1026: the arm to rest, one joint at a time, then limp (real power-ups only: a self-heal reboot leaves it limp, so nobody near it is surprised)
main()
