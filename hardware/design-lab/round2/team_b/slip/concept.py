"""Slip: the smallest body a phone can have. A 50 mm high tile that lies in gaps nobody checks and looks out through a
mirror under its chin. The phone is the lid: it swings up on a hinge at the tail to look over, to show its face, or to change the battery.

x forward (the nose, where the cameras are). Flat, the screen faces the ceiling and the rear cameras look down into a
45 degree mirror, so they see straight ahead, 25 mm above the floor. Raised, the screen faces the tail."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_y

TEAM, NAME = "Team B", "Slip"
TAGLINE = "Hides in a 55 mm gap with every motor off, and watches your feet through a mirror under its chin"

SHELL, INSIDE, RUBBER, STEEL = "#46525f", "#ff5a4e", "#1d2024", "#b9bec4"
SERVO_C, SERVO_L, GREEN, RED = "#3b5bdb", "#5f7ff0", "#1f6f4a", "#8a2b2b"
R = 17.0                               # wheel radius
AF, AR = 51.0, -101.4                  # front and rear axle
HX, HZ = -92.0, 32.0                   # lid hinge
PH0, BACK = -78.0, 39.5                # phone: x of its charging end, z of its back when flat
NOSE, TAIL, HALF = 89.0, -126.0, 44.0
UP = 92.0                              # lid fully open: just past upright, so it rests on its stop with the motors off
LENS = (PH0 + 163.4 - 22, -22.0, BACK - 4.5)
DROP = 9.0                             # lens to mirror, along the lens axis


def outline(x0, x1, z0, z1, r=13.0):
    return kit.slab(x1 - x0, 2 * HALF, r, z0, z1, (x0 + x1) / 2)


def prism(pts, y0, y1):
    """Side view outline pushed along y. Turns the outline the right way round first: a clockwise one would give nothing."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return kit.extrude_xz([pts if area > 0 else pts[::-1]], y0, y1)


def chassis():
    side = [(70, 36.9), (76, 34.5), (79, 29), (78.5, 18), (76, 14.5), (66, 11), (38, 11), (30, 17), (-74, 17), (-82, 11), (-112, 11), (-122, 14.5), (-126, 22), (-126, 40), (-101.5, 40), (-101.5, 36.9)]
    c = kit.union([prism(side, *sorted((s * 42.5, s * HALF))) for s in (-1, 1)])               # skirts
    c += box(-82, 30, -HALF, HALF, 17, 18.4)                                                              # belly
    c += kit.union([prism([(62, 10), (62, 30), (44, 33), (30, 36.6), (30, 10)], *sorted((s * 31.7, s * 33.3))) for s in (-1, 1)])   # front motor walls
    c += kit.union([box(-124, -83, *sorted((s * 31.9, s * 33.4)), 11, 36.6) for s in (-1, 1)])            # rear motor walls, carry the hinge
    c += box(29, 62, -33, 33, 9.3, 10.6) + box(27.9, 29.1, -33, 33, 9.3, 22) + box(-124, -91.6, -33, 33, 9.3, 10.6) + box(-91.9, -90.8, -33, 33, 9.3, 18.4)
    c += prism([(57.6, 28.6), (59.0, 28.6), (71.4, 16.2), (79, 16.2), (78, 14.0), (71, 14.0), (62, 9.3), (60, 10.6)], -HALF, HALF) - box(50, 69.8, 33.4, 42.4, 0, 60) - box(50, 69.8, -42.4, -33.4, 0, 60)
    c += box(-126, -101.5, -HALF, HALF, 38.6, 40) + box(-126, -124.4, -HALF, HALF, 14, 40)                # tail roof and back wall
    c += kit.union([box(-112, -107, *sorted((s * 36, s * 41)), 40, 42.3) for s in (-1, 1)])               # stops the lid rests on
    c -= box(-119, -99, -6, 6, 36, 45) + box(-95, -88, -6, 6, 15, 45)                                                                    # slot for the lid gear
    c -= kit.cyl_x(0, 24, -130, -120, 14)                                                                 # hole to hook it out with
    for s in (-1, 1):
        for a in (AF, AR):
            c -= cyl_y(a, R, *sorted((s * 30, s * 34)), 9)
        c -= box(28.5, 62.2, *sorted((s * 24.2, s * 27.3)), 10.65, 23.6) + box(-90.9, -76, *sorted((s * 31, s * 32.8)), 19.2, 21.4)
        c -= box(-125.3, -84, *sorted((s * 9.7, s * 12.8)), 25.4, 38.5) + box(-92.2, -88, *sorted((s * 24, s * 27.4)), 10.65, 25)   # motor tabs
    c += kit.union([box(x, x + 1.4, *sorted((s * 31.9, s * HALF)), 10.5, 36.6) for s in (-1, 1) for x in (30.0, -78.4)])   # ribs, fore and aft of the ballast
    return c ^ outline(TAIL, NOSE, 0, 60)


def deck():
    """Snap-in lid over battery, board and wires: it keeps them in when the robot is turned over. Colour seen only when the phone is up."""
    d = box(-77, 29, -31, 31, 35.3, 36.5) - kit.union([kit.slab(16, 40, 5, 30, 40, x, 0) for x in (-70, -46)])
    return d


def mirror():
    a, b = (59.8, 29.6), (72.6, 16.8)
    return prism([a, b, (b[0] - .7, b[1] - .7), (a[0] - .7, a[1] - .7)], -33, 33)


def tire(x, s):
    y0, y1 = sorted((s * 34, s * 42))
    t = cyl_y(x, R, y0, y1, 2 * R, 72) - cyl_y(x, R, y0 - 1, y1 + 1, 2 * R - 7, 60)
    cut = kit.union([box(R - 1.2, R + 2, y0 - 1, y1 + 1, -0.9, 0.9).rotate([0, k * 18.0, 0]) for k in range(20)])
    return t - cut.translate([x, 0, R])


def lid_parts():
    """The lid: a shallow frame round the phone. Phone slides in from the camera end; its own liner narrows it from 84 to 78 mm."""
    f = box(PH0 - 2.5, 41, -HALF, HALF, 37.7, BACK - .2) - kit.slab(84, 52, 8, 30, 45, -20)
    f += kit.union([box(PH0 - 2.5, 85, *sorted((s * 36.4, s * HALF)), 37.7, BACK - .2) for s in (-1, 1)])
    arms = box(HX, PH0, -5, 5, 34.8, 39.3) + cyl_y(HX, HZ, -4.8, 4.8, 8)
    arms += cyl_y(HX, HZ, -4.8, 4.8, 2 * 15.4, 72) ^ box(HX - 20, HX + .8, -5, 5, HZ - .8, HZ + 20)       # half gear
    fr = box(PH0 - 2.5, PH0 - .2, -HALF, HALF, BACK - .2, 49.7) - box(PH0 - 5, PH0 + 2, -9, 9, 40, 47.5)  # end wall with the charging port
    for s in (-1, 1):
        fr += kit.hull([(x, s * y, z) for x in (PH0 - 2.5, 85) for y, z in ((39.2, BACK - .2), (HALF, BACK - .2), (HALF, 45.5), (41.5, 49.7), (39.2, 49.7))])
        fr += box(PH0 - 2.5, 60, *sorted((s * 37.9, s * 40)), 48.5, 49.7)
        arms += box(HX - 3.4, PH0, *sorted((s * 29, s * 31.6)), 31, 39.3) + cyl_y(HX, HZ, *sorted((s * 29, s * 31.6)), 7)
    pins = cyl_y(HX, HZ, -34, 34, 3)
    core = kit.slab(300, 84.6, 10, 0, 60, 84.4 - 150 - 1.6, 0) - box(-200, PH0 - 1, -60, 60, 0, 60)       # coral stays inside a dark edge
    cut = outline(-140, NOSE, 0, 60, 12)
    return (f ^ core) ^ cut, (fr + arms + (f - core) - pins) ^ cut


def bumper():
    """TPU. Stretches over the phone's two front corners: it is the catch, the bumper and the part that meets the door."""
    b = box(80, NOSE, -HALF, HALF, BACK + .2, 50.0) ^ outline(-100, NOSE, 0, 60, 13.5)
    b -= kit.slab(200, 78.4, 12, 30, 48.5, 85.5 - 100)
    b -= box(60, 85.6, -24, 24, 30, 60)
    return b - box(60, 85, 39, 46, 0, 60) - box(60, 85, -46, -39, 0, 60)


def feet(x, y, turn, lift=0.0):
    """The seeker, up to the shins. Scenery."""
    out = []
    for s in (-1, 1):
        dz = max(0.0, s * lift) * 28
        shoe = kit.hull([(a, b, c) for a, b, c in ((-125, -36, 0), (-125, 36, 0), (130, -34, 0), (130, 34, 0), (-120, -32, 62), (-120, 32, 62), (30, -32, 66), (30, 32, 66), (118, -26, 34), (118, 26, 34))])
        out.append((shoe + kit.cyl_z(-65, 0, 50, 200, 76, 40)).translate([s * lift * 45, s * 62, dz]))
    return kit.union(out).rotate([0, 0, turn]).translate([x, y, 0])


def sofa():
    top = box(-370, -90, -150, 250, 60, 190)
    legs = kit.union([box(x, x + 45, y, y + 45, 0, 60) for x in (-355, -150) for y in (-142, 197)])
    return top, legs


def pose(lid=0.0, lit=0.0, gaze=(0.0, 0.0), blink=0.0, room=0.0, px=0.0, py=0.0, turn=0.0, fx=0.0, fy=0.0, fturn=90.0, step=0.0, **_):
    """lid: 0 flat, 92 up. lit: 0 screen black, 1 eyes on. room, px, py, turn, fx, fy, fturn, step: only for the clip (the sofa,
    where the robot is in the room, and where the seeker's feet are)."""
    p = sketch.Pose()

    def go(m):
        return m.translate([25, 0, 0]).rotate([0, 0, turn]).translate([px - 25, py, 0]) if room else m      # skid steering turns about the middle of the wheels

    def tilt(m):
        return go(m.translate([-HX, 0, -HZ]).rotate([0, -lid, 0]).translate([HX, 0, HZ]))
    p.add("shell", go(chassis()), SHELL)
    st, _n = kit.studs(2, 9, 40, cx=-117, keep=lambda x, y: abs(y) > 7 and abs(y) < 35)
    p.add("studs", go(st), SHELL)
    p.add("mirror", go(mirror()), "#dfe9f2", grams=3)
    for s in (-1, 1):
        for a in (AF, AR):
            p.add("tyre", go(tire(a, s)), RUBBER)
            p.add("hub", go(cyl_y(a, R, *sorted((s * 34.5, s * 41)), 2 * R - 7.2, 48) - cyl_y(a, R, *sorted((s * 30, s * 36.2)), 5)), STEEL)
            p.add("drive servo", go(sketch.servo().rotate([-90 * s, 0, 0]).translate([a - 5.6, s * 20.0, R])), SERVO_C, grams=10)
        p.add("lid servo", go(sketch.servo().rotate([0, 0, 180]).rotate([90 * s, 0, 0]).translate([HX - 22.4 + 5.6, s * 17.0, HZ])), SERVO_L, grams=13)
        p.add("pinion", go(cyl_y(HX - 22.4, HZ, *sorted((s * 1.0, s * 5.0)), 13.6, 30) - cyl_y(HX - 22.4, HZ, *sorted((0, s * 6)), 5)), STEEL)
        p.add("hinge pin", go(cyl_y(HX, HZ, *sorted((s * 28.5, s * 31.8)), 2.9)), STEEL, grams=1)
    p.add("battery", go(kit.battery_4aa().rotate([0, 0, 90]).translate([-3.2, 0, 18.5])), RED, grams=105)
    p.add("board", go(kit.board_pico().rotate([0, 0, 90]).translate([-62.6, 0, 19.5])), GREEN, grams=45)
    p.add("wires", go(box(-77, 27, 29.2, 31, 22, 33)), "#c9a227", grams=12)
    for s in (-1, 1):
        p.add("ballast", go(box(-72, 28, *sorted((s * 34, s * 42)), 18.5, 26.5)), STEEL, grams=50)            # 8 x 8 x 100 mm steel bar: more grip for pushing
    floor, frame = lid_parts()
    p.add("lid floor", tilt(floor), INSIDE)
    p.add("lid frame", tilt(frame), SHELL)
    p.add("deck", go(deck()), INSIDE)
    p.add("bumper", tilt(bumper()), RUBBER)
    k = max(0.0, min(1.0, lit))
    p.phone(lambda m: tilt(m.rotate([0, -90, 0]).rotate([0, 0, 180]).translate([PH0, 0, BACK])), gaze=gaze, blink=blink, eye=(k, k, k))
    p.touch(*[(a, s * 38) for a in (AF, AR) for s in (-1, 1)])
    if room:
        top, legs = sofa()
        p.add("sofa", top, "#8d97a3", grams=0)
        p.add("sofa legs", legs, "#a67c52", grams=0)
        p.add("seeker", feet(fx, fy, fturn, step), "#d9a441", grams=0)
    return p


ROLE = "hider"
DRIVE = dict(motors=4, stall=1.3, rpm=110, radius=R, gear=1.0, load_share=1.0)
FLAT = dict(lid=0)
POSES = dict(travel=FLAT, hide=FLAT, low_look=FLAT, peek=FLAT, high_look=dict(lid=UP), push=FLAT)
LOOKS_WITH = dict(low_look="mirror", peek="mirror")


def EXTRA_EYES(lid=0.0, **_):
    """The rear camera by way of the chin mirror; it works only while the lid is shut. The real view is wide and short:
    about 22 degrees down, 18 up, 40 to the right and 45 to the left. 40 is a fair round cone for things far away."""
    if lid > 1:
        return {}
    return {"mirror": ((LENS[0] + 1.0, LENS[1], LENS[2] - DROP + 1.0), (1, 0, 0), 40.0)}


HIDDEN = dict(room=1, px=-240, py=60, fx=75, fy=-60, fturn=180)
SHOTS = [("It turns round and sits up: this is what you see when you find it", dict(lid=UP, lit=1, yaw=180, gaze=(0.35, 0.35))),
         ("Hiding: 50 mm high, screen black, all motors off", dict(lid=0)),
         ("In a 60 mm gap, seen from the seeker's side", HIDDEN),
         ("Lid half open: battery and board lift straight out", dict(lid=48, lit=0))]
VIEW = (-42, 17)
CLIP_VIEW = (-28, 13)


def _k(px, turn=0.0, lid=0.0, lit=0.0, fy=275, fturn=90, **k):
    return dict(room=1, px=px, py=-10, turn=turn, lid=lid, lit=lit, fx=95, fy=fy, fturn=fturn, **k)


CLIP = [(0.0, _k(-225, fy=20, fturn=180)), (0.7, _k(-225, fy=20, fturn=180)), (1.2, _k(-225, fy=20)), (1.6, _k(-225, fy=80, step=1)),
        (2.0, _k(-222, fy=200, step=-1)), (2.4, _k(-190)), (4.3, _k(90)), (4.5, _k(90)), (5.8, _k(90, -180)), (6.0, _k(90, -180)),
        (7.0, _k(90, -180, UP)), (7.05, _k(90, -180, UP, 1, blink=1)), (7.25, _k(90, -180, UP, 1, blink=0)),
        (7.5, _k(90, -180, UP, 1, gaze=(0.45, 0.9))), (8.0, _k(90, -180, UP, 1, gaze=(0.45, 0.9)))]
