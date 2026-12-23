"""Does Mini take the 4 x AA holder (58 x 62 x 16), the board and all three servos? python round7/p4c5_mini/aa_fit.py
wide: body widened 4 mm. lift: everything above the wheel servos raised by this much (mm)."""
import itertools, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", ".."), os.path.join(HERE, "..")]
import numpy as np
import kit, sketch
from kit import box, cyl_y
from common import side, ears, turner
from head import head, place

AX, HX, H = 14.0, -14.0, 32.5


def body(lift, tail):
    HZ, d = 76.0 + lift, lift
    out = side([(30, 11), (42, 23), (42, 62 + d), (-29, 62 + d), (-29, 88 + d), (tail + 10, 88 + d), (tail, 78 + d), (tail, 24), (tail + 12, 11)], -H, H)
    inn = side([(29, 13), (40, 24), (40, 60 + d), (-31, 60 + d), (-31, 86 + d), (tail + 10.6, 86 + d), (tail + 2, 77.4 + d), (tail + 2, 25), (tail + 13, 13)], -H + 2, H - 2)
    well = box(HX, 90, -99, 99, HZ - 14, 200) + cyl_y(HX, HZ, -99, 99, 33, 64)
    liner = cyl_y(HX, HZ, -H, H, 36, 64) ^ box(-99, HX + 17, -99, 99, 0, HZ)
    return HZ, out - inn + (liner ^ out) - well + ears(HX, HZ, 33.4, 36.2, (-26, -8, 53 + d, 61.5 + d))


def servos():
    r = []
    for s in (-1, 1):
        sv, wh, _ = kit.servo_and_wheel(AX, 30, s, s * 19.0, -1)
        r += [("wheel servo", sv), ("wheel", wh)]
    return r


def test(name, lift, tail, board, flip):
    HZ, sh = body(lift, tail)
    parts = [("body", sh), ("AA holder", box(-29.5, 32.5, -29, 29, 36.8, 52.8)), ("board", board), ("flip servo", flip)] + servos()
    parts = [(n, m) for n, m in parts]
    bad = [(a[0], b[0], round((a[1] ^ b[1]).volume())) for a, b in itertools.combinations(parts, 2)]
    bad = [b for b in bad if b[2] > 1 and "wheel servo" not in (b[0] if b[1] == "body" else "")]
    allp = kit.union([m for _, m in parts] + [turner(HX, HZ)(180)(head())])
    lo, hi = kit._bounds(allp)
    print(name, "| asleep size", [round(float(v)) for v in hi - lo], "| floor to body", round(float(kit._bounds(sh)[0][2]), 1), "| overlaps", bad or "none")


def flip(tail, lift):
    """An SG90 or MG90S: 23 x 12.5 x 29, standing in the back with its shaft pointing sideways."""
    return box(tail + 2.6, tail + 15.1, -14.5, 14.5, 54 + lift, 77 + lift)


if __name__ == "__main__":
    for tail in (-46, -48, -50, -52):
        test("small board, back at %d" % tail, 0, tail, box(34.5, 39.5, -25.5, 25.5, 25, 46), flip(tail, 0))      # a bare Pico standing in the nose
    for tail in (-50, -52):
        test("Waveshare board, back at %d, raised 10" % tail, 10, tail, kit.board_pico().translate([-4, 0, 54.0]), flip(tail, 10))
