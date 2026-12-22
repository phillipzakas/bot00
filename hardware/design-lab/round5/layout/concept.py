"""The plain layout for round 5: as round 4, without camera, nose or bumper. No styling on purpose."""
import math
import sketch, kit
from kit import box, cyl_x, cyl_y, slab
TEAM, NAME, TAGLINE = "Layout", "Bare layout, no camera", "Wide front, phone on a quarter gear. The phone's own camera does the seeing"
LOOK = "studio"
R, WB, HX, HZ = 26.0, 84.0, 20.0, 55.0            # wheel radius, wheelbase, hinge line (x, z)
M, NS, NP = 1.5, 28, 20                            # gear module, teeth of the full big gear and of the small one: 1.4 to 1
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


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, mood="open", phone=1.0, run=0.0, **_):
    """up: 0 phone flat, 90 upright, 120 leaning forward so its camera looks down at the floor in front. """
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
    p.add("small gear", gear(RP, NP, 66.2, 71).rotate([0, -up * 1.4 + 5, 0]).translate([PX, 0, PZ]), GEAR)
    turn = lambda m: m.rotate([0, -lean, 0]).translate([HX, 0, HZ])
    p.add("quarter gear", turn(gear(RS, NS, 66, 71, 120, 264).rotate([0, 0, 0])), GEAR)
    tray = box(-5, -2, -56, 71, 0, 60) - box(-6, 0, -40, 50, 14, 46) + box(-5, 11, -30, 30, 4, 7) + cyl_y(0, 0, 60, 71, 9, 24) + cyl_y(0, 0, -56, -46, 9, 24)
    p.add("tray", turn(tray), DARK)
    if phone > 0.5:
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([0, 81.7, 46.5])), sideways=True, gaze=gaze, blink=blink, mood=mood, big=1.45)
    p.add("steel plate", box(-30, 30, 2, 40, 14.5, 23), "#8a8f96", grams=150)
    p.touch((WB / 2, 81), (WB / 2, -81), (-WB / 2, 81), (-WB / 2, -81))
    return p


ROLE = "both"
DRIVE = dict(motors=4, stall=1.15, rpm=390, radius=R, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(up=0), hide=dict(up=0), look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84), high_look=dict(up=70), push=dict(up=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")
SHOTS = [("Phone up, 76 degrees", dict(up=76)), ("Leaning forward, 120 degrees: looks down in front", dict(up=120, gaze=(0, -0.5))), ("Completely flat, to drive under things", dict(up=0)), ("Half way", dict(up=38)), ("Without the phone", dict(up=0, phone=0))]
CLIP = [(0.0, dict(up=0)), (0.6, dict(up=0)), (1.2, dict(up=80)), (1.4, dict(up=76)), (2.2, dict(up=76)), (2.8, dict(up=120)), (3.8, dict(up=120)), (4.3, dict(up=76)), (4.9, dict(up=76)), (5.5, dict(up=0)), (6.0, dict(up=0))]
VIEW, CLIP_VIEW = (-34, 17), (-30, 14)
