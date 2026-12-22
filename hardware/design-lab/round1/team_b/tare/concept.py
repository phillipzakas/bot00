"""Tare: a plank through two open rings. The phone slides along the plank; its weight is the robot's muscle, and its measure."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_x, cyl_y, cyl_z

TEAM, NAME = "Team B", "Tare"
TAGLINE = "A plank through two rings that slides its own face along to keep its balance. Put something on its tail and it weighs it"

COBALT, BONE, CORAL, SLATE, BLUE, GREEN, RED, STEEL = "#2549b5", "#ece6d9", "#f0633f", "#24272d", "#3b5bdb", "#2f8a5b", "#8a2b2b", "#b9bdc4"
R = 80.0                          # rings: outside radius; the body rocks about their centre
Y0, Y1 = 92.0, 104.0              # each ring runs from Y0 to Y1 out from the middle
NOSE, TAIL = 112.0, -132.0        # ends of the plank
TRAY = -108.0                     # middle of the tray
RX, RZ = 24.0, 38.4               # the rollers that carry the rings


def soft(x0, x1, y0, y1, z0, z1, r):
    return kit.slab(x1 - x0, y1 - y0, r, z0, z1, (x0 + x1) / 2, (y0 + y1) / 2)


def ring(s):
    y0, y1 = sorted((s * Y0, s * Y1))
    tyre = cyl_y(0, R, y0, y1, 2 * R, 128) - cyl_y(0, R, y0 - 1, y1 + 1, 2 * R - 7, 128)
    rim = cyl_y(0, R, y0 + 0.6, y1 - 0.6, 2 * R - 7, 128) - cyl_y(0, R, y0 - 1, y1 + 1, 2 * R - 32, 128)
    return tyre, rim


def plank():
    """Thin, with ends curved up like a ski so they ride over a pencil or a carpet edge."""
    def outline(e):
        lo, hi = 24.0 + e, 46.0 - e
        pts = [(TAIL + 26, lo), (NOSE - 26, lo), (NOSE - 8, lo + 5), (NOSE - e, 39), (NOSE - e - 3, hi), (TAIL + e + 3, hi), (TAIL + e, 39), (TAIL + 8, lo + 5)]
        return kit.CrossSection([pts])
    out = outline(0).offset(-2, kit.JoinType.Round).offset(2, kit.JoinType.Round, 2.0, 32).extrude(96).rotate([90, 0, 0]).translate([0, 48, 0])
    out = out ^ soft(TAIL, NOSE, -48, 48, 0, 100, 16)
    inner = outline(2.2).extrude(91).rotate([90, 0, 0]).translate([0, 45.5, 0]) ^ box(TAIL + 48, NOSE - 24, -60, 60, 0, 100)
    out -= inner
    out -= soft(-68, 78, -7, 7, 40, 50, 4)                                        # the rack looks through here
    arm = soft(-46, 40, -88, 88, 29, 45.9, 8) - box(-43, 37, -86, 86, 31, 43.9) - box(-60, 60, -45.5, 45.5, 26.2, 43.8) - box(-45, 39, -45.5, 45.5, 20, 60)
    return out + arm


def tray():
    t = soft(TAIL + 2, TRAY + 22, -42, 42, 45, 51, 14)
    return t - kit.Manifold.sphere(60, 96).translate([TRAY, 0, 107.2])


def carriage():
    """Slides on two rods; holds the phone on its long side. The phone's back is at x = -4."""
    c = [box(-24, 24, -44, 44, 53, 56), box(-10, 6.6, -86, 86, 53, 56)]
    c += [box(-24, 24, *sorted((s * 34, s * 44)), 47.2, 54) - cyl_x(s * 39, 50.2, -30, 30, 4.4) for s in (-1, 1)]
    c += [box(-10, -4.6, -36, 86, 53, 82), box(-10, -4.6, -86, 86, 53, 59)]
    for s in (-1, 1):
        c.append(soft(-10, 6.6, *sorted((s * 82.0, s * 86)), 53, 122, 1.8) + box(5.0, 6.6, *sorted((s * 79.6, s * 84)), 53, 116))
    c += [kit.hull([(-24, y, 55), (-24, y + 4, 55), (-8, y, 55), (-8, y + 4, 55), (-8, y, 80), (-8, y + 4, 80)]) for y in (-34, 30)]
    c.append(box(-24, 24, -4, 4, 50, 54))                                          # rack
    return kit.union(c) - box(-4, 4.8, 75, 95, 85, 104)                            # charging plug


def apple():
    key = np.array([(0, 6), (6, 3), (12, 1), (20, 3), (28, 11), (32.5, 24), (32.5, 37), (28, 49), (19, 56.5), (10, 56.5), (4, 52.5), (0, 50)], float)
    from scipy.interpolate import CubicSpline
    t = np.arange(len(key))
    prof = [(max(q[0], 0), q[1]) for q in CubicSpline(t, key)(np.linspace(0, len(key) - 1, 60))]
    return kit.CrossSection([prof]).revolve(64)


def pose(s=0.0, tilt=0.0, item=300.0, gaze=(0.0, 0.0), blink=0.0, **_):
    """s: where the phone is along the plank. tilt: + nose up, tail down. item: how high an apple is above the tray."""
    p = sketch.Pose()

    def rock(m):
        return m.translate([0, 0, -R]).rotate([0, -tilt, 0]).translate([0, 0, R])
    p.add("plank", rock(plank()), BONE)
    p.add("tray", rock(tray()), CORAL)
    for k in (-1, 1):
        tyre, rim = ring(k)
        p.add("tyre", tyre, SLATE, grams=22)
        p.add("ring", rim, COBALT)
        p.add("drive roller", rock(cyl_y(-RX, RZ, *sorted((k * 89, k * 105)), 30, 48)), CORAL)
        p.add("idle roller", rock(cyl_y(RX, RZ, *sorted((k * 88.2, k * 105)), 30, 48)), CORAL)
        p.add("drive servo", rock(sketch.servo().rotate([90 * -k, 0, 0]).translate([-RX - 5.6, k * 73.5, RZ - 0.9])), BLUE, grams=10)
        p.add("rod", rock(cyl_x(k * 39, 50.2, -84, 102, 4)), STEEL, grams=18)
        p.add("rod post", rock(box(98, 103, *sorted((k * 34, k * 44)), 46, 53) + box(-85, -81, *sorted((k * 34, k * 44)), 45, 53)), BONE)
    p.add("slide servo", rock(sketch.servo().rotate([90, 0, 0]).translate([-5.6, 18, 33.2])), BLUE, grams=10)
    p.add("battery", rock(kit.battery_4aa().translate([53, 0, 26.6])), RED, grams=105)
    p.add("board", rock(kit.board_pico().rotate([0, 0, 90]).translate([-46, 0, 27])), GREEN, grams=45)
    p.add("carriage", rock(carriage().translate([s, 0, 0])), CORAL)
    p.phone(lambda m: rock(m.translate([-4.4, 0, -81.7]).rotate([90, 0, 0]).translate([s, 0, 95.2])), sideways=True, gaze=gaze, blink=blink)
    if item <= 115:
        a = apple().translate([TRAY, 0, 48.0])
        p.add("apple", rock(a) if item < 1 else a.translate([0, 0, item]), "#7fb23a", grams=120 if item < 1 else 0)
    y = (Y0 + Y1) / 2
    p.touch((0, y), (0, -y), (TAIL + 8, 34), (TAIL + 8, -34), (NOSE - 8, 34), (NOSE - 8, -34))
    return p


LEVEL, WITH = 12.0, 59.0          # where the phone must stand to balance: empty, and with the apple
UP, DOWN = 14.0, -17.4            # how far it can rock before the tail or the nose is on the floor

SHOTS = [("Weighing an apple", dict(s=WITH, item=0, gaze=(0.2, 0.2))),
         ("Empty and level. Something is coming", dict(s=LEVEL, item=30, gaze=(-0.5, 0.8))),
         ("Leaning in to look at something small", dict(s=70, tilt=DOWN, gaze=(0, -0.3))),
         ("Backing away", dict(s=-48, tilt=UP, gaze=(0.7, 0.2)))]
_l, _w = dict(s=LEVEL), dict(s=WITH, item=0)
CLIP = [(0.0, dict(_l, tilt=1.5)), (0.35, dict(_l, tilt=-1.5)), (0.6, dict(_l, item=116)), (0.65, dict(_l, item=112)), (1.2, dict(_l, item=1.2)), (1.22, dict(_l, item=0)),
        (1.4, dict(_l, item=0, tilt=UP, gaze=(0, 0.9))), (1.55, dict(_l, item=0, tilt=UP - 3, gaze=(0, 0.9))), (1.7, dict(_l, item=0, tilt=UP, gaze=(0, 0.9))),
        (2.0, dict(_l, item=0, tilt=UP, gaze=(0, 0.5))), (2.5, dict(s=74, item=0, tilt=-7)), (2.8, dict(s=53, item=0, tilt=4)), (3.05, dict(_w, tilt=-1)), (3.2, dict(_w)),
        (3.5, dict(_w, gaze=(0.7, 0.3))), (3.65, dict(_w, gaze=(0.7, 0.3), blink=1.0)), (3.8, dict(_w, gaze=(0.7, 0.3))), (4.1, dict(_w)),
        (4.12, dict(s=WITH, item=1.2)), (4.35, dict(s=WITH, item=45, tilt=DOWN, gaze=(0, -0.6))), (4.5, dict(s=WITH, item=85, tilt=DOWN + 3, gaze=(0, -0.6), blink=1.0)),
        (4.62, dict(s=WITH, item=112, tilt=DOWN, gaze=(0, -0.6), blink=1.0)), (4.66, dict(s=WITH, item=117, tilt=DOWN, gaze=(0, -0.6), blink=1.0)),
        (5.0, dict(s=WITH, item=117, tilt=DOWN, blink=0.55)), (5.5, dict(s=LEVEL - 4, item=117, tilt=3, blink=0.4)), (5.8, dict(_l, item=117, blink=0.4)), (6.0, dict(_l, item=117, blink=0.4))]
VIEW = (-28, 22)
CLIP_VIEW = (-30, 27)
