#!/usr/bin/env python3
"""bot00 wheeled base, v1: four FS90R continuous servos, flat deck, phone cradle.

Writes two printable STL files next to this script (and, with --preview, a picture):

    bot00_wheel_base_v1.stl     the base, already turned deck-down for printing
    bot00_phone_cradle_v1.stl   the phone cradle, already laid on its side for printing

Needs:  pip install manifold3d trimesh numpy        (pillow too for --preview)
Run:    python gen_wheel_base.py [--preview]

Every size is a named number below, in millimetres. Change one, run again, print again.
Robot axes: +x is forward, +y is left, +z is up, the floor is z = 0.
"""
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold, OpType

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- parts you bolt on ----------------------------------------------------------------
WHEEL_D = 60.0        # FS90R wheel, 60 x 8 mm
WHEEL_W = 8.0
SERVO_L = 23.2        # FS90R case, long side (older ones are 22.5)
SERVO_W = 12.5        # FS90R case, short side (older ones are 12.1)
SERVO_TAB_Z = 16.0    # case bottom to the underside of the mounting tabs
SERVO_SCREW_PITCH = 27.8   # between the two tab screw holes
SERVO_SHAFT_OFF = 5.6      # output shaft sits this far from the middle of the case
WIN_L = 23.8          # window the servo case passes through (fits both case sizes)
WIN_W = 13.0
PILOT_D = 1.6         # pilot hole for the small self-tapping screws that come with the servo

# ---- the base -------------------------------------------------------------------------
DECK_L = 140.0        # along x
DECK_W = 110.0        # along y
DECK_T = 3.0
DECK_TOP = 45.0       # height of the flat top above the floor
CORNER_R = 6.0
WALL_T = 4.0          # side walls: the servos screw into these
END_T = 3.0           # front and rear walls
WALL_BOTTOM = 18.0    # lowest edge of the side walls above the floor
END_BOTTOM = 26.0     # the front and rear walls are cut higher: bumps, cables
WHEELBASE = 90.0      # front axle to rear axle
AXLE_Z = WHEEL_D / 2.0
GRID = 10.0           # M3 hole grid on the deck
GRID_D = 3.4
GRID_NX = 6           # holes from -60 to +60 along x
GRID_NY = 4           # holes from -40 to +40 along y

# ---- the phone cradle -----------------------------------------------------------------
CR_W = 90.0           # width (the phone may be wider: the slot is open at both ends)
CR_BASE_T = 3.0
CR_BASE_X0, CR_BASE_X1 = -36.0, 26.0
CR_HOLES_X = (-30.0, 20.0)       # on the 10 mm grid
CR_HOLES_Y = (-40.0, 40.0)
CR_FLOOR_Z = 17.0     # the phone's bottom edge sits here: above the wheel tops
CR_SLOT = 13.5        # room for a phone in its case
CR_LIP_H = 6.0
CR_LIP_T = 3.0
CR_LEAN = 18.0        # degrees the phone leans back
CR_REST_TOP = 72.0
CR_REST_T = 4.0
CR_BAND_NOTCH = (40.0, 8.0, 3.0)  # height on the rest, length, depth: for a rubber band


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_z(x, y, z0, z1, d, seg=32):
    return Manifold.cylinder(z1 - z0, d / 2.0, d / 2.0, seg).translate([x, y, z0])


def cyl_y(x, z, y0, y1, d, seg=24):
    return Manifold.cylinder(y1 - y0, d / 2.0, d / 2.0, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def rounded_rect(lx, ly, r):
    if r <= 0:
        return CrossSection.square([lx, ly], True)
    return CrossSection.square([lx - 2 * r, ly - 2 * r], True).offset(r, JoinType.Round, 2.0, 48)


def union(parts):
    return Manifold.batch_boolean(parts, OpType.Add)


def servo_centres():
    """(x of the case middle, x of the shaft, side) for the four corners."""
    out = []
    for sx in (1, -1):
        shaft_x = sx * WHEELBASE / 2.0
        case_x = sx * (WHEELBASE / 2.0 - SERVO_SHAFT_OFF)   # the case reaches toward the middle
        for sy in (1, -1):
            out.append((case_x, shaft_x, sy))
    return out


def make_base():
    z_under = DECK_TOP - DECK_T
    deck = rounded_rect(DECK_L, DECK_W, CORNER_R).extrude(DECK_T).translate([0, 0, z_under])
    outer = rounded_rect(DECK_L, DECK_W, CORNER_R).extrude(z_under - WALL_BOTTOM)
    inner = rounded_rect(DECK_L - 2 * END_T, DECK_W - 2 * WALL_T, max(CORNER_R - END_T, 0.5)) \
        .extrude(z_under - WALL_BOTTOM + 2).translate([0, 0, -1])
    skirt = (outer - inner).translate([0, 0, WALL_BOTTOM])
    body = deck + skirt

    cuts = []
    # front and rear walls sit higher than the side walls, corners stay full height
    for sx in (1, -1):
        x0, x1 = (DECK_L / 2 - END_T - 1, DECK_L / 2 + 1) if sx > 0 else (-DECK_L / 2 - 1, -DECK_L / 2 + END_T + 1)
        cuts.append(box(x0, x1, -(DECK_W / 2 - 14), DECK_W / 2 - 14, WALL_BOTTOM - 1, END_BOTTOM))
    # servo windows and screw pilot holes in the side walls
    for case_x, _shaft_x, sy in servo_centres():
        y0, y1 = (DECK_W / 2 - WALL_T - 1, DECK_W / 2 + 1) if sy > 0 else (-DECK_W / 2 - 1, -DECK_W / 2 + WALL_T + 1)
        cuts.append(box(case_x - WIN_L / 2, case_x + WIN_L / 2, y0, y1, AXLE_Z - WIN_W / 2, AXLE_Z + WIN_W / 2))
        for dx in (-SERVO_SCREW_PITCH / 2, SERVO_SCREW_PITCH / 2):
            cuts.append(cyl_y(case_x + dx, AXLE_Z, y0, y1, PILOT_D))
    # M3 grid; the hole at the front middle is a triangle that points forward
    for i in range(-GRID_NX, GRID_NX + 1):
        for j in range(-GRID_NY, GRID_NY + 1):
            if i == GRID_NX and j == 0:
                continue
            cuts.append(cyl_z(i * GRID, j * GRID, z_under - 1, DECK_TOP + 1, GRID_D))
    ax = GRID_NX * GRID
    cuts.append(CrossSection([[(ax - 4, -4.5), (ax + 4, 0), (ax - 4, 4.5)]]).extrude(DECK_T + 2).translate([0, 0, z_under - 1]))
    return body - union(cuts)


def cradle_profile():
    """Side view of the cradle (x forward, z up), as closed outlines."""
    t = math.tan(math.radians(CR_LEAN))
    rest_x = -5.0                                   # front face of the rest at the slot floor
    lip_x = rest_x + CR_SLOT                        # inner face of the lip
    back = CR_REST_T / math.cos(math.radians(CR_LEAN))
    top_x = rest_x - (CR_REST_TOP - CR_FLOOR_Z) * t
    polys = [
        [(CR_BASE_X0, 0), (CR_BASE_X1, 0), (CR_BASE_X1, CR_BASE_T), (CR_BASE_X0, CR_BASE_T)],            # base plate
        [(rest_x - back - 0.5, CR_BASE_T - 0.5), (lip_x + CR_LIP_T, CR_BASE_T - 0.5),
         (lip_x + CR_LIP_T, CR_FLOOR_Z), (rest_x - back - 0.5, CR_FLOOR_Z)],                             # riser
        [(lip_x, CR_FLOOR_Z - 0.5), (lip_x + CR_LIP_T, CR_FLOOR_Z - 0.5),
         (lip_x + CR_LIP_T, CR_FLOOR_Z + CR_LIP_H), (lip_x, CR_FLOOR_Z + CR_LIP_H)],                     # lip
        [(rest_x - back, CR_FLOOR_Z - 0.5), (rest_x, CR_FLOOR_Z - 0.5),
         (top_x, CR_REST_TOP), (top_x - back, CR_REST_TOP)],                                             # rest
        [(-26.0, CR_BASE_T - 0.5), (-23.0, CR_BASE_T - 0.5), (-19.5, 56.0), (-22.5, 56.0)],              # strut
    ]
    tunnel = [(rest_x - 1.0, CR_BASE_T + 3.0), (lip_x, CR_BASE_T + 3.0), (lip_x, CR_FLOOR_Z - 3.0), (rest_x - 1.0, CR_FLOOR_Z - 3.0)]
    cs = CrossSection([polys[0]])
    for p in polys[1:]:
        cs = cs + CrossSection([p])
    return cs - CrossSection([tunnel]), (rest_x, back, t)


def make_cradle():
    """Cradle in robot axes, base bottom at z = 0, phone faces +x."""
    cs, (rest_x, back, t) = cradle_profile()
    # extrude the side view along y: profile (x, z) -> solid (x, y, z)
    solid = cs.extrude(CR_W).rotate([90, 0, 0]).translate([0, CR_W / 2, 0])
    cuts = []
    for hx in CR_HOLES_X:
        for hy in CR_HOLES_Y:
            cuts.append(cyl_z(hx, hy, -1, CR_BASE_T + 1, GRID_D))
    nz, nl, nd = CR_BAND_NOTCH
    for sy in (1, -1):
        y0, y1 = (CR_W / 2 - nd, CR_W / 2 + 1) if sy > 0 else (-CR_W / 2 - 1, -CR_W / 2 + nd)
        cx = rest_x - (nz - CR_FLOOR_Z) * t
        cuts.append(box(cx - back - 2.9, cx + 3, y0, y1, nz, nz + nl))   # stops short of the strut
    return solid - union(cuts)


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)


def report(name, m, tm):
    lo, hi = tm.bounds
    size = hi - lo
    print("%-28s %6.1f x %6.1f x %5.1f mm   %5.1f cm3   watertight=%s  pieces=%d" % (
        name, size[0], size[1], size[2], m.volume() / 1000.0, tm.is_watertight, len(m.decompose())))


def _camera(azim, elev):
    a, e = math.radians(azim), math.radians(elev)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])   # toward the camera
    r = np.cross([0.0, 0.0, 1.0], f); r /= np.linalg.norm(r)
    return np.stack([r, np.cross(f, r), f])


def raster(scene, azim, elev, w, h, ss=2, bg=(1.0, 1.0, 1.0)):
    """Small depth-buffer renderer: scene is [(solid, colour)], returns an h x w x 3 picture."""
    cam = _camera(azim, elev)
    light = np.array([-0.45, 0.55, 0.70]); light /= np.linalg.norm(light)
    tris, cols = [], []
    for m, col in scene:
        tm = to_trimesh(m)
        t = tm.vertices[tm.faces] @ cam.T
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ln = np.linalg.norm(n, axis=1)
        keep = (ln > 1e-9) & (n[:, 2] > 0)
        t, n = t[keep], n[keep] / ln[keep][:, None]
        shade = 0.32 + 0.68 * np.clip(n @ light, 0, 1)
        tris.append(t); cols.append(np.outer(shade, np.array(col)))
    T, C = np.concatenate(tris), np.concatenate(cols)
    W, H = w * ss, h * ss
    lo, hi = T[:, :, :2].reshape(-1, 2).min(0), T[:, :, :2].reshape(-1, 2).max(0)
    k = min(W * 0.90 / (hi[0] - lo[0]), H * 0.90 / (hi[1] - lo[1]))
    PX = (T[:, :, 0] - (lo[0] + hi[0]) / 2) * k + W / 2
    PY = H / 2 - (T[:, :, 1] - (lo[1] + hi[1]) / 2) * k
    far = -1e9
    zbuf = np.full((H, W), far)
    img = np.ones((H, W, 3)) * np.array(bg)
    for i in range(len(T)):
        x, y, z = PX[i], PY[i], T[i, :, 2]
        x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), W - 1)
        y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), H - 1)
        if x0 > x1 or y0 > y1:
            continue
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        l2 = 1 - l0 - l1
        zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (zz > sub)
        sub[upd] = zz[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = C[i]
    # darken outlines: places where the depth jumps
    zc = np.where(zbuf <= far, -400.0, zbuf)
    jump = np.zeros((H, W))
    jump[1:, :] = np.maximum(jump[1:, :], np.abs(zc[1:, :] - zc[:-1, :]))
    jump[:, 1:] = np.maximum(jump[:, 1:], np.abs(zc[:, 1:] - zc[:, :-1]))
    img[jump > 2.5] *= 0.35
    return img.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))


def preview(base, cradle, base_print, cradle_print, path):
    from PIL import Image, ImageDraw

    def servo_and_wheel(case_x, shaft_x, sy):
        y_face = sy * DECK_W / 2
        ya, yb = sorted((y_face - sy * SERVO_TAB_Z, y_face + sy * 6.8))
        case = box(case_x - SERVO_L / 2, case_x + SERVO_L / 2, ya, yb, AXLE_Z - SERVO_W / 2, AXLE_Z + SERVO_W / 2)
        ya, yb = sorted((y_face, y_face + sy * 2.5))
        tabs = box(case_x - 16.2, case_x + 16.2, ya, yb, AXLE_Z - SERVO_W / 2, AXLE_Z + SERVO_W / 2)
        ya, yb = sorted((y_face + sy * 14.0, y_face + sy * (14.0 + WHEEL_W)))
        return case + tabs, cyl_y(shaft_x, AXLE_Z, ya, yb, WHEEL_D, 64)

    cradle_x = 20.0
    phone = box(-9.5, 0, -37.5, 37.5, 0, 150).rotate([0, -CR_LEAN, 0]).translate([cradle_x + 6.0, 0, DECK_TOP + CR_FLOOR_Z])
    servos, wheels = [], []
    for c in servo_centres():
        sv, wh = servo_and_wheel(*c)
        servos.append(sv); wheels.append(wh)
    green, orange, blue, black, grey = (0.22, 0.62, 0.50), (0.96, 0.66, 0.20), (0.30, 0.42, 0.85), (0.22, 0.22, 0.24), (0.72, 0.76, 0.82)
    built = [(base, green), (cradle.translate([cradle_x, 0, DECK_TOP]), orange), (union(servos), blue), (union(wheels), black), (phone, grey)]
    no_phone = built[:4]
    bed = [(box(-128, 128, -128, 128, -1.5, 0), (0.82, 0.82, 0.80)),
           (base_print.translate([-45, 0, 0]), green), (cradle_print.translate([80, 0, 0]), orange)]
    w, h = 900, 640
    views = [
        ("Assembled, from the front left (grey slab = phone)", built, -55, 22),
        ("Assembled, from the rear right, phone removed", no_phone, 125, 30),
        ("Underside: servos and the bay for board and batteries", no_phone, -60, -38),
        ("As it prints: base deck-down, cradle on its side (P1S bed)", bed, -60, 38),
    ]
    sheet = Image.new("RGB", (2 * w, 2 * h), "white")
    for k, (title, scene, azim, elev) in enumerate(views):
        pic = Image.fromarray((np.clip(raster(scene, azim, elev, w, h), 0, 1) * 255).astype(np.uint8))
        ImageDraw.Draw(pic).text((14, 10), title, fill=(20, 20, 20))
        sheet.paste(pic, ((k % 2) * w, (k // 2) * h))
    sheet.save(path)
    print("wrote", path)


def main():
    base = make_base()
    cradle = make_cradle()
    # turn each part the way it prints: base deck-down, cradle on its side
    base_print = base.rotate([180, 0, 0]).translate([0, 0, DECK_TOP])
    cradle_print = cradle.rotate([-90, 0, 0]).translate([0, 0, CR_W / 2])
    for name, m in (("bot00_wheel_base_v1.stl", base_print), ("bot00_phone_cradle_v1.stl", cradle_print)):
        tm = to_trimesh(m)
        report(name, m, tm)
        tm.export(os.path.join(HERE, name))
    if "--preview" in sys.argv:
        preview(base, cradle, base_print, cradle_print, os.path.join(HERE, "preview_v1.png"))


if __name__ == "__main__":
    main()
