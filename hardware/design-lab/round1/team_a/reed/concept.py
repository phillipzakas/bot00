"""Reed: a phone held up by a bending column, standing between two slim tracks. The feet are steady, everything above them is fluid.
The whole body is one stack of discs from the floor to the phone: battery, board, servos, then six loose discs round a soft core.
Four cords run through the loose discs; two servos pull them and the column leans any way."""
import math
import kit
import sketch
from kit import box, cyl_x, cyl_y, cyl_z, union

TEAM, NAME, TAGLINE = "Team A", "Reed", "Steady feet, a bending body. It leans in to listen and straightens up to speak"

Z0, LEN, N = 80.0, 84.0, 6                        # foot of the column, its length, number of discs
INK, SLATE, CREAM, SERVO = "#232a31", "#3d4a54", "#f8f2e4", "#2f3b52"
TEAL = (0.03, 0.42, 0.42)
PALE = (0.72, 0.90, 0.80)


def mix(u):
    return tuple(a + (b - a) * u for a, b in zip(TEAL, PALE))


def soft_disc(d, h, e=3.0):
    """A disc with a rounded edge, bottom on z = 0."""
    pts = [(0.01, 0), (d / 2 - e, 0)] + [(d / 2 - e + e * math.sin(t), h / 2 - (h / 2) * math.cos(t)) for t in [math.pi * k / 10 for k in range(1, 10)]] + [(d / 2 - e, h), (0.01, h)]
    return kit.CrossSection([pts]).revolve(64)


def soft(outline, z0, z1, e=2.0):
    mid = outline.extrude(z1 - z0 - 2 * e).translate([0, 0, z0 + e])
    return mid + union([outline.offset(-e * k).extrude(z1 - z0 - 2 * e * (1 - k)).translate([0, 0, z0 + e * (1 - k)]) for k in (0.35, 0.7, 1.0)])


def pose(lean=-5.0, side=0.0, twist=0.0, run=0.0, gaze=(0.0, 0.1), blink=0.0, **_):
    """lean: the column bent forward (degrees at its top). side: bent to its left. twist: everything above the tracks turned to its left."""
    p = sketch.Pose()
    # tracks: slim belts with raised ends, so a pencil or the foot of a ramp meets a slope and not a wall
    wheels = [(-66, 28, 15), (66, 28, 15), (-52, 14, 9.5), (52, 14, 9.5)]
    for s in (-1, 1):
        y0, y1 = sorted((s * 50, s * 70))
        p.add("track", sketch.belt(wheels, 3.0, y0, y1), INK, grams=28)
        lug = box(-1.6, 1.6, y0 + 1, y1 - 1, 0, 1.7)
        p.add("track lugs", union([lug.translate([k * 10 + run % 10 - 5, 0, 0]) for k in range(-4, 6)]), INK, grams=2)
        for x, z, r in wheels:
            w = cyl_y(x, z, y0 + 1, y1 - 1, 2 * r, 40)
            for t in (0, 2.09, 4.19):
                w = w - cyl_y(x + 0.58 * r * math.cos(t + run / r), z - 0.58 * r * math.sin(t + run / r), y0, y1, 0.42 * r, 16)
            p.add("track wheel", w, SLATE, grams=8 if r > 12 else 4)
        ya, yb = sorted((s * 33.5, s * 49))
        frame = lambda g, a, b: kit.Manifold.batch_hull([cyl_y(x, 28, a, b, 27 - g, 40) for x in (-66, 66)] + [cyl_y(x, 16, a, b, 12 - g, 24) for x in (-50, 50)])
        p.add("track frame", frame(0, ya, yb) - frame(4, *sorted((s * 35.5, s * 47.5))), mix(0.0))
        p.add("track rail", frame(9, *sorted((s * 49, s * 67))) - union([cyl_y(x, 28, -80, 80, 34) for x in (-66, 66)]) - union([cyl_y(x, 14, -80, 80, 21) for x in (-52, 52)]), SLATE)
        for x in (-1, 1):
            sv = sketch.servo().rotate([0, 90, 0]).rotate([0, 0, 90]).rotate([0, 90, 0]).translate([x * (66 - 5.6), 46.5, 28])
            p.add("drive servo", sv if s > 0 else sv.mirror([0, 1, 0]), SERVO, grams=10)
        p.touch((-55, s * 69), (55, s * 69))

    # the stack: battery, board, then the turning disc with three servos
    hollow = lambda d, h, wall=2.0: soft_disc(d, h, 5) - cyl_z(0, 0, wall, h - wall, d - 10, 56)
    p.add("battery disc", hollow(98, 20.5).translate([0, 0, 9]), mix(0.0))
    p.add("battery", kit.battery_4aa().translate([0, 0, 11.2]), "#8a2f2f", grams=105)
    p.add("board disc", hollow(94, 17.5).translate([0, 0, 30.5]), mix(0.08))
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([0, 0, 33]), "#1f6b45", grams=45)
    tw = lambda m: m.rotate([0, 0, twist])
    p.add("turning disc", tw(hollow(80, 30).translate([0, 0, 49.5])), mix(0.17))
    p.add("turn servo", tw(sketch.servo().rotate([180, 0, 0]).translate([-5.6, 0, 65.5])), SERVO, grams=12)
    for s in (-1, 1):
        p.add("cord servo", tw(sketch.servo().rotate([0, 90, 0]).translate([-4, s * 14, 64.5])), SERVO, grams=12)

    # the column: an even bend, as four cords round a soft core give it
    bend = math.radians(math.hypot(lean, side))
    way = math.degrees(math.atan2(side, lean))

    def along(s, m):
        t = max(bend, 1e-4) * s / LEN
        rho = LEN / max(bend, 1e-4)
        return tw(m.rotate([0, 0, -way]).rotate([0, math.degrees(t), 0]).translate([rho * (1 - math.cos(t)), 0, rho * math.sin(t)]).rotate([0, 0, way]).translate([0, 0, Z0]))
    size = lambda u: 64 - 28 * u
    step = LEN / N
    for k in range(N):
        u = k / (N - 1)
        s0 = k * step + 5.5
        p.add("disc", along(s0 + 4.5, soft_disc(size(u), 9, 4).translate([0, 0, -4.5])), mix(0.28 + 0.72 * u))
    for k in range(4 * N):
        s0 = (k + 0.5) * LEN / (4 * N)
        p.add("soft core", along(s0, cyl_z(0, 0, -2.2, 2.2, 15, 24)), INK)
        r = size(s0 / LEN) / 2 - 6.0
        p.add("cords", along(s0, union([cyl_z(r * math.cos(a), r * math.sin(a), -2.1, 2.1, 1.8, 8) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)])), "#e9e4d6", grams=0.1)

    # phone holder on the last disc. The phone drops in from above; the slot in its floor leaves the port open
    BACK, LOW, REST = 24.0, -42.0, -9.0
    up = lambda m: along(LEN, m.translate([-BACK, 0, 0]).rotate([0, REST, 0]).translate([BACK, 0, 0]))
    w, t = 78.0, 8.75
    y = w / 2
    holder = soft(kit.rounded_rect(70, 84, 14), 0, 3, 0.8).rotate([90, 0, 90]).translate([BACK - 3.2, 0, LOW + 40])
    for s in (-1, 1):
        cheek = box(BACK - 3.2, BACK + t + 2.6, y + 0.3, y + 3.0, LOW - 3, LOW + 46) + box(BACK + t + 0.4, BACK + t + 2.6, y - 1.6, y + 3.0, LOW - 3, LOW + 46)
        floor = box(BACK - 3.2, BACK + t + 2.6, 15, y + 3.0, LOW - 3, LOW - 0.3)
        one = cheek + floor
        holder = holder + (one if s > 0 else one.mirror([0, 1, 0]))
    p.add("holder", up(holder), CREAM)
    arm = kit.Manifold.batch_hull([cyl_z(0, 0, 0.5, 5, 30, 40), box(BACK - 5, BACK - 3, -15, 15, 2, 18)])
    p.add("holder arm", along(LEN, arm), CREAM)
    p.phone(lambda m: up(m.translate([BACK, 0, LOW])), gaze=gaze, blink=blink)
    return p


SHOTS = [("Listening: leaning in", dict(lean=17, side=15, twist=-6, gaze=(0.0, 0.2))),
         ("About to speak: drawn up", dict(lean=-9, side=0, twist=-26, gaze=(0, 0.2))),
         ("Taken aback", dict(lean=-28, side=-8, twist=-30, gaze=(0, -0.3))),
         ("Peering round a corner", dict(lean=4, side=-32, twist=-20, gaze=(-0.5, 0)))]
CLIP = [(0.0, dict(lean=6, side=0, twist=30, gaze=(0, -0.3))), (0.6, dict(lean=8, side=0, twist=30, gaze=(0, -0.3))),           # busy with something else
        (0.8, dict(lean=2, side=0, twist=30, gaze=(-1, 0))), (1.2, dict(lean=-6, side=-6, twist=26, gaze=(-1, 0.2))),            # a voice: eyes first
        (1.8, dict(lean=-4, side=6, twist=-34, gaze=(-0.2, 0.2))), (2.2, dict(lean=-4, side=0, twist=-32, gaze=(0, 0.2))),       # then the body
        (3.1, dict(lean=-4, side=0, twist=0, yaw=-32, gaze=(0, 0.2))),                                                              # then the feet catch up
        (3.7, dict(lean=20, side=14, yaw=-32, gaze=(0, 0.3))), (4.5, dict(lean=21, side=15, yaw=-32, gaze=(0, 0.3))),              # leans in, holds
        (4.6, dict(lean=21, side=15, yaw=-32, gaze=(0, 0.3), blink=1.0)), (4.75, dict(lean=20, side=14, yaw=-32, gaze=(0, 0.3))),
        (5.2, dict(lean=-10, side=0, yaw=-32, gaze=(0, 0.2))), (6.0, dict(lean=-6, side=0, yaw=-32, gaze=(0, 0.2)))]               # draws itself up to answer
VIEW = (-62, 12)
CLIP_VIEW = (-54, 13)
