"""CUSTOMS. A wedge made of three belts. The outer two drive; the middle one is its tongue, hand and inspection desk."""
import math
import numpy as np
import sketch, kit
from kit import box, cyl_y, extrude_xz, union
TEAM, NAME = "Team C", "Customs"
TAGLINE = "Hand it something: the middle track carries it up to the face, which inspects it, then keeps it or sends it back"

BONE, DARK, TEAL, BLUE, SERVO = "#e9e6df", "#2a2c31", "#17a48b", "#2f4a6d", "#7d8794"
T = 3.0                                              # belt thickness; lugs stand 3 mm more
NOSE, REAR, TOP = (100.0, 16.0, 10.0), (-88.0, 22.0, 16.0), (-62.0, 82.0, 13.0)      # x, z, radius of the rollers
PIVOT = (-38.0, 172.0)                              # the phone tilts about this line, 16 mm behind its back


def loop(circles, extra):
    """Points and outward normals along the belt's outer face, about 1 mm apart."""
    pts = [(x + (r + extra) * math.cos(a), z + (r + extra) * math.sin(a)) for x, z, r in circles for a in np.linspace(0, 2 * math.pi, 181)[:-1]]
    from scipy.spatial import ConvexHull
    h = np.array(pts)[ConvexHull(pts).vertices]
    h = np.vstack([h, h[:1]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(h, axis=0).T))])
    return h, s


def belt(circles, y0, y1, travel, lug=3.0, pitch=13.0, wide=1.0):
    """A belt with lugs. travel: mm the belt has run; positive takes the bottom run backward (drives forward)."""
    h, s = loop(circles, T)
    n = int(round(s[-1] / pitch))
    lugs = []
    for k in range(n):
        u = (k * s[-1] / n - travel) % s[-1]
        i = min(int(np.searchsorted(s, u, side="right")) - 1, len(h) - 2)
        f = (u - s[i]) / max(s[i + 1] - s[i], 1e-9)
        p, d = h[i] + f * (h[i + 1] - h[i]), h[i + 1] - h[i]
        lugs.append(box(-2, 2, y0, y1, -1, lug).rotate([0, -math.degrees(math.atan2(-d[0], d[1])) + 90, 0]).translate([p[0], 0, p[1]]))
    return sketch.belt(circles, T, y0, y1) + union(lugs)


def on_belt(u, h):
    """A point h above the middle belt's working slope, u = 0 at the nose, 1 at the top. Returns x, z, slope in degrees."""
    dx, dz = TOP[0] - NOSE[0], TOP[1] - NOSE[1]
    n = math.hypot(dx, dz)
    a = math.atan2(dz, -dx) + math.asin((TOP[2] - NOSE[2]) / n)
    nx, nz = math.sin(a), math.cos(a)
    r = NOSE[2] + (TOP[2] - NOSE[2]) * u + T + 3 + h
    return NOSE[0] + dx * u + nx * r, NOSE[1] + 3 + dz * u + nz * r, math.degrees(a)


def pose(face=-12.0, desk=None, drive=0.0, item=None, drop=0.0, out=0.0, gaze=(0.0, 0.0), blink=0.0, climb=0.0, **_):
    """face: phone tilt, positive looks down at the belt. item: where the brick is on the middle belt, 0 nose to 1 top.
    drop: 1 = it has fallen in the drawer. out: 1 = it has been put back on the floor. climb: ramp angle."""
    p = sketch.Pose()
    lift = 96 * math.sin(math.radians(climb))
    G = lambda m: m.rotate([0, -climb, 0]).translate([drive, 0, lift])
    low = [NOSE, REAR, TOP]
    mid = [(x, z + 3.0, r) for x, z, r in low]
    run = desk if desk is not None else (item or 0.0) * math.hypot(TOP[0] - NOSE[0], TOP[1] - NOSE[1]) - out * 40
    for s in (-1, 1):
        t = lambda m: m if s > 0 else m.mirror([0, 1, 0])
        p.add("drive track", G(t(belt(low, 58, 86, drive))), DARK, 40)
        tri = extrude_xz([[(94, 13), (94, 22), (-56, 91), (-68, 91), (-98, 26), (-90, 10)]], 45, 55)
        win = extrude_xz([[(48, 20), (-4, 44), (-4, 20)]], 44, 56) + extrude_xz([[(-15, 20), (-15, 49), (-54, 68), (-74, 20)]], 44, 56)
        pocket = extrude_xz([[(80, 16), (-58, 82), (-88, 24), (-80, 16)]], 47.5, 52.5)
        p.add("side frame", G(t(tri - win - pocket)), BONE)
        for x, z, r in low:
            p.add("roller", G(t(cyl_y(x, z, 58.5, 85, 2 * r - 0.4, 48) - cyl_y(x, z, 80, 86, 2 * r - 7, 48))), BONE, 5)
        p.add("drive servo", G(t(sketch.servo().rotate([-90, 0, 0]).rotate([0, 90, 0]).translate([REAR[0], 30, REAR[1] + 5.6]))), SERVO, 10)
    p.add("inspection belt", G(belt(mid, -42, 42, -run)), TEAL, 78)
    for x, z, r in mid:
        half = 42 if (x, r) != (REAR[0], REAR[2]) else 12
        p.add("roller", G(cyl_y(x, z, -half, half, 2 * r - 0.4, 48)), BONE, 8)
    p.add("belt servo", G(sketch.servo().rotate([-90, 0, 0]).translate([TOP[0] + 24, 28, TOP[1] - 27])), SERVO, 10)
    p.add("battery", G(kit.battery_4aa().translate([14, 0, 14])), "#54585f", 105)
    p.add("board", G(kit.board_pico().translate([-40, 0, 32])), "#2f7d5b", 45)
    p.add("floor plate", G(box(-66, 50, -46, 46, 12.2, 14)), BONE)
    # drawer behind: what it has decided to keep. Slides off backward
    dr = extrude_xz([[(-160, 68), (-148, 30), (-116, 30), (-108, 38), (-108, 68)]], -56, 56)
    dr = dr - extrude_xz([[(-157.3, 70), (-146.2, 32.4), (-117, 32.4), (-110.4, 39), (-110.4, 70)]], -53.6, 53.6)
    p.add("drawer", G(dr + box(-109, -92, -55, -45.5, 38, 46) + box(-109, -92, 45.5, 55, 38, 46)), TEAL)
    # one neck on the side away from the phone's cameras; it bends back so the phone can bow without hitting it
    spine = [(-60, 86, 15), (-80, 118, 12), (-80, 146, 11), (-66, 166, 11), PIVOT + (13,)]
    neck = union([kit.CrossSection.hull_points([(x + r * math.cos(q), z + r * math.sin(q)) for x, z, r in (a_, b_) for q in np.linspace(0, 2 * math.pi, 49)[:-1]]).extrude(11).rotate([90, 0, 0]).translate([0, -44.5, 0])
                  for a_, b_ in zip(spine, spine[1:])])
    p.add("neck", G(neck), BONE)
    F = lambda m: G(m.rotate([0, face, 0]).translate([PIVOT[0], 0, PIVOT[1]]))
    beam = cyl_y(0, 0, -44, 20, 18, 48) + box(0, 15.8, -40, 20, -9, 9) + extrude_xz([[(8, 9), (4, -9), (11, -43), (15.8, -43), (15.8, 9)]], -40, 20)
    beam = beam + box(11, 27, -86, 86, -43, -39.2)                                       # ledge the phone stands on
    for q in (-1, 1):                                                                    # end cheeks, hooked over the screen's edge
        y0, y1, y2 = sorted((q * 82, q * 86))[0], sorted((q * 82, q * 86))[1], q * 78.5
        beam = beam + box(12, 27.5, y0, y1, -43, 6) + box(25, 27.5, min(y0, y2), max(y1, y2), -43, 6)
    p.add("phone grip", F(beam), TEAL)
    p.add("tilt servo", F(sketch.servo().rotate([90, 0, 0]).translate([0, -30, 0]) ^ box(-9, 9, -44, 0, -9, 9)), SERVO, 12)
    p.phone(lambda m: F(m.translate([0, 0, -81.7]).rotate([-90, 0, 0]).translate([16, 0, 0])), sideways=True, gaze=gaze, blink=blink)
    if item is not None:
        x, z, a = on_belt(item, 0)
        brick = box(-16, 16, -16, 16, 0, 22) + union([kit.cyl_z(i, j, 21, 26, 9, 24) for i in (-8, 8) for j in (-8, 8)])
        X, Z, ang = x + (-133 - x) * drop, z + (33 - z) * drop, a * (1 - drop)
        X, Z, ang = X + (NOSE[0] + 40 - X) * out, Z + (0 - Z) * out, ang * (1 - out)
        brick = brick.rotate([0, ang, 0]).translate([X, 0, Z])
        p.add("brick", brick.translate([0, 0, 0]) if out > 0.99 else G(brick), "#c23a34", 0.0)
    if climb:
        w = 330.0
        rise = w * math.tan(math.radians(climb))
        ramp = extrude_xz([[(-150, 0), (-125, 0), (w - 150, rise - 12), (w - 150, rise)]], -110, 110)
        off = lift / math.tan(math.radians(climb))
        p.add("ramp", ramp.translate([drive + 150 - off, 0, 0]), "#b99d78", 0.0)
    c = math.cos(math.radians(climb))
    p.touch(*[(drive + x * c, y) for x in (NOSE[0], REAR[0]) for y in (-84, 84)])
    return p


SHOTS = [("Inspecting: the face bows to look at what you gave it", dict(face=36, item=0.45, gaze=(0, -0.7))),
         ("Waiting for something to declare", dict(face=-14, gaze=(0, 0.3))),
         ("Kept: over the top and into the drawer", dict(face=-6, item=1.0, drop=1.0, gaze=(0, 0.6), blink=0.6)),
         ("Climbing 25 degrees: now all three belts drive", dict(face=20, climb=25.0, gaze=(0, 0.3))),
         ]
CLIP = [(0.0, dict(face=-14, item=0.02, gaze=(0, 0.2))),
        (0.4, dict(face=10, item=0.04, gaze=(0, -0.6))),
        (1.4, dict(face=38, item=0.48, gaze=(0, -0.8))),                       # up it comes
        (1.6, dict(face=38, item=0.42, gaze=(0.5, -0.8))), (1.8, dict(face=38, item=0.50, gaze=(-0.5, -0.8))),      # shakes it to hear it
        (2.0, dict(face=38, item=0.42, gaze=(0.5, -0.8))), (2.2, dict(face=38, item=0.48, gaze=(0, -0.8))),
        (2.5, dict(face=38, item=0.48, gaze=(0, -0.8), blink=0.75)), (2.9, dict(face=38, item=0.48, gaze=(0, -0.8), blink=0.75)),
        (3.2, dict(face=-14, item=0.48, gaze=(0, 0.6), blink=0.0)),              # looks at you
        (3.5, dict(face=-14, item=0.48, gaze=(0, 0.6))),
        (4.2, dict(face=12, item=0.0, out=0.0, gaze=(0, -0.6))),                # no: back it goes
        (4.5, dict(face=16, item=0.0, out=1.0, gaze=(0, -0.7))),
        (5.1, dict(face=-14, item=0.0, out=1.0, drive=-60.0, gaze=(0, 0.5))), (5.6, dict(face=-14, item=0.0, out=1.0, drive=-60.0, gaze=(0, 0.5)))]
VIEW = (-38, 18)
