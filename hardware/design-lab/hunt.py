#!/usr/bin/env python3
"""bot00 design lab: the hunt test. Puts a sketched robot (concept.py, see sketch.py) into a small house.

    python hunt.py path/to/robot_folder        writes hunt.json and hunt.png there
    python hunt.py --compare OUT.png folders   draws several robots side by side at one scale

Besides what sketch.py needs, concept.py must say:

    ROLE = "seeker"                                     # or "hider" or "both"
    DRIVE = dict(motors=4, stall=1.3, rpm=110, radius=30, gear=1.0, load_share=1.0)
        # motors that drive, stall torque of one in kg cm, no-load rpm, radius of wheel or track end in mm,
        # gear = turns of the motor per turn of the wheel, load_share = share of the weight on driven wheels or tracks
    POSES = dict(                                       # joint settings of pose() for each job
        travel={...}, hide={...}, low_look={...}, peek={...}, high_look={...}, push={...})
        # peek may include yaw (the whole robot turned). In low_look and peek the robot looks toward +x.
    LOOKS_WITH = dict(low_look="cam", peek="cam", high_look="cam")   # which camera does the job
        # "selfie" and "rear" exist only if pose() puts a phone on board; name the robot's own camera in EXTRA_EYES

The robot's own camera, or a mirror: EXTRA_EYES = lambda **joints: {"cam": (point, direction, half_angle)}
with point in mm and direction in robot axes, and use that name in LOOKS_WITH.

Everything here is geometry and hand formulas. Assumed: camera places and viewing angles (typical), grip 0.7. Door 4 N: accepted by the owner.
"""
import json
import math
import os
import sys

import mujoco
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import sketch
from kit import box

GAP, OUT, DEEP = 100.0, 400.0, 1400.0        # bed: height of the gap (the owner's figure), how far outside the robot's front stands, depth
DOOR_N, GRIP, TRUST = 4.0, 0.7, 0.40          # force to move an ajar door, tyre grip on wood, usable share of stall torque
HALF = dict(selfie=35.0, rear=50.0)           # half viewing angle in degrees (rear = the ultra-wide lens)
WOOD, WALL, CLOTH = (0.72, 0.56, 0.40), (0.88, 0.87, 0.84), (0.45, 0.52, 0.62)


def pose_at(c, joints):
    own = {k: v for k, v in joints.items() if k not in sketch.WHOLE}
    return c.pose(**own), {k: v for k, v in joints.items() if k in sketch.WHOLE}


def eyes(c, joints):
    """Where each camera is and where it looks: {name: (point, unit direction, half angle)}."""
    p, whole = pose_at(c, joints)
    place = p.places[0] if p.places else None         # no phone on board: only EXTRA_EYES
    s = kit.PHONE_17PM

    def go(m):
        return place(m).rotate([whole.get("roll", 0), whole.get("pitch", 0), whole.get("yaw", 0)]).translate([whole.get("x", 0), whole.get("y", 0), whole.get("z", 0)])

    def pt(x, y, z):
        return np.array(kit._centroid(go(box(x - .5, x + .5, y - .5, y + .5, z - .5, z + .5))))
    out = {}
    for name, a, b in () if place is None else (("selfie", (s["t"] + 1.5, 0, s["h"] - 9), (s["t"] + 101.5, 0, s["h"] - 9)), ("rear", (-s["bump"] - 1.5, 22, s["h"] - 22), (-s["bump"] - 101.5, 22, s["h"] - 22))):
        A, B = pt(*a), pt(*b)
        out[name] = (A, (B - A) / np.linalg.norm(B - A), HALF[name])
    if hasattr(c, "EXTRA_EYES"):
        own = {k: v for k, v in joints.items() if k not in sketch.WHOLE}
        for n, (a, d, h) in c.EXTRA_EYES(**own).items():
            m = box(-.5, .5, -.5, .5, -.5, .5)
            r = [whole.get("roll", 0), whole.get("pitch", 0), whole.get("yaw", 0)]
            t = [whole.get("x", 0), whole.get("y", 0), whole.get("z", 0)]
            A = np.array(kit._centroid(m.translate(list(a)).rotate(r).translate(t)))
            B = np.array(kit._centroid(m.translate(list(np.array(a) + 100 * np.array(d) / np.linalg.norm(d))).rotate(r).translate(t)))
            out[n] = (A, (B - A) / np.linalg.norm(B - A), h)
    return out


def sees(scene, eye, targets):
    """Share of the target points inside the camera's view and not hidden by anything in the scene."""
    P, D, half = eye
    m = mujoco.MjModel.from_xml_string(sketch._xml(scene, 64, 64, floor=False))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    n, gid = 0, np.zeros(1, np.int32)
    for t in targets:
        v = np.asarray(t, float) - P
        L = np.linalg.norm(v)
        if v @ D < L * math.cos(math.radians(half)):
            continue
        r = mujoco.mj_ray(m, d, P / 100.0, v / L, None, 1, -1, gid)
        n += r < 0 or r * 100.0 > L - 1.0
    return n / len(targets)


def robot(c, joints):
    p, whole = pose_at(c, joints)
    return p.moved(whole)


def bed(x0):
    top = [(box(x0, x0 + DEEP, -1000, 1000, GAP, GAP + 60), WOOD, False), (box(x0 + 10, x0 + DEEP, -990, 990, GAP + 60, GAP + 230), CLOTH, False)]
    return top + [(box(x, x + 50, y, y + 50, 0, GAP), WOOD, False) for x in (x0 + 20, x0 + DEEP - 70) for y in (-980, 930)]


def forces(c, joints):
    """Push at the robot's front, low on a door that is ajar."""
    p, whole = pose_at(c, joints)
    if abs(whole.get("yaw", 0)) > 90:                  # it pushes tail first
        back = sketch.Pose()
        back.parts = [dict(q, solid=q["solid"].rotate([0, 0, 180])) for q in p.parts]
        back.contacts = [(-t[0], -t[1]) for t in p.contacts]
        p = back
    M, C = 0.0, np.zeros(3)
    for q in p.parts:
        M += q["grams"]
        C += q["grams"] * np.array(kit._centroid(q["solid"]))
    C /= M
    W = M / 1000.0 * 9.81
    dr = c.DRIVE
    motor = dr["motors"] * dr["stall"] * 0.0981 * TRUST * dr.get("gear", 1.0) / (dr["radius"] / 1000.0)
    grip = GRIP * W * dr.get("load_share", 1.0)
    front, h = -1e9, 0.0
    for q in p.parts:                                  # the frontmost surface is what meets the door
        lo, hi = kit._bounds(q["solid"])
        if hi[0] > front + 0.5:
            front = hi[0]
            v = np.asarray(q["solid"].to_mesh().vert_properties)[:, :3]
            h = float(v[v[:, 0] > hi[0] - 0.6][:, 2].mean())
    back = C[0] - min((t[0] for t in p.contacts), default=0.0)
    tip = W * back / h if h > 1 and back > 0 else (0.0 if back <= 0 else 1e9)
    v = dr["rpm"] / 60.0 / dr.get("gear", 1.0) * 2 * math.pi * dr["radius"] / 1000.0
    ramp = W * (math.sin(math.radians(25)) + 0.03) * dr["radius"] / 1000.0 / 0.0981 / (dr["motors"] * dr["stall"] * dr.get("gear", 1.0))
    return dict(weighs_g=round(M), pushes_newton=round(min(motor, grip, tip), 1), limited_by=["motors", "grip", "tipping"][int(np.argmin([motor, grip, tip]))],
                touches_door_at_mm=round(h), opens_4N_door=bool(min(motor, grip, tip) >= DOOR_N),
                top_speed_m_s=round(v, 2), reaches_1_m_s=bool(v >= 1.0), ramp_25_share_of_stall=round(ramp, 2))


def outline_area(scene, y_max=None, y_min=None):
    """Front view area in cm2, as seen by someone in front (along x), optionally only what lies beyond a side line."""
    lo, hi = sketch.bounds(scene)
    if y_max is not None:
        hi = np.array([hi[0], min(hi[1], y_max), hi[2]])
    if y_min is not None:
        lo = np.array([lo[0], max(lo[1], y_min), lo[2]])
    if hi[1] - lo[1] < 0.5:
        return 0.0
    m = mujoco.MjModel.from_xml_string(sketch._xml(scene, 64, 64, floor=False))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    n, g = 0, np.zeros(1, np.int32)
    ys, zs = np.arange(lo[1] + 1.5, hi[1], 3.0), np.arange(max(lo[2], 0) + 1.5, hi[2], 3.0)
    for y in ys:
        for z in zs:
            n += mujoco.mj_ray(m, d, np.array([hi[0] + 50, y, z]) / 100.0, np.array([-1.0, 0, 0]), None, 1, -1, g) >= 0
    return n * 9.0 / 100.0


def measure(c):
    P, W = c.POSES, c.LOOKS_WITH
    out = dict(role=c.ROLE)
    lo, hi = sketch.bounds(robot(c, P["hide"]))
    size = hi - lo
    out["hide"] = dict(size_mm=[round(float(v)) for v in size], gets_under_mm=round(float(hi[2]) + 5), fits_under_the_bed=bool(hi[2] + 5 <= GAP), backs_into_slot_mm=round(float(min(size[0], size[1])) + 10),
                       front_area_cm2=round(outline_area(robot(c, P["hide"]))))
    # look under a bed
    s = robot(c, P["low_look"])
    front = sketch.bounds(s)[1][0]
    x0 = front + OUT
    aim = [(x, y, z) for x in np.linspace(x0 + 50, x0 + DEEP - 50, 12) for y in np.linspace(-700, 700, 9) for z in (15.0, 60.0)]
    e = eyes(c, P["low_look"])
    out["look_under_bed"] = dict(camera=W["low_look"], camera_height_mm=round(float(e[W["low_look"]][0][2])), sees_share=round(sees(s + bed(x0), e[W["low_look"]], aim), 2))
    # peek past an edge: the wall lies on one side; the robot slides out until its camera has cleared it
    s, e = robot(c, P["peek"]), eyes(c, P["peek"])
    A, D, _ = e[W["peek"]]
    lo, hi = sketch.bounds(s)
    best = None
    for side in (-1, 1):                               # comes out toward -y or toward +y
        cut = A[1] + 5 if side < 0 else A[1] - 5
        wide = cut - lo[1] if side < 0 else hi[1] - cut
        area = outline_area(s, y_max=cut) if side < 0 else outline_area(s, y_min=cut)
        if best is None or area < best["shows_cm2"]:
            best = dict(camera=W["peek"], comes_out_on="right" if side < 0 else "left", shows_mm=round(float(wide)), shows_cm2=round(area, 1),
                        camera_height_mm=round(float(A[2])), looks_ahead=bool(D[0] > 0.7))
    out["peek"] = best
    e = eyes(c, P["high_look"])
    top = W.get("high_look") or max(e, key=lambda n: (e[n][1][0] > 0.3, e[n][0][2]))
    out["look_over"] = dict(camera=top, camera_height_mm=round(float(e[top][0][2])))
    out["push"] = forces(c, P["push"])
    out["balance"] = {n: sketch.measure(pose_at(c, j)[0])["tips_at_deg"] for n, j in P.items()}
    return out


def view_from(scene, eye, w, h):
    A, D, half = eye
    xml = sketch._xml(scene, w, h).replace('fovy="18"', 'fovy="%.1f"' % (2 * half * 0.8))
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    cam = mujoco.MjvCamera()
    cam.distance = 0.02
    cam.lookat[:] = A / 100.0 + D * 0.02
    cam.azimuth, cam.elevation = math.degrees(math.atan2(D[1], D[0])), math.degrees(math.asin(D[2]))
    r = mujoco.Renderer(m, h, w)
    r.update_scene(d, cam)
    img = r.render().copy()
    r.close()
    return Image.fromarray(img)


def toy(x, y):
    """Something to find: a sitting child-sized pair of feet and a ball, plain shapes."""
    foot = lambda yy: kit.slab(170, 62, 28, 0, 55, x, yy) + kit.cyl_z(x + 45, yy, 40, 300, 62)
    return [(foot(y - 55), (0.85, 0.35, 0.25), False), (foot(y + 55), (0.85, 0.35, 0.25), False)]


def draw(c, m, folder):
    P, W = c.POSES, c.LOOKS_WITH
    w, h = 980, 600
    img = Image.new("RGB", (2 * w + 10, 3 * h + 120), "white")
    dr = ImageDraw.Draw(img)
    dr.text((24, 14), "%s: the hunt" % c.NAME, fill=(20, 20, 20), font=sketch.font(40))
    dr.text((24, 64), "%s, %s" % (c.TEAM, {"seeker": "seeker", "hider": "hider"}.get(c.ROLE, "seeker and hider")), fill=(100, 100, 100), font=sketch.font(22))

    def put(pic, k, text):
        ImageDraw.Draw(pic).text((14, 10), text, fill=(40, 40, 40), font=sketch.font(21))
        img.paste(pic, ((k % 2) * (w + 10), 110 + (k // 2) * (h + 5)))
    # 1 hiding under a bed drawn at the lowest standard gap it fits
    s = robot(c, P["hide"])
    lo, hi = sketch.bounds(s)
    gap = next((g for g in (100, 120, 150, 180, 220, 260, 320) if g >= m["hide"]["gets_under_mm"]), 400)
    roof = [(box(lo[0] - 260, hi[0] + 60, lo[1] - 350, hi[1] + 350, gap, gap + 50), WOOD, False), (box(hi[0] + 0, hi[0] + 50, lo[1] - 340, lo[1] - 290, 0, gap), WOOD, False),
            (box(hi[0] + 0, hi[0] + 50, hi[1] + 290, hi[1] + 340, 0, gap), WOOD, False)]
    put(sketch.render(s + roof, -32, 9, w, h, margin=1.0), 0, "Hiding: gets under %d mm (this gap is %d mm)" % (m["hide"]["gets_under_mm"], gap))
    # 2 looking under a bed, 3 what it sees there
    s = robot(c, P["low_look"])
    x0 = sketch.bounds(s)[1][0] + OUT
    e = eyes(c, P["low_look"])[W["low_look"]]
    room = s + bed(x0) + toy(x0 + 700, 150)
    lo, hi = sketch.bounds(s)
    put(sketch.render(room, -125, 14, w, h, box_=(lo - 30, np.array([x0 + 500, 500, 260]))), 1, "Looking under a bed, %d mm away" % OUT)
    put(view_from(room, e, w, h), 2, "What its camera sees: %d%% of the floor under the bed" % round(100 * m["look_under_bed"]["sees_share"]))
    # 4 peeking round a door frame, seen by the other player; 5 what it sees
    s, e = robot(c, P["peek"]), eyes(c, P["peek"])[W["peek"]]
    side = -1 if m["peek"]["comes_out_on"] == "right" else 1
    cut = e[0][1] - side * 5
    lo, hi = sketch.bounds(s)
    a, b = (cut, cut + 900) if side < 0 else (cut - 900, cut)
    wall = [(box(hi[0] + 5, hi[0] + 105, a, b, 0, 700), WALL, False)]
    put(sketch.render(s + wall, 0, 7, w, h, box_=(np.array([lo[0], cut - 260, 0]), np.array([hi[0] + 105, cut + 260, max(hi[2] + 40, 300)])), margin=1.0), 3,
        "Peeking, seen by you: %d mm sticks out (%.0f cm\u00b2)" % (m["peek"]["shows_mm"], m["peek"]["shows_cm2"]))
    put(view_from(s + wall + toy(hi[0] + 1500, cut - side * 500) + toy(hi[0] + 1200, cut + side * 300), e, w, h), 4, "What it sees while peeking")
    # 6 pushing a door
    s = robot(c, P["push"])
    lo, hi = sketch.bounds(s)
    door = box(0, 40, -760, 0, 8, 900).rotate([0, 0, 0]).translate([hi[0] + 1, (lo[1] + hi[1]) / 2 + 120, 0])
    f = m["push"]
    put(sketch.render(s + [(door, WOOD, False)], -140, 14, w, h, box_=(np.array([lo[0] - 20, lo[1] - 200, 0]), np.array([hi[0] + 60, hi[1] + 160, hi[2] + 120]))), 5,
        "Pushing an ajar door: %.1f N, limited by %s" % (f["pushes_newton"], f["limited_by"]))
    img.save(os.path.join(folder, "hunt.png"))


def compare(out, folders):
    """The robots side by side, all at one scale: travelling, hiding, looking as high as they can."""
    cs = [sketch.load(f) for f in folders]
    w, h, one = 660, 470, (np.array([-150, -150, 0]), np.array([150, 150, 350]))
    img = Image.new("RGB", (len(cs) * w, 3 * h + 90), "white")
    dr = ImageDraw.Draw(img)
    for i, c in enumerate(cs):
        dr.text((i * w + 16, 8), c.NAME, fill=(20, 20, 20), font=sketch.font(36))
        dr.text((i * w + 16, 54), "%s, %s" % (c.TEAM, {"seeker": "seeker", "hider": "hider"}.get(c.ROLE, "bot hunter and trickster")), fill=(110, 110, 110), font=sketch.font(20))
        for k, (pose, text) in enumerate((("travel", "Travelling"), ("hide", "Hiding"), ("high_look", "Looking up"))):
            pic = sketch.render(robot(c, dict(c.POSES[pose], yaw=180 if eyes(c, dict(c.POSES[pose], yaw=0)).get("selfie", (0, (1.0,)))[1][0] < -0.5 else 0)), -42, 15, w - 8, h - 8, box_=one, margin=1.0)
            ImageDraw.Draw(pic).text((12, 8), text, fill=(40, 40, 40), font=sketch.font(20))
            img.paste(pic, (i * w, 90 + k * h))
    img.save(out)


def main():
    if sys.argv[1] == "--compare":
        return compare(sys.argv[2], sys.argv[3:])
    folder = sys.argv[1]
    c = sketch.load(folder)
    m = measure(c)
    json.dump(m, open(os.path.join(folder, "hunt.json"), "w"), indent=1)
    print(json.dumps(m, indent=1))
    draw(c, m, folder)


if __name__ == "__main__":
    main()
