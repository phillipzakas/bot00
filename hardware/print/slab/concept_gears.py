#!/usr/bin/env python3
"""CONCEPT, no print files: the Slab's printed chassis (side plates, tray, motors, servos) with a two-gear flip and the phone FACE UP when asleep.
A small gear on each servo horn turns a big half gear on the cradle. The cradle hangs on two pins on new outside servo frames, so the servos no longer
carry the phone. Same axes as gen_slab.py. Phone angle: 0 asleep, flat, screen up; 76 awake; 120 looking down.
Run: python concept_gears.py [--picture]"""
import itertools, math, os, sys
import gen_slab as g
import gen_covers as gc
from gen_slab import box, cyl_x, cyl_y, cyl_z, hull, union, pill, kit, both, HX, HZ, OUT, WWID, SHAFT_X
from manifold3d import CrossSection

M, NP, NG = 1.5, 20, 25                       # module, teeth of the servo gear and of a full big gear
RP, RG, GAP = M * NP / 2, M * NG / 2, .1
PZ = 83.0; PX = HX + math.sqrt((RP + RG + GAP) ** 2 - (PZ - HZ) ** 2)            # the cradle's hinge, up and in front of the servos
GY0, GY1 = 44.6, 52.6                         # both gears: 8 mm wide. The owner's horns measure 94.3 across their hubs, so a flat arm lies about 44.2 to 46.4 from the middle
BACK, LOW, RIM = 12.0, -4.0, 2.4              # phone's back in front of the hinge line, its lower edge below it, wall round it
PAN = 5.4                                     # the plate is this far from the hinge line behind the phone's camera
ASLEEP, AWAKE, DOWN = 0, 76, 120
MESH = math.degrees(math.atan2(HZ - PZ, HX - PX)) % 360                          # from the hinge to the servo
LOBE = 172                                    # the servo horn's arm points here when asleep


def involute(n, back=.2, ded=1.25, steps=8):
    rp, pa = M * n / 2, math.radians(20); rb, ra, rf = rp * math.cos(pa), rp + M, rp - ded * M
    inv = lambda r: 0.0 if r <= rb else math.tan(math.acos(rb / r)) - math.acos(rb / r)
    half = lambda r: math.pi / (2 * n) - back / (2 * rp) + inv(rp) - inv(r)
    rs = [max(rb, rf) + (ra - max(rb, rf)) * k / steps for k in range(steps + 1)]; pts = []
    for i in range(n):
        c = 2 * math.pi * i / n; side = [(rf, half(rs[0]) + .1 * M / rf)] + [(r, half(r)) for r in rs]
        pts += [(r * math.cos(c + a), r * math.sin(c + a)) for r, a in [(r, -a) for r, a in side] + side[::-1]]
    return pts


def wedge(a0, a1, r):
    return CrossSection([[(0, 0)] + [(r * math.cos(math.radians(a0 + (a1 - a0) * k / 40)), r * math.sin(math.radians(a0 + (a1 - a0) * k / 40))) for k in range(41)]])


def stand(cs, y0, y1):                        # outline (x, z) to a solid between y0 and y1
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


spin = lambda m, deg: m.rotate([0, -deg, 0])  # counter-clockwise in the side view, x right, z up
place = lambda m, a: m.rotate([0, a - 90.0, 0]).translate([PX, 0, PZ])           # cradle axes to the robot, phone at angle a
arc = (MESH - 90 + ASLEEP - 13, MESH - 90 + DOWN + 13)                           # the big gear needs teeth only here, in the cradle's axes


def big():
    """Half gear with its foot, one solid part. In the cradle's axes, left side."""
    full = CrossSection([involute(NG)])
    s = stand(full ^ wedge(*arc, 60), GY0, GY1) + cyl_y(0, 0, GY0, GY1, 13, 64)
    s += hull([(x, y, z) for y in (GY0, GY1) for x, z in ((PAN, -4), (PAN, 24), (PAN - 3, 24), (-9, 12), (-6, -4))]) - cyl_y(HZ - PZ, PX - HX, 0, 99, 2 * (RP + M + .6), 96)      # clear of the servo gear's teeth
    s = (s ^ box(-60, PAN, 0, 99, -60, 60)) - cyl_y(0, 0, 0, 99, 8.3, 48)
    return s + hull([(x, y, z) for x in (PAN - 2.6, PAN) for y in (GY0, GY1 + 9) for z in (12, 24)])                            # foot: two M3 screws into the cradle


def small():
    """Servo gear, drawn asleep, at the servo. The horn's arm lies in a pocket on its inner side."""
    m0 = MESH - 180                           # towards the hinge
    ph = 180.0 / NP if True else 0            # a gap faces the big gear's tooth
    r = DOWN * NG / NP
    t = [(x, z) for x, z in involute(NP)]
    s = spin(stand(CrossSection([t]), GY0, GY1), phase()) ^ stand(wedge(m0 - r - 14, m0 + 14, 60), GY0, GY1)
    s += cyl_y(0, 0, GY0, GY1, 21, 64)
    s += spin(pill([cyl_y(0, 0, GY0, GY1, 13, 48), cyl_y(16.5, 0, GY0, GY1, 9, 40)]), LOBE)
    s -= spin(pill([cyl_y(0, 0, 0, 46.5, 7.0, 40), cyl_y(16.4, 0, 0, 46.5, 4.2, 32)]) + cyl_y(0, 0, 0, 47.6, 7.0, 40), LOBE)                          # pocket: the horn itself turns the gear
    s -= cyl_y(0, 0, 0, 99, 5.4, 32)
    for d in (8.8, 12.7, 16.6):
        s -= spin(cyl_y(d, 0, 0, 99, 2.2, 16), LOBE)
    return s


def phase():
    """Turn the servo gear so that a gap meets the big gear's tooth, asleep."""
    tooth = 360.0 / NG; at = (MESH - (90 - ASLEEP)) % tooth                       # big gear, own axes, at the contact
    lead = at * NG / NP                                                          # same length along the pitch line
    return (MESH - 180) + 180.0 / NP + lead


def servo_gear(a):
    return spin(small(), a * NG / NP).translate([HX, 0, HZ])


def post():
    """New outside servo frame, left: the old one plus an arm that carries the hinge pin. Same two M3 screws."""
    s = g.frame() - box(6.4, 99, 0, 99, 64.9, 99) + (g.frame() ^ box(6.4, 99, 0, 99, 64.9, 99))
    arm = pill([cyl_y(PX, PZ, OUT + .2, GY0 - .4, 9.6, 48), box(12, 15, OUT + .2, GY0 - .4, 74, 80)]) + hull([(x, y, z) for y in (OUT + .2, OUT + 5) for x, z in ((8.6, 80.5), (15, 80), (15, 60), (8.6, 58))])
    arm += hull([(x, y, z) for y in (OUT + .2, OUT + 5) for x, z in ((14, 60), (14, 66), (PX - 3, PZ - 2), (PX + 3, PZ - 4), (22, 72))])
    c = HX - g.SV_OFF
    arm -= box(c + g.POCKET[0], c + g.POCKET[1], 0, 99, HZ + g.POCKET[2], HZ + g.POCKET[3])
    arm -= cyl_y(HX, HZ, OUT + 5.01, 99, 2 * (RP + M + .8), 64)
    s += arm + cyl_y(PX, PZ, GY0 - .5, GY1 + .2, 8.0, 48)                         # the pin the big gear turns on
    s -= cyl_y(PX, PZ, OUT + 4, 99, 2.8, 24)                                      # M3 screw and washer keep it there
    for x, z in g.FRAME:
        s -= cyl_y(x, z, 0, 99, 3.4, 24) + cyl_y(x, z, OUT + 2, 99, 6.6, 32)
    for x in (c - g.SV_SCREW, c + g.SV_SCREW):
        s -= cyl_y(x, HZ, 0, 99, 1.7, 16)
    return s


def phone():
    return g.phone().translate([BACK + 2.0, 0, LOW - g.PZ - .4])


def cradle():
    """A tray for the phone: laid in screen up, its lower edge slides under two fixed lips, two arms turn over the upper edge."""
    zc, top = LOW + 39, BACK + 8.75
    o = lambda lx, ly, r, a, b: kit.rounded_rect(lx, ly, r).extrude(b - a).rotate([90, 0, 90]).translate([a, 0, zc])
    s = o(2 * (g.PL + RIM), g.PH + 2 * RIM, 10, BACK - 2, top) - o(2 * g.PL, g.PH, 8, BACK, top + 1)
    s -= o(74, 56, 6, 0, BACK + 1) + box(0, BACK + 1, -72, -46, 28, zc + 30)
    s += box(PAN, BACK, 39.2, g.PL + RIM, LOW + 1.6, LOW + 76.4)      # pan for the camera
    s -= box(PAN + 1.6, BACK + 1, 41.2, 78.5, LOW + 3.4, LOW + 74.6)
    s += box(PAN, BACK - 1.9, -GY1 - 11, -GY0 + 2, -4, 27)                        # pad for the other gear's foot
    s -= o(2 * g.PL, g.PH, 8, BACK, top + 1)
    s -= box(BACK + 1, top + 1, -200, 200, LOW + 12, LOW + 66) ^ (box(0, 99, g.PL - 1, 99, 0, 99))                              # charging and sound stay open
    for y in (-30, 30):
        s += box(top + .1, top + 1.7, y - 7, y + 7, LOW - .4 - RIM, LOW + 1.4) + box(top - 2, top + .2, y - 7, y + 7, LOW - .4 - RIM, LOW - .4)
    for y in (-50, 50):
        s += cyl_x(y, LOW + 78.4 + 3.4, BACK - 2, top + .1, 7.4, 40)
    return s


def arms():
    top = BACK + 8.75; z = LOW + 78.4 + 3.4
    return [pill([cyl_x(y, z, top + .2, top + 2.4, 7.4, 32), cyl_x(y, z - 5.2, top + .2, top + 2.4, 6.6, 32)]) for y in (-50, 50)]


def hood():
    """Rear cover over boards and switches, bone white."""
    def solid(d):
        up = [(-93 + d, 60), (-93 + d, 92 - .4 * d), (-85 + .6 * d, 102 - d), (-64 - .5 * d, 102 - d), (-57 - d, 94 - .4 * d), (-57 - d, 60)]
        return hull([(x, y, z) for y in (-46 + d, 46 - d) for x, z in up] + [(x, y, min(z, 94 - d)) for y in (-54 + d, 54 - d) for x, z in up if z < 95])
    s = ((solid(0) - solid(1.0)) ^ box(-200, 0, -99, 99, 72.3, 200)) - box(-70, 0, -37, 37, 70, 76)
    for i in range(6):
        s -= box(-82 + 4 * i, -80.4 + 4 * i, 6, 34, 95, 110)
    return s


def robot():
    F, P = g.fixed(); C, _ = gc.covers()
    for n in ("frame L", "frame R"):
        F.pop(n)
    F.update({"post L": post(), "post R": post().mirror([0, 1, 0]), "hood": hood(), "nose": C["nose"], "tail": C["tail"], "panel L": C["panel L"], "panel R": C["panel R"]})
    b = big()
    L = {"cradle": cradle(), "gear L": b, "gear R": b.mirror([0, 1, 0]), "phone": phone()}
    L.update({"arm %d" % i: m for i, m in enumerate(arms())})
    return F, P, L


def check():
    F, P, L = robot(); ok = True; A = {**F, **P}
    for n, m in {**F, **L}.items():
        if len(m.decompose()) != 1:
            print("IN PIECES:", n, [round(q.volume(), 1) for q in m.decompose()]); ok = False
    for D in (L, F):
        for (a, m), (b, q) in itertools.combinations(D.items(), 2):
            if (m ^ q).volume() > .5:
                print("overlap", a, "/", b, round((m ^ q).volume(), 1), [round(float(v), 1) for p in kit._bounds(m ^ q) for v in p]); ok = False
    for a, m in F.items():
        for b, q in P.items():
            if (m ^ q).volume() > .5:
                print("overlap", a, "/", b, round((m ^ q).volume(), 1), [round(float(v), 1) for p in kit._bounds(m ^ q) for v in p]); ok = False
    worst = {}; near = {}
    for a in range(0, DOWN + 1, 4):
        s = servo_gear(a); T = {n: place(m, a) for n, m in L.items()}
        for n, m in T.items():
            for k, q in {**A, "servo gear": s}.items():
                v = (m ^ q).volume()
                if v > worst.get((n, k), (.4, 0))[0]:
                    worst[(n, k)] = (round(v, 1), a, [round(float(v), 1) for p in kit._bounds(m ^ q) for v in p])
        for k, q in A.items():
            v = (s ^ q).volume()
            if v > worst.get(("servo gear", k), (.4, 0))[0]:
                worst[("servo gear", k)] = (round(v, 1), a, [round(float(v), 1) for p in kit._bounds(s ^ q) for v in p])
    slack = []                                   # do the teeth really mesh? Turn the servo gear a little further each way until it touches
    for a in range(0, DOWN + 1, 20):
        t = place(L["gear L"], a); f = lambda d: (servo_gear(a + d) ^ t).volume()
        slack.append([next((k / 4 for k in range(1, 40) if f(e * k / 4) > .15), None) for e in (1, -1)])
    print("play of the phone in the gears, degrees each way:", slack)
    if any(v is None for q in slack for v in q):
        print("TEETH DO NOT MESH"); ok = False
    for k, v in worst.items():
        print("hits while turning:", k, v); ok = False
    gr = lambda n, m: 4.0 if n.startswith("gear ") and False else g.grams(n, m)
    G = sum(gr(n, m) for n, m in L.items()); c = sum(gr(n, m) * kit._centroid(m) for n, m in L.items()) / G
    r = math.hypot(c[0], c[2]); q = G * 9.81 * r / 1e6
    print("lifted %.0f g, %.0f mm from the hinge: %.3f Nm; at the servos %.3f Nm = %.0f%% of two MG90S (0.353)" % (G, r, q, q * NP / NG, q * NP / NG / .353 * 100))
    for a in (ASLEEP, AWAKE, DOWN):
        E = {**A, **{n: place(m, a) for n, m in L.items()}, "sg L": servo_gear(a), "sg R": servo_gear(a).mirror([0, 1, 0])}
        W = sum(gr(n, m) for n, m in E.items()); c = sum(gr(n, m) * kit._centroid(m) for n, m in E.items()) / W; lo, hi = kit._bounds(union(E.values()))
        hold = (OUT + 2.5 + .15 * WWID - abs(c[1])) / c[2]
        print("angle", a, "size", [round(float(v)) for v in hi - lo], "top", round(float(hi[2])), "grams", round(W), "balance point", [round(float(v), 1) for v in c], "tips fwd", round(math.degrees(math.atan2(SHAFT_X - c[0], c[2]))), "back", round(math.degrees(math.atan2(SHAFT_X + c[0], c[2]))), "| sideways %.3f g, needs 0.566" % hold)
    print("printed new:", {n: round(m.volume() / 1000 * kit.PETG) for n, m in {"cradle": L["cradle"], "big gear": L["gear L"], "servo gear": small(), "post": F["post L"], "hood": F["hood"]}.items()}, "g")
    print("ALL CLEAR" if ok else "NOT CLEAR"); return ok


def picture():
    import sketch
    from PIL import Image, ImageDraw
    sketch.LOOK["now"] = "studio"; R = sketch.rgb
    col = (("wheel", "#d2652c"), ("motor", "#3a3b3e"), ("hood", "#e6dfce"), ("panel", "#2b2c2e"), ("battery", "#3f6fae"), ("board", "#2f7d4f"), ("switch", "#55575a"), ("gear", "#7a1f2b"), ("arm", "#7a1f2b"), ("cradle", "#35373a"), ("phone", "#0c0c0e"), ("sg", "#b9bcc0"), ("servo", "#6f7f98"), ("post", "#e6dfce"))
    C = lambda n: R(next((v for k, v in col if n.startswith(k)), "#2b2c2e"))
    F, P, L = robot()
    eyes = union([kit.rounded_rect(13, 24, 6.4).extrude(.6).rotate([90, 0, 90]).translate([BACK + 8.8, y, LOW + 44]) for y in (-20, 20)])
    def scene(a, eye=True, ph=True, hide=()):
        s = servo_gear(a)
        A = {**F, **P, "sg L": s, "sg R": s.mirror([0, 1, 0]), **{n: place(m, a) for n, m in L.items() if ph or n != "phone"}}
        r = [(m, C(n), False) for n, m in A.items() if not n.startswith(tuple(hide) or ("-",))]
        return r + ([(place(eyes, a), R("#ffffff"), True)] if eye and ph else [])
    W = Image.new("RGB", (1810, 1390), "white"); near = lambda x0, x1, z0, z1: ((x0, 40, z0), (x1, 60, z1))
    views = ((scene(0, False), 48, 26, "Asleep: flat, screen up", {}), (scene(AWAKE), 42, 14, "Awake", {}), (scene(DOWN), 42, 14, "Looking down", {}),
             (scene(0, False, hide=("wheel",)), 62, 8, "The gears asleep (wheels hidden)", {"box_": near(-30, 52, 50, 100)}), (scene(AWAKE, hide=("wheel",)), 62, 8, "The gears awake (wheels hidden)", {"box_": near(-30, 52, 50, 100)}), (scene(AWAKE), 142, 24, "From behind", {}))
    for i, (s, az, el, t, k) in enumerate(views):
        x, y = (i % 3) * 605, (i // 3) * 695
        q = sketch.render(s, az, el, 600, 640, **k); W.paste(q, (x, y + 50)); ImageDraw.Draw(W).text((x + 12, y + 10), t, fill=(40, 40, 40), font=sketch.font(25))
    W.save(os.path.join(g.HERE, "concept_gears.png"))


if __name__ == "__main__":
    print("hinge at", round(PX, 1), PZ, "teeth", NP, NG, "servo turns", DOWN * NG / NP, "degrees")
    ok = check()
    if ok and "--picture" in sys.argv:
        picture()
