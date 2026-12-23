"""The smallest: the P4C5, two FS90R servos with 60 mm wheels, and a ball to rest on."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kit, sketch
from common import *
from head import head, place

TEAM, NAME, TAGLINE = "Tacet, round 7", "Tacet Mini", "P4C5, two servo wheels and a ball. It fits on your palm"
LOOK, VIEW, CLIP_VIEW = "studio", (-44, 20), (-50, 17)
HALF, HX, HZ, AX = 30.5, -14.0, 76.0, 14.0
turn = turner(HX, HZ)
FLOOR = HZ - 14.0
well = box(HX, 90, -99, 99, HZ - 2.2, 200) + cyl_y(HX, HZ, -99, 99, 33, 64) + box(HX, 90, -99, 99, FLOOR, 200)
liner = cyl_y(HX, HZ, -HALF, HALF, 36, 64) ^ box(-99, HX + 17, -99, 99, 0, HZ)
out = side([(30, 11), (42, 23), (42, 62), (-29, 62), (-29, 88), (-36, 88), (-46, 78), (-46, 24), (-34, 11)], -HALF, HALF)
inn = side([(29, 13), (40, 24), (40, 60), (-31, 60), (-31, 86), (-35.4, 86), (-44, 77.4), (-44, 25), (-33, 13)], -HALF + 2, HALF - 2)
shell = line(out, [(50, 44), (-30, 44), (-44, 58), (-50, 58)], HALF) - inn + (liner ^ out) - well + ears(HX, HZ, 33.4, 36.2, (-26, -8, 53, 61.5))
upper, lower = shell ^ box(-200, 200, -200, 200, 38, 200), shell ^ box(-200, 200, -200, 200, 0, 37.7)


def pose(up=76, gaze=(0.0, 0.0), blink=0.0, **_):
    p = sketch.Pose()
    p.add("lower hull", lower, WORKS)
    p.add("upper hull", upper, HULL)
    for sy in (-1, 1):
        sv, wh, _x = kit.servo_and_wheel(AX, 30, sy, sy * 17.0, -1)
        p.add("wheel servo", sv, "#26282b", grams=kit.SERVO_G)
        p.add("tyre", wh - cyl_y(AX, 30, -99, 99, 50, 64), RUBBER, grams=5)
        p.add("wheel", (wh ^ cyl_y(AX, 30, -99, 99, 50, 64)) - cyl_y(AX, 30, *sorted((sy * 36.5, sy * 50)), 42, 64) + (wh ^ cyl_y(AX, 30, -99, 99, 14, 32)), ORANGE, grams=4)
        p.touch((AX, sy * 35))
    p.add("battery", box(-43, 32, -20, 20, 37, 57.8), "#3f6fae", grams=110)
    p.add("board", box(23, 28, -25, 26, 14, 35), "#2f7d4f", grams=8)
    p.add("flip servo", box(-43, -31, -14, 14, 62, 74), "#26282b", grams=13)
    p.add("ball", kit.Manifold.sphere(7, 32).translate([-35, 0, 7]), STEEL, grams=6)
    p.touch((-35, 0))
    t = turn(up)
    p.add("head", t(head()), HULL)
    p4c5(p, place(t), gaze, blink)
    for a in (-1, 1):
        p.add("hinge disc", t(cyl_y(0, 0, *sorted((a * 36.2, a * 37.6)), 14, 48)), RUST, grams=2)
    return p
from common import SHOTS, CLIP  # noqa
