"""Hush, crossways: the slab passes right through the hull. As long as the slab is wide: an exact cross."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import *
import common as c

TEAM, NAME, TAGLINE = "Team A", "Hush, crossways", "The black slab passes through the slim white hull, and light runs out along it on both sides"
LOOK, ROLE = "studio", "both"
DRIVE, POSES, LOOKS_WITH, SHOTS, CLIP = c.DRIVE, c.POSES, c.LOOKS_WITH, c.shots(148), c.clip()
VIEW, CLIP_VIEW = (-38, 24), (-36, 22)

H, GAP = 62.0, 2.0
LUG = 38.0                                                          # the hull holds the hinge rod here, left and right
S = Slab(True, 3.0, 5.0, front=6.0, notches=((30.4, LUG + 3.6), (-LUG - 3.6, -30.4)))
HX, HZ = -S.cx, H - S.deep
FLOOR = H - 18.0
X0, X1 = -S.lx / 2 - GAP, S.lx / 2 + GAP + 1.7                       # the channel through the hull
WHEELS = [(x, s, 32.8, (x > 0) == (s > 0)) for x in (45.0, -45.0) for s in (1, -1)]     # one encoder a side: each axle has one long and one short motor
HULL = Hull(H, (S.ly / 2, 54.0), (77.5, 48.0), (68.0, 38.0, 22.0), 40.0, nf=6.0)
YD = 27.4                                                           # where the drive stands


def profile(g):
    """The channel from the side: corners round below, a wide soft lip above, so that the leaning glass clears it."""
    r, pts = 4.0, []
    a, b, z = X0 - g, X1 + g, FLOOR - g
    for k in range(9):
        q = math.radians(180 + 90 * k / 8)
        pts.append((a + r + r * math.cos(q), z + r + r * math.sin(q)))
    for k in range(9):
        q = math.radians(270 + 90 * k / 8)
        pts.append((b - r + r * math.cos(q), z + r + r * math.sin(q)))
    e = 6.0
    for k in range(11):
        q = math.radians(90 * k / 10)
        pts.append((b + e * (1 - math.cos(q)), H - e + e * math.sin(q)))
    pts += [(b + e, H + 9), (a - e, H + 9)]
    for k in range(11):
        q = math.radians(90 - 90 * k / 10)
        pts.append((a - e * (1 - math.cos(q)), H - e + e * math.sin(q)))
    return pts


def channel(g=0.0):
    return kit.extrude_xz([profile(g)], -120, 120)


def lugs():
    m = box(200, 201, 0, 1, 0, 1)
    for y in (LUG, -LUG):
        m += cyl_y(HX, HZ, y - 3, y + 3, 5.0, 32) + box(HX, X1 + 4, y - 3, y + 3, HZ - 3.5, HZ - 0.6)
    return (m ^ box(-99, 99, -99, 99, 0, 99)) - cyl_y(HX, HZ, -99, 99, 2.1, 24)


def shell():
    return (HULL.skin(WHEELS) - channel(ROOM) - cyl_x(0, HULL.zw, 70, 100, 3.6, 32)) - lugs()


def room():
    slot = box(X1 - 5, X1 + 9, YD + 1.4, YD + 6.6, FLOOR - 3.0, HZ + 3.5)
    return ((channel(ROOM) - channel()) ^ HULL.solid(0.05) ^ box(-99, 99, -99, 99, 0, H)) - slot - lugs()


def panels():
    return cells(-30.0, 3, 3, 26.0, FLOOR, box(X0 + 4, X1 - 4, -40, 40, 0, 99))


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, wake=1.0, light=1.0, red=1.0, mood="open", phone=1.0, thing=0.0, inside=0.0, **_):
    """up: 0 flat, 90 upright, 120 leaning forward. wake: eyes. light: the room. red: the point."""
    p = Pose()
    if inside < 0.5:
        p.white(shell, room, panels, light)
    p.point(HULL.waist[0], HULL.zw, red)
    p.add("pan", once("pan", lambda: HULL.pan(WHEELS, [(-31, 31, -31, 31)])), BLACK)
    p.add("battery lid", kit.slab(61, 61, 6, 9.0, 10.3), BLACK)
    p.add("battery", kit.battery_4aa().rotate([0, 0, 90]).translate([0, 0, 10.8]), "#444444", grams=105)
    p.add("board", kit.board_pico().translate([-4, 0, 28.4]), "#2f7d4f", grams=30)
    p.add("lugs", once("lugs", lambda: lugs() ^ HULL.solid()), BLACK)
    p.add("hinge rod", cyl_y(HX, HZ, -LUG - 3, LUG + 3, 2.0, 24), BLACK, grams=2)
    p.wheels(WHEELS)
    p.steel(-69.0, -52.5, -29, 29, 12.4, 24.4)
    p.steel(-68.0, -51.0, -22, 22, 27.0, 39.0)
    p.steel(52.5, 60.0, -27, 27, 12.4, 22.4)
    for s in (1, -1):
        p.add("motor driver", kit.motor_driver().translate([-58, s * 12, 40.6]), PART, grams=2)
        p.add("stairs sensor", box(62, 65, *sorted((s * 13, s * 26)), 12, 24), PART, grams=2)
    p.add("loudspeaker", box(62.3, 65.3, -11, 11, 12.2, 26), "#555555", grams=6)
    drive(p, up, (HX, HZ), (HX + 21, HZ - 7.6), 200, YD, stack=2.0)
    if "bored" not in c.CACHE:
        c.CACHE["slab"] = S.solid() - cyl_y(0, 0, -99, 99, 2.2, 24)
        c.CACHE["bored"] = True
    p.slab(S, (HX, HZ), up, phone, gaze, blink, wake, mood)
    if thing > 0.5:
        p.extra = [(Manifold.sphere(9, 64).translate([165, -30, 9]), "#8d8a84")]
    return p
