"""Gather: two thin legs hinged at the top like an open book, a pair of wheels at the foot of each, the phone on the hinge.
Drive the feet together and it rises; let them apart and it lies down. The wheels that move it are the muscles that lift it."""
import math
import kit
import sketch
from kit import box, cyl_x, cyl_y, cyl_z, union

TEAM, NAME, TAGLINE = "Team A", "Gather", "Two thin legs and a face. It draws its feet together to stand tall, and lets go to lie low"

L, WR, PIN = 140.0, 30.0, 9.0                     # hinge to axle, wheel radius, half the distance between the two hinge pins
SUN, BONE, INK, STEEL = "#f5bd1f", "#f7f3e8", "#262b33", "#a7adb3"
SERVO = "#2f3b52"


def soft(outline, z0, z1, e=1.8):
    """A plate with its edges eased."""
    mid = outline.extrude(z1 - z0 - 2 * e).translate([0, 0, z0 + e])
    return mid + union([outline.offset(-e * k).extrude(z1 - z0 - 2 * e * (1 - k)).translate([0, 0, z0 + e * (1 - k)]) for k in (0.35, 0.7, 1.0)])


def leg():
    """The front leg lying along +x from its hinge pin at the origin to its axle at (L, 0, 0), 20 thick. The top is +z."""
    outline = kit.CrossSection.batch_hull([kit.rounded_rect(12, 64, 5).translate([6, 0]), kit.rounded_rect(30, 64, 14).translate([L - 52, 0])])
    outline = outline + kit.CrossSection.batch_hull([kit.rounded_rect(20, 64, 5).translate([L - 48, 0]), kit.rounded_rect(30, 102, 11).translate([L - 4, 0])])
    outline = outline.offset(-14).offset(14)
    outline = outline.offset(14).offset(-14)
    body = soft(outline, -10, 10)
    inner = outline.offset(-2.0).extrude(16.4).translate([0, 0, -8.2])
    knuckle = cyl_y(0, 0, -32, 32, 2 * PIN - 0.6, 40)
    clear = box(-20, PIN + 1, -60, 60, -20, 20) - box(PIN - 3, 20, -60, 60, -7, 7)
    return (body - inner) - clear + knuckle - cyl_y(0, 0, -40, 40, 4)


def wheel():
    rim = sketch.wheel(WR - 3, 8) - union([cyl_y(0, 0, -5, 5, 9, 24).translate([17, 0, 0]).rotate([0, a, 0]) for a in range(0, 360, 60)])
    tyre = sketch.wheel(WR, 8) - sketch.wheel(WR - 3, 9) - union([box(WR - 1, WR + 1, -5, 5, -1.2, 1.2).rotate([0, a, 0]) for a in range(0, 360, 15)])
    return rim, tyre


def pose(a=48.0, nod=6.0, turn=0.0, go=0.0, gaze=(0.0, 0.1), blink=0.0, **_):
    """a: how steep the legs stand (degrees): 20 lies low, 70 stands tall. nod: face up. turn: face to its left. go: mm driven."""
    p = sketch.Pose()
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    top = WR + L * sa                             # height of the hinge pins
    foot = PIN + L * ca                           # axle, forward and back of the middle
    front = lambda m: m.rotate([0, a, 0]).translate([PIN + go, 0, top])
    rear = lambda m: m.rotate([0, a, 0]).rotate([0, 0, 180]).translate([-PIN + go, 0, top])
    rim, tyre = wheel()
    for put, s in ((front, 1), (rear, -1)):
        p.add("leg", put(leg()), SUN)
        for y in (-1, 1):
            sv = sketch.servo().rotate([-90, 0, 0]).translate([L - 5.6, 34, 0])
            sv = sv if y > 0 else sv.mirror([0, 1, 0])
            p.add("drive servo", put(sv.translate([0, 0, 0])), SERVO, grams=10)
            deg = math.degrees((go + s * foot) / WR)
            at = lambda m: m.rotate([0, deg, 0]).translate([go + s * foot, y * 60.0, WR])
            p.add("rim", at(rim), "#4b5563", grams=6)
            p.add("tyre", at(tyre), INK, grams=5)
            p.touch((go + s * foot, y * 64.0))
    p.add("battery", rear(kit.battery_4aa().rotate([0, 0, 0]).translate([76, 0, -7.9])), "#8a2f2f", grams=105)
    p.add("board", front(kit.board_pico().translate([78, 0, -6])), "#1f6b45", grams=45)

    # hinge: the two knuckles mesh as gears, so the head always stands midway between the legs
    head = lambda m: m.translate([go, 0, top])
    cheek = kit.Manifold.batch_hull([cyl_y(-PIN, 0, 33.4, 37, 17, 32), cyl_y(PIN, 0, 33.4, 37, 17, 32), box(-13, 13, 33.4, 37, 9, 13)])
    p.add("yoke", head(cheek + cheek.mirror([0, 1, 0]) + kit.slab(26, 74, 4, 10.5, 14)), BONE)
    p.add("hinge pins", head(cyl_y(-PIN, 0, -38, 38, 4) + cyl_y(PIN, 0, -38, 38, 4)), STEEL, grams=8)

    # rubber bands: they pull the feet together and carry nearly all of the weight
    for s in (-1, 1):
        q, off = 74.0, 0.0
        z = top - q * sa
        x = PIN + q * ca
        band = kit.Manifold.batch_hull([cyl_y(-x, z, s * 36 - 1.5, s * 36 + 1.5, 4, 16), cyl_y(x, z, s * 36 - 1.5, s * 36 + 1.5, 4, 16)])
        p.add("rubber band", band.translate([go, 0, 0]), INK, grams=2)
        for sx in (-1, 1):
            p.add("band peg", cyl_y(sx * x, z, min(s * 32, s * 40), max(s * 32, s * 40), 6, 20).translate([go, 0, 0]), BONE)

    # head: a slim neck holding two servos, one above the other. It turns on the yoke, and the phone nods at its top
    zc = 57.0
    yaw = lambda m: head(m.rotate([0, 0, turn]))
    tip = lambda m: yaw(m.rotate([0, -nod, 0]).translate([0, 0, zc]))
    neck = soft(kit.rounded_rect(17, 31, 5), 15.5, zc + 9)
    p.add("neck", yaw(neck - box(-6.5, 6.5, -13, 13, 17, zc + 7)), BONE)
    p.add("turn servo", yaw(sketch.servo().rotate([0, 0, 90]).rotate([180, 0, 0]).translate([0, 0, 28])), SERVO, grams=12)
    p.add("nod servo", yaw(sketch.servo().rotate([0, 90, 0]).rotate([0, 0, 90]).translate([0, -1.5, zc - 5.6])), SERVO, grams=12)
    plate = soft(kit.rounded_rect(62, 74, 12), 0, 3, 0.8).rotate([90, 0, 90]).translate([17, 0, 0])
    side = union([kit.Manifold.batch_hull([box(17, 18, s * 18.2 - 1.8, s * 18.2 + 1.8, -12, 12), cyl_y(0, 0, s * 18.2 - 1.8, s * 18.2 + 1.8, 15, 32)]) for s in (-1, 1)])
    jaw = box(17, 32.2, -24, 24, -43, -39.4) + box(29.2, 32.2, -24, 24, -43, -35.5)
    p.add("cradle", tip(plate + side + jaw + jaw.rotate([180, 0, 0])), SUN)
    p.phone(lambda m: tip(m.translate([0, 0, -kit.PHONE_17PM["h"] / 2]).rotate([-90, 0, 0]).translate([20.2, 0, 0])), sideways=True, gaze=gaze, blink=blink)
    return p


SHOTS = [("Standing easy", dict(a=46, nod=8, turn=-10, gaze=(-0.2, 0.2))),
         ("Lying low, looking up", dict(a=20, nod=26, turn=-22, gaze=(-0.3, 0.5))),
         ("Drawn up tall", dict(a=64, nod=-6, turn=0, gaze=(0.0, -0.2))),
         ("Looking back as it leaves", dict(a=36, nod=14, turn=-112, gaze=(-0.2, 0.2)))]
CLIP = [(0.0, dict(a=22, nod=2, go=-150)), (1.2, dict(a=22, nod=2, go=0)),                                     # creeping by
        (1.5, dict(a=21, nod=6, go=0, gaze=(-1, 0.3))), (1.9, dict(a=21, nod=18, turn=-44, go=0, gaze=(-0.4, 0.5))),  # someone is there
        (2.4, dict(a=20, nod=20, turn=-44, go=0, gaze=(-0.2, 0.5))),                                        # holds, sinks a little
        (3.3, dict(a=65, nod=-4, turn=-44, go=0, gaze=(0, 0.2))), (3.6, dict(a=62, nod=2, turn=-44, go=0, gaze=(0, 0.2))),   # rises to meet you
        (3.75, dict(a=62, nod=2, turn=-44, go=0, gaze=(0, 0.2), blink=1.0)), (3.9, dict(a=62, nod=2, turn=-44, go=0, gaze=(0, 0.2))),
        (4.5, dict(a=65, nod=6, turn=-44, go=0, gaze=(0, 0.2))), (5.2, dict(a=44, nod=-9, turn=-44, go=0, gaze=(0, -0.5))),   # breath in, bow
        (6.0, dict(a=56, nod=8, turn=-44, go=0, gaze=(0, 0.3)))]
VIEW = (-48, 13)
