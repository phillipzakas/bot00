"""Draws wiring.svg: every plug of the Slab prototype, as the boards lie in the robot (connectors up, power plug to the front).
Socket places, plus and minus and the pin order G V S are read off the owner's photos and Bambu Lab's sheet; sockets match firmware/slab_demo/demo_config.py.
Run: python3 wiring.py, then photograph wiring.svg with Chrome (headless, --window-size=2000,1560 --screenshot=wiring.png)."""
INK, PAPER, BOARD, SOCK, GOLD, DIM = "#1b1b1d", "#f1ece0", "#1d1e21", "#e9e2cf", "#c9a55a", "#7b766b"
RED, BLACK, ORANGE, BROWN, WINE, PACK = "#cf2e2e", "#111111", "#ee8a1d", "#7a4526", "#6d1a28", "#2456a6"
W, H = 2000, 1560
o = []


def rect(x, y, w, h, f, r=6, s="none", sw=2, extra=""):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {extra}/>')


def text(x, y, t, size=24, f=INK, a="middle", w=400):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{f}" text-anchor="{a}" font-weight="{w}">{t}</text>')


def wire(pts, c, w=7, halo=PAPER):
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    if halo:
        o.append(f'<path d="{d}" fill="none" stroke="{halo}" stroke-width="{w + 6}" stroke-linejoin="round"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')


def dot(x, y, r, f, s="none"):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="3"/>')


def panel(ox, name, where, motors, pack, servos):
    cx = ox + 500; L, T, B, K = cx - 230, 470, 460, 440                      # the board: left, top, width, height
    text(cx, 150, name, 38, w=700); text(cx, 186, where, 24, DIM)
    # pack, switch, power
    wire([(ox + 330, 268), (ox + 420, 268)], RED); wire([(ox + 330, 292), (ox + 420, 292)], BLACK)
    wire([(ox + 660, 292), (ox + 730, 292), (ox + 730, 402), (cx + 16, 402), (cx + 16, T + 10)], RED)
    wire([(ox + 660, 268), (ox + 706, 268), (ox + 706, 376), (cx - 16, 376), (cx - 16, T + 10)], BLACK)
    rect(ox + 90, 230, 240, 100, PACK, 22); text(ox + 210, 274, "7.4 V pack", 26, "#fff", w=700); text(ox + 210, 306, pack, 22, "#dfe8f7")
    rect(ox + 410, 236, 260, 88, BOARD, 8)
    for x in (ox + 418, ox + 606):
        rect(x, 252, 56, 56, SOCK, 5)
    rect(ox + 500, 246, 80, 68, "#c9c9cc", 4); rect(ox + 512, 266, 34, 28, INK, 3); text(ox + 540, 226, "switch: OFF while you plug", 22, WINE, w=700)
    # board
    rect(L, T, B, K, BOARD, 26)
    for x in (L + 38, L + B - 38):
        for y in (T + 38, T + K - 38):
            dot(x, y, 22, GOLD); dot(x, y, 11, PAPER)
    rect(cx - 62, T - 8, 124, 84, SOCK, 6); text(cx, T + 44, "power", 22)
    text(cx - 82, T + 104, "−", 40, "#fff", w=700); text(cx + 82, T + 106, "+", 40, "#fff", w=700)
    # motors
    for side, m, d in ((-1, "M1", "D1"), (1, "M2", "D2")):
        ex = L if side < 0 else L + B; far = ox + 170 if side < 0 else ox + 830
        for k in (-9, 9):
            wire([(ex, T + 140 + k), (far, T + 140 + k)], BLACK, 5)
        j = (ex + far) / 2
        rect(j - 17, T + 118, 34, 44, WINE, 8)
        rect(ex - 6 if side < 0 else ex - 54, T + 112, 60, 56, SOCK, 5); text(ex + 24 if side < 0 else ex - 24, T + 148, m, 24, w=700)
        rect(ex - 6 if side < 0 else ex - 54, T + 196, 60, 62, "#5d5b55", 5); text(ex + 24 if side < 0 else ex - 24, T + 235, d, 22, "#d8d3c6")
        mx = ox + 30 if side < 0 else ox + 830
        rect(mx, T + 86, 140, 108, "#303136", 14); text(mx + 70, T + 130, motors[side > 0][0], 24, "#fff", w=700); text(mx + 70, T + 162, motors[side > 0][1], 22, "#d8d3c6")
        text(mx + 70, T + 222, "motor", 22, DIM)
    # servo pins: left block S4 over S3, right block S2 over S1; columns G V S
    for x0, names in ((cx - 148, ("S4", "S3")), (cx + 42, ("S2", "S1"))):
        for i, q in enumerate("GVS"):
            text(x0 + 14 + 40 * i, T + 246, q, 22, "#fff", w=700)
        for r, n in enumerate(names):
            live = servos and r == 1; y = T + 258 + 40 * r
            rect(x0 - 6, y - 2, 120, 36, "#3a3b40", 4, ORANGE if live else "none", 3)
            for i, c in enumerate((BROWN, RED, ORANGE)):
                rect(x0 + 4 + 40 * i, y + 6, 20, 20, c if live else "#8b8a85", 3)
            if not live:
                text(x0 - 26 if x0 < cx else x0 + 138, y + 24, n, 22, "#a9a59a")
            else:
                text(x0 - 26 if x0 < cx else x0 + 138, y + 24, n, 24, "#ffb35c", w=700)
    text(cx, T + 190, name.split(" ")[0] + " board", 24, "#fff", w=700)
    if servos:
        for x0, sx, n, k in ((cx - 148, ox + 210, "Left", "S3"), (cx + 42, ox + 790, "Right", "S1")):
            for i, c in enumerate((BROWN, RED, ORANGE)):
                px = x0 + 14 + 40 * i; yy = 962 + (14 * i if sx < cx else 14 * (2 - i))
                wire([(px, T + 328), (px, yy), (sx - 14 + 14 * i, yy), (sx - 14 + 14 * i, 1030)], c, 6, PAPER)
            rect(sx - 110, 1026, 220, 84, "#4a4640", 10); text(sx, 1062, f"{n} flip servo", 24, "#fff", w=700); text(sx, 1093, f"MG90S, into {k}", 22, "#e7dfcd")
        text(cx, 1046, "orange = S, signal", 23, "#b8620a", w=700); text(cx, 1076, "red = V, 5 volts", 23, RED, w=700); text(cx, 1106, "brown = G, ground", 23, BROWN, w=700)
    else:
        text(cx, 1000, "S1 to S4 stay empty", 24, DIM); text(cx, 1052, "No wire to the other board: they talk over Wi-Fi.", 26, INK, w=700)
        text(cx, 1086, "Never join the two packs, or one pack to both boards.", 24, WINE, w=700)


o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica Neue, Helvetica, Arial, sans-serif">')
rect(0, 0, W, H, PAPER, 0)
text(50, 62, "Slab wiring", 44, a="start", w=700)
text(1950, 58, "Seen from above, the robot's front at the top. Boards lie with their sockets up, chip below. Not to scale.", 25, DIM, "end")
o.append(f'<path d="M1000,110 V1130 M50,1150 H1950" stroke="#cfc7b4" stroke-width="3" fill="none"/>')
panel(0, "FRONT board", "lies at the back, on the robot's left", (("Front", "left"), ("Front", "right")), "front one", True)
panel(1000, "BACK board", "lies at the back, on the robot's right", (("Back", "left"), ("Back", "right")), "rear one", False)

# notes
y = 1200
for c, t in ((WINE, "Joint: a two-pin Dupont pair, sockets on the board's side, pins on the motor's side, taped together. Or solder."),
             (BLACK, "Motor wires: both are black, either way round is fine. The set-up page reverses a motor."),
             (RED, "Power: red is +, black is −. From above, with the plug to the front, + is on the right."),
             (ORANGE, "Servo plugs: the row farthest from the power plug; red in the middle, orange toward the robot's right."),
             ("#5d5b55", "D1 and D2 are for lights and stay empty. Do not put a motor there."),
             (DIM, "The lettering on the boards is upside down when you look from behind the robot."),
             (PACK, "The phone is not wired to anything.")):
    rect(50, y - 20, 26, 26, c, 5); text(92, y + 2, t, 24, a="start"); y += 48

# where things sit, front at the top: 2 px per mm
X = lambda v: 1560 - 2 * v
Y = lambda v: 1352 - 1.9 * v
def part(x0, x1, y0, y1, f, r=4, s="none"):
    rect(X(y1), Y(x1), 2 * (y1 - y0), 1.9 * (x1 - x0), f, r, s)
part(-93, 72, -37, 37, "#ddd5c2", 8, "#b8af9b")
for s in (1, -1):
    for x in (58, -58):
        part(x - 32, x + 32, *sorted((s * 40, s * 73)), "#8a867c", 8)
    part(3.4, 72, *sorted((s * 15, s * 34)), "#303136"); part(-72, -3.4, *sorted((s * 15, s * 34)), "#303136")
part(-3, 48, -7.6, 7.6, PACK); part(-56, -5, -7.6, 7.6, PACK)
part(-33, -21, -18, 18, INK); part(-48, -36, -18, 18, INK)
part(-83, -52, 2, 31, BOARD, 4, GOLD); part(-83, -52, -31, -2, BOARD, 4, GOLD)
for s in (1, -1):
    part(-17, 6, *sorted((s * 22, s * 37)), "#4a4640", 3, ORANGE)
text(X(0), Y(80), "front", 22, DIM)
def tag(v, u, t, side, ty):
    a = X(u); b = 1390 if side < 0 else 1730
    o.append(f'<path d="M{a},{Y(v)} L{b},{ty - 7}" stroke="{WINE}" stroke-width="2" fill="none"/>'); dot(a, Y(v), 4, WINE)
    text(b - 8 if side < 0 else b + 8, ty, t, 22, a="end" if side < 0 else "start")
tag(25, 0, "front pack", 1, 1260); tag(-27, -10, "front switch", 1, 1330); tag(-42, -10, "rear switch", 1, 1400); tag(-68, -16, "BACK board", 1, 1500)
tag(40, 25, "motor", -1, 1260); tag(-5, 30, "flip servo", -1, 1330); tag(-52, 0, "rear pack", -1, 1430); tag(-68, 16, "FRONT board", -1, 1510)
o.append("</svg>")
open("wiring.svg", "w").write("\n".join(o))
