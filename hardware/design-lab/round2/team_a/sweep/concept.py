"""Sweep: the phone turns like the hand of a clock, with its cameras at the tip.
Twelve: looks over. Three and nine: looks round an edge. Six: looks along the floor. An arm balanced by springs lifts the clock.

Two joints beside the wheels:
    a     angle of the arm in degrees (-4 = folded down, 64 = highest)
    hand  where the camera end points: 0 up, 90 to the robot's right, 180 down, -90 to its left (turns without end)
The arm is a real four-bar linkage: the phone stays upright by itself, and leans back a little as it rises."""
import math
import numpy as np
import kit
import sketch
from kit import box, cyl_x, cyl_y, cyl_z, union

TEAM, NAME, TAGLINE = "Team A", "Sweep", "A clock with an eye at the tip of its hand: up to look over, sideways to peek, down to look under"
ROLE = "seeker"

BODY, ARM, INK, STEEL, SERVO = "#5d4672", "#ff8f5e", "#23212b", "#a7adb3", "#2f3b52"

WR, AXLES, FACE = 30.0, (56.0, -76.0), 52.0           # wheel radius, front and rear axle, outer face of the servo plates
A, B = np.array([-112.0, 64.0]), np.array([-116.0, 86.0])     # hinge pins on the body: lower and upper link (x, z)
LOW, UP = 185.0, 173.11                               # lengths of the two links
CD = np.array([-16.0, 21.0])                          # the two pins on the wrist, seen from the lower one, phone upright
FRONT = 26.0                                          # wrist pin to the back of the phone
GRIP_Z = 36.0                                         # the hand turns this far above the bottom edge of the phone
SPEC = kit.PHONE_17PM


def linkage(a):
    """Lower link at a degrees: position of the wrist pins C and D, and how far the phone leans back (degrees)."""
    r = math.radians(a)
    C = A + LOW * np.array([math.cos(r), math.sin(r)])
    s, d = np.hypot(*CD), B - C
    L = np.hypot(*d)
    along = (s * s - UP * UP + L * L) / (2 * L)
    off = math.sqrt(max(s * s - along * along, 0.0))
    u = d / L
    D = C + along * u - off * np.array([-u[1], u[0]])
    lean = math.degrees(math.atan2(D[1] - C[1], D[0] - C[0]) - math.atan2(CD[1], CD[0]))
    return C, D, lean


def bar(p, q, y0, y1, w=9.0):
    return kit.Manifold.batch_hull([cyl_y(p[0], p[1], y0, y1, w, 24), cyl_y(q[0], q[1], y0, y1, w, 24)])


def both(m):
    return m + m.mirror([0, 1, 0])


def wheel():
    rim = sketch.wheel(WR - 3, 8) - union([cyl_y(17, 0, -5, 5, 9, 24).rotate([0, k, 0]) for k in range(0, 360, 60)])
    tyre = sketch.wheel(WR, 8) - sketch.wheel(WR - 3, 9) - union([box(WR - 1, WR + 1, -5, 5, -1.2, 1.2).rotate([0, k, 0]) for k in range(0, 360, 15)])
    return rim, tyre


def body():
    """Tray for the battery and board, two corners in front of the front wheels, two shoulders that carry the arm."""
    def tray(e, z0, z1):                                # e: how far inside the outer skin
        rows = [(-104, 50, z0, 6), (-124, 60, z0 + 10, 2), (-126, 64, z0 + 16, 0), (-126, 64, z1 - 3, 0), (-123, 61, z1, 3)]
        return kit.Manifold.batch_hull([kit.slab(xb - xa - 2 * e, 2 * (FACE - i - e), 12, z, z + 0.05, (xa + xb) / 2.0) for xa, xb, z, i in rows])
    tub = tray(0, 17, 46) - tray(2.4, 19.4, 43.6)
    horn = kit.Manifold.batch_hull([kit.slab(5.6, 30, 2.7, 26, 43, 90.2, 60), kit.slab(3, 26, 1.4, 24, 45, 90.2, 60)])
    horn = horn + kit.Manifold.batch_hull([box(50, 56, 45.5, FACE, 24, 45), kit.slab(5.6, 7, 2.6, 25, 44, 90.2, 48.6)])
    tub = tub + both(horn) - box(66, 100, -44, 44, 0, 60)
    post = kit.Manifold.batch_hull([cyl_y(B[0], B[1], 37, 41, 15, 40), cyl_y(A[0] - 6, A[1], 37, 41, 26, 40), box(-126, -78, 37, 41, 40, 46)])
    pod = kit.Manifold.batch_hull([kit.slab(50, 24, 5, 42, 58, -100, 52), kit.slab(44, 18, 4, 42, 61, -100, 51)]) - box(-109, -78.4, 41, 61, 44, 58)
    return tub + both(post + pod)


def pose(a=30.0, hand=90.0, go=0.0, gaze=(0.0, 0.1), blink=0.0, dark=0.0, stage=0, **_):
    p = sketch.Pose()
    drive = lambda m: m.translate([go, 0, 0])
    shell = body()
    rim, tyre = wheel()
    for x in AXLES:
        for sy in (1, -1):
            sv, _w, _c = kit.servo_and_wheel(x, WR, sy, sy * FACE, -1 if x > 0 else 1)
            shell = shell - sv
            p.add("drive servo", drive(sv), SERVO, grams=10)
            at = lambda m: m.rotate([0, math.degrees(go / WR), 0]).translate([go + x, sy * (FACE + 18), WR])
            p.add("rim", at(rim), "#a99bb8", grams=5)
            p.add("tyre", at(tyre), INK, grams=4)
            p.touch((go + x, sy * (FACE + 18)))
    studs, _n = kit.studs(12, 4, 46.0, -30, 0)
    p.add("battery", drive(kit.battery_4aa().rotate([0, 0, 90]).translate([-52, 0, 20])), "#8a2f2f", grams=105)
    p.add("board", drive(kit.board_pico().translate([14, 0, 22])), "#1f6b45", grams=45)
    p.add("springs", drive(both(cyl_x(43.5, 40, -52, 34, 6, 20))), STEEL, grams=14)

    C, D, lean = linkage(a)
    # lift: one servo each side, small gear on it, large gear part on the lower link, 2 : 1
    k = math.radians(-33)
    pin = A + 24.0 * np.array([math.cos(k), math.sin(k)])
    for sy in (1, -1):
        sv = sketch.servo().rotate([90, 0, 0]).translate([pin[0] - 5.6, 52, pin[1]])       # shaft inward
        gear = cyl_y(pin[0], pin[1], 31.4, 36, 16, 32)
        room = sv + cyl_y(pin[0], pin[1], 30, 41.5, 18, 32)
        shell = shell - (room if sy > 0 else room.mirror([0, 1, 0]))
        p.add("lift servo", drive(sv if sy > 0 else sv.mirror([0, 1, 0])), SERVO, grams=13)
        p.add("lift gear", drive(gear if sy > 0 else gear.mirror([0, 1, 0])), STEEL)
    p.add("body", drive(shell - cyl_y(A[0], A[1], -42, 42, 4) - cyl_y(B[0], B[1], -42, 42, 4) + studs), BODY)
    lower = bar(A, C, 27, 31, 10) + cyl_y(A[0], A[1], 31, 36, 32, 48)
    upper = bar(B, D, 22, 26, 8)
    tie = lambda P, Q, f, w: cyl_y(P[0] + (Q[0] - P[0]) * f, P[1] + (Q[1] - P[1]) * f, -27, 27, w, 20)
    p.add("lower link", drive(both(lower) + tie(A, C, 0.55, 6)), ARM)
    p.add("upper link", drive(both(upper) + tie(B, D, 0.30, 5)), ARM)
    p.add("pins", drive(cyl_y(A[0], A[1], -41, 41, 4) + cyl_y(B[0], B[1], -41, 41, 4) + cyl_y(C[0], C[1], -31, 31, 4) + cyl_y(D[0], D[1], -26, 26, 4)), STEEL, grams=14)

    # wrist: carries the motor of the hand; stays upright
    wrist = lambda m: m.rotate([0, -lean, 0]).translate([C[0] + go, 0, C[1]])
    plate = kit.CrossSection.batch_hull([kit.CrossSection.circle(15, 40), kit.rounded_rect(38, 16, 6).translate([0, 31])]).extrude(3).rotate([90, 0, 90]).translate([7, 0, 0])
    ear = kit.extrude_xz([[(-4, -5), (10, -5), (10, 30), (-10, 30), (-17, 24), (-17, 17)]], 17.5, 21.5)
    motor = sketch.servo().rotate([0, 90, 0]).rotate([90, 0, 0]).translate([-2.5, 5.6, 30])      # shaft forward, case across
    p.add("wrist", wrist(both(ear) + plate - motor - cyl_x(0, 0, 0, 12, 22, 40)), ARM)
    p.add("hand motor", wrist(motor), SERVO, grams=10)
    p.add("bearing", wrist(cyl_x(0, 0, 3.5, 10.5, 22, 40) - cyl_x(0, 0, 3, 11, 8, 24)), STEEL, grams=12)
    p.add("small gear", wrist(cyl_x(0, 30, 11.5, 17, 12, 24)), STEEL)

    turn = lambda m: wrist(m.rotate([hand, 0, 0]).translate([FRONT, 0, 0]))
    big = cyl_x(0, 0, -15, -9.5, 48, 64) - union([cyl_x(0, 16, -16, -8, 10, 24).rotate([q, 0, 0]) for q in range(0, 360, 60)])
    p.add("large gear", turn(big + cyl_x(0, 0, -24, -3, 7.9, 24) + cyl_x(0, 0, -10, -3, 20, 32)), ARM)
    # cradle: a plate that ends against the camera bump (so the phone cannot slide out tip first), two pairs of claws, two feet
    t, w, zb = SPEC["t"], SPEC["w"], -GRIP_Z
    cut = kit.CrossSection.batch_hull([kit.rounded_rect(50, 60, 10).translate([0, zb + 34]), kit.rounded_rect(40, 20, 8).translate([0, zb + SPEC["bump_from"] - 11])])
    cr = cut.extrude(3).rotate([90, 0, 90]).translate([-3, 0, 0])
    for z0, z1 in ((8, 28), (74, 92)):
        band = kit.rounded_rect(w + 6.8, z1 - z0, 4).extrude(t + 5.6).rotate([90, 0, 90]).translate([-3, 0, zb + (z0 + z1) / 2])
        cr = cr + (band - box(0, t + 0.3, -w / 2 - 0.2, w / 2 + 0.2, -200, 200) - box(t, t + 9, -w / 2 + 2.2, w / 2 - 2.2, -200, 200))
    cr = cr + both(box(-3, t + 0.5, 14, 26, zb - 3.2, zb - 0.2) + box(-3, 0, 14, 26, zb - 3.2, zb + 10))
    p.add("cradle", turn(cr), ARM)
    p.phone(lambda m: turn(m.translate([0, 0, -GRIP_Z])), sideways=False, gaze=gaze, blink=blink)
    # the app keeps the eyes level whatever the hand does, so they are drawn again here
    r = math.radians(hand)
    cy, cz = -52 * math.sin(r), 52 * math.cos(r)
    ew, eh = 17.0, max(23.0 * (1 - blink), 2.0)
    eyes = union([kit.rounded_rect(ew, eh, min(ew, eh) / 2 - 0.01).extrude(0.5).rotate([90, 0, 90]).translate([FRONT + t + 0.3, cy + s * 21 + gaze[0] * 12, cz + gaze[1] * 12]) for s in (-1, 1)])
    if dark > 0.5:
        p.parts.pop()
    else:
        p.parts[-1]["solid"] = wrist(eyes)
    if stage > 0.5:
        for m, col in scenery():
            p.add("scenery", m, col, grams=0)
    return p


FOLDED, FLOOR, TOP = -4.0, 23.5, 64.0
DRIVE = dict(motors=4, stall=1.3, rpm=110, radius=30, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(a=34, hand=90), hide=dict(a=FOLDED, hand=90, dark=1), low_look=dict(a=FLOOR, hand=180),
             peek=dict(a=20, hand=90), high_look=dict(a=TOP, hand=0), push=dict(a=56, hand=0))
LOOKS_WITH = dict(low_look="selfie", peek="selfie")


def scenery():
    """For the clip only: a low sofa (60 mm gap, too low for Sweep itself) with a small robot hiding under it."""
    sofa = [(kit.slab(250, 330, 14, 60, 128, 345, 100), "#8fa39a"), (kit.slab(240, 320, 24, 128, 172, 345, 100), "#a3b7ae"),
            (union([cyl_z(x, y, 0, 61, 22) for x in (240, 450) for y in (-45, 245)]), "#8a6a4a")]
    bot = [(kit.slab(96, 70, 14, 9, 42, 350, 0), "#5f8fb0"), (union([cyl_y(350 + i * 28, 13, -42, 42, 26, 32) for i in (-1, 1)]), "#33363d")]
    return sofa + bot


SHOTS = [("Driving: eyes level, on the look-out", dict(a=34, hand=90, gaze=(-0.1, 0.1))),
         ("Six o'clock: along the floor", dict(a=FLOOR, hand=180, gaze=(0, -0.3))),
         ("Twelve o'clock: over the top", dict(a=TOP, hand=0, gaze=(0, 0.3))),
         ("Three o'clock: round an edge", dict(a=20, hand=90, gaze=(-1.0, 0))),
         ("Folded: under a bed, or hiding", dict(a=FOLDED, hand=90, gaze=(0, 0)))]
_k = lambda t, a, hand, go=0, gaze=(0, 0), blink=0.0: (t, dict(a=a, hand=hand, go=go, gaze=gaze, blink=blink, stage=1))
CLIP = [_k(0.0, 34, 90, -110), _k(1.1, 34, 90), _k(1.3, 36, 90, 0, (0, -0.8)),                 # drives up, glances down
        _k(2.1, 46, 180, 0, (0, -0.4)), _k(2.8, FLOOR, 180, 0, (0, -0.3)),                      # hand falls to six, eye goes to the floor
        _k(3.2, FLOOR, 180, 0, (0.8, -0.3)), _k(3.7, FLOOR, 180, 0, (-0.9, -0.3)), _k(4.0, FLOOR, 180, 0, (0, -0.2)),   # looks left, right
        _k(4.12, FLOOR, 180, 0, (0, -0.2), 1.0), _k(4.24, FLOOR, 180), _k(4.7, FLOOR, 180),     # there you are
        _k(5.3, 46, 180, 0, (0, 0)), _k(6.3, TOP, 360, 0, (0, 0.4)),                            # on round to twelve: looks over the top
        _k(6.8, TOP, 360, 0, (0, -0.3)), _k(6.92, TOP, 360, 0, (0, -0.3), 1.0), _k(7.05, TOP, 360, 0, (0, -0.3)), _k(7.5, TOP, 360, 0, (0, -0.3))]
VIEW = (-42, 14)
CLIP_VIEW = (-62, 8)
