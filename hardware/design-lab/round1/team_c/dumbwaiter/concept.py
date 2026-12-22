"""DUMBWAITER. A phone that rides up and down two thin rods, with a tipping tray at its feet."""
import math
import sketch, kit
from kit import box, cyl_x, cyl_y, cyl_z, extrude_xz, union, slab
TEAM, NAME = "Team C", "Dumbwaiter"
TAGLINE = "The face is a lift. It comes down to the floor for what you give it and carries it up to where it is wanted"

BLUE, SUN, DARK, STEEL, SERVO = "#24426f", "#f4b52e", "#25272b", "#c3c7cc", "#7d8794"
ROD_Y, TOP_Z = 55.0, 372.0
WX, WY, WR = 48.0, 94.0, 30.0            # driven wheels
RX, RR = -138.0, 24.0                    # rear omni wheel
HX, TRAY = 40.0, 58.0                    # tray hinge and tray length
BLOCK = 34.0


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    return slab(x1 - x0, y1 - y0, r, z0, z1, (x0 + x1) / 2, (y0 + y1) / 2)


def block(x, z, tilt=0.0):
    b = slab(BLOCK, BLOCK, 3, 0, BLOCK)
    return b.rotate([0, tilt, 0]).translate([x, 0, z])


def pose(h=0.0, nod=-8.0, tip=0.0, drive=0.0, give=None, slide=0.0, placed=0.0, tower=0, tower_x=250.0, gaze=(0.0, 0.0), blink=0.0, **_):
    """h: height of the tray over its lowest place, 0 to 205. nod: phone tilt, negative looks up. tip: tray angle.
    give: a block on the tray, mm above it. slide, placed: 0 to 1, down the tray and onto the tower."""
    p = sketch.Pose()
    G = lambda m: m.translate([drive, 0, 0])
    C = lambda m: m.translate([drive, 0, h])
    # ---- the base: a slim cross-beam, two horns for the wheels, a long narrow box behind that holds the weight
    beam = rounded_box(-24, 10, -68, 68, 14, 34, 6) + union([rounded_box(-24, 66, a, b, 14, 43, 8) for a, b in ((-84, -58), (58, 84))]) - union([box(27, 60, a, b, 22.5, 60) for a, b in ((-79, -57), (57, 79))])
    tail = rounded_box(-112, -16, -36, 36, 12, 52, 10) - rounded_box(-109.5, -24, -33.5, 33.5, 14.5, 49.5, 7)
    fork = union([rounded_box(-146, -104, a, b, 16, 34, 2.9) for a, b in ((-20, -14), (14, 20))])
    sockets = union([cyl_z(0, y, 14, 43, 17, 40) for y in (-ROD_Y, ROD_Y)])
    rods = union([cyl_z(0, y, 18, TOP_Z, 8, 32) for y in (-ROD_Y, ROD_Y)])
    p.add("base", G(beam + tail + fork + sockets - rods), BLUE)
    st, _n = kit.studs(10, 8, 52, -68, 0)
    p.add("studs", G(st), BLUE)
    p.add("rods", G(rods), STEEL, 2 * 45)
    bar = rounded_box(-26, 9, -66, 66, TOP_Z - 13, TOP_Z + 2, 17) - rounded_box(-18, 1, -42, 42, TOP_Z - 20, TOP_Z + 10, 9)
    p.add("top bar", G(bar), BLUE)
    p.add("battery", G(kit.battery_4aa().translate([-79, 0, 14.5])), "#54585f", 105)
    p.add("board", G(kit.board_pico().translate([-75, 0, 33])), "#2f7d5b", 45)
    for s in (-1, 1):
        t = lambda m: m if s > 0 else m.mirror([0, 1, 0])
        p.add("wheel", G(t(sketch.wheel(WR, 9) - cyl_y(0, 0, 1, 9, 44, 48) + cyl_y(0, 0, -4, 3.5, 16, 32) + union([box(-3, 3, -3, 2, 5, 25).rotate([0, a, 0]) for a in range(0, 360, 60)])).rotate([0, math.degrees(drive / WR), 0]).translate([WX, s * WY, WR])), DARK, 9)
        p.add("drive servo", G(t(sketch.servo().rotate([-90, 0, 0]).translate([WX - 5.6, WY - 24, WR]))), SERVO, 10)
        p.add("cord", G(union([cyl_z(-12, s * ROD_Y, h + 100, TOP_Z - 2, 1.6, 10), cyl_z(-23, s * ROD_Y, 34, TOP_Z - 2, 1.6, 10)])), DARK, 1)
        p.add("pulley", G(cyl_y(-17.5, TOP_Z + 1, s * ROD_Y - 3, s * ROD_Y + 3, 13, 32)), STEEL, 2)
    p.add("winch shaft", G(cyl_y(-19, 41, -62, 62, 5) + union([cyl_y(-19, 41, y - 5, y + 5, 11) for y in (-ROD_Y, ROD_Y)])), STEEL, 14)
    p.add("winch servo", G(sketch.servo().rotate([-90, 0, 0]).rotate([0, 90, 0]).translate([-33, 14, 33]) ^ box(-40, -26, -30, 30, 15, 49)), SERVO, 10)
    rear = union([cyl_y(0, 0, -11, 11, 2 * RR - 9, 40)] + [cyl_y(0, 0, y0, y0 + 9, 2 * RR, 40) - union([cyl_x(0, 0, -99, 99, 4)]) for y0 in (-10.5, 1.5)])
    p.add("omni wheel", G(rear.translate([RX, 0, RR])), DARK, 30)
    # ---- the lift: two sliders joined behind the phone, side arms that carry the tray
    slide_b = union([rounded_box(-10, 10, y - 9, y + 9, 40, 100, 5) for s, y in ((1, ROD_Y), (-1, -ROD_Y))]) - union([cyl_z(0, y, 30, 110, 8.4, 32) for y in (-ROD_Y, ROD_Y)])
    yoke = rounded_box(-10, -3, -48, 48, 40, 62, 2) + rounded_box(-26, -4, 4, 46, 50, 80, 4)
    side = extrude_xz([[(HX + 6, 0), (HX + 8, 16), (18, 82), (0, 82), (0, 44), (HX - 6, 6), (HX - 6, 0)]], 46.2, 50.2)
    side = side + side.mirror([0, 1, 0])
    p.add("lift", C((slide_b + yoke + side).translate([0, 0, 4])), SUN)
    p.add("tray servo", C(sketch.servo().rotate([90, 0, 0]).translate([20, -60, 72]) ^ box(6, 34, -80, -48, 60, 84)), SERVO, 12)
    p.add("tray servo pod", C(rounded_box(6, 34, -66, -46.2, 62, 82, 5)), SUN)
    p.add("tray link", C(union([kit.hull([(x + i, y, z + j) for x, z in ((24, 71), (HX + 12, 11)) for i in (-1.5, 1.5) for j in (-1.5, 1.5) for y in (-53.5, -51)])])), DARK, 2)
    tray = box(0, TRAY, -45, 45, 0, 2.4) + union([extrude_xz([[(0, 0), (TRAY - 8, 0), (TRAY - 16, 9), (0, 14)]], a, b) for a, b in ((-45, -42.5), (42.5, 45))])
    tray = tray - extrude_xz([[(TRAY - 9, 2.5), (TRAY + 1, 0.7), (TRAY + 1, 3)]], -50, 50)
    T = lambda m: C(m.rotate([0, tip, 0]).translate([HX, 0, 1.0]))
    p.add("tray", T(tray), SUN)
    # ---- the phone in its cradle; it nods about a line 45 mm above its lower edge
    N = lambda m: C(m.rotate([0, nod, 0]).translate([4, 0, 58]))
    cradle = box(4, 27, -45, 45, -49, -46) + box(3, 6, -45, 45, -49, 6)
    for q in (-1, 1):
        a, b = sorted((q * 42.4, q * 45.4)); c, d = sorted((q * 39, q * 45.4))
        cradle = cradle + box(3, 19, a, b, -49, 12) + box(15.4, 19, c, d, -49, 12)
    p.add("cradle", N(cradle), SUN)
    p.add("nod servo", C(sketch.servo().rotate([-90, 0, 0]).translate([-16, 24, 64]) ^ box(-28, -4, 4, 45, 45, 80)), SERVO, 12)
    p.phone(lambda m: N(m.translate([6.1, 0, -45.9])), gaze=gaze, blink=blink)
    # ---- the things it handles
    if give is not None:
        u = 30 + (TRAY - 30 + 6) * slide
        a = math.radians(tip)
        x0, z0 = HX + u * math.cos(a) + 2.4 * math.sin(a), 1 + h - u * math.sin(a) + 2.4 * math.cos(a) + give
        x, z = drive + x0, z0
        x, z, ang = x + (tower_x - x) * placed, z + (tower * BLOCK - z) * placed, tip * (1 - placed)
        p.add("block", block(x, z, ang), "#cf5a3c", 0.0)
    for k in range(int(tower)):
        p.add("tower", block(tower_x + (0, 2, -1.5, 1)[k % 4], k * BLOCK), ("#d9b98c", "#8fb0a0")[k % 2], 0.0)
    p.touch((drive + WX, WY), (drive + WX, -WY), (drive + RX, 10), (drive + RX, -10))
    return p


SHOTS = [("Up: carrying a block to where it is wanted", dict(h=165, nod=4, give=0.0, gaze=(0.2, -0.5))),
         ("Down: low, steady, looking up at you", dict(h=0, nod=-20, gaze=(0, 0.6))),
         ("The tray tips: one more on the tower", dict(h=172, nod=10, tip=27, give=0.0, slide=0.4, tower=4, tower_x=106.0, gaze=(0, -0.8))),
         ]
T = dict(tower=4, tower_x=244.0)
CLIP = [(0.0, dict(T, h=0.0, nod=-20.0, give=70.0, gaze=(0, 0.6))),
        (0.5, dict(T, h=0.0, nod=-14.0, give=0.0, gaze=(0, -0.4))),                       # you put a block on its tray
        (0.8, dict(T, h=0.0, nod=-4.0, give=0.0, gaze=(0, -0.8))),
        (1.4, dict(T, h=0.0, nod=-4.0, give=0.0, drive=84.0, gaze=(0, 0.0))),            # it goes to the tower while low
        (2.3, dict(T, h=172.0, nod=6.0, give=0.0, drive=84.0, gaze=(0, -0.6))),          # rises until it can see over it
        (2.7, dict(T, h=172.0, nod=12.0, give=0.0, drive=134.0, gaze=(0, -0.9))),
        (3.1, dict(T, h=172.0, nod=12.0, give=0.0, drive=134.0, tip=27.0, slide=0.0, gaze=(0, -0.9))),
        (3.3, dict(T, h=172.0, nod=12.0, give=0.0, drive=134.0, tip=27.0, slide=1.0, gaze=(0, -0.9))),
        (3.5, dict(T, h=172.0, nod=12.0, give=0.0, drive=134.0, tip=27.0, slide=1.0, placed=1.0, gaze=(0, -0.9))),
        (4.0, dict(T, h=172.0, nod=0.0, give=0.0, drive=70.0, tip=0.0, slide=1.0, placed=1.0, gaze=(0, -0.4))),
        (4.5, dict(T, h=30.0, nod=-20.0, give=0.0, drive=70.0, slide=1.0, placed=1.0, gaze=(0, 0.8))),     # drops down to admire it
        (4.7, dict(T, h=30.0, nod=-20.0, give=0.0, drive=70.0, slide=1.0, placed=1.0, gaze=(0, 0.8), blink=1.0)),
        (4.9, dict(T, h=30.0, nod=-20.0, give=0.0, drive=70.0, slide=1.0, placed=1.0, gaze=(0, 0.8), blink=0.0)),
        (5.6, dict(T, h=0.0, nod=-16.0, give=0.0, drive=70.0, slide=1.0, placed=1.0, gaze=(0.8, 0.2)))]
VIEW = (-40, 13)
