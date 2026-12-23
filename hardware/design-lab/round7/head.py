"""The P4C5 in a small bevelled head. Hinge on the origin, z toward the camera, x out of the screen."""
from common import *


def head(bump=True):
    s = kit.hull([(x, sy * y, z) for sy in (-1, 1) for x, y, z in ((1.6, 33, -1), (1.6, 33, 55.5), (1.6, 28, 60.5), (-18, 33, -1), (-18, 33, 53), (-18, 28, 58), (-26, 27, 4), (-26, 27, 50))])
    s = s.translate([11, 0, 0])
    s -= kit.rounded_rect(60.6, 44.6, 3.5).extrude(40).rotate([90, 0, 90]).translate([-12, 0, 26.0]) ^ box(-12, 40, -99, 99, -9, 99)
    s -= box(-9, 40, -11, 11, 40, 58.2)
    s -= kit.union([box(-30, -10, y, y + 1.8, 14, 38) for y in range(-24, -8, 4)])        # the loudspeaker is at the back
    return s


def place(t):
    return lambda m: t(m.translate([11.0, 0, 3.7]))
