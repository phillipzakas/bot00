"""Upstart: a 48 mm high tile that dashes under things, then sits up on its own tail and looks over them.

There is no mast to carry: the body is the mast. Three small servos:
  stand: a steel foot lies flush in the belly, hinged on the rear axle. It pushes down and the body rises to 65 degrees.
  neck:  a short arm lies across the nose with the lens at its far end. It turns about an axis square to the tile. Lying down,
         it swings the lens out past the nose and round to the right, for peeking. Sitting up, the same move raises the eye and nods.
         Only the lens rides on it; its board stays in the nose, never more than 78 mm away, so the fixed 100 mm cable reaches.
  tilt:  the panel over the battery, hinged at the middle of the body. An iPhone can ride on it, lying across, and tilt up to face forward.
         Two jaws fold flush when there is no phone. With a phone aboard the body never sits up.

x forward (nose), y left, z up. RA, FA: rear and front axle. Axle height = wheel radius R."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_x, cyl_y, cyl_z

TEAM, NAME = "Team B", "Upstart"
TAGLINE = "Dashes under a 53 mm gap, lies still, then sits up on its own tail to look you over"

# the only bright part is the belly: out of sight until it sits up
GREEN, DARK, AMBER, RUBBER, STEEL = "#1f6652", "#18463a", "#ffcf3f", "#1b1f1e", "#b4b9bd"
SERVO_C, PCB, CELL, GOLD, MOTOR, CHIP = "#3f6fd8", "#2f8f5b", "#7d2f2f", "#c9a227", "#9a9ea3", "#33414e"
R = 24.0                       # wheel radius
RA, FA = -73.0, 82.0           # axles
W, WN = 45.2, 33.9             # half width: middle of the body, and between the wheels
FLOOR, DECK, TOP = 20.0, 44.4, 45.6         # underside of the belly; underside and top of the lid
PX, PY = FA + 13.7, -21.7      # neck pivot
CAMX, CAMY, CAMZ = FA + 36.0, 32.5, 36.0           # front of the lens, neck folded
UP = 65.0                      # sitting up: leans forward 25 degrees, so the weight is well inside wheels and toe
TILT = 70.0                    # phone panel fully up


def turnxz(v, deg):
    """Turn (x, z) nose down by deg, the way rotate([0, deg, 0]) does."""
    a = math.radians(deg)
    return np.array([v[0] * math.cos(a) + v[1] * math.sin(a), -v[0] * math.sin(a) + v[1] * math.cos(a)])


class Linkage:
    """Servo horn and link that turn a crank by `turn` degrees. In line (or nearly) at both ends, so they hold with the servo off."""

    def __init__(self, pivot, pin, turn, shaft, below, horn=None):
        self.pivot, self.pin, self.turn = np.array(pivot, float), np.array(pin, float), turn
        self.shaft, self.side = np.array(shaft, float), 1 if below else -1
        a, b = (np.linalg.norm(self.crank(t) - self.shaft) for t in (0, turn))
        self.horn = abs(a - b) / 2 * 1.004
        self.link = (a + b) / 2
        if horn:                   # a longer horn needs less servo travel; then only the far end is in line
            self.horn, self.link = horn, b - horn * 0.9985

    def crank(self, t):
        return self.pivot + turnxz(self.pin - self.pivot, t)

    def tip(self, t):
        v = self.crank(t) - self.shaft
        d = np.linalg.norm(v)
        g = math.acos(max(-1, min(1, (d * d + self.horn ** 2 - self.link ** 2) / (2 * d * self.horn)))) * self.side
        a = math.atan2(v[1], v[0]) + g
        return self.shaft + self.horn * np.array([math.cos(a), math.sin(a)]), math.degrees(a)


TOEX, FOOTZ = 127.0, R - 16.5    # toe of the foot ahead of the axle, underside of the foot below it
TOE = math.degrees(math.asin(R / math.hypot(TOEX, FOOTZ)) - math.atan2(FOOTZ, TOEX))      # about 8: the foot first drops this far, until its toe touches the floor; then the body rises
_c = math.radians(90 + (UP + TOE) / 2)
LIFT = Linkage((RA, R), (RA + 11.5 * math.cos(_c), R + 11.5 * math.sin(_c)), UP + TOE, (RA + 33.6, R + 7.7), True)
HPX, HPZ = 27.8, 46.3          # hinge of the phone panel: the middle of the body
PANEL = Linkage((HPX, HPZ), (14.6, 42.9), TILT, (4.4, 37.5), False, horn=8.6)


def foot_angle(stand):
    return stand + TOE * min(1.0, stand / 3.0)


def ring(x, z, y0, y1, ro, ri):
    return cyl_y(x, z, y0, y1, 2 * ro, 48) - cyl_y(x, z, y0 - 1, y1 + 1, 2 * ri, 48)


def both(f):
    return kit.union([f(1), f(-1)])


def yy(s, a, b):
    return sorted((s * a, s * b))


def bar(a, b, y0, y1, r):
    return kit.hull([(c[0] + r * math.cos(t), y, c[1] + r * math.sin(t)) for c in (a, b) for t in np.linspace(0, 6.283, 17)[:-1] for y in (y0, y1)])


def tyre(x, s):
    y0, y1 = yy(s, 35.2, 45)
    t = ring(x, R, y0, y1, R, 20.6)
    cut = kit.union([box(R - 1.2, R + 2, y0 - 1, y1 + 1, -0.9, 0.9).rotate([0, k * 12.0, 0]) for k in range(30)])
    return t - cut.translate([x, 0, R])


def hub(x, s):
    y0, y1 = yy(s, 35.2, 45)
    web = cyl_y(x, R, *yy(s, 40.5, 43), 40.0, 48) - cyl_y(x, R, *yy(s, 30, 50), 3.1)
    holes = kit.union([cyl_y(x + 13 * math.cos(a), R + 13 * math.sin(a), *yy(s, 30, 50), 9, 20) for a in np.linspace(0, 2 * math.pi, 7)[:-1]])
    return ring(x, R, y0, y1, 20.6, 19.0) + (web - holes)


def shell():
    """One tray: side walls, bulkheads, motor sockets, nose."""
    a, b = RA + 24.6, FA - 25.0
    g = both(lambda s: box(a, b, *yy(s, 43.9, W), FLOOR, DECK))
    g += both(lambda s: box(a, a + 1.2, *yy(s, 34.5, W), FLOOR, DECK) + box(b - 1.2, b, *yy(s, 32.7, W), FLOOR, DECK))
    g += both(lambda s: box(b - 1, FA + 26, *yy(s, 32.7, WN), FLOOR, 43.0))
    # rear yoke carries the two rear motors; the collars of the foot turn on the outside of their sockets
    g += both(lambda s: box(RA - 13, a + .1, *yy(s, 12.5, 14.4), FLOOR, DECK) + box(RA - 7.4, RA + 7.4, *yy(s, 12.5, 14.4), R - 8.6, FLOOR + 1))
    g += box(RA - 13.8, RA - 12.6, -14.4, 14.4, FLOOR - 1, DECK)
    g += both(lambda s: cyl_y(RA, R, *yy(s, 17.2 if s > 0 else 14.4, 38.4), 18, 48)) + box(RA - 7.3, RA + 7.3, 14.0, 17.4, R - 6.4, R + 4.9)
    g += box(RA - 22.0, -56.2, -33, 33, DECK, TOP) + box(RA - 22.0, RA - 20, -33, 33, 33, DECK + .1)     # tail deck and heel
    g += both(lambda s: box(RA - 22, -56.2, *yy(s, 31.8, 33), 38, DECK + .1))
    g += box(a - .1, a + 1.1, -14.4, 14.4, FLOOR, DECK)
    # front motor sockets
    g += both(lambda s: box(FA - 7.3, FA + 7.3, *yy(s, 10.8, 38.4), R - 6.3, R + 6.3))
    # nose: front wall, floor, servo pocket
    g += box(FA + 24.8, FA + 26, -WN, WN, FLOOR, 43.0) + box(FA + 6.2, FA + 25, -WN, WN, FLOOR - .5, FLOOR + .7)
    g += box(FA + 6.2, FA + 25, 0.5, 1.7, FLOOR, 43.0) + box(FA + 7, FA + 20.5, -WN, -28.1, 34, 36.4) + box(FA + 7, FA + 20.5, -4.4, 1, 34, 36.4)
    g -= box(FA + 24, FA + 27, 4, 16, 30.5, 38)                                   # window for the forward distance sensor
    g -= box(FA + 7.3, FA + 20.1, -29, -4.3, FLOOR + .5, 60) + box(FA + 21.5, FA + 24, -26, -14, 10, FLOOR + 1)       # servo; window for the floor sensor
    for s in (-1, 1):
        for x, e in ((RA, 36.0), (FA, 26.0)):
            g -= box(x - 6.1, x + 6.1, *yy(s, 35.6 - e, 35.6), R - 5.1, R + 5.1) + cyl_y(x, R, *yy(s, 30, 40), 6)
    g -= box(RA - 15, RA - 12, -5, 5, 27, 38)                                    # window for the rear distance sensor
    g -= box(24, 36, 42, 47, 30, 36)                                             # power switch
    return g


def bumper():
    """TPU. The frontmost part: it meets the door, and guards the lens above it."""
    b = kit.slab(26, 88, 8, FLOOR + .5, 29, FA + 25, 0) - box(FA, FA + 26.1, -50, 50, 0, 60)
    return b


def belly():
    a, b = RA + 24.6, FA - 25.0
    g = box(a, b, -W + .1, W - .1, FLOOR, FLOOR + 1.2) + box(b - .1, FA - 7.4, -WN + .1, WN - .1, FLOOR, FLOOR + 1.2) + box(RA + 9, a + .1, -14.3, 14.3, FLOOR, FLOOR + 1.2)
    g += box(FA - 7.5, FA + 6.3, -10.7, 10.7, FLOOR, FLOOR + 1.2)
    return g


def lid():
    """Over the board, screwed down. Carries the hinge of the phone panel and the LEGO studs."""
    b = FA - 25.0
    g = box(27.6, b, -W, W, DECK, TOP) - both(lambda s: box(27, 30, *yy(s, 31.8, 37), 40, 50)) + box(b - .1, FA + 6.0, -WN, WN, DECK, TOP)
    g -= kit.union([box(FA - 13 + k * 4, FA - 11.4 + k * 4, 14, 28, 40, 50) for k in range(4)])                 # sound slots
    return g + both(lambda s: ring(HPX, HPZ, *yy(s, 37, 41), 1.7, 0.8) + box(HPX, 31, *yy(s, 37, 41), 45, 46.5) - cyl_y(HPX, HPZ, *yy(s, 36, 42), 1.6))


def panel():
    """Battery hatch and phone seat in one."""
    g = box(-55.8, 26.6, -34.4, 34.4, DECK, TOP) + box(-48.2, 26.6, -W, W, DECK, TOP)
    g += both(lambda s: ring(HPX, HPZ, *yy(s, 32, 36.8), 1.7, 0.8) + box(25.5, HPX, *yy(s, 32, 36.8), DECK + .2, 46))
    g += box(12.6, 16.6, 14.8, 17.0, 41.6, DECK + .1)                                                       # lug for the link
    return g - cyl_y(PANEL.pin[0], PANEL.pin[1], 14, 18, 1.8, 16)


def seat_pads():
    return both(lambda s: box(-50, 24.8, *yy(s, 31.2, 34.2), TOP, 48.0))


def jaws(up):
    """Two jaws, 60 wide. Folded they lie flush between the pads; up, they grip the phone's long edges. The rear one slides on a rubber band."""
    if up:
        return box(25.3, 26.7, -30, 30, TOP, 58.4) + box(24.0, 26.7, -30, 30, 57.2, 58.4) + box(-54.8, -53.3, -30, 30, TOP, 58.4) + box(-54.8, -52.0, -30, 30, 57.2, 58.4)
    return box(14, 26.5, -30, 30, TOP + .1, 47.6) + box(-54.8, -42.3, -30, 30, TOP + .1, 47.6)


def foot():
    """Printed frame round a steel plate. Collars turn on the rear motor sockets; the left one has the crank."""
    f = both(lambda s: ring(RA, R, *yy(s, 17.5, 33.6), 11.8, 9.25))
    f += both(lambda s: box(RA + 25.0, RA + TOEX, *yy(s, 40.2, 43.6), 16.5, 19.6) + box(RA + 3, RA + 13.2, *yy(s, 17.5, 33.6), 15.0, 19.6))
    f += box(RA + 13, RA + 25.1, -33.6, 33.6, 16.5, 19.6) + box(RA + 25, RA + 28, -43.6, 43.6, 16.5, 19.6) + box(RA + 122.6, RA + TOEX, -43.6, 43.6, 16.5, 19.6)
    p = LIFT.pin
    f += kit.hull([(p[0] + 2.6 * math.cos(t), y, p[1] + 2.6 * math.sin(t)) for t in np.linspace(0, 6.28, 17) for y in (17.5, 20.3)]
                  + [(RA + 9.4 * math.cos(t), y, R + 9.4 * math.sin(t)) for t in np.linspace(1.5, 3.4, 9) for y in (17.5, 20.3)])
    f -= cyl_y(RA, R, 10, 40, 18.5, 48) + cyl_y(RA, R, -40, -10, 18.5, 48)
    return (f - box(RA - 20, RA + 20, -50, 50, 0, 14.0)) + cyl_y(p[0], p[1], 14.7, 17.6, 3, 16)


def side_servo(x, z, forward):
    """MG90S on its side, shaft toward the middle of the robot. The spline is drawn 3.3 mm long."""
    k = 1 if forward else -1
    xs = lambda a, b: sorted((x + k * a, x + k * b))
    return box(*xs(-6, 17.2), 20.7, 43.7, z - 6.25, z + 6.25) + box(*xs(-10.6, 21.8), 25.2, 27.7, z - 6.25, z + 6.25) + cyl_y(x, z, 17.4, 20.8, 5, 20)


def neck_parts():
    """Flat arm across the nose, with a small head for the lens hanging from its end."""
    hubp = [(PX + 6.4 * math.cos(t), PY + 6.4 * math.sin(t), z) for t in np.linspace(0, 6.283, 25) for z in (43.6, 48)]
    arm = kit.hull(hubp + [(x, y, z) for x in (FA + 26.6, FA + 36) for y in (26.2, 38.8) for z in (43.6, 48)])
    arm -= cyl_z(PX, PY, 40, 50, 5.2) + cyl_x(CAMY, 45.8, FA + 30, FA + 40, 3.4)
    head = box(FA + 26.6, FA + 37.2, 26.2, 38.8, 30.2, 43.7) - box(FA + 27.8, CAMX + .1, 28.1, 36.9, 31.6, 43.6)
    return arm, head - cyl_x(CAMY, CAMZ, FA + 30, FA + 40, 8, 32)


def feet(x, y, turn, lift=0.0):
    out = []
    for s in (-1, 1):
        dz = max(0.0, s * lift) * 28
        shoe = kit.hull([(a, b, c) for a, b, c in ((-125, -36, 0), (-125, 36, 0), (130, -34, 0), (130, 34, 0), (-120, -32, 62), (-120, 32, 62), (30, -32, 66), (30, 32, 66), (118, -26, 34), (118, 26, 34))])
        out.append((shoe + cyl_z(-65, 0, 50, 230, 76, 40)).translate([s * lift * 45, s * 62, dz]))
    return kit.union(out).rotate([0, 0, turn]).translate([x, y, 0])


def pose(stand=0.0, neck=0.0, tilt=0.0, phone=0.0, lamp=0.0, gaze=(0.0, 0.0), room=0.0, px=0.0, py=0.0, turn=0.0, fx=0.0, fy=0.0, fturn=90.0, step=0.0, **_):
    """stand 0 flat, 65 sitting up. neck 0 folded across the nose (looks ahead), 90 straight out (looks right; level when sitting
    up), 110 its limit. tilt 0 panel shut, 70 up. phone 1 aboard (then stand stays 0). lamp 0 or 1. room, px, py, turn, fx, fy,
    fturn, step: only for the clip and one shot: 1 a low cupboard, 2 a wall end; where the robot is; where the other player's feet are."""
    p = sketch.Pose()

    def place(m):
        return m.translate([-RA, 0, 0]).rotate([0, 0, turn]).translate([px + RA, py, 0]) if room else m     # turns about the rear axle

    def go(m):                 # the body turns nose up about the rear axle
        return place(m.translate([-RA, 0, -R]).rotate([0, -stand, 0]).translate([RA, 0, R]))

    psi = foot_angle(stand)

    def ft(m):                 # the foot turns toe down against the body
        return go(m.translate([-RA, 0, -R]).rotate([0, psi, 0]).translate([RA, 0, R]))

    def nk(m):
        return go(m.translate([-PX, -PY, 0]).rotate([0, 0, -neck]).translate([PX, PY, 0]))

    def pn(m):                 # the phone panel turns rear edge up, so the screen turns to face forward
        return go(m.translate([-HPX, 0, -HPZ]).rotate([0, tilt, 0]).translate([HPX, 0, HPZ]))

    p.add("shell", go(shell()), GREEN)
    p.add("belly", go(belly()), AMBER)
    st, _n = kit.studs(3, 5, TOP, cx=47)
    p.add("lid", go(lid() + st), GREEN)
    p.add("phone panel", pn(panel()), GREEN)
    p.add("bumper", go(bumper()), RUBBER)
    p.add("jaws", pn(jaws(phone)), RUBBER if phone else GREEN)
    p.add("seat pads", pn(seat_pads()), RUBBER)
    if phone:
        p.phone(lambda m: pn(m.rotate([90, 0, 0]).rotate([0, -90, 0]).translate([-14.1, 78.0, 48.2])), sideways=True, gaze=gaze)
    p.add("foot frame", ft(foot()), DARK)
    p.add("foot plate", ft(box(RA + 28.2, RA + 122.4, -40, 40, 16.5, 19.5)), STEEL, grams=177)      # 3 mm steel, 80 x 94
    for s in (-1, 1):
        for x in (RA, FA):
            p.add("tyre", go(tyre(x, s)), RUBBER, grams=7)
            p.add("hub", go(hub(x, s)), "#2b3533")
            p.add("drive motor", go(kit.n20(x, R, s, s * 38.5, encoder=x == RA)[0]), MOTOR, grams=18 if x == RA else 10)
    for name, k, t, move, fwd in (("lift", LIFT, psi, ft, True), ("panel", PANEL, tilt, pn, False)):
        h, (q, _a), e = k.shaft, k.tip(t), k.crank(t)
        p.add(name + " servo", go(side_servo(h[0], h[1], fwd)), SERVO_C, grams=13)
        p.add(name + " horn", go(bar(h, q, 17.5, 20.2, 2.4) - cyl_y(h[0], h[1], 17, 21, 5.1, 20) + cyl_y(q[0], q[1], 14.8, 17.6, 2.4, 16)), "#f4f4f0")
        if name == "lift":
            p.add("lift link", go(bar(q, e, 14.8, 17.0, 2.0) - cyl_y(q[0], q[1], 14, 18, 2.5, 16) - cyl_y(e[0], e[1], 14, 18, 3.1, 16)), STEEL, grams=2)
        else:
            p.add("panel link", go(bar(q, e, 17.1, 17.45, 1.6)), STEEL, grams=1)
    p.add("lift spring", go(ring(RA, R, -17.3, -14.6, 11.0, 9.2)), STEEL, grams=6)
    # neck
    p.add("neck servo", go(sketch.servo().rotate([0, 0, -90]).translate([PX, PY + 5.6, 32.0])), SERVO_C, grams=13)
    arm, head = neck_parts()
    p.add("neck", nk(arm), GREEN)
    p.add("lens head", nk(head), RUBBER)
    p.add("lens", nk(box(CAMX - 6, CAMX - 1, CAMY - 4.2, CAMY + 4.2, CAMZ - 4.2, CAMZ + 4.2) + cyl_x(CAMY, CAMZ, CAMX - 1.1, CAMX, 6.5, 24)), "#20242a", grams=2)
    p.add("lamp", nk(cyl_x(CAMY, 45.8, FA + 31, FA + 36.4, 3, 16)), "#fff3c4" if lamp > .5 else "#d8d4c4", grams=1)
    p.parts[-1]["glow"] = lamp > .5
    # inside
    p.add("camera board", go(box(FA + 8, FA + 20, 2, 19.5, FLOOR + 1.2, FLOOR + 22.2)), CHIP, grams=7)
    p.add("battery", go(kit.battery_4aa().rotate([0, 0, 90]).translate([-16, -14.6, 21.4])), CELL, grams=105)
    p.add("board", go(kit.board_pico().rotate([0, 0, 90]).translate([44.2, 0, 22.7])), PCB, grams=45)
    p.add("servo plugs", go(box(18, 26, -20, 20, 24.4, 44.2)), "#2a2a2a", grams=6)                          # straight plugs with their wires: 20 mm
    p.add("motor driver", go(kit.motor_driver().rotate([90, 0, 0]).translate([27.5, -34, 28])), CHIP, grams=2)
    p.add("motor driver", go(kit.motor_driver().rotate([0, 0, 90]).translate([FA, 0, 21.4])), CHIP, grams=2)
    p.add("5 V booster", go(box(16.5, 38.5, 34, 38, 22, 39)), CHIP, grams=4)
    p.add("loudspeaker amplifier", go(box(39, 55.6, 34, 37, 22, 41)), CHIP, grams=3)
    p.add("loudspeaker", go(cyl_z(FA - 6, 21, 34, 39, 20)), "#30343a", grams=5)
    p.add("motion sensor", go(box(FA - 10, FA + 6, -10, 10, 30, 33)), CHIP, grams=2)
    p.add("forward distance sensor", go(box(FA + 21.4, FA + 24.6, 2, 18.5, 28, 41)), CHIP, grams=2)
    p.add("rear distance sensor", go(box(RA - 12.4, RA - 9.6, -6.5, 6.5, 23, 41)), CHIP, grams=2)
    p.add("floor sensor", go(box(FA + 21.4, FA + 24.6, -27, -13, FLOOR + .8, FLOOR + 6)), CHIP, grams=1)
    p.add("wires", go(box(-15, 0, 16, 43, 21.5, 28)), GOLD, grams=22)
    if stand < 5:
        p.touch(*[(x, s * 40) for x in (RA, FA) for s in (-1, 1)])
    else:                      # rear wheels and toe. The heel hangs just clear, and catches it if it is pushed back
        p.touch(*[(RA, s * 40) for s in (-1, 1)], *[(RA + TOEX, s * 43) for s in (-1, 1)])
    if room == 1:
        p.add("cupboard", box(-400, -95, -110, 150, 60, 150), "#a9998a", grams=0)
        p.add("cupboard legs", kit.union([box(x, x + 30, y, y + 30, 0, 60) for x in (-395, -130) for y in (-105, 115)]), "#7d5f45", grams=0)
        p.add("other player", feet(fx, fy, fturn, step), "#5b7fb0", grams=0)
    if room == 2:
        p.add("wall", box(-172, -132, -216, 130, 0, 150), "#d9d6cf", grams=0)
    return p


ROLE = "both"
# high-power N20 at 50:1, 80% of the 6 V figures because four NiMH cells give 4.8 V
DRIVE = dict(motors=4, stall=0.86 * 0.8, rpm=590 * 0.8, radius=R, gear=1.0, load_share=1.0)
POSES = dict(travel={}, hide={}, low_look={}, peek=dict(neck=90, yaw=90), high_look=dict(stand=UP, neck=90, yaw=90), push={})
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")


def EXTRA_EYES(stand=0.0, neck=0.0, **_):
    def at(q):
        a = math.radians(-neck)
        x, y = q[0] - PX, q[1] - PY
        x, y, z = PX + x * math.cos(a) - y * math.sin(a), PY + x * math.sin(a) + y * math.cos(a), q[2]
        t = math.radians(stand)
        u, w = x - RA, z - R
        return np.array([RA + u * math.cos(t) - w * math.sin(t), y, R + u * math.sin(t) + w * math.cos(t)])
    a, b = at((CAMX + 2.5, CAMY, CAMZ)), at((CAMX + 102.5, CAMY, CAMZ))
    return {"cam": (tuple(a), tuple((b - a) / 100.0), 30.0)}


SHOTS = [("Sitting up on its tail: this is what you see when you find it", dict(stand=UP, neck=90, lamp=1, yaw=14)),
         ("Hiding: 48 mm high, every motor off, lens watching", {}),
         ("Peeking round a wall: only the lens shows", dict(room=2, neck=90, turn=-90)),
         ("The phone can ride: across the middle, tilted up", dict(phone=1, tilt=TILT, gaze=(0.3, 0.2))),
         ("The phone lying flat, for going under the bed", dict(phone=1))]
VIEW = (-40, 18)
CLIP_VIEW = (-48, 15)


def _k(px, stand=0.0, neck=0.0, lamp=0.0, fy=270, turn=0.0, fturn=90, step=0.0):
    return dict(room=1, px=px, py=20, turn=turn, stand=stand, neck=neck, lamp=lamp, fx=70, fy=fy, fturn=fturn, step=step)


# the feet at the cupboard leave; 500 mm out in 0.8 s, peak 0.94 m/s; turn; up in 0.9 s; look; lamp; nod
CLIP = [(0.0, _k(-235, fy=10, fturn=180)), (0.5, _k(-235, fy=10, fturn=180)), (0.8, _k(-235, fy=10)), (1.2, _k(-235, fy=100, step=1)),
        (1.6, _k(-235, fy=200, step=-1)), (1.9, _k(-235)), (2.2, _k(-235)), (3.0, _k(265)), (3.1, _k(265)), (3.4, _k(265, turn=20)),
        (4.3, _k(265, UP, 0, turn=20)), (4.8, _k(265, UP, 90, turn=20)), (4.9, _k(265, UP, 90, 1, turn=20)), (5.5, _k(265, UP, 90, 1, turn=20)),
        (5.75, _k(265, UP, 62, 1, turn=20)), (6.05, _k(265, UP, 105, 1, turn=20)), (6.35, _k(265, UP, 70, 1, turn=20)), (6.6, _k(265, UP, 90, 1, turn=20)), (7.6, _k(265, UP, 90, 1, turn=20))]
