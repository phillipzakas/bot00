"""Pronto, the eager one: a plump body caught in the moment before it springs, high round rump, low chest, nose first."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_x, cyl_y, slab

TEAM, NAME, TAGLINE = "Team A", "Pronto", "The eager one: always in the moment just before the jump. (Pronto: \"ready\", and how Italians answer the phone)"
LOOK = "cozy"
# ---- where things are (mm)
RR, RF = 40.0, 27.0                                # rear and front wheel radius; 75:1 behind and 50:1 in front give the same ground speed
XR, XF, YR, YF = -42.0, 42.0, 72.0, 58.0           # axles, and the outer faces of the body behind and in front
HX, HZ, REST = 13.0, 75.0, 14.0                    # hinge line; the phone rests leaning 14 degrees forward, never quite flat
M, NS, NP = 1.5, 32, 16                            # quarter gear on the tray, small gear on the servo, 2 to 1
RS, RP = M * NS / 2, M * NP / 2
PIN = 246                                          # where the small gear sits as seen from the hinge, degrees
A = math.radians(PIN)
PX, PZ = HX + (RS + RP) * math.cos(A), HZ + (RS + RP) * math.sin(A)
GY0, GY1 = 47.0, 52.0
NZ, ARM = 36.0, 57.0                               # nose axis height, and from it to the lens
SUN, CREAM, BERRY, SKY, DARK = "#ffbe2e", "#fff1da", "#8e2748", "#58aef0", "#2b2422"


def ell(cx, cz, r, y, p, off=0.0, n=40, k=17):
    """Points of a fat, soft-ended drum lying across the robot: round seen from the side, full seen from the front."""
    out = []
    for t in np.sin(np.linspace(-math.pi / 2, math.pi / 2, k)):
        f = (1 - abs(t) ** p) ** (1 / p)
        out += [(cx + (r - off) * f * math.cos(a), t * (y - off), cz + (r - off) * f * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    return out


def bean(off=0.0):
    b = kit.hull(ell(-31, 53, 40, YR, 3.0, off) + ell(46, 36, 24, YF, 2.6, off))
    for s in (1, -1):                              # room for the front wheels
        b -= cyl_y(XF, RF, *sorted((s * (YF - off), s * 90)), 2 * RF + 7 + 2 * off, 64)
    return b


def ring(r, w, inner):
    """A balloon tyre lying on its side about the y axis: a revolved egg-shaped profile, w wide."""
    b = (r - inner) / 2.0
    pts = [(inner + b + b * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), w / 2 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
    return kit.CrossSection([pts]).revolve(72).rotate([90, 0, 0])


def hub(r, w, sy, holes):
    """A dished cap: a slice of a big ball, with four holes like a shirt button, which show it turning."""
    R = (r * r + 36.0) / 12.0
    cap = kit.Manifold.sphere(R, 96).translate([0, -(R - 6), 0]) ^ box(-r, r, 0, 8, -r, r)
    cap = (cap + cyl_y(0, 0, -w * 0.3, 0.2, 2 * r, 64)).translate([0, w * 0.22, 0])
    cap += cyl_y(0, 0, -w * 0.5 - 0.9, 0, 13, 32)
    for i in range(holes):
        a = 2 * math.pi * (i + 0.5) / holes
        cap -= cyl_y(0.36 * r * math.cos(a), 0.36 * r * math.sin(a), -w * 0.5, 40, 0.27 * r, 28)
    cap -= cyl_y(0, 0, -40, 0, 3.2, 16)
    return cap if sy > 0 else cap.mirror([0, 1, 0])


def gear(r, n, y0, y1, a0=0.0, a1=360.0):
    """Plain straight teeth, for looks and clearances only (from the round 4 layout)."""
    g = cyl_y(0, 0, y0, y1, 2 * r - 2.4 * M, 64)
    t = kit.CrossSection([[(-1.15, -2.2), (1.15, -2.2), (0.6, 1.4), (-0.6, 1.4)]]).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, r])
    for i in range(n):
        g += t.rotate([0, 360.0 * i / n, 0])
    if a1 - a0 < 359:
        pts = [(0, 0)] + [(2 * r * math.cos(math.radians(a)), 2 * r * math.sin(math.radians(a))) for a in [a0 + (a1 - a0) * k / 12 for k in range(13)]]
        g = g ^ kit.extrude_xz([pts], y0 - 1, y1 + 1) + cyl_y(0, 0, y0, y1, 14, 32)
    return g


def turn(m, up):
    """From the tray's own axes (screen toward +x, hinge at the origin, phone upward) to the robot, tray up by so many degrees."""
    return m.rotate([0, up - 90.0, 0]).translate([HX, 0, HZ])


def above(d):
    """Everything above the cradle plane: d mm from the hinge line, square to the resting tray."""
    return turn(box(d, 200, -150, 150, -4.8, 200), REST)


def back(off=0.0):
    """The tray's rounded back, in the tray's own axes: it nests in a matching hollow in the rump."""
    v = []
    for t in np.linspace(0, math.pi / 2, 8):
        k, x = 19 * (1 - math.cos(t)), -5.4 - (8.6 + off) * math.sin(t)
        m = kit.rounded_rect(80 - 2 * k + 2 * off, 142 - 2 * k + 2 * off, 27 - k * 0.4).extrude(0.3).rotate([0, -90, 0]).translate([x, 0, 43])
        v.append(np.asarray(m.to_mesh().vert_properties)[:, :3])
    return kit.hull(np.vstack(v))


_fixed = {}


def fixed():
    """The parts that never move, made once."""
    if _fixed:
        return _fixed
    motors = [kit.n20(XR, RR, s, s * YR)[0] for s in (1, -1)] + [kit.n20(XF, RF, s, s * YF)[0] for s in (1, -1)]
    room = kit.union([box(XR - 6.5, XR + 6.5, *sorted((s * (YR - 38), s * (YR - 2.7))), RR - 5.5, RR + 5.5) + cyl_y(XR, RR, *sorted((s * 60, s * 80)), 5, 20) for s in (1, -1)]
                     + [box(XF - 6.5, XF + 6.5, *sorted((s * (YF - 38), s * (YF - 2.7))), RF - 5.5, RF + 5.5) + cyl_y(XF, RF, *sorted((s * 48, s * 66)), 5, 20) for s in (1, -1)])
    nose_servo = sketch.servo().rotate([0, 90, 0]).rotate([90, 0, 0]).translate([52, 5.6, NZ])
    flip = sketch.servo().rotate([-90, 0, 0]).translate([PX - 5.6, 31, PZ])
    full = bean() ^ box(-200, 200, -200, 200, 13, 200)
    shell = full - bean(2.6)
    deck = (full ^ turn(box(-11.8, -9.2, -150, 150, -4.8, 200), REST)) - turn(back(0.8), REST)
    body = (shell - above(-9.2)) - turn(back(0.8), REST) + deck + ((full ^ turn(back(3.2), REST)) - turn(back(0.8), REST) - above(-9.2))
    body += box(-60, 60, -52, 52, 13, 15.5) ^ bean()
    slot = turn(cyl_y(0, 0, GY0 - 1.5, GY1 + 1.5, 2 * RS + 5, 48), 0) + box(HX - 30, HX + 9, GY0 - 1.5, GY1 + 1.5, HZ - 14, HZ + 20)
    axle = cyl_y(HX, HZ, -47.5, 54, 11.5, 32)
    body = body - slot - axle - room - cyl_x(0, NZ, 60, 80, 9, 24) - box(50.5, 60.5, -11.2, 22.4, NZ - 6.8, NZ + 6.8) - box(60, 64, -6.4, 17.6, NZ - 6.8, NZ + 6.8) - box(50, 80, -4.5, 4.5, 50, 52.5)
    split = kit.extrude_xz([[(-90, 0), (90, 0), (90, 33), (-90, 55)]], -120, 120)
    eyes = {y: (bean(-0.6) - bean(1.5)) ^ cyl_x(y, 25, 40, 90, 6, 32) for y in (-30, 30)}
    pad = turn(kit.rounded_rect(47, 109, 22).extrude(1.0).rotate([0, -90, 0]).translate([-14.0, 0, 43]), REST) - turn(back(), REST)
    facet = lambda m: m.rotate([0, -72, 0]).translate([-31, 0, 53])
    body = body - facet(box(-8.5, 8.5, -33, 33, 38.0, 50)) + (full ^ facet(box(-9.5, 9.5, -34, 34, 35.6, 38.0))) + facet(kit.studs(2, 8, 38.0)[0])
    for e in eyes.values():
        body -= e
    _fixed.update(eyes=eyes, pad=pad, motors=motors, upper=body - split, tub=body ^ split, nose_servo=nose_servo, flip=flip)
    return _fixed


def turn_plate():
    return kit.rounded_rect(78, 140, 26).extrude(2.2).rotate([0, -90, 0]).translate([-5.4, 0, 43])


def pose(up=80.0, nose=0.0, gaze=(0.0, 0.0), blink=0.0, joy=0.0, mood="open", big=1.6, phone=1.0, glow=1.0, wl=0.0, wr=0.0,
         wide=0.0, curious=0.0, rock=0.0, rx=0.0, ry=0.0, rz=0.0, mug=0.0, **_):
    """up: tray, 10 at rest, 80 awake, 95 leaning at you. nose: degrees from straight up toward the robot's right.
    joy above 0.5: smiling eyes. glow: light in the nose. wl, wr: how far the left and right wheels have rolled, mm.
    rock: nose-down squash of the soft tyres, degrees. rx, ry, rz: where the robot stands, for the clip. mug: something to hide behind."""
    mood = "wide" if wide > 0.5 else "curious" if curious > 0.5 else mood
    p, f = sketch.Pose(), fixed()
    p.add("upper shell", f["upper"], SUN)
    p.add("tub", f["tub"], CREAM)
    for m in f["motors"]:
        p.add("motor", m, "#b9b9b9", grams=18)
    p.add("flip servo", f["flip"], "#3b5bdb", grams=13)
    p.add("nose servo", f["nose_servo"], "#3b5bdb", grams=10)
    p.add("battery", kit.battery_4aa().rotate([0, 0, 90]).translate([-3, -13, 20.5]), "#444444", grams=105)
    p.add("board", kit.board_pico().translate([-3, -13, 39]), "#2f7d4f", grams=45)
    p.add("steel plate", box(-8, 42, -28, 28, 16.4, 20.0), "#8a8f96", grams=78)
    p.add("camera board", kit.camera_board().rotate([0, 90, 0]).translate([41, 0, 40.8]) ^ box(0, 90, -20, 20, 43.6, 60), "#2f7d4f", grams=6)
    for z in (21.5, 28.5):
        p.add("motor driver", kit.motor_driver().translate([2, 25, z]), "#2f7d4f", grams=2)
    p.add("speaker", cyl_y(-2, 34, -50, -45, 24, 32), "#444444", grams=6)
    for s, w in ((1, wl), (-1, wr)):
        for x, r, y, wd, n in ((XR, RR, YR + 16.5, 29.0, 4), (XF, RF, YF + 13.5, 22.0, 4)):
            place = lambda m: m.rotate([0, math.degrees(w / r), 0]).translate([x, s * y, r])
            p.add("tyre", place(ring(r, wd, r * 0.45)), BERRY, grams=20 if r > 30 else 9)
            p.add("hub", place(hub(r * 0.49, wd, s, n) - ring(r, wd, r * 0.45)), CREAM)
    # the flip: small gear on the servo, quarter gear on the tray
    p.add("small gear", gear(RP, NP, GY0, GY1).rotate([0, -(up - REST) * 2 + 5, 0]).translate([PX, 0, PZ]), SKY)
    p.add("quarter gear", turn(gear(RS, NS, GY0, GY1, PIN - 86, PIN + 12), up), SKY)
    lid = back() - back(-2.4).translate([2.6, 0, 0]) + turn_plate() + box(-8, -5.4, -9, 9, 75, 85.6)
    tray = lid + cyl_y(0, 0, -46, 46, 9, 32) + box(-8, -2, -46, 46, -3, 6) - box(-9, 9, GY0 - 1, 60, -9, 5)
    p.add("tray", turn(tray, up), SUN)
    felt = kit.rounded_rect(62, 72, 20).extrude(5.2).rotate([0, -90, 0]).translate([-0.2, 0, 43])
    p.add("pillow", turn(felt, up), SKY, grams=4)
    p.add("landing pad", f["pad"], SKY, grams=4)
    cups = []
    for s in (1, -1):                              # two soft mitts hold the phone by its lower corners, a tongue by its top edge
        blob = kit.hull([(x + dx, s * 73.5 + 10.5 * math.cos(a) * k, 16 + 13 * math.sin(a) * k) for x, dx, k in ((-3.0, 0, 1.0), (-5.5, 0, 0.8), (6, 0, 1.06), (9.5, 0, 0.98), (11.3, 0, 0.82), (12.6, 0, 0.5)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]])
        arm_ = kit.hull([(x, s * y, z) for x in (-8, -5.4) for y, z in ((40, 8), (40, 26), (76, 9), (76, 22))])
        cups += [blob, arm_]
    tongue = kit.hull([(x, 9 * math.cos(a) * k, 80 + 8.5 * math.sin(a) * k) for x, k in ((9.2, 1.0), (11.4, 0.8)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]) + box(-8, 10, -8, 8, 85.8, 88)
    if phone < 0.5:                                # with no phone the soft tongue folds down onto the pillow
        tongue = box(-5, 1.9, -8, 8, 76, 86) + box(0, 1.9, -8, 8, 66, 86) + cyl_x(0, 66, 0, 2.6, 17, 32)
    hold = kit.phone_solid(kit.PHONE_17PM, rounded=True).rotate([90, 0, 0]).translate([0, 81.7, 46.0])
    p.add("mitts", turn(kit.union(cups) + tongue - (hold if phone > 0.5 else box(0, 1, 0, 1, 0, 1)) - lid - felt, up), BERRY)
    if phone > 0.5:
        p.phone(lambda m: turn(m.rotate([90, 0, 0]).translate([0, 81.7, 46.0]), up), sideways=True, gaze=gaze, blink=blink, mood="happy" if joy > 0.5 else mood, big=big)
    # the nose: a soft button that opens doors, with the camera on a short arm behind it
    tip = lambda m: m.rotate([nose, 0, 0]).translate([0, 0, NZ])
    ball = lambda x, z, r: kit.Manifold.sphere(r, 40).translate([x, 0, z])
    arm = kit.hull(np.vstack([np.asarray(m.to_mesh().vert_properties)[:, :3] for m in (cyl_x(0, 0, 73, 80, 24, 48), ball(77, ARM, 7.5))]))
    p.add("nose arm", tip(arm + cyl_x(0, 0, 72, 82, 40, 64) + ball(77.5, ARM, 11.5) - cyl_x(0, 0, 60, 76, 6, 24) - cyl_x(0, ARM, 86, 95, 13, 32)), SUN)
    p.add("lens", tip(cyl_x(0, ARM, 86, 90, 13, 32)), "#101012", grams=2)
    p.add("nose button", tip(kit.Manifold.sphere(19, 72).scale([0.9, 1, 1]).translate([82, 0, 0]) ^ box(82, 120, -30, 30, -30, 30)), "#ad2c34" if glow > 0.5 else "#a02848")
    p.parts[-1]["glow"] = glow > 0.5
    for y in (-30, 30):
        p.add("distance sensor", f["eyes"][y], DARK, grams=1)
    p.touch((XF, YF + 13.5), (XF, -YF - 13.5), (XR, YR + 16.5), (XR, -YR - 16.5))
    if rock or rx or ry or rz:
        for q in p.parts:
            m = q["solid"]
            if rock and q["name"] not in ("tyre", "hub"):
                m = m.translate([0, 0, -30]).rotate([0, rock, 0]).translate([0, 0, 30])
            q["solid"] = m.rotate([0, 0, rz]).translate([rx, ry, 0])
    if mug > 0.5:
        a = math.radians(CLIP_VIEW[0])
        p.add("mug", sketch.mug(0, 0).rotate([0, 0, 150]).translate([158 * math.cos(a), 158 * math.sin(a), 0]), "#f4efe6", grams=300)
    return p


def _eye(nose=0.0, **_):
    a = math.radians(nose)
    return {"cam": ((91, -ARM * math.sin(a), NZ + ARM * math.cos(a)), (1, 0, 0), 30.0)}


EXTRA_EYES = _eye
ROLE = "both"
# rear 75:1 on 80 mm wheels, front 50:1 on 54 mm wheels, at 4.8 V; stall is the average that gives the same total push
DRIVE = dict(motors=4, stall=1.07, rpm=320, radius=RR, gear=1.0, load_share=1.0)
OFF = dict(up=REST, phone=0, glow=0)                # the phone rides in travel and hide, the harder case; it is in your hand for the rest
POSES = dict(travel=dict(OFF, nose=20, phone=1), hide=dict(OFF, nose=112, phone=1), low_look=dict(OFF, nose=112), peek=dict(OFF, nose=90, yaw=-36), high_look=dict(OFF, nose=0), push=dict(OFF, nose=25))
LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")
SHOTS = [("Hello! Is it time? Is it time now?", dict(up=84, joy=1, nose=28)), ("Peeking over", dict(up=46, mood="wide", nose=96, gaze=(0.8, 0.1))), ("Flat and hiding, light out", dict(up=REST, blink=0.85, nose=112, glow=0)),
         ("Phone in your hand", dict(up=REST, nose=-35, phone=0)), ("Best face: me! pick me!", dict(up=95, mood="wide", big=1.75, gaze=(0, 0.35), nose=0, yaw=-8))]
VIEW, CLIP_VIEW = (-34, 15), (0, 9)


def _story():
    """Hiding behind a mug, badly. Every joint chases its target like a weight on a spring, so it winds up, overshoots and settles."""
    face = CLIP_VIEW[0]
    #          stiffness, damping (1 = no overshoot), start, then (second, target)
    tracks = dict(
        up=(17, 0.45, REST, [(0.75, 40), (1.95, REST), (3, 22), (3.15, REST), (3.28, 90), (4.3, 80), (4.95, 88), (5.6, 78), (5.77, 90), (5.94, 78), (6.11, 90), (6.28, 80), (6.5, 97), (7.2, 85)]),
        nose=(16, 0.50, 108, [(0.3, 86), (0.6, 104), (2.1, 108), (2.4, 0), (2.62, 26), (2.79, -26), (2.96, 20), (3.28, 60), (5.4, -40), (5.65, 28), (5.9, -40), (6.15, 28), (6.4, 0), (7.2, 28)]),
        blink=(38, 0.9, 0.93, [(0.72, 0.0), (1.85, 0.93), (3.2, 0.0), (6.92, 1.0), (7.04, 0.0)]),
        gx=(30, 0.9, 0.0, [(1, 0.95), (1.45, -0.95), (1.8, 0.0), (3.9, 0.6), (5, 0.0)]),
        big=(26, 0.45, 1.6, [(3.4, 1.75), (4.1, 1.6), (6.5, 1.8), (7.2, 1.65)]),
        rz=(15, 0.62, face, [(2.5, face + 6), (2.63, face - 6), (2.76, face + 6), (2.89, face - 6), (3.02, face + 6), (3.15, face), (3.8, face + 88), (4.62, face - 14),
                             (5.45, face + 13), (5.62, face - 13), (5.79, face + 13), (5.96, face - 13), (6.13, face + 10), (6.3, face - 8), (6.47, face)]),
        go=(9.5, 0.9, 0.0, [(3, -42), (4.04, 160), (4.82, 285), (6.48, 335)]))
    fastest = dict(up=220.0, nose=450.0)           # what loaded small servos may manage, degrees a second at the tray and at the nose
    n, dt, out = 0, 1 / 240.0, []
    st = {k: [v[2], 0.0] for k, v in tracks.items()}
    x = y = wl = wr = rock = 0.0
    last = 0.0
    for i in range(int(7.85 / dt) + 1):
        t = i * dt
        if i % 20 == 0:
            g = lambda k: st[k][0]
            shake = 1.3 * math.sin(2 * math.pi * 5.5 * t) if t < 0.65 or 2.2 < t < 3.1 else 0.0
            out.append((t, dict(up=max(REST, min(98.0, g("up") + max(0.0, shake))), nose=max(-112.0, min(112.0, g("nose"))), blink=max(0.0, min(0.95, g("blink"))), gaze=(g("gx"), 0.0), big=g("big"),
                                joy=1.0 if 3.2 < t < 3.8 or t > 4.9 and not 6.5 < t < 7.2 else 0.0, wide=1.0 if 0.7 < t < 1.9 or 6.5 < t < 7.2 else 0.0, glow=1.0 if t > 3.26 else 0.0,
                                rx=x, ry=y, rz=g("rz"), wl=wl, wr=wr, rock=rock, mug=1.0)))
        for k, (w, z, _, keys) in tracks.items():
            goal = ([tracks[k][2]] + [v for tk, v in keys if tk <= t])[-1]
            p, v = st[k]
            v += (w * w * (goal - p) - 2 * z * w * v) * dt
            top = fastest.get(k, 1e9)
            v = max(-top, min(top, v))
            st[k] = [p + v * dt, v]
        v, om = st["go"][1], math.radians(st["rz"][1])
        a = math.radians(st["rz"][0])
        x, y = x + v * math.cos(a) * dt, y + v * math.sin(a) * dt
        wl, wr = wl + (v - om * 80) * dt, wr + (v + om * 80) * dt
        rock += (max(-2.0, min(2.0, -(v - last) / dt / 2200.0)) - rock) * 14 * dt
        last = v
    return out


CLIP = _story()
