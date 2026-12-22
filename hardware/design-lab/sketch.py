#!/usr/bin/env python3
"""bot00 design lab: the concept sketcher. Turns a quick 3D idea into pictures, a clip and a few honest numbers.

    python sketch.py path/to/concept_folder              pictures and numbers: concept.png, numbers.json
    python sketch.py path/to/concept_folder --clip       also the clip: clip.gif
    python sketch.py --compare OUT.png folder folder ... concepts side by side: main picture and outlines

A concept is one file, concept.py:

    import sketch, kit
    TEAM, NAME, TAGLINE = "Team A", "Name", "One line"

    def pose(lift=0.0, look=0.0, **_):          # the robot with its joints at these settings
        p = sketch.Pose()
        p.add("body", kit.box(...), "#e8e4da")                 # printed: weight comes from its volume
        p.add("servo", sketch.servo(), "#3b5bdb", grams=10)    # bought: say what it weighs
        p.phone(lambda m: m.rotate([0, -20, 0]).translate([0, 0, 60]), sideways=True, gaze=(0.3, 0))
        p.touch((60, 50), (60, -50), (-60, 50), (-60, -50))    # where it touches the floor (x, y)
        return p

    SHOTS = [("Resting", {}), ("Looking up", dict(lift=30)), ...]     # 3 to 5; the first is the main picture
    CLIP = [(0.0, {}), (1.0, dict(lift=30)), (2.0, dict(lift=30, x=80)), ...]   # seconds, joints (up to about 6 s)
    LOOK = "studio"       # optional: white room, soft light, soft shadows ("cozy": warm floor and light)
    VIEW = (-50, 16)      # optional: where the camera stands for the main picture (angle round, angle up)
    SCENE = [(solid, "#hex"), ...]     # optional: things in the clip and the shots, such as a ramp or a ball

x, y (mm), yaw, pitch, roll (degrees) and z are understood by the sketcher itself: they move the whole robot.
Units: mm and grams. +x forward, +y left, +z up, floor at z = 0. Needs: mujoco manifold3d trimesh numpy pillow
"""
import importlib.util
import json
import math
import os
import sys

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Manifold, box, cyl_y, cyl_z

WHOLE = ("x", "y", "z", "yaw", "pitch", "roll")


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(c)


def servo():
    """A small servo (FS90R, SG90, MG90S class): case centred on the origin, shaft pointing up, 10 to 13 g."""
    return box(-11.6, 11.6, -6.25, 6.25, -11.5, 11.5) + box(-16.2, 16.2, -6.25, 6.25, 4.5, 7.0) + cyl_z(5.6, 0, 11, 16, 5, 20)


def wheel(r=30.0, w=8.0):
    """A plain wheel, axle along y, centred on the origin."""
    return cyl_y(0, 0, -w / 2, w / 2, 2 * r, 72)


def belt(circles, thick, y0, y1):
    """A track round circles [(x, z, radius), ...], as seen from the side: the loop between their outlines and `thick` outside."""
    def loop(extra):
        pts = [(x + (r + extra) * math.cos(a), z + (r + extra) * math.sin(a)) for x, z, r in circles for a in np.linspace(0, 2 * math.pi, 73)[:-1]]
        return kit.CrossSection.hull_points(pts)
    return (loop(thick) - loop(0.0)).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


class Pose:
    def __init__(self):
        self.parts, self.contacts, self.places = [], [], []

    def add(self, name, solid, color, grams=None, glow=False):
        """grams=None means printed in PETG: the weight then comes from the volume. glow=True: the part shines in its own colour."""
        g = solid.volume() / 1000.0 * kit.PETG * kit.FILL if grams is None else float(grams)
        self.parts.append(dict(name=name, solid=solid, color=rgb(color), grams=g, printed=grams is None, real=True, glow=glow))

    def phone(self, place, sideways=False, gaze=(0.0, 0.0), blink=0.0, eye="#ffffff", spec=kit.PHONE_17PM, mood="open", big=1.0):
        """The owner's phone. place(solid) moves it from its own axes (back on x = 0, screen toward +x, bottom edge on
        z = 0, camera end up) to where it sits. The eyes stay level when sideways=True. gaze: -1 to 1, toward the
        robot's left and up. mood: open, happy (arcs), sleepy (half shut), curious (one eye larger), wide. big: 1.5 suits a sideways phone."""
        t, h = spec["t"], spec["h"]
        body = kit.phone_solid(spec, rounded=True)
        screen = kit.rounded_rect(spec["w"] - 5, h - 5, 10).extrude(0.4).rotate([90, 0, 90]).translate([t, 0, h / 2])
        ew, eh = 17.0 * big, max(23.0 * big * (1 - blink) * dict(sleepy=0.42, wide=1.12).get(mood, 1.0), 2.0)
        eyes = []
        c0 = kit._centroid(place(box(-1, 1, -1, 1, -1, 1)))
        dy, dz = (np.array(kit._centroid(place(m))) - c0 for m in (box(-1, 1, 99, 101, -1, 1), box(-1, 1, -1, 1, 99, 101)))
        side = (1 if dz[1] > 0 else -1) if sideways else (1 if dy[1] >= 0 else -1)       # which way the robot's left is, on the phone
        rise = (1 if dy[2] > 0 else -1) if sideways else 1
        for s in (-1, 1):
            k = 1.22 if mood == "curious" and s == side else 1.0
            e = kit.rounded_rect(ew * k, eh * k, min(ew, eh) * k / 2 - 0.01)
            if mood == "happy" and blink < 0.5:                  # a smile lifts the lower lid: the eye becomes an arc
                e = (e - e.translate([0, (rise if sideways else -1) * eh * k * 0.42]))
            e = e.extrude(0.5)
            u, v = s * 22 * big + side * gaze[0] * 14, rise * gaze[1] * 12
            if sideways:
                eyes.append(e.rotate([0, 0, 90]).rotate([90, 0, 90]).translate([t + 0.3, v, h / 2 + u]))
            else:
                eyes.append(e.rotate([90, 0, 90]).translate([t + 0.3, u, h * 0.60 + v]))
        self.places.append(place)
        self.parts += [dict(name="phone", solid=place(body), color=(0.13, 0.14, 0.17), grams=float(spec["grams"]), printed=False, real=True),
                       dict(name="screen", solid=place(screen), color=(0.01, 0.01, 0.015), grams=0.0, printed=False, real=False),
                       dict(name="eyes", solid=place(kit.union(eyes)), color=rgb(eye), grams=0.0, printed=False, real=False, glow=True)]

    def touch(self, *points):
        self.contacts += [tuple(p) for p in points]

    def moved(self, j):
        def go(m):
            return m.rotate([j.get("roll", 0), j.get("pitch", 0), j.get("yaw", 0)]).translate([j.get("x", 0), j.get("y", 0), j.get("z", 0)])
        return [(go(p["solid"]), p["color"], p.get("glow", False)) for p in self.parts]


# ---- numbers -------------------------------------------------------------------------------------
def measure(pose, heavy=True):
    """Balance of one pose standing on level floor. heavy: with the 326 g phone of the brief in place of the iPhone."""
    M, C = 0.0, np.zeros(3)
    for p in pose.parts:
        g = p["grams"]
        if p["name"] == "phone" and heavy:
            g = kit.PHONE_MAX["grams"]
        if g > 0:
            M += g
            C += g * np.array(kit._centroid(p["solid"]))
    C /= M
    lo = np.min([kit._bounds(p["solid"])[0] for p in pose.parts], axis=0)
    hi = np.max([kit._bounds(p["solid"])[1] for p in pose.parts], axis=0)
    out = dict(grams=round(M), balance_mm=[round(float(v), 1) for v in C], size_mm=[round(float(v)) for v in hi - lo], lowest_point_mm=round(float(lo[2]), 1))
    pts = np.array(pose.contacts, float)
    if len(pts) >= 3:
        from scipy.spatial import ConvexHull
        try:
            eq = ConvexHull(pts).equations
        except Exception:
            eq = None
        if eq is not None:
            tips = {}
            for name, d in dict(forward=(1, 0), backward=(-1, 0), left=(0, 1), right=(0, -1)).items():
                reach = min((-e[2] - e[:2] @ C[:2]) / (e[:2] @ d) for e in eq if e[:2] @ d > 1e-6)
                tips[name] = round(math.degrees(math.atan2(reach, C[2])), 1)
            out["tips_at_deg"] = tips
    if "tips_at_deg" not in out:
        out["tips_at_deg"] = "needs active balance, or touch() was not given three points"
    ph = [p["solid"] for p in pose.parts if p["name"] == "phone"]
    if ph:
        hits = [[p["name"], round(kit._overlap(ph[0], p["solid"]))] for p in pose.parts if p["real"] and p["name"] != "phone"]
        out["passes_through_phone_mm3"] = [h for h in hits if h[1] > 5]
    real = [p for p in pose.parts if p["real"]]              # a bought part inside another part means it does not fit
    out["bought_parts_overlapping_mm3"] = [[a["name"], b["name"], round(v)] for i, a in enumerate(real) for b in real[i + 1:]
                                           if not (a["printed"] and b["printed"]) for v in [kit._overlap(a["solid"], b["solid"])] if v > 20]
    return out


# ---- pictures ------------------------------------------------------------------------------------
LOOK = {"now": "plain"}          # "cozy": a warm floor and afternoon light; a concept asks for it with LOOK = "cozy"


def _xml(scene, w, h, floor=True, flat=False):
    xml = _plain_xml(scene, w, h, floor, flat)
    if LOOK["now"] == "cozy" and not flat:
        for a, b in (('rgb1="0.86 0.85 0.83" rgb2="0.86 0.85 0.83"', 'rgb1="0.97 0.90 0.80" rgb2="0.97 0.90 0.80"'), ('haze="0.86 0.85 0.83 1"', 'haze="0.97 0.90 0.80 1"'),
                     ('name="floor" rgba="0.80 0.79 0.77 1"', 'name="floor" rgba="0.72 0.62 0.51 1"'), ('ambient="0.34 0.34 0.36"', 'ambient="0.44 0.41 0.38"'),
                     ('diffuse="0.58 0.56 0.53"', 'diffuse="0.66 0.58 0.47"'), ('diffuse="0.16 0.17 0.2"', 'diffuse="0.20 0.19 0.20"')):
            assert a in xml, a
            xml = xml.replace(a, b)
    return xml


def _plain_xml(scene, w, h, floor=True, flat=False):
    meshes, geoms = [], []
    for i, (s, col, glow) in enumerate(scene):
        me = s.to_mesh()
        v = np.asarray(me.vert_properties)[:, :3] / 100.0
        f = np.asarray(me.tri_verts)
        if len(f) < 4:
            continue
        col = (0.08, 0.08, 0.1) if flat else col
        meshes.append('<mesh name="m%d" inertia="shell" vertex="%s" face="%s"/><material name="c%d" rgba="%.3f %.3f %.3f 1" specular="%.2f" shininess="0.5" emission="%.2f"/>'
                      % (i, " ".join("%.5f" % q for q in v.ravel()), " ".join(map(str, f.ravel())), i, *col, 0.0 if flat else 0.25, 1.0 if glow else 0.0))
        geoms.append((i, '<geom type="mesh" mesh="m%d" material="c%d" contype="0" conaffinity="0"/>' % (i, i)))
    ground = '<geom name="floor" type="plane" size="200 200 1" material="floor" contype="0" conaffinity="0"/>' if floor else ""
    return """<mujoco><visual><global offwidth="%d" offheight="%d" fovy="18"/><quality shadowsize="8192" offsamples="8"/><map znear="0.02" zfar="60" shadowclip="1"/>
<headlight ambient="0.34 0.34 0.36" diffuse="0.16 0.16 0.16" specular="0 0 0"/><rgba haze="0.86 0.85 0.83 1"/></visual><statistic extent="4" center="0 0 0.7"/>
<asset><texture type="skybox" builtin="flat" rgb1="0.86 0.85 0.83" rgb2="0.86 0.85 0.83" width="64" height="64"/><material name="floor" rgba="0.80 0.79 0.77 1" specular="0" reflectance="0"/>%s</asset>
<worldbody><light directional="true" pos="2.8 -3.6 7.2" dir="-0.35 0.45 -0.9" diffuse="0.58 0.56 0.53" specular="0.3 0.3 0.3" castshadow="true"/>
<light directional="true" pos="-4.8 -4 4" dir="0.6 0.5 -0.5" diffuse="0.16 0.17 0.2" specular="0 0 0" castshadow="false"/>%s%s</worldbody></mujoco>""" % (
        w, h, "".join(meshes), ground, "".join(g for _, g in geoms))


def _studio_xml(scene, w, h):
    """White room. One lamp, which _studio moves about; many exposures added up make soft light and soft shadows."""
    xml = _plain_xml(scene, w, h)
    a, b = xml.index("<worldbody>") + len("<worldbody>"), xml.index("<geom ", xml.index("<worldbody>"))
    lamp = '<light directional="true" pos="0 0 9" dir="0 0 -1" ambient="0 0 0" diffuse="0.9 0.9 0.9" specular="0.22 0.22 0.22" castshadow="true"/>'
    xml = xml[:a] + lamp + xml[b:]
    for p, q in (('ambient="0.34 0.34 0.36" diffuse="0.16 0.16 0.16"', 'ambient="0.10 0.10 0.10" diffuse="0.05 0.05 0.05"'), ('shadowsize="8192"', 'shadowsize="4096"'),
                 ('name="floor" rgba="0.80 0.79 0.77 1"', 'name="floor" rgba="0.90 0.90 0.895 1"')):
        assert p in xml, p
        xml = xml.replace(p, q)
    return xml


def _lamps(n_sky, n_key, azim):
    """Directions toward the light and their weights: an even sky, and one large soft window beside the viewer."""
    out = []
    for i in range(n_sky):
        z = math.sqrt((i + 0.5) / n_sky) * 0.97 + 0.02
        a, q = i * 2.399963, math.sqrt(max(0.0, 1 - z * z))
        out.append((np.array([q * math.cos(a), q * math.sin(a), z]), 0.62 / n_sky / 0.72))
    k = math.radians(azim + 38)
    c = np.array([math.cos(k) * 0.62, math.sin(k) * 0.62, 0.78])
    u = np.cross(c, [0, 0, 1.0]); u /= np.linalg.norm(u)
    v = np.cross(u, c)
    for i in range(n_key):
        a, q = i * 2.399963, 0.30 * math.sqrt((i + 0.5) / n_key)
        e = c + u * q * math.cos(a) + v * q * math.sin(a)
        out.append((e / np.linalg.norm(e), 0.50 / n_key))
    return out


SAMPLES = {"sky": 44, "key": 20}


def _studio(m, d, cam, w, h, azim):
    r = mujoco.Renderer(m, h, w)
    acc = np.zeros((h, w, 3))
    for e, k in _lamps(SAMPLES["sky"], SAMPLES["key"], azim):
        m.light_pos[0], m.light_dir[0] = e * 9.0, -e
        mujoco.mj_forward(m, d)
        r.update_scene(d, cam)
        acc += k * r.render().astype(float)
    r.enable_segmentation_rendering()
    r.update_scene(d, cam)
    seg = r.render()
    r.close()
    floor_id = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    ground = seg[..., 0] == floor_id
    lit = np.percentile(acc[ground], 95) if ground.any() else 230.0
    sky = seg[..., 0] < 0
    edge = ground & np.roll(sky, 16, axis=0) & ~np.roll(sky, 6, axis=0)                       # floor just under the horizon: let it run into the wall
    if edge.sum() > 20:
        lit = np.median(acc[edge])
    acc *= 238.0 / lit                                            # expose for the paper
    acc[seg[..., 0] < 0] = 238.0
    acc = np.where(acc > 205, 205 + 50 * (1 - np.exp(-(acc - 205) / 50 * 1.0)), acc)      # roll off, never clip
    acc *= 243.0 / 229.0
    return Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))


def bounds(scene):
    b = [kit._bounds(s) for s, _, _ in scene]
    return np.min([q[0] for q in b], axis=0), np.max([q[1] for q in b], axis=0)


def render(scene, azim, elev, w, h, box_=None, margin=1.10, flat=False):
    """scene: [(solid, colour, glow)]. azim, elev: where the camera stands. box_: (lo, hi) to frame, default the scene."""
    studio = LOOK["now"] == "studio" and not flat
    m = mujoco.MjModel.from_xml_string(_studio_xml(scene, w, h) if studio else _xml(scene, w, h, floor=not flat, flat=flat))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    lo, hi = bounds(scene) if box_ is None else box_
    lo, hi = np.asarray(lo) / 100.0, np.asarray(hi) / 100.0
    mid = (lo + hi) / 2
    a, e = math.radians(azim), math.radians(elev)
    back = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.array([-math.sin(a), math.cos(a), 0.0])
    up = np.cross(back, right)
    tan_v = math.tan(math.radians(9))
    corners = [np.array([x, y, z]) - mid for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    dist = max(max(abs(c @ up) / tan_v, abs(c @ right) / (tan_v * w / h)) * margin + c @ back for c in corners)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = mid
    cam.distance, cam.azimuth, cam.elevation = dist, azim + 180.0, -elev
    if studio:
        return _studio(m, d, cam, w, h, azim)
    r = mujoco.Renderer(m, h, w)
    r.update_scene(d, cam)
    img = r.render().copy()
    r.close()
    return Image.fromarray(img)


def font(size):
    for f in ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def mug(x, y):
    """An ordinary mug (82 mm across, 95 mm high), for scale."""
    cup = cyl_z(x, y, 0, 95, 82, 64) - cyl_z(x, y, 5, 96, 75, 64)
    ring = (kit.cyl_y(x, 50, y - 5, y + 5, 62, 48) - kit.cyl_y(x, 50, y - 6, y + 6, 46, 48)).translate([44, 0, 0]) - cyl_z(x, y, 0, 95, 80, 64)
    return cup + ring


def load(folder):
    spec = importlib.util.spec_from_file_location("concept_" + os.path.basename(os.path.abspath(folder)), os.path.join(folder, "concept.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    LOOK["now"] = getattr(mod, "LOOK", "plain")
    return mod


def shot(c, joints, scenery=True):
    own = {k: v for k, v in joints.items() if k not in WHOLE}
    s = c.pose(**own).moved(joints)
    return s + ([(m, rgb(col), False) for m, col in getattr(c, "SCENE", [])] if scenery else [])


def sheet(c, folder):
    shots = list(c.SHOTS)[:5]
    view = getattr(c, "VIEW", (-50, 16))
    W = 2000
    img = Image.new("RGB", (W, 1500), "white")
    dr = ImageDraw.Draw(img)
    dr.text((28, 18), c.NAME, fill=(20, 20, 20), font=font(46))
    dr.text((30, 74), "%s.  %s" % (c.TEAM, c.TAGLINE), fill=(90, 90, 90), font=font(24))

    def put(scene, az, el, x, y, w, h, title, **k):
        pic = render(scene, az, el, w, h, **k)
        ImageDraw.Draw(pic).text((14, 10), title, fill=(60, 60, 60), font=font(20))
        img.paste(pic, (x, y))
    put(shot(c, shots[0][1]), view[0], view[1], 0, 120, 1200, 900, shots[0][0])
    for k, (t, j) in enumerate(shots[1:3]):
        put(shot(c, j), view[0], view[1], 1210, 120 + k * 455, 790, 445, t)
    base = shot(c, shots[0][1], scenery=False)
    lo, hi = bounds(base)
    low = [(t, shot(c, j), view[0], view[1]) for t, j in shots[3:5]]
    low += [("From behind, with a mug for scale", base + [(mug((lo[0] + hi[0]) / 2, lo[1] - 65), (0.75, 0.74, 0.72), False)], view[0] + 180, view[1]),
            ("Side", base, -90, 2), ("Front", base, 0, 2), ("Top", base, -90, 88)][:4 - len(low) if len(low) else 4]
    n = len(low)
    for k, (t, s, az, el) in enumerate(low):
        put(s, az, el, k * (W // n), 1030, W // n - (10 if k < n - 1 else 0), 390, t)
    m = measure(c.pose(**{k: v for k, v in shots[0][1].items() if k not in WHOLE}))
    tips = m["tips_at_deg"]
    tips = "tips at: " + ", ".join("%s %s\u00b0" % kv for kv in tips.items()) if isinstance(tips, dict) else tips
    dr.text((28, 1440), "%d x %d x %d mm    %d g%s    balance point %.0f mm up    %s" % (*m["size_mm"], m["grams"], " with the heaviest phone" if any(p["name"] == "phone" for p in c.pose(**{k: v for k, v in c.SHOTS[0][1].items() if k not in WHOLE}).parts) else "", m["balance_mm"][2], tips), fill=(60, 60, 60), font=font(24))
    img.save(os.path.join(folder, "concept.png"))


def clip(c, folder, fps=12, w=720, h=460):
    keys = list(c.CLIP)
    names = sorted({k for _, j in keys for k in j})
    base = {}
    import inspect
    for n, p in inspect.signature(c.pose).parameters.items():
        if p.default is not inspect.Parameter.empty:
            base[n] = p.default

    def at(t):
        out = {}
        for n in names:
            val = [(tk, j.get(n, base.get(n, 0.0))) for tk, j in keys]
            v = val[-1][1]
            for (t0, a), (t1, b) in zip(val, val[1:]):
                if t0 <= t <= t1:
                    u = (t - t0) / max(t1 - t0, 1e-6)
                    u = u * u * (3 - 2 * u)
                    v = tuple(p + (q - p) * u for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
                    break
            out[n] = v
        return out
    ts = np.arange(0, min(keys[-1][0], 8.0) + 1e-6, 1.0 / fps)
    b = [bounds(shot(c, at(t))) for t in ts[::4]]
    frame = (np.min([q[0] for q in b], axis=0), np.max([q[1] for q in b], axis=0))
    view = getattr(c, "CLIP_VIEW", getattr(c, "VIEW", (-50, 16)))
    SAMPLES.update(sky=14, key=8)
    pics = [render(shot(c, at(t)), view[0], view[1], w, h, box_=frame).quantize(96, dither=0) for t in ts]
    pics[0].save(os.path.join(folder, "clip.gif"), save_all=True, append_images=pics[1:], duration=int(1000 / fps), loop=0, optimize=True)


def compare(out, folders):
    cs = [load(f) for f in folders]
    cols = 3
    rows = (len(cs) + cols - 1) // cols
    w, h, s = 660, 480, 330
    img = Image.new("RGB", (cols * w, rows * (h + s + 60)), "white")
    for i, c in enumerate(cs):
        x, y = (i % cols) * w, (i // cols) * (h + s + 60)
        dr = ImageDraw.Draw(img)
        dr.text((x + 16, y + 6), c.NAME, fill=(20, 20, 20), font=font(30))
        dr.text((x + 16, y + 40), c.TEAM, fill=(120, 120, 120), font=font(16))
        view = getattr(c, "VIEW", (-50, 16))
        img.paste(render(shot(c, c.SHOTS[0][1]), view[0], view[1], w - 10, h), (x, y + 60))
        base = shot(c, c.SHOTS[0][1], scenery=False)
        same = [np.array([-150, -150, 0]), np.array([150, 150, 390])]          # one scale for every outline
        for k, az in enumerate((-90, 0)):
            img.paste(render(base, az, 0, (w - 10) // 2, s, box_=same, flat=True), (x + k * (w - 10) // 2, y + 60 + h))
    img.save(out)


def main():
    a = sys.argv[1:]
    if a and a[0] == "--compare":
        return compare(a[1], a[2:])
    folder = a[0]
    c = load(folder)
    nums = {t: measure(c.pose(**{k: v for k, v in j.items() if k not in WHOLE})) for t, j in c.SHOTS}
    json.dump(nums, open(os.path.join(folder, "numbers.json"), "w"), indent=1)
    print(json.dumps(nums, indent=1))
    sheet(c, folder)
    if "--clip" in a:
        clip(c, folder)


if __name__ == "__main__":
    main()
