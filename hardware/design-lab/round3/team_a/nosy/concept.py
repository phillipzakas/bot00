"""Nosy: its nose turns like the hand of a clock, and its one eye sits at the tip.

One joint beside the wheels:
    hand  where the nose points, degrees: 0 up, 90 to the robot's right, -90 to its left, +-140 down beside the chin
The camera board does not move: it sits in a fixed round core in the middle of the face, and the nose turns round that core
on one big ball bearing. The flat 10 cm lens cable leaves the core, bends round it inside the nose, and runs out to the tip.
It only ever bends, it never twists. The lens always looks forward; the app turns the picture upright."""
import math
import numpy as np
import kit
import sketch
from kit import box, cyl_x, cyl_y, cyl_z, union, CrossSection, Manifold

TEAM, NAME, TAGLINE = "Team A", "Nosy", "Its nose turns like a clock hand with an eye at the tip: over, round, under, and never blind"
ROLE = "both"

BODY, LID, NOSE, INK, STEEL, MOTOR, RIM, BLUE = "#17635f", "#1f7a74", "#efb82a", "#1c1f20", "#a7adb3", "#8d8f86", "#114a47", "#2f6fb0"

WR, WW, XF, XR = 38.0, 12.0, 44.0, -36.0                 # wheel radius and width, front and rear axle
FACE, WY = 34.0, 41.5                                    # outer face of the side walls, middle of the tread
AZ, R, SWING = 66.0, 64.0, 140.0                         # height of the nose axis, lens to axis, how far it turns each way
FX = 84.3                                                # the flat face the nose sweeps over
SLOPE = math.degrees(math.atan2(94.5 - 71.5, 82 + 62))   # the lid rises toward the front


def cable_length(hand):
    """Length of ribbon in use, mm: out of the core, round it, along the nose, and the end at the lens. The cable has 100."""
    return 5.0 + 15.6 * math.radians(abs(hand)) + 8.0 + (R - 23.0) + 3.0


def gear_x(r, y, z, x0, x1, teeth):
    pts, m = [], r / teeth
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        for da, q in ((-0.25, r - m), (-0.13, r + m), (0.13, r + m), (0.25, r - m)):
            t = a + da * 2 * math.pi / teeth
            pts.append((q * math.cos(t), q * math.sin(t)))
    return CrossSection([pts]).extrude(x1 - x0).rotate([0, 90, 0]).translate([x0, y, z])


def section(x, hw, z0, z1, r, w=0.02):
    return kit.rounded_rect(2 * hw, z1 - z0, r).extrude(w).rotate([90, 0, 90]).translate([x, 0, (z0 + z1) / 2])


def _hull(e):
    rows = [(-66 + e, 30, 17, 68, 8), (-62, 34, 13, 71.5, 6), (50, 34, 13, 89.3, 6), (82, 34, 25, 94.5, 15), (FX - .02 - e, 32.5, 26.5, 93, 14)]
    return Manifold.batch_hull([section(x, hw - e, z0 + e, z1 - e, max(r - e, 2)) for x, hw, z0, z1, r in rows])


def _build():
    bought, printed = [], []
    add = lambda n, s, c, g: bought.append((n, s, c, g))
    hull = _hull(0)
    shell = hull - (_hull(2.4) ^ box(-100, 76, -60, 60, 0, 120))
    # drive motors: one with an encoder and one without on each axle, so each side counts its turns and the body stays narrow
    for x, sy, enc in ((XF, -1, True), (XF, 1, False), (XR, 1, True), (XR, -1, False)):
        m, _e = kit.n20(x, WR, sy, sy * FACE, enc)
        shell = shell - m - cyl_y(x, WR, *sorted((sy * 26, sy * 42)), 4.4, 20)
        add("drive motor", m, MOTOR, 18 if enc else 11)
    # pocket for the nose gear and its small gear, the core, and the nose motor behind the face
    my, mz = 26.4, 49.4
    shell = shell - cyl_x(0, AZ, 79.6, 90, 55, 72) - cyl_x(my, mz, 79.6, 90, 12.6, 32) - cyl_x(my, mz, 70, 90, 4, 20) - cyl_x(0, AZ, 70, 90, 26, 48)
    add("nose motor", box(41.8, 75.8, my - 5, my + 5, mz - 6, mz + 6) + cyl_x(my, mz, 75.8, 84, 3, 16), MOTOR, 18)
    shell = shell - box(41.8, 76.0, my - 5.1, my + 5.1, mz - 6.1, mz + 6.1)
    core = cyl_x(0, AZ, 76, 99.6, 30, 64) - cyl_x(0, AZ, 70, 99.0, 26.2, 48) - box(88.4, 95.6, -2, 2, AZ, AZ + 20) - cyl_x(0, AZ, 95, 101, 8, 24)
    sensor = box(-1.2, 1.2, -9, 9, -6.5, 6.5).rotate([0, 10, 0]).translate([97.0, 0, AZ])
    core = core - sensor
    shell = shell + cyl_x(0, AZ, 76, 79.6, 38, 64) - cyl_x(0, AZ, 70, 90, 30, 64)
    printed += [("core", core, BODY), ("small gear", gear_x(4.8, my, mz, 80.2, 83.8, 10) - cyl_x(my, mz, 70, 90, 3.05, 16), STEEL)]
    add("camera board", box(77.5, 95.0, -6, 6, AZ - 10.5, AZ + 10.5), "#14181c", 7)
    add("distance sensor", sensor, BLUE, 1.5)
    ring = cyl_x(0, AZ, 80.2, 87.2, 42, 72) - cyl_x(0, AZ, 79, 89, 30, 64)
    add("nose bearing", ring, STEEL, 25)

    for x in (-34.2, 14.0):
        add("battery", box(-24, 24, -29, 29, 0, 16).translate([x, 0, 15.6]), "#8a2f2f", 82)
    add("board", kit.board_pico().translate([-7.5, 0, 46.0]), "#1f6b45", 45)
    for y in (-19, 0, 19):
        add("motor driver", kit.motor_driver().translate([63, y, 27]), "#7a2f7a", 2)
    add("speaker", box(-61.5, -54.5, -15, 15, 36, 56), INK, 7)
    add("amplifier", box(52, 71, -26, -8, 57, 61), BLUE, 2)
    add("motion sensor", box(52, 66, -14, 2, 34, 37), BLUE, 2)
    add("wires and screws", box(40, 72, -28, 12, 70, 80), "#444444", 32)
    rear = box(-1.2, 1.2, -9, 9, -6.5, 6.5).rotate([0, -14, 0]).translate([-62.8, 0, 36.0]).translate([0, 0, 28.5])
    rear = rear ^ hull
    add("distance sensor", rear, BLUE, 1.5)
    shell = shell - rear - cyl_x(0, 64, -80, -60, 8, 24)

    cut = box(-300, 300, -100, 100, 0, 100).rotate([0, -SLOPE, 0]).translate([-62, 0, 69.1])          # everything above the lid line
    lid = (shell ^ cut) ^ box(-61.9, 78, -60, 60, 0, 120)
    lid = lid + (kit.studs(11, 4, 0, 0, 0)[0]).rotate([0, -SLOPE, 0]).translate([-4, 0, 71.5 + 58 * math.tan(math.radians(SLOPE))])
    shell = shell - (cut ^ box(-61.9, 78, -60, 60, 0, 120))
    back = shell ^ box(-100, -62, -60, 60, 0, 120)
    back = back - union([cyl_x(3.6 * j, 50 + 3.6 * i, -80, -60, 1.8, 12) for i in range(-2, 3) for j in range(-3, 4)])
    shell = shell ^ box(-62, 100, -60, 60, 0, 120)
    hatch = box(-58.7, 38.5, -29.3, 29.3, 13, 15.4)
    shell = shell - box(-59, 38.8, -29.6, 29.6, 0, 16)
    # chin and tail bumper: soft, and what meets a door
    # its underside slopes up, so that a 25 degree ramp meets the wheels first
    wedge = lambda x, z0, hw0, hw1: CrossSection([[(-hw0, z0), (hw0, z0), (hw1, 30.6), (-hw1, 30.6)]]).offset(1.0, kit.JoinType.Round).extrude(.02).rotate([90, 0, 90]).translate([x, 0, 0])
    chin = Manifold.batch_hull([wedge(74, 19.0, 14, 9), wedge(84.5, 21.0, 14, 9)]) - hull
    chin = chin + Manifold.batch_hull([wedge(84.4, 21.0, 14, 9), wedge(98.6, 26.0, 11.5, 9), wedge(100.6, 27.2, 10, 8)])
    tail = Manifold.batch_hull([section(-66.5, 24, 24, 38, 4), section(-76, 22, 25.5, 36.5, 4)]) - hull
    printed += [("body", shell, BODY), ("lid", lid, LID), ("back panel", back, LID), ("battery hatch", hatch ^ hull, LID), ("bumpers", chin + tail, INK)]
    return bought, printed


def _wheel():
    dish = lambda y0, y1: cyl_y(0, 0, y0, y1, 61, 72) - cyl_y(0, 0, y0 - 1, y1 + 1, 17, 40)
    rim = sketch.wheel(35, WW) - dish(-7, -1.4) - dish(1.0, 7)            # closed disc: no spokes for a finger to go through
    rim = rim + union([box(8, 31, -5.0, 5.0, -1.5, 1.5).rotate([0, k, 0]) for k in range(0, 360, 72)]) - cyl_y(0, 0, -20, 20, 3.05, 16)
    tyre = sketch.wheel(WR, WW) - sketch.wheel(35, WW + 1) - union([box(WR - 1.3, WR + 1, -7, 7, -1.1, 1.1).rotate([0, k, 0]) for k in range(0, 360, 12)])
    return rim, tyre


# The nose, drawn pointing up, its axis on the x axis
def _nose():
    disc = cyl_x(0, 0, 84.6, 94.5, 54, 96) + Manifold.batch_hull([cyl_x(0, 0, 94.4, 94.5, 54, 96), cyl_x(0, 0, 97.4, 97.5, 48, 96)])
    arm = lambda x0, x1, q: Manifold.batch_hull([cyl_x(0, 0, x0, x1, 40 - q, 64), cyl_x(0, R, x0, x1, 17 - q, 48)])
    solid = disc + arm(84.6, 94.5, 0) + Manifold.batch_hull([arm(94.4, 94.5, 0), arm(97.4, 97.5, 3.4)])
    solid = solid + cyl_x(0, 0, 80.2, 85, 48.6, 72) + gear_x(26.0, 0, 0, 80.2, 83.8, 54)
    lens = box(89.2, 94.6, -4.3, 4.3, R - 4.3, R + 4.3) + cyl_x(0, R, 94.5, 96.6, 7, 32)
    room = cyl_x(0, 0, 70, 110, 31, 64) + cyl_x(0, 0, 80.0, 87.2, 42, 72) + cyl_x(0, 0, 88.3, 95.7, 48.4, 72) + box(88.4, 95.4, -2.2, 2.2, 20, R - 4)
    lamp = cyl_x(0, R - 13, 95.6, 97.5, 4, 20)
    solid = solid - room - lens - lamp - Manifold.batch_hull([cyl_x(0, R, 96.4, 96.5, 7.2, 32), cyl_x(0, R, 97.6, 97.7, 9.5, 32)])
    tip = box(84.59, 100, -30, 30, 44, 90)
    return [("nose", solid - tip, NOSE), ("eye case", solid ^ tip, INK)], [("lens", lens, "#08090c", 2), ("lamp", lamp, "#f4f1e4", 0.5)]


BOUGHT, PRINTED = _build()
RIMS, TYRE = _wheel()
N_PRINTED, N_BOUGHT = _nose()


def cable(hand):
    """The ribbon, 7 mm wide, on edge: bent round the core, then out along the nose. Drawn in the robot's own axes."""
    n = max(int(abs(hand) / 6), 1)
    strip = []
    for i in range(n):
        a, b = math.radians(hand) * i / n, math.radians(hand) * (i + 1) / n
        p = [(-(q) * math.sin(t), q * math.cos(t)) for t in (a, b) for q in (17.0 + 3 * abs(t) / 3, 17.4 + 3 * abs(t) / 3)]
        strip.append(Manifold.hull_points([(x, y, AZ + z) for y, z in p for x in (88.6, 95.2)]))
    out = box(88.6, 95.2, -.2, .2, 17.5, R - 4.4).rotate([hand, 0, 0]).translate([0, 0, AZ])
    return union(strip + [out, box(88.6, 95.2, -.2, .2, AZ + 10.6, AZ + 17.4)])


def pose(hand=0.0, go=0.0, stage=0, **_):
    """go: how far the robot has driven inside the scene, mm."""
    p = sketch.Pose()
    for n, s, c, g in BOUGHT:
        p.add(n, s, c, grams=g)
    for n, s, c in PRINTED:
        p.add(n, s, c)
    for x in (XF, XR):
        for sy in (1, -1):
            at = lambda m: m.rotate([0, math.degrees(go / WR), 0]).translate([x, sy * WY, WR])
            p.add("rim", at(RIMS), RIM)
            p.add("tyre", at(TYRE), INK, grams=9.5)
            p.touch((x, sy * WY))
    turn = lambda m: m.rotate([hand, 0, 0]).translate([0, 0, AZ])
    for n, s, c, g in N_BOUGHT:
        p.add(n, turn(s), c, grams=g)
    for n, s, c in N_PRINTED:
        p.add(n, turn(s), c)
    p.add("lens cable", cable(hand), "#c9772b", grams=1)
    if go:
        for q in p.parts:
            q["solid"] = q["solid"].translate([go, 0, 0])
        p.contacts = [(x + go, y) for x, y in p.contacts]
    if stage > 0.5:
        for m, col in scenery():
            p.add("scenery", m, col, grams=0)
    return p


def EXTRA_EYES(hand=0.0, go=0.0, **_):
    h = math.radians(hand)
    return {"cam": ((97.8 + go, -R * math.sin(h), AZ + R * math.cos(h)), (1, 0, 0), 30.0)}


DRIVE = dict(motors=4, stall=1.4, rpm=400, radius=WR, gear=1.0, load_share=1.0)      # N20 75:1 held at 6 V from six cells (7.2 V)
POSES = dict(travel=dict(hand=0), hide=dict(hand=SWING), low_look=dict(hand=SWING), peek=dict(hand=90), high_look=dict(hand=0), push=dict(hand=0))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")


def scenery():
    """For the clip only: a low footstool, 46 mm off the floor and 118 high, with a small robot hiding behind it."""
    stool = [(kit.slab(92, 210, 16, 46, 92, 168, 48), "#c98f6b"), (kit.slab(100, 218, 20, 92, 118, 168, 48), "#d9a583"),
             (union([cyl_z(x, y, 0, 47, 15) for x in (134, 202) for y in (-42, 138)]), "#6b4a33")]
    bot = [(kit.slab(70, 54, 10, 10, 40, 290, 0), "#5b86c4"), (union([cyl_y(290 + i * 22, 12, -33, 33, 24, 32) for i in (-1, 1)]), "#33363d")]
    return stool + bot


SHOTS = [("Driving: twelve o'clock, eye 130 mm up", dict(hand=0)),
         ("Three o'clock: round an edge", dict(hand=90)),
         ("Tucked in: eye 17 mm up, still watching", dict(hand=SWING)),
         ("Nine o'clock: the other side", dict(hand=-90)),
         ("Ten o'clock: thinking", dict(hand=-40))]
VIEW = (-34, 14)
CLIP_VIEW = (-62, 15)
_k = lambda t, x, hand: (t, dict(go=x, hand=hand, stage=1))
CLIP = [_k(0.0, -340, 0), _k(0.85, 0, 0), _k(1.0, 0, 0), _k(1.35, 0, SWING), _k(2.2, 0, SWING),      # dashes in, ducks, looks under
        _k(2.45, 0, 90), _k(3.25, 0, 90), _k(3.55, 0, 0), _k(4.5, 0, 0),                              # round the edge, then over the top
        _k(4.62, 0, 18), _k(4.8, 0, -18), _k(4.98, 0, 18), _k(5.1, 0, 0), _k(6.0, 0, 0)]              # there you are
