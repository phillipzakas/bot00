#!/usr/bin/env python3
"""Removable covers for the Slab. Two looks from one frame, same axes and sizes as gen_slab.py:
  "top":  top cover, hatch and phone lid. Asleep they close to one bone white slab; the frame below stays open.
  "full": the same top, plus a closed dark lower body (front deck with nose, tail, two side panels), as in the first drawing.
The robot drives and flips without any of them. Run: python gen_covers.py [--picture] [--release]"""
import itertools, math, os, sys
import gen_slab as g
from gen_slab import box, cyl_x, cyl_y, cyl_z, hull, union, pill, kit, both, HX, HZ, IN, OUT, PZ, TRAY, TRAY_T, X0, X1, W, ZB, Z1, SNAP

T, LID = 1.0, 1.0                             # walls: thin, because weight up high makes it tip
BEV = 3.6                                     # bevel round the top
BAR = 13.4                                    # the top cover rolls down over the hinge with this radius; the cradle turns just outside it
SPLIT = HZ - g.B0 + .1                        # where the lid sits on the cradle
KNUCKLE = (g.ARM0 - .9, g.ARM1 + 10.1)                       # here the cradle's own knuckles close the hinge line
WIDE = 36.9                                   # the lower body stays inside the side plates' outer faces: the owner's wheels turn 1 mm from them
TROUGH = (35.5, 45.5, 57.0)                    # its floor: from, to, height
DECK = 61.8                                   # top of the front deck; the sleeping cradle is 2.8 mm above it
HATCH = (-36.5, 26.0, 17.0)                   # opening over both power switches: middle, length, width
world = lambda m: m.rotate([0, 90, 0]).translate([HX, 0, HZ])            # cradle axes, asleep
local = lambda m: m.translate([-HX, 0, -HZ]).rotate([0, -90, 0])


def shell(d, z0, z1, x0=X0, x1=X1):
    """The slab as one solid, d inside its outer face: straight rim, bevel, flat top."""
    o = lambda i, a, b: kit.slab(x1 - x0 - 2 * i, 2 * (W - i), max(9 - i, 2), a, b, (x0 + x1) / 2, 0)
    return hull([tuple(v) for m in (o(d, z0, z1 - BEV), o(d + BEV, z1 - .02, z1)) for v in kit.to_trimesh(m).vertices])


def top_cover():
    def solid(d):
        m = shell(d, ZB - (9 if d else 0), Z1 - d, x1=200)
        return (m ^ box(-200, HX, -200, 200, 0, 200)) + (m ^ cyl_y(HX, HZ, -200, 200, 2 * (BAR - d), 160) ^ box(HX - .1, 200, -200, 200, HZ - 4, 200))
    s = solid(0) - (solid(T) + box(HX - 1, HX + BAR - T, -W + T, W - T, HZ - 9, HZ))
    s -= both(cyl_y(HX, HZ, 30.8, 34.3, 25.6, 160) ^ box(HX, 99, 0, 99, 0, Z1 - T))                   # the servos' front tabs
    a, b = KNUCKLE
    s -= both(cyl_y(HX, HZ, a, b, 2 * (g.KN + 1.7), 96) + box(HX, HX + 20, a, b, 0, 200))
    for y, e in g.CLAMPS:                     # the two lower arms swing through here
        if e < 0:
            s -= box(HX - 10.4, HX + 20, y - 4.9, y + 4.9, HZ, 200) + (box(HX - 14, HX + 20, y - 4.9, y + 4.9, 0, Z1 - T + .01))
    for i in range(6):                        # cooling slots beside the left board
        s -= kit.slab(1.8, 24, .8, 0, 200, -80 + 5 * i, 50)
    s -= kit.slab(HATCH[1], HATCH[2], HATCH[2] / 2 - .01, Z1 - 5, 200, HATCH[0], 0)
    for x, y in g.COVER_SCREWS[:2]:           # posts down to the tray's back ears; M3 x 8 from below
        s += (cyl_z(x, y, TRAY + TRAY_T + .1, Z1 - .5, 7.4, 40) + box(X0 + .6, x, y - 1, y + 1, ZB, Z1 - .5)) ^ shell(.3, 40, Z1 - .3)
        s -= cyl_z(x, y, 0, TRAY + TRAY_T + 12, 2.6, 24)
    for e in (1, -1):                         # two fingers snap under the catches behind the servos
        y = sorted((e * 29.4, e * 33.5))
        s += box(-33.2, -31.7, *y, 62.6, Z1 - .5) + hull([(x, yy, z) for yy in y for x, z in ((-31.8, 65.8), (-30.4, 65.8), (-30.4, 65.2), (-31.8, 62.8))])
        s += box(-37, -33.1, e * 31.5 - .8, e * 31.5 + .8, 77, Z1 - .5)
    return s


def hatch():
    """A flat button in the opening over the power switches. Pull it out with two nails."""
    x, l, w = HATCH; r = w / 2 - .01
    o = lambda d, a, b: kit.slab(l + 2 * d, w + 2 * d, r + d, a, b, x, 0)
    s = hull([tuple(v) for m in (o(1.6, Z1 + .02, Z1 + .5), o(1.0, Z1 + 1.0, Z1 + 1.1)) for v in kit.to_trimesh(m).vertices])
    ring = o(-.2, Z1 - 4.2, Z1 + .1) - o(-1.2, Z1 - 5, Z1 + .01)
    s += ring - box(x - 5, x + 5, -99, 99, 0, Z1 + .01)                                              # two springy halves
    for e in (-1, 1):
        s += cyl_y(x + e * (l / 2 - .35), Z1 - T - .75, -2, 2, .9, 16)                                 # they click under the cover
    return s


def lid():
    """In the cradle's own axes, like everything that turns."""
    back = lambda d: hull([(x, y, z) for y in (-200, 200) for x, z in ((HX + PZ - g.RW + d, SPLIT), (HX + 15.3 + d, Z1 + .1), (200, Z1 + .1), (200, SPLIT))])
    s = (shell(0, SPLIT, Z1) ^ back(0)) - (shell(LID, SPLIT - 9, Z1 - LID) ^ hull([(x, y, z) for y in (-200, 200) for x, z in ((HX + PZ - g.RW + LID - .3, SPLIT - 2), (HX + 15.3 + LID, Z1 + .1), (200, Z1 + .1), (200, SPLIT - 2))]))
    for y, e in g.CLAMPS:                     # an arch over each lower arm
        if e < 0:
            s -= box(HX, HX + PZ + 2, y - 4.9, y + 4.9, 0, HZ + 7.0)
    for z in SNAP:                            # tongues inside the end walls, a small bump clicks into the cradle
        x = HX + z
        t = box(x - 4, x + 4, 82.25, 83.3, HZ - 4.0, Z1 - .5) ^ shell(.3, 40, Z1 - .3)
        t += hull([(xx, y, zz) for xx in (x - 4, x + 4) for y, zz in ((83.2, HZ - 2.45), (83.75, HZ - 2.75), (83.75, HZ - 3.1), (83.2, HZ - 3.9))])
        s += both(t)
    return local(s)


def prism(pts, y):
    return hull([(x, yy, z) for yy in (-y, y) for x, z in pts])


def bar(pts, y, c):
    """Like prism, with the two long top edges bevelled by c."""
    top = max(z for _, z in pts)
    return hull([(x, yy, z) for x, z in pts for yy in ((-y, y) if z < top else (-y + c, y - c))] + [(x, yy, z - c) for x, z in pts if z == top for yy in (-y, y)])


def trough(d):
    """A shallow groove across the deck: looking down, the cradle's two lower clips dip into it. d: that much bigger, for the skin below."""
    x0, x1, z = TROUGH; h = DECK - z
    return hull([(x, y, zz) for y in (-60, 60) for x, zz in ((x0 - h - d, DECK + .01), (x0 - d * .5, z - d), (x1 + d * .5, z - d), (x1 + h + d, DECK + .01))])


def nose():
    """Front deck and nose in one: hides tray and batteries when the face is up. Lies on the tray's ribs."""
    pts = lambda d: [(63 if d == 0 else 40, DECK - d), (71.5 - .4 * d, DECK - d), (81.5 - d, 52 - .4 * d), (81.5 - d, 30 + .4 * d), (76 - d * .8, 21 if d == 0 else 10), (63 if d == 0 else 40, 21 if d == 0 else 10)]
    c = 3.0
    s = bar(pts(0), WIDE, c) - bar(pts(T), WIDE - T, c)
    s += bar([(13.4, DECK), (66, DECK), (66, 55.0), (13.4, 55.0)], WIDE, c) - bar([(0, DECK - T), (70, DECK - T), (70, 40), (0, 40)], WIDE - T, c) - bar([(66, DECK - T), (90, DECK - T), (90, 40), (66, 40)], WIDE - T, c)
    s -= both(box(0, 77.4, 24, 99, 0, 54.6))  # room for the side plates' ends and the motors' end screws
    s += trough(T) ^ box(0, 99, -WIDE + .01, WIDE - .01, 0, DECK)
    s -= trough(0)
    s -= both(box(50.9, 61.1, 16.9, 27.1, DECK - 5, 99))                                            # the tray's two rests for the phone come through
    for x, y in g.COVER_SCREWS[2:]:
        s += box(63, 80, y - 3.6, y + 3.6, TRAY + TRAY_T + .1, DECK - .4) ^ prism(pts(.3), 30)
        s -= cyl_z(x, y, 0, DECK - 1.4, 2.6, 24)
    for z in (30.0, 33.0, 36.0):              # three fine lines across the front
        s -= box(81.0, 90, -26, 26, z, z + .9)
    return s


def tail():
    """Hangs under the tray's back edge and rises beside the boards; the top cover's two screws hold it too."""
    top = TRAY - .1
    pts = lambda d: [(-81.5 if d == 0 else -50, top - d), (X0 + d, top - d), (X0 + d, 32 + .4 * d), (X0 + 10 + d * .8, 21 if d == 0 else 10), (-81.5 if d == 0 else -50, 21 if d == 0 else 10)]
    s = prism(pts(0), WIDE) - prism(pts(T), WIDE - T)
    s += box(X0, X0 + T, -WIDE, WIDE, top - 1, ZB - .3) + both(box(X0, -84.3, WIDE - T, WIDE, top - 1, 72) + box(-84.4, -36.5, WIDE - T, WIDE, TRAY + TRAY_T + .3, 72)) - box(X0 - 1, X0 + T + .4, -99, 99, ZB - .3, 99)
    for x, y in g.COVER_SCREWS[:2]:
        s -= cyl_z(x, y, 0, 99, 3.4, 24) + box(X0 - 1, -80, y - 4.8, y + 4.8, top, TRAY + TRAY_T + .3) + cyl_z(x, y, TRAY, 99, 8.4, 40)
    s -= box(-84.6, -81, -36.3, 36.3, TRAY, TRAY + TRAY_T + g.RIBS[0] + .4)                          # the tray's back rib is wider than the rest
    s -= both(box(-71, 0, 30, 50, 65.5, 99))                                                         # the outer motor plugs and their leads bulge out here, just above the wheels; open to the front, so that it prints
    for z in (36.0, 39.0, 42.0):
        s -= box(X0 - 9, X0 + .5, -26, 26, z, z + .9)
    return s


def panel():
    """Left side panel: hooks over the side plate's long bar, between the wheels."""
    y0 = OUT + .25
    s = hull([(x, y0, z) for x, z in ((-24, 26), (-19, 21), (19, 21), (24, 26), (24, 54.3), (-24, 54.3))] + [(x, y0 + T, z) for x, z in ((-23, 26.6), (-18.4, 22), (18.4, 22), (23, 26.6), (23, 53.6), (-23, 53.6))])
    s -= box(-14.8, 14.8, 0, 99, 53.2, 99)
    s -= box(-17, 17, y0 + T - .5, 99, 41.0, 41.9)                                                   # one fine line
    for a, b, z in ((-23, -18, 51.1), (18, 23, 53.1)):
        s += box(a, b, IN - 1.5, OUT + 1, z, 54.3) + box(a, b, IN - 1.5, IN - .3, 48.2, z + .1)
        s += box(a, b, OUT, OUT + .3, 45, z)
    return s


def covers(full=True):
    p = panel()
    c = {"cover": top_cover(), "hatch": hatch()}
    if full:
        c.update({"nose": nose(), "tail": tail(), "panel L": p, "panel R": p.mirror([0, 1, 0])})
    return c, {"lid": lid()}


FLAT = {"cover": [180, 0, 0], "hatch": [180, 0, 0], "lid": [0, -90, 0], "nose": [180, 0, 0], "tail": [0, -90, 0], "panel L": [180, 0, 0], "panel R": [180, 0, 0]}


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
    w = lambda q: sum(g.grams(n, m) for n, m in q.items())
    c = lambda q: sum(g.grams(n, m) * kit._centroid(m) for n, m in q.items()) / w(q)
    lift = {**L, **D}; r = math.hypot(c(lift)[0], c(lift)[2]); nm = w(lift) * 9.81 * r / 1e6
    print("covers weigh", {n: round(g.grams(n, m)) for n, m in {**C, **D}.items()})
    print("lifted %.0f g, %.3f Nm, %.0f%% of two MG90S at 4.8 V" % (w(lift), nm, nm / .353 * 100))
    need = .8 * math.cos(math.pi / 4)
    for look, names in (("top", ("cover", "hatch")), ("full", tuple(C))):
        for up in (180, 120, 76):
            e = {**A, **{n: C[n] for n in names}, **{n: turn(m, up) for n, m in lift.items()}}; q = c(e); lo, hi = kit._bounds(union(e.values()))
            an = lambda d: round(math.degrees(math.atan2(d, q[2]))); hold = (OUT + 1.0 + .15 * g.WWID - abs(q[1])) / q[2]      # wheels 1 mm from the plates, as the owner measured
            print("%-5s" % look, up, "size", [round(float(v)) for v in hi - lo], "grams", round(w(e)), "tips: forward", an(g.SHAFT_X - q[0]), "back", an(g.SHAFT_X + q[0]), "| sideways %.3f g, needs %.3f" % (hold, need))
            ok = ok and hold > need
    print("ALL CLEAR" if ok else "NOT CLEAR")
    return ok


turn = g.turn


def scene(up, full=True, apart=0, phone=True, lids=True):
    """[(solid, colour, glow)] for sketch.render. up None: nothing on the hinge."""
    import sketch
    R = sketch.rgb; CREAM, DARK, RUST = "#e6dfce", "#2b2c2e", "#5e1a24"      # the owner's PETG: bone white, black, dark wine red
    tint = (("cover", CREAM), ("lid", CREAM), ("cradle", CREAM), ("hatch", RUST), ("clamp", RUST), ("screw", "#a4a7aa"), ("phone", "#050506"), ("side", DARK), ("frame", DARK), ("tray", DARK), ("motor", "#232527"), ("board", "#2f7d4f"), ("battery", "#3f6fae"))
    col = lambda n: next((v for k, v in tint if n.startswith(k)), DARK)
    F, P = g.fixed(); M = g.moving(); C, D = covers(full)
    mv = {"cover": (0, 0, 42), "hatch": (0, 0, 62), "nose": (48, 0, 0), "tail": (-48, 0, 0), "panel L": (0, 62, 0), "panel R": (0, -62, 0)}
    r = [(m, R(col(n)), False) for n, m in {**F, **P}.items() if not n.startswith("wheel")]
    for s, n in ((1, "L"), (-1, "R")):
        for fr in (True, False):
            hub, rolls = g.mecanum(g.SHAFT_X if fr else -g.SHAFT_X, s * (OUT + 1.6 + g.WWID / 2), s * (-1 if fr else 1))
            r += [(hub, R("#4d5053"), False), (rolls, R("#d2652c"), False)]
    if lids:
        r += [(m.translate([v * apart for v in mv[n]]), R(col(n)), False) for n, m in C.items()]
    r += [(turn(m, up), R(col(n)), False) for n, m in {**M, **({"phone": g.phone()} if phone else {})}.items()]
    if lids:
        r += [(turn(D["lid"], up).translate([25 * apart, 0, 45 * apart]), R(CREAM), False)]
    if up < 150 and phone:
        eyes = union([kit.rounded_rect(13, 24, 6.4).extrude(.3).rotate([90, 0, 90]).translate([6.8, y, PZ + 40]) for y in (-20, 20)])
        r.append((turn(eyes, up), R("#ffffff"), True))
    return r


def picture():
    import sketch
    from PIL import Image, ImageDraw
    sketch.LOOK["now"] = "studio"
    for name, full, title in (("look_1_open_frame.png", False, "Look 1: open frame, bone white top"), ("look_2_full_body.png", True, "Look 2: the full design, closed black body")):
        V = Image.new("RGB", (1910, 1960), "white"); d = ImageDraw.Draw(V); d.text((20, 16), title, fill=(25, 25, 25), font=sketch.font(44))
        views = [(76, -42, 17, "Awake", 0), (180, -42, 26, "Asleep", 0), (120, -42, 17, "Looking down", 0), (180, 140, 34, "Asleep, from behind", 0), (76, 138, 22, "Awake, from behind", 0), (180, -42, 24, "The covers, lifted off", 1)]
        for i, (up, az, el, t, ap) in enumerate(views):
            q = sketch.render(scene(up, full, ap), az, el, 950, 620, margin=1.04); ImageDraw.Draw(q).text((16, 12), t, fill=(70, 70, 70), font=sketch.font(26)); V.paste(q, ((i % 2) * 960, 80 + (i // 2) * 630))
        V.save(os.path.join(g.HERE, name))


if __name__ == "__main__":
    ok = check(); C, D = covers(); f = lambda n: flat(n, {**C, **D}[n])
    # Top cover, lid and hatch belonged to the face-down cradle; gen_gears.py has the new rear hood. Only the lower body is still in use.
    g.save("cover_4_body_nose_tail_sides", f("nose") + f("tail").translate([80, 0, 0]) + f("panel L").translate([0, 85, 0]) + f("panel R").translate([60, 85, 0]))
    if "--picture" in sys.argv:
        picture()
