#!/usr/bin/env python3
"""Covers for the light Slab: they give the bare frame the look of the original drawing. Add-ons: the robot drives and flips without them.
Same axes and sizes as gen_slab.py. Cream: top cover (over boards and servos) and phone lid (on the cradle). Dark: nose, tail, two side panels.
Run: python gen_covers.py [--picture]"""
import itertools, math, os, sys
import gen_slab as g
from gen_slab import box, cyl_x, cyl_y, cyl_z, hull, union, kit, both, HX, HZ, IN, OUT, PZ, TRAY, TRAY_T

T, LID = 1.2, 1.0                             # walls; the lid is thinner because it is lifted
Z0, Z1 = 73.5, 83.7                           # the closed slab: lower rim, top. The servo towers end at 82
X0, X1, W = -93.0, 99.6, 86.0                 # its back, front and half width
SEAM = -1.5                                   # front edge of the top cover
WIDE = 36.9                                   # nose and tail stay inside the side plates' outer faces: the owner's wheels turn 1 mm from them
NOTCH = ((-74.5, -41.0), (41.0, 74.5), (-8.5, 8.5))      # the hinge arms and the two lower back arms swing through here
FING = (32.0, 78.0)                           # the lid's snap fingers, height in the cradle's axes: beside the loudspeaker, clear of the ring's corners


def shell(d, z0, z1, x1=X1):
    """The slab as one solid, d inside its outer face: straight rim, wide bevel, flat top."""
    o = lambda inset, a, b: kit.slab(x1 - X0 - 2 * inset, 2 * (W - inset), max(9 - inset, 2), a, b, (X0 + x1) / 2, 0)
    return hull([tuple(v) for m in (o(d, z0, z1 - 3.6), o(d + 3.6, z1 - .02, z1)) for v in kit.to_trimesh(m).vertices])


def slab(t):
    return shell(0, Z0, Z1) - shell(t, Z0 - 9, Z1 - t)


def top_cover():
    s = slab(T) ^ box(-200, SEAM, -200, 200, 0, 200)
    for a, b in NOTCH:
        s -= box(-16.5, 50, a, b, 0, 200)
    for i in range(6):                        # cooling slots beside the left board
        s -= kit.slab(1.8, 24, .8, 0, 200, -80 + 5 * i, 50)
    s -= kit.slab(31, 18, 8.9, 0, 200, -34.5, 0)       # a finger reaches both power switches through this
    for x, y in g.COVER_SCREWS[:2]:           # posts down to the tray's back ears; M3 x 8 from below
        s += (cyl_z(x, y, TRAY + TRAY_T + .1, Z1 - .5, 7.4, 40) + box(X0 + .6, x, y - 1, y + 1, Z0, Z1 - .5)) ^ shell(.3, 40, Z1 - .3)
        s -= cyl_z(x, y, 0, TRAY + TRAY_T + 12, 2.6, 24)
    for e in (1, -1):                         # two fingers snap under the catches behind the servos
        y = sorted((e * 29.4, e * 33.5))
        s += box(-33.2, -31.7, *y, 62.6, Z1 - .5) + hull([(x, yy, z) for yy in y for x, z in ((-31.8, 65.8), (-30.4, 65.8), (-30.4, 65.2), (-31.8, 62.8))])
        s += box(-37, -33.1, e * 31.5 - .8, e * 31.5 + .8, 77, Z1 - .5)
    return s


def lid():
    """In the cradle's own axes, like everything that turns."""
    s = slab(LID) ^ hull([(x, y, z) for y in (-200, 200) for x, z in ((HX + 21, Z1 + .1), (HX + 14.5, 76), (HX + 14.5, 50), (200, 50), (200, Z1 + .1))])
    for a, b in (NOTCH[2], (-72, -60)):
        s -= box(0, HX + 22.5, a, b, 0, 200)
    for z in FING:
        x = HX + z
        f = box(x - 5, x + 5, W - T, W, HZ - g.F0 - 1.6, Z0 + .1)
        f += hull([(xx, y, zz) for xx in (x - 5, x + 5) for y, zz in ((W - T + .1, HZ - g.F0 - .15), (W - T - 1.0, HZ - g.F0 - .15), (W - T - 1.0, HZ - g.F0 - .5), (W - T + .1, HZ - g.F0 - 1.6))])
        s += both(f + (box(x - 5, x + 5, 82.4, 84.2, HZ - g.B0 + .1, Z1 - .5) ^ shell(.3, 60, Z1 - .3)))
        s -= both(box(x - 6.2, x - 5, W - 1.7, 99, 0, 80) + box(x + 5, x + 6.2, W - 1.7, 99, 0, 80))
    return s.translate([-HX, 0, -HZ]).rotate([0, -90, 0])


def prism(pts, y):
    return hull([(x, yy, z) for yy in (-y, y) for x, z in pts])


def nose():
    """Closed on five sides, open below and behind; its top lies on the tray's front ribs."""
    pts = lambda d: [(63 if d == 0 else 40, 61.9 - d), (71.5 - .4 * d, 61.9 - d), (81.5 - d, 52 - .4 * d), (81.5 - d, 30 + .4 * d), (76 - d * .8, 21 if d == 0 else 10), (63 if d == 0 else 40, 21 if d == 0 else 10)]
    s = prism(pts(0), WIDE) - prism(pts(T), WIDE - T)
    s -= both(box(0, 77.4, 24, 99, 0, 54.5))  # room for the side plates' ends and the motors' end screws
    for x, y in g.COVER_SCREWS[2:]:
        s += box(63, 80, y - 3.6, y + 3.6, TRAY + TRAY_T + .1, 61.5) ^ prism(pts(.3), 30)
        s -= cyl_z(x, y, 0, 60.4, 2.6, 24)
    return s


def tail():
    """Hangs under the tray's back edge; the top cover's two screws hold it too."""
    top = TRAY - .1
    pts = lambda d: [(-81.5 if d == 0 else -50, top - d), (-93 + d, top - d), (-93 + d, 32 + .4 * d), (-83 + d * .8, 21 if d == 0 else 10), (-81.5 if d == 0 else -50, 21 if d == 0 else 10)]
    s = prism(pts(0), WIDE) - prism(pts(T), WIDE - T)
    for x, y in g.COVER_SCREWS[:2]:
        s -= cyl_z(x, y, 0, 99, 3.4, 24)
    return s


def panel():
    """Left side panel: hooks over the side plate's long bar, between the wheels."""
    s = hull([(x, y, z) for y in (OUT + .25, OUT + .25 + T) for x, z in ((-24, 26), (-19, 21), (19, 21), (24, 26), (24, 54.3), (-24, 54.3))])
    s -= box(-14.8, 14.8, 0, 99, 53.2, 99)
    for a, b, z in ((-23, -18, 51.1), (18, 23, 53.1)):
        s += box(a, b, IN - 1.5, OUT + 1, z, 54.3) + box(a, b, IN - 1.5, IN - .3, 48.2, z + .1)
        s += box(a, b, OUT, OUT + .3, 45, z)
    return s


def covers():
    p = panel()
    return {"cover": top_cover(), "nose": nose(), "tail": tail(), "panel L": p, "panel R": p.mirror([0, 1, 0])}, {"lid": lid()}


FLAT = {"cover": [180, 0, 0], "lid": [0, -90, 0], "nose": [0, 90, 0], "tail": [0, -90, 0], "panel L": [180, 0, 0], "panel R": [180, 0, 0]}


def flat(n, m):
    m = m.rotate(FLAT[n]); lo, _ = kit._bounds(m)
    return m.translate([-float(v) for v in lo])


def check():
    F, P = g.fixed(); M = g.moving(); C, D = covers(); ph = {"phone": g.phone()}; ok = True
    A = {**F, **P}; L = {**M, **ph}
    for n, m in {**C, **D}.items():
        k = len(m.decompose())
        if k != 1:
            print("IN PIECES", n, [round(q.volume(), 1) for q in m.decompose()]); ok = False
    pairs = [(a, b, m, q) for (a, m), (b, q) in list(itertools.product(C.items(), A.items())) + list(itertools.combinations(C.items(), 2)) + list(itertools.product(D.items(), L.items()))]
    for a, b, m, q in pairs:
        v = (m ^ q).volume()
        if v > .3:
            print("overlap", a, "/", b, round(v, 1), [[round(float(w), 1) for w in e] for e in kit._bounds(m ^ q)]); ok = False
    worst = {}
    for up in range(g.UP, 181, 2):
        for n, m in {**L, **D}.items():
            t = turn(m, up)
            for k, q in ({**A, **C} if n in D else C).items():
                h = t ^ q; v = h.volume()
                if v > .3 and v > worst.get((n, k), (0,))[0]:
                    worst[n, k] = (round(v, 1), up, [[round(float(w), 1) for w in e] for e in kit._bounds(h)])
    for k, v in worst.items():
        print("hits while turning", k, v); ok = False
    near = min((turn(union({**L, **D}.values()), up).min_gap(union(C.values()), 5), up) for up in range(g.UP, 181, 4))
    print("closest the turning parts come to the covers: %.2f mm at %d degrees" % near)
    allm = {**A, **C}; lift = {**L, **D}
    w = lambda q: sum(g.grams(n, m) for n, m in q.items())
    c = lambda q: sum(g.grams(n, m) * kit._centroid(m) for n, m in q.items()) / w(q)
    r = math.hypot(c(lift)[0], c(lift)[2]); nm = w(lift) * 9.81 * r / 1e6
    print("covers weigh", {n: round(g.grams(n, m)) for n, m in {**C, **D}.items()}, "together", round(w({**C, **D})))
    print("lifted %.0f g, %.3f Nm, %.0f%% of two MG90S at 4.8 V" % (w(lift), nm, nm / .353 * 100))
    need = .8 * math.cos(math.pi / 4)
    for up in (180, 120, 76):
        e = {**allm, **{n: turn(m, up) for n, m in lift.items()}}; q = c(e); lo, hi = kit._bounds(union(e.values()))
        an = lambda d: round(math.degrees(math.atan2(d, q[2]))); hold = (OUT + 1.0 + .15 * g.WWID - abs(q[1])) / q[2]      # wheels 1 mm from the plates, as the owner measured
        print("pose", up, "size", [round(float(v)) for v in hi - lo], "grams", round(w(e)), "tips: forward", an(g.SHAFT_X - q[0]), "back", an(g.SHAFT_X + q[0]), "| sideways %.2f g, needs %.2f" % (hold, need))
        ok = ok and hold > need
    print("ALL CLEAR" if ok else "NOT CLEAR")
    return ok


turn = g.turn


def picture():
    import sketch
    from PIL import Image, ImageDraw
    sketch.LOOK["now"] = "studio"; R = sketch.rgb
    CREAM, DARK = "#dfd6c2", "#303133"
    tint = (("wheel", "#c8602b"), ("cover", CREAM), ("lid", CREAM), ("cradle", CREAM), ("clamp", "#98432f"), ("screw", "#a4a7aa"), ("phone", "#0c0c0e"), ("side", "#47494c"), ("frame", "#47494c"), ("motor", "#26282b"), ("board", "#2f7d4f"), ("battery", "#3f6fae"))
    col = lambda n: next((v for k, v in tint if n.startswith(k)), DARK)
    F, P = g.fixed(); M = g.moving(); C, D = covers(); ph = g.phone()
    eyes = union([kit.rounded_rect(13, 24, 6.4).extrude(.6).rotate([90, 0, 90]).translate([6.8, y, PZ + 42]) for y in (-20, 20)])
    def scene(up, apart=0):
        mv = {"cover": (0, 0, 45), "nose": (42, 0, 0), "tail": (-42, 0, 0), "panel L": (0, 62, 0), "panel R": (0, -62, 0)}
        r = [(m, R(col(n)), False) for n, m in {**F, **P}.items()]
        r += [(m.translate([v * apart for v in mv[n]]), R(col(n)), False) for n, m in C.items()]
        r += [(turn(m, up), R(col(n)), False) for n, m in {**M, "phone": ph}.items()] + [(turn(D["lid"], up).translate([25 * apart, 0, 45 * apart]), R(CREAM), False)]
        return r + ([(turn(eyes, up), R("#ffffff"), True)] if up < 150 else [])
    V = Image.new("RGB", (1810, 1310), "white")
    for i, (s, az, el, t) in enumerate(((scene(76), -42, 18, "Awake"), (scene(120), -42, 18, "Looking down"), (scene(180), -42, 28, "Asleep"), (scene(180), 142, 38, "Asleep, from behind"), (scene(180), 0, 4, "Asleep, from the side"), (scene(180, 1), -42, 26, "The six covers, taken apart"))):
        if i == 4:
            az = -90
        q = sketch.render(s, az, el, 600, 640); ImageDraw.Draw(q).text((14, 10), t, fill=(60, 60, 60), font=sketch.font(24)); V.paste(q, ((i % 3) * 605, (i // 3) * 655))
    V.save(os.path.join(g.HERE, "covers.png"))


if __name__ == "__main__":
    ok = check(); C, D = covers(); f = lambda n: flat(n, {**C, **D}[n])
    g.save("cover_1_top.stl", f("cover"))
    g.save("cover_2_phone_lid.stl", f("lid"))
    g.save("cover_3_nose_tail_sides.stl", f("nose") + f("tail").translate([60, 0, 0]) + f("panel L").translate([0, 95, 0]) + f("panel R").translate([60, 95, 0]))
    if "--picture" in sys.argv:
        picture()
