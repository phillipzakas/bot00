"""Draws wiring_detail.svg: the Slab prototype from above, to scale, with every wire on its route and the length each one needs.
Sizes as in gen_slab.py; sockets read off the owner's photos and Bambu Lab's drawing. Routes are points (x forward, y left, z up) in mm.
Run: python3 wiring_detail.py, then photograph wiring_detail.svg with Chrome (headless, --window-size=2600,3480 --screenshot=wiring_detail.png)."""
import math

INK, PAPER, BOARD, SOCK, GOLD, DIM = "#1b1b1d", "#f1ece0", "#1d1e21", "#e9e2cf", "#c9a55a", "#6e695f"
RED, BLACK, ORANGE, BROWN, WINE, PACK, GREY = "#cf2e2e", "#111111", "#ee8a1d", "#7a4526", "#6d1a28", "#2456a6", "#5d5b55"
W, H, S = 2600, 3480, 10.0
CX, CY = 650, 1120
X = lambda y: CX - S * y
Y = lambda x: CY - S * x
o = []


def rect(x, y, w, h, f, r=6, s="none", sw=3, op=1):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" opacity="{op}"/>')


def text(x, y, t, size=34, f=INK, a="middle", w=400):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{f}" text-anchor="{a}" font-weight="{w}">{t}</text>')


def part(x0, x1, y0, y1, f, r=6, s="none", sw=3, op=1):
    rect(X(max(y0, y1)), Y(max(x0, x1)), S * abs(y1 - y0), S * abs(x1 - x0), f, r, s, sw, op)


def line(p, c, w):
    o.append('<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in p) + f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')


def beside(p, d):
    """The same path, d to its side: keeps the wires of one lead parallel round corners."""
    r = []
    for i, (x, y) in enumerate(p):
        n = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(p):
                u, v = p[b][0] - p[a][0], p[b][1] - p[a][1]; q = math.hypot(u, v) or 1; n.append((-v / q, u / q))
        if len(n) == 2:
            k = 1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]; k = max(k, .5); r.append((x + d * (n[0][0] + n[1][0]) / k, y + d * (n[0][1] + n[1][1]) / k))
        else:
            r.append((x + d * n[0][0], y + d * n[0][1]))
    return r


def lead(p, colours, band=PAPER, gap=8, w=6):
    p = [q for i, q in enumerate(p) if i == 0 or math.dist(q, p[i - 1]) > 1]
    line(p, band, gap * len(colours) + 8)
    for i, c in enumerate(colours):
        line(beside(p, gap * (i - (len(colours) - 1) / 2)), c, w)


def number(x, y, n, f=WINE):
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="{f}" stroke="#fff" stroke-width="4"/>'); text(x, y + 11, n, 32, "#fff", w=700)


BAND = {"1": "#7fc4bd", "2": "#f0cf62", "3": "#a9cf7a", "4": "#c3a3dc"}
mir = lambda p: [(x, -y, z) for x, y, z in p]
R1 = [(3.4, 26, 32), (0, 26, 47), (0, 22.5, 47), (-47, 22.5, 48), (-47, 22.5, 60), (-50, 37, 68), (-66.2, 37, 69), (-66.2, 34.4, 69)]
R2 = [(3.4, -24, 32), (.8, -24, 47), (.8, -19.5, 47), (-46, -19.5, 48), (-46, -29, 66), (-48.6, -29, 66), (-48.6, 1.2, 66), (-66.2, 1.2, 69), (-66.2, 2.7, 69)]
R3 = [(-3.4, 24, 32), (-1.5, 24, 47), (-1.5, 19.5, 47), (-46, 19.5, 48), (-46, 29, 66), (-48.6, 29, 66), (-48.6, -1.2, 66), (-66.2, -1.2, 69), (-66.2, -2.7, 69)]
R4 = [(-3.4, -26, 32), (-1.5, -26, 47), (-1.5, -22.5, 47), *mir(R1)[3:]]
R5 = [(1.5, 19, 64), (5, 19, 62), (5, 11, 66), (-35.5, 11, 66), (-35.5, 25.5, 72), (-61, 25.5, 84), (-65, 22.7, 86), (-68, 22.7, 86), (-73.6, 22.7, 78)]
R6 = [(1.5, -19, 64), (5, -19, 62), (5, -8, 66), (-47.6, -8, 72), (-47.6, 11, 76), (-61, 11, 84), (-65, 14.1, 86), (-68, 14.1, 86), (-73.6, 14.1, 78)]
R7 = [(1, 0, 38), (-.6, 0, 47), (-.6, -18.5, 47), (-22, -18.5, 48), (-22, -24, 60), (-27, -24, 60), (-27, -17, 60)]
R8 = [(-5, 0, 38), (-3.4, 0, 47), (-3.4, 18.5, 47), (-37, 18.5, 48), (-37, 23.5, 60), (-42, 23.5, 60), (-42, 17, 60)]
R9 = [(-27, 17, 60), (-27, 29.5, 62), (-47.4, 29.5, 72), (-47.4, 18.5, 73), (-51, 18.5, 71)]
R10 = [(-42, -17, 60), (-42, -24.5, 62), (-47.4, -24.5, 72), (-47.4, -18.5, 73), (-51, -18.5, 71)]
long = lambda p: sum(math.dist(a, b) for a, b in zip(p, p[1:]))
flat = lambda p: [(X(y), Y(x)) for x, y, z in p]
under = lambda p: [q for q in p if q[2] < 52]
over = lambda p: p[max(i for i, q in enumerate(p) if q[2] < 52):] if any(q[2] < 52 for q in p) else p

o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica Neue, Helvetica, Arial, sans-serif">')
rect(0, 0, W, H, PAPER, 0)
text(60, 86, "Slab wiring in detail", 60, a="start", w=700)
text(60, 134, "From above, to scale, the robot's front at the top. Phone, cradle and gears are left out. The numbers match the list below.", 32, DIM, "start")


def board(cx, top, k, servos, name, big=False):
    """The board with its power plug at the top; k pixels per mm; cx its middle."""
    q = lambda v: cx + v * k                                                    # to the right of the middle
    v = lambda d: top + d * k                                                   # back from the power-plug edge
    f = lambda n: n * k / 20 if big else n
    rect(q(-14.5), top, 29 * k, 30 * k, BOARD, 1.6 * k, GOLD, 2)
    for a in (-11.6, 11.6):
        for b in (2.9, 27.1):
            o.append(f'<circle cx="{q(a):.1f}" cy="{v(b):.1f}" r="{1.7 * k:.1f}" fill="{PAPER}" stroke="{GOLD}" stroke-width="{.8 * k:.1f}"/>')
    rect(q(-4.9), v(-3), 9.8 * k, 8.6 * k, SOCK, 4)
    for s, m, d in ((-1, "M1", "D1"), (1, "M2", "D2")):
        for at, t, h, c in ((12.7, m, 4.4, SOCK), (18.8, d, 5.4, GREY)):
            rect(q(-14.5) if s < 0 else q(10.3), v(at - h / 2), 4.2 * k, h * k, c, 3)
            text(q(s * 12.4), v(at) + (14 if big else 9), t, 40 if big else 26, INK if c == SOCK else "#e4dfd2", w=700)
    for b0, names in ((-6.8, ("S4", "S3")), (1.8, ("S2", "S1"))):
        for r, n in enumerate(names):
            live = servos and r
            for i, c in enumerate((BROWN, RED, ORANGE)):
                rect(q(b0 + 2.54 * i - 1.05), v(17.5 + 2.6 * r - 1.05), 2.1 * k, 2.1 * k, c if live else "#8b8a85", 2)
    return q, v


def joint(p0, p1):
    """A Dupont pair, 30 mm long: sockets (board's side, lighter) and pins (motor's side)."""
    (x0, y0), (x1, y1) = p0, p1; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for (a, b), (c, d), f in (((x0, y0), (mx, my), "#b0465a"), ((mx, my), (x1, y1), WINE)):
        rect(min(a, c) - (13 if a == c else 0), min(b, d) - (13 if b == d else 0), abs(a - c) or 26, abs(b - d) or 26, f, 5, "#fff", 2)


def twisted(p, x):
    """Switch to board: the pair crosses over once at x, on its long straight part. The plugs only fit one way round, so the wire does this by itself."""
    y = p[1][1]; a, b = X(y), Y(x)
    lead([*flat(p[:2]), (a, b)], (BLACK, RED)); lead([(a, b + 16), *flat(p[2:])], (RED, BLACK)); line([(a, b), (a, b + 16)], PAPER, 24)
    line([(a + 4, b), (a - 4, b + 16)], BLACK, 6); line([(a - 4, b), (a + 4, b + 16)], RED, 6)


def view(cx, motors):
    global CX
    CX = cx; faint = .28
    text(cx, 206, "Motor leads" if motors else "Power and servo leads", 46, WINE, w=700)
    text(cx, 250, "seen through the tray, servos and switches" if motors else "on top of the tray; the packs hang below it", 32, DIM)
    for s in (1, -1):
        for x in (58, -58):
            part(x - 32.5, x + 32.5, s * 39.5, s * 58, "#bdb7a9", 20); text(X(s * 49), Y(x), "wheel", 30, "#fff")
        part(-77, 77, s * 34, s * 37, "#8d887c", 4)
        for f in (1, -1):
            part(f * 22, f * 72, s * 15.4, s * 34, "#34353a", 14, op=1 if motors else faint); part(f * 3.4, f * 24, s * 15.6, s * 33.6, "#8f9396", 26, "#6b6f72", op=1 if motors else faint)
    part(1, 52, -7.65, 7.65, PACK, 18, op=faint if motors else 1); part(-56, -5, -7.65, 7.65, PACK, 18, op=faint if motors else 1)
    if not motors:
        text(cx, Y(30), "front", 34, "#fff", w=700); text(cx, Y(26), "pack", 34, "#fff", w=700); text(cx, Y(-11), "rear", 34, "#fff", w=700); text(cx, Y(-15), "pack", 34, "#fff", w=700)
        lead(flat(under(R7)), (RED, BLACK)); lead(flat(under(R8)), (RED, BLACK))
    for x0, x1, y0, y1 in ((-20, 60, -13, 13), (-84, -48, -36, 36), (-48, -20, -18, 18), (-16, -4, 13, 33), (-16, -4, -13, -33), (50, 62, 13, 33), (50, 62, -13, -33)):
        part(x0, x1, y0, y1, "#cfc5ad", 4, op=.35)
    for x, n in ((-27, "front switch"), (-42, "rear switch")):
        part(x - 7, x + 7, -17, 17, "none" if motors else BOARD, 8, "#8d887c" if motors else "none", 3)
        if motors:
            text(cx, Y(x) + 10, n, 28, DIM); continue
        for s in (1, -1):
            part(x - 5.2, x + 2.8, s * 9.5, s * 17, SOCK, 5)
        part(x - 4.6, x + 1.6, -4, 4, "#c9c9cc", 4); part(x - 3.4, x + .4, .4, 3.2, INK, 3); text(X(1.5), Y(x + 3.2), n, 24, "#fff", w=700)
    for s, serv, n in ((1, not motors, "FRONT board"), (-1, False, "BACK board")):
        board(X(s * 18.5), Y(-53.5), S, serv, n); text(X(s * 18.5), Y(-88), n, 36, INK, w=700)
    for s, n in ((1, "Left"), (-1, "Right")):
        part(-21.7, 1.3, s * 15, s * 42, "none" if motors else "#4a4640", 8, ORANGE, 4)
        if not motors:
            part(-7, -3, s * 42, s * 47, "#d8d3c6", 4); text(X(s * 28.5), Y(-9), n, 34, "#fff", w=700); text(X(s * 28.5), Y(-12.8), "flip servo", 32, "#fff")
    if motors:
        for s, n in ((1, "left"), (-1, "right")):
            text(X(s * 24.7), Y(46), "Front", 34, "#fff", w=700); text(X(s * 24.7), Y(42), n, 34, "#fff")
            text(X(s * 50.8), Y(-9), f"Back {n}", 32, INK, w=700); text(X(s * 50.8), Y(-12.6), "motor", 32)
            line([(X(s * 48), Y(-13.6)), (X(s * 31), Y(-27))], INK, 3); o.append(f'<circle cx="{X(s * 31)}" cy="{Y(-27)}" r="8" fill="#fff"/>')
        for p, k in ((R1, "1"), (R4, "4"), (R3, "3"), (R2, "2")):
            lead(flat(p), (BLACK, BLACK), BAND[k])
        for s in (1, -1):
            joint((X(s * 22.5), Y(-44)), (X(s * 22.5), Y(-14))); joint((X(s * 2.6), Y(-48.6)), (X(s * 28.6), Y(-48.6)))
        for (x, y), n in (((5.5, 29.5), 1), ((5.5, -20), 2), ((-6.4, 16.2), 3), ((-6, -29), 4)):
            number(X(y), Y(x), n)
    else:
        lead(flat(over(R8)), (RED, BLACK)); lead(flat(over(R7)), (RED, BLACK)); twisted(R10, -44); twisted(R9, -41)
        for p, c in ((R6, 14.1), (R5, 22.7)):
            lead(flat(p[:-1]), (ORANGE, RED, BROWN))
            for i, col in enumerate((BROWN, RED, ORANGE)):
                g = 2.54 * (1 - i); line([(X(c) - 8 + 8 * i, Y(-68)), (X(c + g), Y(-70.4)), (X(c + g), Y(-73.9))], col, 6)
        for (x, y), n in (((5, 15), 5), ((5, -13.5), 6), ((-.6, -13.5), 7), ((-3.4, 13.5), 8), ((-35, 29.5), 9), ((-44, -26), 10)):
            number(X(y), Y(x), n)


view(650, True); view(1950, False)
line([(1300, 180), (1300, 2070)], "#cfc7b4", 4); line([(60, 2160), (2540, 2160)], "#cfc7b4", 4)
text(650, 2070, "Dark red bars: Dupont pairs, 30 mm long", 34, WINE, w=700); text(650, 2116, "Boards 2 mm outward: 8 mm between them for the plugs of 2 and 3", 32, INK)
text(1950, 2070, "Red is +, black is −. Red ends on the right of each board's plug.", 34, WINE, w=700); text(1950, 2116, "7 and 8 come up through the openings beside the switches", 32, INK)

# ---- close-ups
PX = 40
text(PX + 20, 2240, "FRONT board, close up", 44, a="start", w=700); text(PX + 20, 2284, "Its lettering is upside down from here", 32, DIM, "start")
k = 17; bx, by = 640, 2420
q = lambda a: bx + a * k
lead([(q(-1.3), by - 100), (q(-1.3), by - 46)], (BLACK,)); lead([(q(1.3), by - 100), (q(1.3), by - 46)], (RED,))
board(bx, by, k, True, "", True)
text(q(0), by + 2.4 * k, "power", 34); text(q(-3.6), by + 8.8 * k, "−", 60, "#fff", w=700); text(q(3.6), by + 9 * k, "+", 60, "#fff", w=700)
text(q(-7), by - 42, "black", 34, INK, "end", 700); text(q(7), by - 42, "red, from switch 9", 34, RED, "start", 700)
text(q(-17), by + 12.7 * k - 8, "1  front left motor", 36, a="end", w=700); text(q(-17), by + 12.7 * k + 32, "either way round", 32, DIM, "end")
text(q(17), by + 12.7 * k - 8, "2  front right motor", 36, a="start", w=700); text(q(17), by + 12.7 * k + 32, "either way round", 32, DIM, "start")
text(q(-17), by + 18.8 * k + 12, "empty (lights)", 32, DIM, "end"); text(q(17), by + 18.8 * k + 12, "empty (lights)", 32, DIM, "start")
for b0, up, dn in ((-6.8, "S4", "S3"), (1.8, "S2", "S1")):
    for i, t in enumerate("GVS"):
        text(q(b0 + 2.54 * i), by + 15.6 * k, t, 32, "#fff", w=700)
    e = -9.2 if b0 < 0 else 9.4
    text(q(e), by + 17.5 * k + 8, up, 24, "#a9a59a"); text(q(e), by + 20.1 * k + 10, dn, 26, "#ffb35c", w=700)
for b0, c, xx, t, n in ((-6.8, (BROWN, RED, ORANGE), -9.5, "5  left servo into S3", "end"), (1.8, (BROWN, RED, ORANGE), 9.5, "6  right servo into S1", "start")):
    for i, col in enumerate(c):
        line([(q(b0 + 2.54 * i), by + 21 * k), (q(b0 + 2.54 * i), by + 33 * k)], PAPER, 16); line([(q(b0 + 2.54 * i), by + 21 * k), (q(b0 + 2.54 * i), by + 33 * k)], col, 9)
    text(q(xx), by + 33 * k + 6, t, 36, a=n, w=700)
text(bx, by + 36.2 * k, "brown = G, ground;  red = V, 5 volts;  orange = S, signal", 34)
text(bx, by + 38.8 * k, "BACK board: the same, back left motor (3) on M1, back right (4) on M2, no servos", 32, DIM)

y0 = 3270
text(PX + 20, y0, "Motor lead with its Dupont pair", 44, a="start", w=700)
yy = y0 + 110
for d in (-9, 9):
    line([(PX + 100, yy + d), (PX + 340, yy + d)], BLACK, 6); line([(PX + 780, yy + d), (PX + 1000, yy + d)], BLACK, 6)
rect(PX + 30, yy - 32, 76, 64, SOCK, 6, INK); rect(PX + 340, yy - 36, 200, 72, "#8c2436", 6); rect(PX + 580, yy - 36, 200, 72, WINE, 6)
for d in (-15, 15):
    rect(PX + 540, yy + d - 5, 40, 10, GOLD, 2)
rect(PX + 1000, yy - 52, 150, 104, "#34353a", 14)
text(PX + 440, yy + 12, "sockets", 34, "#fff", w=700); text(PX + 680, yy + 12, "pins", 34, "#fff", w=700); text(PX + 1075, yy + 12, "motor", 34, "#fff")
text(PX + 100, yy + 76, "into M1 / M2", 30, DIM); text(PX + 225, yy - 50, "half kit cable, 50 mm", 30, DIM); text(PX + 560, yy + 76, "tape round the joint", 30, DIM); text(PX + 890, yy - 50, "motor's lead", 30, DIM)

PX = 1340; y0 = 2240
text(PX + 20, y0, "Every lead", 44, a="start", w=700); text(PX + 1150, y0, "route needs", 32, DIM, "end")
rows = [("1", "Front left motor", "FRONT board, M1", R1), ("2", "Front right motor", "FRONT board, M2", R2), ("3", "Back left motor", "BACK board, M1", R3), ("4", "Back right motor", "BACK board, M2", R4),
        ("5", "Left flip servo", "FRONT board, S3", R5), ("6", "Right flip servo", "FRONT board, S1", R6), ("7", "Front pack", "front switch", R7), ("8", "Rear pack", "rear switch", R8),
        ("9", "Front switch", "FRONT board, power", R9), ("10", "Rear switch", "BACK board, power", R10)]
for i, (n, a, b, p) in enumerate(rows):
    y = y0 + 64 + 62 * i
    if i % 2 == 0:
        rect(PX + 10, y - 42, 1150, 60, "#e6dfcd", 6)
    if n in BAND:
        rect(PX + 24, y - 36, 48, 48, BAND[n], 24)
    number(PX + 48, y - 12, n); text(PX + 100, y, a, 36, a="start", w=700); text(PX + 480, y, "to " + b, 36, a="start")
    mm = int(math.ceil(long(p) / 5) * 5); text(PX + 1150, y, f"{mm} mm", 36, a="end", w=700); print(n, a, "->", b, mm, "mm")
y = y0 + 64 + 62 * 10 + 20
for t, c in (("Leads 1 to 4: motor lead and half cable give about 160 mm (read off photos).", INK), ("Servo leads are longer than needed: fold the rest and tie it to the tray.", INK),
             ("Pack leads were not measured: try 7 and 8 before you tie the packs down.", INK), ("The two boards share no wire. Never join the packs.", WINE), ("Both switches OFF while you plug anything in.", WINE)):
    text(PX + 20, y, t, 33, c, "start", 700 if c == WINE else 400); y += 50
o.append("</svg>")
open("wiring_detail.svg", "w").write("\n".join(o))
