#!/usr/bin/env bash
# Put the bot00 program on a Pico 2 W over USB (macOS or Linux), set up for YOUR robot.
#
# The Pico must already run MicroPython (drag micropython-pico2w.uf2 onto the RP2350 drive first;
# that file is only the interpreter, the robot does nothing until this program is on it).
#
#   ./install-chip.sh                     DIRECT link (the default): the phone talks to the chip itself
#                                         over your Wi-Fi, no server in between
#   ./install-chip.sh --relay             through your server's relay; asks for the relay key (hidden)
#   ./install-chip.sh --relay root@host   ...or reads the relay key from that server's .env over ssh
#
#   RELAY_HOST=my.host ./install-chip.sh  when the app is not served from the host in secrets.example.py
#   WHEELS=1 ./install-chip.sh            for the four-wheel base (four continuous servos); add
#                                         WHEELS_INVERT=1 if "forward" rolls backward
#
# It asks for your Wi-Fi name and password, writes secrets.py straight onto the chip (never into this
# folder), copies the program, restarts the chip and shows its pairing code.
#
# DIRECT also needs the phone to trust the chip, because the app is a secure page and a secure page may
# only open a secure connection. So this script
#   - makes your own small certificate authority, once, in ~/.bot00/ca (the key never leaves this
#     computer; it can only vouch for names ending in .local and for home-network addresses)
#   - gives the chip a certificate for <pairing code>.local, good for 825 days (the longest an iPhone accepts)
#   - writes ~/.bot00/bot00-trust.mobileconfig, the profile you install on the phone once
#   - checks from this computer that the chip answers on the secure link
# Run it again any time (new Wi-Fi, a renewed certificate, a second robot): the phone profile stays valid.
#
# Left on this computer: ~/.bot00 (authority + phone profile) and a Python tool (mpremote) in firmware/.venv-chip.
set -euo pipefail
cd "$(dirname "$0")"

MODE=direct; SSH_TARGET=""
if [ "${1:-}" = "--relay" ]; then MODE=relay; SSH_TARGET="${2:-}"; fi
HOST="${RELAY_HOST:-$(sed -n 's/^RELAY_HOST *= *"\(.*\)"/\1/p' secrets.example.py | head -1)}"
ENV_PATH="${ENV_PATH:-/opt/bot00/server/.env}"
HOME_DIR="${BOT00_HOME:-$HOME/.bot00}"; CA_DIR="$HOME_DIR/ca"; PROFILE="$HOME_DIR/bot00-trust.mobileconfig"

port() { if [ -n "${CHIP_PORT:-}" ]; then echo "$CHIP_PORT"; else ls /dev/cu.usbmodem* /dev/ttyACM* 2>/dev/null | head -1 || true; fi; }   # CHIP_PORT, MPREMOTE: for tests
wait_port() { PORT=""; for _ in $(seq 1 20); do PORT="$(port)"; [ -n "$PORT" ] && return 0; sleep 0.5; done; return 1; }
PORT="$(port)"
if [ -z "$PORT" ]; then
  echo "No Pico found on USB. Plug it into this computer with a DATA cable (not charge-only)."
  echo "If it shows up as a drive named RP2350, drag micropython-pico2w.uf2 onto it first."
  exit 1
fi
echo "Pico found at $PORT"

if [ -z "${MPREMOTE:-}" ] && ! { [ -x .venv-chip/bin/python ] && .venv-chip/bin/python -c "import mpremote" 2>/dev/null; }; then      # also when the project folder was moved
  echo "Setting up the copy tool (mpremote), one time..."
  python3 -m venv --clear .venv-chip
  .venv-chip/bin/python -m pip install --quiet --disable-pip-version-check mpremote
fi
MP="${MPREMOTE:-.venv-chip/bin/mpremote}"; PY=".venv-chip/bin/python"; [ -x "$PY" ] || PY=python3

printf "Wi-Fi name (2.4 GHz only): "; IFS= read -r SSID
printf "Wi-Fi password (hidden): "; IFS= read -r -s PW; echo
KEY=""
if [ "$MODE" = relay ]; then
  if [ -n "$SSH_TARGET" ]; then
    echo "Reading the relay key from $SSH_TARGET ..."
    KEY="$(ssh "$SSH_TARGET" "sed -n 's/^RELAY_KEY=//p' '$ENV_PATH'" | tr -d '\r\n"'"'"'')"
  else
    printf "RELAY_KEY from the server's .env (hidden): "; IFS= read -r -s KEY; echo
  fi
  if [ -z "$KEY" ]; then echo "The relay key is needed for --relay."; exit 1; fi
fi
if [ -z "$SSID" ]; then echo "The Wi-Fi name is needed."; exit 1; fi

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
( umask 077; SSID="$SSID" PW="$PW" KEY="$KEY" HOST="$HOST" MODE="$MODE" WHEELS="${WHEELS:-}" WHEELS_INVERT="${WHEELS_INVERT:-}" python3 - > "$TMP/secrets.py" <<'PYEOF'
import os
e = os.environ
print("WIFI_SSID = %r" % e["SSID"])
print("WIFI_PASSWORD = %r" % e["PW"])
print("RELAY_HOST = %r" % e["HOST"])
if e["MODE"] == "direct":
    print("DIRECT = True")
else:
    print("RELAY_KEY = %r" % e["KEY"])
if e.get("WHEELS") == "1":
    print("WHEELS = True")
    if e.get("WHEELS_INVERT") == "1":
        print("WHEELS_INVERT = True")
PYEOF
)

# A program already on the chip may have armed its watchdog, which would restart the chip in the
# middle of the copy. A restart clears it, and the copy begins before the program can arm it again.
echo "Restarting the chip (the legs may twitch: keep it off the table edge)..."
"$MP" connect "$PORT" reset >/dev/null 2>&1 || true
sleep 1.5
wait_port || { echo "The Pico did not come back after the restart. Unplug it, plug it in again and rerun."; exit 1; }

CODE="$("$MP" connect "$PORT" exec "import machine, binascii; print('gb-' + binascii.hexlify(machine.unique_id()).decode()[-6:])" | tr -d '\r\n')"
case "$CODE" in gb-??????) ;; *) echo "Could not read the pairing code from the chip (got: $CODE)."; exit 1;; esac
echo "Pairing code: $CODE"

"$MP" connect "$PORT" cp "$TMP/secrets.py" :secrets.py >/dev/null

echo "Checking that the chip can join \"$SSID\" (up to 25 s)..."
IP="$("$MP" connect "$PORT" exec "
import network, time, secrets
try:
    network.hostname('$CODE')
except Exception:
    pass
w = network.WLAN(network.STA_IF); w.active(True)
w.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
t = time.ticks_ms()
while not w.isconnected() and time.ticks_diff(time.ticks_ms(), t) < 20000:
    time.sleep_ms(200)
print('IP', w.ifconfig()[0] if w.isconnected() else 'NONE')
" 2>/dev/null | sed -n 's/^IP //p' | tr -d '\r\n')"
if [ -z "$IP" ] || [ "$IP" = NONE ]; then
  echo "The chip could not join \"$SSID\". Check the name and password (both are case-sensitive),"
  echo "and that the network is 2.4 GHz: the Pico cannot see 5 GHz. Nothing else was changed. Rerun when ready."
  exit 1
fi
echo "Joined. The chip's address on your Wi-Fi: $IP"

if [ "$MODE" = direct ]; then
  mkdir -p "$CA_DIR"; chmod 700 "$HOME_DIR" "$CA_DIR"
  if [ ! -f "$CA_DIR/ca.key" ] || [ ! -f "$CA_DIR/ca.crt" ]; then
    echo "Making your certificate authority in $CA_DIR (one time)..."
    cat > "$CA_DIR/ca.cnf" <<'EOF'
[req]
distinguished_name=dn
x509_extensions=v3_ca
prompt=no
[dn]
CN=bot00 robot link
[v3_ca]
basicConstraints=critical,CA:TRUE,pathlen:0
keyUsage=critical,keyCertSign,cRLSign
subjectKeyIdentifier=hash
nameConstraints=critical,permitted;DNS:local,permitted;IP:10.0.0.0/255.0.0.0,permitted;IP:172.16.0.0/255.240.0.0,permitted;IP:192.168.0.0/255.255.0.0,permitted;IP:169.254.0.0/255.255.0.0
EOF
    ( umask 077; openssl ecparam -name prime256v1 -genkey -noout -out "$CA_DIR/ca.key" )
    openssl req -new -x509 -sha256 -key "$CA_DIR/ca.key" -days 3650 -config "$CA_DIR/ca.cnf" -out "$CA_DIR/ca.crt"
    rm -f "$PROFILE"
  fi
  if [ ! -f "$PROFILE" ]; then
    CA_CRT="$CA_DIR/ca.crt" python3 - > "$PROFILE" <<'PYEOF'
import os, ssl, uuid, base64, textwrap
der = ssl.PEM_cert_to_DER_cert(open(os.environ["CA_CRT"]).read())
b64 = "\n".join(textwrap.wrap(base64.b64encode(der).decode(), 60))
print("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>PayloadContent</key>
  <array>
    <dict>
      <key>PayloadCertificateFileName</key><string>bot00-robot-link.cer</string>
      <key>PayloadContent</key>
      <data>
%s
      </data>
      <key>PayloadDescription</key><string>Lets this phone open a secure link to your bot00 robot on your own Wi-Fi. It can only vouch for names ending in .local and for home-network addresses.</string>
      <key>PayloadDisplayName</key><string>bot00 robot link</string>
      <key>PayloadIdentifier</key><string>bot00.robotlink.authority</string>
      <key>PayloadType</key><string>com.apple.security.root</string>
      <key>PayloadUUID</key><string>%s</string>
      <key>PayloadVersion</key><integer>1</integer>
    </dict>
  </array>
  <key>PayloadDescription</key><string>Lets this phone open a secure link to your bot00 robot on your own Wi-Fi.</string>
  <key>PayloadDisplayName</key><string>bot00 robot link</string>
  <key>PayloadIdentifier</key><string>bot00.robotlink</string>
  <key>PayloadType</key><string>Configuration</string>
  <key>PayloadUUID</key><string>%s</string>
  <key>PayloadVersion</key><integer>1</integer>
</dict>
</plist>""" % (b64, str(uuid.uuid4()).upper(), str(uuid.uuid4()).upper()))
PYEOF
  fi

  # the chip's own certificate: its name on your Wi-Fi, plus its address there when that is a home-network one
  SAN="DNS:$CODE.local"
  if IP="$IP" python3 -c "import ipaddress, os, sys; a = ipaddress.ip_address(os.environ['IP']); sys.exit(0 if (a.is_private and not a.is_loopback) else 1)" 2>/dev/null; then SAN="$SAN,IP:$IP"; fi
  cat > "$TMP/leaf.cnf" <<EOF
[req]
distinguished_name=dn
prompt=no
[dn]
CN=$CODE.local
[v3_leaf]
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature
extendedKeyUsage=serverAuth
subjectAltName=$SAN
authorityKeyIdentifier=keyid
EOF
  ( umask 077
    openssl ecparam -name prime256v1 -genkey -noout -out "$TMP/leaf.key"
    openssl req -new -sha256 -key "$TMP/leaf.key" -config "$TMP/leaf.cnf" -out "$TMP/leaf.csr"
    openssl x509 -req -sha256 -in "$TMP/leaf.csr" -CA "$CA_DIR/ca.crt" -CAkey "$CA_DIR/ca.key" -CAcreateserial \
      -days 825 -extfile "$TMP/leaf.cnf" -extensions v3_leaf -out "$TMP/leaf.crt" 2>/dev/null
    openssl x509 -in "$TMP/leaf.crt" -outform DER -out "$TMP/direct_cert.der"
    openssl ec -in "$TMP/leaf.key" -outform DER -out "$TMP/direct_key.der" 2>/dev/null )
  echo "Certificate for $CODE.local made (until $(openssl x509 -in "$TMP/leaf.crt" -noout -enddate | sed 's/notAfter=//'))."
fi

echo "Copying the program to the chip..."
for f in PicoRobotics.py act_engine.py wheel_drive.py; do
  "$MP" connect "$PORT" cp "$f" ":$f" >/dev/null
done
if [ "$MODE" = direct ]; then
  "$MP" connect "$PORT" cp "$TMP/direct_cert.der" :direct_cert.der >/dev/null
  "$MP" connect "$PORT" cp "$TMP/direct_key.der" :direct_key.der >/dev/null
fi
"$MP" connect "$PORT" cp relay_chip.py :main.py >/dev/null
"$MP" connect "$PORT" reset >/dev/null 2>&1 || true

WANT="handshake: ok"; [ "$MODE" = direct ] && WANT="direct: waiting"
echo "Restarting the chip and listening for up to 45 seconds (the legs do a short check)..."
sleep 1.5
REACHED=0
if wait_port; then
  if PORT="$PORT" WANT="$WANT" "$PY" - <<'PYEOF'
import os, sys, time
import serial
want, ok = os.environ["WANT"], False
try:
    s = serial.Serial(os.environ["PORT"], 115200, timeout=1)
except Exception as e:
    print("  (could not open the serial port to listen: %s)" % e); sys.exit(1)
end = time.time() + 45
while time.time() < end:
    line = s.readline().decode("utf-8", "replace").strip()
    if not line:
        continue
    low = line.lower()
    if any(w in low for w in ("pairing", "wifi", "wi-fi", "joined", "handshake", "relay", "direct", "warning", "error", "fail")):
        print("  chip: " + line[:120])
    if want in low:
        ok = True; break
sys.exit(0 if ok else 1)
PYEOF
  then REACHED=1; fi
fi

echo ""
if [ "$MODE" = relay ]; then
  [ "$REACHED" = 1 ] && echo "The chip reached your relay." || echo "The chip did not report reaching the relay in 45 s (see the lines above)."
  echo "PAIRING CODE: $CODE   Enter it in the bot00 app on the phone."
  exit 0
fi

[ "$REACHED" = 1 ] && echo "The chip is waiting for the phone." || echo "The chip did not report that it is waiting for the phone in 45 s (see the lines above)."
# the same question the phone will ask, asked from this computer (it must be on the same Wi-Fi)
SEEN=""
if curl -s -m 10 --cacert "$CA_DIR/ca.crt" "https://$CODE.local/" 2>/dev/null | grep -q "secure link works"; then SEEN=name
elif curl -s -m 10 --cacert "$CA_DIR/ca.crt" --resolve "$CODE.local:443:$IP" "https://$CODE.local/" 2>/dev/null | grep -q "secure link works"; then SEEN=address; fi
case "$SEEN" in
  name)    echo "Secure link check from this computer: OK, the chip answers as $CODE.local";;
  address) echo "Secure link check from this computer: OK at $IP, but the name $CODE.local was not found."
           echo "  If the phone cannot find it either, open the app once with  &direct=$IP  added to its address,"
           echo "  and reserve that address for the robot in your router so it does not change.";;
  *)       echo "Secure link check from this computer: NO ANSWER. Is this computer on \"$SSID\" too?"
           echo "  (Guest networks and some mesh systems keep devices apart: the phone and robot must be able to see each other.)";;
esac

cat <<EOF

PAIRING CODE: $CODE

On the phone, once:
  1. Send it this file (AirDrop works):  $PROFILE
  2. Settings > Profile Downloaded > Install.
  3. Settings > General > About > Certificate Trust Settings > switch on "bot00 robot link".
  4. In Safari open  https://$CODE.local  It should say "the secure link works", with no warning.
Then open the app as usual:  https://$HOST/v3/next.html?id=$CODE&mode=legs
The status line reads "robot $CODE ✓ direct" when the phone is driving the chip itself.

The robot can now run from its batteries; it needs the USB cable only for this install.
The chip's certificate runs out in 825 days. Run this script again before then.
EOF
if [ "$(uname)" = Darwin ]; then open -R "$PROFILE" 2>/dev/null || true; fi
