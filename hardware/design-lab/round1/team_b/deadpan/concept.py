"""Deadpan: one upright slab with a belt round each edge. Its back is a foot, hinged on the axle of the lower belt wheels."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_y

TEAM, NAME = "Team B", "Deadpan"
TAGLINE = "A solemn slab that glides upright. When something is in the way it falls flat on its back, drives over it, and gets up again"

BONE, SLATE, ORANGE, BLUE, GREEN, RED = "#ebe5d8", "#2b2f36", "#f2541b", "#3b5bdb", "#1f6f4a", "#8a2b2b"
R, H = 32.0, 212.0                 # outside radius of the belt loop, height standing
A0, A1 = R, H - R                  # heights of the two belt axles
W0, W1 = 50.0, 71.0                # each belt runs from W0 to W1 out from the middle
PHONE_Z = 26.0


def stadium(r, y0, y1):
    p = [(r * math.cos(a), A0 + r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 37)]
    p += [(r * math.cos(a), A1 + r * math.sin(a)) for a in np.linspace(0, math.pi, 37)]
    return kit.extrude_xz([p], y0, y1)


def track(sy, run):
    """Belt with cross bars. run: mm the belt has moved round its loop."""
    y0, y1 = sorted((sy * W0, sy * W1))
    core = sketch.belt([(0, A0, R - 5), (0, A1, R - 5)], 3.4, y0, y1)
    side, arc = A1 - A0, math.pi * (R - 2)
    total = 2 * (side + arc)
    n = 56
    bars = []
    bar = box(R - 2.2, R, y0, y1, -2.0, 2.0)
    for i in range(n):
        s = (i * total / n + run) % total
        if s < side:
            bars.append(bar.translate([0, 0, A0 + s]))
        elif s < side + arc:
            bars.append(bar.rotate([0, -math.degrees((s - side) / (R - 2)), 0]).translate([0, 0, A1]))
        elif s < 2 * side + arc:
            bars.append(bar.rotate([0, 180, 0]).translate([0, 0, A1 - (s - side - arc)]))
        else:
            bars.append(bar.rotate([0, 180 - math.degrees((s - 2 * side - arc) / (R - 2)), 0]).translate([0, 0, A0]))
    return core + kit.union(bars)


def rollers(sy):
    """Belt wheels, and the plain cover that closes the loop so no finger can get in."""
    y0, y1 = sorted((sy * (W0 + 1), sy * (W1 - 4)))
    out = []
    for z in (A0, A1):
        out.append(cyl_y(0, z, y0, y1, 2 * (R - 5.2), 64) - cyl_y(0, z, y0 - 1, y1 + 1, 2 * (R - 7.5), 64) + cyl_y(0, z, y0, y1, 11, 40))
        out.append(box(-(R - 7), R - 7, y0 + 5, y1 - 5, -1.5, 1.5).translate([0, 0, z]) + box(-1.5, 1.5, y0 + 5, y1 - 5, -(R - 7), R - 7).translate([0, 0, z]))
    c0, c1 = sorted((sy * (W1 - 3), sy * (W1 - 0.8)))
    e0, e1 = sorted((sy * (W1 - 2), sy * W1))
    cover = stadium(R - 5.4, c0, c1) + stadium(R - 6.4, e0, e1)
    return kit.union(out) + cover


def body():
    b = stadium(R - 2.5, -48.5, 48.5)
    b -= box(-2, 40, -40, 40, PHONE_Z, H + 5).translate([20, 0, 0])               # where the iPhone lies (spacer behind it)
    b += (box(27.4, 29.4, 36.6, 40, PHONE_Z + 14, 150) + box(27.4, 29.4, -40, -36.6, PHONE_Z + 14, 150)) - box(0, 60, -20, 20, 0, 300)
    b -= box(-40, 7, -44.5, 44.5, 8, 146)                                          # hollow back, closed by the foot
    b -= box(-40, 17, -44.5, 44.5, -5, 9)                                          # lets the toe pass
    b -= box(-40, 40, -40, 40, 149, 188)                                           # window for the rear cameras
    b -= box(-40, 15, -34, 34, 193, 203)                                           # hollow under the stud ledge
    b -= box(-40, 15.5, -48.6, 48.6, 206, 240)
    b -= box(5, 40, -10, 10, 15, PHONE_Z + 1)                                      # charging plug
    return b


def foot(open_):
    """Drawn flat on the floor, as when standing; turned about the lower axle by open_ (90 = square to the slab)."""
    plate = kit.rounded_rect(128, 82, 9).extrude(4.0).translate([-48, 0, 0.8])
    plate -= box(9, 30, -50, 50, -1, 2.2).rotate([0, -8, 0])
    plate -= kit.union([kit.cyl_z(x, y, -1, 9, 11) for x in (-96, -78) for y in (-22, 0, 22)])     # finger holes, lighter
    arms = [kit.extrude_xz([[(-34, 1), (8, 1), (8, 34), (0, 40), (-8, 34)]], *sorted((s * 38, s * 41))) + cyl_y(0, A0, *sorted((s * 38, s * 41)), 13, 48) for s in (-1, 1)]
    hole = cyl_y(0, A0, -60, 60, 8)
    return (plate + kit.union(arms) - hole).translate([0, 0, -A0]).rotate([0, 90 - open_, 0]).translate([0, 0, A0])


def pose(lean=12.0, gaze=(0.0, 0.0), blink=0.0, run=0.0, **_):
    """lean: 0 upright, 90 flat on its back. The foot always stays on the floor, so it needs only this one number."""
    p = sketch.Pose()

    def tilt(m):
        return m.translate([0, 0, -A0]).rotate([0, -lean, 0]).translate([0, 0, A0])
    p.add("slab", tilt(body()), BONE)
    ledge, _n = kit.studs(3, 11, 206, cx=-7)
    p.add("stud ledge", tilt(ledge), BONE)
    for s in (-1, 1):
        p.add("belt", tilt(track(s, run)), SLATE, grams=26)
        p.add("belt wheels", tilt(rollers(s)), BONE)
        p.add("drive servo", tilt(sketch.servo().rotate([0, 90, 0]).rotate([0, 0, 90 * s]).rotate([0, 0, 0]).translate([0, s * 27, A0 + 5.6])), BLUE, grams=10)
        p.add("foot servo", tilt(sketch.servo().rotate([90 * -s, 0, 0]).translate([-8, s * 19, 57.5])), BLUE, grams=10)
    p.add("battery", tilt(kit.battery_4aa().rotate([0, 90, 0]).translate([-10, 0, 95])), RED, grams=105)
    p.add("board", tilt(kit.board_pico().rotate([0, -90, 0]).translate([-11.5, 0, 99])), GREEN, grams=45)
    # the foot in the slab's own axes is folded when lying, square when standing: on the floor in both
    p.add("foot", foot(90.0), ORANGE)
    p.phone(lambda m: tilt(m.translate([18.0, 0, PHONE_Z + 0.3])), gaze=gaze, blink=blink)
    if lean < 80:
        p.touch((0, W1), (0, -W1), (-108, 38), (-108, -38), (12, 38), (12, -38))
    else:
        p.touch((0, W1), (0, -W1), (-(A1 - A0), W1), (-(A1 - A0), -W1))
    return p


PENCIL = kit.Manifold.cylinder(175, 4, 4, 6).rotate([90, 0, 0]).translate([150, 87, 3.5])
SCENE = [(PENCIL, "#e0a81c")]

SHOTS = [("Standing", dict(x=60, gaze=(0.0, 0.1))),
         ("Flat on its back: low, long, and over the pencil", dict(lean=90, x=172, z=7.5, pitch=-2.4, gaze=(0, 0.2))),
         ("Reclining, to talk to someone standing", dict(lean=48, x=60, gaze=(-0.5, 0.4))),
         ("Bolt upright, looking at the problem", dict(lean=0, x=80, gaze=(0, -1)))]
CLIP = [(0.0, dict(x=-40, run=0)), (1.0, dict(x=80, run=-120)), (1.25, dict(x=80, run=-120, lean=1, gaze=(0, -1.0))),
        (1.8, dict(x=80, run=-120, lean=1, gaze=(0, -1.0))), (2.0, dict(x=80, run=-120, lean=6, gaze=(-0.6, 0.3))),
        (2.45, dict(x=80, run=-120, lean=7, gaze=(-0.6, 0.3))), (3.0, dict(x=80, run=-120, lean=90, gaze=(0, 0))),
        (3.1, dict(x=80, run=-120, lean=87, gaze=(0, 0), blink=1.0)), (3.25, dict(x=80, run=-120, lean=90)),
        (3.4, dict(x=118, run=-158, lean=90)), (3.55, dict(x=140, run=-180, lean=90, z=7.5, pitch=-2.4)),
        (4.0, dict(x=235, run=-275, lean=90, z=7.5, pitch=-2.4)), (4.1, dict(x=252, run=-292, lean=90, z=0, pitch=2.4)),
        (4.5, dict(x=330, run=-370, lean=90, z=0, pitch=1.5)), (4.6, dict(x=340, run=-380, lean=90)),
        (5.4, dict(x=340, run=-380, lean=12)), (5.7, dict(x=340, run=-380, lean=12, gaze=(-0.8, 0.2))),
        (5.8, dict(x=340, run=-380, lean=12, gaze=(-0.8, 0.2), blink=1.0)), (5.95, dict(x=340, run=-380, lean=12, gaze=(-0.8, 0.2)))]
VIEW = (-42, 15)
