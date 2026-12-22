"""Jammy, the scamp. It carries its own wall to hide behind: a full round belly whose soft rolled lip runs from a high
right shoulder down to a low left one, so when the phone comes up slowly ONE eye shows first."""
import math
import numpy as np
import sketch, kit
from kit import Manifold, box, cyl_x, cyl_y, cyl_z

TEAM, NAME, TAGLINE = "Team C, the scamp", "Jammy", "It brings its own wall to peep over: one eye first, then the lot"
LOOK = "cozy"

JAM, CUSTARD, CHOC, SKY, CORK = "#c4324e", "#f7d892", "#4b2c25", "#4aa3df", "#c28a55"
RF, RR, XF, XR = 33.0, 22.4, 37.0, -38.0           # wheels: big in front (75:1), small behind (50:1), same speed at the rim
TY = 72.0                                          # middle of the tread, from the centre line
HX, HZ = 3.0, 70.0                                 # hinge line of the phone
M, NS, NP = 1.5, 32, 16                            # gear module, teeth of the full big gear and of the small one: 2 to 1
RS, RP = M * NS / 2, M * NP / 2
GA = math.radians(222)
PX, PZ = HX + (RS + RP) * math.cos(GA), HZ + (RS + RP) * math.sin(GA)
NX, NY, NZ, TILT, ARM = 66.0, -36.0, 56.0, 16.0, 50.0   # nose: pivot, how far its axis leans up, length
LOW, HIGH = 80.0, 95.0                             # the wave: height of the lip's middle line, left and right
RIM = 6.0


# ---- the body: one full, soft shape, measured by height ---------------------------------------------
def front(z):
    return 78 - 38 * ((z - 30) / 66.0) ** 2 if z > 30 else 78 - 20 * ((30 - z) / 20.0) ** 2


def back(z):
    return -63 + 26 * (max(0.0, z - 34) / 32.0) ** 2.6 if z > 30 else -63 + 10 * ((30 - z) / 20.0) ** 2


def half(z):
    return 61 - 6 * max(0.0, (z - 45) / 51.0) ** 2 if z > 30 else 61 - 12 * ((30 - z) / 20.0) ** 2


Q, QB = 3.0, 4.5                                   # how square the plan is, front and back: 2 an ellipse, 9 a box


def side(x, z, inset=3.0):
    """Half width of the body at x and height z."""
    f = front(z) - inset if x > 0 else -back(z) - inset
    q = Q if x > 0 else QB
    return (half(z) - inset) * max(1 - min(abs(x) / f, 1.0) ** q, 0.0) ** (1 / q)


def ring(z, inset=0.0, n=80):
    f, b, h = front(z) - inset, back(z) + inset, half(z) - inset
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        q = Q if c > 0 else QB
        x, y = math.copysign(abs(c) ** (2 / q), c), math.copysign(abs(s) ** (2 / q), s)
        out.append((x * (f if x > 0 else max(-b, 4.0)), y * h, z))
    return out


def blob(inset=0.0, z0=10.0, z1=104.0):
    return kit.hull([p for z in np.linspace(z0 + inset, z1, 26) for p in ring(z, inset)])


def lip(y):
    """Height of the lip's middle line across the robot: low on its left, high on its right."""
    u = min(max((44 - y) / 88.0, 0.0), 1.0)
    return LOW + (HIGH - LOW) * u * u * (3 - 2 * u)


def lip_x(y):
    z, q = lip(y), Q
    return front(z) * max(1 - abs(y / half(z)) ** q, 0.0) ** (1 / q)


def ball(r, x, y, z, seg=28):
    return Manifold.sphere(r, seg).translate([x, y, z])


def tube(pts, r, seg=20):
    s = [ball(r if np.isscalar(r) else r[i], *p, seg) for i, p in enumerate(pts)]
    return kit.union([Manifold.batch_hull([a, b]) for a, b in zip(s, s[1:])])


def wave():
    """What is cut away above the wave: a sill that falls back toward the phone."""
    ys, cut = np.linspace(-70, 70, 29), []

    def sl(y):
        zl, xl = lip(y), max(lip_x(y), 24.0)
        k = 0.35
        z = lambda x: zl + 1 - k * (xl - x)
        return [(18, y, z(18)), (130, y, z(130)), (130, y, 260), (18, y, 260)]
    for a, b in zip(ys, ys[1:]):
        cut.append(kit.hull(sl(a) + sl(b)))
    return kit.union(cut)


def nose_place(nose, m):
    return m.rotate([nose, 0, 0]).rotate([0, -TILT, 0]).translate([NX, NY, NZ])


def arm_solid(grow=0.0):
    """A flat, tapering arm in the body's own colour: at rest it lies in its groove and only the button shows."""
    a = [ball(1.0, x, 0, 0, 20).scale([3.6 + grow, 9.0 + grow, 9.0 + grow]) for x in (0,)]
    b = ball(1.0, 0, 0, 0, 20).scale([3.4 + grow, 5.0 + grow, 5.0 + grow]).translate([3.5, 0, ARM])
    return Manifold.batch_hull(a + [b])


def button(grow=0.0):
    return ball(12.5 + grow, 12.5, 0, ARM, 48)


def nose_eye(nose):
    """Middle of the lens and where it looks."""
    a, t = math.radians(nose), math.radians(TILT)
    x, y, z = 12.5 + 12.5, -ARM * math.sin(a), ARM * math.cos(a)
    return (NX + x * math.cos(t) - z * math.sin(t), NY + y, NZ + x * math.sin(t) + z * math.cos(t)), (math.cos(t), 0.0, math.sin(t))


def swept(a, b):
    """Everything the nose passes through between its two stops: a turned shape, cut to a slice of pie, plus both ends."""
    ball_ = [(ARM + (12.5 + b) * math.cos(t), 12.5 + (12.5 + b) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 65)[:-1]]
    prof = kit.CrossSection([[(0, -3.6 - a), (ARM, 0.1 - a), (ARM, 30), (0, 30)]]) + kit.CrossSection([ball_]) + kit.CrossSection([[(ARM - 12.5 - b, 12.5), (ARM + 12.5 + b, 12.5), (ARM + 12.5 + b, 60), (ARM - 12.5 - b, 60)]])
    turn = prof.revolve(120).rotate([0, 90, 0])              # its axis now lies along the nose's own axis
    at = lambda n: (-90 * math.sin(math.radians(n)), 90 * math.cos(math.radians(n)))
    pie = kit.union([kit.CrossSection.hull_points([(0.0, 0.0), at(n), at(n + 27)]).extrude(140) for n in np.linspace(-71, 91, 13)]).rotate([90, 0, 90]).translate([-60, 0, 0])
    ends = [m.rotate([n, 0, 0]) for n in (-71, 118) for m in (arm_solid(a), button(b))]
    return nose_place(0, (turn ^ pie) + kit.union(ends))


def rim_path():
    """The rolled edge, one closed line: over the wave in front, down to the hinge at the sides, round the back."""
    front_ = []
    for a in np.linspace(80, -80, 45):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        y = math.copysign(abs(sn) ** (2 / Q), sn)
        z = lip(y * 58)
        front_.append((max((front(z) - 3) * abs(c) ** (2 / Q), 30.0), y * (half(z) - 3), z))

    def flank(s):
        z0, out = front_[0 if s > 0 else -1][2], []
        for x, z in ((29.5, z0 - 7), (28.6, 74.0), (27.0, 64.0)):
            if z < z0 - 3:
                out.append((x, z))
        for a in np.linspace(62, -50, 13):                     # a saddle round the hinge, so the phone's edge can swing through
            out.append((HX + 25.4 * math.sin(math.radians(a)), HZ - 25.4 * math.cos(math.radians(a))))
        return [(x, s * (side(x, z) - 1.0), z) for x, z in out]
    rear = []
    for a in np.linspace(112, 248, 33):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        z = 64.3                                   # high enough for the phone to come down on it, softly
        rear.append(((back(61.5) + 3) * abs(c) ** (2 / QB), math.copysign(abs(sn) ** (2 / QB), sn) * (half(z) - 3), z))
    left, right = flank(1), flank(-1)
    path = np.array(front_ + right + rear[::-1] + left[::-1] + front_[:1])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    n = int(d[-1] / 3.5)                           # even steps, then round the corners off a little
    q = np.stack([np.interp(np.linspace(0, d[-1], n, endpoint=False), d, path[:, k]) for k in range(3)], axis=1)
    for _ in range(3):
        q = 0.25 * np.roll(q, 1, axis=0) + 0.5 * q + 0.25 * np.roll(q, -1, axis=0)
    return [tuple(v) for v in q] + [tuple(q[0])]


def _build():
    scoop = lambda r: cyl_y(HX, HZ, -90, 90, 2 * r, 72)
    cut = wave() + box(-90, 23.5, -90, 90, 61, 260) + scoop(20)
    shell = blob() - cut
    roof = wave().translate([0, 0, -3.2]) + scoop(23) + box(-90, 26.5, -90, 90, 58, 260)
    env = swept(1.3, 1.6)                          # the groove the arm and its button need, all the way round
    env3 = swept(4.8, 5.1)
    inner = blob(3.0) - roof - env3
    body = shell - inner
    for y in (-39.2, 55.5):                        # two ears that carry the hinge pin
        body += Manifold.batch_hull([cyl_y(HX, HZ, y - 2, y + 2, 8.4, 32), box(HX - 15, HX + 2, y - 2, y + 2, 48, 50)])
    body -= box(PX - 14, HX + 27, 39.4, 46, PZ - 13.5, 90)                       # room for the quarter gear
    for x, r in ((XF, RF), (XR, RR)):
        for s in (1, -1):
            body -= cyl_y(x, r, *sorted((s * 50, s * 70)), 8, 24)
            body -= box(x - 6.4, x + 6.4, *sorted((s * 20, s * 56.4)), r - 5.4, r + 5.4)
    body = body - env - nose_place(0, (box(-40, -14, -11.5, 22.5, -6.8, 6.8) ^ box(-60, -14, -60, 60, -60, 60)) + cyl_x(0, 0, -16, 0, 7, 24))
    body = body - kit.union([cyl_x(y, z, 40, 90, d, 20) for y, z, d in FRECKLES + [(29, 36, 5.8)]])
    body += kit.studs(3, 8, 60.9, -27, -3)[0]
    rim = tube(rim_path(), RIM, 24) - env
    return (body - rim).refine_to_length(1.8), rim # small faces, only so that the pictures shade evenly


FRECKLES = [(18, 52, 3.4), (26, 57, 3.0), (33, 50, 3.6), (25, 45, 3.0), (40, 56, 2.8), (39, 44, 3.0), (14, 60, 2.6)]
_CACHE = {}


def parts():
    if not _CACHE:
        _CACHE["body"], _CACHE["rim"] = _build()
        _CACHE["arm"] = arm_solid() - cyl_x(0, 0, -20, -1, 6, 24) - button(0.01)
        _CACHE["button"] = button() - cyl_x(0, ARM, 22.4, 34, 10.2, 36)
        for n, r in (("F", RF), ("R", RR)):
            _CACHE["tyre" + n], _CACHE["hub" + n] = wheel(r, 17.0 if n == "F" else 15.0)
    return _CACHE


def turned(pts):
    """A shape turned on the axle: pts = (radius, distance outward). Outward ends up as +y."""
    return kit.CrossSection([pts]).revolve(72).rotate([-90, 0, 0])


def wheel(r, w):
    """A fat balloon tyre and a domed hub. Middle of the tread on the origin, outside toward +y."""
    ri = r * 0.60
    sec = [(ri, -w / 2 + 2)] + [(ri + (r - ri) * max(math.sin(a), 0) ** 0.62, -math.cos(a) * w / 2) for a in np.linspace(0.18, math.pi - 0.18, 25)] + [(ri, w / 2 - 2)]
    tyre = turned(sec)
    dome = [(0, -w / 2 + 2), (ri - 0.2, -w / 2 + 2), (ri - 0.2, w / 2 - 2)] + [(ri * math.cos(a), w / 2 - 2 + 5.0 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 14)]
    hub = turned(dome) - cyl_y(0, 0, -20, w / 2 - 3, 3.2, 16)
    hub += cyl_y(0, 0, -10.5 if r == RF else -12, -w / 2 + 3, 10, 24) - cyl_y(0, 0, -20, 0, 3.2, 16)
    for k in range(5):                             # five finger-tip scoops: grip to press the wheel on, and you see it turn
        a = 2 * math.pi * k / 5
        hub -= ball(ri * 0.27, ri * 0.60 * math.cos(a), w / 2 + 4.0, ri * 0.60 * math.sin(a), 24)
    return tyre, hub


def gear(r, n, y0, y1, a0=0.0, a1=360.0):
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4 * M, 64)
    t = kit.CrossSection([[(-1.15, -2.2), (1.15, -2.2), (0.6, 1.4), (-0.6, 1.4)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        g += t.rotate([0, 360.0 * i / n, 0])
    if a1 - a0 < 359:
        pts = [(0, 0)] + [(2 * r * math.cos(math.radians(a)), 2 * r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 12 for k in range(13)]]
        g = g ^ kit.extrude_xz([pts], y0 - 1, y1 + 1) + cyl_y(0, 0, y0, y1, 14, 32)
    return g


def pose(up=0.0, nose=-66.0, gaze=(0.0, 0.0), blink=0.0, wink=0.0, happy=0.0, curious=0.0, wide=0.0, sleepy=0.0, phone=1.0, left=0.0, right=0.0, glow=0.0, **_):
    """up: 0 phone flat, 76 phone up. nose: degrees from straight up, toward the robot's right. left, right: mm rolled by the wheels."""
    p, c = sketch.Pose(), parts()
    lean = 90.0 - up
    p.add("body", c["body"], JAM)
    p.add("lip", c["rim"], CUSTARD)
    for x, r, n in ((XF, RF, "F"), (XR, RR, "R")):
        for s, run in ((1, left), (-1, right)):
            put = lambda m: (m if s > 0 else m.mirror([0, 1, 0])).rotate([0, math.degrees(run / r), 0]).translate([x, s * TY, r])
            p.add("tyre", put(c["tyre" + n]), CHOC)
            p.add("hub", put(c["hub" + n]), CUSTARD)
            m, _e = kit.n20(x, r, s, s * (59 if n == "F" else 58))
            p.add("motor", m, "#b9b9b9", grams=18)
    p.add("steel plate", box(-47, 9, -42, 42, 13.4, 16.6), "#8a8f96", grams=121)
    p.add("battery", kit.battery_4aa().translate([-1, 0, 17]), "#444444", grams=105)
    p.add("board", kit.board_pico().rotate([0, 0, 90]).translate([-23.2, -18.6, 34]), "#2f7d4f", grams=30)
    p.add("camera board", kit.camera_board().translate([54, -3, 56]), "#2f7d4f", grams=6)
    for y in (-14, 14):
        p.add("motor driver", kit.motor_driver().translate([48, y, 15]), "#7a3fa0", grams=2)
    p.add("loudspeaker", box(49, 54, 18, 44, 40, 60), "#222222", grams=6)
    p.add("flip servo", sketch.servo().rotate([-90, 0, 0]).translate([PX - 5.6, 24, PZ]), "#3b5bdb", grams=13)
    p.add("small gear", gear(RP, NP, 40.2, 45).rotate([0, -up * 2 + 5, 0]).translate([PX, 0, PZ]), CUSTARD)
    turn = lambda m: m.rotate([0, -lean, 0]).translate([HX, 0, HZ])
    p.add("quarter gear", turn(gear(RS, NS, 40, 45, 118, 222) - box(4.4, 60, 0, 60, -60, 90)), CUSTARD)
    # the tray: phone's back lies on local x = 5, its lower long edge on local z = -8
    plate = kit.rounded_rect(74, 62, 24).extrude(2.6).rotate([90, 0, 90]).translate([1.4, 0, 27])
    plate -= kit.rounded_rect(40, 28, 13).extrude(9).rotate([90, 0, 90]).translate([-2, 0, 27])
    pin = cyl_y(0, 0, -36.8, 53, 6, 24) + kit.hull([(x, y, z) for x in (-2, 3) for y in (-34, 34) for z in (-2, 4)])
    p.add("tray", turn(plate + pin), JAM)
    cup = lambda y, w: Manifold.batch_hull([cyl_x(y + q, -5.6, 1.4, 16.6, 10, 24) for q in (-w, w)]) - box(5, 14.15, y - 30, y + 30, -8.2, 5) - box(-5, 30, y - 30, y + 30, -4.5, 5)
    claw = Manifold.batch_hull([cyl_x(q, 67, 1.4, 16.6, 10, 24) for q in (-5, 5)]) - box(5, 14.15, -30, 30, 50, 70.2) - box(4, 30, -30, 30, 50, 67.5)
    p.add("soft cups", turn(cup(-24, 5) + cup(24, 5) + claw), CUSTARD)
    p.add("cork pad", turn((kit.rounded_rect(72, 58, 22) - kit.rounded_rect(44, 32, 15)).extrude(0.9).rotate([90, 0, 90]).translate([4.0, 0, 27])), CORK, grams=3)
    if phone > 0.5:
        mood = "happy" if happy > 0.5 else "curious" if curious > 0.5 else "wide" if wide > 0.5 else "sleepy" if sleepy > 0.5 else "open"
        place = lambda m: turn(m.rotate([90, 0, 0]).translate([5, 81.7, 31]))
        p.phone(place, sideways=True, gaze=gaze, blink=blink, mood=mood, big=1.45)
        if wink > 0.5:                             # one eye squeezed into a smile (its left), the other wide open
            q = sketch.Pose()
            q.phone(place, sideways=True, gaze=(gaze[0], gaze[1] - 0.35), blink=0.3, mood="happy", big=1.45)
            keep = lambda m, s: m ^ box(-300, 300, *sorted((0, s * 300)), -300, 400)
            p.parts[-1]["solid"] = keep(p.parts[-1]["solid"], -1) + keep(q.parts[-1]["solid"], 1)
        if up < 4:                                 # lying down means screen dark: nothing glows while it hides
            p.parts.pop()
    on = lambda m: nose_place(nose, m)
    p.add("nose arm", on(c["arm"]), JAM)
    p.add("nose button", on(c["button"]), SKY)
    p.add("light ring", on(cyl_x(0, ARM, 22.4, 23.9, 10.0, 36) - cyl_x(0, ARM, 22, 26, 6.8, 36)), "#fff0c0" if glow > 0.5 else SKY, grams=1)
    p.parts[-1]["glow"] = glow > 0.5
    p.add("lens", on(cyl_x(0, ARM, 22.4, 24.5, 6.6, 32)), "#101012", grams=2)
    p.add("nose servo", nose_place(0, sketch.servo().rotate([0, 0, -90]).rotate([0, 90, 0]).translate([-26, 5.6, 0])), "#3b5bdb", grams=10)
    p.add("distance sensor", cyl_x(29, 36, 66, 71, 5.5, 24), "#1a1a1e", grams=2)
    p.touch((XF, TY), (XF, -TY), (XR, TY), (XR, -TY))
    return p


EXTRA_EYES = lambda nose=-66.0, **_: {"cam": (*nose_eye(nose), 30.0)}
ROLE = "both"
# front pair 75:1 (320 rpm, 1.12 kg cm at 4.8 V) on 66 mm wheels, rear pair 50:1 (472 rpm, 0.69) on 45 mm wheels: 1.11 m/s both.
# 0.69 on the small wheel pushes like 1.02 on the big one, so the average, seen at the big wheel, is 1.07.
DRIVE = dict(motors=4, stall=1.07, rpm=320, radius=RF, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(up=0, nose=0, phone=0), hide=dict(up=0, nose=-66), low_look=dict(up=0, nose=112, phone=0), peek=dict(up=0, nose=90, phone=0),
             high_look=dict(up=0, nose=0, phone=0), push=dict(up=0, nose=0, phone=0))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")
SHOTS = [("Awake: hello. It was not me", dict(up=76, nose=-66, happy=1, gaze=(0.1, 0.5))),
         ("Peeping over its own wall, one eye first", dict(up=18, nose=-66, curious=1, gaze=(0.2, 1.0), yaw=-20)),
         ("Flat, light off, hiding", dict(up=0, nose=-66)),
         ("Phone in your hand: the nose is the face", dict(up=0, nose=-14, phone=0, glow=1)),
         ("Best expression: the wink", dict(up=76, nose=-52, wink=1, gaze=(0.2, 0.7), yaw=-10))]
# timing kept inside what the servos can do: flip servo under 520 deg/s, nose under 400 (an MG90S does about 600 unloaded)
_K = [(0.0, {}), (0.4, {}),
      (0.7, dict(nose=-18)), (0.95, {}), (1.2, dict(nose=14)), (1.4, {}),                                      # periscope: anyone there?
      (1.75, dict(nose=-66)), (1.8, dict(curious=1, gaze=(0, 1))), (2.35, dict(up=25)),                        # one eye, slowly
      (2.6, dict(gaze=(1, 1))), (2.85, {}), (3.1, dict(gaze=(-0.6, 1))), (3.3, {}),
      (3.34, dict(curious=0, wide=1, gaze=(0, 1), up=28)), (3.5, {}),                                          # caught!
      (3.7, dict(up=0, x=-10, nose=-70)), (3.72, dict(wide=0)), (4.2, {}),                                     # gone. nothing here
      (4.5, dict(nose=-30)), (4.75, {}),                                                                       # one slow nose
      (4.95, dict(nose=-70, x=-14)), (4.97, dict(happy=1, gaze=(0, 0.5))),
      (5.5, dict(up=85, x=6)), (5.63, dict(up=71, x=2)), (5.77, dict(up=77, nose=-46)),                        # ta-da
      (5.95, dict(yaw=15, nose=-66)), (6.15, dict(yaw=-15, nose=-46)), (6.35, dict(yaw=15, nose=-66)), (6.55, dict(yaw=0, nose=-48, x=0)),  # terrible winner
      (6.6, dict(happy=0)), (6.7, dict(wink=1.0, yaw=-5)), (7.05, {}), (7.12, dict(wink=0.0)), (7.25, {}),     # we are friends, yes?
      (7.7, dict(up=0, nose=-66, yaw=0, gaze=(0, 0))), (8.0, {})]


def _clip():
    """Carry every joint on from key to key, and roll the wheels as far as the robot moves."""
    now, out = dict(up=0.0, nose=-66.0, gaze=(0.0, 0.0), curious=0.0, wide=0.0, happy=0.0, wink=0.0, x=0.0, yaw=0.0), []
    for t, d in _K:
        now = dict(now, **d)
        s = math.radians(now["yaw"]) * TY
        out.append((t, dict(now, left=now["x"] - s, right=now["x"] + s)))
    return out


CLIP = _clip()
VIEW, CLIP_VIEW = (-24, 9), (-9, 6)
