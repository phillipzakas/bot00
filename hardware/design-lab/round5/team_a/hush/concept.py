"""Hush: a seamless white hull with a lit room inside, and the phone is its door.

Sizes are multiples of 6 mm (the gap is 2, a third of it): 210 wide, 156 deep, 66 high, widest at 48,
wheels 42, wheelbase 78, hinge 6 below the top and 12 in from the edge of the leaf that carries the phone.
"""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_x, cyl_y, slab, Manifold

TEAM, NAME, TAGLINE = "Team A", "Hush", "A seamless white hull with a lit room inside. The phone is its door"
LOOK = "studio"
WHITE, BLACK, RED = "#e4e3df", "#1b1b1d", "#ff1408"
LIT, LIT_WALL = "#7e7b72", "#747168"            # the room when lit: floor panels, walls
METAL = "#b9b9b9"

W, D, H = 210.0, 156.0, 66.0                     # the hull at its widest, and its height
FOOT, WAIST = 12.0, 48.0                         # its lower edge, and the height where it is widest
FX, FY = 66.0, 66.0                              # half depth and half width at the lower edge
R, WB, TREAD, YF = 21.0, 78.0, 9.0, 43.0         # wheels: radius, wheelbase, width, outer face of the motor wall
GAP, LEAF, FIT = 2.0, 2.0, 0.2                   # gap of light; thickness of the leaf round the phone; play each side
PW, PH, PT = 78.0, 163.4, 8.75
LX, LY = PW + 2 * (LEAF + FIT), PH + 2 * (LEAF + 0.3)     # leaf outline, 82.4 x 168
CR = 8.0                                         # corner of the slab; the opening is 2 more, so the turning slab clears it
IN, DEEP, LIP = 12.0, 6.0, 0.8                   # hinge: in from the front edge, below the top; lip over the glass
HX, HZ = LX / 2 - IN, H - DEEP                   # hinge line
ARM, NS, NP = 9.0, 20, 14                        # equal arms and a rod turn the hinge; quarter gear 20, small gear 14 (module 1): 1.43 to 1
QX, QZ = -8.0, 41.0                              # axle of the quarter gear
SX, SZ = QX - 17 * math.cos(math.radians(12)), QZ - 17 * math.sin(math.radians(12))   # servo shaft
N, SQ = 288, 5.0                                 # points round an outline; its superellipse exponent


# ---- the hull -------------------------------------------------------------------------------
def _super(phi, a, b, n=SQ):
    return (np.abs(np.cos(phi) / a) ** n + np.abs(np.sin(phi) / b) ** n) ** (-1.0 / n)


def _rrect(phi, hx, hy, r):
    """Distance from the middle to a rounded rectangle, along each direction."""
    lo, hi = np.zeros_like(phi), np.full_like(phi, hx + hy)
    for _ in range(40):
        m = (lo + hi) / 2
        qx, qy = np.abs(m * np.cos(phi)) - hx + r, np.abs(m * np.sin(phi)) - hy + r
        s = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
        lo, hi = np.where(s < 0, m, lo), np.where(s < 0, hi, m)
    return lo


def _angles():
    """Directions spaced evenly along the outline, so the corners are as finely drawn as the sides."""
    f = np.linspace(0, 2 * math.pi, 20001)
    r = _super(f, D / 2, W / 2)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r * np.cos(f)), np.diff(r * np.sin(f))))])
    return np.interp(np.linspace(0, s[-1], N + 1)[:-1], s, f)


PHI = _angles()


def loft(rings):
    """A closed solid through outlines [(z, radius along PHI), ...], bottom to top."""
    from manifold3d import Mesh
    k = len(rings)
    v = np.concatenate([np.stack([r * np.cos(PHI), r * np.sin(PHI), np.full(N, z)], 1) for z, r in rings] + [np.array([[0, 0, rings[0][0]], [0, 0, rings[-1][0]]])])
    i = np.arange(N)
    j = (i + 1) % N
    f = []
    for a in range(k - 1):
        p, q = a * N, (a + 1) * N
        f += [np.stack([p + i, p + j, q + j], 1), np.stack([p + i, q + j, q + i], 1)]
    f += [np.stack([np.full(N, k * N), j, i], 1), np.stack([np.full(N, k * N + 1), (k - 1) * N + i, (k - 1) * N + j], 1)]
    return Manifold(Mesh(vert_properties=v.astype(np.float32), tri_verts=np.concatenate(f).astype(np.uint32)))


RIM = 3.0                                        # level rim between the gap and the start of the curve


def hull_form(t=0.0):
    """The outside (t = 0), or the same form t mm inside it."""
    waist = _super(PHI, D / 2 - t, W / 2 - t, 4.4)
    foot = _super(PHI, FX - t, FY - t)
    top = _rrect(PHI, LX / 2 + GAP + RIM - t, LY / 2 + GAP + RIM - t, CR + GAP + RIM - t)
    z0 = FOOT - (1 if t else 0)
    rings = []
    for a in np.linspace(0, math.pi / 2, 40)[1:][::-1]:            # below the widest line: sweeps in under itself
        c, s = math.cos(a) ** (2 / 1.35), math.sin(a) ** (2 / 1.35)
        rings.append((WAIST - (WAIST - z0) * s, foot + (waist - foot) * c))
    for a in np.linspace(0, math.pi / 2, 48):                      # above it: one long curve that lands on the rim
        c, s = math.cos(a) ** (2 / 1.7), math.sin(a) ** (2 / 1.7)
        rings.append((WAIST + (H - t - WAIST) * s, top + (waist - top) * c))
    return loft(rings)


def plan(grow, r):
    return kit.rounded_rect(LX + 2 * grow, LY + 2 * grow, r)


def opening():
    """The door's edge: straight down, with a 1 mm soft lip."""
    ring = lambda g: _rrect(PHI, LX / 2 + g, LY / 2 + g, CR + g)
    return loft([(H - 24, ring(GAP)), (H - 1, ring(GAP))] + [(H - 1 + math.sin(a), ring(GAP + 1 - math.cos(a))) for a in np.radians(np.arange(9, 91, 9))] + [(H + 3, ring(GAP + 1))])


TROUGH = IN + GAP                                # 14: the leaf's front edge needs 13.4
FLOOR = HZ - TROUGH                              # floor of the room, 46: 20 below the rim


def scoop():
    """The hollow of the room: a level floor that rises into the front wall as a quarter round, in which the leaf's edge turns."""
    m = plan(GAP, CR + GAP).extrude(30).translate([0, 0, FLOOR])
    return m - (box(HX, 99, -120, 120, 0, HZ) - cyl_y(HX, HZ, -121, 121, 2 * TROUGH, 120))


def room():
    """Floor and walls of the room: one translucent white print, lit from below."""
    w, top = 1.2, H - 2.5
    m = plan(GAP + w, CR + GAP + w).extrude(top - FLOOR + w).translate([0, 0, FLOOR - w])
    m -= box(HX, 99, -120, 120, 0, HZ) - cyl_y(HX, HZ, -121, 121, 2 * TROUGH + 2 * w, 120)
    m -= cyl_y(HX, HZ, -LY / 2 - 9, LY / 2 + 9, 4.2, 32)
    return m - scoop()


def panels():
    """The lit floor: 3 by 7 cells, one LED under each, so that the light is even."""
    p = 24.0
    m = kit.union([slab(p - 1.6, p - 1.6, 1.5, FLOOR - 0.1, FLOOR + 0.25, -30.0 + p * i + 0.8, p * (j - 3)) for i in range(3) for j in range(7)])
    return m ^ plan(GAP - 1.5, CR + 0.5).extrude(9).translate([0, 0, FLOOR - 3])


THICK = 16.0                                     # the slab: phone, its camera plateau and a 1.4 mm back


def leaf():
    """What carries the phone, drawn flat, hinge on the origin: one black slab with a flawless back. A soft rim with a
    fine lip holds the phone, as a phone case does; one slot in each end lets sound out and the charging cable in."""
    z1 = DEEP
    z0 = z1 - THICK
    m = kit.union([kit.rounded_rect(LX - 2 * i, LY - 2 * i, CR - i).extrude(THICK - a - b).translate([0, 0, z0 + a])
                   for i, a, b in ((0, 1.6, 0.8), (0.12, 1.1, 0.5), (0.47, 0.47, 0.2), (0.8, 0.22, 0.05), (1.2, 0, 0))])
    zp = z1 - LIP - PT                                              # where the phone's back lies
    m -= kit.rounded_rect(PW + 2 * FIT, PH + 0.6, 12.2).extrude(PT + 0.05).translate([0, 0, zp - 0.05])
    m -= kit.rounded_rect(PW - 2.4, PH + 0.6, 11).extrude(9).translate([0, 0, z1 - 5])
    m -= kit.rounded_rect(PW - 5, PH - 3.6, 4).extrude(8).translate([0, 0, z0 + 1.4])      # the plateau's room; the phone rests on the ledge round it
    slot = kit.rounded_rect(40, 5.0, 2.4).extrude(200).rotate([90, 0, 0]).translate([0, 100, zp + PT / 2 - 0.4])
    m -= slot                                                       # one slot in each end: sound out, charging cable in
    m = m.translate([-LX / 2 + IN, 0, 0])
    m -= box(0, 99, -99, 99, -99, 0) - cyl_y(0, 0, -99, 99, 2 * 13.4, 160)                  # its lower edge is round about the hinge
    return m


def felt():
    """Black felt on the floor of the slab, so that an empty Hush is still black and whole."""
    m = kit.rounded_rect(PW - 5.4, PH - 4, 3.8).extrude(0.5).translate([-LX / 2 + IN, 0, DEEP - THICK + 1.42])
    return m - (box(0, 99, -99, 99, -99, 0) - cyl_y(0, 0, -99, 99, 2 * 11.6, 160))


def gear(n, y0, y1, turn=0.0, a0=None, a1=None):
    """Straight module 1 teeth, for looks and clearances only. Angles run from straight up toward the front."""
    r = n / 2
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4, 64)
    t = kit.CrossSection([[(-0.95, -1.6), (0.95, -1.6), (0.35, 0.95), (-0.35, 0.95)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        a = 360.0 * i / n
        if a0 is None or a0 <= a <= a1:
            g += t.rotate([0, a, 0])
    if a0 is not None:                                              # only the part that works
        k = [math.radians(a0 - 6 + (a1 - a0 + 12) * i / 24) for i in range(25)]
        g = (g ^ kit.extrude_xz([[(0, 0)] + [(2 * r * math.sin(q), 2 * r * math.cos(q)) for q in k][::-1]], y0 - 1, y1 + 1)) + cyl_y(0, 0, y0, y1, 8, 32)
    return g.rotate([0, turn, 0])


def arm(y0, y1):
    """Arm of the hinge drive, pointing straight up before it is turned."""
    return cyl_y(0, 0, y0, y1, 6, 32) + cyl_y(0, ARM, y0, y1, 4, 24) + box(-1.7, 1.7, y0, y1, 0, ARM)


CACHE = {}


def once(name, make):
    if name not in CACHE:
        CACHE[name] = make()
    return CACHE[name]


def shell():
    return hull_form() - hull_form(2.4) - opening() - cyl_x(0, WAIST, 66, 90, 3.6, 32)


def pan():
    """The underside: black, set back from the hull's edge, so that the hull floats on its own shadow."""
    r = _super(PHI, FX - 3.6, FY - 3.6)
    m = loft([(10.0, r - 2.0), (10.5, r - 1.0), (11.2, r - 0.3), (12.0, r)]) - loft([(11.6, r - 3.6), (15.0, r - 2.4)])
    m -= box(-28.5, 35.5, -33.5, 33.5, 0, 14)                            # battery lid, drawn as its own part
    for x in (-WB / 2, WB / 2):
        for s in (1, -1):
            m -= box(x - 22.5, x + 22.5, *sorted((s * (YF + 0.3), s * (YF + 12))), 0, 20)
            m += box(x - 9, x + 9, *sorted((s * (YF - 2.9), s * YF)), 11, 27) - cyl_y(x, R, *sorted((s * (YF - 4), s * (YF + 1))), 4.2, 24)
    return m


class Pose(sketch.Pose):
    """Adds the small thing on the floor to the pictures only, never to the numbers."""
    extra = ()

    def moved(self, j):
        return super().moved(j) + [(m, sketch.rgb(c), False) for m, c in self.extra]


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(sketch.rgb(a), sketch.rgb(b)))


def pose(up=0.0, gaze=(0.0, 0.0), blink=0.0, wake=1.0, light=1.0, red=1.0, mood="open", phone=1.0, thing=0.0, inside=0.0, **_):
    """up: 0 the phone lies level in the hull, 90 upright, 120 leaning forward. wake: eyes. light: the room. red: the point."""
    p = Pose()
    if inside < 0.5:
        p.add("shell", once("shell", shell), WHITE)
        p.add("room", once("room", room), mix("#a9a8a4", LIT_WALL, light), glow=light > 0.02)
        p.add("floor panels", once("panels", panels), mix("#c4c3bf", LIT, light), glow=light > 0.02)
    p.add("red point", cyl_x(0, WAIST, D / 2 - 2.8, D / 2 - 0.1, 3.4, 32), mix("#3a0a08", RED, red), glow=red > 0.02)
    p.add("pan", once("pan", pan), BLACK)
    p.add("battery lid", slab(63.4, 66.4, 6, 10.0, 11.4, 3.5, 0), BLACK)
    p.add("battery", kit.battery_4aa().translate([3.5, 0, 11.6]), "#444444", grams=105)
    p.add("board", kit.board_pico().translate([-8, 0, 29.5]), "#2f7d4f", grams=30)
    p.add("steel bar", box(-60.2, -46.5, -31.5, 31.5, 14.2, 28.6), "#8a8f96", grams=97)
    for s in (1, -1):
        p.add("motor driver", kit.motor_driver().rotate([0, 0, 90]).translate([3.5, s * 42.5, 13]), "#7a3fa0", grams=2)
        p.add("front steel", box(46.5, 53, *sorted((s * 14, s * 34)), 14.2, 28.2), "#8a8f96", grams=14)
        p.add("stairs sensor", box(55, 59, *sorted((s * 14, s * 27)), 12.2, 24), "#7a3fa0", grams=2)
    p.add("distance sensor", box(69, 73, -6.5, 6.5, 37, 53), "#7a3fa0", grams=2)
    p.add("loudspeaker", box(50, 54, -10, 10, 12.2, 34), "#555555", grams=6)
    for x in (-WB / 2, WB / 2):
        for s in (1, -1):
            m, e = kit.n20(x, R, s, s * YF)
            p.add("motor", m, METAL, grams=18)
            a, b = sorted((s * (YF + 1.5), s * (YF + 1.5 + TREAD)))
            p.add("tyre", cyl_y(x, R, a, b, 2 * R, 96) - cyl_y(x, R, a - 1, b + 1, 2 * R - 7, 72), BLACK, grams=8)
            p.add("hub", cyl_y(x, R, a, b, 2 * R - 7.1, 72) - cyl_y(x, R, *sorted((s * YF, s * (YF + 7.4))), 3.1, 20), BLACK, grams=9)
    y0, y1 = LY / 2 + GAP + 1.4, LY / 2 + GAP + 5.1
    p.add("flip servo", sketch.servo().rotate([-90, 0, 0]).translate([SX - 5.6, y0 - 11.9, SZ]), "#3b5bdb", grams=13)
    lean = math.degrees(math.atan2(HZ - QZ, HX - QX))              # the rod runs from the quarter gear up to the hinge at this slope
    at = 180 - lean - 60 + up                                       # both arms: 60 degrees either side of square to the rod
    tip = lambda x, z: (x + ARM * math.sin(math.radians(at)), z + ARM * math.cos(math.radians(at)))
    (ax, az), (bx, bz) = tip(QX, QZ), tip(HX, HZ)
    p.add("hinge arm", arm(y0, y0 + 2).rotate([0, at, 0]).translate([HX, 0, HZ]), METAL)
    p.add("quarter gear", (gear(NS, y0, y0 + 2, up + 6, 118, 262) + arm(y0, y0 + 2).rotate([0, at, 0])).translate([QX, 0, QZ]), METAL)
    p.add("rod", kit.hull(np.concatenate([np.asarray(cyl_y(x, z, y0 + 2.05, y0 + 3.4, 3, 16).to_mesh().vert_properties)[:, :3] for x, z in ((ax, az), (bx, bz))])), METAL)
    p.add("small gear", (gear(NP, y0, y0 + 2, -up * NS / NP + 13.7) - cyl_y(0, 0, y0 - 1, y1 + 1, 5.1, 24)).translate([SX, 0, SZ]), METAL)
    turn = lambda m: m.rotate([0, up, 0]).translate([HX, 0, HZ])
    p.add("leaf", turn(once("leaf", leaf)), BLACK)
    p.add("felt", turn(once("felt", felt)), "#2a2a2d", grams=2)
    if phone > 0.5:
        z = DEEP - LIP - PT
        g = (gaze[0], gaze[1] + 0.35)                                 # the hull hides the lowest 12 mm of the glass: the eyes sit higher
        e = tuple(wake for _ in range(3))
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([z, PH / 2, LX / 2 - IN]).rotate([0, -90, 0])), sideways=True, gaze=g, blink=blink, mood=mood, big=1.0, eye=e)
    p.touch((WB / 2, YF + 6), (WB / 2, -YF - 6), (-WB / 2, YF + 6), (-WB / 2, -YF - 6))
    if thing > 0.5:
        p.extra = [(Manifold.sphere(9, 64).translate([152, -30, 9]), "#8d8a84")]
    return p


ROLE = "both"
DRIVE = dict(motors=4, stall=0.69, rpm=472, radius=R, gear=1.0, load_share=1.0)        # N20 50:1 at 4.8 V
DARK = dict(wake=0.0, light=0.0, red=0.0, blink=1.0)
POSES = dict(travel=dict(up=0), hide=dict(up=0, **DARK), look_down=dict(up=120), low_look=dict(up=84), peek=dict(up=84), high_look=dict(up=70), push=dict(up=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie", high_look="selfie")
SHOTS = [("Awake, 76 degrees", dict(up=76)), ("120 degrees: looks down at something small", dict(up=120, gaze=(0, -0.4), thing=1)), ("Completely flat and dark: hiding", dict(up=0, **DARK)),
         ("Phone in your hand", dict(up=0, phone=0)), ("Opening, from behind: the lit room", dict(up=52, yaw=152))]


def _clip():
    """Every joint at every moment. Times in seconds."""
    at, out = dict(up=0, yaw=0, gaze=(0.0, 0.0), blink=1.0, wake=0.0, light=0.0, red=0.0, thing=1), []
    for t, change in ((0.0, {}), (0.5, {}), (1.2, dict(light=1.0, red=1.0)), (1.5, {}), (1.9, dict(up=27, wake=1.0)), (2.0, dict(up=33, blink=0.0)), (2.7, dict(up=76)),
                      (3.0, {}), (3.25, dict(gaze=(0.8, 0.0))), (3.6, dict(yaw=10)), (3.9, {}), (4.3, dict(gaze=(0.0, 0.0), yaw=0)), (5.0, dict(up=120, gaze=(0.0, -0.5))),
                      (5.4, {}), (5.5, dict(blink=1.0)), (5.65, dict(blink=0.0)), (6.1, {}), (6.6, dict(up=60, gaze=(0.0, 0.0))), (6.8, dict(up=34, blink=1.0)), (6.9, dict(up=22, wake=0.0)), (7.2, dict(up=0)),
                      (7.4, {}), (7.8, dict(light=0.0, red=0.0)), (8.0, {})):
        at = dict(at, **change)
        out.append((t, at))
    return out


CLIP = _clip()
VIEW, CLIP_VIEW = (-38, 24), (-36, 22)
