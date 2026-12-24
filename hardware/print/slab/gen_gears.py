#!/usr/bin/env python3
"""The Slab's two-gear flip: the phone lies FACE UP when asleep. Same axes as gen_slab.py, on the printed side plates, tray, motors and servos.
A gear on each servo horn turns a half gear that carries the cradle. The half gears turn on pins of the new servo frames, so the servos' shafts carry no phone.
Phone angle: 0 asleep, flat, screen up; 76 awake; 120 looking down. Everything prints without supports, in PETG.
Run: python gen_gears.py [--picture] [--release]"""
import itertools, math, os, sys
import gen_slab as g
import gen_covers as gc
from gen_slab import box, cyl_x, cyl_y, cyl_z, hull, union, pill, kit, both, HX, HZ, OUT, WWID, SHAFT_X
from manifold3d import CrossSection

M, NP, NG = 1.5, 20, 25                       # module, teeth of the servo gear and of a full big gear
RP, RG, GAP = M * NP / 2, M * NG / 2, .1
PZ = 83.0; PX = HX + math.sqrt((RP + RG + GAP) ** 2 - (PZ - HZ) ** 2)            # the hinge, up and in front of the servos
SQ = .54                                      # the screwed-together frame is this much narrower per side than drawn (82.92 across the servo frames, drawn 84)
ARM_OUT, HUB_OUT = 92.99 / 2, 94.30 / 2       # the horns' flat arms and hubs, from the middle: measured by the owner across both
GY0, GY1 = 44.6, 54.6                         # both gears, 10 mm wide
FLOAT = .5                                    # the half gear may move this far sideways on its pin: the V of the teeth lines it up with the servo gear
HELIX = 25                                    # herringbone: the teeth lean this much, one half each way. They run smoother and keep the gears in line; the pair goes on together
PIN, HOLE, CAP = 7.0, 7.3, 10.4               # hinge pin, the half gear's bore, the cap that keeps it on
BACK, LOW, RIM, TOP = 12.0, -4.0, 2.4, 12.0 + 8.75     # phone's back in front of the hinge line, its lower edge below it, wall round it, its glass
PAN, FLOOR = 5.4, 1.6                         # underside of the cradle and thickness of its floor; the phone's camera hangs in between
ZC = LOW + 39                                 # middle of the phone
SEAT_Y = 50.2                                 # the horn screws' heads sit about 4.4 mm outside the horn, in holes that widen at 45 degrees: they print without a ceiling
FOOT = 4.0                                    # the half gear's foot under the cradle
SCREWS = ((31.0, 15.0), (31.0, 27.0))         # M3 x 8 from the phone's side through the cradle into the foot
PEG = LOW + 78.4 + 3.4                        # the two turning arms' screws
ASLEEP, AWAKE, DOWN = 0, 76, 120
MESH = math.degrees(math.atan2(HZ - PZ, HX - PX)) % 360                          # from the hinge to the servo
LOBE = 270 - AWAKE * NG / NP                  # the horn's arm points here when asleep, and straight down when awake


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


def herring(cs, r, hand):
    """The outline (x, z) between GY0 and GY1, turned a little toward both faces, so that the teeth form a V with its tip in the middle. hand: +1 or -1, opposite for a pair."""
    h = (GY1 - GY0) / 2
    m = cs.extrude(h, 12, math.degrees(h * math.tan(math.radians(HELIX)) / r) * hand)
    return (m + m.mirror([0, 0, 1])).rotate([90, 0, 0]).translate([0, GY0 + h, 0])


twist = lambda r: math.degrees((GY1 - GY0) / 2 * math.tan(math.radians(HELIX)) / r)      # how far the teeth have turned at the faces
spin = lambda m, deg: m.rotate([0, -deg, 0])  # counter-clockwise in the side view, x right, z up
place = lambda m, a: m.rotate([0, a - 90.0, 0]).translate([PX, 0, PZ])           # cradle axes to the robot, phone at angle a
TOOTH = MESH - 90 + AWAKE                     # awake, a tooth of the half gear points straight at the servo: this one, in the cradle's axes


def big():
    """Left half gear and its foot in one piece, in the cradle's axes."""
    arc = (TOOTH - 6.5 * 360 / NG, TOOTH + 4.5 * 360 / NG)                        # both ends between two teeth: no thin slivers
    teeth = herring(CrossSection([involute(NG)]).rotate(TOOTH) ^ wedge(*arc, 60), RG, 1)
    s = cyl_y(0, 0, GY0, GY1, 13, 64)
    s += hull([(x, y, z) for y in (GY0, GY1) for x, z in ((PAN, -4), (PAN, 31), (PAN - FOOT, 31), (-9, 13), (-6, -4))])
    s = s ^ box(-60, PAN, 0, 99, -60, 60)
    s += box(PAN - FOOT, PAN, 26.4, GY1, 11, 31)
    s += hull([(PAN - FOOT + .1, y, z) for y in (GY0 - 5, GY1) for z in (17, 31)] + [(PAN - FOOT - 4, y, z) for y in (GY0, GY1) for z in (18, 25)])     # fillet: the foot's root
    s -= cyl_y(HZ - PZ, PX - HX, GY0 - .5, 99, 2 * (RP + M + .6), 96)              # clear of the servo gear
    c = RP + M + .6; s -= kit.Manifold.cylinder(c, 0, c, 96).rotate([-90, 0, 0]).translate([HZ - PZ, GY0 - .5 - c, PX - HX])      # and from there the foot widens at 45 degrees, so that it prints
    s += teeth ^ box(-60, PAN, 0, 99, -60, 60)
    s -= cyl_y(0, 0, 0, 99, HOLE, 64)
    for y, z in SCREWS:
        s -= cyl_x(y, z, -9, 20, 2.8, 24)
    a = math.radians(TOOTH + twist(RG)); r = RG - 1.25 * M - 2.0
    return s - cyl_y(r * math.cos(a), r * math.sin(a), 0, 99, 1.8, 20)             # the dot


def small():
    """Left servo gear, asleep, its axis on the origin. The horn lies in a pocket on the inner side: the pocket turns the gear, two screws only keep it on."""
    m0 = MESH - 180                           # towards the hinge
    gap = m0 - AWAKE * NG / NP                # this gap faces the half gear's tooth when awake
    s = herring(CrossSection([involute(NP)]).rotate(gap + 180 / NP) ^ wedge(gap - 4 * 360 / NP, gap + 7 * 360 / NP, 60), RP, -1)
    s += cyl_y(0, 0, GY0, GY1, 21, 64)
    s += spin(pill([cyl_y(0, 0, GY0, GY1, 15, 48), cyl_y(16.3, 0, GY0, GY1, 10, 40)]), LOBE)
    s -= spin(pill([cyl_y(0, 0, 0, ARM_OUT + .1, 7.1, 48), cyl_y(16.3, 0, 0, ARM_OUT + .1, 4.3, 32)]) + cyl_y(0, 0, 0, HUB_OUT + .25, 7.1, 48), LOBE)
    s -= cyl_y(0, 0, 0, 99, 5.4, 32)          # the servo's own screw and its driver
    for d in (8.8, 16.7):                     # over the horn's third hole and its last one
        two = lambda f: pill([f.translate([d - .4, 0, 0]), f.translate([d + .4, 0, 0])])
        s -= spin(two(cyl_y(0, 0, 0, 99, 2.3, 20)), LOBE)
        s -= spin(two(pill([cyl_y(0, 0, SEAT_Y, SEAT_Y + .01, 2.3, 32), cyl_y(0, 0, SEAT_Y + 1.45, 99, 5.2, 32)])), LOBE)
    a = math.radians(gap - twist(RP)); r = RP - 1.25 * M - 2.0
    return s - cyl_y(r * math.cos(a), r * math.sin(a), 0, 99, 1.8, 20)             # the dot


def servo_gear(a):
    return spin(small(), a * NG / NP).translate([HX, 0, HZ])


def cap():
    return cyl_y(PX, PZ, GY1 + FLOAT + .05, GY1 + FLOAT + 1.65, CAP, 48) - cyl_y(PX, PZ, 0, 99, 3.4, 24)


def post():
    """Left servo frame with the hinge pin, as it sits on the drawn side plate; replaces gen_slab.frame(). Same two M3 x 10 screws."""
    w = SQ; c = HX - g.SV_OFF; y1 = GY0 - FLOAT + w                                  # the frame sits w further in than drawn, so everything here stands w further out
    s = g.frame()
    s += pill([cyl_y(PX, PZ, OUT, y1, 9.6, 48), box(12, 15, OUT, y1, 74, 80)]) + hull([(x, y, z) for y in (OUT, OUT + 5) for x, z in ((8.6, 80.5), (15, 80), (15, 60), (8.6, 58))])
    s += hull([(x, y, z) for y in (OUT, OUT + 5) for x, z in ((14, 60), (14, 66), (PX - 3, PZ - 2), (PX + 3, PZ - 4), (22, 72))])
    s += box(c - 19.6, c - 16.0, OUT, OUT + 5, 70, PZ + PAN - .4)                 # the sleeping cradle rests on this
    s -= box(c + g.POCKET[0], c + g.POCKET[1], 0, 99, HZ + g.POCKET[2], HZ + g.POCKET[3])
    s -= cyl_y(HX, HZ, OUT + 5.01, 99, 2 * (RP + M + .8), 64)
    s += cyl_y(PX, PZ, OUT, GY1 + FLOAT + w, PIN, 48)
    s -= cyl_y(PX, PZ, OUT + 1, 99, 2.7, 24)                                      # M3 x 10 or longer through the cap; it also stiffens the pin
    for x, z in g.FRAME:
        s -= cyl_y(x, z, 0, 99, 3.4, 24) + cyl_y(x, z, OUT + 2, 99, 6.6, 32)
    for x in (c - g.SV_SCREW, c + g.SV_SCREW):
        s -= cyl_y(x, HZ, 0, 99, 1.7, 16)
    return s


def phone():
    return g.phone().translate([BACK + 2.0, 0, LOW - g.PZ - .4])


def slab(lx, ly, r, a, b):                    # rounded plate across the phone, from x = a to b
    return kit.rounded_rect(lx, ly, r).extrude(b - a).rotate([90, 0, 90]).translate([a, 0, ZC])


def cradle():
    """A shallow tray with a sloping underside. The phone's lower long edge slides under two fixed lips, two arms turn over the upper one. Prints on its back."""
    o = lambda i, a, b: slab(2 * (g.PL + RIM - i), g.PH + 2 * (RIM - i), max(11 - i, 3), a, b)
    solid = lambda d: pill([o(4.6 + d, PAN + d, PAN + d + .02), o(d, PAN + 4.6 + d * .4, BACK + 1)]) + o(d, BACK, TOP)
    pocket = slab(2 * g.PL, g.PH, 8, BACK, TOP + 5)
    s = solid(0) - pocket
    q = lambda i, a, b: slab(2 * (g.PL + RIM - i), g.PH + 2 * (RIM - i), 3, a, b)
    core = slab(2 * (g.PL - 3), g.PH - 6, 3, PAN, BACK + .1) ^ pill([q(4.6 + 1.9, PAN + FLOOR, PAN + FLOOR + .02), q(1.9, PAN + 6.2, BACK + 1)])
    s -= core
    ribs = both(box(PAN + .1, BACK, 26.4, 28.4, -40, 120)) + both(box(PAN + .1, BACK, 38.8, 40.8, -40, 120)) + both(box(PAN + .1, BACK, 26.4, 40.8, 9, 33))
    ribs += box(PAN + .1, BACK, -66, -64, -40, 120)
    s += ribs ^ (solid(.2) - pocket)
    for y0, y1, z0, z1 in ((-22.4, 22.4, 5, 65), (-61, -44, 5, 65), (54, 73, 7, 63)) + tuple((*sorted((e * 30.4, e * 36.8)), 39, 65) for e in (1, -1)):      # less plastic
        r = min(4, (y1 - y0) / 2 - .1)
        s -= kit.rounded_rect(y1 - y0, z1 - z0, r).extrude(6.4).rotate([90, 0, 90]).translate([PAN - 1, (y0 + y1) / 2, (z0 + z1) / 2])
    s -= box(BACK, TOP - 1.4, -62, 62, ZC - g.PH / 2 - 1.0, ZC + g.PH / 2 + 1.0) - box(0, 99, -62, 62, ZC - g.PH / 2 + .01, ZC + g.PH / 2 - .01)              # the phone's buttons stay free
    s -= box(BACK + .8, TOP + 1, -99, -g.PL + 1, ZC - 27, ZC + 27)                # charging plug and loudspeaker
    lo = ZC - g.PH / 2
    for y in (-34, 34):                       # the fixed lips, sloped underneath so that they print without supports
        s += hull([(x, y + d, z) for d in (-8, 8) for x, z in ((TOP - 2.5, lo - RIM), (TOP + .3, lo - RIM), (TOP + 1.9, lo - RIM + .8), (TOP + 1.9, lo + 2.0), (TOP + 1.5, lo + 2.0), (TOP + .3, lo + .2), (TOP - 2.5, lo - 1.2))])
    for y in (-50, 50):
        s += pill([cyl_x(y, PEG, BACK + 3, TOP + .2, 8.0, 40), box(BACK - 2, TOP + .2, y - 5.5, y + 5.5, PEG - 3.0, PEG - 1.1)])       # sloping 45 degrees underneath
    s -= pocket ^ box(BACK, TOP + .25, -99, 99, lo, lo + g.PH)
    for y in (-50, 50):
        s -= cyl_x(y, PEG, TOP - 8, TOP + 2, 2.7, 24)
    for y, z in SCREWS:
        for e in (1, -1):                     # a little room sideways: the frame's width decides
            s -= pill([cyl_x(e * y + d, z, 0, 99, 3.4, 24) for d in (-.8, .8)]) + pill([cyl_x(e * y + d, z, BACK - 3.0, 99, 6.2, 32) for d in (-.8, .8)])
    return s


def arm(y):
    """Turning arm over the upper edge. It covers 2.2 mm of the glass: the picture starts about 2.5 mm in."""
    x0, x1, e = TOP + .3, TOP + 2.5, LOW + 78.0
    return pill([cyl_x(y, PEG, x0, x1, 7.6, 40), box(x0, x1, y - 3.4, y + 3.4, e - 2.2, e)]) - cyl_x(y, PEG, 0, 99, 3.4, 24)


def hood():
    """Rear cover over the boards. Two M3 x 8 screws from below at the back, as the old top cover; four ribs stand on the tail's walls."""
    def solid(d):
        up = [(-93 + d, 60), (-93 + d, 92 - .4 * d), (-85 + .6 * d, 102 - d), (-64 - .5 * d, 102 - d), (-57 - d, 94 - .4 * d), (-57 - d, 60)]
        return hull([(x, y, z) for y in (-46 + d, 46 - d) for x, z in up] + [(x, y, min(z, 94 - d)) for y in (-54 + d, 54 - d) for x, z in up if z < 95])
    low = 72.3; top = g.TRAY + g.TRAY_T
    s = (solid(0) - solid(1.2)) ^ (box(-200, 0, -99, 99, low, 200) + box(-200, -90, -36.9, 36.9, gc.ZB, 200))
    s -= box(-70, 0, -37, 37, 70, 76)                                             # over the boards' front ends
    for x, y in g.COVER_SCREWS[:2]:
        s += (cyl_z(x, y, top + .1, 101.5, 7.4, 40) + box(-92.5, x, y - 1, y + 1, gc.ZB, 101.5)) ^ (solid(.4) + box(-92.5, -80, -30, 30, top, 80))
        s -= cyl_z(x, y, 0, top + 12, 2.6, 24)
    for x in (-81, -62):
        s += both(box(x, x + 1.4, 35.6, 60, low, 200)) ^ solid(.4)
    for i in range(6):
        s -= box(-82 + 4 * i, -80.4 + 4 * i, 6, 34, 95, 110)
    return s


def new():
    p, b = post().translate([0, -SQ, 0]), big()
    fix = {"post L": p, "cap L": cap(), "hood": hood()}
    fix.update({"post R": p.mirror([0, 1, 0]), "cap R": cap().mirror([0, 1, 0])})
    lift = {"cradle": cradle(), "gear L": b, "gear R": b.mirror([0, 1, 0]), "arm L": arm(50), "arm R": arm(-50)}
    return fix, lift


def old():
    """What the owner has, the side plates and all that hangs on them moved in by SQ, and the closed lower body."""
    F, P = g.fixed(); C, _ = gc.covers()
    A = {n: m for n, m in {**F, **P}.items() if not n.startswith("frame")}
    A.update({n: C[n] for n in ("nose", "tail", "panel L", "panel R")})
    for n in A:
        if n.startswith(("side", "motor", "wheel", "panel")):
            A[n] = A[n].translate([0, -SQ if n[-1] == "L" else SQ, 0])
    return A


def check():
    A = old(); F, L = new(); L = {**L, "phone": phone()}; ok = True
    say = lambda q: [[round(float(v), 1) for v in p] for p in kit._bounds(q)]
    for n, m in {**F, **L, "servo gear": small()}.items():
        if len(m.decompose()) != 1:
            print("IN PIECES:", n, [round(q.volume(), 1) for q in m.decompose()]); ok = False
    for (a, m), (b, q) in [*itertools.combinations(F.items(), 2), *itertools.combinations(L.items(), 2), *itertools.product(F.items(), A.items())]:
        v = (m ^ q).volume()
        if v > .3 and not (a.startswith("post") and b.startswith("servo") and v < 25):                                       # the servo pushes into its frame with no play drawn
            print("overlap", a, "/", b, round(v, 1), say(m ^ q)); ok = False
    H = {**A, **F}; worst = {}
    for a in range(0, DOWN + 1, 2):
        s = {"sg L": servo_gear(a)}; s["sg R"] = s["sg L"].mirror([0, 1, 0]); T = {n: place(m, a) for n, m in L.items()}
        for (n, m), (k, q) in [*itertools.product(T.items(), {**H, **s}.items()), *itertools.product(s.items(), H.items())]:
            if n.startswith("sg") and k.startswith("servo"):
                continue                                                              # the horn sits in its pocket
            v = (m ^ q).volume()
            if v > worst.get((n, k), (.2,))[0]:
                worst[n, k] = (round(v, 1), a, say(m ^ q))
    for k, v in worst.items():
        print("hits while turning:", k, v); ok = False
    horn = pill([cyl_y(HX, HZ, ARM_OUT - 2.2, ARM_OUT, 6.7, 48), cyl_y(HX, HZ - 16.3, ARM_OUT - 2.2, ARM_OUT, 3.9, 32)]) + cyl_y(HX, HZ, ARM_OUT - 2.2, HUB_OUT, 6.7, 48)      # sizes off the owner's photos
    v = (servo_gear(AWAKE) ^ horn).volume()
    print("horn in its pocket, awake, pointing straight down: overlap %.2f" % v); ok = ok and v < .3
    slack = []                                    # do the teeth really mesh? Turn the servo gear further each way until it touches
    for a in range(0, DOWN + 1, 10):
        t = place(L["gear L"], a); f = lambda d: (servo_gear(a + d) ^ t).volume()
        slack.append([next((k / 4 for k in range(1, 40) if f(e * k / 4) > .15), 99) for e in (1, -1)])
    print("play of the phone in the gears: %.2f to %.2f degrees each way" % (min(map(min, slack)), max(map(max, slack)))); ok = ok and max(map(max, slack)) < 2 and min(map(min, slack)) >= .5
    t0 = place(L["gear L"], 60); off = [round((servo_gear(60) ^ t0.translate([0, d, 0])).volume(), 2) for d in (-FLOAT, -.3, .3, FLOAT)]
    print("teeth when the two gears sit 0.5 and 0.3 mm out of line sideways: overlap", off); ok = ok and max(off) < .3
    pair = place(L["gear L"], AWAKE) + servo_gear(AWAKE)
    slide = max((pair.translate([0, d, 0]) ^ q).volume() for d in range(1, 40, 2) for k, q in H.items() if k != "cap L" and not k.startswith("servo"))
    print("the pair slides on together from outside, awake: worst overlap %.2f" % slide); ok = ok and slide < .3
    gap = min((place(union(L.values()), a).min_gap(union([q for n, q in H.items() if not n.startswith(("cap", "post"))]), 5), a) for a in range(0, DOWN + 1, 4))
    print("closest the turning parts come to anything but the hinge: %.2f mm at %d degrees" % gap)
    W = lambda q: sum(g.grams(n, m) for n, m in q.items()); C = lambda q: sum(g.grams(n, m) * kit._centroid(m) for n, m in q.items()) / W(q)
    r = math.hypot(C(L)[0], C(L)[2]); t = W(L) * 9.81 * r / 1e6 * NP / NG
    print("lifted %.0f g, %.0f mm from the hinge; at the servos %.3f Nm = %.0f%% of two MG90S at 4.8 V (0.353)" % (W(L), r, t, t / .353 * 100))
    need = .8 * math.cos(math.pi / 4)
    for look, drop in (("bare frame", ("hood", "nose", "tail", "panel")), ("full body", ("-",))):
        for a in (ASLEEP, AWAKE, DOWN):
            E = {**{n: m for n, m in H.items() if not n.startswith(drop)}, **{n: place(m, a) for n, m in L.items()}, "gear sL": servo_gear(a), "gear sR": servo_gear(a).mirror([0, 1, 0])}
            q = C(E); lo, hi = kit._bounds(union(E.values())); hold = (OUT - SQ + 1.0 + .15 * WWID - abs(q[1])) / q[2]; an = lambda d: round(math.degrees(math.atan2(d, q[2])))      # wheels 1 mm from the plates, as measured
            print("%-10s %3d size" % (look, a), [round(float(v)) for v in hi - lo], "grams", round(W(E)), "tips: forward", an(SHAFT_X - q[0]), "back", an(SHAFT_X + q[0]), "| sideways %.3f g, needs %.3f" % (hold, need))
            ok = ok and hold > need
    print("ALL CLEAR" if ok else "NOT CLEAR"); return ok


def lay(m, r):
    m = m.rotate(r); lo, _ = kit._bounds(m)
    return m.translate([-float(v) for v in lo])


def plates():
    at = lambda m, x, y: m.translate([x, y, 0])
    c = lay(cradle(), [0, -90, 0])                # on its back
    a = lay(arm(50), [0, -90, 0])
    p = post(); b, s = big(), small(); r = lambda m: m.mirror([0, 1, 0])
    lo, hi = kit._bounds(c); w = float(hi[0])
    return {"slab_3_phone_cradle": c + union([at(a, w + 5, 5 + 16 * i) for i in range(3)]),                                      # one spare arm
            "slab_4_servo_frames": at(lay(p, [90, 0, 0]), 0, 0) + at(lay(r(p), [-90, 0, 0]), 0, 50),
            "slab_5_gears": at(lay(b, [-90, 0, 0]), 0, 0) + at(lay(r(b), [90, 0, 0]), 45, 0) + at(lay(s, [-90, 0, 0]), 0, 60) + at(lay(r(s), [90, 0, 0]), 45, 60) + union([at(lay(cap(), [90, 0, 0]), 90, 5 + 15 * i) for i in range(3)]),
            "cover_1_rear_hood": lay(hood(), [180, 0, 0])}


if __name__ == "__main__":
    ok = check()
    for n, m in plates().items():
        g.save(n, m)
    if "--picture" in sys.argv:
        import gear_pictures; gear_pictures.main()
