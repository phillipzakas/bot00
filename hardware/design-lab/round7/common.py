"""Round 7: Tacet round the owner's own parts, with a face that sleeps screen-down and wakes by flipping up. Sizes in mm.

Parts, from the makers' drawings (measure yours): Hiwonder mecanum wheel 65 across and about 31.5 wide, TT gear motor
70 x 22.5 x 18.8 (common size), WonderLLM P4C5 60 x 44 x 22 with a 10 mm camera bump, FS90R servo with a 60 mm wheel.
NOT known: the size of the 5 V battery pack. A two-cell pack of 75 x 40 x 21 is assumed.

up: 76 awake, 120 looking down, 180 asleep with the screen against the body. The hinge is BEHIND the face.
"""
import math
import kit, sketch
from kit import CrossSection, box, cyl_x, cyl_y, cyl_z

HULL, WORKS, RUBBER, RUST, STEEL, ORANGE, GREY = "#dfd6c2", "#3b3c3e", "#242527", "#98432f", "#a4a7aa", "#c8602b", "#55575a"
WR, WWID, AZ, TILT = 32.5, 31.5, 32.5, 31.0


def side(pts, y0, y1, soft=0.8):
    cs = CrossSection([pts])
    if soft:
        cs = cs.offset(-soft, kit.JoinType.Miter, 4.0).offset(soft, kit.JoinType.Round, 2.0, 8)
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def mecanum(x, y, hand):
    """Hub and ten rollers at 45 degrees, axle along y."""
    hub = cyl_y(0, 0, -WWID / 2, WWID / 2, 45, 48) - cyl_y(0, 0, WWID / 2 - 5, WWID / 2 + 1, 33, 40) - cyl_y(0, 0, -WWID / 2 - 1, -WWID / 2 + 5, 33, 40)
    hub += kit.union([box(-1.6, 1.6, -WWID / 2 + 1.5, WWID / 2 - 1.5, -18, 18).rotate([0, a, 0]) for a in range(0, 180, 30)]) + cyl_y(0, 0, -WWID / 2 + 1, WWID / 2 - 1, 11, 24)
    L = 34.0
    pts = [(0, -L / 2)] + [(max(3.2, 7.0 - 3.6 * (2 * k / 12 - 1) ** 2), -L / 2 + L * k / 12) for k in range(13)] + [(0, L / 2)]
    roll = CrossSection([pts]).revolve(20).rotate([90, 0, 0]).rotate([0, 0, 45 * hand]).translate([0, 0, WR - 7.0])
    rolls = kit.union([roll.rotate([0, 36 * k, 0]) for k in range(10)]) ^ cyl_y(0, 0, -WWID / 2, WWID / 2, 2 * WR, 72)
    return [m.translate([x, y, AZ]) for m in (hub, rolls)]


def tt_motor(x, y, front):
    """Shaft at (x, AZ). Front motors lie level and point back; rear motors point forward and rise over them."""
    m = box(-26, 11, -9.4, 9.4, -11.25, 11.25) + (cyl_x(0, 0, -59, -26, 22.5, 32) ^ box(-60, 0, -9.4, 9.4, -12, 12))
    return (m if front else m.rotate([0, 0, 180]).rotate([0, -TILT, 0])).translate([x, y, AZ])


def involute(n, m, backlash=0.16, steps=8):
    rp, pa = m * n / 2, math.radians(20)
    rb, ra, rf = rp * math.cos(pa), rp + m, rp - 1.25 * m
    inv = lambda r: 0.0 if r <= rb else math.tan(math.acos(rb / r)) - math.acos(rb / r)
    half = lambda r: math.pi / (2 * n) - backlash / (2 * rp) + inv(rp) - inv(r)
    rs = [max(rb, rf) + (ra - max(rb, rf)) * k / steps for k in range(steps + 1)]
    pts = []
    for i in range(n):
        c = 2 * math.pi * i / n
        s = [(rf, half(rs[0]) + 0.1 * m / rf)] + [(r, half(r)) for r in rs]
        pts += [(r * math.cos(c + a), r * math.sin(c + a)) for r, a in [(r, -a) for r, a in s] + s[::-1]]
    return pts


def p4c5(pose, place, gaze=(0, 0), blink=0.0):
    """The WonderLLM P4C5 in its own axes: screen toward +x at x = 0, back at -22, bottom edge on z = 0, camera on top."""
    r = lambda w, h, rad, t: kit.rounded_rect(w, h, rad).extrude(t).rotate([90, 0, 90])
    body = r(60, 44, 3.5, 22).translate([-22, 0, 22]) + r(21, 20, 4, 19).translate([-19.5, 0, 44])
    pose.add("P4C5", place(body), "#1b1c1f", grams=46)
    pose.add("lens", place(cyl_x(0, 48.5, -1, .5, 6.5, 32)), "#0a2540", grams=0)
    pose.add("screen", place(r(41, 31, 1, .4).translate([0, 0, 22])), "#020204", grams=0)
    h = max(13.0 * (1 - blink), 1.2)
    e = [r(9, h, min(9, h) / 2 - .01, .5).translate([.3, s * 9.5 + gaze[0] * 5, 22 + gaze[1] * 4]) for s in (-1, 1)]
    pose.add("eyes", place(kit.union(e)), "#ffffff", grams=0, glow=True)


def turner(hx, hz):
    return lambda up: (lambda m: m.rotate([0, up - 90.0, 0]).translate([hx, 0, hz]))


def chamfered(x0, x1, y, z0, z1, c, cz=None):
    """A slab with bevelled upper edges: one shell, no decoration."""
    cz = cz or c
    return kit.hull([(x, sy * y, z) for x in (x0, x1) for sy in (-1, 1) for z in (z0, z1 - cz)] + [(x, sy * (y - c), z1) for x in (x0 + c, x1) for sy in (-1, 1)])


def line(s, pts, half, d=0.9):
    for a, b in zip(pts, pts[1:]):
        g = kit.Manifold.batch_hull([cyl_y(p[0], p[1], -200, 200, 1.1, 8) for p in (a, b)])
        s -= g ^ (box(-300, 300, half - d, 200, 0, 200) + box(-300, 300, -200, -half + d, 0, 200))
    return s


SHOTS = [("Awake", dict(up=76)), ("Looking down, 120 degrees", dict(up=120, gaze=(.4, -.4))), ("Asleep: face down, sealed", dict(up=180, blink=1)), ("Asleep, from behind", dict(up=180, yaw=130)), ("The back", dict(up=76, yaw=128))]
CLIP = [(0.0, dict(up=180, blink=1)), (0.7, dict(up=180, blink=1)), (1.7, dict(up=76, blink=1)), (1.9, dict(up=76, blink=0)), (2.5, dict(up=76, gaze=(.6, 0))), (2.9, dict(up=76, gaze=(-.6, 0))),
        (3.3, dict(up=76)), (3.9, dict(up=120, gaze=(0, -.5))), (4.5, dict(up=120, gaze=(0, -.5))), (4.6, dict(up=120, blink=1)), (5.5, dict(up=180, blink=1)), (6.0, dict(up=180, blink=1))]


def ears(hx, hz, y0, y1, foot):
    """Two arms that carry the head's hinge; foot = (x0, x1, z0, z1) where they grow out of the hull."""
    x0, x1, z0, z1 = foot
    arm = kit.Manifold.batch_hull([cyl_y(hx, hz, y0, y1, 19, 48), box(x0, x1, y0, y1, z0, z1)])
    root = box(x0, x1, y0 - 4, y1, z0, z1)
    return arm + root + (arm + root).mirror([0, 1, 0])


# ---- the drive with four mecanum wheels: the rear motors rise 31 degrees and pass over the front ones,
# so the wheelbase is 100 at 165 overall (the kit, with its motors end to end: 121 and 186)
AXLES = (50.0, -50.0)


def drive(p, half):
    for i, x in enumerate(AXLES):
        for sy in (-1, 1):
            hub, rolls = mecanum(x, sy * (half + 2.5 + WWID / 2), sy * (-1 if i == 0 else 1))          # seen from above the rollers must point to the middle: an X
            p.add("wheel hub", hub, GREY, grams=22)
            p.add("rollers", rolls, ORANGE, grams=18)
            p.add("motor", tt_motor(x, sy * (half - 2.2 - 9.4), i == 0), "#c9b037", grams=30)
            p.touch((x, sy * (half + 2.5 + WWID / 2)))


def lower_hull(half, nose=70.0, top=66.0, tail=-80.0):
    s = side([(nose - 6, 19.5), (nose, 26), (nose, 46), (nose - 8, top), (tail, top), (tail, 34), (tail + 14, 19.5)], -half, half)
    return line(s, [(nose + 5, 42), (8, 42), (-6, 56), (tail - 5, 56)], half)
