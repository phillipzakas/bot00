"""Snug, the dozy one: a fat quilt with a dent in it, and somebody in the dent.
The quilt is one soft TPU part doing five jobs: bumper all round, mudguards, phone nest, landing cushion and ballast."""
import math
from functools import lru_cache

import numpy as np
from manifold3d import Mesh

import sketch, kit
from kit import Manifold, box, cyl_x, cyl_y, cyl_z, hull, slab, union

TEAM, NAME, TAGLINE = "Team B, the dozy one", "Snug", "A plump quilt on wheels, and somebody in it who was asleep"
LOOK = "cozy"
R, AXLES, WY0, WY1 = 26.0, (35.0, -46.0), 73.5, 84.5   # wheels: radius, axles x, inner and outer face
HX, HZ = 20.0, 57.5                                  # hinge line of the flip
M, NS, NP = 1.5, 32, 16                              # gear module, teeth: 2 to 1
RS, RP = M * NS / 2, M * NP / 2
GA = math.radians(222)
PX, PZ = HX + (RS + RP) * math.cos(GA), HZ + (RS + RP) * math.sin(GA)
NX, NY, NZ, REACH = 72.0, -58.0, 38.0, 52.0          # nose: back plane, pivot y and z, pivot to lens
QUILT, PLUM, BED, NOSE, METAL = "#f5d8b4", "#74304a", "#7fb6dc", "#e4604c", "#b9b9b9"
AMBER = (0.90, 0.40, 0.14)
TPU = 1.21


# ---- the quilt ----------------------------------------------------------------------------------
def sq(v, n):
    return np.sign(v) * np.abs(v) ** (2.0 / n)


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@lru_cache(None)
def quilt_blank(N=340, K=60):
    """A closed roll: every section spans from the inner outline (the dent) to the outer one, slumped toward the floor."""
    th = np.linspace(0, 2 * math.pi, 4001)
    plan = lambda t: (-7.5 + 82.5 * sq(np.cos(t), 4.4), 105 * sq(np.sin(t), 4.4))
    ox, oy = plan(th)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ox), np.diff(oy)))])
    L = s[-1]
    t = np.interp(np.arange(N) * L / N, s, th)
    at = np.arange(N) * L / N
    ox, oy = plan(t)
    ix, iy = -17 + 52 * sq(np.cos(t), 11), 84.6 * sq(np.sin(t), 11)
    front, back = smooth(ox, 20, 70), smooth(-ox, 40, 86)
    puff = np.ones(N)
    for px, py in PINCH:                              # stitched-down creases, and the plump lobes between them
        k = int(np.argmin((ox - px) ** 2 + (oy - py) ** 2))
        d = np.abs(at - at[k])
        d = np.minimum(d, L - d)
        puff = np.minimum(puff, 1 - np.exp(-(d / 13.0) ** 0.9))
    top = 76 + 12 * back + 2 * front - 5 * front * np.exp(-(oy / 46.0) ** 2) + 11 * (puff - 0.8)
    low = 25 - 9 * front - 4 * back - 3 * (puff - 0.8)
    ux, uy = ox - ix, oy - iy
    ul = np.hypot(ux, uy)
    V = []
    for f in np.arange(K) * 2 * math.pi / K:
        a, h = 0.5 + 0.5 * sq(np.cos(f), 2.5), 0.5 + 0.5 * sq(np.sin(f), 2.3)
        out = a * (ul + 10 * (puff - 0.8)) - 6.5 * a * h ** 1.6 + 2.0 * a * math.sin(math.pi * h)
        V.append(np.stack([ix + ux / ul * out, iy + uy / ul * out, low + (top - low) * h], 1))
    V = np.stack(V, 1).reshape(-1, 3)
    far = np.hypot(V[:, 1] - NY, V[:, 2] - NZ)       # the wide dent the nose lives in, pressed in like a fist into a pillow
    wall = NX - 5.2 + 22 * smooth(far, REACH + 8, REACH + 52)
    V[:, 0] = np.where(V[:, 0] > 45, -3.0 * np.logaddexp(-V[:, 0] / 3.0, -wall / 3.0), V[:, 0])
    F = []
    for i in range(N):
        j = (i + 1) % N
        for k in range(K):
            q = (k + 1) % K
            a, b, c, d = i * K + k, j * K + k, j * K + q, i * K + q
            F += [(a, b, c), (a, c, d)]
    m = Manifold(Mesh(V.astype(np.float32), np.array(F, np.uint32)))
    if m.volume() < 0:
        m = Manifold(Mesh(V.astype(np.float32), np.array(F, np.uint32)[:, ::-1]))
    return m


PINCH = [(74, 36), (74, -30), (5, 105), (5, -105), (-90, 40), (-90, -40)]


def ell(c, r, seg=36):
    return Manifold.sphere(1.0, seg).scale(list(r)).translate(list(c))


def nose_blank(g=0.0):
    """Pivot at the origin, lens end up. g: grown all round, for the hollow it sleeps in."""
    hub, waist, tip = ell((3, 0, 0), (7 + g, 12.5 + g, 12.5 + g)), ell((4, 0, 22), (4.5 + g, 5.2 + g, 5.2 + g)), ell((5, 0, REACH - 8), (4.5 + g, 5.2 + g, 5.2 + g))
    return Manifold.batch_hull([hub, waist]) + Manifold.batch_hull([waist, tip])


def button(g=0.0):
    return ell((8, 0, REACH), (11 + g, 14.5 + g, 14.5 + g), 48)


def nose_at(m, a):
    return m.rotate([a, 0, 0]).translate([NX, NY, NZ])


def mount(g=0.0):
    return union([Manifold.batch_hull([cyl_x(NY + k, NZ, 56.5, 67.0 + g, 21 + 2 * g, 32) for k in (-3, 17)])])


@lru_cache(None)
def nose_sweep(g=1.5):
    """All the room the nose needs, turned about its pivot from -66 to 122 degrees."""
    rim = lambda x, z, a, b: [(z + (b + g) * math.cos(t), x + (a + g) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]
    CS = kit.CrossSection
    arm = CS.hull_points(rim(3, 0, 7, 12.5) + rim(4, 22, 4.5, 5.2)) + CS.hull_points(rim(4, 22, 4.5, 5.2) + rim(5, REACH - 8, 4.5, 5.2)) + CS.hull_points(rim(8, REACH, 11, 14.5))
    arm = arm ^ CS([[(0, -40), (90, -40), (90, 40), (0, 40)]])
    turn = arm.revolve(120, 188).rotate([0, 0, 114]).rotate([0, 90, 0])
    return union([turn] + [m.rotate([a, 0, 0]) for a in (-66, 122) for m in (nose_blank(g), button(g))])


@lru_cache(None)
def quilt():
    q = quilt_blank()
    q -= slab(116, 144.5, 16, 8, 51.5, -1, 0)                                      # the tub it is pulled over
    for x in AXLES:
        for sy in (1, -1):
            q -= cyl_y(x, R, *sorted((sy * 60, sy * (WY1 + 2.5))), 2 * R + 5, 64)     # room for the wheels
    q -= cyl_y(HX, HZ, -84.6, 84.6, 2 * 88.5, 120) ^ box(-90, HX, -90, 90, 49, 160)  # the phone's way up and down
    q -= cyl_y(HX, HZ, -84.6, 84.6, 2 * 14.6, 64) + box(HX, HX + 14, -84.6, 84.6, HZ, 100)     # the roller edge of the mattress
    q += box(11, 33, -86, -72.6, 53.2, 54.7) + box(-69, 33, 72.6, 86, 53.2, 54.7)      # flaps over the wheels: no finger meets a tyre
    q -= mount(0.6)
    q -= union([nose_sweep().translate([NX + k, NY, NZ]) for k in (0, 7, 14)])
    return q


@lru_cache(None)
def quilt_grams():
    """TPU: 1.2 mm of skin over a 7% sponge of infill."""
    q = quilt()
    return (q.surface_area() * 1.2 + q.volume() * 0.07) / 1000.0 * TPU


# ---- everything else ----------------------------------------------------------------------------
def gear(r, n, y0, y1, a0=0.0, a1=360.0, turn=0.0):
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4 * M, 64)
    t = kit.CrossSection([[(-1.15, -2.2), (1.15, -2.2), (0.6, 1.4), (-0.6, 1.4)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        g += t.rotate([0, 360.0 * i / n + turn, 0])
    if a1 - a0 < 359:
        pts = [(0, 0)] + [(2 * r * math.cos(math.radians(a)), 2 * r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 12 for k in range(13)]]
        g = g ^ kit.extrude_xz([pts], y0 - 1, y1 + 1) + cyl_y(0, 0, y0, y1, 14, 32)
    return g


@lru_cache(None)
def fixed():
    tub = slab(115, 143, 15, 12, 48, -1) - slab(110, 138, 12.5, 14, 60, -1)
    lid = slab(115, 143, 15, 47, 48.5, -1)
    slot = box(-21, 48, 64.4, 71.4, 19, 60)
    tub = tub + lid - slot - box(50, 60, NY - 8, NY + 24, NZ - 7, NZ + 7) - cyl_y(HX, HZ, -67.6, 60.6, 29, 48)
    for a, b in ((-71.4, -67.6), (60.6, 64.2)):                                      # posts that carry the hinge rod
        tub += hull([(HX + k * w, y, z) for k in (-1, 1) for y in (a, b) for w, z in ((9, 46), (5, 58), (2.5, 62))])
    tub -= cyl_y(HX, HZ, -80, 80, 4.2, 20)
    for x in AXLES:
        for sy in (1, -1):
            tub -= cyl_y(x, R, *sorted((sy * 60, sy * 80)), 4.0, 16) + box(x - 6.2, x + 6.2, *sorted((sy * 30, sy * 70.3)), R - 5.2, R + 5.2)
    servo = sketch.servo().rotate([0, 90, 0]).rotate([-90, 0, 0]).translate([54, NY + 5.6, NZ])
    out = [("tub", tub, PLUM, None), ("nose mount", mount() - box(40, 65.7, NY - 11, NY + 22.2, NZ - 6.4, NZ + 6.4) - cyl_x(NY, NZ, 60, 70, 7, 24), QUILT, None)]
    out.append(("battery", kit.battery_4aa().translate([-9, -34, 14.5]), "#444444", 105))
    out.append(("board", kit.board_pico().rotate([0, 0, 90]).translate([-12, -34, 31.5]), "#7a4a5a", 30))
    for x in AXLES:
        for sy in (1, -1):
            m, _ = kit.n20(x, R, sy, sy * 72.5)
            out.append(("motor", m, METAL, 18))
            a, b = sorted((sy * WY0, sy * WY1))
            out.append(("tyre", cyl_y(x, R, a, b, 2 * R, 72) - cyl_y(x, R, a - 1, b + 1, 2 * R - 11, 48), PLUM, 9))
            c0 = sorted((sy * (WY0 + 1), sy * (WY1 - 1)))
            dome = ell((x, sy * (WY1 - 3), R), (20, 5.0, 20)) ^ box(x - 30, x + 30, *sorted((sy * (WY1 - 3), sy * (WY1 + 3))), 0, 60)
            out.append(("hub", cyl_y(x, R, c0[0], c0[1], 2 * R - 11, 48) + dome - cyl_y(x, R, *sorted((sy * 70, sy * 83)), 3.2, 16), BED, 8))
    out.append(("hinge rod", cyl_y(HX, HZ, -71.4, 70.5, 4, 20), METAL, 14))
    out.append(("flip servo", sketch.servo().rotate([-90, 0, 0]).translate([PX - 5.6, 50, PZ]), "#3b5bdb", 13))
    out.append(("nose servo", servo, "#3b5bdb", 13))
    out.append(("camera board", kit.camera_board().translate([54, -26.6, 32]), "#7a4a5a", 8))
    return out


@lru_cache(None)
def tray_parts():
    """In the phone's own standing axes, hinge line at the origin."""
    plate = kit.rounded_rect(143, 76, 14).extrude(4.6).rotate([90, 0, 90]).translate([-6.6, 0, 47]) + (box(-6.6, -2, -56, 58, 0, 30) - cyl_y(0, 0, -68, 61, 26, 64)) + box(-6.6, -2, -3, 3, 0, 14)
    hinge = cyl_y(0, 0, -56, -40, 9, 24) + cyl_y(0, 0, 44, 60, 9, 24)
    pad = kit.rounded_rect(165, 78, 13).extrude(2).rotate([90, 0, 90]).translate([-2, 0, 46.5])
    sill = cyl_y(0, 0, -67, 60, 27, 64) - cyl_y(0, 0, -65, 58, 22.6, 48) + box(-3, 9, -67, 60, 5.5, 7.4) ^ cyl_y(0, 0, -67, 60, 27, 64)
    room = box(-0.01, 8.9, -90, 90, 7.4, 90)
    bump = box(-4.9, 0.5, -78.5, -41.2, 10.5, 82.5)
    step = box(-4.9, 0.5, -90, -41.2, 10.5, 90)
    rod = cyl_y(0, 0, -90, 90, 4.2, 20)
    return plate + hinge - bump - rod, pad - step, sill - room - plate - pad - bump - hinge - rod


@lru_cache(None)
def gears():
    return gear(RS, NS, 65.5, 70.5, 118, 222) - cyl_y(0, 0, 60, 80, 4.2, 20), gear(RP, NP, 65.7, 70.3)


def pose(up=0.0, nose=116.0, gaze=(0.0, 0.0), blink=0.0, smile=0.0, wide=0.0, curious=0.0, phone=1.0, lamp=0.0, **_):
    """up: 0 flat in the dent, 76 awake. nose: degrees from straight up, toward the robot's right. The rest is the face."""
    p = sketch.Pose()
    lean = 90.0 - up
    turn = lambda m: m.rotate([0, -lean, 0]).translate([HX, 0, HZ])
    p.add("quilt", quilt(), QUILT, grams=quilt_grams())
    for n, s, c, g in fixed():
        p.add(n, s, c, grams=g)
    big, small = gears()
    p.add("small gear", small.rotate([0, -up * 2 + 5, 0]).translate([PX, 0, PZ]), NOSE)
    p.add("quarter gear", turn(big), NOSE)
    plate, pad, sill = tray_parts()
    p.add("tray", turn(plate), BED)
    p.add("felt", turn(pad), BED, grams=4)
    p.add("roller", turn(sill), AMBER if lamp > 0.5 else BED)          # clear PETG over two warm LEDs in the tub
    p.parts[-1]["glow"] = lamp > 0.5
    bed = slab(86, 145, 12, 48.6, 49.6, -20) - box(-20, 50, 60, 75, 40, 60) - box(4, 50, -90, 90, 40, 60)
    p.add("bed floor", bed, BED, grams=5)
    if phone > 0.5:
        mood = "happy" if smile > 0.5 else "wide" if wide > 0.5 else "curious" if curious > 0.5 else "open"
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([0, 81.7, 46.5])), sideways=True, gaze=gaze, blink=blink, mood=mood, big=1.45)
    ball = button()
    p.add("nose arm", nose_at(nose_blank() - ball, nose), PLUM)
    p.add("nose", nose_at(ball - cyl_x(0, -REACH, 16.5, 30, 7.4, 32).scale([1, 1, -1]), nose), NOSE)
    p.add("lens", nose_at(cyl_x(0, 0, 16.6, 17.6, 7.2, 32).translate([0, 0, REACH]), nose), "#101012", grams=2)
    p.touch(*[(x, y) for x in AXLES for y in (79, -79)])
    return p


def _eye(nose=116.0, **_):
    a = math.radians(nose)
    return {"cam": ((NX + 18.5, NY - REACH * math.sin(a), NZ + REACH * math.cos(a)), (1, 0, 0), 30.0)}


EXTRA_EYES = _eye
ROLE = "both"
DRIVE = dict(motors=4, stall=1.15, rpm=390, radius=R, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(nose=-62, phone=0), hide=dict(nose=116), low_look=dict(nose=116, phone=0), peek=dict(nose=90, phone=0), high_look=dict(nose=0, phone=0), push=dict(nose=-62, phone=0))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")
SHOTS = [("Awake, more or less", dict(up=74, blink=0.5, curious=1, gaze=(-0.25, 0.1), nose=-62)),
         ("Five more minutes", dict(up=34, blink=0.62, gaze=(-0.5, 0.4), nose=60)),
         ("Flat out, and hiding: light off", dict(up=0, blink=0.93, nose=116)),
         ("Phone in your hand: the light left on", dict(up=0, nose=-62, phone=0, lamp=1)),
         ("Found! Pleased after all", dict(up=80, smile=1, nose=-62))]
DEEP = dict(up=0, nose=116, blink=0.94, lamp=1)            # fast asleep
CLIP = [
    (0.00, DEEP), (0.65, dict(up=4.5, nose=108, blink=0.94, lamp=1)), (1.25, DEEP), (1.45, DEEP),                                   # breathing
    (1.75, dict(up=27, nose=112, blink=0.6, gaze=(0.0, 0.3))), (2.00, dict(up=27, nose=112, blink=0.6, gaze=(0.9, 0.3))),    # who is there?
    (2.15, dict(up=27, nose=112, blink=0.6, gaze=(0.9, 0.3))), (2.45, dict(up=29, nose=112, blink=0.5, gaze=(-0.9, 0.3))),
    (2.65, dict(up=29, nose=112, blink=0.5, gaze=(-0.9, 0.3))), (2.85, dict(up=27, nose=112, blink=0.94)),                   # nobody. good
    (3.10, dict(up=0, nose=118, blink=0.94)), (3.20, dict(up=3, nose=114, blink=0.94)), (3.30, dict(DEEP, lamp=0)), (3.56, dict(DEEP, lamp=0)),          # flop
    (4.02, dict(up=84, nose=-30, wide=1, gaze=(0, 0.3))), (4.17, dict(up=72, nose=-55, wide=1)), (4.30, dict(up=77, nose=-62, wide=1)),   # oh. you
    (4.40, dict(up=77, nose=-62)), (4.65, dict(up=28, nose=0, blink=0.75)), (4.80, dict(up=23, nose=-32, blink=0.75)),     # rubs an eye
    (4.95, dict(up=28, nose=0, blink=0.75)), (5.10, dict(up=23, nose=-32, blink=0.75)),
    (5.36, dict(up=80, nose=-62, smile=0)), (5.40, dict(up=80, nose=-62, smile=1)), (5.52, dict(up=76, nose=-62, smile=1, yaw=5)),   # hello
    (5.70, dict(up=80, nose=-62, smile=1, yaw=-5)), (5.90, dict(up=76, nose=-62, smile=1)), (5.95, dict(up=76, nose=-62, blink=0.35)),
    (6.85, dict(up=46, nose=20, blink=0.72, yaw=366)), (6.97, dict(up=44, nose=60, blink=0.8, yaw=354)), (7.10, dict(up=44, nose=80, blink=0.9, yaw=360)),   # once round
    (7.35, dict(up=0, nose=118, blink=0.94, yaw=360)), (7.45, dict(up=5, nose=112, blink=0.94, yaw=360, lamp=1)), (7.60, dict(DEEP, yaw=360)), (7.80, dict(DEEP, yaw=360))]
VIEW, CLIP_VIEW = (-30, 20), (-14, 13)
