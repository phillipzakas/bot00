#!/usr/bin/env python3
"""First print for Tacet: does the real TT motor and the real P4C5 match the makers' drawings? Both parts print flat, no supports.
Run: python gen_fit_check.py   (needs manifold3d trimesh numpy). Saved 0.38% larger along the bed, as measured in PETG."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "design-lab"))
import kit
from kit import box, cyl_z, rounded_rect


def slot(x0, x1, y, d, z0=-1, z1=9):
    return kit.Manifold.batch_hull([cyl_z(x0, y, z0, z1, d), cyl_z(x1, y, z0, z1, d)])


def motor_holder():
    """The motor lies on this plate with its shaft through the round hole. 22.5 mm drawn; the walls stand 23.0 apart."""
    s = rounded_rect(82, 30, 3).extrude(3).translate([-24, 0, 0])
    for sy in (-1, 1):
        s += box(-26, 11.5, *sorted((sy * 11.5, sy * 13.9)), 0, 9)
    s += box(11.5, 13.9, -13.9, 13.9, 0, 9)
    s -= cyl_z(0, 0, -1, 9, 9.0)                       # shaft
    s -= slot(-14, -9, 0, 5.5)                         # the small round peg some motors have beside the shaft
    for sy in (-1, 1):
        s -= slot(-25, -16, sy * 8.75, 3.4)            # M3 screws: slots, because makers put these holes in different places
    return s


def p4c5_back():
    """The P4C5's back lies in this tray, camera toward the notch. Four M3 holes 50 x 34 mm apart."""
    s = rounded_rect(65.4, 49.4, 5).extrude(7.4)
    s -= rounded_rect(60.6, 44.6, 3.5).extrude(9).translate([0, 0, 2.4])
    s -= box(-13, 13, 15, 40, 2.4, 9)                  # camera bump
    s -= box(-40, 40, -16, 16, 2.4, 9)                 # USB-C sockets and the four-pin plug, either way round
    for x in (-25, 25):
        for y in (-17, 17):
            s -= cyl_z(x, y, -1, 9, 3.4)
    for sx in (-1, 1):
        s -= rounded_rect(13, 23, 2).extrude(9).translate([sx * 11.7, -3, -1])      # loudspeaker holes
    return s


if __name__ == "__main__":
    a, b = motor_holder().translate([24, 0, 0]), p4c5_back().translate([0, 45, 0])
    both = a + b
    m = kit.to_trimesh(both.scale([1 / kit.SHRINK_XY, 1 / kit.SHRINK_XY, 1]))
    m.export(os.path.join(HERE, "tacet_fit_check.stl"))
    lo, hi = kit._bounds(both)
    print("size", [round(float(v), 1) for v in hi - lo], "watertight", m.is_watertight, "pieces", len(both.decompose()), "grams at most", round(both.volume() / 1000 * kit.PETG, 1))
