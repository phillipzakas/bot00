"""Tacet, round 6: one nose, three bodies. All sizes in mm.

Everything is measured from the hinge line: x forward, z from the floor. The same in all three:
hinge 60 up and 20 in from the phone's edge; wheels 32; gear centres 40 apart (24 across, 32 down), radii 24 and 16;
one 45 degree face that runs through the hinge line; a drum under the phone's front edge that fills the cut at every angle.
"""
import math
import kit, sketch
from kit import CrossSection, box, cyl_x, cyl_y, cyl_z

U, HZ, IN, D0 = 8.0, 60.0, 20.0, 4.5               # grid; hinge height; hinge in from the phone's edge; phone's back in front of the hinge line
TOP, SPLIT, FRONT = 74.0, 24.0, 36.0               # rim, a hair above the screen when flat; joint of the two hull halves; prow
R, WW, AXF = 16.0, 7.0, 18.0                       # wheel radius and width, front axle
PX, PZ = -24.0, 28.0                               # small gear
NG, NP = 36, 24
MOD = 48.0 / NG
CAM = 40.5                                         # where the phone's camera begins, crossways
RD, RT = 25.6, 26.6                                # drum, and the trough it turns in
HULL, WORKS, RUBBER, RUST, FELT, STEEL = "#dfd6c2", "#3b3c3e", "#242527", "#98432f", "#77756f", "#a4a7aa"


# ---- gears: true involutes, 20 degrees -------------------------------------------------------------
def involute(n, m=MOD, backlash=0.16, add=1.0, ded=1.25, steps=9):
    rp, pa = m * n / 2, math.radians(20)
    rb, ra, rf = rp * math.cos(pa), rp + add * m, rp - ded * m
    inv = lambda r: 0.0 if r <= rb else math.tan(math.acos(rb / r)) - math.acos(rb / r)
    half = lambda r: math.pi / (2 * n) - backlash / (2 * rp) + inv(rp) - inv(r)
    rs = [max(rb, rf) + (ra - max(rb, rf)) * k / steps for k in range(steps + 1)]
    pts = []
    for i in range(n):
        c = 2 * math.pi * i / n
        side = [(rf, half(rs[0]) + 0.10 * m / rf)] + [(r, half(r)) for r in rs]
        for r, a in [(r, -a) for r, a in side] + side[::-1]:
            pts.append((r * math.cos(c + a), r * math.sin(c + a)))
    return pts


def turned(m, deg):                                # counter-clockwise in the side view (x right, z up)
    return m.rotate([0, -deg, 0])


def side(cs, y0, y1):                              # a side view pushed along y
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


BIG, SMALL = involute(NG), involute(NP)
MESH = math.degrees(math.atan2(PZ - HZ, PX)) % 360


def small_servo():
    return sketch.servo()                          # MG90S class: 23 x 12.5 x 29


def big_servo():
    """MG996R class, 40.7 x 19.7 x 43 mm, 55 g (data sheet sizes), shaft up, case centred."""
    return box(-20.35, 20.35, -9.85, 9.85, -19, 19) + box(-27, 27, -9.85, 9.85, 8, 10.6) + cyl_z(10.1, 0, 19, 24, 6, 20)


class Tacet:
    def __init__(self, half, rear, phone, wheels, stern, gear_y, slot_all=False, big=False, lugs=(), tray=(0, 0), x0=0.0, reach=0.0, wall=1.8, corner=(9.0, 30.0), ballast=None,
                 battery=None, board=None, speaker=None, drivers=(), steel=None, encoders=(), hatches=(), vents=(), switch=None, holes=None, lines=(), plate=38.0):
        self.__dict__.update({k: v for k, v in locals().items() if k != "self"})
        self.L = 163.4 if phone == "portrait" else 78.0          # the phone's length along the hull
        self.B = 78.0 if phone == "portrait" else 163.4          # and across it
        self.TAIL = self.L - IN                                    # phone's far edge, behind the hinge
        self.g1, self.g0 = gear_y, gear_y - 5.0                    # the gears' plane (they sit on the robot's right)
        self.build()

    # ---- hull
    def profile(self):
        r = self.rear
        return [tuple(p) for p in self.stern] + [(32, 10), (FRONT, 14), (FRONT, HZ - FRONT), (HZ - TOP, TOP)]

    def form(self, t=0.0):
        cs = CrossSection([self.profile()])
        if t:
            cs = cs.offset(-t, kit.JoinType.Miter, 4.0)
        else:
            cs = cs.offset(-0.8, kit.JoinType.Miter, 4.0).offset(0.8, kit.JoinType.Round, 2.0, 8) ^ cs
        s = side(cs, -self.half + t, self.half - t)
        for sy in (-1, 1):                                          # stern corners: one facet each
            c, h, rr = self.corner[0], self.corner[1], self.rear
            n = [(rr, sy * (self.half - c), TOP), (rr + c, sy * self.half, TOP), (rr, sy * self.half, TOP - h)]
            far = [(rr - 20, sy * (self.half + 20), z) for z in (TOP + 40, TOP - h)]
            k = kit.hull(n + far + [(rr, sy * (self.half - c), TOP + 40), (rr + c, sy * self.half, TOP + 40), (rr - 20, sy * (self.half - c), TOP + 40), (rr + c, sy * (self.half + 20), TOP + 40), (rr - 20, sy * (self.half - c), TOP), (rr + c, sy * (self.half + 20), TOP)])
            if not t:
                s -= k
            else:
                s -= k.translate([t, -sy * t, -t])
        return s

    def rooms(self, e=0.0):
        s = kit.Manifold()
        for x, y in self.wheels:
            a, b = y - WW / 2 - .9 - e, y + WW / 2 + .9 + e
            s += cyl_y(x, R, a, b, 2 * (R + 1.2 + e), 64) + box(x - R - 1.2 - e, x + R + 1.2 + e, a, b, -1, R)
        return s

    def swept(self, e=0.0, y0=-200, y1=200):
        return cyl_y(0, HZ, y0, y1, 2 * (RT + e), 96)

    def pocket(self, e=0.0):
        return cyl_y(0, HZ, -200, self.g1 + .4 + e, 2 * (RT + e), 96) + cyl_y(PX, PZ, -200, self.g1 + .4 + e, 2 * (18.4 + e), 96)

    def build(self):
        out, inner, B = self.form(), self.form(self.wall), self.B
        bed = kit.rounded_rect(self.L + 0.8 + 60, B + 1.2, 12).extrude(60).translate([-self.TAIL + (self.L + 60) / 2, 0, HZ - .5])       # where the phone lies
        inside = B / 2 + .6
        if self.slot_all:                                           # crossways: the bed runs right through the hull
            bed = box(-self.TAIL - .5, 90, -200, 200, HZ - .5, 200)
            front = kit.extrude_xz([[(-.6, HZ), (-.6 - 60 * math.tan(math.radians(30)), HZ - 60), (60, HZ - 60), (60, HZ)]], -200, 200)
            trough = self.swept(0, self.g1 + .4, self.half - 2) + (self.swept(0) ^ front)
            grown = self.swept(1.6, self.g1 - 1.2, self.half - .4)
            bedg = box(-self.TAIL - 2.1, 90, -200, 200, HZ - 2.1, 200)
        else:
            trough = self.swept(0, -inside, inside)
            grown = self.swept(1.6, -inside - 1.6, inside + 1.6)
            bedg = box(-self.TAIL - 2.1, 90, -inside - 1.6, inside + 1.6, HZ - 2.1, 200)
        shoes = kit.union([kit.extrude_xz([[(x - 10, 5), (x + 10, 5), (x + 16, 10), (x + 15, 12), (x - 15, 12), (x - 16, 10)]], *sorted((math.copysign(self.half, y), y + math.copysign(WW / 2 + .9, y)))) for x, y in self.wheels])
        s = out + (shoes ^ box(self.rear, FRONT, -200, 200, 0, 60))
        cav = inner - bedg - grown - self.rooms(1.4) - self.pocket(1.6)
        m = 0 if self.phone == "portrait" else sum(self.tray) / 2
        nook = box(-self.TAIL - 1.9, -self.TAIL + 5, m - 12.6, m + 12.6, HZ + (1.4 if self.phone != "portrait" else -2.7), 200)
        if self.phone == "portrait":
            nook += box(-self.TAIL - 1.9, -91, -12.6, 12.6, HZ - 2.7, HZ + 5)
            cav -= box(-self.TAIL - 4, -89, -14.4, 14.4, HZ - 4.2, HZ + 5)
        s = s - cav - bed - nook - trough - self.rooms() - self.pocket()
        # the guard: a strap of the hull's own skin across the place where the teeth meet
        a = math.radians(MESH)
        c, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        strap = kit.extrude_xz([[(c[0] * u + n[0] * v, HZ + c[1] * u + n[1] * v) for u, v in ((20.5, -19), (30, -19), (30, 19), (20.5, 19))]], -self.half, -self.half + 1.6)
        s += strap
        # lugs that carry the hinge rod
        for a, b in self.lugs:
            s += box(-28, -2.5, a, b, HZ - 6, HZ - .5) + cyl_y(0, HZ, a, b, 8, 40)
        s -= cyl_y(0, HZ, -200, 200, 3.1, 24)
        s -= cyl_y(PX, PZ, self.g1 - 1, self.g1 + 5 + self.reach, 8, 32)
        s -= self.servo_solid(0.6)                                   # the servo's seat
        for i, (x, y) in enumerate(self.wheels):                     # the motors' seats in the floor
            q = 34 if i in self.encoders else 24
            sy = math.copysign(1, y)
            f = y - sy * (WW / 2 + 1.0)
            s -= box(x - 6.3, x + 6.3, *sorted((f - sy * 2.9, f - sy * (3.3 + q))), 10.8, 21.3)
        for x, y in self.wheels:
            s -= cyl_y(x, R, *sorted((y - math.copysign(6, y), y)), 4, 24)
        # wheel plates: a real joint, one quarter-turn fastener each
        prof = CrossSection([self.profile()]).offset(-3.5, kit.JoinType.Miter, 4.0)
        for x, y in self.wheels:
            sy = math.copysign(1, y)
            if sy < 0 and abs(x - PX) < 36 and abs(x - PX) > 0 and x < PX:
                continue                                             # the gear window gives access here
            pl = CrossSection([[(x + 20, 12), (x + 20, self.plate - 6), (x + 14, self.plate), (x - 14, self.plate), (x - 20, self.plate - 6), (x - 20, 12)]]) ^ prof
            g = pl - pl.offset(-1.1, kit.JoinType.Miter, 4.0)
            a, b = sorted((sy * (self.half - 1.0), sy * (self.half + 2)))
            s -= side(g, a, b) ^ box(-300, 300, -300, 300, SPLIT, 99)
            s -= cyl_y(x, self.plate - 8, a, b, 7, 32)
        # panel joints: a line 1.1 wide and 0.9 deep, on both sides
        for pts in self.lines:
            g = kit.union([kit.Manifold.batch_hull([cyl_y(x, z, -200, 200, 1.1, 8) for x, z in pq]) for pq in zip(pts, pts[1:])])
            s -= g ^ (box(-300, 300, self.half - .9, 200, 0, 200) + box(-300, 300, -200, -self.half + .9, 0, 200))
        # loudspeaker holes in the bed, 2 mm every 4 mm
        if self.holes:
            for i in range(5):
                for j in range(8):
                    s -= cyl_z(self.holes[0] - 8 + 4 * i, self.holes[1] - 14 + 4 * j, HZ - 6, HZ + 1, 2.0, 16)
        fy = (-inside + .6, inside - .6) if not self.slot_all else (self.g1 + 3, self.half - 5)
        end = -self.TAIL + (2.5 if self.phone != "portrait" else 0)
        self.PAD = (box(end, -28.5, *fy, HZ - .6, HZ + 1.6) ^ bed) - box(-300, 0, CAM if self.phone != "portrait" else 300, 300, HZ - .4, 80)
        if self.phone == "portrait":
            self.PAD -= box(-300, -90, -13.5, 13.5, 0, 99) + box(-300, -99, -200, 200, HZ - .2, 99)
        if self.holes:
            self.PAD -= box(self.holes[0] - 10, self.holes[0] + 10, self.holes[1] - 16, self.holes[1] + 16, 0, 99)
        self.PAD -= kit.union([box(-29, 0, p - .5, q + .5, 0, 99) for p, q in self.lugs])
        skin = out - self.form(1.6)
        self.lids = []
        for b in self.hatches:                                      # rust red: opens
            lo, hi = b
            grow = box(lo[0] - .7, hi[0] + .7, lo[1] - .7, hi[1] + .7, lo[2] - .7, hi[2] + .7)
            lid = (box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]) ^ skin) - self.swept(1.0) - bed
            s -= grow ^ skin
            hole = box(lo[0] + 2.5, hi[0] - 2.5, lo[1] + 2.5, hi[1] - 2.5, lo[2] + 2.5, hi[2] - 2.5)
            s -= hole ^ (out - self.form(6))
            self.lids.append(lid)
        for v in self.vents:
            s -= v
        if self.switch:
            x, y, z = self.switch
            s -= box(x - 1, x + 5, y - 8, y + 8, z - 3, z + 3)
        for y in self.eyes():                                        # distance sensors in the prow, stair sensors under it
            s -= box(FRONT - 4, FRONT + 2, y - 5, y + 5, 17.5, 21.5)
            s -= box(-1.2, 4, -4, 4, -2.6, 2.6).rotate([0, 45, 0]).translate([FRONT - 2, y, 12])
        if self.steel:
            x0, x1, y0, y1, z, t = self.steel
            s -= box(x0 - .2, x1 + .2, y0 - .2, y1 + .2, z - 1, z + t + .4) - self.rooms(1.4)
            if self.battery[1][2] < 20:                              # the battery drops out through the belly
                lo, hi = kit._bounds(self.battery[0].translate(list(self.battery[1])))
                s -= box(lo[0] - .2, hi[0] + .2, lo[1] - .2, hi[1] + .2, z, lo[2] + 3)
        self.hull = s
        self.lid = s ^ box(-300, 300, -200, 200, SPLIT + .3, 200)
        self.keel = s ^ box(-300, 300, -200, 200, 0, SPLIT - .3)
        self.build_tray()

    def servo_solid(self, grow=0.0):
        sv, off, deep, beta = (big_servo(), 10.1, 24.0, 24.0) if self.big else (small_servo(), 5.6, 16.0, 36.87)
        if grow:
            b0, b1 = kit._bounds(sv)
            sv = (box(-20.35 - grow, 20.35 + grow, -9.85 - grow, 9.85 + grow, -19 - grow, 19 + grow) + box(-27.5, 27.5, -9.85 - grow, 9.85 + grow, 7.4, 11.2)) if self.big else \
                (box(-11.6 - grow, 11.6 + grow, -6.25 - grow, 6.25 + grow, -11.5 - grow, 11.5 + grow) + box(-16.8, 16.8, -6.25 - grow, 6.25 + grow, 4, 7.5))
        c, s = math.cos(math.radians(beta)), math.sin(math.radians(beta))
        return sv.rotate([90, 0, 0]).rotate([0, beta, 0]).translate([PX - off * c, self.g1 - 1.6 + deep + self.reach, PZ + off * s])

    def eyes(self):
        e = 32 if self.half > 60 else 20
        return (-e, e)

    # ---- the part that moves, upright: x out of the screen, z along the phone, hinge on the origin
    def build_tray(self):
        a, b = self.tray
        s0, s1 = -IN - 1.5, self.TAIL
        end = self.TAIL - .3 if self.phone != "portrait" else 98.0
        s = kit.rounded_rect(b - a, end - s0, 2).extrude(2.5).rotate([90, 0, 90]).translate([2, (a + b) / 2, (end + s0) / 2])
        d0, d1 = self.g1 + .1, (self.B / 2 - .4 if not self.slot_all else self.half - 2.6)
        # the drum: from the phone's front edge round to 42 degrees below level
        ring = CrossSection.circle(RD, 160) - CrossSection.circle(RD - 1.8, 160)
        wedge = CrossSection([[(0, 0)] + [(60 * math.cos(math.radians(t)), 60 * math.sin(math.radians(t))) for t in range(-132, -56, 4)]])
        lipc = CrossSection.circle(RD, 160) ^ CrossSection([[(2, -30), (12.0, -30), (12.0, -IN - .1), (2, -IN - .1)]])
        drum = side((ring ^ wedge ^ CrossSection([[(-60, -60), (12, -60), (12, 0), (-60, 0)]])) + lipc, d0, d1)
        hook = CrossSection.circle(RD, 160) ^ CrossSection([[(11, -30), (14.5, -30), (14.5, -IN + 1.8), (13.35, -IN + 1.8), (13.35, -IN - .1), (11, -IN - .1)]])
        m = (a + b) / 2
        s = s + drum + side(hook, m - 12, m + 12)
        if self.phone == "portrait":                                # a spine under the camera, to the lip at the far end
            s += box(-2.3, -.4, -12, 12, 92, s1 + 1.4) + box(-2.3, 4.5, -12, 12, 92, 97)
        low = -2.3 if self.phone == "portrait" else 2.0
        far = CrossSection([[(low, s1 + .1), (13.35, s1 + .1), (13.35, s1 - 1.8), (14.3, s1 - 1.8), (14.3, s1 + .2), (13.3, s1 + 1.4), (low, s1 + 1.4)]])
        if self.phone != "portrait":
            s += box(2, 4.5, m - 12, m + 12, s1 - 4, s1 + 1.4)
        s += side(far, m - 12, m + 12) if self.phone != "portrait" else side(far, -12, 12)
        for p, q in self.lugs:
            s -= cyl_y(0, 0, p - .2, q + .2, 9.4, 40)
        ys = sorted([self.g1 + .2] + [v for l in self.lugs for v in (l[0] - .2, l[1] + .2)] + [max(b, self.lugs[-1][1] + .2)])
        for p, q in zip(ys[::2], ys[1::2]):
            if q - p > .5:
                s += cyl_y(0, 0, p, q, 8, 40)
        if self.slot_all:                                           # the drum's other end is closed; the half gear closes this one
            s += cyl_y(0, 0, d1 - 1.8, d1, 2 * RD, 96) ^ box(-60, 1.8, -100, 100, -60, 60)
        s -= cyl_y(0, 0, -200, 200, 3.0, 24)
        self.TRAY = s
        self.QUAD = (turned(side(CrossSection([BIG]), self.g0, self.g1), 5) ^ box(-40, 3.6, -300, 300, -40, 40)) - cyl_y(0, 0, self.g0 - 1, self.g0 + 1.2, 5, 24)
        self.PIN = side(CrossSection([SMALL]), self.g0, self.g1) + cyl_y(0, 0, self.g1 - .2, self.g1 + 2.6 + self.reach, 7, 32) - cyl_y(0, 0, self.g0 - 1, self.g0 + 1.2, 5, 24) - cyl_y(0, 0, self.g1 - 1.9 + self.reach, self.g1 + 5 + self.reach, 6.2 if self.big else 5.2, 24)

    def pinion_angle(self, up):
        d = (MESH - (90.0 - up) - 95.0) % 10.0
        return MESH + 180.0 + 1.5 * d + 180.0 / NP

    def pose(self, up=0.0, gaze=(0.0, 0.0), blink=0.0, mood="open", phone=1.0, thing=0.0, seen=0.0, **_):
        """up: 0 flat, 90 upright, 120 leaning forward. thing: a 16 mm cube on the floor; seen: the robot's own yaw, so the cube stays put."""
        p = sketch.Pose()
        at = lambda m: m.translate([self.x0, 0, 0])
        solid = lambda m: m.volume() / 1000 * kit.PETG             # thin walls print solid
        p.add("hull", at(self.lid), HULL, grams=solid(self.lid))
        p.add("keel", at(self.keel), WORKS, grams=solid(self.keel))
        for i, l in enumerate(self.lids):
            p.add("hatch %d" % i, at(l), RUST)
        if self.steel:
            x0, x1, y0, y1, z, t = self.steel
            m = (box(x0, x1, y0, y1, z, z + t) ^ (self.form() + box(self.rear + 5, 99, -99, 99, 0, 20))) - self.rooms(1.6)      # doubles as the door to the battery
            p.add("steel belly plate", at(m), STEEL, grams=m.volume() / 1000 * 7.85)
        if self.ballast:
            m = box(*self.ballast)
            p.add("steel bar", at(m), STEEL, grams=m.volume() / 1000 * 7.85)
        bat, bx = self.battery
        p.add("battery", at(bat.translate(list(bx))), "#444444", grams=105)
        p.add("board", at(self.board), "#2f7d4f", grams=45)
        for i, (x, y) in enumerate(self.wheels):
            sy = math.copysign(1, y)
            face = y - sy * (WW / 2 + 1.0)
            enc = i in self.encoders
            m, _e = kit.n20(x, R, sy, face, encoder=enc)
            p.add("motor", at(m), "#b9b9b9", grams=18 if enc else 10)
            p.add("wheel", at(cyl_y(x, R, y - WW / 2, y + WW / 2, 2 * R, 96) - cyl_y(x, R, *sorted((y - sy * 5, y + sy * 2.6)), 3.1, 16)), RUBBER)
        p.add("flip servo", at(self.servo_solid()), "#26282b", grams=55 if self.big else 13)
        p.add("loudspeaker", at(self.speaker), "#222222", grams=8)
        for x, y, z in self.drivers:
            p.add("motor driver", at(kit.motor_driver().translate([x, y, z])), "#2f7d4f", grams=2)
        if self.switch:
            x, y, z = self.switch
            p.add("switch", at(box(x - .7, x + 4, y, y + 7, z - 2.2, z + 2.2)), RUST, grams=1)
        for y in self.eyes():
            p.add("distance sensor", at(box(FRONT - 3.4, FRONT - 1, y - 4.5, y + 4.5, 18, 21)), "#0a0a0c", grams=1)
        turn = lambda m: m.rotate([0, up - 90.0, 0]).translate([self.x0, 0, HZ])
        p.add("small gear", turned(self.PIN, self.pinion_angle(up)).translate([PX + self.x0, 0, PZ]), STEEL)
        p.add("half gear", turn(self.QUAD), RUST)
        p.add("tray", turn(self.TRAY), WORKS)
        p.add("felt", at(self.PAD), FELT, grams=3)
        rod = (self.g1 + 1, max(self.lugs[-1][1], self.tray[1] - 1) - .5)
        p.add("hinge rod", at(cyl_y(0, HZ, *rod, 2.9, 16)), STEEL, grams=5)
        if phone > 0.5:
            if self.phone == "portrait":
                p.phone(lambda m: turn(m.translate([D0, 0, -IN])), sideways=False, gaze=gaze, blink=blink, mood=mood, big=0.8)
            else:
                p.phone(lambda m: turn(m.rotate([-90, 0, 0]).translate([D0, -81.7, 39 - IN])), sideways=True, gaze=gaze, blink=blink, mood=mood, big=0.9)
        if thing > 0.5:
            a, (x, y) = math.radians(-seen), self.cube
            p.add("cube on the floor", box(-U, U, -U, U, 0, 2 * U).rotate([0, 0, 20 - seen]).translate([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0]), "#b9b7b1", grams=0)
        p.touch(*[(x + self.x0, y) for x, y in self.wheels])
        return p

    cube = (130, 48)


ROLE = "both"
DRIVE = dict(motors=4, stall=0.456, rpm=800, radius=R, gear=1.0, load_share=1.0)      # N20 30:1, 80% of the 6 V figures
POSES = dict(travel=dict(up=0), hide=dict(up=0, blink=1), look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84), high_look=dict(up=70), push=dict(up=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")


def shots(fifth):
    return [("Awake, 76 degrees", dict(up=76)), ("120 degrees: looks down in front", dict(up=120, gaze=(0.5, -0.4), thing=1)), ("Completely flat", dict(up=0, blink=1)), ("Without the phone", dict(up=0, phone=0)), fifth]


def key(t, yaw=0.0, **j):
    return (t, dict(j, yaw=yaw, seen=yaw, thing=1))


CLIP = [key(0.0, up=0, blink=1), key(0.3, up=0, blink=1), key(0.45, up=0), key(1.4, up=76), key(1.7, up=76), key(2.0, up=76, gaze=(.5, -.5)), key(2.7, up=120, gaze=(.5, -.4)),
        key(3.1, up=120, gaze=(.5, -.4)), key(3.2, up=120, gaze=(.5, -.4), blink=1), key(3.3, up=120, gaze=(.5, -.4)), key(3.6, up=120, gaze=(.5, -.4)), key(4.6, up=0), key(4.8, up=0, blink=1), key(5.2, up=0, blink=1)]
aa2x2 = box(-15.5, 15.5, -29, 29, 0, 28)           # 4 x AA in a square 2 x 2 holder, about 58 x 31 x 28 (common; size not checked)
