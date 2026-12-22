"""HEFT. Two geared hoops, a keel that hangs between them, one swinging arm. The lean is calculated from the weight in the arm."""
import math
import sketch, kit
from kit import box, cyl_y, cyl_z, extrude_xz, union, rounded_rect
TEAM, NAME = "Team C", "Heft"
TAGLINE = "Its body hangs between two hoops, so it hangs level by itself. Put something in its arm and it sinks: the lean is the weight"

R, L, RW = 90.0, 142.0, 38.0          # hoop radius, axle to cradle centre, radius of the thin wheels at the cradle's ends
FLOOR = math.degrees(math.asin((R - RW) / L))      # the arm's wheels meet the floor this far below level
KEEL_MD, KEEL_MX, ARM_M = 26100.0, -2000.0, 8800.0     # g mm, from the solids below: hanging moment, fore-aft offset, empty arm
CREAM, RED, DARK, STEEL, SERVO = "#ece5d6", "#d9482b", "#26282c", "#a9adb3", "#4a5a78"
KEEL_R = 73.0


def disc(r, seg=96):
    return [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


def half_keel(r, y, back, lip):
    d = extrude_xz([disc(r)], -y, y)
    return (d ^ box(-r, 3, -y, y, -r, back)) + (d ^ box(2, r, -y, y, -r, lip))


def lean(arm, load):
    """Nose-down lean in degrees at which the hanging body balances. arm: degrees from the body's own forward line, load: grams."""
    f = lambda t: (KEEL_MD * math.sin(math.radians(t)) - KEEL_MX * math.cos(math.radians(t))
                   - (ARM_M + load * L) * math.cos(math.radians(arm - t)))
    lo, hi = -80.0, 80.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return max(min(lo, arm + FLOOR), arm - 180 - FLOOR)


def hoop():
    tyre = cyl_y(0, 0, -7, 7, 2 * R - 2, 120) - cyl_y(0, 0, -8, 8, 2 * R - 12, 120)
    ribs = union([box(R - 3, R, -7, 7, -1.6, 1.6).rotate([0, k * 7.5, 0]) for k in range(48)])
    rim = cyl_y(0, 0, -6, 6, 2 * R - 12, 120) - cyl_y(0, 0, -7, 7, 2 * R - 26, 120)
    teeth = union([box(R - 17, R - 12, -6, 0, -1.4, 1.4).rotate([0, k * 6, 0]) for k in range(60)])
    spokes = union([box(10, R - 12, 1.5, 6, -4, 4).rotate([0, k * 120 + 90, 0]) for k in range(3)])
    hub = cyl_y(0, 0, 0, 6, 32, 48)
    return tyre + ribs, rim + teeth + spokes + hub


def arm_solid():
    sides = union([extrude_xz([[(0, -7), (L - 20, -5), (L - 20, 5), (0, 7)]], y, y + 4) + cyl_y(0, 0, y, y + 4, 40, 48)
                   + cyl_y(L, 0, y, y + 4, 44, 48) for y in (-101, 97)]) - cyl_y(0, 0, -120, 120, 28, 48)
    pins = cyl_y(L, 0, -98, -86, 10) + cyl_y(L, 0, 86, 98, 10)
    # cradle: five slats and two ends, so the face can be seen through it. It opens upward when the arm points 25 degrees up
    ends = union([extrude_xz([disc(35)], y, y + 3) ^ box(-60, 60, -120, 120, -60, 6) for y in (-89, 86)])
    slats = union([box(32.2, 35, -89, 89, -5, 5).rotate([0, q, 0]) for q in (2, 34, 66, 98, 130, 162, 180)])
    return sides + pins + (ends + slats).rotate([0, 25, 0]).translate([L, 0, 0])


def pose(arm=52.0, load=0.0, drive=0.0, ball=None, held=0.0, gaze=(0.0, 0.0), blink=0.0, push=0.0, held_in=0, **_):
    """arm: degrees from the body's forward line. ball: (x, z) on the floor. held: 0 on the floor, 1 in the arm."""
    p = sketch.Pose()
    th = lean(arm, load * held) + push
    drive = drive + R * math.radians(th)          # the hoops are held by their gears, so leaning rolls it forward
    wheel_turn = math.degrees(drive / R)
    B = lambda m: m.rotate([0, th, 0]).translate([drive, 0, R])
    A = lambda m: m.rotate([0, th - arm, 0]).translate([drive, 0, R])
    # keel: a hull that is part of a circle round the axle, so it clears the floor at any lean
    hull = half_keel(KEEL_R, 92, -5, -55) - half_keel(KEEL_R - 2.6, 89, 0, -57.6)
    hull = hull - box(-1.5, 26, -86.5, 86.5, -61.2, 40) - box(4, 16, -85, 85, -70, -61) - box(-80, 3, 41, 81, -62, 0)      # phone slot, open window behind the cameras
    cheeks = union([(cyl_y(0, 0, y, y + 4, 62, 64) + box(-26, 31, y, y + 4, -62, 0) - box(6, 20, y - 1, y + 5, -34, -12)) for y in (-92, 88)])
    hubs = union([cyl_y(0, 0, a, b, 27, 48) for a, b in ((-104, -90), (90, 104))])
    p.add("keel", B(hull + cheeks + hubs), CREAM)
    back = box(1, 6.9, -80, 34, -34, -8)
    p.add("back rest", B(back), CREAM)
    clips = union([box(0.5, 24, y0, y1, -4, 4) + box(20, 24, yc, yd, -4, 4) for y0, y1, yc, yd in ((-88, -86, -88, -80), (86, 88, 80, 88))])
    p.add("sliding end grips", B(clips), RED)
    p.add("steel bar", B(box(4, 16, -85, 85, -70, -62)), "#8d9299", 125)
    p.add("battery", B(kit.battery_4aa().rotate([0, 0, 90]).translate([-29.5, -8, -39.5])), "#3c3f45", 105)
    p.add("board", B(kit.board_pico().rotate([0, 0, 90]).translate([-30, -8, -20])), "#2f7d5b", 45)
    for s in (-1, 1):
        t = lambda m: m if s > 0 else m.mirror([0, 1, 0])
        p.add("drive servo", B(t(sketch.servo().rotate([-90, 0, 0]).rotate([0, 90, 0]).translate([-32, 81, -44]))), SERVO, 10)
        p.add("pinion", B(t(cyl_y(-32, -49, 97, 103, 30, 15))), RED, 3)
        p.add("arm servo", B(t(sketch.servo().rotate([-90, 0, 0]).rotate([0, 90, 0]).translate([-12, 76, -46]))), SERVO, 13)
        tyre, rim = hoop()
        W = lambda m: t(m.rotate([0, wheel_turn, 0]).translate([0, 111, 0])).translate([drive, 0, R])
        p.add("tyre", W(tyre), DARK, 38)
        p.add("geared hoop", W(rim), CREAM)
        p.add("arm wheel", A(t(cyl_y(L, 0, 90, 95.5, 2 * RW, 64) - cyl_y(L, 0, 89, 97, 2 * RW - 9, 64) + union([box(5, RW - 3, 90, 95.5, -2.5, 2.5).rotate([0, k * 120, 0]) for k in range(3)]).translate([L, 0, 0]) + cyl_y(L, 0, 90, 95.5, 18, 32))), DARK, 5)
    p.add("arm", A(arm_solid()), RED)
    P = lambda m: B(m.translate([0, 0, -81.7]).rotate([-90, 0, 0]).translate([7, 0, -21]))
    p.phone(P, sideways=True, gaze=gaze, blink=blink)
    a = math.radians(arm - th)
    if ball is not None:
        rest = (drive + L * math.cos(a), R + L * math.sin(a) + 1.5)
        bx, bz = ball + (rest[0] - ball) * held, 33.5 + (rest[1] - 33.5) * held
        p.add("tennis ball", sketch.Manifold.sphere(33, 64).translate([bx, 0, max(bz, 33.5)]), "#c9d64a", load * held)
    p.touch((drive, 111), (drive, -111))
    if abs(R + L * math.sin(a) - RW) < 0.5:                # the arm's own wheels are on the floor
        p.touch((drive + L * math.cos(a), 92), (drive + L * math.cos(a), -92))
    return p


SHOTS = [("Holding a tennis ball (58 g): the body sinks 30 degrees. The lean is calculated", dict(arm=60, load=58, ball=0.0, held=1.0, gaze=(0, 0.5))),
         ("Same arm angle, empty: 7 degrees", dict(arm=60, gaze=(0, 0.2))),
         ("Arm down in front: catch, push, brace downhill", dict(arm=-14, gaze=(0, -0.8))),
         ("Arm over the top and behind: a third leg for climbing", dict(arm=192, gaze=(0, 0.6))),
         ]
W = dict(load=58.0)
CLIP = [(0.0, dict(W, arm=70, ball=400.0, held=0.0, gaze=(0, 0.7))),
        (0.8, dict(W, arm=-14, ball=290.0, held=0.0, gaze=(0, 0.0))),
        (1.4, dict(W, arm=-14, ball=145.0, held=0.0, gaze=(0, -0.9))),          # it catches the ball you rolled
        (1.7, dict(W, arm=-14, ball=145.0, held=1.0, gaze=(0, -0.9))),
        (2.4, dict(W, arm=60, ball=145.0, held=1.0, gaze=(0, 0.0), push=6.0)),   # sinks a little past the balance ...
        (2.7, dict(W, arm=60, ball=145.0, held=1.0, gaze=(0, 0.8), push=-4.0)),  # ... and swings back
        (3.0, dict(W, arm=60, ball=145.0, held=1.0, gaze=(0, 0.9), push=0.0)),
        (3.2, dict(W, arm=60, ball=145.0, held=1.0, gaze=(0, 0.9), blink=1.0)),
        (3.4, dict(W, arm=60, ball=145.0, held=1.0, gaze=(0, 0.9), blink=0.0)),
        (4.2, dict(W, arm=-14, ball=145.0, held=1.0, gaze=(0, 0.2))),
        (4.4, dict(W, arm=-14, ball=145.0, held=0.0, gaze=(0, 0.2))),
        (4.8, dict(W, arm=-14, ball=300.0, held=0.0, drive=70.0, gaze=(0, 0.6))),   # and rolls it back to you
        (5.6, dict(W, arm=70, ball=400.0, held=0.0, drive=0.0, gaze=(0, 0.7)))]
VIEW = (-34, 10)
