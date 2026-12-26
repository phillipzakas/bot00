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
SCREWS = ((31.0, 15.0), (31.0, 27.0))         # M3 x 6 from the phone's side through the cradle into the foot; longer ones would touch the servo towers
SINK = 4.6                                    # their heads lie this deep
PL = 84.2                                     # the pocket's half length: 168.4 mm, for the 167.2 of the Moto G Power 5G (2024)
PEG = 42.8                                    # the clips' screws, this far above and below the pocket's middle
CLIPS = ((50, 1), (-50, 1), (28, -1), (-28, -1))                                 # y; upper or lower edge. The lower pair passes between the front wheels
REACH, CLIP_T = 16.0, 3.0                     # a clip's length from its screw (10 mm longer than up to R11) and thickness; 10.6 wide (3 mm wider)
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


THICK = 6.5                                   # the hinge arm's thickness next to the servo gear; round the pin it is 7.6


def post():
    """Left servo frame with the hinge pin, as it sits on the drawn side plate; replaces gen_slab.frame(). Same two M3 x 10 screws.
    One solid block carries the pin and runs into the servo's shelf; a steel screw goes through the whole pin, because printed layers are weakest exactly there."""
    w = SQ; c = HX - g.SV_OFF; y1 = GY0 - FLOAT + w                                  # the frame sits w further in than drawn, so everything here stands w further out
    pr = lambda pts, y0, y: CrossSection([pts]).extrude(y - y0).rotate([90, 0, 0]).translate([0, y, 0])
    boss = [(PX + 4.8 * math.cos(math.radians(q)), PZ + 4.8 * math.sin(math.radians(q))) for q in range(-30, 121, 6)]
    s = g.frame()
    s += pr([(29.6, 76.5), *boss, (12.0, 80.0), (9.0, 80.0), (6.0, 82.4), (c - 19.0, 82.4), (c - 22.8, 66.0), (c - 22.8, 57.0), (c - 20.5, 55.4), (9.4, 55.4), (12.2, 57.6), (12.6, 63.2), (24.5, 63.2), (28.5, 69.0)], OUT, y1)      # a beam all round the servo, over both frame screws
    s += box(c - 19.6, c - 16.0, OUT, OUT + 5, 70, PZ + PAN - .4)                 # the sleeping cradle rests on this
    s -= box(c + g.POCKET[0], c + g.POCKET[1], 0, 99, HZ + g.POCKET[2], HZ + g.POCKET[3])
    s -= cyl_y(HX, HZ, OUT + THICK, 99, 2 * (RP + M + .8), 64)
    s += cyl_y(PX, PZ, OUT, GY1 + FLOAT + w, PIN, 48)
    s -= cyl_y(PX, PZ, 0, 99, 2.7, 24) + cyl_y(PX, PZ, OUT + 5, 99, 3.3, 24)      # the long screw bites only behind the pin, so that it pulls the pin's layers together
    for x, z in g.FRAME:
        s -= cyl_y(x, z, 0, 99, 3.4, 24) + cyl_y(x, z, OUT + 4, 99, 6.6, 32)                             # 4 mm under the heads; the screws still bite 6 mm
    for x in (c - g.SV_SCREW, c + g.SV_SCREW):
        s -= cyl_y(x, HZ, 0, 99, 1.7, 16)
    return s


IP, MOTO, MG = 163.4, "Moto G Power 5G 2024", (167.22, 76.44)                    # the iPhone 17 Pro Max's length; the Moto's length and width


def phone(which="iPhone 17 Pro Max"):
    """In the cradle's axes, lying against the lower wall, camera end at the left."""
    if which == "iPhone 17 Pro Max":
        return g.phone().translate([BACK + 2.0, PL - .2 - IP / 2, LOW - g.PZ - .4])
    # length, width, thickness; camera: from the top end, from the lower long edge, height. Sizes as published. The Moto's camera block is read off the owner's photo, its height is a guess on the high side
    l, w, t, (y0, y1, z0, z1, h) = {"iPhone 14": (146.7, 71.5, 7.8, (4, 41, 4, 41, 3.4)), MOTO: (*MG, 8.5, (1, 47.5, 1.2, 33, 3.2))}[which]
    lo, end = ZC - g.PH / 2 + .1, PL - .2
    s = kit.rounded_rect(l, w, 10).extrude(t).rotate([90, 0, 90]).translate([BACK, end - l / 2, lo + w / 2])
    return s + kit.rounded_rect(y1 - y0, z1 - z0, 8).extrude(h + 1).rotate([90, 0, 90]).translate([BACK - h, end - (y0 + y1) / 2, lo + (z0 + z1) / 2])


FIT = {"iPhone 17 Pro Max": (82, 82), MOTO: (65, 82), "iPhone 14": (0, 82)}      # how far the upper and lower clips are turned toward the middle; 0 points straight at the phone


def slab(lx, ly, r, a, b):                    # rounded plate across the phone, from x = a to b
    return kit.rounded_rect(lx, ly, r).extrude(b - a).rotate([90, 0, 90]).translate([a, 0, ZC])


def cradle():
    """A shallow tray with a sloping underside. The phone is laid in from the front, then four clips turn over its edges. Prints on its back."""
    o = lambda i, a, b: slab(2 * (PL + RIM - i), g.PH + 2 * (RIM - i), max(11 - i, 3), a, b)
    solid = lambda d: pill([o(4.6 + d, PAN + d, PAN + d + .02), o(d, PAN + 4.6 + d * .4, BACK + 1)]) + o(d, BACK, TOP)
    pocket = slab(2 * PL, g.PH, 8, BACK, TOP + 5)
    s = solid(0) - pocket
    q = lambda i, a, b: slab(2 * (PL + RIM - i), g.PH + 2 * (RIM - i), 3, a, b)
    core = slab(2 * (PL - 3), g.PH - 6, 3, PAN, BACK + .1) ^ pill([q(4.6 + 1.9, PAN + FLOOR, PAN + FLOOR + .02), q(1.9, PAN + 6.2, BACK + 1)])
    s -= core
    ribs = both(box(PAN + .1, BACK, 26.4, 28.4, -40, 120)) + both(box(PAN + .1, BACK, 38.8, 40.8, -40, 120)) + both(box(PAN + .1, BACK, 26.4, 40.8, 9, 33))
    ribs += box(PAN + .1, BACK, -66, -64, -40, 120)
    s += ribs ^ (solid(.2) - pocket)
    for y0, y1, z0, z1 in ((-22.4, 22.4, 5, 65), (-61, -44, 5, 65), (54, 73, 7, 63)) + tuple((*sorted((e * 30.4, e * 36.8)), 39, 65) for e in (1, -1)):      # less plastic
        r = min(4, (y1 - y0) / 2 - .1)
        s -= kit.rounded_rect(y1 - y0, z1 - z0, r).extrude(6.4).rotate([90, 0, 90]).translate([PAN - 1, (y0 + y1) / 2, (z0 + z1) / 2])
    s -= box(BACK, TOP - 1.4, -62, 62, ZC - g.PH / 2 - 1.0, ZC + g.PH / 2 + 1.0) - box(0, 99, -62, 62, ZC - g.PH / 2 + .01, ZC + g.PH / 2 - .01)              # the phone's buttons stay free
    s -= box(BACK + .8, TOP + 1, -99, -PL + 1, ZC - 27, ZC + 27)                # charging plug and loudspeaker
    lo = ZC - g.PH / 2
    for y, e in CLIPS:                        # bosses for the clips' screws, sloping 45 degrees underneath
        b = pill([cyl_x(y, PEG, BACK + 3, TOP + .2, 8.0, 40), box(BACK - 2, TOP + .2, y - 5.5, y + 5.5, PEG - 3.0, PEG - 1.1)])
        s += (b if e > 0 else b.mirror([0, 0, 1])).translate([0, 0, ZC])
    s -= pocket ^ box(BACK, TOP + .25, -99, 99, lo, lo + g.PH)
    for y, e in CLIPS:
        s -= cyl_x(y, ZC + e * PEG, TOP - 8, TOP + 2, 2.7, 24)
    # the Moto's camera block fills this corner almost to the phone's edges: a deeper bed there, with 1.2 mm of sloping wall left outside it
    s -= slab(2 * (PL - .5), g.PH - 1.0, 7.5, BACK - 3.8, BACK + .1) ^ box(0, 99, 34, 99, lo, lo + 35) ^ pill([q(4.7, PAN + FLOOR, PAN + FLOOR + .02), q(1.7, PAN + 4.6, BACK + 1)])
    for y, z in SCREWS:
        for e in (1, -1):                     # a little room sideways: the frame's width decides
            s -= pill([cyl_x(e * y + d, z, 0, 99, 3.4, 24) for d in (-.8, .8)]) + pill([cyl_x(e * y + d, z, BACK - SINK, 99, 6.2, 32) for d in (-.8, .8)])
    return s


def clip(y, e, turned=0.0):
    """One clip on its boss. turned: degrees from pointing straight at the phone toward the middle; 180 is out of the way."""
    x0, x1 = TOP + .3, TOP + .3 + CLIP_T
    c = pill([cyl_x(0, 0, x0, x1, 6.7, 40), cyl_x(-3.8, 1.5 - REACH, x0, x1, 3.0, 24), cyl_x(3.8, 1.5 - REACH, x0, x1, 3.0, 24), box(x0, x1, -5.3, 5.3, 1.5 - REACH, 4.5 - REACH)]) - cyl_x(0, 0, 0, 99, 3.4, 24)
    c = c.rotate([-math.copysign(turned, y), 0, 0]).translate([0, y, PEG])
    return (c if e > 0 else c.mirror([0, 0, 1])).translate([0, 0, ZC])


def clips(which="iPhone 17 Pro Max", turned=None):
    up, low = turned or FIT[which]
    return {"arm %d" % i: clip(y, e, up if e > 0 else low) for i, (y, e) in enumerate(CLIPS)}


def spacer():
    """Fills the pocket round an iPhone 14, so that it cannot slide: 7 mm along the upper edge, 18 at the charging end. The charging port and the volume buttons stay free."""
    lo, top = ZC - g.PH / 2, ZC + g.PH / 2; x1 = BACK + 6.0; y0, y1 = -PL + .2, PL - .2 - 146.7 - .3
    s = box(BACK, x1, y0, 0, lo + 71.9, top - .2) + box(BACK, x1, y0, y1, 44, top - .2) + box(BACK, x1, y0, y1, lo + .2, 19) + box(BACK, BACK + .8, y0, y1, 18, 45)
    s -= cyl_x(y1, lo + 71.9, 0, 99, 5, 24)                                       # room for the phone's corner
    return s ^ slab(2 * PL - .4, g.PH - .4, 7.8, 0, 99)


def end_piece():
    """Stops an iPhone 17 Pro Max from sliding in the longer pocket. A tongue under the phone holds the piece in place; charging port and loudspeakers stay free."""
    lo, top = ZC - g.PH / 2, ZC + g.PH / 2; y0, y1 = -PL + .2, PL - .2 - IP - .2
    s = union([])
    for z0, z1 in ((lo + .2, ZC - 21), (ZC + 21, top - .2)):
        s += box(BACK + .05, BACK + 8.2, y0, y1, z0, z1)
        a, b = max(z0, lo + 6), min(z1, top - 6)
        s += hull([(x, y, z) for z in (a, b) for x, y in ((BACK - .25, -PL + 3.65), (BACK - 2.4, -PL + 5.8), (BACK - 2.4, -69), (BACK - .25, -69))]) + box(BACK - .5, BACK + .1, -PL + 3.65, y1, a, b)
    return (s + box(BACK + .05, BACK + .7, y0, y1, ZC - 22, ZC + 22)) ^ slab(2 * PL - .4, g.PH - .4, 7.8, 0, 99)


def strip():
    """Fills the 2 mm above the narrower Moto. The upper clips hold it down."""
    top = ZC + g.PH / 2
    return box(BACK + .05, BACK + 8.2, -58, 58, ZC - g.PH / 2 + .1 + MG[1] + .15, top - .1)


EXTRA = {"iPhone 17 Pro Max": end_piece, MOTO: strip, "iPhone 14": spacer}         # the piece that goes in with each phone


def hood():
    """Rear cover over the boards. Two M3 x 8 screws from below at the back, as the old top cover; four ribs stand on the tail's walls."""
    def solid(d):
        up = [(-93 + d, 60), (-93 + d, 92 - .4 * d), (-85 + .6 * d, 102 - d), (-64 - .5 * d, 102 - d), (-57 - d, 94 - .4 * d), (-57 - d, 60)]
        return hull([(x, y, z) for y in (-46 + d, 46 - d) for x, z in up] + [(x, y, min(z, 94 - d)) for y in (-54 + d, 54 - d) for x, z in up if z < 95])
    low = 72.3; top = g.TRAY + g.TRAY_T
    s = (solid(0) - solid(1.2)) ^ (box(-200, 0, -99, 99, low, 200) + box(-200, -90, -36.9, 36.9, gc.ZB, 200))
    s -= box(-70, 0, -37, 37, 70, 86)                                             # over the boards' power plugs and the servo leads, which come in here
    for x, y in g.COVER_SCREWS[:2]:
        s += (cyl_z(x, y, top + .1, 101.5, 7.4, 40) + box(-92.5, x, y - 1, y + 1, gc.ZB, 101.5)) ^ (solid(.4) + box(-92.5, -80, -30, 30, top, 80))
        s -= cyl_z(x, y, 0, top + 12, 2.6, 24)
    for x in (-81, -73):                      # in front of these the tail's walls are cut down for the motor leads
        s += both(box(x, x + 1.4, 35.6, 60, low, 200)) ^ solid(.4)
    for i in range(6):
        s -= box(-82 + 4 * i, -80.4 + 4 * i, 6, 34, 95, 110)
    return s


def middle():
    """Closes the middle between hood and front deck, over servos and switches; no screws. Its front end reaches under the deck's back edge, its back end lies under the
    hood's front wall, two pairs of ribs hold it between the servos' ends. Prints on its top face: every slope is 45 degrees or steeper."""
    top, w, wide, t, b = 85.6, 27.6, 36.0, 1.2, 5.6                               # top face; half widths beside the servos and behind them; wall; bevel along the sides
    def solid(d):
        k = .414 * d
        pts = [(-61.0, 50), (-61.0, top - d), (-2.5 - k, top - d), (3.8 - 1.25 * d, 79.3 - .3 * d), (15.4 - 1.12 * d, 56.0), (15.4 - 1.12 * d, 50)]
        body = CrossSection([pts[::-1]]).extrude(198).rotate([90, 0, 0]).translate([0, 99, 0])
        roof = lambda h, x0, x1: hull([(x, y, z) for x in (x0, x1) for y, z in ((-h + d, 50), (h - d, 50), (h - d, top - b - k), (-h + d, top - b - k), (h - b - k, top - d), (-h + b + k, top - d))])
        return body ^ (roof(w, -61 - d, 30) + roof(wide, -61 - d, -35.0 - d)) - both(box(7.0 - d, 30, 22.6 - d, 99, 0, 67.4 + d))      # narrower between the side plates' two ribs
    s = solid(0) - solid(t)
    s -= box(-99, -35 - t, -99, 99, 0, 74) + box(-35 - t, -22.2, -99, 99, 0, 72) + box(-22.2, 1.4, -99, 99, 0, 79.4) + box(1.4, 99, -99, 99, 0, 56)      # above leads, servos and tray
    for x in (-23.6, 1.6):                    # against both ends of the servos
        s += both(box(x, x + t, 21.5, w - .1, 72, top)) ^ solid(.2)
    return s - kit.rounded_rect(30, 20, 4).extrude(40).translate([-36, 0, 70])    # to reach both switches


def new():
    p, b = post().translate([0, -SQ, 0]), big()
    fix = {"post L": p, "cap L": cap(), "hood": hood(), "middle": middle()}
    fix.update({"post R": p.mirror([0, 1, 0]), "cap R": cap().mirror([0, 1, 0])})
    lift = {"cradle": cradle(), "gear L": b, "gear R": b.mirror([0, 1, 0]), **clips()}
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


def plugs():
    """Room the plugs and leads at the boards need, boards 2 mm outward (README, "Wire it"). No cover may enter it."""
    r = {"motor plug": box(-68.5, -63.9, 33, 38, 66, 71.5), "motor lead": box(-66, -47, 33.2, 37.5, 66, 70), "servo plugs": box(-75, -66, 10, 27, 70, 96),
         "servo lead": box(-66, -47, 9, 28, 76, 84), "power plug": box(-59.2, -47, 13.4, 23.6, 66, 78), "Dupont pair": box(-50, -47.2, 1.2, 28.6, 63, 69)}
    return {n: both(m) for n, m in r.items()}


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
    for (a, m), (b, q) in itertools.product(plugs().items(), {**A, **F}.items()):
        if b.startswith(("hood", "middle", "nose", "tail", "panel")) and (m ^ q).volume() > .05:
            print("in the way of a", a, ":", b, say(m ^ q)); ok = False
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
    lo = ZC - g.PH / 2; c0 = L["cradle"]
    for which, turned in FIT.items():             # each phone: does it lie in the cradle, and do the clips hold it?
        q = phone(which); hit = (q ^ c0).volume() + (q ^ EXTRA[which]()).volume() + (EXTRA[which]() ^ c0).volume()
        b = kit._bounds(q); edge = {1: float(b[1][2]), -1: float(b[0][2])}
        over = []; free = []
        for y, e in CLIPS:
            m = clip(y, e, turned[0] if e > 0 else turned[1]); f = (m.translate([-1.5 - .3 - (TOP - float(b[1][0])), 0, 0]) ^ q)
            z = kit._bounds(f); over.append(round(float(edge[1] - z[0][2]) if e > 0 else float(z[1][2]) - edge[-1], 1)); free.append(round((clip(y, e, 180).translate([-2, 0, 0]) ^ q).volume(), 2))
        print("%-18s overlap with the cradle %.2f; clips reach over its edge by %s mm, gap to the glass %.2f mm; turned away they clear it: %s" % (which, hit, over, TOP + .3 - float(b[1][0]), max(free) < .05))
        ok = ok and hit < .3 and min(over) > 1.5 and max(free) < .05
    bad = {}
    for turned in ((0, 0), (45, 45), (90, 90)):   # clips at any angle between straight and sideways must pass everything
        J = union([*clips(turned=turned).values(), *(cyl_x(y, ZC + e * PEG, TOP + 3, TOP + .3 + CLIP_T + 3, 5.7, 24) for y, e in CLIPS)])      # with their screws' heads
        for a in range(0, DOWN + 1, 3):
            t = place(J, a)
            for k, q in H.items():
                v = (t ^ q).volume()
                if v > .2:
                    bad[k, turned] = max(bad.get((k, turned), (0,)), (round(v, 1), a, say(t ^ q)), key=lambda w: w[0])
    for k, v in bad.items():
        print("a clip hits", k, v); ok = False
    print("four clips with screw heads, straight to sideways, through the whole flip:", "touch nothing" if not bad else "HIT")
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
    for look, drop in (("bare frame", ("hood", "middle", "nose", "tail", "panel")), ("full body", ("-",))):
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
    p = post(); b, s = big(), small(); r = lambda m: m.mirror([0, 1, 0])
    k = lay(clip(50, 1), [0, -90, 0])
    return {"slab_3_phone_cradle": c,
            "slab_6_clips": union([at(k, 24 * (i % 3), 15 * (i // 3)) for i in range(5)]),                                      # one spare
            "slab_7_iphone_14_spacer": lay(spacer(), [0, -90, 0]),
            "slab_8_end_piece_and_strip": lay(end_piece(), [90, 0, 0]) + at(lay(strip(), [0, -90, 0]), 25, 0),
            "slab_4_servo_frames": at(lay(p, [90, 0, 0]), 0, 0) + at(lay(r(p), [-90, 0, 0]), 0, 50),
            "slab_5_gears": at(lay(b, [-90, 0, 0]), 0, 0) + at(lay(r(b), [90, 0, 0]), 45, 0) + at(lay(s, [-90, 0, 0]), 0, 60) + at(lay(r(s), [90, 0, 0]), 45, 60) + union([at(lay(cap(), [90, 0, 0]), 90, 5 + 15 * i) for i in range(3)]),
            "cover_1_rear_hood": lay(hood(), [180, 0, 0]),
            "cover_5_middle_panel": lay(middle(), [180, 0, 0])}


if __name__ == "__main__":
    ok = check()
    for n, m in plates().items():
        g.save(n, m)
    if "--picture" in sys.argv:
        import gear_pictures; gear_pictures.main()
