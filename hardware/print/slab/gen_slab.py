#!/usr/bin/env python3
"""Tacet Slab, printable prototype: iPhone 17 Pro Max (no case) that flips up, on four mecanum wheels. Sizes in mm.
+x forward, +y left, +z up, floor at z = 0. Bought parts are drawn from makers' figures and common sizes, NOT from the owner's own
parts: print slab_test_first.stl before the rest. All parts print flat, without supports, in PETG; saved 0.38% larger along the bed.
Run: python gen_slab.py [--picture]     (needs manifold3d trimesh numpy; the picture also mujoco pillow)"""
import itertools, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "design-lab"), os.path.join(HERE, "..", "..", "design-lab", "round7")]
import kit
from kit import box, cyl_x, cyl_y, cyl_z, hull, union
from common import mecanum, WWID

# ---- bought parts
SHAFT_X, AZ = 61.0, 32.5                      # wheel axles, front and back
UPS = (90.0, 42.1, 32.3)                      # two-cell UPS with its USB socket, measured by the owner
SV_L, SV_W, SV_TAB, SV_OFF = 23.0, 12.4, 18.5, 5.9      # MG90S: case, bottom to underside of the tabs, shaft from the middle
# ---- printed parts
HALF, WALL, END = 47.0, 3.0, 76.0             # tub: half width, wall, half length
Z0, FLOOR, TUB = 18.4, 2.4, 65.6              # tub: underside, floor, top edge
DECK = 68.0                                   # top of the deck
HX, HZ = -5.0, 76.3                           # the hinge: both flip servos' shafts
TABY = 45.0                                   # plane the servo tabs stand on
ARM0, ARM1 = 58.5, 62.5                       # the tray's arms
PZ, PH, PL = 12.5, 78.8, 82.1                 # phone pocket: bottom edge above the hinge, height, half length
BACK, TRAY_T, LIP = -3.5, 2.0, 7.2            # phone's back plane, tray thickness, front of the lip
CTOP, CX0, CX1 = 85.0, -92.0, -18.0           # rear cover
POSTS = [(-70, 40), (-70, -40), (-50, 40), (-50, -40)]
DECK_ONLY = [(70, 40), (70, -40)]
ASLEEP, UP, DOWN = 180, 76, 120


def both(m):
    return m + m.mirror([0, 1, 0])


def turn(m, up):
    return m.rotate([0, up - 90.0, 0]).translate([HX, 0, HZ])


def motor(s, front):
    m = box(-26, 11, -9.4, 9.4, -11.25, 11.25) + (cyl_x(0, 0, -59, -26, 22.5, 32) ^ box(-60, 0, -9.4, 9.4, -12, 12))
    m = m if front else m.rotate([0, 0, 180])
    sh = cyl_y(0, 0, *sorted((s * 9.4, s * 18.4)), 5.4)
    return (m + sh).translate([SHAFT_X if front else -SHAFT_X, s * (HALF - WALL - 9.4 - .1), AZ])


def servo():
    """Left flip servo in place: shaft along +y on the hinge."""
    c, y0 = HX - SV_OFF, TABY - SV_TAB
    s = box(c - SV_L / 2, c + SV_L / 2, y0, y0 + 22.7, HZ - SV_W / 2, HZ + SV_W / 2) + box(c - 16.3, c + 16.3, TABY, TABY + 2.6, HZ - 6, HZ + 6)
    horn = cyl_y(HX, HZ, y0 + 29.5, ARM0, 7, 24) + box(HX - 18, HX, ARM0 - 1.6, ARM0, HZ - 2.5, HZ + 2.5)
    return s + cyl_y(HX, HZ, y0 + 22, y0 + 27, 11.8, 32) + cyl_y(HX, HZ, y0 + 27, y0 + 31, 4.8, 24), horn


def phone():
    return kit.phone_solid(kit.PHONE_17PM, rounded=True).rotate([-90, 0, 0]).translate([BACK, -81.7, PZ + .4 + 39.0])


def wall_cuts():
    """Motor holes in the left wall. Slots, because makers put the screw holes and the small peg in different places."""
    r = []
    for sx in (-1, 1):
        x = sx * SHAFT_X
        r.append(cyl_y(x, AZ, HALF - 9, HALF + 9, 14, 48))
        pill = lambda a, b, z, d: kit.Manifold.batch_hull([cyl_y(x - sx * a, z, HALF - 9, HALF + 9, d, 24), cyl_y(x - sx * b, z, HALF - 9, HALF + 9, d, 24)])
        r.append(pill(7, 14, AZ, 5.5))
        r += [pill(16, 25, AZ + sz * 8.75, 3.4) for sz in (-1, 1)]
    return union(r)


def tub():
    c = 2.0
    s = kit.Manifold.batch_hull([box(-END + c, END - c, -HALF + c, HALF - c, Z0, TUB), box(-END, END, -HALF + c, HALF - c, Z0 + c, TUB), box(-END + c, END - c, -HALF, HALF, Z0 + c, TUB)])
    s -= box(-END + WALL, END - WALL, -HALF + WALL, HALF - WALL, Z0 + FLOOR, 99)
    for x, y in POSTS + DECK_ONLY:            # screw bosses growing out of the side walls at 45 degrees
        o = 1 if y > 0 else -1
        a, b = sorted((y - o * 4, o * (HALF - 1)))
        s += kit.Manifold.batch_hull([box(x - 4, x + 4, a, b, 56, TUB), box(x - 4, x + 4, *sorted((o * (HALF - 1.2), o * (HALF - 1))), 45.5, TUB)])
        s -= cyl_z(x, y, 53, 99, 2.8, 24)
    s -= both(wall_cuts())
    # the UPS lies between the motors against the rear wall
    f = Z0 + FLOOR
    s += both(union([box(x, x + 14, 21.7, 23.4, f - .5, f + 8) for x in (-66, -8)])) + box(18.6, 21, -16, 16, f - .5, f + 14)
    s -= both(union([box(x, x + 7, 22.0, 25.0, 0, f + 1) for x in (-46, -20)]))              # strap slots
    s -= box(-99, -END + WALL + 1, -20, 20, f + 1.5, 51.5)                                       # rear window: charging socket and lights
    s -= box(-99, -END + WALL + 1, 19.6, 33.0, 54.6, 63.4)                                       # small rocker switch, 13.4 x 8.8 cut-out
    return s


def deck():
    s = kit.slab(2 * END, 2 * HALF, 3, TUB, DECK)
    for x, y in POSTS + DECK_ONLY:
        s -= cyl_z(x, y, 0, 99, 3.4, 24)
    s -= kit.slab(18, 44, 3, 0, 99, -57, 0) + kit.slab(30, 34, 3, 0, 99, -14, 0)                 # wires
    s -= both(union([cyl_z(HX + dx, y, 0, 99, 3.4, 24) for dx in (-34, -27) for y in (33.5,)]))
    return s


def bracket():
    """Holds the left MG90S lying on its side; two M3 screws in slots, so it slides 4 mm in or out to meet the arm."""
    c = HX - SV_OFF
    s = box(HX - 38, HX + 9, TABY - 20, TABY, DECK, DECK + 2)
    s += box(c - 18, c - SV_L / 2 - .4, TABY - 4, TABY, DECK, HZ + 6.2) + box(c + SV_L / 2 + .4, HX + 10.6, TABY - 4, TABY, DECK, HZ + 4)
    s += hull([(x, y, z) for x in (c - 18, c - SV_L / 2 - 2.6) for y, z in ((TABY - 4, DECK + 1), (TABY - 14, DECK + 1), (TABY - 4, HZ + 6.2))]) ^ box(-99, c - SV_L / 2 - .4, -99, 99, 0, 99)
    for dx in (-34, -27):
        s -= kit.Manifold.batch_hull([cyl_z(HX + dx, y, 0, DECK + 2.1, 3.4, 24) for y in (29.5, 37.5)])
    for x in (c - 14, c + 14):
        s -= cyl_y(x, HZ, TABY - 9, TABY + 1, 1.7, 16)
    return s


def tray():
    """Drawn in its own axes: hinge on the origin, x out of the screen, z towards the phone's upper long edge."""
    x0 = BACK - TRAY_T
    top = PZ + PH
    s = box(x0, 5.4, -PL - 2.4, PL + 2.4, PZ - 2.8, top + 2.8)
    s = s ^ kit.rounded_rect(2 * PL + 4.8, PH + 5.6, 7).extrude(40).rotate([90, 0, 90]).translate([-20, 0, PZ + PH / 2])
    s -= box(BACK, 20, -PL, PL, PZ, top)
    s -= box(BACK, 20, -62, 62, PZ - 1.2, top + 1.2)                                              # buttons stay free
    s -= box(BACK + 6.8, 20, -76, 76, PZ - 1.2, PZ)
    lip = kit.extrude_xz([[(3.3, PZ - 1.4), (4.2, PZ), (5.8, PZ + 2.2), (LIP, PZ + 2.2), (LIP, PZ - 2.8), (3.3, PZ - 2.8)]], -72, 72)      # its underside slopes, so it prints without supports
    s += lip
    s -= box(x0 - 1, 0, 39.5, 80.0, PZ + PH / 2 - 37.3, PZ + PH / 2 + 37.3)                       # camera plateau
    s -= box(BACK, 20, -99, -PL + .1, PZ + PH / 2 - 14, PZ + PH / 2 + 14)                         # USB-C end
    for y in (-48, 48):                                                                            # posts for the two turning latches
        s += hull([(x, y + w, z) for x in (x0, 5.4) for w, z in ((-8, top + 1.4), (8, top + 1.4), (-4.5, top + 9.5), (4.5, top + 9.5))])
        s -= cyl_x(y, top + 5.2, -2.5, 20, 2.8, 24)
    arm = kit.Manifold.batch_hull([cyl_y(0, 0, ARM0, ARM1, 18, 48), box(x0, LIP, ARM0, ARM1, PZ - 2.8, PZ - 1.5)])
    arm += kit.Manifold.batch_hull([cyl_y(0, 0, ARM0, ARM1, 14, 48), cyl_y(0, -17, ARM0, ARM1, 9, 32)])
    arm += hull([(x, y, z) for x in (x0, 5) for y, z in ((ARM1 - .5, 3), (ARM1 - .5, PZ - 1.5), (ARM1 + 7, PZ - 1.5), (ARM1 + 7, PZ - 2.8))])
    arm -= cyl_y(0, 0, 50, 80, 8, 32) + kit.Manifold.batch_hull([cyl_y(0, z, 50, 80, 2.3, 16) for z in (-8, -17.5)])
    s += both(arm ^ box(x0, 20, -99, 99, -40, 99))
    s -= both(box(-20, 20, TABY - 5, TABY + 6, -20, PZ - .01))                                   # past the servo's screw tabs
    return s


def latch():
    """Prints flat; turns on an M3 screw. Drawn on the tray, closed."""
    z = PZ + PH + 5.2
    return kit.Manifold.batch_hull([cyl_x(0, z, 5.5, 7.9, 9, 32), cyl_x(0, z - 9, 5.5, 7.9, 9, 32)]) - cyl_x(0, z, 0, 20, 3.4, 24)


def cover():
    c, y = 7.0, 83.0
    f = lambda t, x1: hull([(x, sy * w, z) for sy in (-1, 1) for x, w, z in ((CX0 + t, y - t, DECK - (t > 0)), (x1, y - t, DECK - (t > 0)), (CX0 + t, y - t, CTOP - c), (x1, y - t, CTOP - c), (CX0 + c + t * .5, y - c - t * .5, CTOP - t), (x1, y - c - t * .5, CTOP - t))])
    s = f(0, CX1) - f(2.0, CX1 + 9)
    for x, yy in POSTS:
        s += cyl_z(x, yy, DECK, CTOP - 1, 10.5, 40)
        s -= cyl_z(x, yy, DECK + 3, 99, 6.6, 32) + cyl_z(x, yy, 0, 99, 3.4, 24)
    s -= both(cyl_y(HX, HZ, ARM0 - 3, ARM1 + 3, 48, 64))
    s -= union([box(-84, -64, yy, yy + 2, CTOP - 4, 99) for yy in range(-20, 21, 5)])
    return s


def board_tray():
    s = kit.slab(50, 84, 3, 44.0, 46.0, 46.5, 0)
    for x in range(26, 69, 8):
        for y in range(-36, 37, 9):
            s -= box(x - 1.3, x + 1.3, y - 2.6, y + 2.6, 0, 99)
    return s - kit.slab(12, 26, 2, 0, 99, 46.0, 0)


def fixed():
    b = bracket(); sv, horn = servo()
    m = {"tub": tub(), "deck": deck(), "bracket L": b, "bracket R": b.mirror([0, 1, 0]), "cover": cover(), "board tray": board_tray()}
    p = {"servo L": sv, "servo R": sv.mirror([0, 1, 0]), "UPS": box(-72.8, -72.8 + UPS[0], -UPS[1] / 2, UPS[1] / 2, Z0 + FLOOR, Z0 + FLOOR + UPS[2]),
         "Pico or ESP32": box(34, 60, -40, 30, 46, 60), "drivers": box(24, 32, -30, 30, 46, 58)}
    for s, n in ((1, "L"), (-1, "R")):
        for fr in (True, False):
            p["motor %s%s" % ("F" if fr else "B", n)] = motor(s, fr)
            h, r = mecanum(SHAFT_X if fr else -SHAFT_X, s * (HALF + 2.5 + WWID / 2), s * (-1 if fr else 1))
            p["wheel %s%s" % ("F" if fr else "B", n)] = h + r
    return m, p


def moving():
    return {"tray": tray(), "latch 1": latch().translate([0, 48, 0]), "latch 2": latch().translate([0, -48, 0])}


GRAMS = {"servo": 14, "UPS": 140, "motor": 30, "wheel": 40, "Pico": 10, "drivers": 6, "phone": 233}


def grams(n, m):
    for k, g in GRAMS.items():
        if n.startswith(k):
            return g
    return m.volume() / 1000 * kit.PETG * .85


def flat(n, m):
    """Each part as it lies on the bed."""
    if n == "tray" or n.startswith("latch"):
        m = m.rotate([0, -90, 0])
    if n == "cover":
        m = m.rotate([180, 0, 0])
    lo, _ = kit._bounds(m)
    return m.translate([-float(lo[0]), -float(lo[1]), -float(lo[2])])


def save(name, m):
    k = 1 / kit.SHRINK_XY
    t = kit.to_trimesh(m.scale([k, k, 1])); t.export(os.path.join(HERE, name))
    lo, hi = kit._bounds(m)
    print("%-22s %s  watertight %s  pieces %d  %.0f g at most" % (name, [round(float(v), 1) for v in hi - lo], t.is_watertight, len(m.decompose()), m.volume() / 1000 * kit.PETG))


def check():
    F, P = fixed(); M = moving(); ph = phone(); ok = True
    for n, m in {**F, **M}.items():
        if len(m.decompose()) != 1:
            print("IN PIECES:", n, [round(q.volume(), 1) for q in m.decompose()]); ok = False
    A = {**F, **P}
    for (a, m), (b, q) in itertools.combinations(A.items(), 2):
        v = (m ^ q).volume()
        if v > .5 and not (a.startswith("motor") and b == a.replace("motor", "wheel")):      # the shaft sits inside its own wheel
            print("overlap", a, "/", b, round(v, 1)); ok = False
    for n, m in M.items():
        v = (m ^ ph).volume()
        if v > .5:
            print("overlap", n, "/ phone", round(v, 1)); ok = False
    worst = {}
    for up in range(UP, 181, 2):
        for n, m in {**M, "phone": ph}.items():
            t = turn(m, up)
            for k, q in A.items():
                v = (t ^ q).volume()
                if v > .5 and v > worst.get((n, k), (0, 0))[0]:
                    worst[(n, k)] = (round(v, 1), up)
    for k, v in worst.items():
        print("hits while turning:", k, v); ok = False
    lift = {**M, "phone": ph}
    g = sum(grams(n, m) for n, m in lift.items())
    cg = sum(grams(n, m) * kit._centroid(m) for n, m in lift.items()) / g
    nm = g / 1000 * 9.81 * math.hypot(cg[0], cg[2]) / 1000
    print("lifted %.0f g, %.0f mm from the hinge: %.3f Nm, %.0f%% of two MG90S at 4.8 V (0.353 Nm)" % (g, math.hypot(cg[0], cg[2]), nm, nm / .353 * 100))
    for up in (ASLEEP, DOWN, UP):
        every = {**A, **{n: turn(m, up) for n, m in lift.items()}}
        G = sum(grams(n, m) for n, m in every.items()); c = sum(grams(n, m) * kit._centroid(m) for n, m in every.items()) / G
        lo, hi = kit._bounds(union(every.values()))
        an = lambda d: round(math.degrees(math.atan2(d, c[2])))
        print("pose", up, "size", [round(float(v)) for v in hi - lo], "lowest", round(float(lo[2]), 1), "grams", round(G), "balance", [round(float(v), 1) for v in c], "tips: forward", an(SHAFT_X - c[0]), "back", an(SHAFT_X + c[0]), "side", an(HALF + 2.5 + WWID / 2 - abs(c[1])))
    print("ALL CLEAR" if ok else "NOT CLEAR")
    return ok


def picture():
    import sketch
    from PIL import Image, ImageDraw
    sketch.LOOK["now"] = "studio"; R = sketch.rgb
    col = lambda n: "#c8602b" if n.startswith("wheel") else {"tub": "#3b3c3e", "deck": "#3b3c3e", "board tray": "#55575a", "bracket L": "#98432f", "bracket R": "#98432f", "cover": "#dfd6c2", "tray": "#dfd6c2", "latch 1": "#98432f", "latch 2": "#98432f", "phone": "#0c0c0e", "UPS": "#3f6fae", "Pico or ESP32": "#2f7d4f", "drivers": "#2f7d4f"}.get(n, "#c9b037" if n.startswith("motor") else "#26282b")
    F, P = fixed(); M = {**moving(), "phone": phone()}
    eyes = union([kit.rounded_rect(13, 24, 6.4).extrude(.6).rotate([90, 0, 90]).translate([5.3, y, PZ + 42]) for y in (-20, 20)])
    def scene(up, hide=(), lit=True, lift=None):
        lift = lift or {}
        r = [(m.translate([0, 0, lift.get(n, 0)]), R(col(n)), False) for n, m in {**F, **P}.items() if n not in hide]
        if up is not None:
            r += [(turn(m, up), R(col(n)), False) for n, m in M.items()] + ([(turn(eyes, up), R("#ffffff"), True)] if lit else [])
        return r
    W = Image.new("RGB", (1810, 1310), "white")
    inside = scene(None, hide=("cover", "deck", "bracket L", "bracket R", "servo L", "servo R"))
    for i, (s, az, el, t) in enumerate(((scene(UP), -42, 18, "Awake"), (scene(DOWN), -42, 18, "Looking down"), (scene(ASLEEP, lit=False), -42, 24, "Asleep, phone face down"), (scene(UP), 138, 22, "From behind"), (inside, -50, 48, "Inside: motors, battery, boards"), (scene(None, hide=("cover",)), 130, 38, "The two flip servos"))):
        q = sketch.render(s, az, el, 600, 640); ImageDraw.Draw(q).text((14, 10), t, fill=(60, 60, 60), font=sketch.font(24)); W.paste(q, ((i % 3) * 605, (i // 3) * 655))
    W.save(os.path.join(HERE, "slab.png"))


if __name__ == "__main__":
    ok = check()
    F, _ = fixed(); M = moving()
    at = lambda n, m, x, y: flat(n, m).translate([x, y, 0])
    save("slab_plate_1.stl", at("tub", F["tub"], 0, 0) + at("deck", F["deck"], 0, 98) + at("board tray", F["board tray"], 157, 0) + at("b", F["bracket L"], 157, 90) + at("b", F["bracket R"], 157, 116) + at("latch", M["latch 1"], 157, 142) + at("latch", M["latch 1"], 180, 142))
    save("slab_plate_2.stl", at("tray", M["tray"], 0, 0) + at("cover", F["cover"], 130, 0))
    patch = (F["tub"] ^ box(28, 74.5, HALF - WALL, HALF + 1, Z0 + 2.2, 46)).rotate([90, 0, 0])
    arm = M["tray"] ^ box(-20, 20, ARM0 - .01, ARM1 + .01, -40, PZ - 1.4)
    save("slab_test_first.stl", flat("w", patch) + at("b", F["bracket L"], 0, 32) + flat("tray", arm.rotate([0, 0, 0])).translate([52, 0, 0]))
    if "--picture" in sys.argv:
        picture()
