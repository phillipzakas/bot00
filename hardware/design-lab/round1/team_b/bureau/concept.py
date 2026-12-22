"""Bureau: a small cabinet on four wheels. Two wheels carry the cabinet, two carry its drawer, so driving them apart opens it."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_x, cyl_y, cyl_z

TEAM, NAME = "Team B", "Bureau"
TAGLINE = "A small official with one drawer. Its wheels open it: to give, to receive, to keep, and to stretch out for a hill"

PINE, BONE, YELLOW, SLATE, BLUE, GREEN, RED = "#1f5a50", "#ece6d9", "#f5b731", "#24272d", "#3b5bdb", "#2f8a5b", "#8a2b2b"
REAR, FRONT = -35.0, 30.0       # the two axles when shut
OPEN = 75.0                     # how far the drawer travels
PIV = (14.0, 118.0)             # the phone tips about this line (x, z)
IN = 91.0                       # inner face of the cabinet sides


def soft(x0, x1, y0, y1, z0, z1, r):
    """A box with its upright edges rounded."""
    return kit.slab(x1 - x0, y1 - y0, r, z0, z1, (x0 + x1) / 2, (y0 + y1) / 2)


def cabinet():
    x, z = PIV
    arch = [(x + 19 * math.cos(a), z + 19 * math.sin(a)) for a in np.linspace(0, math.pi, 49)]
    side = kit.rounded_rect(134, 60, 7).translate([-5.0, 42]) + kit.CrossSection.hull_points(arch + [(x - 19, 60), (x + 19, 60)])
    side = side.offset(9, kit.JoinType.Round, 2.0, 64).offset(-9, kit.JoinType.Round, 2.0, 64)      # soft inner corners only
    walls = [side.extrude(4).rotate([90, 0, 0]).translate([0, y, 0]) for y in (IN + 4, -IN)]
    top = box(-68, 62, -IN - 1, IN + 1, 69, 72)
    back = box(-72, -69, -IN - 1, IN + 1, 18, 66) + box(-72, -66, -IN - 1, IN + 1, 60, 65)
    lid = kit.rounded_rect(134, 60, 7).extrude(2 * IN + 2).rotate([90, 0, 0]).translate([-5, IN + 1, 42])       # rounds the back edge
    lid = (lid - lid.translate([3, 0, -3]) - box(-60, 80, -200, 200, 0, 68.9)) ^ box(-80, 61.9, -200, 200, 12, 80)
    guides = kit.union([box(24, 52, *sorted((s * 52, s * 60)), 42, 70) - cyl_x(s * 56, 47, 0, 80, 4.6) for s in (-1, 1)])     # the drawer rods slide in these
    return kit.union(walls + [top, lid, guides])


def cabinet_studs():
    return kit.studs(4, 22, 72, cx=-48)[0]


def drawer():
    front = kit.rounded_rect(57, 190, 6).extrude(5).rotate([0, 90, 0]).translate([62.6, 0, 43.5])
    tray = soft(-60, 62.8, -49, 49, 13, 56, 6) - soft(-57.5, 61, -46.5, 46.5, 15.5, 60, 4) + soft(-58, 62, -47, 47, 32, 34, 4)     # false floor over the battery
    pods = kit.union([box(8, 62.8, *sorted((s * 48, s * 79)), 13, 23.6) + box(53, 62.8, *sorted((s * 48, s * 79)), 13, 58) for s in (-1, 1)])
    lugs = kit.union([box(-60, -54, *sorted((s * 48, s * 59)), 41, 53) for s in (-1, 1)])
    return front, tray + pods + lugs


def rolling(x, s):
    """One wheel and its servo. s: +1 left, -1 right."""
    tyre = cyl_y(x, 30, *sorted((s * 81, s * 89)), 60, 72) - cyl_y(x, 30, *sorted((s * 80, s * 90)), 47, 64)
    hub = cyl_y(x, 30, *sorted((s * 82, s * 88)), 47.5, 64) - kit.union([cyl_y(x + 15 * math.cos(a), 30 + 15 * math.sin(a), *sorted((s * 80, s * 90)), 9) for a in np.arange(6) * math.pi / 3])
    servo = sketch.servo().rotate([90 * -s, 0, 0]).translate([x - 5.6, s * 68, 30])
    return tyre, hub, servo


def cradle():
    """Drawn round the pivot line at the origin; the phone stands in it on its long side."""
    c = [box(-10, -4.9, -36, 86, -43, -18), box(-10, -4.9, -86, 86, -43, -37), box(-10, 6.4, -86, 86, -43, -39.6)]
    for s in (-1, 1):
        cup = soft(-10, 6.6, *sorted((s * 82.0, s * 86)), -43, 26, 1.8) + box(4.8, 6.6, *sorted((s * 79.6, s * 84)), -43, 20)
        cup += cyl_y(0, 0, *sorted((s * 86, s * 94)), 9, 32) + cyl_y(0, 0, *sorted((s * 86, s * 90)), 18, 40)
        c.append(cup)
    return kit.union(c) - box(-3.5, 4.2, -95, -75, -8, 8)          # charging plug, through one end


def brick():
    b = box(-16, 16, -8, 8, 0, 9.6)
    return b + kit.union([kit.stud(x, y, 9.6) for x in (-12, -4, 4, 12) for y in (-4, 4)])


def pose(open_=0.0, look=-12.0, gaze=(0.0, 0.0), blink=0.0, gift=200.0, **_):
    """open_: 0 shut, 1 out. look: + tips the face down toward the drawer, - up toward you. gift: how high a brick is above the tray."""
    p = sketch.Pose()
    d = open_ * OPEN
    p.add("cabinet", cabinet(), PINE)
    p.add("studs", cabinet_studs(), PINE)
    front, tray = drawer()
    p.add("drawer front", front.translate([d, 0, 0]), PINE)
    p.add("tray", tray.translate([d, 0, 0]), YELLOW)
    for s in (-1, 1):
        for x in (REAR, FRONT + d):
            t, h, sv = rolling(x, s)
            p.add("tyre", t, SLATE, grams=4)
            p.add("wheel", h, BONE, grams=5)
            p.add("drive servo", sv, BLUE, grams=10)
        p.add("slide rod", cyl_x(s * 56, 47, -60 + d, 62 + d, 4), "#b9bdc4", grams=11)
    p.add("tilt servo", sketch.servo().rotate([90, 0, 0]).translate([-14, -56, 62]), BLUE, grams=12)
    p.add("battery", kit.battery_4aa().translate([-24 + d, 0, 15.7]), RED, grams=105)
    p.add("board", kit.board_pico().rotate([180, 0, 0]).translate([-30, 0, 68.5]), GREEN, grams=45)

    def tip(m):
        return m.rotate([0, look, 0]).translate([PIV[0], 0, PIV[1]])
    p.add("cradle", tip(cradle()), BONE)
    p.phone(lambda m: tip(m.translate([-4.4, 0, -81.7]).rotate([90, 0, 0])), sideways=True, gaze=gaze, blink=blink)
    if gift <= 150:
        p.add("brick", brick().rotate([0, 0, 62]).translate([-2 + d, 4, 34.1 + gift]), "#d62f2f", grams=3)
    w = 85
    p.touch((REAR, w), (REAR, -w), (FRONT + d, w), (FRONT + d, -w))
    return p


SHOTS = [("Open for business", dict(open_=1, look=-14, gift=0)),
         ("Shut", dict()),
         ("Considering what you gave it", dict(open_=1, look=42, gift=0, gaze=(0, -0.4))),
         ("Shut, and keeping it", dict(look=-14, gaze=(-1, 0.4), blink=0.55))]
CLIP = [(0.0, dict()), (0.5, dict()), (0.9, dict(open_=1)), (1.2, dict(open_=1)), (1.5, dict(open_=1, look=42, gaze=(0, -0.4))),
        (2.0, dict(open_=1, look=42, gaze=(0, -0.4))), (2.3, dict(open_=1, look=-20, gift=150)), (2.7, dict(open_=1, look=-20, gift=150)),
        (3.0, dict(open_=1, look=-14, gift=0)), (3.35, dict(open_=1, look=42, gaze=(0, -0.4), gift=0)),
        (4.0, dict(open_=1, look=42, gaze=(0, -0.4), gift=0)), (4.3, dict(open_=1, look=-14, gift=0)), (4.8, dict(open_=1, look=-14, gift=0)),
        (5.1, dict(open_=0, look=-14, gift=0)), (5.5, dict(look=-14, gift=0)), (5.75, dict(look=-14, gift=0, gaze=(-1, 0.4), blink=0.5)),
        (6.0, dict(look=-14, gift=0, gaze=(-1, 0.4), blink=0.5))]
VIEW = (-38, 24)
