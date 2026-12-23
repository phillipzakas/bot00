"""The P4C5 between four mecanum wheels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
from common import *
from head import head, place

TEAM, NAME, TAGLINE = "Tacet, round 7", "Tacet Rover", "P4C5, four mecanum wheels. The head lies shut between the wheels"
LOOK, VIEW, CLIP_VIEW = "studio", (-44, 20), (-50, 17)
HALF, HX, HZ = 34.0, 13.0, 65.0
turn = turner(HX, HZ)
FLOOR = HZ - 14.0
well = box(HX, 90, -99, 99, HZ - 2.2, 200) + cyl_y(HX, HZ, -99, 99, 33, 64) + box(HX, 90, -99, 99, FLOOR, 200)
liner = cyl_y(HX, HZ, -HALF, HALF, 36, 64) ^ box(-99, HX + 17, -99, 99, 0, HZ)
out = side([(64, 19.5), (71, 27), (71, 51), (-3, 51), (-3, 79), (-52, 79), (-83, 68), (-83, 33), (-67, 19.5)], -HALF, HALF)
inn = side([(63, 21.7), (68.8, 27.7), (68.8, 49), (-5, 49), (-5, 77), (-51.6, 77), (-81, 66.6), (-81, 34), (-66, 21.7)], -HALF + 2, HALF - 2)
shell = line(out, [(80, 42), (0, 42), (-22, 64), (-99, 64)], HALF) - inn + (liner ^ out) - well + ears(HX, HZ, 33.4, 36.2, (2, 20, 44, 50))
upper, lower = shell ^ box(-200, 200, -200, 200, 46, 200), shell ^ box(-200, 200, -200, 200, 0, 45.7)
gear = CrossSection([involute(30, 1.0)]).extrude(4).rotate([90, 0, 0]).translate([0, -HALF + 0, 0])


def pose(up=76, gaze=(0.0, 0.0), blink=0.0, **_):
    p = sketch.Pose()
    p.add("lower hull", lower, WORKS)
    p.add("upper hull", upper, HULL)
    drive(p, HALF)
    p.add("battery", box(-80, -5, -10.5, 10.5, 22.5, 62.5), "#3f6fae", grams=110)
    p.add("board", box(10, 61, -10.5, 10.5, 24, 32), "#2f7d4f", grams=8)
    p.add("motor drivers", box(12, 32, -10, 10, 36, 40) + box(36, 56, -10, 10, 36, 40), "#2f7d4f", grams=4)
    p.add("flip servo", box(-40, -17, -14, 15, 64, 76.5), "#26282b", grams=13)
    t = turn(up)
    p.add("head", t(head()), HULL)
    p4c5(p, place(t), gaze, blink)
    p.add("hinge disc", t(cyl_y(0, 0, -37.6, -36.2, 14, 48)), RUST, grams=2)
    p.add("hinge disc", t(cyl_y(0, 0, 36.2, 37.6, 14, 48)), RUST, grams=2)
    return p
from common import SHOTS, CLIP  # noqa
