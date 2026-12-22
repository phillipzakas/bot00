"""What the three small Hushes share: the hull, the black slab, the hidden drive, the palette, the clip.

A slab is drawn flat with the hinge on the origin, x to the front, z up. It turns by `up` degrees about y.
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sketch
import kit
from kit import Manifold, box, cyl_x, cyl_y, cyl_z

WHITE, BLACK, RED = "#e4e3df", "#1b1b1d", "#ff1408"
LIT, LIT_WALL = "#7e7b72", "#747168"             # lit floor cells and walls (dim values: the sketcher adds light to a glow)
METAL, PART, BLUE = "#b9b9b9", "#7a3fa0", "#3b5bdb"
PW, PH, PT = 78.0, 163.4, 8.75                   # the phone
LIP, THICK, FIT, RIM = 0.8, 16.0, 0.2, 2.0       # lip over the glass; slab; play; wall of the slab round the phone
SKIN, THIN, ROOM = 2.4, 1.2, 1.2                            # walls of the hull and of the lit room
R, TREAD = 18.0, 9.0                             # wheels, 36 mm
N = 288
BUMP = 40.0


# ---- the hull -------------------------------------------------------------------------------
def sup(phi, a, b, n):
    return (np.abs(np.cos(phi) / a) ** n + np.abs(np.sin(phi) / b) ** n) ** (-1.0 / n)


def rrect(phi, hx, hy, r):
    """Distance from the middle to a rounded rectangle, along each direction."""
    lo, hi = np.zeros_like(phi), np.full_like(phi, hx + hy)
    for _ in range(40):
        m = (lo + hi) / 2
        qx, qy = np.abs(m * np.cos(phi)) - hx + r, np.abs(m * np.sin(phi)) - hy + r
        s = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        lo, hi = np.where(s < 0, m, lo), np.where(s < 0, hi, m)
    return lo


def even(a, b, n):
    """Directions spaced evenly along the outline."""
    f = np.linspace(0, 2 * math.pi, 20001)
    r = sup(f, a, b, n)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r * np.cos(f)), np.diff(r * np.sin(f))))])
    return np.interp(np.linspace(0, s[-1], N + 1)[:-1], s, f)


def loft(phi, rings):
    """A closed solid through outlines [(z, radius along phi, x of its middle), ...], bottom to top."""
    from manifold3d import Mesh
    k = len(rings)
    v = np.concatenate([np.stack([c + r * np.cos(phi), r * np.sin(phi), np.full(N, z)], 1) for z, r, c in rings]
                       + [np.array([[rings[0][2], 0, rings[0][0]], [rings[-1][2], 0, rings[-1][0]]])])
    i = np.arange(N)
    j = (i + 1) % N
    f = []
    for a in range(k - 1):
        p, q = a * N, (a + 1) * N
        f += [np.stack([p + i, p + j, q + j], 1), np.stack([p + i, q + j, q + i], 1)]
    f += [np.stack([np.full(N, k * N), j, i], 1), np.stack([np.full(N, k * N + 1), (k - 1) * N + i, (k - 1) * N + j], 1)]
    return Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=np.concatenate(f).astype(np.uint32)))


class Hull:
    """waist, foot: (half length, half width) at the widest line and at the lower edge; foot_x: how far forward the foot sits;
    top: (half length, half width, corner) of the level rim; below, above: how round the two curves are."""

    def __init__(self, H, waist, foot, top, zw, z0=11.0, foot_x=0.0, n=5.0, nf=5.0, below=1.35, above=1.7):
        self.__dict__.update(H=H, waist=waist, foot=foot, top=top, zw=zw, z0=z0, foot_x=foot_x, n=n, nf=nf, below=below, above=above)
        self.phi = even(*waist, n)

    def solid(self, t=0.0):
        """The outside (t = 0), or the same form t mm inside it."""
        P = self.phi
        w, f = sup(P, self.waist[0] - t, self.waist[1] - t, self.n), sup(P, self.foot[0] - t, self.foot[1] - t, self.nf)
        top = rrect(P, self.top[0] - t, self.top[1] - t, max(self.top[2] - t, 1.0))
        z0, rings = self.z0 - (1 if t else 0), []
        for a in np.linspace(0, math.pi / 2, 40)[1:][::-1]:
            c, s = math.cos(a) ** (2 / self.below), math.sin(a) ** (2 / self.below)
            rings.append((self.zw - (self.zw - z0) * s, f + (w - f) * c, self.foot_x * (1 - c)))
        for a in np.linspace(0, math.pi / 2, 48):
            c, s = math.cos(a) ** (2 / self.above), math.sin(a) ** (2 / self.above)
            rings.append((self.zw + (self.H - t - self.zw) * s, top + (w - top) * c, 0.0))
        return loft(P, rings)

    def skin(self, wheels, *pockets):
        """The hull's wall, SKIN thick, and THIN beside the wheels and in the pockets."""
        near = kit.union([box(x - R - 3, x + R + 3, *sorted((s * yf, s * 200)), 0, 2 * R + 3) for x, s, yf, _ in wheels] + [box(*q) for q in pockets])
        return self.solid() - self.solid(SKIN) - (self.solid(THIN) ^ near)

    def pan(self, wheels, holes):
        """The black underside, set back from the hull's edge."""
        r = sup(self.phi, self.foot[0] - 3.6, self.foot[1] - 3.6, self.nf)
        z, c = self.z0 - 2, self.foot_x
        m = loft(self.phi, [(z, r - 2.0, c), (z + .5, r - 1.0, c), (z + 1.2, r - 0.3, c), (z + 2, r, c)]) - loft(self.phi, [(z + 1.4, r - 3.6, c), (z + 5, r - 2.4, c)])
        for h in holes:
            m -= box(*h, 0, z + 4)
        for x, s, yf, _ in wheels:
            m -= box(x - R - 1.5, x + R + 1.5, *sorted((s * (yf + 0.3), s * (yf + 12))), 0, z + 9)
            m += box(x - 8, x + 8, *sorted((s * (yf - 2.9), s * yf)), z + 1, R + 6) - cyl_y(x, R, *sorted((s * (yf - 4), s * (yf + 1))), 4.2, 24)
        return m


# ---- the slab ---------------------------------------------------------------------------------
class Slab:
    """across=True: the phone lies with its long side across the robot. inn: hinge line behind the front edge; deep: below the top.
    front: width of the edge in front of the phone (the others are RIM)."""

    def __init__(self, across, inn, deep, front=RIM, corner=8.0, notches=()):
        self.across, self.inn, self.deep, self.front, self.corner, self.notches = across, inn, deep, front, corner, notches
        self.px, self.py = (PW, PH) if across else (PH, PW)
        self.lx, self.ly = self.px + 2 * FIT + front + RIM, self.py + 2 * FIT + 2 * RIM
        self.cx = inn - self.lx / 2                                 # middle of the slab, measured from the hinge
        self.pcx = inn - front - FIT - self.px / 2                  # middle of the phone
        self.reach = math.hypot(inn, deep)                          # radius its front edge sweeps

    def plan(self, grow, r=None):
        return kit.rounded_rect(self.lx + 2 * grow, self.ly + 2 * grow, self.corner + grow if r is None else r)

    def solid(self):
        z1, z0, zp = self.deep, self.deep - THICK, self.deep - LIP - PT
        m = kit.union([kit.rounded_rect(self.lx - 2 * i, self.ly - 2 * i, self.corner - i).extrude(THICK - a - b).translate([self.cx, 0, z0 + a])
                       for i, a, b in ((0, 1.6, 0.8), (0.12, 1.1, 0.5), (0.47, 0.47, 0.2), (0.8, 0.22, 0.05), (1.2, 0, 0))])
        cut = kit.rounded_rect(self.px + 2 * FIT, self.py + 2 * FIT, 12.2).extrude(PT + 0.05).translate([0, 0, zp - 0.05])
        cut += kit.rounded_rect(self.px - 2.4, self.py - 2.4, 11).extrude(9).translate([0, 0, z1 - 5])
        cut += self._under(z0 + 1.4, 8, 0)
        if self.across:                                             # a slot in each end: sound out, charging cable in
            cut += kit.rounded_rect(40, 5.0, 2.4).extrude(200).rotate([90, 0, 0]).translate([0, 100, zp + PT / 2 - 0.4])
        else:
            cut += kit.rounded_rect(5.0, 40, 2.4).extrude(200).rotate([0, 90, 0]).translate([-100, 0, zp + PT / 2 - 0.4])
        m -= cut.translate([self.pcx, 0, 0])
        for y in self.notches:                                      # where the hull's hinge lugs reach in
            m -= box(self.inn - self.front + 0.4, 99, *y, -99, 99)
        return m - self._round(max(self.reach, 0))

    def _round(self, r):
        """The lower front edge is round about the hinge, so that it needs no more room than the upper one."""
        if self.inn < 8:
            return box(500, 501, 0, 1, 0, 1)
        return box(0, 199, -99, 99, -99, 0) - cyl_y(0, 0, -99, 99, 2 * r, 200)

    def _under(self, z, h, less):
        """Room for the phone's camera plateau; the phone rests on the ledge round it."""
        a = (PW - 5 - less, PH - 3.6 - less) if self.across else (PH - 3.6 - less, PW - 5 - less)
        return kit.rounded_rect(*a, 4).extrude(h).translate([0, 0, z])

    def felt(self):
        return self._under(self.deep - THICK + 1.42, 0.5, 0.4).translate([self.pcx, 0, 0]) - self._round(self.reach - 1.8)

    def phone(self, m):
        """From the phone's own axes to its place in the flat slab."""
        zp = self.deep - LIP - PT
        if self.across:
            return m.rotate([90, 0, 0]).translate([zp, PH / 2, -self.pcx]).rotate([0, -90, 0])
        return m.translate([zp, 0, -(self.pcx + PH / 2)]).rotate([0, -90, 0])


def lip(plan0, z, r=1.0, steps=8, down=24.0):
    """Cutter for an opening: straight walls, and a soft lip of radius r at height z."""
    m = plan0(0.0).extrude(down + 0.2).translate([0, 0, z - down])
    for a in np.linspace(0, math.pi / 2, steps * 2)[1:]:
        m += plan0(r * (1 - math.cos(a))).extrude(3).translate([0, 0, z - r + r * math.sin(a)])
    return m


def cells(x0, nx, ny, p, z, clip):
    """The lit floor: one LED under each cell."""
    m = kit.union([kit.slab(p - 1.6, p - 1.6, 1.5, z - 0.1, z + 0.25, x0 + p * i, p * (j - (ny - 1) / 2)) for i in range(nx) for j in range(ny)])
    return m ^ clip


# ---- the hidden drive ---------------------------------------------------------------------------
ARM, NS, NP = 9.0, 20, 14                        # equal arms and a rod; quarter gear 20, small gear 14 (module 1)


def gear(n, y0, y1, turn=0.0, a0=None, a1=None):
    """Straight module 1 teeth, for looks and clearances only. Angles run from straight up toward the front."""
    r = n / 2
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4, 64)
    t = kit.CrossSection([[(-0.95, -1.6), (0.95, -1.6), (0.35, 0.95), (-0.35, 0.95)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        a = 360.0 * i / n
        if a0 is None or any(a0 <= a + k <= a1 for k in (-360, 0, 360)):
            g += t.rotate([0, a, 0])
    if a0 is not None:
        k = [math.radians(a0 - 6 + (a1 - a0 + 12) * i / 24) for i in range(25)]
        g = (g ^ kit.extrude_xz([[(0, 0)] + [(2 * r * math.sin(q), 2 * r * math.cos(q)) for q in k][::-1]], y0 - 1, y1 + 1)) + cyl_y(0, 0, y0, y1, 7, 32)
    return g.rotate([0, turn, 0])


def arm(y0, y1, r=ARM):
    return cyl_y(0, 0, y0, y1, 5.4, 32) + cyl_y(0, r, y0, y1, 4, 24) + box(-1.6, 1.6, y0, y1, 0, r)


def drive(p, up, hinge, q, c, y0, flip=False, reach=ARM, stack=0.0):
    """Servo, small gear, quarter gear, rod and hinge arm. hinge, q: (x, z) of the hinge and of the quarter gear's axle.
    c: direction from the quarter gear to the small gear, degrees from straight up toward the front. y0: inner side of the gears;
    stack: how much further out the arms and the rod run, where the arm would sweep over the small gear."""
    (hx, hz), (qx, qz) = hinge, q
    sx, sz = qx + 17 * math.sin(math.radians(c)), qz + 17 * math.cos(math.radians(c))
    k = -1 if flip else 1
    p.add("flip servo", sketch.servo().rotate([0, 0, 180 if flip else 0]).rotate([-90, 0, 0]).translate([sx - k * 5.6, y0 - 11.9, sz]), BLUE, grams=14)
    lean = math.degrees(math.atan2(hz - qz, abs(hx - qx)))
    at = 180 + (lean if qx > hx else -lean) - 60 + up                # both arms: 60 degrees either side of square to the rod
    tip = lambda x, z: (x + reach * math.sin(math.radians(at)), z + reach * math.cos(math.radians(at)))
    ya = y0 + stack
    p.add("hinge arm", arm(ya, ya + 2, reach).rotate([0, at, 0]).translate([hx, 0, hz]), METAL)
    mesh = c - 18 * round(c / 18)                                     # a tooth of the quarter gear points at the small gear
    p.add("quarter gear", (gear(NS, y0, y0 + 2, up + mesh, c - 130 - mesh, c + 6 - mesh) + arm(ya, ya + 2, reach).rotate([0, at, 0])).translate([qx, 0, qz]), METAL)
    ends = [np.asarray(cyl_y(x, z, ya + 2.05, ya + 3.4, 2.6, 16).to_mesh().vert_properties)[:, :3] for x, z in (tip(qx, qz), tip(hx, hz))]
    p.add("rod", kit.hull(np.concatenate(ends)), METAL)
    s = 360 / NP
    phase = (c + 180) - s * math.floor((c + 180) / s) + s / 2
    p.add("small gear", (gear(NP, y0, y0 + 2, -up * NS / NP + phase) - cyl_y(0, 0, y0 - 1, y0 + 9, 5.1, 24)).translate([sx, 0, sz]), METAL)


# ---- the robot --------------------------------------------------------------------------------------
CACHE = {}


def once(name, make):
    if name not in CACHE:
        CACHE[name] = make()
    return CACHE[name]


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(sketch.rgb(a), sketch.rgb(b)))


class Pose(sketch.Pose):
    """Adds the small thing on the floor to the pictures only, never to the numbers."""
    extra = ()

    def moved(self, j):
        return super().moved(j) + [(m, sketch.rgb(c), False) for m, c in self.extra]

    def white(self, shell, room, panels, light):
        self.add("shell", once("shell", shell), WHITE)
        self.add("room", once("room", room), mix("#a9a8a4", LIT_WALL, light), glow=light > 0.02)
        self.add("floor panels", once("panels", panels), mix("#c4c3bf", LIT, light), glow=light > 0.02)

    def point(self, x, z, red):
        self.add("red point", cyl_x(0, z, x - 2.8, x - 0.1, 3.4, 32), mix("#3a0a08", RED, red), glow=red > 0.02)
        self.add("distance sensor", box(x - 9.6, x - 5.6, -6.5, 6.5, z - 11, z + 5), PART, grams=2)

    def wheels(self, wheels):
        """Each wheel: (x, side, outer face of its motor's wall, has its motor an encoder? That makes it 10 mm longer)."""
        for x, s, yf, enc in wheels:
            m, e = kit.n20(x, R, s, s * yf, encoder=enc)
            self.add("motor", m, METAL, grams=18 if enc else 10)
            a, b = sorted((s * (yf + 1.5), s * (yf + 1.5 + TREAD)))
            self.add("tyre", cyl_y(x, R, a, b, 2 * R, 96) - cyl_y(x, R, a - 1, b + 1, 2 * R - 7, 72), BLACK, grams=7)
            self.add("hub", cyl_y(x, R, a, b, 2 * R - 7.1, 72) - cyl_y(x, R, *sorted((s * yf, s * (yf + 7.4))), 3.1, 20), BLACK, grams=7)
        self.touch(*[(x, s * (yf + 1.5 + TREAD / 2)) for x, s, yf, _ in wheels])

    def steel(self, *b):
        self.add("steel", box(*b), "#8a8f96", grams=(b[1] - b[0]) * (b[3] - b[2]) * (b[5] - b[4]) * 7.85e-3)

    def slab(self, s, hinge, up, phone, gaze, blink, wake, mood):
        turn = lambda m: m.rotate([0, up, 0]).translate([hinge[0], 0, hinge[1]])
        self.add("slab", turn(once("slab", s.solid)), BLACK)
        self.add("felt", turn(once("felt", s.felt)), "#2a2a2d", grams=2)
        if phone > 0.5:
            g = (gaze[0], gaze[1] + (0.35 if s.across else 0.0))
            super().phone(lambda m: turn(s.phone(m)), sideways=s.across, gaze=g, blink=blink, mood=mood, big=1.0, eye=(wake,) * 3)


DARK = dict(wake=0.0, light=0.0, red=0.0, blink=1.0)
DRIVE = dict(motors=4, stall=0.69, rpm=472, radius=R, gear=1.0, load_share=1.0)        # N20 50:1 at 4.8 V
POSES = dict(travel=dict(up=0), hide=dict(up=0, **DARK), look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84), high_look=dict(up=70), push=dict(up=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")


def shots(yaw=152):
    return [("Awake, 76 degrees", dict(up=76)), ("120 degrees: looks down at something small", dict(up=120, gaze=(0, -0.4), thing=1)),
            ("Completely flat and dark: hiding", dict(up=0, **DARK)), ("Phone in your hand", dict(up=0, phone=0)), ("Opening, from behind: the lit room", dict(up=52, yaw=yaw))]


def clip():
    """Every joint at every moment. Five seconds: flat, up, 120, flat."""
    at, out = dict(DARK, up=0, gaze=(0.0, 0.0), thing=1), []
    for t, change in ((0.0, {}), (0.2, {}), (0.7, dict(light=1.0, red=1.0)), (1.0, dict(up=24, wake=1.0)), (1.1, dict(up=33, blink=0.0)), (1.7, dict(up=76)), (2.3, {}), (2.9, dict(up=120, gaze=(0.0, -0.5))),
                      (3.2, {}), (3.3, dict(blink=1.0)), (3.4, dict(blink=0.0)), (3.7, {}), (4.05, dict(up=60, gaze=(0.0, 0.0))), (4.2, dict(up=34, blink=1.0)), (4.3, dict(up=20, wake=0.0)), (4.5, dict(up=0)),
                      (4.8, dict(light=0.0, red=0.0)), (5.0, {})):
        at = dict(at, **change)
        out.append((t, at))
    return out
