"""Yonder: a clock hand that grows. The eye rides on the end of a steel measuring tape.

Between the front and rear wheels sits a round case. Two joints, both with their motors in the body:
    hand  where the tape points: 0 up, 90 to the robot's right (close to the floor), -90 to its left (along the top)
    ext   how far the tape is out, in mm: 0 (stowed) to 515 (eye 600 mm above the floor)
The eye always looks forward, whatever the hand does; it needs no motor of its own, and the app turns the picture upright.
The tape's 25 mm width points forward and back, so it is very stiff when the robot brakes or speeds up."""
import math
import numpy as np
import kit
import sketch
from kit import box, cyl_x, cyl_y, cyl_z, union, CrossSection, Manifold

TEAM, NAME, TAGLINE = "Team A", "Yonder", "Its eye rides on a measuring tape: up over the chair, out round the door, along the floor, or gone"
ROLE = "both"

BODY, LID, CASE, TAPE, INK, STEEL, MOTOR, RIM = "#176b63", "#1f8277", "#26302f", "#f3c22e", "#1c1f20", "#a7adb3", "#8d8f86", "#12504b"

WR, WX, WY, WW, FACE = 36.0, 56.0, 45.5, 12.0, 38.0       # wheel radius, axles at +-WX, middle and width of the tread, outer face of the side walls
BOT, TOP = 12.0, 66.0                                    # belly and lid
AZ, OFF = 43.0, 18.0                                     # height of the hand's axis; the tape leaves this far beside it
S0, SC = 31.0, 42.6                                      # eye stowed: where its case begins and where its lens is, along the hand
STORED = 650.0                                           # tape in all, mm
MAX = 515.0
FRONT_SLOT, REAR_SLOT = 17.0, -21.0                      # the case turns between these two walls


def both(m):
    return m + m.mirror([0, 1, 0])


def gear(r, w, teeth):
    """Plain picture of a gear lying on z = 0; r is the pitch radius."""
    pts, m = [], r / teeth
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        for da, q in ((-0.25, r - m), (-0.13, r + m), (0.13, r + m), (0.25, r - m)):
            t = a + da * 2 * math.pi / teeth
            pts.append((q * math.cos(t), q * math.sin(t)))
    return CrossSection([pts]).extrude(w)


def gear_x(r, y, z, x0, x1, teeth):
    return gear(r, x1 - x0, teeth).rotate([0, 90, 0]).translate([x0, y, z])


def n20_x(y, z, x_front, shaft=9.0):
    """N20 with encoder lying along the robot, shaft toward +x, gearbox against x_front."""
    return box(x_front - 34, x_front, y - 6, y + 6, z - 5, z + 5) + cyl_x(y, z, x_front, x_front + shaft, 3, 16)


def holder_3aa():
    """A flat 3 x AA holder with cells: 48 x 58 x 16 mm, about 82 g."""
    return box(-24, 24, -29, 29, 0, 16)


# ---- fixed solids, built once ----------------------------------------------------------------------
def _shell(e):
    rows = [(BOT + e, 5), (BOT + 5 + e, 0), (TOP - 5 - e, 0), (TOP - e, 3)]
    return Manifold.batch_hull([kit.slab(181 - 2 * i - 2 * e, 2 * (FACE - i - e), 11, z, z + 0.02) for z, i in rows])


def _build():
    bought, printed = [], []
    hull = _shell(0)
    slot = box(REAR_SLOT, FRONT_SLOT, -60, 60, 15.5, 90) + both(box(REAR_SLOT, FRONT_SLOT, 24, 60, 0, 90))
    inside = _shell(2.4)
    cav = (inside ^ box(FRONT_SLOT + 3, 100, -60, 60, 0, 90)) + (inside ^ box(-100, REAR_SLOT - 3, -60, 60, 0, 90))
    shell = hull - slot - cav
    # bosses for the two bearings of the case
    shell = shell + cyl_x(0, AZ, FRONT_SLOT, FRONT_SLOT + 5.5, 29, 48) + cyl_x(0, AZ, REAR_SLOT - 5.5, REAR_SLOT, 29, 48)
    for x0, x1 in ((FRONT_SLOT, FRONT_SLOT + 5), (REAR_SLOT - 5, REAR_SLOT)):
        ring = cyl_x(0, AZ, x0, x1, 24, 48)
        shell = shell - ring
        bought.append(("bearing", ring - cyl_x(0, AZ, x0 - 1, x1 + 1, 15, 48), STEEL, 6))
    shell = shell - cyl_x(0, AZ, REAR_SLOT - 6, FRONT_SLOT + 6, 17, 48)

    for x in (WX, -WX):
        for sy in (1, -1):
            m, _e = kit.n20(x, WR, sy, sy * FACE)
            shell = shell - m - cyl_y(x, WR, *sorted((sy * 30, sy * 45)), 4.4, 20)
            bought.append(("drive motor", m, MOTOR, 18 if x > 0 else 11))      # encoders on the front pair only; drawn at the longer size
    # motors of the hand and of the tape, above the rear drive motors
    hm, rm = n20_x(26.0, 50.0, REAR_SLOT - 3, 6.4), n20_x(-15.5, 50.0, -31.0, 4.5)
    shell = shell - cyl_x(26, 50, -25, -20, 5, 20)
    bought += [("hand motor", hm, MOTOR, 18), ("tape motor", rm, MOTOR, 18)]
    pinion = gear_x(5.0, 26, 50, -20.4, -17.8, 11) - cyl_x(26, 50, -30, -10, 3.05, 16)
    g1 = gear_x(10.0, -15.5, 50, -30.6, -27.0, 22) - cyl_x(-15.5, 50, -40, -10, 3.05, 16)
    g2 = gear_x(7.0, 0, AZ, -30.6, -27.0, 15) - cyl_x(0, AZ, -40, -10, 3.05, 16)
    printed += [("hand pinion", pinion, STEEL), ("tape gears", g1 + g2, STEEL)]
    bought.append(("tape shaft", cyl_x(0, AZ, -31, -13.4, 3, 16), STEEL, 1))

    bought.append(("battery", holder_3aa().translate([47.0, 0, 14.6]), "#8a2f2f", 82))
    bought.append(("battery", holder_3aa().translate([-51.0, 0, 14.6]), "#8a2f2f", 82))
    bought.append(("board", kit.board_pico().translate([55.3, 0, 43.6]), "#1f6b45", 45))
    for y in (-24, 0, 24):
        bought.append(("motor driver", kit.motor_driver().rotate([0, 0, 90]).rotate([0, 90, 0]).translate([-83, y, 27]), "#7a2f7a", 2))
    bought.append(("speaker", box(-86, -66, -15, 15, 56, 63), INK, 7))
    bought.append(("amplifier", box(-86, -67, 8, 26, 45, 49), "#2f6fb0", 2))
    bought.append(("motion sensor", box(72, 86, -33, -17, 38, 41), "#2f6fb0", 2))
    bought.append(("wires and screws", box(73, 86, -25, 25, 17, 29), "#444444", 32))
    for sx in (1, -1):                                   # distance sensor behind a window, tilted 14 degrees down
        s = box(-1.2, 1.2, -9, 9, -6.5, 6.5).rotate([0, 14 * sx, 0]).translate([sx * 87.0, 0, 53.5])
        bought.append(("distance sensor", s, "#2f6fb0", 1.5))
        shell = shell - s - cyl_x(0, 53.0, *sorted((sx * 84, sx * 95)), 9, 28)

    lid = shell ^ box(-100, 100, -60, 60, TOP - 2.4, 90)
    shell = shell ^ box(-100, 100, -60, 60, 0, TOP - 2.4)
    hatch = box(22.6, 71.4, -29.4, 29.4, BOT, BOT + 2.4) + box(-75.4, -26.6, -29.4, 29.4, BOT, BOT + 2.4)
    shell = shell - box(22.3, 71.7, -29.7, 29.7, 0, BOT + 3) - box(-75.7, -26.3, -29.7, 29.7, 0, BOT + 3)
    st, _n = kit.studs(7, 8, TOP, 52, 0)
    lid = lid + st - union([cyl_z(-76 + 4 * i, 4 * j, 60, 70, 1.8, 12) for i in range(-2, 3) for j in range(-3, 4)])
    pad = kit.rounded_rect(64, 17, 5).extrude(4.6).rotate([90, 0, 90]).translate([90.2, 0, 36.5])
    pads = pad + pad.mirror([1, 0, 0])
    printed += [("body", shell, BODY), ("lids", lid, LID), ("battery hatches", hatch ^ hull, LID), ("bumpers", pads - hull, INK)]
    return bought, printed


def _wheel():
    dish = lambda y0, y1: cyl_y(0, 0, y0, y1, 58, 72) - cyl_y(0, 0, y0 - 1, y1 + 1, 17, 40)
    rim = sketch.wheel(33, WW) - dish(-7, -1.5) - dish(1.2, 7)            # closed disc: no spokes for a finger to go through
    rim = rim + union([box(8, 29.5, -5.2, 5.2, -1.6, 1.6).rotate([0, k, 0]) for k in range(0, 360, 72)]) - cyl_y(0, 0, -20, 20, 3.05, 16)
    tyre = sketch.wheel(WR, WW) - sketch.wheel(33, WW + 1) - union([box(WR - 1.3, WR + 1, -7, 7, -1.1, 1.1).rotate([0, k, 0]) for k in range(0, 360, 12)])
    return rim, tyre


# The hand, drawn pointing up: x forward, y = -off, z = s along the tape; its axis is the x axis.
def _hand():
    off = lambda o0, o1: (-o1, -o0)
    outer = cyl_x(0, 0, -17, 15, 48, 72) + kit.rounded_rect(21.4, 32, 3).extrude(30.0).rotate([0, 0, 90]).translate([-1, -(4 + 21.4 / 2), 0])
    room = cyl_x(0, 0, -13.2, 13.2, 40, 64) + box(-13.2, 13.2, *off(16.8, 19.2), 0, 40)
    roll = (20.0, OFF - 0.4 - 5.5)                       # driven rubber roller: along the tape, and off the axis
    room = room + cyl_x(-roll[1], roll[0], -13.2, 13.2, 12, 32) + cyl_x(0, 0, -16, -13.2, 34, 48) + cyl_x(-roll[1], roll[0], -16, -13, 19, 32)
    room = room + union([cyl_x(-(OFF + 0.4 + 3), roll[0], x - 1.8, x + 1.8, 6.4, 20) for x in (-8, 8)])
    case = outer + cyl_x(0, 0, -26, -17, 15, 40) + cyl_x(0, 0, 15, 22, 15, 40) - room - cyl_x(0, 0, -27, -15, 3.6, 20) - cyl_x(0, 0, 12, 23, 5, 20)
    ring = gear_x(22.0, 0, 0, -20.4, -17, 48) - cyl_x(0, 0, -21, -16.9, 15, 40) - union([cyl_x(0, 14.5, -21, -16.9, 7, 20).rotate([k, 0, 0]) for k in range(0, 360, 45)])
    gears = gear_x(14.8, 0, 0, -15.8, -13.4, 30) - cyl_x(0, 0, -20, -10, 3.05, 16) + gear_x(8.2, -roll[1], roll[0], -15.8, -13.4, 17)
    hub = cyl_x(0, 0, -12.6, 12.6, 31, 48) - cyl_x(0, 0, -13, -3, 28.2, 48) - cyl_x(0, 0, -4, 13, 12.6, 32) - (cyl_x(0, 0, 0, 13, 28.2, 48) - cyl_x(0, 0, -1, 14, 15.4, 32))
    printed = [("hand case", case, CASE), ("hand gear", ring, TAPE), ("reel and its gears", hub + gears, STEEL)]
    bought = [("slip ring", cyl_x(0, 0, -2.5, 11.8, 12.4, 32), "#2f6fb0", 6), ("reel spring", cyl_x(0, 0, -12.6, -3.6, 27, 40) - cyl_x(0, 0, -13, -3, 12, 32), STEEL, 5),
              ("tape roller", cyl_x(-roll[1], roll[0], -10.5, 10.5, 11, 32), INK, 3),
              ("tape rollers", union([cyl_x(-(OFF + 0.4 + 3), roll[0], x - 1.5, x + 1.5, 6, 20) for x in (-8, 8)]), STEEL, 2)]
    # the eye: board standing across the tape, lens forward, in a soft case with a hood that stops the lens from glinting
    cam = kit.camera_board().rotate([90, 0, 0]).translate([11.0, -OFF, SC])
    rr = lambda e, x0, x1, r: kit.rounded_rect(23.8 + e, 21.2 + e, r).extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, -OFF, SC - 0.2])
    eye = rr(0, -5.6, 9.6, 5) + cyl_x(-OFF, SC, 9.6, 12.6, 14, 40) + box(-12, 12, -OFF - 4, -OFF + 5, S0, S0 + 2.4)
    led = cyl_x(-OFF + 8.2, SC + 7.2, 8.6, 10.0, 3.0, 16)
    eye = eye - (box(-4.2, 8.2, -OFF - 10.6, -OFF + 10.6, SC - 8.9, SC + 8.9) + cyl_x(-OFF, SC, 5, 11.02, 8.4, 32) + cyl_x(-OFF, SC, 11.0, 13, 11, 32)) - led
    return printed, bought, [("eye case", eye, CASE)], [("camera", cam, "#0b0c10", 8), ("lamp", led, "#f4f1e4", 0.5)]


BOUGHT, PRINTED = _build()
RIMS, TYRE = _wheel()
H_PRINTED, H_BOUGHT, E_PRINTED, E_BOUGHT = _hand()


def blade(ext):
    """The tape outside the reel: flat between the rollers, curved across its width once it is out (hollow side toward the axis)."""
    R, half, n = 17.0, 25.0 / 2 / 17.0, 12
    a = [(-half + 2 * half * i / n) for i in range(n + 1)]
    arc = [(R * math.sin(t), -OFF + R * (1 - math.cos(t))) for t in a] + [((R - .5) * math.sin(t), -OFF + R - (R - .5) * math.cos(t)) for t in reversed(a)]
    out = CrossSection([arc]).extrude(ext + S0 - 30.0).translate([0, 0, 30.0])
    return out + box(-12.5, 12.5, -OFF - .25, -OFF + .25, 0, 29.6)


def pose(hand=0.0, ext=45.0, go=0.0, stage=0, **_):
    """go: how far the robot has driven inside the scene, mm."""
    p, spin = sketch.Pose(), math.degrees(go / WR)
    for n, s, c, g in BOUGHT:
        p.add(n, s, c, grams=g)
    for n, s, c in PRINTED:
        p.add(n, s, c)
    for x in (WX, -WX):
        for sy in (1, -1):
            at = lambda m: m.rotate([0, spin, 0]).translate([x, sy * WY, WR])
            p.add("rim", at(RIMS), RIM)
            p.add("tyre", at(TYRE), INK, grams=9)
            p.touch((x, sy * WY))
    turn = lambda m: m.rotate([hand, 0, 0]).translate([0, 0, AZ])
    for n, s, c, g in H_BOUGHT:
        p.add(n, turn(s), c, grams=g)
    for n, s, c in H_PRINTED:
        p.add(n, turn(s), c)
    left = STORED - ext - S0
    r1 = math.sqrt(15.55 ** 2 + left * 0.27 / math.pi)
    p.add("tape on the reel", turn(cyl_x(0, 0, -12.5, 12.5, 2 * r1, 64) - cyl_x(0, 0, -13, 13, 31.1, 64)), TAPE, grams=0.033 * left)
    p.add("tape", turn(blade(ext)), TAPE, grams=0.033 * (ext + S0))
    out = lambda m: turn(m.translate([0, 0, ext]))
    for n, s, c, g in E_BOUGHT:
        p.add(n, out(s), c, grams=g)
    for n, s, c in E_PRINTED:
        p.add(n, out(s), c)
    if go:
        for q in p.parts:
            q["solid"] = q["solid"].translate([go, 0, 0])
        p.contacts = [(x + go, y) for x, y in p.contacts]
    if stage > 0.5:
        for m, col in scenery():
            p.add("scenery", m, col, grams=0)
    return p


def EXTRA_EYES(hand=0.0, ext=45.0, **_):
    r, s = math.radians(hand), SC + ext
    y, z = -OFF * math.cos(r) - s * math.sin(r), -OFF * math.sin(r) + s * math.cos(r)
    return {"cam": ((12.8, y, z + AZ), (1, 0, 0), 30.0)}


DRIVE = dict(motors=4, stall=1.4, rpm=400, radius=WR, gear=1.0, load_share=1.0)      # N20 75:1 held at 6 V from six cells (7.2 V)
STOW, FLOOR = dict(hand=90, ext=0), dict(hand=92.5, ext=170)
POSES = dict(travel=dict(hand=0, ext=45), hide=STOW, low_look=FLOOR, peek=FLOOR, high_look=dict(hand=0, ext=MAX), push=dict(hand=0, ext=45))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")


def scenery():
    """For the clip only: a 400 mm storage stool with a small robot hiding on top of it."""
    seat = [(kit.slab(200, 330, 26, 345, 400, 240, -15), "#c98f6b"), (kit.slab(188, 318, 12, 50, 345, 240, -15), "#b77f5d"),
            (union([cyl_z(x, y, 0, 51, 24) for x in (165, 315) for y in (-150, 120)]), "#6b4a33")]
    bot = [(kit.slab(84, 62, 12, 409, 442, 245, 0), "#5b86c4"), (union([cyl_y(245 + i * 26, 413, -36, 36, 26, 32) for i in (-1, 1)]), "#33363d")]
    return seat + bot


SHOTS = [("Driving: eye up, looking ahead", dict(hand=0, ext=60)),
         ("Three o'clock: eye out along the floor", dict(hand=92.5, ext=170)),
         ("Stowed: 72 mm high, eye at its side", STOW),
         ("Twelve o'clock: eye 600 mm up", dict(hand=0, ext=MAX)),
         ("Nine o'clock: over a low edge", dict(hand=-90, ext=110))]
VIEW = (-38, 17)
CLIP_VIEW = (-112, 9)
_k = lambda t, x, hand, ext: (t, dict(go=x, hand=hand, ext=ext, stage=1))
CLIP = [_k(0.0, -400, 0, 45), _k(0.86, 0, 0, 45), _k(1.0, 0, 0, 45), _k(1.15, 0, 0, 0), _k(1.7, 0, 92.5, 0),     # dash in (peak 0.7 m/s, 0.33 g), hand to three
        _k(2.2, 0, 92.5, 170), _k(3.2, 0, 92.5, 170), _k(3.52, 0, 92.5, 0),                                     # eye out along the floor, look, duck
        _k(3.65, 0, 92.5, 0), _k(4.2, 0, 0, 0), _k(5.5, 0, 0, 470), _k(7.2, 0, 0, 470)]                          # hand to twelve, eye up: there you are
