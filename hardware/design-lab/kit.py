#!/usr/bin/env python3
"""bot00 design lab: the shared kit every team designs with, and the rig every design is measured on.

A design is one file, design.py, with a function build() that returns a Design (below).
Measure and draw it:

    python kit.py path/to/team_folder            writes metrics.json and preview.png into that folder
    python kit.py path/to/team_folder --stl OUT  also saves the printable STL files into OUT
    python kit.py path/to/team_folder --no-picture

Needs: pip install manifold3d trimesh numpy pillow
Units are millimetres and grams. Robot axes: +x forward, +y left, +z up, the floor is z = 0.
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, OpType

# ---- facts every team shares -------------------------------------------------------------
BED = 250.0            # usable P1S bed and height
PETG = 1.27            # g per cm3
FILL = 0.65            # share of a part's volume that is plastic at 3 walls, 15% infill (an estimate)
SHRINK_XY = 0.9962     # measured in PETG: parts are saved this much larger along the bed

# LEGO studs: final sizes from four rounds of printed fit tests. Do not change them.
STUD_PITCH = 8.0
STUD_D = 5.20
STUD_H = 2.4           # prints 2.5
STUD_EDGE = 0.2
STUD_SEG = 20          # facets, kept low so pictures draw quickly; the final files use 48
M3_CLEAR = 3.4         # clearance hole for an M3 screw
M3_TAP = 2.8           # an M3 screw cuts its own thread in this
PILOT_D = 1.6          # pilot hole for the small screws packed with the servos

# FS90R continuous servo with its 60 mm wheel (data sheet, not test-fitted)
WHEEL_D = 60.0
WHEEL_W = 8.0
SERVO_L = 23.2         # case, long side
SERVO_W = 12.5         # case, short side
SERVO_TAB_Z = 16.0     # case bottom to the underside of the mounting tabs
SERVO_SCREW_PITCH = 27.8
SERVO_SHAFT_OFF = 5.6  # the output shaft sits this far from the middle of the case
SERVO_GAP = 23.8       # opening a servo case slides into
SERVO_G, WHEEL_G = 10.0, 9.0
SERVO_STALL_KGCM = (1.3, 1.5)      # at 4.8 V and 6 V
SERVO_RPM = (110, 130)             # no load, at 4.8 V and 6 V

# the phone: the largest one to design for, and the one in the brief's tests
PHONE_MAX = dict(w=84.0, h=170.0, t=21.0, bump_from=170.0 * 2 / 3, bump=14.0, grams=326.0)   # 35 mm deep in the upper third
PHONE_17PM = dict(w=78.0, h=163.4, t=8.75, bump_from=163.4 - 40.0, bump=4.5, grams=233.0)   # iPhone 17 Pro Max, no case


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_z(x, y, z0, z1, d, seg=32):
    return Manifold.cylinder(z1 - z0, d / 2.0, d / 2.0, seg).translate([x, y, z0])


def cyl_y(x, z, y0, y1, d, seg=32):
    return Manifold.cylinder(y1 - y0, d / 2.0, d / 2.0, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def cyl_x(y, z, x0, x1, d, seg=32):
    return Manifold.cylinder(x1 - x0, d / 2.0, d / 2.0, seg).rotate([0, 90, 0]).translate([x0, y, z])


def rounded_rect(lx, ly, r):
    """Outline centred on the origin, for .extrude(height)."""
    if r <= 0:
        return CrossSection.square([lx, ly], True)
    return CrossSection.square([lx - 2 * r, ly - 2 * r], True).offset(r, JoinType.Round, 2.0, 48)


def slab(lx, ly, r, z0, z1, cx=0.0, cy=0.0):
    return rounded_rect(lx, ly, r).extrude(z1 - z0).translate([cx, cy, z0])


def union(parts):
    return Manifold.batch_boolean(list(parts), OpType.Add)


def hull(points):
    return Manifold.hull_points([tuple(p) for p in points])


def extrude_xz(polys, y0, y1):
    """A side view (closed outlines of (x, z) points, later ones added to the first) pushed along y from y0 to y1."""
    cs = CrossSection([polys[0]])
    for p in polys[1:]:
        cs = cs + CrossSection([p])
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def stud(x, y, z):
    r, e = STUD_D / 2.0, STUD_EDGE
    body = Manifold.cylinder(STUD_H - e + 0.1, r, r, STUD_SEG).translate([0, 0, -0.1])
    top = Manifold.cylinder(e, r, r - e, STUD_SEG).translate([0, 0, STUD_H - e])
    return (body + top).translate([x, y, z])


def stud_spots(nx, ny, cx=0.0, cy=0.0):
    """Centres of an nx by ny field of studs centred on (cx, cy). M3 holes go on the corners between four studs."""
    return [(cx + STUD_PITCH * (i - (nx - 1) / 2.0), cy + STUD_PITCH * (j - (ny - 1) / 2.0)) for i in range(nx) for j in range(ny)]


def studs(nx, ny, z, cx=0.0, cy=0.0, keep=None):
    spots = [s for s in stud_spots(nx, ny, cx, cy) if keep is None or keep(*s)]
    return union([stud(x, y, z) for x, y in spots]), len(spots)


def servo_and_wheel(shaft_x, axle_z, sy, y_face, case_dir):
    """An FS90R lying on its side with its wheel. sy = +1 on the left, -1 on the right. y_face is the
    outer face of the plate its tabs screw to. case_dir = +1 if the case reaches toward +x from the shaft.
    Returns (servo solid, wheel solid, x of the case middle)."""
    case_x = shaft_x + case_dir * SERVO_SHAFT_OFF
    ya, yb = sorted((y_face - sy * SERVO_TAB_Z, y_face + sy * 6.8))
    case = box(case_x - SERVO_L / 2, case_x + SERVO_L / 2, ya, yb, axle_z - SERVO_W / 2, axle_z + SERVO_W / 2)
    ya, yb = sorted((y_face, y_face + sy * 2.5))
    tabs = box(case_x - 16.2, case_x + 16.2, ya, yb, axle_z - SERVO_W / 2, axle_z + SERVO_W / 2)
    ya, yb = sorted((y_face + sy * 14.0, y_face + sy * (14.0 + WHEEL_W)))
    return case + tabs, cyl_y(shaft_x, axle_z, ya, yb, WHEEL_D, 64), case_x


PHONE_CORNER = 12.0      # corner radius of a real phone seen from the front; typical, not measured


def phone_solid(spec, rounded=False):
    """Phone in its own axes: back face on x = 0, screen on x = +t, bottom edge on z = 0, centred on y.
    The camera bump sticks out of the back (toward -x) above bump_from."""
    w, h, t = spec["w"], spec["h"], spec["t"]
    body = rounded_rect(t, w, min(3.0, t / 2 - 0.5)).extrude(h).translate([t / 2, 0, 0])
    bump = box(-spec["bump"], 0.5, -w / 2 + 4, w / 2 - 4, spec["bump_from"], h - 4)
    if rounded:            # real corners: a small claw that catches a square corner can miss this one
        body = body ^ rounded_rect(w, h, PHONE_CORNER).extrude(t + 2).rotate([90, 0, 90]).translate([-1, 0, h / 2])
    return body + bump


def battery_4aa():
    """4 x AA holder with cells, lying flat, centred on the origin, bottom on z = 0. 105 g."""
    return box(-29, 29, -31, 31, 0, 16)


def board_pico():
    """Pico 2 W on the Waveshare Pico Servo Driver, centred, PCB bottom on z = 0 (stand it on 3 mm spacers). 45 g."""
    return box(-32.5, 32.5, -28, 28, 0, 1.6) + box(-26, 25, -10.5, 10.5, 1.6, 12)


def n20(shaft_x, axle_z, sy, y_face, encoder=True):
    """An N20 geared motor lying across the robot, its shaft pointing outward through a wall. sy = +1 on the left, -1 on
    the right. y_face = outer face of that wall; the gearbox stands against its inner side (wall 3 mm assumed).
    Returns (motor solid, y where the shaft ends). Common sizes, 10 x 12 mm; measure yours. About 18 g with encoder, 10 g without."""
    inner = y_face - sy * 3.0
    long = 24.0 + (10.0 if encoder else 0.0)
    ya, yb = sorted((inner, inner - sy * long))
    sa, sb = sorted((inner, inner + sy * 10.0))
    return box(shaft_x - 6, shaft_x + 6, ya, yb, axle_z - 5, axle_z + 5) + cyl_y(shaft_x, axle_z, sa, sb, 3.0, 16), inner + sy * 10.0


def camera_board():
    """A thumb-sized Wi-Fi camera board (XIAO ESP32S3 Sense class): 21 x 17.5 x 15 mm, about 8 g with lens and antenna (a guess).
    Lens looks toward +x, its front on x = 0, the board behind it, centred on y and z."""
    return box(-15, -3, -8.75, 8.75, -10.5, 10.5) + cyl_x(0, 0, -3, 0, 8, 24)


def motor_driver():
    """A dual motor driver board (DRV8833 class), 21 x 13 x 4 mm, 2 g: two motors each. Flat, centred, bottom on z = 0."""
    return box(-10.5, 10.5, -6.5, 6.5, 0, 4)


def cable_probe_z(x, y, z0, z1, d):
    """A plug-sized passage straight up through the decks. A servo plug needs 9 mm; a USB plug 13 mm."""
    return cyl_z(x, y, z0, z1, d, 24)


class Design:
    """What build() returns."""

    def __init__(self, team, name, tagline=""):
        self.team, self.name, self.tagline = team, name, tagline
        self.printed, self.bought, self.wheels, self.future, self.cable = [], [], [], [], []
        self.phone_place = None
        self.phone_sideways = False
        self.iphone_place, self.iphone_swap = None, {}
        self.notes = {}

    def add_print(self, name, placed, as_printed, color, count=None):
        """placed: the part where it sits on the robot (one solid, or a list for several copies).
        as_printed: one copy turned the way it prints, sitting on z = 0."""
        placed = placed if isinstance(placed, (list, tuple)) else [placed]
        self.printed.append(dict(name=name, placed=list(placed), as_printed=as_printed, color=tuple(color), count=count or len(placed)))

    def add_bought(self, name, solid, grams, color, kind="part"):
        """kind: servo, wheel, battery, board or part."""
        self.bought.append(dict(name=name, solid=solid, grams=float(grams), color=tuple(color), kind=kind))

    def add_wheel(self, x, y, r=WHEEL_D / 2.0, w=WHEEL_W, driven=True):
        """Where a wheel touches the floor: (x, y) of the middle of its tread."""
        self.wheels.append(dict(x=float(x), y=float(y), r=float(r), w=float(w), driven=bool(driven)))

    def set_phone(self, place, sideways=False):
        """place(solid) moves a phone from its own axes (see phone_solid) to where it sits on the robot.
        The phone may stand upright or lie on its long side (rotate it about its own x axis inside place);
        pass sideways=True in that case so the picture draws the face the right way up."""
        self.phone_place = place
        self.phone_sideways = bool(sideways)

    def fit_iphone(self, place, swap=None):
        """How the iPhone 17 Pro Max sits, if that differs from the largest phone: place(solid) as in set_phone,
        and swap = {name of a printed part: solid where it sits now, or None if it is taken off}. A name that is not
        on the car yet (a spacer, say) is added. The rig then measures the iPhone with those parts in place."""
        self.iphone_place, self.iphone_swap = place, dict(swap or {})

    def add_future(self, name, solid, color=(0.85, 0.25, 0.75), grams=0.0, replaces=()):
        """A sensor or computer the design leaves room for. Drawn in its own picture; not part of today's weight.
        replaces: names of today's parts, or of other future parts, that come off when this one goes on."""
        self.future.append(dict(name=name, solid=solid, color=tuple(color), grams=float(grams), replaces=tuple(replaces)))

    def add_cable_hole(self, name, probe):
        """A passage for cables, given as the solid a plug sweeps through (see cable_probe_z). The rig checks
        that no printed part is in its way. The brief needs: wheel_fl, wheel_fr, wheel_rl, wheel_rr, center, front, rear."""
        self.cable.append(dict(name=name, probe=probe))


# ---- measuring -------------------------------------------------------------------------------
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)


def _bounds(m):
    b = m.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def _overlap(a, b):
    la, ha = _bounds(a)
    lb, hb = _bounds(b)
    if np.any(la > hb) or np.any(lb > ha):
        return 0.0
    return (a ^ b).volume()


def _centroid(m):
    tm = to_trimesh(m)
    return np.asarray(tm.center_mass if tm.is_watertight else tm.centroid)


def _ramp_angle(pts, axle_x, r, sign):
    """Largest ramp angle the wheel at axle_x can drive onto before a body point ahead of it touches the ramp.
    sign = +1 looks ahead of the front wheel, -1 behind the rear one."""
    u = (pts[:, 0] - axle_x) * sign
    z = pts[:, 1]
    best = 90.0
    for deg in np.arange(1.0, 90.01, 0.5):
        t = math.radians(deg)
        x0 = r * math.tan(t / 2.0)                    # where the ramp tangent to the tyre meets the floor
        if np.any((u > x0) & (z < (u - x0) * math.tan(t) - 1e-6)):
            best = deg - 0.5
            break
    return best


def measure(d):
    out = dict(team=d.team, name=d.name, tagline=d.tagline, problems=[])
    prob = out["problems"]
    place = d.phone_place
    phone_max = place(phone_solid(PHONE_MAX)) if place else None

    # ---- weight and balance, with the heaviest phone
    items = []
    for p in d.printed:
        for s in p["placed"]:
            items.append((p["name"], s.volume() / 1000.0 * PETG * FILL, _centroid(s)))
    for b in d.bought:
        items.append((b["name"], b["grams"], _centroid(b["solid"])))
    if phone_max is not None:
        items.append(("phone (heaviest)", PHONE_MAX["grams"], _centroid(phone_max)))
    mass = sum(g for _, g, _ in items)
    cg = sum(g * c for _, g, c in items) / mass
    printed_g = sum(g for n, g, _ in items if n in [p["name"] for p in d.printed])
    out["mass_g"] = round(mass, 1)
    out["printed_g"] = round(printed_g, 1)
    out["balance_point_mm"] = [round(float(v), 1) for v in cg]
    if not d.wheels:
        prob.append("no wheels declared")
        return out
    xs = [w["x"] for w in d.wheels]
    ys = [abs(w["y"]) for w in d.wheels]
    xf, xr, half_track, r = max(xs), min(xs), min(ys), d.wheels[0]["r"]
    df, db, ds = xf - cg[0], cg[0] - xr, half_track - abs(cg[1])
    h = cg[2]
    slope = math.radians(25.0)
    drive = [w for w in d.wheels if w["driven"]]
    out["wheelbase_mm"], out["track_mm"] = round(xf - xr, 1), round(2 * half_track, 1)
    out["tips_forward_at_deg"] = round(math.degrees(math.atan2(df, h)), 1)
    out["tips_backward_at_deg"] = round(math.degrees(math.atan2(db, h)), 1)
    out["tips_sideways_at_deg"] = round(math.degrees(math.atan2(ds, h)), 1)
    # on a 25 degree slope: how hard it can brake going down nose first, or start going up, before it pitches over
    out["on_25deg_max_brake_g_nose_down"] = round(math.cos(slope) * df / h - math.sin(slope), 2)
    out["on_25deg_max_accel_g_nose_up"] = round(math.cos(slope) * db / h - math.sin(slope), 2)
    out["on_flat_max_brake_g"] = round(df / h, 2)
    out["grip_needed_on_25deg"] = round(math.tan(slope), 2)
    for label, crr in (("hard_floor", 0.02), ("carpet", 0.10)):
        need = mass / 1000.0 * 9.81 * (math.sin(slope) + crr * math.cos(slope)) * (r / 1000.0) / max(len(drive), 1)   # N m per wheel
        kgcm = need / 9.81 * 100.0
        out["torque_per_wheel_kgcm_25deg_%s" % label] = round(kgcm, 2)
        out["share_of_stall_at_4.8V_25deg_%s" % label] = round(kgcm / SERVO_STALL_KGCM[0], 2)
    out["top_speed_m_s"] = [round(rpm / 60.0 * math.pi * 2 * r / 1000.0, 2) for rpm in SERVO_RPM]
    weight_front = db / (df + db)
    out["weight_on_front_axle"] = round(weight_front, 2)

    # ---- clearances: everything that is not a wheel or the phone
    body = [s for p in d.printed for s in p["placed"]] + [b["solid"] for b in d.bought if b["kind"] != "wheel"]
    V = np.concatenate([np.asarray(s.to_mesh().vert_properties)[:, :3] for s in body])
    out["lowest_point_mm"] = round(float(V[:, 2].min()), 1)
    inner = half_track - d.wheels[0]["w"] / 2.0 - 1.0
    belly = V[(V[:, 0] > xr) & (V[:, 0] < xf) & (np.abs(V[:, 1]) < inner)]
    mid = V[(np.abs(V[:, 0] - (xf + xr) / 2.0) < (xf - xr) * 0.2) & (np.abs(V[:, 1]) < inner)]
    out["belly_clearance_mm"] = round(float(belly[:, 2].min()), 1) if len(belly) else None
    out["belly_clearance_mid_mm"] = round(float(mid[:, 2].min()), 1) if len(mid) else None
    if len(belly):
        a = np.degrees(np.arctan2(belly[:, 2], belly[:, 0] - xr) + np.arctan2(belly[:, 2], xf - belly[:, 0]))
        out["crest_angle_deg"] = round(float(a.min()), 1)          # sharpest crest it can straddle without the belly touching
    P = V[:, [0, 2]]
    out["approach_angle_deg"] = _ramp_angle(P, xf, r, +1)
    out["departure_angle_deg"] = _ramp_angle(P, xr, r, -1)
    hi = [s for p in d.printed for s in p["placed"]] + [b["solid"] for b in d.bought] + ([phone_max] if phone_max is not None else [])
    lo_hi = [_bounds(s) for s in hi]
    lo, top = np.min([a for a, _ in lo_hi], axis=0), np.max([b for _, b in lo_hi], axis=0)
    out["size_mm"] = [round(float(v), 1) for v in (top - lo)]
    out["height_mm"] = round(float(top[2]), 1)

    # ---- things that touch when they should not
    solids = [(p["name"] + ("#%d" % (i + 1) if len(p["placed"]) > 1 else ""), s) for p in d.printed for i, s in enumerate(p["placed"])]
    solids += [(b["name"], b["solid"]) for b in d.bought]
    if phone_max is not None:
        solids.append(("phone (largest)", phone_max))
    clash = []
    for i in range(len(solids)):
        for j in range(i + 1, len(solids)):
            v = _overlap(solids[i][1], solids[j][1])
            if v > 0.5:
                clash.append([solids[i][0], solids[j][0], round(v, 1)])
    out["collisions_mm3"] = clash
    if clash:
        prob.append("%d pairs of parts overlap" % len(clash))
    fut = []
    for f in d.future:
        for n, s in solids:
            if n.split("#")[0] in f["replaces"]:
                continue
            v = _overlap(f["solid"], s)
            if v > 0.5:
                fut.append([f["name"], n, round(v, 1)])
    for i, f in enumerate(d.future):
        for g in d.future[i + 1:]:
            if g["name"] in f["replaces"] or f["name"] in g["replaces"]:
                continue
            v = _overlap(f["solid"], g["solid"])
            if v > 0.5:
                fut.append([f["name"], g["name"], round(v, 1)])
    out["future_parts"] = [f["name"] for f in d.future]
    out["future_collisions_mm3"] = fut

    # ---- the phone in its holder
    if place is None:
        prob.append("no phone placement")
    else:
        lo_ph, hi_ph = _bounds(phone_max)
        printed_all = union([s for p in d.printed for s in p["placed"]]) ^ box(lo_ph[0] - 45, hi_ph[0] + 45, lo_ph[1] - 45, hi_ph[1] + 45, lo_ph[2] - 45, hi_ph[2] + 45)
        near = box(lo_ph[0] - 45, hi_ph[0] + 45, lo_ph[1] - 45, hi_ph[1] + 45, lo_ph[2] - 45, hi_ph[2] + 45)
        res = {}
        for label, spec in (("largest", PHONE_MAX), ("iphone_17_pro_max", PHONE_17PM)):
            put, holder = place, printed_all
            if label != "largest" and d.iphone_place is not None:
                put = d.iphone_place
                keep = [s for p in d.printed if p["name"] not in d.iphone_swap for s in p["placed"]]
                new = [s for s in d.iphone_swap.values() if s is not None]
                for n, s in d.iphone_swap.items():
                    hit = 0.0 if s is None else sum(_overlap(s, k) for k in keep)
                    if hit > 0.5:
                        prob.append("with the iPhone fitted, %s overlaps other parts (%.0f mm3)" % (n, hit))
                holder = union(keep + new) ^ near
            ph = phone_solid(spec)
            hit = _overlap(put(ph), holder)
            ph = phone_solid(spec, rounded=True)       # must fit with square corners, must be held with round ones
            hit_r = _overlap(put(ph), holder)
            # name the directions as a person standing behind the robot would, whichever way the phone is turned
            org = _centroid(put(box(-1, 1, -1, 1, -1, 1)))
            ey = _centroid(put(box(-1, 1, 99, 101, -1, 1))) - org
            ez = _centroid(put(box(-1, 1, -1, 1, 99, 101))) - org
            up, side = ((0, 0, 1), (0, 1, 0)) if abs(ez[2]) >= abs(ey[2]) else ((0, 1, 0), (0, 0, 1))
            if (ez if up[2] else ey)[2] < 0:
                up = tuple(-v for v in up)
            if (ey if side[1] else ez)[1] < 0:
                side = tuple(-v for v in side)
            ways = dict(toward_screen=(1, 0, 0), toward_back=(-1, 0, 0), left_end=side, right_end=tuple(-v for v in side),
                        down=tuple(-v for v in up), up_and_out=up)
            play = {}
            for name, vec in ways.items():
                free = None
                for s in np.concatenate([np.arange(0.5, 4.01, 0.5), np.arange(5.0, 40.01, 1.0)]):
                    if _overlap(put(ph.translate([vec[0] * s, vec[1] * s, vec[2] * s])), holder) > hit_r + 2.0:
                        free = round(float(s) - (0.5 if s <= 4 else 1.0), 1)
                        break
                play[name] = free if free is not None else "not stopped within 40 mm"
            # how far it can rock forward about its lower front edge, as it would when the car stops nose down
            ax = np.cross(up, (1, 0, 0))
            foot = -spec["w"] / 2 * abs(up[1]) if up[1] else (0.0 if up[2] > 0 else spec["h"])
            piv = np.array([spec["t"], foot * (1 if up[1] > 0 else -1) if up[1] else 0.0, 0.0 if up[1] else foot])
            rock = "falls forward"
            for a in np.concatenate([np.arange(0.5, 5.01, 0.5), np.arange(6.0, 30.01, 1.0)]):
                m = ph.translate(list(-piv)).rotate([float(v) * float(a) for v in ax]).translate(list(piv))
                if _overlap(put(m), holder) > hit_r + 2.0:
                    rock = round(float(a) - (0.5 if a <= 5 else 1.0), 1)
                    break
            screen = put(box(spec["t"], spec["t"] + 3.0, -spec["w"] / 2 + 4, spec["w"] / 2 - 4, 6, spec["h"] - 6))
            res[label] = dict(overlap_with_holder_mm3=round(hit, 1), play_before_stopped_mm=play, rocks_forward_deg=rock,
                              screen_covered_share=round(_overlap(screen, holder) / screen.volume(), 3))
            if hit > 2.0:
                prob.append("the %s phone does not fit its holder (overlap %.0f mm3)" % (label, hit))
            if isinstance(rock, str) or rock > 2.0:
                prob.append("the %s phone rocks forward: %s" % (label, rock if isinstance(rock, str) else "%s degrees" % rock))
            loose = [n for n, v in play.items() if n != "up_and_out" and (isinstance(v, str) or v > 1.0)]
            if loose:
                prob.append("the %s phone can move more than 1 mm: %s" % (label, ", ".join("%s %s" % (n, play[n]) for n in loose)))
        out["phone"] = res
        out["phone_sideways"] = bool(getattr(d, "phone_sideways", False))
        c = _centroid(phone_max)
        out["phone_middle_height_mm"] = round(float(c[2]), 1)

    # ---- cable passages
    need = ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "center", "front", "rear"]
    have = {}
    if d.cable:
        printed_all = union([s for p in d.printed for s in p["placed"]])
        for c in d.cable:
            lo_c, hi_c = _bounds(c["probe"])
            size = sorted(float(v) for v in (hi_c - lo_c))
            blocked = _overlap(c["probe"], printed_all)
            have[c["name"]] = dict(passage_mm=[round(size[0], 1), round(size[1], 1)], blocked_mm3=round(blocked, 1))
            if blocked > 0.5:
                prob.append("cable passage %s is blocked" % c["name"])
    out["cable_passages"] = have
    for n in need:
        if n not in have:
            prob.append("no cable passage named %s" % n)

    # ---- can it be printed
    parts = []
    for p in d.printed:
        m = p["as_printed"]
        tm = to_trimesh(m)
        lo_p, hi_p = tm.bounds
        size = hi_p - lo_p
        nz = tm.face_normals[:, 2]
        cz = tm.triangles_center[:, 2]
        over = float(tm.area_faces[(nz < -0.766) & (cz > lo_p[2] + 0.3)].sum())
        row = dict(name=p["name"], count=p["count"], size_mm=[round(float(v), 1) for v in size], grams_each=round(m.volume() / 1000.0 * PETG * FILL, 1),
                   watertight=bool(tm.is_watertight), pieces=len(m.decompose()), sits_on_bed=bool(abs(lo_p[2]) < 0.05),
                   fits_bed=bool(size[0] <= BED and size[1] <= BED and size[2] <= BED), overhang_or_bridge_mm2=round(over, 0))
        parts.append(row)
        if not row["watertight"] or row["pieces"] != 1:
            prob.append("%s is not one closed solid" % p["name"])
        if not row["fits_bed"]:
            prob.append("%s does not fit the printer" % p["name"])
        if not row["sits_on_bed"]:
            prob.append("%s does not sit on the bed (its lowest point is not z = 0)" % p["name"])
    out["printed_parts"] = parts
    out["print_pieces_total"] = int(sum(p["count"] for p in d.printed))
    out["notes"] = d.notes
    return out


# ---- drawing -----------------------------------------------------------------------------------
def _camera(azim, elev):
    a, e = math.radians(azim), math.radians(elev)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    r = np.cross([0.0, 0.0, 1.0], f)
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(f, r), f])


def raster(scene, azim, elev, w, h, ss=2, bg=(1.0, 1.0, 1.0)):
    """Small depth-buffer renderer: scene is [(solid, colour)], returns an h x w x 3 picture."""
    cam = _camera(azim, elev)
    light = np.array([-0.45, 0.55, 0.70])
    light /= np.linalg.norm(light)
    tris, cols = [], []
    for m, col in scene:
        mesh = m.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3]
        f = np.asarray(mesh.tri_verts)
        if len(f) == 0:
            continue
        world = v[f]
        nw = np.cross(world[:, 1] - world[:, 0], world[:, 2] - world[:, 0])
        ln = np.linalg.norm(nw, axis=1)
        ok = ln > 1e-9
        world, nw = world[ok], nw[ok] / ln[ok][:, None]
        t = world @ cam.T
        facing = (nw @ cam[2]) > 0
        shade = 0.36 + 0.64 * np.clip(nw @ light, 0, 1)
        tris.append(t[facing])
        cols.append(np.outer(shade[facing], np.array(col)))
    T, C = np.concatenate(tris), np.concatenate(cols)
    W, H = w * ss, h * ss
    lo, hi = T[:, :, :2].reshape(-1, 2).min(0), T[:, :, :2].reshape(-1, 2).max(0)
    k = min(W * 0.90 / (hi[0] - lo[0]), H * 0.86 / (hi[1] - lo[1]))
    PX = (T[:, :, 0] - (lo[0] + hi[0]) / 2) * k + W / 2
    PY = H * 0.53 - (T[:, :, 1] - (lo[1] + hi[1]) / 2) * k
    far = -1e9
    zbuf = np.full((H, W), far)
    img = np.ones((H, W, 3)) * np.array(bg)
    for i in range(len(T)):
        x, y, z = PX[i], PY[i], T[i, :, 2]
        x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), W - 1)
        y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), H - 1)
        if x0 > x1 or y0 > y1:
            continue
        dd = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(dd) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / dd
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / dd
        l2 = 1 - l0 - l1
        zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (zz > sub)
        sub[upd] = zz[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = C[i]
    zc = np.where(zbuf <= far, -400.0, zbuf)
    jump = np.zeros((H, W))
    jump[1:, :] = np.maximum(jump[1:, :], np.abs(zc[1:, :] - zc[:-1, :]))
    jump[:, 1:] = np.maximum(jump[:, 1:], np.abs(zc[:, 1:] - zc[:, :-1]))
    img[jump > 2.5] *= 0.35
    return img.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))


def _beds(d):
    """Lay the printed parts out on beds, biggest first, in rows."""
    todo = []
    for p in d.printed:
        lo, hi = _bounds(p["as_printed"])
        for _ in range(p["count"]):
            todo.append((p, lo, hi))
    todo.sort(key=lambda t: -(t[2][0] - t[1][0]) * (t[2][1] - t[1][1]))
    beds, gap = [], 6.0
    for p, lo, hi in todo:
        sx, sy = hi[0] - lo[0], hi[1] - lo[1]
        done = False
        for bed in beds:
            for row in bed["rows"]:
                if row["x"] + sx <= BED and sy <= row["h"]:
                    bed["items"].append((p, row["x"] - lo[0], row["y"] - lo[1]))
                    row["x"] += sx + gap
                    done = True
                    break
            if not done and bed["y"] + sy <= BED:
                bed["rows"].append(dict(x=sx + gap, y=bed["y"], h=sy))
                bed["items"].append((p, -lo[0], bed["y"] - lo[1]))
                bed["y"] += sy + gap
                done = True
            if done:
                break
        if not done:
            beds.append(dict(rows=[dict(x=sx + gap, y=0.0, h=sy)], items=[(p, -lo[0], -lo[1])], y=sy + gap))
    scene = []
    for k, bed in enumerate(beds):
        ox = k * (BED + 20.0)
        scene.append((box(ox, ox + BED, 0, BED, -1.5, 0), (0.80, 0.80, 0.78)))
        for p, x, y in bed["items"]:
            scene.append((p["as_printed"].translate([ox + x, y, 0]), p["color"]))
    return scene, len(beds)


def draw(d, path, metrics=None):
    from PIL import Image, ImageDraw
    place = d.phone_place
    phone = [(place(phone_solid(PHONE_MAX)), (0.16, 0.17, 0.20))] if place else []
    tf = PHONE_MAX["t"]
    if getattr(d, "phone_sideways", False):       # eyes side by side along the phone's long edge
        eyes = cyl_x(0, 67, tf + 0.5, tf + 1.4, 20) + cyl_x(0, 103, tf + 0.5, tf + 1.4, 20)
    else:
        eyes = cyl_x(-16, 104, tf + 0.5, tf + 1.4, 20) + cyl_x(16, 104, tf + 0.5, tf + 1.4, 20)
    screen = [(place(box(PHONE_MAX["t"], PHONE_MAX["t"] + 0.6, -36, 36, 8, 162)), (0.05, 0.05, 0.07)),
              (place(eyes), (0.97, 0.97, 0.97))] if place else []
    printed = [(s, p["color"]) for p in d.printed for s in p["placed"]]
    bought = [(b["solid"], b["color"]) for b in d.bought]
    future = [(f["solid"], f["color"]) for f in d.future]
    floor = []
    car = printed + bought
    beds, n_beds = _beds(d)
    w, h = 760, 560
    views = [
        ("Front, with the largest phone (white dots = the face on its screen)", car + phone + screen, -52, 20),
        ("Rear", car + phone, 128, 24),
        ("Side", car + phone + screen, -90, 0),
        ("Top, phone removed", car, -90, 89),
        ("Room left for later sensors and a computer (pink)" if future else "Front, phone removed", car + future + (phone if future else []), -40, 30),
        ("As it prints: %d bed%s, %d pieces" % (n_beds, "" if n_beds == 1 else "s", sum(p["count"] for p in d.printed)), beds, -62, 40),
    ]
    sheet = Image.new("RGB", (3 * w, 2 * h + 46), "white")
    dr = ImageDraw.Draw(sheet)
    dr.text((14, 8), "%s  -  %s" % (d.team, d.name), fill=(10, 10, 10))
    dr.text((14, 24), d.tagline, fill=(70, 70, 70))
    for k, (title, scene, azim, elev) in enumerate(views):
        pic = Image.fromarray((np.clip(raster(scene + floor, azim, elev, w, h), 0, 1) * 255).astype(np.uint8))
        ImageDraw.Draw(pic).text((12, 8), title, fill=(30, 30, 30))
        sheet.paste(pic, ((k % 3) * w, 46 + (k // 3) * h))
    sheet.save(path)


def save_stl(d, outdir):
    os.makedirs(outdir, exist_ok=True)
    grow = 1.0 / SHRINK_XY
    for p in d.printed:
        name = "%s.stl" % p["name"].lower().replace(" ", "_")
        to_trimesh(p["as_printed"].scale([grow, grow, 1.0])).export(os.path.join(outdir, name))
        print("saved", name, "(print %d)" % p["count"])


def load(folder):
    path = os.path.join(os.path.abspath(folder), "design.py")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("design_" + os.path.basename(os.path.abspath(folder)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    global STUD_SEG
    folder = sys.argv[1]
    if "--stl" in sys.argv:
        STUD_SEG = 48                              # the fit-tested studs had 48 facets
    d = load(folder)
    m = measure(d)
    with open(os.path.join(folder, "metrics.json"), "w") as f:
        json.dump(m, f, indent=1)
    print(json.dumps(m, indent=1))
    if "--stl" in sys.argv:
        save_stl(d, sys.argv[sys.argv.index("--stl") + 1])
    if "--no-picture" not in sys.argv:
        draw(d, os.path.join(folder, "preview.png"), m)
        print("wrote", os.path.join(folder, "preview.png"))
    print("PROBLEMS:" if m["problems"] else "no problems found by the rig", *m["problems"], sep="\n  ")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kit                                     # run as the same module the designs import
    kit.main()
