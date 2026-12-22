#!/usr/bin/env python3
"""bot00 design lab: the driving test. Puts a design into a physics simulator (MuJoCo) and drives it.

    python drive.py path/to/team_folder      writes drive.json into that folder and prints it

Needs: pip install mujoco manifold3d trimesh numpy scipy pillow

What is simulated: the car as one stiff body with the rig's own weights, its real underside, four driven
wheels with the FS90R's data-sheet torque and speed at 4.8 V, and speed changes ramped as the firmware does.
What is NOT: flexing plastic, the phone shifting in its holder, battery sag, servo differences, or real
carpet. Carpet here is extra rolling drag plus the pile taking up part of the clearance. Use the results to compare
designs with each other; a real floor has the last word.
"""
import json
import math
import os
import sys

import mujoco
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit

G = 9.81
STALL = kit.SERVO_STALL_KGCM[0] * G / 100.0        # N m
W0 = kit.SERVO_RPM[0] * 2 * math.pi / 60.0          # rad/s with no load
RAMP_S = 0.6                                       # time from rest to full speed: firmware ramps 150 units/s over 90
STOP_S = 0.3                                       # and stops twice as quickly
GEAR = 0.08 * STALL                                # friction in the servo's own gears (assumed; the data sheet does not say)
ROTOR = 2e-4                                       # kg m2: the spinning motor seen through its gears (assumed)
SLOW = 0.4                                         # share of full speed used for obstacles, so a run-up does not hide a weak climb
PILE = 6.0                                         # mm of carpet pile the wheels sink through
FLOORS = {"wood": dict(mu=0.7, crr=0.02), "carpet": dict(mu=0.9, crr=0.10)}


def body_data(d, phone):
    """Mass, centre and inertia of everything but the wheels (kg, m), and the underside as small boxes."""
    items = [(s, s.volume() / 1000.0 * kit.PETG * kit.FILL) for p in d.printed for s in p["placed"]]
    items += [(b["solid"], b["grams"]) for b in d.bought if b["kind"] != "wheel"]
    solids = [s for s, _ in items]
    if phone:
        items.append((d.phone_place(kit.phone_solid(phone)), phone["grams"]))
    M, C, parts = 0.0, np.zeros(3), []
    for s, grams in items:
        tm = kit.to_trimesh(s)
        vol = abs(tm.volume)
        c = np.asarray(tm.center_mass) / 1000.0
        m = grams / 1000.0
        parts.append((m, c, np.asarray(tm.moment_inertia) / vol * m * 1e-6))
        M += m
        C += m * c
    C /= M
    J = np.zeros((3, 3))
    for m, c, j in parts:
        r = c - C
        J += j + m * (r @ r * np.eye(3) - np.outer(r, r))
    # underside: lowest solid point in every 8 mm cell
    cells, step = {}, 8.0
    for s in solids:
        lo, hi = kit._bounds(s)
        if lo[2] > 75:
            continue
        for x in np.arange(math.floor(lo[0] / step) * step, hi[0], step):
            for y in np.arange(math.floor(lo[1] / step) * step, hi[1], step):
                c = s ^ kit.box(x, x + step, y, y + step, -5, 80)
                if c.volume() > 1.0:
                    a, b = kit._bounds(c)
                    k = (round(x), round(y))
                    if k not in cells or a[2] < cells[k][0][2]:
                        cells[k] = (a, np.array([b[0], b[1], min(b[2], a[2] + 12)]))
    return M, C, J, list(cells.values())


def model(d, data, floor, extra="", mu=None):
    M, C, J, cells = data
    f = FLOORS[floor]
    mu = f["mu"] if mu is None else mu
    sink = PILE if floor == "carpet" else 0.0
    n = len(d.wheels)
    geoms = []
    for a, b in cells:
        a = a.copy()
        a[2] = max(a[2] - sink, 0.5)               # pile reaches up toward the belly
        c, h = (a + b) / 2000.0, np.maximum((b - a) / 2000.0, 0.0003)
        geoms.append('<geom type="box" pos="%.5f %.5f %.5f" size="%.5f %.5f %.5f" contype="2" conaffinity="1" friction="0.35 0.002 0.0001" mass="0"/>' % (*c, *h))
    wheels, acts = [], []
    for i, w in enumerate(d.wheels):
        r = w["r"] / 1000.0
        drag = f["crr"] * (M + 0.009 * n) * G / n * r + GEAR
        wheels.append('<body name="w%d" pos="%.5f %.5f %.5f"><joint name="j%d" type="hinge" axis="0 1 0" frictionloss="%.6f" armature="%.6f"/>'
                      '<geom name="g%d" type="ellipsoid" size="%.5f %.5f %.5f" mass="0.009" friction="%.3f 0.002 0.0001" contype="2" conaffinity="1"/></body>'
                      % (i, w["x"] / 1000, w["y"] / 1000, r, i, drag, ROTOR, i, r, w["w"] / 1000 * 1.5, r, mu))
        if w["driven"]:
            acts.append('<velocity name="m%d" joint="j%d" kv="%.5f" forcelimited="true" forcerange="-1 1"/>' % (i, i, STALL / (0.05 * W0)))
    jj = (J[0, 0], J[1, 1], J[2, 2], J[0, 1], J[0, 2], J[1, 2])
    xml = """<mujoco><compiler angle="radian"/><option timestep="0.001" cone="elliptic" impratio="10" integrator="implicitfast" noslip_iterations="8"/>
<worldbody><geom name="floor" type="plane" size="20 20 1" friction="0.01 0.002 0.0001" contype="1" conaffinity="2"/>%s
<body name="car" pos="0 0 0.001"><freejoint name="root"/><inertial pos="%.5f %.5f %.5f" mass="%.5f" fullinertia="%.4e %.4e %.4e %.4e %.4e %.4e"/>%s%s</body></worldbody>
<actuator>%s</actuator></mujoco>""" % (extra, *C, M, *jj, "".join(geoms), "".join(wheels), "".join(acts))
    m = mujoco.MjModel.from_xml_string(xml)
    m.geom("floor").friction[0] = 0.01              # the pair takes the larger friction, which is the wheel's
    return m


class Run:
    def __init__(self, d, m, yaw=0.0, start=(0, 0, 0), pitch=0.0, roll=0.0):
        self.d, self.m, self.s = d, m, mujoco.MjData(m)
        q = np.zeros(4)
        mujoco.mju_euler2Quat(q, np.array([roll, pitch, yaw]), "xyz")
        self.s.qpos[:3] = start
        self.s.qpos[2] += 0.001
        self.s.qpos[3:7] = q
        self.speed = np.zeros(2)                   # left, right, as a share of full speed
        self.side = [0 if w["y"] > 0 else 1 for w in d.wheels if w["driven"]]
        self.dof = [m.joint("j%d" % i).dofadr[0] for i, w in enumerate(d.wheels) if w["driven"]]
        self.max_pitch = 0.0

    def up(self):
        return self.s.body("car").xmat.reshape(3, 3)[:, 2].copy()

    def go(self, left, right, secs, ref=(0, 0, 1)):
        """Drive for secs; tracks how far the car leans away from the surface direction ref (its normal)."""
        ref = np.array(ref, float)
        for _ in range(int(secs / self.m.opt.timestep)):
            for k, tgt in enumerate((left, right)):
                rate = (1 / STOP_S if abs(tgt) < abs(self.speed[k]) else 1 / RAMP_S) * self.m.opt.timestep
                self.speed[k] += np.clip(tgt - self.speed[k], -rate, rate)
            for a, (k, dof) in enumerate(zip(self.side, self.dof)):
                w = self.s.qvel[dof] / W0           # the servo's torque falls in a straight line as its speed rises
                self.m.actuator_forcerange[a] = (-STALL * np.clip(1 + w, 0, 1), STALL * np.clip(1 - w, 0, 1))
                self.s.ctrl[a] = self.speed[k] * W0
            mujoco.mj_step(self.m, self.s)
            lean = math.degrees(math.acos(np.clip(self.up() @ ref, -1, 1)))
            self.max_pitch = max(self.max_pitch, lean)
        return self

    @property
    def pos(self):
        return self.s.body("car").xpos.copy()

    def yaw(self):
        x = self.s.body("car").xmat.reshape(3, 3)[:, 0]
        return math.atan2(x[1], x[0])


def bump(h, x=0.25, one_side=False):
    """A round rod of diameter h mm lying across the path, fixed down (harder than a pencil that can roll)."""
    r = h / 2000.0
    y0, hy = (0.10, 0.09) if one_side else (0.0, 0.3)
    return '<geom type="cylinder" size="%.5f %.3f" pos="%.3f %.3f %.5f" euler="1.5708 0 0" contype="1" conaffinity="2" friction="0.01 0.002 0.0001"/>' % (r, hy, x, y0, r)


def step(h, x=0.25):
    return '<geom type="box" size="1 0.5 %.5f" pos="%.3f 0 %.5f" contype="1" conaffinity="2" friction="0.01 0.002 0.0001"/>' % (h / 2000, 1 + x, h / 2000)


def ramp(deg, x=0.25, length=1.5):
    t = math.radians(deg)
    cx, cz = x + math.cos(t) * length / 2 + math.sin(t) * 0.01, math.sin(t) * length / 2 - math.cos(t) * 0.01
    return '<geom type="box" size="%.4f 0.6 0.01" pos="%.5f 0 %.5f" euler="0 %.6f 0" contype="1" conaffinity="2" friction="0.01 0.002 0.0001"/>' % (length / 2, cx, cz, -t)


def highest(d, data, floor, make, sizes, **kw):
    best = 0
    for h in sizes:
        r = Run(d, model(d, data, floor, make(h, **kw))).go(SLOW, SLOW, 6.0)
        if r.pos[0] - 0.25 < 0.12 or r.max_pitch > 60:
            break
        best = h
    return best


def ramp_climb(d, data, floor, deg, mu=None):
    n = (-math.sin(math.radians(deg)), 0, math.cos(math.radians(deg)))
    m = model(d, data, floor, ramp(deg), mu=mu)
    r = Run(d, m).go(1, 1, 2.6)
    on = r.pos[0] > 0.40
    r.max_pitch = 0.0
    r.go(0, 0, 0.8, n)                             # stop half way, then start again: the hard part
    a = r.pos[0]
    r.go(0, 0, 0.5, n)
    held = abs(r.pos[0] - a) < 0.01
    a = r.pos[0]
    r.go(1, 1, 1.2, n)
    up = r.pos[0] - a > 0.08
    return dict(climbs=bool(on), holds=bool(on and held), restarts=bool(on and up and r.max_pitch < 30), most_lean_deg=round(r.max_pitch, 1))


def ramp_down(d, data, floor, deg):
    """Nose down at full speed, then the firmware's stop."""
    t = math.radians(-deg)
    grav = (G * math.sin(-t), 0, -G * math.cos(t))
    m = model(d, data, floor)
    m.opt.gravity[:] = grav                        # a long slope is the same as tilted gravity
    r = Run(d, m).go(1, 1, 1.5)
    r.max_pitch = 0.0
    a = r.pos[0]
    r.go(0, 0, 1.0)
    return dict(tips=bool(r.max_pitch > 25), most_lean_deg=round(r.max_pitch, 1), stopping_mm=round((r.pos[0] - a) * 1000))


def across(d, data, floor, deg):
    m = model(d, data, floor)
    t = math.radians(deg)
    m.opt.gravity[:] = (0, -G * math.sin(t), -G * math.cos(t))
    r = Run(d, m).go(1, 1, 2.0)
    return dict(tips=bool(r.max_pitch > 25), slides_mm=round(abs(r.pos[1]) * 1000))


def turn(d, data, floor):
    r = Run(d, model(d, data, floor))
    r.go(-1, 1, 0.8)
    tot, last = 0.0, r.yaw()
    for _ in range(40):
        r.go(-1, 1, 0.05)
        y = r.yaw()
        tot += (y - last + math.pi) % (2 * math.pi) - math.pi
        last = y
    return round(math.degrees(abs(tot)) / 2.0)


PHONES = {"largest_phone": kit.PHONE_MAX, "iphone_17_pro_max": kit.PHONE_17PM}
RODS, STEPS = (6, 8, 10, 12, 15, 18, 22, 26, 30), (4, 6, 8, 10, 12, 15, 18, 22, 26, 30)


def straight(d, data, floor):
    r = Run(d, model(d, data, floor)).go(1, 1, 3.0)
    f = dict(straight_3s_mm=round(float(r.pos[0]) * 1000), drift_mm=round(abs(float(r.pos[1])) * 1000))
    r.max_pitch = 0.0
    r.go(0, 0, 1.0)
    f["stop_lean_deg"] = round(r.max_pitch, 1)
    return f


def grip_needed(d, data):
    for mu in np.arange(0.40, 1.21, 0.05):
        c = ramp_climb(d, data, "wood", 25, mu=mu)
        if c["restarts"] and c["holds"]:
            return round(float(mu), 2)
    return None


CHECKS = {
    "straight": straight,
    "turn_deg_per_s": turn,
    "highest_rod_mm": lambda d, b, f: highest(d, b, f, bump, RODS),
    "highest_rod_one_side_mm": lambda d, b, f: highest(d, b, f, bump, RODS, one_side=True),
    "highest_step_mm": lambda d, b, f: highest(d, b, f, step, STEPS),
    "ramp_25_up": lambda d, b, f: ramp_climb(d, b, f, 25),
    "ramp_25_down": lambda d, b, f: ramp_down(d, b, f, 25),
    "ramp_25_across": lambda d, b, f: across(d, b, f, 25),
}
_D, _B = None, {}


def _setup(folder):
    global _D, _B
    _D = kit.load(folder)
    _B = {k: body_data(_D, v) for k, v in PHONES.items()}


def _job(job):
    phone, floor, name = job
    if name == "grip":
        return job, grip_needed(_D, _B[phone])
    return job, CHECKS[name](_D, _B[phone], floor)


def test(folder, workers=4):
    from multiprocessing import get_context
    jobs = [(p, f, c) for c in CHECKS for p in PHONES for f in FLOORS] + [(p, "wood", "grip") for p in PHONES]
    out = {p: {f: {} for f in FLOORS} for p in PHONES}
    with get_context("spawn").Pool(workers, _setup, (os.path.abspath(folder),)) as pool:
        for (phone, floor, name), res in pool.imap_unordered(_job, jobs):
            if name == "grip":
                out[phone]["grip_needed_to_climb_25deg"] = res
            elif name == "straight":
                out[phone][floor].update(res)
            else:
                out[phone][floor][name] = res
    return out


if __name__ == "__main__":
    folder = sys.argv[1]
    res = test(folder)
    with open(os.path.join(folder, "drive.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
