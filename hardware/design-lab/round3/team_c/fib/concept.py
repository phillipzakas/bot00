"""FIB. A quick robot whose voice comes off. Two big wheels carry the body; behind them, between the wheels, rides the
stone: a round thing with its own eye, ear, loudspeaker, battery and radio. Fib lowers it to the floor and simply drives on.
To take it back it reverses until the stone is between the two tines of a wide-mouthed fork; round, so it fits any way round.
The robot's own camera is on one clock hand across the nose. It always looks forward: low, high, or far out round an edge.
Axle on x = 0. Camera end is +x, stone end is -x."""
import math
import numpy as np
import sketch, kit
from kit import Manifold, CrossSection, box, cyl_x, cyl_y, cyl_z, slab, union, extrude_xz

TEAM, NAME = "Team C", "Fib"
TAGLINE = "It puts its voice down and drives on. You hear it over there. It is not over there"

GREEN, MOSS, MINT, INK, STEEL, CELL, PCB, PEBBLE, GLOW = "#1f5f4e", "#2f8068", "#8fd0b5", "#23262a", "#8d929b", "#565b63", "#3b6ea5", "#d9d4c7", "#ffd36b"
R, AZ = 45.0, 45.0                      # wheel radius, axle height
D = 2.0                                 # the body is drawn for 40 mm wheels and stands this much higher
YF = 48.0                               # outer face of the side walls the motors stand against
MOT = [(22.0, 45.0), (5.7, 23.75)]      # two motors per wheel (x, z of their shafts), 22 mm from the axle: gears 16 and 28 teeth, module 1
HX, HY, HZ, HL = 78.0, -56.0, 84.0, 128.0      # the clock hand: plane, hinge, length
REST, UP, OUT = -26.0, 90.0, 154.0      # its angle seen from behind the robot: 0 = pointing left, 90 = up
BR = 36.0                               # the camera's board: its middle, this far along the hand
SX = -47.0                              # where the stone sits in the fork
PX, PZ = 8.0, 34.5                      # the fork turns here, just under the axle
CARRY = 30.0                            # fork angle on the move


def ring_shell(circles, t, y0, y1):
    """A wall t thick round circles (x, z, r) seen from the side."""
    def hullof(e):
        cs = None
        for x, z, r in circles[1:]:
            pts = [(a + (q + e) * math.cos(u), b + (q + e) * math.sin(u)) for a, b, q in ((x, z, r), circles[0]) for u in np.linspace(0, 2 * math.pi, 49)[:-1]]
            h = CrossSection.hull_points(pts)
            cs = h if cs is None else cs + h
        return cs
    return (hullof(t) - hullof(0.0)).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def both(m):
    return m + m.mirror([0, 1, 0])


def gear(teeth, w):
    r = teeth / 2.0
    pts = []
    for k in range(teeth):
        for f, e in ((-.34, -1.1), (-.15, .85), (.15, .85), (.34, -1.1)):
            a = 2 * math.pi * (k + f) / teeth
            pts.append(((r + e) * math.cos(a), (r + e) * math.sin(a)))
    return CrossSection([pts]).extrude(w).rotate([90, 0, 0]).translate([0, w, 0])


# ---- the body ------------------------------------------------------------------------------------
def tub():
    out = extrude_xz([[(-9, 22), (-5, 10), (73, 10), (76, 14), (76, 70), (-9, 70)]], -YF, YF)
    inn = extrude_xz([[(-7, 23), (-4, 12), (73, 12), (74, 14), (74, 80), (-7, 80)]], -45, 45)
    m = (out - inn).translate([0, 0, D])
    pod = kit.rounded_rect(36, 34, 5).extrude(29).rotate([90, 0, 90]).translate([47, -51, 77.0])          # in front of the right wheel: the hand's servo
    m = m + pod - box(49, 74, -67.2, -34.8, 62, 92) - cyl_x(HY, HZ, 70, 80, 13, 32) - box(49, 74, -45.5, -20, 55, 74.5)
    m = m + both(ring_shell([(0, AZ, 16.5)] + [(x, z, 10.3) for x, z in MOT], 1.6, YF - .1, 55.8))          # guard round the gears
    for x, z in MOT:
        m = m - both(cyl_y(x, z, 44, 60, 7.4, 28))
    m = m - both(cyl_y(0, AZ, 44, 48.1, 8.2, 32)) - both(box(-12, 0.5, 30.6, 36.4, 0, 67))                                   # the fork's arms come out through these
    m = m - box(14, 71, -30, 30, 11, 15)                                              # opening for the battery hatch
    m = m - both(box(62.8, 80, 32.2, 41.2, 5, 33)) + both(box(61, 62.8, 31.6, 47, 11, 34) + box(61, 75, 31.6, 47, 33, 34.6))
    plate = lambda y0, y1: extrude_xz([[(73.5, 12), (98.6, 11), (98.6, 19), (88, 22), (80, 23), (73.5, 24)]], y0, y1)      # these carry rollers and bumper
    return m + both(plate(30.2, 32.2) + plate(41.2, 43.2)) - both(cyl_y(80, 16, 29, 44, 3.1, 20))


def hatch():
    return (box(14.3, 70.7, -29.7, 29.7, 10, 12) - box(40, 46, -24, -20, 9, 13)).translate([0, 0, D])


def lid():
    m = slab(85, 96, 3, 70, 71.6, 33.5, 0) - box(46.9, 80, -70, -33.1, 50, 80)
    m = m + box(-4, 72, 43.2, 44.8, 66, 70.1) + box(-4, 44, -44.8, -43.2, 66, 70.1)
    n, _ = kit.studs(8, 8, 71.6, 27, 6, keep=lambda x, y: not (x > 38 and y < -26))
    return (m + n).translate([0, 0, D])


def bumper():
    """Soft, low, and the first thing to touch anything, a door included."""
    return kit.rounded_rect(5.5, 138, 2.6).extrude(9).translate([101.3, 0, 10.5])


def wheel(run):
    w = cyl_y(0, 0, 57.4, 68.4, 2 * R - 5, 96) - cyl_y(0, 0, 63.6, 70, 2 * R - 13, 96) - cyl_y(0, 0, 56, 61, 2 * R - 12, 96)
    w = w + cyl_y(0, 0, 57.4, 67.6, 28, 48) - cyl_y(0, 0, 59.4, 70, 22.1, 48) - cyl_y(0, 0, 50, 70, 12, 32)
    w = w - union([cyl_y(23, 0, 50, 70, 7, 28).rotate([0, 120 * k, 0]) for k in range(3)])
    g = gear(28, 5.6).translate([0, 49.6, 0]) + cyl_y(0, 0, 55, 57.6, 24, 40) - cyl_y(0, 0, 40, 60, 12, 32)
    t = cyl_y(0, 0, 57, 69, 2 * R, 96) - cyl_y(0, 0, 50, 70, 2 * R - 5, 96) - union([box(R - 1.1, R + 3, 50, 70, -1, 1).rotate([0, 12 * k, 0]) for k in range(30)])
    a = math.degrees(run / R)
    return [m.rotate([0, a, 0]).translate([0, 0, AZ]) for m in (w + g, t)]


# ---- the clock hand: drawn pointing along +y from the hinge, camera looking +x --------------------
def hand():
    """The board sits near the hinge, the lens at the tip, its 10 cm cable lies along the hand: nothing in it ever bends."""
    bar = kit.hull([(x, y, z) for x in (0, 3.6) for y, w in ((0, 5.5), (HL - 4, 4.2)) for z in (-w, w)])
    tray = box(0, 3.6, BR - 12.3, BR + 12.3, -10.5, 10.5) + both_z(box(0, 12, BR - 12.3, BR + 12.3, 9.2, 10.5))
    cup = box(0, 11.4, HL - 6.6, HL + 6.6, -6.6, 6.6) - box(3.4, 12, HL - 5, HL + 5, -4.6, 4.6)
    return bar + cyl_x(0, 0, 0, 3.6, 15, 40) + tray + cup - cyl_x(0, 0, -3, 1.6, 5.2, 20)


def both_z(m):
    return m + m.mirror([0, 0, 1])


def hand_at(a):
    return lambda m: m.rotate([a, 0, 0]).translate([HX, HY, HZ])


# ---- the fork: drawn with its tines on the floor, turns on a pin just under the axle ------------------------------
def fork():
    hub = cyl_y(PX, PZ, -36, 36, 9.6, 40) - cyl_y(PX, PZ, -40, 40, 4.2, 24)
    arm = extrude_xz([[(8, 39.2), (-20, 36), (-25, 30), (-25, 5), (-19, 5), (-19, 28), (-16, 31), (8, 29.8)]], 31.4, 35.6) - cyl_y(PX, PZ, 30, 40, 4.2, 24)
    arm = arm - cyl_y(-4.2, 39.6, 30, 40, 9, 24)          # this notch meets the axle when the fork is up: its stop
    tine = kit.hull([(x, y, z) for x in (-77, -19) for y in (24.6, 35.6) for z in (5, 8.6)]) + kit.hull([(x, y, z) for x, a, b in ((-77, 24.6, 35.6), (-96, 45, 52)) for y in (a, b) for z in (5, 8.6)]) + cyl_z(-96, 48.5, 4.4, 9.4, 11, 32)
    crank = box(PX - 2.6, PX + 2.6, 9.2, 12.4, 38, 44.9) + cyl_y(PX, PZ + 10.4, 9.2, 12.4, 5.2, 20)
    return hub + both(arm + tine) + box(-24.5, -19.5, -35, 35, 5, 8.6) + crank


def forked(a, drop=0.0):
    """a: degrees the fork is lifted; drop: how far the stone settles on to the tines before it leaves the floor."""
    return lambda m: m.translate([-PX, 0, -PZ - drop]).rotate([0, a, 0]).translate([PX, 0, PZ])


# ---- the stone: drawn standing on the floor, centred on the origin, its eye looking toward -x -----
def stone_shell():
    prof = [(0, 0), (17, 0), (22, 4), (22, 10), (30, 17), (30, 33), (27.6, 40), (21, 44.6), (12, 46), (0, 46)]
    inn = [(0, 1.8), (16.2, 1.8), (20.2, 5), (20.2, 10.8), (28.2, 17.8), (28.2, 32.4), (26, 38.8), (20.4, 42.8), (12, 44.2), (0, 44.2)]
    m = Manifold.revolve(CrossSection([prof]), 72) - Manifold.revolve(CrossSection([inn]), 64)
    m = m - cyl_x(0, 26, -40, -20, 10.5, 32) - box(-40, -20, 12.5, 16, 21.5, 26)     # eye, lamp
    return m - union([cyl_z(6.2 * i, 6.2 * j, 40, 50, 2.6, 16) for i in range(-1, 2) for j in range(-1, 2)])


def pose(hand_deg=REST, fork_deg=CARRY, stone=0.0, run=0.0, gx=0.0, gy=0.0, gt=0.0, sx=SX, sy=0.0, st=0.0, call=0.0, act=0.0, f1=(0.0, 0.0, 0.0), f2=(0.0, 0.0, 0.0), face=0.0, **_):
    """hand_deg: the camera's hand. fork_deg: 0 = tines on the floor. stone: 0 = in the fork, 1 = left on the floor at (sx, sy)
    turned by st. gx, gy, gt: where the body has driven. call: the stone is talking (its lamp shines). act: draws the scene of the clip."""
    p = sketch.Pose()
    G = lambda m: m.rotate([0, 0, gt]).translate([gx, gy, 0])
    p.add("body", G(tub()), GREEN)
    p.add("lid", G(lid()), GREEN)
    p.add("battery hatch", G(hatch()), MOSS)
    p.add("bumper", G(bumper()), INK, 6)
    p.add("axle", G(cyl_y(0, AZ, -67.5, 67.5, 8, 32)), STEEL, 53)
    for side in (1, -1):
        S = (lambda m: G(m)) if side > 0 else (lambda m: G(m.mirror([0, 1, 0])))
        w, t = wheel(run)
        p.add("wheel", S(w), MOSS)
        p.add("tyre", S(t), INK, 11)
        p.add("bearing", S(cyl_y(0, AZ, 59.6, 66.6, 22, 40) - cyl_y(0, AZ, 50, 70, 8.1, 32)), STEEL, 12)
        p.add("roller", S(cyl_y(80, 16, 33, 40.4, 32, 48) - cyl_y(80, 16, 30, 45, 3.2, 20) - cyl_y(80, 16, 38, 45, 26, 40)), MOSS)
        p.add("roller pin", S(cyl_y(80, 16, 30.2, 43.2, 3, 16)), STEEL, 1)
        for k, (x, z) in enumerate(MOT):
            p.add("motor", S(kit.n20(x, z, 1, YF, encoder=k == 1)[0]), STEEL, 18 if k == 1 else 10)
            p.add("pinion", S((gear(16, 5.2) - cyl_y(0, 0, -1, 9, 3.1, 16)).rotate([0, 11.25 * (k == 0) - math.degrees(run / R) * 1.75, 0]).translate([x, 49.6, z])), MINT)
    p.add("battery", G(kit.battery_4aa().translate([42.5, 0, 14.2])), CELL, 105)
    p.add("board", G(kit.board_pico().translate([41, 7, 53])), PCB, 45)
    for y in (-16, 16):
        p.add("motor driver", G(kit.motor_driver().rotate([0, 0, 90]).translate([55, y, 31.2])), PCB, 2)
    p.add("motion sensor", G(box(65, 72, -10, 10, 34, 49)), PCB, 2)
    p.add("wires, plugs, screws", G(box(53, 64, -30, 30, 37.5, 49)), CELL, 24)
    p.add("fork servo", G(sketch.servo().mirror([1, 0, 0]).rotate([-90, 0, 0]).translate([35.6, -3.6, 39.5])), STEEL, 13)
    a = math.radians(fork_deg)
    A, B = [(x + 10.4 * math.sin(a), z + 10.4 * math.cos(a)) for x, z in ((PX, PZ), (30, 39.5))]
    ring = np.linspace(0, 2 * math.pi, 17)[:-1]
    p.add("servo arm", G(kit.hull([(x, y, z) for q in ring for y in (9.2, 12.4) for x, z in ((30 + 3.4 * math.cos(q), 39.5 + 3.4 * math.sin(q)), (B[0] + 2.4 * math.cos(q), B[1] + 2.4 * math.sin(q)))]) - cyl_y(30, 39.5, 5, 13, 5.2, 20)), MINT)
    p.add("rod", G(kit.hull([(c[0] + 1.6 * math.cos(q), y, c[1] + 1.6 * math.sin(q)) for q in ring for y in (12.8, 14.6) for c in (A, B)])), STEEL, 1)
    p.add("fork", G(forked(fork_deg)(fork())), MINT)
    p.add("fork pin", G(cyl_y(PX, PZ, -45, 45, 4, 24)), STEEL, 9)
    p.add("hand servo", G(sketch.servo().rotate([0, 0, -90]).rotate([0, 90, 0]).translate([62.3, HY + 5.6, HZ])), STEEL, 13)
    H = lambda m: G(hand_at(hand_deg)(m))
    p.add("hand", H(hand()), MINT)
    p.add("camera board", H(box(3.8, 13.8, BR - 10.5, BR + 10.5, -8.75, 8.75)), INK, 6.5)
    p.add("camera cable", H(box(3.8, 4.4, BR + 10.7, HL - 6.8, -3, 3)), "#c98a3a", 0.5)
    p.add("camera", H(box(3.6, 8, HL - 4.6, HL + 4.6, -4.4, 4.4) + cyl_x(HL, 0, 8, 11, 7.4, 24)), INK, 1.5)
    p.add("lens", H(cyl_x(HL, 0, 11.1, 11.6, 4.4, 24)), "#dfe8f2", 0)
    p.add("lamp", H(box(9.5, 11.5, HL - 11, HL - 7, -2, 2)), "#f4efe0", 0.3)
    for dy, tilt in ((-11, 0), (11, 35)):                                    # one looks ahead, one looks at the floor for stairs
        p.add("distance sensor", G(box(-1.5, 1.5, -9, 9, -5.5, 5.5).rotate([0, tilt, 0]).translate([91, dy, 17.5])), INK, 2)
    p.add("sensor shelf", G(box(75.8, 93.5, -30.2, 30.2, 8.8, 10.4)), GREEN)
    if stone < 0.5:
        T = lambda m: G(forked(fork_deg, 3.4 * min(1.0, fork_deg / 12.0))(m.translate([SX, 0, 0])))
    else:
        T = lambda m: m.rotate([0, 0, st]).translate([sx, sy, 0])
    p.add("stone", T(stone_shell()), PEBBLE)
    p.add("stone camera", T(kit.camera_board().rotate([0, 0, 180]).translate([-27, 0, 26])), INK, 8)
    p.add("stone lens", T(cyl_x(0, 26, -27.7, -27.1, 5.4, 24)), "#dfe8f2", 0)
    p.add("stone battery", T(box(-15, 15, -10, 10, 4.6, 11.6)), CELL, 9)
    p.add("stone weight", T(cyl_z(0, 0, 1.9, 4.4, 31, 48)), STEEL, 15)
    p.add("stone amplifier", T(box(14, 17, -9, 9, 15, 33)), PCB, 3)
    p.add("stone loudspeaker", T(cyl_z(0, 0, 39, 43.4, 23, 40)), STEEL, 5)
    p.add("stone lamp", T(box(-28.6, -27.4, 12.8, 15.7, 21.8, 25.7)), GLOW if call > .5 else "#7d7461", 0.3)
    p.parts[-1]["glow"] = call > .5
    if call > .5:                                                            # the sound, drawn as rings in the pictures only
        for k in range(2):
            f = (call * 8 + k * .5) % 1.0
            q = 26 + 30 * f
            p.parts.append(dict(name="sound", solid=T(cyl_z(0, 0, 54 + 34 * f, 55.2 + 34 * f, 2 * q, 48) - cyl_z(0, 0, 50, 99, 2 * q - 4, 48)), color=sketch.rgb(GLOW), grams=0.0, printed=False, real=False, glow=True))
    for q in p.parts:                                                        # walls this thin print solid: weigh them as solid
        if q["printed"]:
            q["grams"] = q["solid"].volume() / 1000.0 * kit.PETG
    c, s = math.cos(math.radians(gt)), math.sin(math.radians(gt))
    p.touch(*[(gx + x * c - y * s, gy + x * s + y * c) for x, y in ((0, 63), (0, -63), (80, 36.7), (80, -36.7))])
    if act > .5:
        p.parts.append(dict(name="wall", solid=box(500, 530, -400, EDGE, 0, 210), color=sketch.rgb("#e6e2d8"), grams=0.0, printed=False, real=False))
        for f in (f1, f2):
            foot = kit.slab(235, 82, 36, 0, 48, 0, 0) + cyl_z(-55, 0, 40, 230, 82)
            p.parts.append(dict(name="foot", solid=foot.translate(list(f)).translate([430, -10, 0]).rotate([0, 0, face]).translate([-430, 10, 0]), color=sketch.rgb("#c4573f"), grams=0.0, printed=False, real=False))
    return p


def EXTRA_EYES(hand_deg=REST, gx=0.0, gy=0.0, gt=0.0, **_):
    a, q = math.radians(hand_deg), math.radians(gt)
    x, y = HX + 12.2, HY + HL * math.cos(a)
    return {"cam": ((gx + x * math.cos(q) - y * math.sin(q), gy + x * math.sin(q) + y * math.cos(q), HZ + HL * math.sin(a)), (math.cos(q), math.sin(q), 0.0), 30.0)}


ROLE = "both"
# N20 50:1 on four NiMH cells: 80% of 590 rpm and of 0.86 kg cm; the printed gears add 1.75
DRIVE = dict(motors=4, stall=0.69, rpm=472, radius=R, gear=1.75, load_share=0.85)        # share while pushing 4 N at 15 mm, worked out by hand
POSES = dict(travel={}, hide=dict(fork_deg=0.0), low_look={}, peek=dict(hand_deg=OUT), high_look=dict(hand_deg=UP), push={})
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")
VIEW = (-42, 20)
SHOTS = [("On the move, voice aboard", {}),
         ("The voice left behind: only the light stone talks", dict(stone=1.0, sx=-200.0, sy=10.0, st=25.0, fork_deg=0.0, hand_deg=50.0, call=1.0)),
         ("The hand out to one side: the body stays behind the door", dict(hand_deg=OUT)),
         ("The hand up", dict(hand_deg=UP)),
         ("Hidden: every motor off", dict(fork_deg=0.0))]

EDGE = -95.0                                                   # free end of the wall in the clip
BACK = EDGE + 10 - 171                                         # where it stands so that only the camera clears the wall


def key(t, x=0.0, y=0.0, turn=0.0, hand=REST, fork=0.0, stone=1.0, run=0.0, call=0.0, a=-430.0, b=-430.0, za=0.0, zb=0.0, face=180.0):
    return (t, dict(gx=x, gy=y, gt=turn, hand_deg=hand, fork_deg=fork, stone=stone, run=run, call=call, act=1.0, sx=SX, sy=0.0, st=0.0, f1=(a, 75.0, za), f2=(b, -55.0, zb), face=face))


# real speed: the dash peaks at 0.92 m/s with 0.36 g; turns are 90 degrees in 0.4 s. The player counts, facing away, then turns.
THERE = dict(x=645, y=BACK, turn=-180, run=890)
SEEK = dict(THERE, hand=OUT, face=0.0)
CLIP = [key(0.0, x=-120, run=-120, fork=CARRY, stone=0.0),
        key(0.5, fork=CARRY, stone=0.0), key(0.9, stone=0.0), key(0.95),               # stops, lowers its voice to the floor
        key(2.0, x=645, run=645), key(2.4, x=645, turn=-90, run=645),                   # drives on without it
        key(3.15, x=645, y=BACK, turn=-90, run=890), key(3.55, **THERE),
        key(3.6, **THERE, call=0.52), key(4.0, **THERE, call=0.58, hand=OUT, face=90.0),   # the stone whistles; one hand out past the wall
        key(4.3, **SEEK, call=0.62),
        key(4.6, **SEEK, call=0.67, a=-330, za=40), key(4.9, **SEEK, call=0.72, a=-235),
        key(5.2, **SEEK, call=0.77, a=-235, b=-330, zb=40), key(5.5, **SEEK, call=0.81, a=-235, b=-235),    # you have found its voice
        key(6.6, **SEEK, call=1.0, a=-235, b=-235),
        key(7.0, **dict(SEEK, hand=REST), call=1.0, a=-235, b=-235),                    # and now it knows that you follow noises
        key(7.6, **dict(SEEK, hand=REST), call=1.0, a=-235, b=-235)]
CLIP_VIEW = (36, 30)


if __name__ == "__main__":
    for f in (0, 6, 15, CARRY):
        for h in (REST, UP, OUT):
            n = sketch.measure(pose(fork_deg=f, hand_deg=h))
            print(f, h, n["grams"], n["balance_mm"], n["lowest_point_mm"], n["bought_parts_overlapping_mm3"])
    n = sketch.measure(pose(stone=1.0, sx=-500))
    P = pose()
    for i, a in enumerate(P.parts):
        for b in P.parts[i + 1:]:
            if a["printed"] and b["printed"]:
                v = kit._overlap(a["solid"], b["solid"])
                if v > 5:
                    print("printed", a["name"], b["name"], round(v))
    g = {}
    for q in P.parts:
        g[q["name"]] = g.get(q["name"], 0) + q["grams"]
    print({k: round(v, 1) for k, v in g.items()})
    print("stone", round(sum(v for k, v in g.items() if k.startswith("stone")), 1))
