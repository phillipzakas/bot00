"""The plain layout for round 4: the wide side faces front, the phone flips up on a quarter gear. No styling on purpose."""
import math
import sketch, kit
from kit import box, cyl_x, cyl_y, slab
TEAM, NAME, TAGLINE = "Layout", "Wide front, flip-up phone", "The owner's idea, drawn plainly: a servo turns a quarter gear, the gear lifts the phone"
LOOK = "cozy"
R, WB, HX, HZ = 26.0, 84.0, 20.0, 55.0            # wheel radius, wheelbase, hinge line (x, z)
M, NS, NP = 1.5, 32, 16                            # gear module, teeth of the full big gear and of the small one: 2 to 1
RS, RP = M * NS / 2, M * NP / 2
A = math.radians(222)                              # direction from the hinge to the small gear
PX, PZ = HX + (RS + RP) * math.cos(A), HZ + (RS + RP) * math.sin(A)
BODY, DARK, GEAR = "#e9e2d4", "#3a3634", "#f0a030"


def gear(r, n, y0, y1, a0=0.0, a1=360.0, turn=0.0):
    """Plain straight teeth, for looks and clearances only."""
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4 * M / 2 * 2, 64)
    t = kit.CrossSection([[(-1.15, -2.2), (1.15, -2.2), (0.6, 1.4), (-0.6, 1.4)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        g += t.rotate([0, 360.0 * i / n + turn, 0])
    if a1 - a0 < 359:
        pts = [(0, 0)] + [(2 * r * math.cos(math.radians(a)), 2 * r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 12 for k in range(13)]]
        g = g ^ kit.extrude_xz([pts], y0 - 1, y1 + 1) + cyl_y(0, 0, y0, y1, 14, 32)
    return g


def pose(up=0.0, nose=150.0, gaze=(0.0, 0.0), blink=0.0, mood="open", phone=1.0, run=0.0, **_):
    """up: 0 phone flat, 80 phone up. nose: degrees from straight up, toward the robot's right."""
    p = sketch.Pose()
    lean = 90.0 - up
    p.add("body", slab(112, 146, 18, 12, 47) - slab(106, 140, 15, 14, 60) + (slab(112, 146, 18, 45, 48) - box(-30, 40, 58, 74, 40, 50)), BODY)
    p.add("battery", kit.battery_4aa().translate([0, -37, 14.5]), "#444444", grams=105)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([0, -36, 31.5]), "#2f7d4f", grams=30)
    for x in (-WB / 2, WB / 2):
        for sy in (1, -1):
            m, e = kit.n20(x, R, sy, sy * 73)
            p.add("motor", m, "#b9b9b9", grams=18)
            hole = cyl_y(x, R, *sorted((sy * 73.5, sy * 83)), 3.0, 16)
            p.add("tyre", cyl_y(x, R, *sorted((sy * 74.5, sy * 88)), 2 * R, 64) - cyl_y(x, R, *sorted((sy * 74, sy * 89)), 2 * R - 9, 48), DARK, grams=9)
            p.add("hub", cyl_y(x, R, *sorted((sy * 75, sy * 87)), 2 * R - 9, 48) - hole, BODY, grams=7)
    p.add("flip servo", sketch.servo().rotate([-90, 0, 0]).translate([PX - 5.6, 50, PZ]), "#3b5bdb", grams=13)
    p.add("small gear", gear(RP, NP, 66.2, 71).rotate([0, -up * 2 + 5, 0]).translate([PX, 0, PZ]), GEAR)
    turn = lambda m: m.rotate([0, -lean, 0]).translate([HX, 0, HZ])
    p.add("quarter gear", turn(gear(RS, NS, 66, 71, 118, 222).rotate([0, 0, 0])), GEAR)
    tray = box(-5, -2, -56, 71, 0, 60) - box(-6, 0, -40, 50, 14, 46) + box(-5, 11, -30, 30, 4, 7) + cyl_y(0, 0, 60, 71, 9, 24) + cyl_y(0, 0, -56, -46, 9, 24)
    p.add("tray", turn(tray), DARK)
    if phone > 0.5:
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([0, 81.7, 46.5])), sideways=True, gaze=gaze, blink=blink, mood=mood, big=1.45)
    tip = lambda m: m.rotate([nose, 0, 0]).translate([70, -52, 31])
    p.add("nose", tip(cyl_x(0, 0, 0, 9, 30, 48) + kit.hull([(x, y, z) for x in (0, 9) for y, z in ((-11, 0), (11, 0), (-7, 60), (7, 60))]) + cyl_x(0, 60, 0, 12, 16, 32)), GEAR)
    p.add("nose mount", cyl_x(-52, 31, 54, 69.5, 22, 40), BODY)
    p.add("bumper", box(54, 84, -14, 0, 14, 22) + box(54, 84, 60, 74, 14, 22) + box(78, 86, -24, 82, 12, 26), DARK)
    p.add("steel plate", box(-30, 30, 2, 40, 14.5, 23), "#8a8f96", grams=150)
    p.add("lens", tip(cyl_x(0, 60, 12, 13, 9, 24)), "#101012", grams=2)
    p.touch((WB / 2, 81), (WB / 2, -81), (-WB / 2, 81), (-WB / 2, -81))
    return p


def _eye(nose=150.0, **_):
    a = math.radians(nose)
    return {"cam": ((84, -52 - 60 * math.sin(a), 31 + 60 * math.cos(a)), (1, 0, 0), 30.0)}


EXTRA_EYES = _eye
ROLE = "both"
DRIVE = dict(motors=4, stall=1.15, rpm=390, radius=R, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(up=0, nose=20, phone=0), hide=dict(up=0, nose=112, phone=0), low_look=dict(up=0, nose=112, phone=0), peek=dict(up=0, nose=90, phone=0), high_look=dict(up=0, nose=0, phone=0), push=dict(up=0, nose=20, phone=0))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")
SHOTS = [("Awake: phone up, wide side to the front", dict(up=76, mood="happy", nose=100)), ("Waking: half way", dict(up=38, mood="sleepy", nose=112)), ("Flat, to drive under things", dict(up=0, nose=112)),
         ("Phone in your hand", dict(up=0, nose=25, phone=0)), ("Curious", dict(up=70, mood="curious", gaze=(-0.6, 0.2), nose=60))]
CLIP = [(0.0, dict(up=0, nose=112, blink=0.9, gaze=(0, 0))), (0.8, dict(up=0, nose=112, blink=0.9, gaze=(0, 0))), (1.0, dict(up=8, nose=112, blink=0.6, gaze=(0, 0))), (1.5, dict(up=8, nose=100, blink=0.5, gaze=(0, 0))),
        (1.95, dict(up=80, nose=60, blink=0.0, gaze=(0, 0.3))), (2.1, dict(up=74, nose=62, blink=0, gaze=(0, 0.2))), (2.8, dict(up=74, nose=62, blink=0, gaze=(-0.8, 0.1))), (3.4, dict(up=74, nose=90, blink=0, gaze=(0.8, 0.1))),
        (3.9, dict(up=74, nose=90, blink=0, gaze=(0, 0))), (4.1, dict(up=66, nose=100, blink=0.2, gaze=(0, 0))), (4.3, dict(up=78, nose=70, blink=0, gaze=(0, 0.2))), (5.0, dict(up=78, nose=70, blink=0, gaze=(0, 0.2)))]
VIEW, CLIP_VIEW = (-34, 17), (-30, 14)
