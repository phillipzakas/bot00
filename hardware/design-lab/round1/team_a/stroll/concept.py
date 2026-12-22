"""Stroll: a face inside a rolling ring. It travels sideways, so its face never turns away from you.
The two rings are open wheels with teeth inside. The phone and the keel hang inside them like a hammock."""
import math
import numpy as np
import kit
import sketch
from kit import box, cyl_x, cyl_y, union

TEAM, NAME, TAGLINE = "Team A", "Stroll", "A face in a rolling ring. It walks beside you instead of driving at you, and rocks to a stop"

R, R_IN = 110.0, 97.0                        # ring: outside, tips of the inner teeth
X0, X1 = 33.0, 46.0                          # each ring's place along x (front one; the rear is its mirror)
INK, BONE, RUST, STEEL = "#1f2f3f", "#f6f1e4", "#f0603a", "#a7adb3"
PIN_R, PIN_Y = 20.0, 38.0
PIN_Z = -math.sqrt((R_IN - PIN_R) ** 2 - PIN_Y ** 2)
ARM, ARM_Y, ARM_Z = 72.0, 66.0, -60.0
ARM_IN, ARM_OUT = 98.0, -math.degrees(math.asin((R + ARM_Z - 9.0) / ARM))      # folded up, and foot on the floor


def disc(r, x0, x1, seg=96):
    return cyl_x(0, 0, x0, x1, 2 * r, seg)


def ring(x0, x1):
    """Open wheel: printed band with teeth inside and a soft tyre outside, axis on the origin."""
    teeth = union([box(x0 + 2, x1 - 2, -1.6, 1.6, R_IN, R_IN + 4).rotate([a, 0, 0]) for a in np.arange(0, 360, 6.0)])
    band = disc(R - 4, x0, x1) - disc(R_IN + 2.5, x0 - 1, x1 + 1)
    mark = union([cyl_x(0, 0, x0 - 1, x1 + 1, 5, 16).translate([0, 0, 102.6]).rotate([a, 0, 0]) for a in range(0, 360, 30)])
    tyre = disc(R, x0 + 1, x1 - 1) - disc(R - 4, x0, x1)
    grooves = union([box(x0, x1, -1.5, 1.5, R - 1.4, R + 1).rotate([a, 0, 0]) for a in np.arange(3, 360, 9.0)])
    return band + teeth - mark, tyre - grooves


def capsule(y0, z0, y1, z1, r, xa, xb):
    return kit.Manifold.batch_hull([cyl_x(y0, z0, xa, xb, 2 * r, 40), cyl_x(y1, z1, xa, xb, 2 * r, 40)])


def pose(spin=0.0, spin2=None, tilt=0.0, nod=14.0, left=0.0, right=0.0, gaze=(0.0, 0.1), blink=0.0, **_):
    """spin, spin2: front and rear ring turned (degrees). tilt: the face and keel swung inside the rings.
    nod: the phone looking up. left, right: 0 = stay folded away, 1 = its foot is on the floor."""
    p = sketch.Pose()
    up = lambda m: m.translate([0, 0, R])
    hang = lambda m: up(m.rotate([tilt, 0, 0]))

    for (x0, x1), a in (((X0, X1), spin), ((-X1, -X0), spin if spin2 is None else spin2)):
        band, tyre = ring(x0, x1)
        p.add("ring", up(band.rotate([a, 0, 0])), BONE)
        p.add("tyre", up(tyre.rotate([a, 0, 0])), INK)

    # keel: a hollow segment that holds everything heavy as low as it can go
    seg = lambda r, x, top: disc(r, -x, x) ^ box(-60, 60, -100, 100, -100, top)
    keel = seg(93.5, 31.5, -45) - seg(91.5, 30, -46.5)
    slot = union([box(-20, -8, s * 50 - 60 if s < 0 else 50, s * 50 if s < 0 else 110, -90, -40) for s in (-1, 1)])
    p.add("keel", hang(keel - slot), RUST)
    p.add("battery", hang(kit.battery_4aa().translate([0, 0, -85])), "#8a2f2f", grams=105)
    p.add("board", hang(kit.board_pico().rotate([0, 0, 90]).translate([0, 0, -64])), "#1f6b45", grams=45)
    for s in (1, -1):                        # front ring's motor on one side, rear ring's on the other
        sv = sketch.servo().rotate([0, 90, 0]).translate([14, 0, 5.6])
        sv = sv if s > 0 else sv.rotate([0, 0, 180])
        p.add("drive servo", hang(sv.translate([0, s * PIN_Y, PIN_Z])), "#2b3a55", grams=10)
        xa, xb = sorted((s * (X0 + 1.5), s * (X1 - 2)))
        gear = cyl_x(0, 0, xa, xb, 2 * PIN_R - 3, 40) + union([box(xa, xb, -1.5, 1.5, 15, PIN_R).rotate([a, 0, 0]) for a in range(0, 360, 30)])
        gear = gear - union([cyl_x(0, 11, xa - 1, xb + 1, 6, 20).rotate([a, 0, 0]) for a in range(0, 360, 72)])
        p.add("pinion", hang(gear.rotate([-spin * R_IN / PIN_R, 0, 0]).translate([0, s * PIN_Y, PIN_Z])), INK)

    # back arch, the two axles that ride on the inside of the rings, and the bridge with studs
    arch = (disc(93, -31, -22) - disc(83, -40, 0)) ^ box(-60, 60, -100, 100, -60, 100)
    bridge = (kit.slab(62, 56, 6, 78, 81.5) + box(-31, -22, -28, 28, 74, 80))
    p.add("arch", hang(arch + bridge), INK)
    p.add("studs", hang(kit.studs(7, 6, 81.5)[0]), INK)
    for s in (-1, 1):
        y, z = s * 47.0, 74.0
        rod = cyl_x(y, z, -X1 + 1, X1 - 1, 5, 20)
        p.add("axle", hang(rod), STEEL, grams=6)
        p.add("axle lug", hang(union([capsule(y, z, s * 24, 79.7, 4.5, xa, xb) for xa, xb in ((22, 31), (-31, -22))]) - cyl_x(y, z, -50, 50, 5)), INK)
        p.add("roller", hang(union([cyl_x(y, z, xa, xb, 18, 32) for xa, xb in ((X0 + 2, X1 - 2), (-X1 + 2, -X0 - 2))]) - rod), INK)

    # phone cradle: turns about the phone's own middle, so a small servo is enough
    turn = lambda m: hang(m.translate([-8, 0, 0]).rotate([0, -nod, 0]).translate([8, 0, 0]))
    plate = kit.rounded_rect(78, 74, 12).extrude(3).rotate([90, 0, 90]).translate([0.7, -7, 0]) - cyl_x(-7, 0, -5, 9, 40, 48)
    jaw = box(0.7, 16.5, -26, 26, -43, -39.4) + box(13.5, 16.5, -26, 26, -43, -35.5)
    p.add("cradle", turn(plate + jaw + jaw.rotate([180, 0, 0])), RUST)
    p.add("nod servo", hang(sketch.servo().rotate([90, 0, 0]).rotate([0, 90, 0]).translate([-14, 17, 0])), "#2b3a55", grams=12)
    p.add("cradle hinge", hang(box(-31, -22, -86, -20, -7, 7) + box(-31, -22, 20, 86, -7, 7) + box(-26, -20, -22, 22, -9, 9)), INK)
    p.phone(lambda m: turn(m.translate([0, 0, -kit.PHONE_17PM["h"] / 2]).rotate([-90, 0, 0]).translate([4, -4, 0])), sideways=True, gaze=gaze, blink=blink)

    # two stays: feet on slopes, a way to push off, and a way to point
    for s, k in ((1, left), (-1, right)):
        a = math.radians(ARM_IN + (ARM_OUT - ARM_IN) * k)
        ye, ze = s * (ARM_Y + ARM * math.cos(a)), ARM_Z + ARM * math.sin(a)
        p.add("stay", hang(capsule(s * ARM_Y, ARM_Z, ye, ze, 5.0, -17.5, -10.5)), RUST)
        p.add("foot roller", hang(cyl_x(ye, ze, -21, -7, 18, 32)), INK)
        p.add("stay servo", hang(sketch.servo().rotate([0, 90, 0]).translate([0, 0, 5.6]).translate([-18.5 if s > 0 else -18.5, 0, 0]).rotate([0, 0, 0 if s > 0 else 180]).translate([0, s * PIN_Y, PIN_Z])), "#2b3a55", grams=12)
        p.add("ballast", hang(cyl_x(s * 49, -70.5, -29, 29, 10)), STEEL, grams=36)

    # Where it stands: the rings touch on a line under the axle. Without a foot down the hanging weight still brings it
    # back on slopes up to about 12 degrees; that limit is given here as an equivalent foot of 18 mm.
    for x in (-X1, X1):
        p.touch((x, 18), (x, -18))
    if left > 0.98:
        p.touch((-14, ARM_Y + ARM * math.cos(math.radians(ARM_OUT))))
    if right > 0.98:
        p.touch((-14, -ARM_Y - ARM * math.cos(math.radians(ARM_OUT))))
    return p


def go(y, **k):
    return dict(k, y=y, spin=-math.degrees(y / R))


SHOTS = [("At ease", dict(nod=14, gaze=(0.1, 0.1))),
         ("Puzzled: rolls half a step, the face stays tilted", go(-25, tilt=-17, nod=18, gaze=(0.5, 0.4))),
         ("Standing its ground: both stays down", dict(left=1, right=1, nod=22, gaze=(0, 0.4))),
         ("Pointing: \"over there\"", dict(left=0.70, tilt=-5, nod=8, gaze=(0.9, 0.0)))]
CLIP = [(0.0, go(150, yaw=12, nod=8, gaze=(-0.8, 0))), (1.3, go(20, yaw=12, nod=8, gaze=(-0.8, 0))),           # strolling past
        (1.7, go(-14, yaw=6, tilt=13, nod=10, gaze=(-0.2, 0))), (2.2, go(4, yaw=-14, tilt=-8, nod=14, gaze=(0, 0.3))),      # sees you: rocks to a stop
        (2.7, go(-3, yaw=-16, tilt=4, nod=16, gaze=(0, 0.4))), (3.0, go(0, yaw=-16, nod=18, gaze=(0, 0.5))), (3.1, go(0, yaw=-16, nod=18, gaze=(0, 0.5), blink=1.0)),
        (3.25, go(0, yaw=-16, nod=18, gaze=(0, 0.5))), (3.7, go(14, yaw=-16, tilt=16, nod=20, gaze=(0, 0.5))), (4.4, go(14, yaw=-16, tilt=16, nod=20, gaze=(0, 0.5))),  # head on one side
        (4.9, go(0, yaw=-16, nod=10, gaze=(0.9, 0), left=0.68)), (5.6, go(0, yaw=-16, nod=10, gaze=(0.9, 0), left=0.68))]   # "that way?"
VIEW = (-32, 12)
CLIP_VIEW = (-14, 8)
