"""ALIBI. A robot that can be in two places. The front half is the face: a low stand that holds the phone and stands by
itself. The back half is the legs: four wheels, battery, board and one lifting arm. The two talk by radio already, so the legs can
set the face down, drive off without it, and come back for it. Screen looks forward, rear lenses look back over the legs.
Lengths are drawn with the face standing on the floor ("set"); the arm is a four-bar linkage worked out below."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_y, cyl_x, cyl_z, extrude_xz, slab, union

TEAM, NAME = "Team C", "Alibi"
TAGLINE = "It puts its face down in the dark and drives away without it. You follow the noise. The face is watching you"

PLUM, LILAC, INK, STEEL, CELL, GREEN, LAMP, STAND = "#3f2d4c", "#c3aee0", "#26242b", "#8a8f9a", "#5a5560", "#2f7d5b", "#fff2c4", "#6d5387"
AX, R, YF = 40.0, 30.0, 41.0                              # axles at x = +-AX; servo tabs screw to a plate at y = +-YF
P1, P2, C1, C2 = (-12.0, 43.0), (-12.0, 63.0), (62.0, 22.0), (62.0, 46.0)      # arm pivots on the legs, and on the coupler when set
L1, L2, SPAN = math.dist(P1, C1), math.dist(P2, C2), math.dist(C1, C2)
SET = math.degrees(math.atan2(C1[1] - P1[1], C1[0] - P1[0]))                    # -15: the face stands on the floor
FREE, CREEP, CARRY, OPENED, TALL = -28.0, -12.5, -6.0, 2.0, 66.0                 # pegs out; feet 4 mm up; 13 mm up; 23 mm up; raised
PB, PZ, PY = 76.0, 2.6, -16.3                             # phone: back plane x, bottom edge z, middle y (camera end sticks out to the right)


def arm_at(th):
    """Lower coupler pivot and lean of the face (degrees, + looks up) for a lower-link angle th."""
    a = math.radians(th)
    A = np.array([P1[0] + L1 * math.cos(a), P1[1] + L1 * math.sin(a)])
    v = np.array(P2) - A
    d = np.linalg.norm(v)
    k = (SPAN ** 2 - L2 ** 2 + d * d) / (2 * d)
    h, u = math.sqrt(SPAN ** 2 - k * k), v / d
    best = min((A + k * u + s * h * np.array([-u[1], u[0]]) for s in (1, -1)), key=lambda B: abs(math.atan2(-(B - A)[0], (B - A)[1])))
    B = best - A
    return A, best, math.degrees(math.atan2(-B[0], B[1]))


def bar(points, w, y0, y1, eyes=()):
    """A flat link through points (x, z), w wide."""
    segs = [kit.CrossSection.hull_points([(x + w / 2 * math.cos(q), z + w / 2 * math.sin(q)) for x, z in ab for q in np.linspace(0, 2 * math.pi, 37)[:-1]]) for ab in zip(points, points[1:])]
    m = segs[0]
    for s in segs[1:]:
        m = m + s
    return m.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def both(f):
    m = f()
    return m + m.mirror([0, 1, 0])


def rounded_x(x0, x1, y0, y1, z0, z1, r):
    """A plate facing forward, corners rounded as seen from the front."""
    return kit.rounded_rect(y1 - y0, z1 - z0, r).extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, (y0 + y1) / 2, (z0 + z1) / 2])


def wheel(run):
    w = cyl_y(0, 0, -4, 4, 2 * R - 5, 72) - cyl_y(0, 0, -5, 5, 2 * R - 12, 72)
    w = w + cyl_y(0, 0, -1.6, 1.6, 2 * R - 10, 72) + cyl_y(0, 0, -3, 3, 16, 40) - union([cyl_y(16, 0, -5, 5, 5, 20).rotate([0, 120 * k, 0]) for k in range(3)])
    t = cyl_y(0, 0, -4, 4, 2 * R, 72) - cyl_y(0, 0, -5, 5, 2 * R - 5, 72) - union([box(R - .9, R + 3, -5, 5, -1, 1).rotate([0, 15 * k, 0]) for k in range(24)])
    a = math.degrees(run / R)
    return w.rotate([0, a, 0]), t.rotate([0, a, 0])


def legs_body():
    tub = extrude_xz([[(-68, 14), (-64, 10.5), (40, 10.5), (44, 14), (44, 30), (34, 37), (-68, 37)]], -38.7, 38.7)
    tub = tub - extrude_xz([[(-65.6, 13), (41.6, 13), (41.6, 40), (-65.6, 40)]], -36.3, 36.3)
    p = extrude_xz([[(-68, 16), (-62, 10.5), (46, 10.5), (51, 15), (51, 36), (28, 40), (3, 67), (-5, 70), (-19, 70), (-27, 67), (-36, 58), (-68, 52)]], YF - 2.4, YF)
    side = p + p.mirror([0, 1, 0]) - extrude_xz([[(-18, 16), (12, 16), (12, 28), (-18, 28)]], -50, 50)
    deck = slab(74, 62, 7, 56.2, 58.4, -31, 0) + box(-68, -65.6, -31, 31, 36, 57) + box(-5.6, -3.4, -30, 30, 36.6, 57) - box(-20, 0, -20, 20, 36, 52)
    hood = kit.hull([(x, y, z) for x, z in ((-5, 52.2), (30, 52.2), (33, 49), (33, 38), (-5, 38)) for y in (-31.8, 31.8)]) - box(-9, 30.8, -31.8, 31.8, 30, 50.2)
    hood = hood - box(-9, 40, 30, 33, 30, 50.2)
    stays = both(lambda: box(-68, -58, 31.4, 41, 50, 52.4) + box(-68, -65.6, 30, 41, 36, 57) + box(-66, -4, 27, 32.4, 36.7, 39))
    m = tub + side + deck + stays + hood
    m = m - box(38.5, 50, -14.5, 14.5, 10, 40)                       # room for the latch servo when the arm is right down
    for x in (34.4, -45.6):                                          # the drive servos slide in through these
        m = m - both(lambda: box(x - 11.9, x + 11.9, 24.5, 50, R - 6.6, R + 6.6))
    return m


def coupler():
    """Drawn in the set position. Two tapered pegs point up into the face's sockets."""
    ears = both(lambda: bar([C1, C2], 9, 38.6, 41) + box(69.6, 72.6, 30, 41, 37, 46) + box(62, 72.6, 38.6, 41, 37, 46) + cyl_y(C1[0], C1[1], 32.6, 39, 3, 20) + cyl_y(C2[0], C2[1], 35.6, 39, 3, 20))
    beam = box(59, 72.6, -32, 32, 37, 46)                              # its front face stops against the stand
    peg = lambda y: kit.hull([(x, y + s * w, z) for z, w, xs in ((45, 13, (64, 70)), (59, 4, (66, 69))) for x in xs for s in (-1, 1)])
    finger = box(64, 71, -54.2, -40, 40, 46) + box(64, 71, -54.2, -48, 44, 71) + box(67.6, 71, -66, -48, 64, 71)        # carries the lamp to beside the lens
    return ears + beam + peg(-19) + peg(19) + finger


def face_stand():
    """Holds the phone, stands by itself. One main part, a sprung jaw on top."""
    plate = rounded_x(73, 76, -50, 68, 0, 77, 6) - rounded_x(60, 80, -10, 58, 14, 40, 6) - rounded_x(60, 80, -42, -14, 14, 40, 6)
    sock = lambda y: box(61.6, 73.2, y - 15.5, y + 15.5, 47, 62) - kit.hull([(x, y + s * w, z) for z, w, xs in ((44.5, 14, (63.2, 71)), (59.8, 4.6, (65.4, 69.6))) for x in xs for s in (-1, 1)])
    ledge = box(73, 88.2, -101, 68.4, 0, 2.4) + box(85.2, 88.2, -101, 68.4, 0, 6)
    left = box(73, 88.2, 65.8, 68.4, 0, 62) + box(85.2, 88.2, 62.6, 68.4, 0, 17) - box(76.5, 84, 60, 70, 34, 49)       # hole: charging plug
    right = box(73, 88.2, -101, -98.4, 0, 17) + box(85.2, 88.2, -101, -95.5, 0, 17)                                       # stays below the selfie camera
    toe = lambda y, w: slab(46, w, 7.9, 0, 2.6, 91, y)
    heel = lambda y: slab(34, 12, 5.9, 0, 2.6, 67, y)
    catch = box(69.4, 73.2, -14, -8, 26, 29.5)
    return plate + sock(-19) + sock(19) + ledge + left + right + catch + toe(-62, 16) + toe(40, 16) + heel(20) + heel(-20)


def jaw():
    return box(73, 88.2, -28, 44, 80.8, 83.2) + box(85.2, 88.2, -28, 44, 77.4, 83.2) + both(lambda: box(70.4, 72.8, 38, 44, 64, 83.2)) + box(70.4, 76, -28, 44, 80.8, 83.2)


def other_bot():
    """The other player, a plain stand-in: a low slab on wheels."""
    b = slab(120, 96, 14, 12, 52) + both(lambda: cyl_y(-34, 20, 48, 56, 40, 40) + cyl_y(34, 20, 48, 56, 40, 40))
    return b


def pose(arm=CARRY, away=0.0, aside=0.0, turn=0.0, run=0.0, gaze=(0.0, 0.0), blink=0.0, lamp=1.0, prey=None, sofa=0.0, go=0.0, face=True, legs=True, **_):
    """arm: lower-link angle. away, aside, turn: how far the legs have driven back and to the left of the face, and turned.
    The face is on the arm when the legs are home and the arm is at SET or higher; otherwise it stands on the floor."""
    p = sketch.Pose()
    home = abs(away) + abs(aside) + abs(turn) < 0.5
    A, B, lean = arm_at(arm)
    G = lambda m: m.rotate([0, 0, turn]).translate([-away, aside, 0])
    ride = lambda A_, lean_: (lambda m: m.translate([-C1[0], 0, -C1[1]]).rotate([0, -lean_, 0]).translate([A_[0], 0, A_[1]]))
    K = ride(A, lean)
    F = K if home and arm >= SET else (lambda m: m)
    if legs:
        p.add("body", G(legs_body()), PLUM)
        for sx in (-1, 1):
            for sy in (-1, 1):
                rim, tyre = (m.translate([sx * AX, sy * 59, R]) for m in wheel(run))
                p.add("wheel", G(rim), STAND, 8)
                p.add("tyre", G(tyre), INK, 3)
                s = sketch.servo().rotate([90 * -sy, 0, 0])
                s = s.mirror([1, 0, 0])                                      # both cases sit toward the back of their axle
                p.add("drive servo", G(s.translate([sx * AX - 5.6, sy * 36.5, R])), STEEL, 10)
        p.add("battery", G(kit.battery_4aa().translate([-36, 0, 39])), CELL, 105)
        p.add("board", G(kit.board_pico().translate([-10, 0, 15.5])), GREEN, 45)
        p.add("wires, screws, motion sensor", G(box(-60, -48, -14, 14, 15, 21)), CELL, 22)
        for sy in (-1, 1):
            p.add("arm servo", G(sketch.servo().rotate([90 * -sy, 0, 0]).translate([14.6, sy * 17.4, P1[1]])), STEEL, 13)
            p.add("pinion", G(cyl_y(9, P1[1], *sorted((sy * 31.4, sy * 35)), 14.8, 28)), LILAC, 1)
        a1 = math.radians(arm) - math.radians(SET)
        def link(P, pts, y0, y1, ang):
            m = bar(pts, 9, y0, y1).translate([-P[0], 0, -P[1]]).rotate([0, -math.degrees(ang), 0]).translate([P[0], 0, P[1]])
            return m + m.mirror([0, 1, 0])
        a2 = math.atan2(B[1] - P2[1], B[0] - P2[0]) - math.atan2(C2[1] - P2[1], C2[0] - P2[0])
        low = link(P1, [P1, (-6, 65), (45, 62), (59, 44), C1], 33.0, 35.2, a1) + both(lambda: cyl_y(P1[0], P1[1], 33.0, 35.2, 26.8, 48))
        p.add("lower links", G(low), LILAC)
        p.add("upper links", G(link(P2, [P2, (45, 63), C2], 35.8, 38.2, a2)), LILAC)
        p.add("coupler", G(K(coupler())), LILAC)
        p.add("latch servo", G(K(sketch.servo().rotate([90, 0, 90]).rotate([0, 0, 90]).translate([52.6, 0, 30]) ^ box(46.2, 59.4, -13, 13, 18, 47))), STEEL, 9)
        p.add("latch", G(K(cyl_x(0, 32, 59, 71.5, 7, 24) + box(69, 71.8, -13, 2, 30, 34))), PLUM, 1)
        p.add("lamp", G(K(box(66.4, 67.6, -65, -58, 65, 71))), LAMP if lamp > 0.5 else "#6b675c", 1)
        p.parts[-1]["glow"] = lamp > 0.5
        bump = slab(7, 124, 3.4, 20, 36, -76.5, 0) + both(lambda: box(-75, -64, 26, 32, 22, 34))
        p.add("bumper", G(bump), INK, 14)
        p.add("distance sensor", G(box(-70.6, -68.1, -9, 9, 38, 50)), INK, 2)
        studs, _n = kit.studs(8, 6, 58.4, -31, 0)
        p.add("studs", G(studs), PLUM)
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        p.touch(*[(-away + x * c - y * s, aside + x * s + y * c) for x in (-AX, AX) for y in (-63, 63)])
    if face:
        p.add("face stand", F(face_stand()), STAND)
        p.add("jaw", F(jaw()), PLUM)
        p.phone(lambda m: F(m.translate([0, 0, -81.7]).rotate([90, 0, 0]).translate([PB, PY, PZ + 39])), sideways=True, gaze=gaze, blink=blink)
        if not (home and arm > SET + 0.5):
            p.touch((111, -62), (111, 40), (52, 20), (52, -20))
    if go:                                                       # drives forward in a scene, leaving the furniture where it is
        for q in p.parts:
            q["solid"] = q["solid"].translate([go, 0, 0])
        p.contacts = [(x + go, y) for x, y in p.contacts]
    if prey is not None and prey[2] > 0.5:
        p.add("other bot", other_bot().rotate([0, 0, prey[3]]).translate([prey[0], prey[1], 0]), "#3f6f73", 0.0)
    if sofa > 0.5:
        p.add("sofa", slab(270, 210, 18, 100, 124, 330, 262) + union([cyl_z(x, y, 0, 101, 18) for x in (212, 448) for y in (175, 349)]), "#c9b79c", 0.0)
    return p


ROLE = "both"
DRIVE = dict(motors=4, stall=1.3, rpm=110, radius=30, gear=1.0, load_share=1.0)
POSES = dict(travel=dict(arm=CARRY), hide=dict(arm=SET, lamp=0, blink=0.92), low_look=dict(arm=OPENED, yaw=180), peek=dict(arm=SET, lamp=0),
             high_look=dict(arm=TALL), push=dict(arm=OPENED))
LOOKS_WITH = dict(low_look="rear", peek="selfie")          # looks under things tail first: the ultra-wide lens sees over the low legs, with the lamp beside it
VIEW = (-38, 18)
SHOTS = [("In two places: the face stays behind, quiet. The legs go and make the noise", dict(arm=CARRY, away=250, aside=70, turn=55, gaze=(0.7, 0.1), blink=0.2)),
         ("Together, travelling", dict(arm=CARRY, gaze=(0, 0.1))),
         ("Raised, leaning back to look at a person", dict(arm=TALL, gaze=(0, 0.4))),
         ("Hidden: 83 mm high, every motor off", dict(arm=SET, blink=0.92, lamp=0))]
BOT0, BOT1 = (335.0, 268.0, 1.0, -90.0), (262.0, 40.0, 1.0, -105.0)
DARK = dict(arm=CARRY, blink=0.92, gaze=(0.7, 0.0), sofa=1.0, prey=BOT0)
OUT_ = dict(DARK, away=200.0, turn=85.0, aside=190.0, run=0.0)
SEEN = dict(prey=BOT1, blink=0.0, gaze=(0.3, 0.0))
CLIP = [(0.0, dict(go=-90.0, sofa=1.0, prey=BOT0, run=-90.0)),
        (0.7, dict(go=0.0, gaze=(0.8, 0.0), sofa=1.0, prey=BOT0)),
        (1.1, dict(arm=SET, gaze=(0.8, 0.0), sofa=1.0, prey=BOT0)),            # puts its face down
        (1.35, dict(DARK, arm=FREE)),                                          # shuts its eyes, lets go
        (1.6, dict(DARK, arm=FREE, away=30.0, run=-30.0)),
        (2.2, dict(DARK, away=200.0, run=-200.0)),                             # the legs leave, loudly
        (2.6, dict(DARK, away=200.0, turn=85.0, run=-200.0)),
        (3.2, OUT_), (3.5, OUT_),
        (4.6, {**OUT_, "prey": BOT1}),                                          # the other bot thinks the coast is clear
        (4.8, {**OUT_, **SEEN}), (5.3, {**OUT_, **SEEN}),                  # eyes open
        (5.8, {**OUT_, "aside": 0.0, "run": -200.0, **SEEN}),
        (6.1, {**DARK, "arm": FREE, "away": 200.0, "run": -200.0, **SEEN}),
        (6.6, {**DARK, "arm": FREE, "run": 0.0, **SEEN}),
        (7.0, {**DARK, "arm": 20.0, **SEEN}),                                  # picks its face up again
        (7.5, {**DARK, "arm": 20.0, "go": 40.0, "run": 40.0, **SEEN}), (7.9, {**DARK, "arm": 20.0, "go": 40.0, "run": 40.0, **SEEN})]
CLIP_VIEW = (-34, 20)


if __name__ == "__main__":
    for a in (FREE, SET, CARRY, OPENED, 20, 40, TALL):
        A, B, l = arm_at(a)
        print(a, A.round(1), round(l, 1))
