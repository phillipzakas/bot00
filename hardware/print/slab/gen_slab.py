#!/usr/bin/env python3
"""Tacet Slab, light prototype: an iPhone 17 Pro Max (no case) in an open cradle that flips up, on four mecanum wheels. Sizes in mm.
+x forward, +y left, +z up, floor at z = 0. Two flat side plates, each with a small outside frame for its servo, one ladder-shaped tray, one cradle with four turning arms.
Battery, board, servo and motor sizes were measured or read off the owner's caliper photos; the wheels were not measured. Print slab_1_left_side first.
All parts print flat, without supports, in PETG; saved 0.38% larger along the bed.
Run: python gen_slab.py [--picture] [--release]     (needs manifold3d trimesh numpy; the picture also mujoco pillow)"""
import hashlib, itertools, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "design-lab"), os.path.join(HERE, "..", "..", "design-lab", "round7")]
import kit
from kit import box, cyl_x, cyl_y, cyl_z, hull, union
from common import mecanum, WWID

pill = kit.Manifold.batch_hull
# ---- bought parts
SHAFT_X, AZ = 58.0, 32.5                      # wheel axles, front and back: where the owner's motors sat in the first printed plate
TAB_X, TAB_Y, TAB_T = 14.2, 8.9, 2.8          # the motor's end tab: hole ahead of the shaft (+-0.5), near face from the plate, thickness (read off photos)
PACK = (51.0, 28.3, 15.3)                     # CyberBrick 7.4 V pack, two 14500 cells: measured by the owner
BOARD = (33.0, 29.0, 16.0)                    # CyberBrick receiver board, plug included: measured; the height with its chip below is a guess
PACK_X = (-30.5, 22.5)                        # the two packs stand on edge, end to end, between the motors
MT, MH, ML, MCAP = 18.6, 22.3, 54.6, 22.9     # motor: housing thickness and height, shaft to far end, thickness over the clear strap
TIES = (-50.5, -20.0, 6.0, 40.0)              # one tie at each end of each pack
SWITCH = (14.0, 36.0, 9.0)                    # CyberBrick switch module: read off a photo
SV_L, SV_W, SV_OFF = 23.0, 12.4, 5.2          # MG90S: case, shaft from the middle of the case (photos: 4.6 to 5.4)
SV_IN, HORN, HUB = 17.2, 15.4, 15.9           # from the tabs' underside: case behind it, the cradle arm's inner face, end of the horn's hub. The screwed-together frame decides:
#                                               82.92 across the servo frames (drawn 84), 90.37 across the shafts, a horn adds 2.04 per side: hubs 94.4 apart, flat arms 92.4 to 93.3
#                                               The horn's flat arm lies 0.6 to 1.0 below its hub's end; the hub reaches into the cradle arm's hole and centres it
# ---- side plates
IN, OUT = 34.0, 37.0                          # inner and outer face: as narrow as the battery and a sideways slide allow (see check)
RIB = 44.4                                    # the stiffening rib lies just above the motors
TRAY, TRAY_T = 52.0, 2.4                      # underside of the tray, its thickness
BLOCKS = (-60.0, -10.0, 56.0)                 # where the tray is screwed on
RIBS = (4.0, 6.0, 6.0)                        # height of the tray's cross ribs there: they keep the two sides, and so the wheels, upright
COVER_SCREWS = ((-88.0, 20.0), (-88.0, -20.0), (67.0, 8.0), (67.0, -8.0))
HX, HZ = -5.0, 73.0                           # the hinge: both flip servos' shafts
SEAT = IN - 2.7                               # the servos go in from inside: their 2.7 mm tabs lie against the plate's inner face
POCKET = (-12.4, 11.8, -6.5, 6.1)             # servo opening, from the case's middle and the hinge; 0.5 mm longer at both ends than the second print, which was too tight
SHELF = 5.0                                   # the servo's shelf stands out this far on both faces of the plate: inside in one piece, outside as a screwed-on frame
SV_SCREW = 14.3                               # the servo's own screws, from the case's middle
FRAME = ((7.4, 59.2), (-28.7, 59.2))          # the outside frame's two M3 x 10 screws
# ---- cradle, in its own axes: hinge on the origin, x out of the screen, z towards the phone's upper long edge
B0, F0, F1 = -1.9, 6.5, 8.35                  # back of the ring, where it rests on the side plates, front of its rim; the phone's glass is at 6.75
PZ, PH, PL, RW = 16.6, 78.8, 82.1, 2.4        # phone pocket: lower edge above the hinge, height, half length; wall below the phone
LIP = 1.6                                     # the rim reaches this far over the pocket; the phone's picture starts about 2.5 mm from its edge
HEAD = 8.7                                    # wall above the phone: room for two arms under the lid
ARM0, ARM1 = SEAT + HORN, SEAT + HORN + 4        # hinge arms: inner face, and the seat of the two screws' heads
ARM2 = ARM1 + 4                                   # outer face: 8 mm of solid plastic round the horn's hub and beside the screws (owner: the hollow ring looked too weak)
HSCREW = (-12.2, -17.1)                           # the two screws go into the horn's third hole from the end and its last one, about 12.7 and 16.6 from the shaft
CLAMPS = [(30.0, 1), (-60.0, 1), (0.0, -1), (-54.2, -1)]      # y, upper or lower edge; clear of the camera plateau
OFF = 3.6                                     # screw from the pocket's edge
SNAP = (34.0, 78.0)                           # the lid's snap fingers, height in the cradle's axes: beside the loudspeaker
KN = 10.5                                     # the hinge knuckles' radius: flush with the closed top
# ---- the closed slab, asleep: one outline for cradle, lid and top cover
X0, X1, W = -93.0, HX + PZ + PH + HEAD, 85.0  # back, front, half width
ZB, Z1 = HZ - F1, 83.7                        # lower rim, top. The servo towers end at 82
ASLEEP, UP, DOWN = 180, 76, 120


def both(m):
    return m + m.mirror([0, 1, 0])


def turn(m, up):
    return m.rotate([0, up - 90.0, 0]).translate([HX, 0, HZ])


def motor(s, front):
    m = box(-26.2, 11.3, -MT / 2, MT / 2, -MH / 2, MH / 2) + cyl_x(0, 0, -ML, -26.2, MCAP, 40)
    m = m if front else m.rotate([0, 0, 180])
    e, y = (1 if front else -1), s * (MT / 2 - TAB_Y)      # the end tab, with its 3 mm hole
    m += box(*sorted((e * 11, e * 16.6)), *sorted((y, y - s * TAB_T)), -2.5, 2.5) - cyl_y(e * TAB_X, 0, -20, 20, 3.0, 24)
    return (m + cyl_y(0, 0, *sorted((s * MT / 2, s * (MT / 2 + 9))), 5.4)).translate([SHAFT_X if front else -SHAFT_X, s * (IN - MT / 2 - .1), AZ])


def servo():
    """Left flip servo: pushed in from inside, tabs on the plate's inner face, shaft outward on the hinge."""
    c, y0 = HX - SV_OFF, SEAT - SV_IN
    s = box(c - SV_L / 2, c + SV_L / 2 - .3, y0, y0 + 22.7, HZ - SV_W / 2 - .1, HZ + SV_W / 2 - .2) + box(c - 16.2, c + 16.2, SEAT, IN, HZ - 6.1, HZ + 6.0)
    horn = cyl_y(HX, HZ, ARM0 - 4.6, SEAT + HUB, 6.8, 24) + box(HX - 18.2, HX, ARM0 - 2.4, ARM0 - .2, HZ - 2.5, HZ + 2.5)
    return s + cyl_y(HX, HZ, y0 + 22, y0 + 28.4, 12.2, 32) + cyl_y(HX, HZ, y0 + 28, y0 + 32.4, 4.8, 24), horn


def phone():
    return kit.phone_solid(kit.PHONE_17PM, rounded=True).rotate([-90, 0, 0]).translate([-2.0, -81.7, PZ + .4 + 39.0])


def shelf(y0, y1):
    """Three walls round the servo opening; open in front, where the cable leaves and the cradle turns."""
    c = HX - SV_OFF; x1, z0, z1 = c + POCKET[1], HZ + POCKET[2], HZ + POCKET[3]
    return box(c - 19, c + 16.4, y0, y1, z0 - 2.4, z0) + box(c - 19, x1, y0, y1, z1, z1 + 2.4) + box(c - 19, c - 16.6, y0, y1, z0 - 1, z1 + 1)


def frame():
    """The outside half of the left servo's shelf: a 2 mm flange with walls to 5 mm. Separate, because the side plate prints with this face on the bed."""
    c, y0, y1 = HX - SV_OFF, OUT, OUT + 2
    pts = [(HX + 15.4, HZ - 7.2), (HX + 10, HZ + 9), (c - 19, HZ + 9), (c - 19, HZ), (c - 22, HZ - 7), (c - 22, 64.1), (HX + 15.8, 64.1)]
    s = hull([(x, y, z) for y in (y0, y1) for x, z in pts]) ^ (cyl_y(HX, HZ, 0, 99, 23.4, 96) + box(-99, HX - 6.5, 0, 99, 0, 99) + box(-99, 99, 0, 99, 0, HZ - 7.2))
    for (x, z), (a, b) in zip(FRAME, ((-5.0, 11.2), (-32.2, -18.0))):
        s += pill([cyl_y(x, z, y0, y1, 7.6, 40), box(a, b, y0, y1, 64.1, 66)])
    s += shelf(OUT, OUT + SHELF)
    s -= box(6.4, 99, 0, 99, 64.9, 99)        # room under the sleeping cradle
    s -= box(c + POCKET[0], c + POCKET[1], 0, 99, HZ + POCKET[2], HZ + POCKET[3])
    for x, z in FRAME:
        s -= cyl_y(x, z, 0, 99, 3.4, 24)
    for x in (c - SV_SCREW, c + SV_SCREW):
        s -= cyl_y(x, HZ, 0, 99, 1.7, 16)
    return s


def side():
    """The left side plate: two motors, one flip servo, three blocks for the tray and the cradle's resting pad."""
    pl = lambda pts: hull([(x, y, z) for y in (IN, OUT) for x, z in pts])
    s = union([])
    for sx in (-1, 1):                        # a motor pad with clipped corners
        X = lambda a: sx * (SHAFT_X + a)
        s += pl([(X(9), 25), (X(9), 40), (X(4), 47), (X(-24.4), 47), (X(-24.4), 19.2), (X(4), 19.2)])
        s += pl([(X(8), 23.5), (X(8), 41.5), (X(16), 39), (X(19), 36), (X(19), 29), (X(16), 26)])       # 7 mm longer than the first print, for the end screw
        s += hull([(x, y, z) for y in (IN - 8.6, IN + .1) for x, z in ((X(12.5), AZ - 6), (X(12.5), AZ + 6), (X(17), AZ + 6), (X(19), AZ + 4), (X(19), AZ - 4), (X(17), AZ - 6))])      # spacer up to the tab
    s += box(-46, 46, IN, OUT, RIB, 53)                                                              # above the motors' straps, which are thicker than their housings
    c = HX - SV_OFF
    tower = pl([(HX - 30, 46), (HX + 20, 46), (HX + 15.4, HZ - 7.2), (HX + 10, HZ + 9), (c - 19, HZ + 9), (c - 19, HZ), (c - 22, HZ - 7)])
    keep = cyl_y(HX, HZ, 0, 99, 23.4, 96) + box(-99, HX - 6.5, 0, 99, 0, 99) + box(-99, 99, 0, 99, 0, HZ - 7.2)      # the cradle turns round this
    s += tower ^ keep
    x0, x1, z0, z1 = c + POCKET[0], c + POCKET[1], HZ + POCKET[2], HZ + POCKET[3]
    s -= box(x0, x1, 0, 99, z0, z1)
    s -= hull([(x, y, z) for y in (0, 99) for x, z in ((HX - 20, 51), (HX + 10, 51), (HX + 7.5, HZ - 10), (HX - 19, HZ - 10))])      # less plastic
    s += box(-69, 69, IN - 6, IN + .1, RIB, RIB + 3)                                                # rib
    for x in BLOCKS:
        s += box(x - 4, x + 4, IN - 10, IN + .1, RIB, TRAY) + pl([(x - 7, 46), (x + 7, 46), (x + 4, TRAY), (x - 4, TRAY)])
        s -= cyl_z(x, IN - 5.5, RIB - 1, 99, 2.8, 24)
    # The servo's shelf: under it, over it and behind it. Its other half is frame(), on the outside.
    s += shelf(IN - SHELF, IN + .1) + box(c - 21, c - 18.9, IN - SHELF, IN + .1, 66, 68.5)            # and a catch for the top cover's finger
    for x, z in FRAME:
        s += cyl_y(x, z, IN - SHELF, IN + .1, 7.4, 40)
        s -= cyl_y(x, z, 0, 99, 2.8, 24)
    s += hull([(x, y, z) for y in (IN - 8, IN + .1) for x, z in ((HX - 27, RIB), (HX - 24.6, RIB), (c - 19, z0), (c - 16.6, z0))])      # a rib down each leg to the long rib
    s += hull([(x, y, z) for y in (IN - 8, IN + .1) for x, z in ((HX + 17.4, RIB), (HX + 19.8, RIB), (HX + 13.2, HZ - F0 - 9), (HX + 15.4, HZ - F0 - 9))])
    s += box(HX + 13.2, HX + 15.4, IN - 10, IN + .1, HZ - F0 - 9.2, HZ - F0 - .1)                     # the sleeping cradle rests on this
    for sx in (-1, 1):                        # slots, because makers put the motors' screw holes and small peg in different places
        x = sx * SHAFT_X
        p = lambda a, b, z, d: pill([cyl_y(x - sx * a, z, IN - 1, OUT + 1, d, 24), cyl_y(x - sx * b, z, IN - 1, OUT + 1, d, 24)])
        s -= cyl_y(x, AZ, IN - 1, OUT + 1, 14, 48) + p(7, 14, AZ, 5.5) + p(17.4, 21, AZ - 8.8, 3.6) + p(17.4, 21, AZ + 8.8, 3.6)
        q = lambda y0, y1, d: pill([cyl_y(x + sx * TAB_X, AZ + dz, y0, y1, d, 32) for dz in (-1.3, 1.3)])      # M3 x 19 with a locking nut, through the motor's end tab
        s -= q(IN - 20, OUT + 1, 3.5)         # plain holes: recesses for the heads printed badly on the bed side
    for sx in (-1, 1):                        # a lip under each motor's gear housing, 5 mm deep and 1 mm thick
        s += box(*sorted((sx * (SHAFT_X - 24.4), sx * (SHAFT_X + 4))), IN - 5, IN + .1, AZ - MH / 2 - 1.1, AZ - MH / 2 - .1)
    for x in (c - SV_SCREW, c + SV_SCREW):
        s -= cyl_y(x, HZ, IN - 1, OUT + 1, 1.7, 16)
    return s


def tray():
    """Ladder: batteries strapped under the spine, boards on top at the back."""
    z0, z1, w = TRAY, TRAY + TRAY_T, IN - .9
    s = box(-58, 60, -13, 13, z0, z1) + box(-84, -48, -36, 36, z0, z1) + box(-50, -20, -18, 18, z0, z1)
    s += box(-66, -54, -w, w, z0, z1) + box(-16, -4, -w, w, z0, z1) + box(50, 62, -w, w, z0, z1)
    for x, h in zip(BLOCKS, RIBS):            # two ribs right across, with room for the screws between them
        s += box(x - 6, x - 3.6, -w, w, z0, z1 + h) + box(x + 3.6, x + 6, -w, w, z0, z1 + h)
    s += box(-84, -81.6, -36, 36, z0, z1 + RIBS[0])                                                 # the boards rest on this and on the back pair
    for x, y in COVER_SCREWS:                 # four ears for the covers (gen_covers.py); without covers they do nothing
        s += box(*((-93, -83) if x < 0 else (60, 72)), y - 4.5, y + 4.5, z0, z1)
        s -= cyl_z(x, y, 0, 99, 3.4, 24)
    for x in BLOCKS:
        s -= both(pill([cyl_z(x, y, 0, 99, 3.4, 24) for y in (IN - 6.6, IN - 4.4)]))
    s -= kit.slab(24, 16, 3, 0, 99, 23, 0)
    s -= union([kit.slab(5.5, 2.4, .9, 0, 99, x, y) for x in TIES for y in (-9.4, 9.4)])               # ties round the packs
    s -= union([kit.slab(6, 3, 1, 0, 99, x, y) for x in (-76, -60) for y in (-33.6, 0, 33.6)])      # ties over the boards
    s -= union([kit.slab(12, 18, 3, 0, 99, -74, y) for y in (-16.5, 16.5)])                            # less plastic
    s -= union([kit.slab(5, 3, 1, 0, 99, x, y) for x in (-42, -27) for y in (-8, 8)])                  # ties over the switches
    for y in (-22, 22):                       # with a 2 mm felt pad on top they carry the phone while a hand presses on it
        s += box(52, 60, *sorted((math.copysign(18, y), math.copysign(23.5, y))), z1 - .1, HZ - 6.75 - 2.2)      # clear of the front screws' heads and the screwdriver
    return s


def cradle():
    """Ring with a thin rim in front, which holds the phone's screen side; four arms behind; two hinge knuckles. Prints rim down."""
    top, zc = PZ + PH, PZ + PH / 2
    lay = lambda cs, x0, x1, z: cs.extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, 0, z])
    out = lambda i, x0, x1: lay(kit.rounded_rect(2 * (W - i), 120 - 2 * i, 9 - i), x0, x1, top + HEAD - 60)
    s = hull([tuple(v) for m in (out(0, B0, F1 - 1.2), out(1.2, F1 - .02, F1)) for v in kit.to_trimesh(m).vertices]) ^ box(-20, 20, -99, 99, PZ - RW, 200)
    s -= lay(kit.rounded_rect(2 * PL, PH, 8), B0 - 1, F1 - 1.5, zc)                                  # the phone goes in from behind
    s -= lay(kit.rounded_rect(2 * (PL - LIP), PH - 2 * LIP, 8), B0, F1 + 1, zc)                      # and looks out here
    s -= box(F1 - 2, F1 + 1, PL - 5, PL - LIP + 1.2, zc - 14, zc + 14)                               # the earpiece stays free
    for a, b in ((-73, -65.5), (-54.5, 24.5), (35.5, 73)):                                          # less plastic in the wide edge, under the lid
        s -= box(B0 - 1, F1 - 1.5, a, b, top + 1.8, top + HEAD - 1.8)
    for y, e in CLAMPS:
        z = top + OFF if e > 0 else PZ - OFF
        s += cyl_x(y, z, B0, F1, 7.6, 40) + (box(B0, F1, y - 5, y + 5, top + 1, top + HEAD - 1) if e > 0 else hull([(x, y + d, zz) for x in (B0, F1) for d, zz in ((-5, PZ - 1), (5, PZ - 1), (-3.4, z - 1.6), (3.4, z - 1.6))]))
    arm = pill([cyl_y(0, 0, ARM0, ARM1, 2 * KN, 72), box(B0, F1, ARM0, ARM1, PZ - RW, PZ - 1)]) + pill([cyl_y(0, 0, ARM0, ARM1, 14, 48), cyl_y(0, -17, ARM0, ARM1, 9, 32), box(F1 - 1, F1, ARM0, ARM1, -20, 0)])
    arm += hull([(x, y, z) for x in (B0, F1) for y, z in ((ARM1 - .5, 5), (ARM1 - .5, PZ - 1), (ARM1 + 9, PZ - 1), (ARM1 + 9, PZ - RW))])
    arm += pill([cyl_y(0, 0, ARM0, ARM2, 2 * KN, 72), box(B0, F1, ARM0, ARM2, PZ - RW, PZ - 1)]) + pill([cyl_y(0, 0, ARM0, ARM2, 14, 48), cyl_y(0, -16, ARM0, ARM2, 11, 40), box(F1 - 1, F1, ARM0, ARM2, -20, 0)])
    arm += cyl_y(0, 0, ARM1 - .1, ARM1 + 9, 2 * KN, 72) - cyl_y(0, 0, ARM2 - 1, ARM1 + 10, 2 * KN - 3.6, 72)      # knuckle: closes the hinge line
    arm += box(F1 - 1.3, F1, ARM1 - .1, ARM1 + 9, -6.35, 6.35)                                     # its flat front, on the bed
    s += both(arm ^ (box(B0, F1, 0, 99, -40, PZ - .5) + (cyl_y(0, 0, 0, 99, 2 * KN, 72) ^ box(-KN, F1, 0, 99, -KN, KN)) + box(-KN, F1, 0, 99, -40, 0)))
    mid = pill([cyl_y(0, 0, -4, 4, 2 * KN, 72), box(B0, F1, -4, 4, PZ - RW, PZ - 1)]) ^ (box(B0, F1, -9, 9, 0, 99) + cyl_y(0, 0, -9, 9, 2 * KN, 72)) ^ box(-KN, F1, -9, 9, -40, 99)
    s += mid - (cyl_y(0, 0, -9, 9, 2 * KN - 3.6, 72) - box(B0 + 3, 20, -9, 9, 0, 20)) - box(-20, B0 - .05, -9, 9, PZ - OFF - 3.9, 99)      # a third knuckle in the middle
    s += box(F1 - 1.3, F1, -4, 4, -6.35, 6.35)
    root = hull([(x, y, z) for y in (-1, 1) for x, z in ((2, 9.05), (2, 8.6), (-1.5, 6.9), (-6, 6.9), (-6, 9.05))]) ^ cyl_y(0, 0, -9, 9, 2 * KN, 72)      # rings and cradle meet here under the
    s += root.scale([1, 4, 1]) + both(root.scale([1, 4.5, 1]).translate([0, ARM1 + 4.5, 0]))                                                     # turning arms: without this only 0.2 mm thick
    y, z = CLAMPS[3][0], PZ - OFF
    s -= box(-20, B0 - .05, y - 9, y + 4.4, z - 3.9, 99)                                           # room to turn the outer lower arm aside
    s -= box(B0 - 1, F0 + .01, -62, 62, PZ - 1.0, top + 1.0) ^ (box(-9, 9, -99, 99, PZ - 1.0, PZ + 1) + box(-9, 9, -99, 99, top - 1, top + 1.0))      # the phone's buttons stay free
    s -= box(.2, 5.0, -99, -PL + 1, zc - 12, zc + 12)                                              # the phone's loudspeaker
    s -= both(box(F0, F1 + 1, 23.2, 42.8, 0, PZ - .4))                                               # it rests on the side plates here
    s -= both(cyl_y(0, 0, ARM0 - 9, ARM0 + 1.6, 7.4, 32) + cyl_y(0, 0, ARM0, ARM1 + 15, 5.4, 32)              # the hub's seat, and the way to the horn's own screw
              + pill([cyl_y(0, z, ARM0 - 9, ARM1 + 15, 2.3, 16) for z in HSCREW]) + pill([cyl_y(0, z, ARM1, ARM1 + 15, 5.0, 32) for z in HSCREW]))
    s -= both(box(F0, F1 + 1, 36.4, 42.8, 0, PZ + .3))                                               # and clears the corner of the servo's outside frame
    for z in SNAP:                            # pockets for the lid's four snap fingers, inside the end walls
        s -= both(box(B0 - 1, 5, PL - .5, PL + 1.3, z - 4.6, z + 4.6) + box(2.2, 4.4, PL + 1, PL + 1.9, z - 4.6, z + 4.6))
    for y, e in CLAMPS:
        s -= cyl_x(y, top + OFF if e > 0 else PZ - OFF, -20, F0 - .8, 2.8, 24)
    return s


def clamp(y, e, front=False):
    """One turning arm, closed over the phone's edge. Each has its own short M3 screw."""
    z = PZ + PH + OFF if e > 0 else PZ - OFF
    return pill([cyl_x(y, z, -4.45, -2.05, 7.4, 32), cyl_x(y, z - e * 4.6, -4.45, -2.05, 7.0, 32)]) - cyl_x(y, z, -30, 30, 3.4, 24)


def screw(y, e, front=False):
    return cyl_x(y, PZ + PH + OFF if e > 0 else PZ - OFF, -6.45, -4.45, 5.7, 20)


def fixed():
    sd = side(); sv, horn = servo()
    m = {"side L": sd, "side R": sd.mirror([0, 1, 0]), "tray": tray(), "frame L": frame(), "frame R": frame().mirror([0, 1, 0])}
    top = TRAY + TRAY_T
    p = {"servo L": sv, "servo R": sv.mirror([0, 1, 0])}
    for i, x in enumerate(PACK_X):
        p["battery %d" % i] = box(x - PACK[0] / 2, x + PACK[0] / 2, -PACK[2] / 2, PACK[2] / 2, TRAY - PACK[1] - .1, TRAY - .1)
    for i, x in enumerate((-49.0, -34.0)):
        p["switch %d" % i] = box(x, x + SWITCH[0], -SWITCH[1] / 2, SWITCH[1] / 2, top + .1, top + SWITCH[2])
    for i, y in enumerate((-16.5, 16.5)):
        p["board %d" % i] = box(-83.5, -83.5 + BOARD[0], y - BOARD[1] / 2, y + BOARD[1] / 2, top + RIBS[0] + .1, top + RIBS[0] + BOARD[2])
    for s, n in ((1, "L"), (-1, "R")):
        for fr in (True, False):
            p["motor %s%s" % ("F" if fr else "B", n)] = motor(s, fr)
            h, r = mecanum(SHAFT_X if fr else -SHAFT_X, s * (OUT + 2.5 + WWID / 2), s * (-1 if fr else 1))
            p["wheel %s%s" % ("F" if fr else "B", n)] = h + r
    return m, p


def moving():
    r = {"cradle": cradle()}
    for i, (y, e) in enumerate(CLAMPS):
        r["clamp back%d" % i] = clamp(y, e)
        r["screw back%d" % i] = screw(y, e)
    return r


GRAMS = {"servo": 14, "battery": 50, "board": 12, "switch": 5, "motor": 30, "wheel": 40, "phone": 233, "screw": .7}


def grams(n, m):
    for k, g in GRAMS.items():
        if n.startswith(k):
            return g
    return m.volume() / 1000 * kit.PETG * .95


def flat(n, m):
    """Each part as it lies on the bed."""
    if n == "side L":
        m = m.rotate([-90, 0, 0])             # outer face down
    if n == "side R" or n == "frame L":
        m = m.rotate([90, 0, 0])
    if n == "frame R":
        m = m.rotate([-90, 0, 0])
    if n == "cradle" or n.startswith("clamp"):
        m = m.rotate([0, 90, 0])              # screen side down
    lo, _ = kit._bounds(m)
    return m.translate([-float(lo[0]), -float(lo[1]), -float(lo[2])])


def save(name, m):
    """Print files carry a revision: NAME_R9.stl. revisions.json holds the number and a fingerprint. A changed part is saved only with --release, under the next number."""
    k = 1 / kit.SHRINK_XY
    t = kit.to_trimesh(m.scale([k, k, 1])); data = t.export(file_type="stl")
    book = os.path.join(HERE, "revisions.json")
    with open(book) as f:
        revs = json.load(f)
    old = revs.get(name, {"revision": 0, "sha256": ""}); mark = hashlib.sha256(data).hexdigest(); rev = old["revision"]
    path = lambda r: os.path.join(HERE, "%s_R%d.stl" % (name, r))
    if mark == old["sha256"]:
        note = "unchanged"
        if not os.path.exists(path(rev)):
            open(path(rev), "wb").write(data)
    elif "--release" in sys.argv:
        rev += 1; note = "NEW REVISION"
        open(path(rev), "wb").write(data)
        if os.path.exists(path(rev - 1)):
            os.remove(path(rev - 1))
        revs[name] = {"revision": rev, "sha256": mark}
        with open(book, "w") as f:
            f.write(json.dumps(revs, indent=1) + "\n")
    else:
        note = "CHANGED, NOT SAVED: add --release to save it as R%d" % (rev + 1)
    lo, hi = kit._bounds(m)
    print("%-32s R%-3d %s  watertight %s  pieces %d  %.0f g at most  %s" % (name, rev, [round(float(v), 1) for v in hi - lo], t.is_watertight, len(m.decompose()), m.volume() / 1000 * kit.PETG, note))


def check():
    F, P = fixed(); M = moving(); ph = phone(); ok = True
    for n, m in {**F, **M}.items():
        if len(m.decompose()) != 1:
            print("IN PIECES:", n, [round(q.volume(), 1) for q in m.decompose()]); ok = False
    A = {**F, **P}
    for (a, m), (b, q) in itertools.combinations(A.items(), 2):
        v = (m ^ q).volume()
        if v > .5 and not (a.startswith("motor") and b == a.replace("motor", "wheel")):      # the shaft sits inside its own wheel
            print("overlap", a, "/", b, round(v, 1)); ok = False
    L = {**M, "phone": ph}
    for (a, m), (b, q) in itertools.combinations(L.items(), 2):
        v = (m ^ q).volume()
        if v > .5:
            print("overlap", a, "/", b, round(v, 1)); ok = False
    worst = {}
    for up in range(UP, 181, 2):
        for n, m in L.items():
            t = turn(m, up)
            for k, q in A.items():
                v = (t ^ q).volume()
                if v > .3 and v > worst.get((n, k), (0, 0))[0]:
                    worst[(n, k)] = (round(v, 1), up)
    for k, v in worst.items():
        print("hits while turning:", k, v); ok = False
    g = sum(grams(n, m) for n, m in L.items())
    cg = sum(grams(n, m) * kit._centroid(m) for n, m in L.items()) / g
    r = math.hypot(cg[0], cg[2])
    print("lifted %.0f g, %.0f mm from the hinge: %.3f Nm, %.0f%% of two MG90S at 4.8 V (0.353 Nm)" % (g, r, g * 9.81 * r / 1e6, g * 9.81 * r / 1e6 / .353 * 100))
    for up in (ASLEEP, DOWN, UP):
        for who in ("with phone", "without"):
            every = {**A, **{n: turn(m, up) for n, m in L.items() if who == "with phone" or n != "phone"}}
            G = sum(grams(n, m) for n, m in every.items()); c = sum(grams(n, m) * kit._centroid(m) for n, m in every.items()) / G
            lo, hi = kit._bounds(union(every.values()))
            an = lambda d: round(math.degrees(math.atan2(d, c[2])))
            print("pose", up, who, "size", [round(float(v)) for v in hi - lo], "lowest", round(float(lo[2]), 1), "grams", round(G), "tips: forward", an(SHAFT_X - c[0]), "back", an(SHAFT_X + c[0]), "side", an(OUT + 2.5 + WWID / 2 - abs(c[1])))
            # Sliding sideways: wheels that lock on rubber (grip 0.8) pull at most 0.8 x cos 45, because the rollers turn freely.
            # The floor touches a mecanum wheel anywhere along its width: take a point 15% in from the inner edge.
            hold = (OUT + 2.5 + .15 * WWID - abs(c[1])) / c[2]
            print("    sideways it stands up to %.2f g; locked wheels pull %.2f g at most" % (hold, .8 * math.cos(math.pi / 4)))
            ok = ok and hold > .8 * math.cos(math.pi / 4)
    print("ALL CLEAR" if ok else "NOT CLEAR")
    return ok


def picture():
    import sketch
    from PIL import Image, ImageDraw
    sketch.LOOK["now"] = "studio"; R = sketch.rgb
    def col(n):
        for k, v in (("wheel", "#d2652c"), ("motor", "#3a3b3e"), ("side", "#2b2c2e"), ("frame", "#2b2c2e"), ("tray", "#2b2c2e"), ("cradle", "#e6dfce"), ("clamp", "#5e1a24"), ("screw", "#a4a7aa"), ("phone", "#0c0c0e"), ("battery", "#3f6fae"), ("board", "#2f7d4f"), ("switch", "#55575a")):
            if n.startswith(k):
                return v
        return "#26282b"
    F, P = fixed(); M = moving(); ph = phone()
    eyes = union([kit.rounded_rect(13, 24, 6.4).extrude(.6).rotate([90, 0, 90]).translate([6.8, y, PZ + 42]) for y in (-20, 20)])
    def scene(up, lit=True, withphone=True, hide=(), lift=0, open_=False):
        r = [(m, R(col(n)), False) for n, m in {**F, **P}.items() if not n.startswith(tuple(hide) or ("-",))]
        if up is not None:
            for n, m in M.items():
                if open_ and n.startswith("clamp back"):
                    y, e = CLAMPS[int(n[-1])]; z = PZ + PH + OFF if e > 0 else PZ - OFF
                    m = m.translate([0, -y, -z]).rotate([90, 0, 0]).translate([0, y, z])
                r.append((turn(m, up), R(col(n)), False))
            if withphone:
                r.append((turn(ph, up).translate([0, 0, lift]), R(col("phone")), False))
            if lit and withphone:
                r.append((turn(eyes, up), R("#ffffff"), True))
        return r
    W = Image.new("RGB", (1810, 1310), "white")
    for i, (s, az, el, t) in enumerate(((scene(180, lit=False, withphone=False, open_=True), -48, 34, "Down, no phone: back arms turned aside"), (scene(180, lit=False, lift=45, open_=True), -48, 34, "The phone goes in face down"), (scene(180, lit=False), -48, 34, "Four back arms turned: locked"),
                                        (scene(UP), -42, 18, "Awake"), (scene(DOWN), -42, 18, "Looking down"), (scene(UP), 138, 24, "From behind: boards, batteries below"))):
        q = sketch.render(s, az, el, 600, 640); ImageDraw.Draw(q).text((14, 10), t, fill=(60, 60, 60), font=sketch.font(24)); W.paste(q, ((i % 3) * 605, (i // 3) * 655))
    W.save(os.path.join(HERE, "slab.png"))


if __name__ == "__main__":
    ok = check()
    F, _ = fixed(); M = moving()
    at = lambda n, m, x, y: flat(n, m).translate([x, y, 0])
    save("slab_1_left_side", at("side L", F["side L"], 0, 0) + at("frame L", F["frame L"], 55, 70))
    save("slab_2_right_side_and_tray", at("side R", F["side R"], 0, 0) + at("tray", F["tray"], 0, 68) + at("frame R", F["frame R"], 55, 146))
    arms = union([at("clamp", clamp(30, 1), 45 + 14 * (i % 3), 35 + 14 * (i // 3)) for i in range(5)])      # one spare
    cr = at("cradle", M["cradle"], 0, 0)
    save("slab_3_phone_cradle", cr + arms)
    if "--picture" in sys.argv:
        picture()
