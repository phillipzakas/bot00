#!/usr/bin/env python3
"""Tacet Mini, drive base: two FS90R servos drop in from above, the 4 x AA holder lies on top of them. Sizes in mm.
+x forward, +z up, floor at z = 0. Everything prints flat without supports, in PETG; saved 0.38% larger along the bed.
Run: python gen_mini_base.py   (needs manifold3d trimesh numpy; --picture also mujoco pillow)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "design-lab"))
import kit
from kit import CrossSection, box, cyl_x, cyl_y, cyl_z

HALF, NOSE, TAIL, WALL = 32.5, 42.0, -42.0, 2.0
BOTTOM, FLOOR, TOP = 9.0, 2.4, 38.0          # clearance under the base; floor thickness; top edge
AX, AZ = 20.0, 30.0                           # wheel axle
FACE = 20.0                                   # the servo's tabs stand on this plane, left and right
CASE = AX - kit.SERVO_SHAFT_OFF               # middle of the servo case
SEAT = AZ - kit.SERVO_W / 2 - 0.15            # what the servo lies on
AA = (62.0, 58.0, 16.0)                       # 4 x AA holder: length, width, height (measure yours)
SKIDS = [(-34.0, 0.0, 9.0), (35.0, 0.0, 7.0)]  # x, y, height: the back one touches the floor, the front one floats 2 mm


def side(pts, y0, y1):
    return CrossSection([pts]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def outline(t=0.0):
    c = 8.0
    pts = [(NOSE - c, BOTTOM), (NOSE, BOTTOM + c), (NOSE, TOP), (TAIL, TOP), (TAIL, BOTTOM + c), (TAIL + c, BOTTOM)]
    cs = CrossSection([pts])
    return cs.offset(-t, kit.JoinType.Miter, 4.0) if t else cs


def servo_seat(s):
    """A block with a slot for the case and one for the two tabs. The servo slides down into it."""
    m = box(CASE - 19, CASE + 19, FACE - 2.6, FACE + 5.2, BOTTOM + 1, 36.2)
    m -= box(CASE - kit.SERVO_GAP / 2, CASE + kit.SERVO_GAP / 2, 0, 40, SEAT, 60)
    m -= box(CASE - 16.6, CASE + 16.6, FACE - 0.1, FACE + 2.8, SEAT, 60)
    return m if s > 0 else m.mirror([0, 1, 0])


def base():
    out = outline().extrude(2 * HALF).rotate([90, 0, 0]).translate([0, HALF, 0])
    inn = (outline(WALL) + CrossSection.square([NOSE - TAIL - 2 * WALL, 20]).translate([TAIL + WALL, TOP - 5])).extrude(2 * (HALF - WALL)).rotate([90, 0, 0]).translate([0, HALF - WALL, 0])
    inn = inn ^ box(-99, 99, -99, 99, BOTTOM + FLOOR, 99)
    s = out - inn
    for sy in (-1, 1):
        s += servo_seat(sy) ^ (out + box(-99, 99, -99, 99, TOP, 99))
        s += box(-30, -24, *sorted((sy * 24, sy * (HALF - 1))), BOTTOM + 1, 36.2)              # the holder's back corners
        a, b = sorted((sy * (HALF - WALL - 1), sy * (HALF + 1)))
        s -= cyl_y(AX, AZ, a, b, 26, 64) + box(AX - 13, AX + 13, a, b, AZ, 60)                 # room for the wheel's hub
    for x0, x1 in ((NOSE - WALL - 3.6, NOSE - WALL + .5), (TAIL + WALL - .5, TAIL + WALL + 3.6)):    # uprights: the upper body screws on here
        t = box(x0, x1, -7, 7, 24, 47) - cyl_x(0, 42.5, -99, 99, 2.7, 24)
        lean = kit.hull([(x, y, z) for y in (-7, 7) for x, z in ((x0, 24.1), (x1, 24.1), (x1 if x0 > 0 else x0, 19.5))])
        s += t + lean
    for x, y, _h in SKIDS:
        s -= cyl_z(x, y, 0, 20, 3.4, 24)
    return s


def skid(h):
    """A smooth foot, screwed on from inside with an M3 screw. Prints flat side down."""
    m = cyl_z(0, 0, 0, h - 5, 14, 64) + (kit.Manifold.sphere(7.0, 64).translate([0, 0, h - 7]) ^ box(-9, 9, -9, 9, 0, 20))
    return (m ^ box(-9, 9, -9, 9, 0, h)) - cyl_z(0, 0, -1, h - 2.0, 2.7, 24)


def parts():
    r = []
    for s in (-1, 1):
        sv, wh, _ = kit.servo_and_wheel(AX, AZ, s, s * FACE, -1)
        r += [("servo", sv), ("wheel", wh)]
    return r


if __name__ == "__main__":
    b = base()
    feet = [skid(h).rotate([180, 0, 0]).translate([x, y, BOTTOM]) for x, y, h in SKIDS]
    aa = box(-29.5, 32.5, -AA[1] / 2, AA[1] / 2, 36.4, 36.4 + AA[2])
    print("base pieces", len(b.decompose()), "lowest foot", round(min(float(kit._bounds(f)[0][2]) for f in feet), 2))
    for n, m in parts() + [("AA holder", aa)] + [("foot", f) for f in feet]:
        print(n, "touches base:", round((m ^ b).volume(), 1), " AA:", round((m ^ aa).volume(), 1) if n != "AA holder" else "-")
    for n, m in [p for p in parts() if p[0] == "servo"]:
        print("servo lowered from above, worst overlap:", round(max((m.translate([0, 0, z]) ^ b).volume() for z in range(0, 31, 3)), 1))
    plate = b.translate([0, 0, -BOTTOM]) + skid(SKIDS[0][2]).translate([0, 50, 0]) + skid(SKIDS[1][2]).translate([22, 50, 0])
    k = 1 / kit.SHRINK_XY
    t = kit.to_trimesh(plate.scale([k, k, 1])); t.export(os.path.join(HERE, "tacet_mini_base.stl"))
    lo, hi = kit._bounds(plate)
    print("plate", [round(float(v), 1) for v in hi - lo], "watertight", t.is_watertight, "pieces", len(plate.decompose()), "grams at most", round(plate.volume() / 1000 * kit.PETG))
    if "--picture" in sys.argv:
        import sketch, numpy as np
        from PIL import Image, ImageDraw
        sketch.LOOK["now"] = "studio"; R = sketch.rgb
        body = [(b, R("#dfd6c2"), False)] + [(f, R("#3b3c3e"), False) for f in feet]
        col = dict(servo="#26282b", wheel="#c8602b")
        cells = kit.union([cyl_x(y, 44.6, -24, 27, 14, 28) for y in (-21.6, -7.2, 7.2, 21.6)])
        s1 = body + [(m.translate([0, 0, 34 if n == "servo" else 0]).translate([0, (1 if kit._centroid(m)[1] > 0 else -1) * (26 if n == "wheel" else 0), 0]), R(col[n]), False) for n, m in parts()]
        s2 = body + [(m, R(col[n]), False) for n, m in parts()] + [(cells, R("#c9a24a"), False), (box(-29.5, 32.5, -29, 29, 36.4, 38), R("#222222"), False), (kit.board_pico().rotate([0, 0, 0]).translate([1, 0, 54.5]), R("#2f9d5f"), False)]
        W = Image.new("RGB", (1610, 640), "white")
        for i, (s, t) in enumerate(((s1, "Servos drop in from above, wheels push on"), (s2, "Tonight's first drive: cells and board taped on top"))):
            q = sketch.render(s, -50, 24, 800, 640); ImageDraw.Draw(q).text((14, 10), t, fill=(60, 60, 60), font=sketch.font(24)); W.paste(q, (i * 810, 0))
        W.save(os.path.join(HERE, "mini_base.png"))
