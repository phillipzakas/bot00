"""The iPhone as the lid: a slab on four mecanum wheels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
from common import *

TEAM, NAME, TAGLINE = "Tacet, round 7", "Tacet Slab", "iPhone, four mecanum wheels. Shut, it is one sealed slab. The front half stands up and has a face"
LOOK, VIEW, CLIP_VIEW = "studio", (-44, 20), (-50, 17)
HALF, HX, HZ, IN = 47.0, 15.0, 73.0, 12.0
turn = turner(HX, HZ)
hood = chamfered(-83, HX - 14, 81.0, 67, 83.5, 7.0) - cyl_y(HX, HZ, -200, 200, 34, 96)
hood -= box(-20, HX, -4.5, 4.5, 60, 99)                               # slot for the half gear
hood = hood - kit.union([box(-76, -58, y, y + 2, 81, 90) for y in range(-60, -30, 5)])
cavity = chamfered(-80.5, HX - 20, 78.5, 66, 81, 6.0) - cyl_y(HX, HZ, -200, 200, 38, 96)
hood -= cavity
lower = lower_hull(HALF) - cyl_y(HX, HZ, -200, 200, 34, 96)
inner = lower_hull(HALF - 2.2, 67.8, 63.5, -77.5) - cyl_y(HX, HZ, -200, 200, 38, 96)
shell = lower - inner
# the lid: the phone's own back sits under it, so nothing of the phone shows when it is shut
lid = chamfered(-IN - 1.5, 67.5, 83.0, -5, 5, 5.0).rotate([0, -90, 0])
lid = kit.hull([(x, sy * y, z) for sy in (-1, 1) for x, y, z in ((3.4, 83, -IN - 1.6), (3.4, 83, 67.6), (-4.5, 83, -IN - 1.6), (-4.5, 83, 67.6), (-10.2, 77, -IN + 1), (-10.2, 77, 62))])
pocket = box(-5.0, 9, -82.1, 82.1, -IN - .2, 66.2) + box(-9.4, 0, 38, 82, -IN + 3, 63)
lid -= pocket
lid -= cyl_x(0, 0, -30, 0, 1, 8)
sect = CrossSection([involute(32, 1.0)]).extrude(5).rotate([90, 0, 0]).translate([0, 2.5, 0])
sect = sect ^ kit.extrude_xz([[(0, 0)] + [(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a))) for a in range(155, 285, 5)]], -9, 9)
pin = CrossSection([involute(18, 1.0)]).extrude(5).rotate([90, 0, 0]).translate([HX - 25.0, 2.5, HZ])


def pose(up=76, gaze=(0.0, 0.0), blink=0.0, phone=1.0, **_):
    p = sketch.Pose()
    p.add("lower hull", shell, WORKS)
    p.add("hood", hood, HULL)
    drive(p, HALF)
    p.add("battery", box(-45, 30, -20, 20, 22.5, 43.5), "#3f6fae", grams=110)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([-50, -42, 67.5]), "#2f7d4f", grams=45)
    for y in (30, 52):
        p.add("motor driver", kit.motor_driver().translate([-50, y, 68]), "#2f7d4f", grams=2)
    p.add("flip servo", box(-16, -3.5, 4, 33, 62, 85) ^ box(-99, 99, -99, 99, 0, 81), "#26282b", grams=13)
    t = turn(up)
    p.add("lid", t(lid), HULL)
    p.add("half gear", t(sect), RUST)
    p.add("small gear", pin, STEEL)
    if phone > .5:
        p.phone(lambda m: t(m.rotate([-90, 0, 0]).translate([-5.0, -81.7, 39 - IN])), sideways=True, gaze=gaze, blink=blink, big=0.9)
    return p
from common import SHOTS, CLIP  # noqa
