#!/usr/bin/env python3
"""bot00 wheeled base, v3: four FS90R continuous servos, open belly, LEGO-compatible top, shelves, phone cradle.

Writes the printable STL files next to this script (and, with --preview, a picture):

    bot00_wheel_base_v3.stl     the base, already turned deck-down for printing
    bot00_stud_plate_v3.stl     LEGO-compatible top plate, studs up, screws or glues onto the deck
    bot00_phone_cradle_v3.stl   the phone cradle, already laid on its side for printing
    bot00_shelf_v3.stl          one LEGO-compatible shelf plate (print as many as you want levels)
    bot00_post_20mm_v3.stl      spacer post, 20 mm (print 4 per level)
    bot00_post_30mm_v3.stl      spacer post, 30 mm
    bot00_lego_fit_test4b.stl   a small strip that finds the stud and tube size your printer needs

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
VER = "v3"

# ---- parts you bolt on ----------------------------------------------------------------
WHEEL_D = 60.0        # FS90R wheel, 60 x 8 mm
WHEEL_W = 8.0
SERVO_L = 23.2        # FS90R case, long side (older ones are 22.5)
SERVO_W = 12.5        # FS90R case, short side (older ones are 12.1)
SERVO_TAB_Z = 16.0    # case bottom to the underside of the mounting tabs
SERVO_SCREW_PITCH = 27.8   # between the two tab screw holes
SERVO_SHAFT_OFF = 5.6      # output shaft sits this far from the middle of the case
WIN_L = 23.8          # gap the servo case sits in (fits both case sizes)
PILOT_D = 1.6         # pilot hole for the small self-tapping screws that come with the servo

# ---- the base -------------------------------------------------------------------------
DECK_L = 160.0        # along x
DECK_W = 112.0        # along y: 14 studs (the length is 20 studs)
DECK_T = 3.0
CORNER_R = 6.0
WHEELBASE = 120.0     # front axle to rear axle
AXLE_Z = WHEEL_D / 2.0
SERVO_GAP_TOP = 0.75  # air between the top of the servo case and the deck
DECK_UNDER = AXLE_Z + SERVO_W / 2 + SERVO_GAP_TOP     # 37: the belly, nothing hangs below it
DECK_TOP = DECK_UNDER + DECK_T                         # 40
RIM_T = 4.0           # stiffening rim under the deck edge
RIM_H = 5.0
LEG_T = 5.0           # servo brackets: thickness of the plate the tabs screw to
LEG_W = 8.1           # width of each leg beside the servo
LEG_BOTTOM = AXLE_Z - SERVO_W / 2 + 0.25              # 24: just above the servo's underside
GUS_T = 3.5           # gusset behind each leg
GUS_D = 10.0
GRID = 8.0            # M3 hole grid: the LEGO pitch, so every hole falls between four studs
GRID_D = 3.4
GRID_NX = 9           # holes from -72 to +72 along x
GRID_NY = 6           # holes from -48 to +48 along y

# ---- shelves and posts ----------------------------------------------------------------
SHELF_L = 96.0        # along x: 12 studs
SHELF_W = 80.0        # along y: 10 studs
SOCKET_DEPTH = 2.8    # hollow under the shelf: room for our own studs, which print 2.5 tall. A LEGO plate has 2.2
SHELF_ROOF = 1.6      # solid top of the shelf, above the hollow
SHELF_T = SOCKET_DEPTH + SHELF_ROOF
SHELF_NX = 5          # holes from -40 to +40
SHELF_NY = 4          # holes from -32 to +32
POST_AF = 8.0         # hex post, across the flats
POST_BORE = 2.8       # an M3 screw cuts its own thread in this
POST_LENGTHS = (20.0, 30.0)

# ---- LEGO-compatible top plate and fit test ---------------------------------------------
# The shapes are a LEGO brick's own. On top: round studs with a rounded top edge. Underneath: a hollow
# with one outer wall and a hollow tube between every four studs; a stud is held between tubes and wall,
# and the thin tubes give a little, which is what makes the grip forgiving.
# LEGO's numbers: 8.0 pitch, stud 4.8 x 1.7 (1.8 with the logo), wall 1.5, tube 6.51 outside and 4.8
# inside, 0.1 held back at each outer edge so parts sit side by side.
# A printer makes small round shapes come out smaller than drawn (a stud drawn 5.16 measured 4.92 in
# PETG), so the round ones are drawn larger by the numbers marked "fit test".
STUD_PITCH = 8.0
STUD_H = 2.4          # fit test: prints as 2.5 (a stud drawn 2.6 measured 2.68). LEGO's is 1.8; taller grips a brick better
STUD_D = 5.16         # fit test. With the shrink correction below this is 5.18 in the file
STUD_EDGE = 0.2       # the rounded top edge, so a brick finds its way on
LEGO_EDGE = 0.1
LEGO_WALL = 1.5
TUBE_OD = 6.51
TUBE_WALL = 0.855
TUBE_GROW = 0.60      # fit test: added to the tube's outside so printed tubes grip
TUBE_EDGE = 0.25      # lead-in on the tube's open end; also takes up the squashed first layer on the bed
CLEAR_SOCKET_D = STUD_D + 0.6   # the cradle is bolted, so its sockets only make room for the studs
CLEAR_DEPTH = STUD_H + 0.5
PLATE_T = 2.0         # thickness of the stud plate under the studs
# The plastic shrinks as it cools: both round-3 strips, drawn 143.8 long, measured 143.25 in PETG.
# Every part is made larger by this much along the bed when it is saved, so the printed studs land on
# LEGO's 8.0 pitch (uncorrected, a 20-stud row comes out 0.6 short). Set it to 1.0 for no correction.
SHRINK_XY = 0.9962
# Fit test, round 4: one 2 x 24 strip, studs on top and a LEGO underside below, printed the way the shelf prints.
#   round 1: studs 4.7 to 5.0 loose even at 5.0; round holes 4.8 would not go on, 5.1 a little loose
#   round 2: studs 5.1 no grip, 5.2 and up would not go on; four-flat holes all loose, 4.8 the best
#   round 3: studs 5.16 x 2.6 the best, a bit loose; tubes +0.40 with a 2.2 hollow the best, a bit loose
#            (the same tubes with a 3.0 hollow gripped less)
# Section 2 is what the full-size parts use; 1 is looser, 3 and 4 tighter.
FIT_STUD_D = (5.14, 5.16, 5.18, 5.20)
FIT_TUBE_GROW = (0.50, 0.60, 0.70, 0.80)
FIT_COLS = 6                          # studs along the strip in each section; the strip is 2 studs wide

# ---- the phone cradle -----------------------------------------------------------------
CR_W = 96.0           # width: 12 studs (the phone may be wider: the slot is open at both ends)
CR_BASE_T = 4.6       # thick enough for stud sockets underneath
CR_BASE_X0, CR_BASE_X1 = -40.0, 24.0    # 8 studs long
CR_HOLES_X = (-32.0, 16.0)       # on the 8 mm grid once the cradle is at CRADLE_X
CR_HOLES_Y = (-32.0, 32.0)
CR_FLOOR_Z = 21.0     # the phone's bottom edge sits here: above the wheel tops
CR_SLOT = 13.5        # room for a phone in its case
CR_LIP_H = 6.0
CR_LIP_T = 3.0
CR_LEAN = 18.0        # degrees the phone leans back
CR_REST_LEN = 55.0    # height of the back rest above the slot floor
CR_REST_T = 4.0
CR_STRUT_UP = 39.0    # the strut meets the rest this far above the slot floor
CR_BAND_NOTCH = (23.0, 8.0, 3.0)  # height above the slot floor, length, depth: for a rubber band

# ---- where things go on the deck (used by the picture and the notes) -------------------
CRADLE_X = 56.0       # cradle origin: its base covers x = 16 to 80, its screws land on x = 24 and x = 72
STACK_X = -32.0       # middle of the shelf stack: posts on x = -72 and x = 8, y = +-32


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


def grid_hole_ok(i, j):
    """No holes where a nut could not go: over the servos and their gussets."""
    return not (abs(j) >= 5 and abs(i) >= 4)


def front_mark(z0, z1):
    ax = GRID_NX * GRID + 2.0                     # a triangle hole at the front middle, pointing forward
    return CrossSection([[(ax - 4, -4.5), (ax + 4, 0), (ax - 4, 4.5)]]).extrude(z1 - z0).translate([0, 0, z0])


def grid_holes(z0, z1):
    return [cyl_z(i * GRID, j * GRID, z0, z1, GRID_D)
            for i in range(-GRID_NX, GRID_NX + 1) for j in range(-GRID_NY, GRID_NY + 1)
            if grid_hole_ok(i, j) and not (i == GRID_NX and j == 0)]


def make_base():
    outline = rounded_rect(DECK_L, DECK_W, CORNER_R)
    deck = outline.extrude(DECK_T).translate([0, 0, DECK_UNDER])
    rim = (outline.extrude(RIM_H) - rounded_rect(DECK_L - 2 * RIM_T, DECK_W - 2 * RIM_T, max(CORNER_R - RIM_T, 0.5))
           .extrude(RIM_H + 2).translate([0, 0, -1])).translate([0, 0, DECK_UNDER - RIM_H])
    adds, cuts = [deck, rim], []
    half = WIN_L / 2 + LEG_W
    for case_x, _shaft_x, sy in servo_centres():
        ya, yb = sorted((sy * (DECK_W / 2 - LEG_T), sy * DECK_W / 2))
        adds.append(box(case_x - half, case_x + half, ya, yb, LEG_BOTTOM, DECK_UNDER + 0.5))
        y_in = sy * (DECK_W / 2 - LEG_T)
        for side in (1, -1):                      # a gusset behind each leg, on the side away from the servo
            xa, xb = sorted((case_x + side * (half - GUS_T), case_x + side * half))
            pts = []
            for x in (xa, xb):
                pts += [(x, y_in + sy * 0.5, LEG_BOTTOM), (x, y_in + sy * 0.5, DECK_UNDER + 0.5),
                        (x, y_in - sy * GUS_D, DECK_UNDER + 0.5), (x, y_in - sy * GUS_D, DECK_UNDER - 1.0)]
            adds.append(Manifold.hull_points(pts))
        # the gap the servo sits in is open at the bottom: nothing under the servo
        cuts.append(box(case_x - WIN_L / 2, case_x + WIN_L / 2, ya - 1, yb + 1, LEG_BOTTOM - 1, DECK_UNDER))
        for dx in (-SERVO_SCREW_PITCH / 2, SERVO_SCREW_PITCH / 2):
            cuts.append(cyl_y(case_x + dx, AXLE_Z, ya - 1, yb + 1, PILOT_D))
    cuts += grid_holes(DECK_UNDER - 1, DECK_TOP + 1)
    cuts.append(front_mark(DECK_UNDER - 1, DECK_TOP + 1))
    body = union(adds) ^ outline.extrude(DECK_TOP + 2).translate([0, 0, -1])
    return body - union(cuts)


def stud_spots(lx, ly):
    return [(-lx / 2 + STUD_PITCH * (i + 0.5), -ly / 2 + STUD_PITCH * (j + 0.5))
            for i in range(int(round(lx / STUD_PITCH))) for j in range(int(round(ly / STUD_PITCH)))]


def stud(x, y, z, d=None, h=None):
    """One LEGO stud standing on the surface at height z, with the rounded top edge."""
    d = STUD_D if d is None else d
    h = STUD_H if h is None else h
    r, e = d / 2.0, STUD_EDGE
    body = Manifold.cylinder(h - e + 0.1, r, r, 48).translate([0, 0, -0.1])
    top = Manifold.cylinder(e, r, r - e, 48).translate([0, 0, h - e])
    return (body + top).translate([x, y, z])


def tube(x, y, depth, grow=None):
    """One hollow LEGO tube, open end at z = 0, reaching just into the roof above the hollow."""
    grow = TUBE_GROW if grow is None else grow
    ro = (TUBE_OD + grow) / 2.0
    ri = ro - TUBE_WALL
    e = TUBE_EDGE
    outer = Manifold.cylinder(e, ro - e, ro, 48) + Manifold.cylinder(depth + 0.05 - e, ro, ro, 48).translate([0, 0, e])
    return (outer - cyl_z(0, 0, -1, depth + 1, 2 * ri, 48)).translate([x, y, 0])


def lego_underside(nx, ny, depth, grow=None, cx=0.0, cy=0.0):
    """The underside of an nx by ny LEGO part centred on (cx, cy), bottom at z = 0:
    returns (the hollow to cut out, the tubes to add back)."""
    hx = STUD_PITCH * nx / 2.0 - LEGO_EDGE - LEGO_WALL
    hy = STUD_PITCH * ny / 2.0 - LEGO_EDGE - LEGO_WALL
    hollow = box(cx - hx, cx + hx, cy - hy, cy + hy, -1, depth)
    tubes = [tube(cx - STUD_PITCH * nx / 2.0 + STUD_PITCH * i, cy - STUD_PITCH * ny / 2.0 + STUD_PITCH * j, depth, grow)
             for i in range(1, nx) for j in range(1, ny)]
    return hollow, union(tubes)


def make_stud_plate():
    """LEGO-compatible top for the deck, bottom at z = 0. Same holes as the deck, so anything can still be bolted through."""
    plate = rounded_rect(DECK_L, DECK_W, CORNER_R).extrude(PLATE_T)
    studs = [stud(x, y, PLATE_T) for x, y in stud_spots(DECK_L, DECK_W)
             if not (x > DECK_L / 2 - STUD_PITCH and abs(y) < STUD_PITCH)]      # the two front middle studs make room for the mark
    return plate + union(studs) - union(grid_holes(-1, PLATE_T + 1) + [front_mark(-1, PLATE_T + 1)])


def make_shelf():
    """A LEGO-compatible shelf, bottom at z = 0: studs on top, a LEGO underside (wall and tubes), and an
    M3 hole down the middle of every tube."""
    nx, ny = int(round(SHELF_L / STUD_PITCH)), int(round(SHELF_W / STUD_PITCH))
    plate = rounded_rect(SHELF_L - 2 * LEGO_EDGE, SHELF_W - 2 * LEGO_EDGE, LEGO_WALL).extrude(SHELF_T)
    hollow, tubes = lego_underside(nx, ny, SOCKET_DEPTH)
    studs = [stud(x, y, SHELF_T) for x, y in stud_spots(SHELF_L, SHELF_W)]
    holes = [cyl_z(i * GRID, j * GRID, -1, SHELF_T + 1, GRID_D)
             for i in range(-SHELF_NX, SHELF_NX + 1) for j in range(-SHELF_NY, SHELF_NY + 1)]
    return plate - hollow + tubes + union(studs) - union(holes)


def make_post(length):
    r = POST_AF / math.sqrt(3.0)
    return Manifold.cylinder(length, r, r, 6) - cyl_z(0, 0, -1, length + 1, POST_BORE)


def make_fit():
    """One strip, 2 studs wide, built like the shelf and printed the same way (hollow side on the bed):
    studs on top, and underneath one outer wall with an unbroken row of tubes, exactly as on a LEGO
    plate. Each section has its own stud size and tube size; k + 1 notches in the top edge name
    section k. The tube on the line between two sections takes the looser section's size, so a part
    placed one stud in from each end of a section touches only that section's tubes."""
    n, ny = len(FIT_STUD_D), 2
    nx = FIT_COLS * n
    lx, ly = STUD_PITCH * nx, STUD_PITCH * ny
    strip = box(-lx / 2 + LEGO_EDGE, lx / 2 - LEGO_EDGE, -ly / 2 + LEGO_EDGE, ly / 2 - LEGO_EDGE, 0, SHELF_T)
    in_x, in_y = lx / 2 - LEGO_EDGE - LEGO_WALL, ly / 2 - LEGO_EDGE - LEGO_WALL
    hollow = box(-in_x, in_x, -in_y, in_y, -1, SOCKET_DEPTH)
    tubes, studs, notches = [], [], []
    for i in range(1, nx):
        k = i // FIT_COLS if i % FIT_COLS else i // FIT_COLS - 1
        tubes.append(tube(-lx / 2 + STUD_PITCH * i, 0.0, SOCKET_DEPTH, FIT_TUBE_GROW[k]))
    for i in range(nx):
        for j in range(ny):
            studs.append(stud(-lx / 2 + STUD_PITCH * (i + 0.5), -ly / 2 + STUD_PITCH * (j + 0.5), SHELF_T,
                              FIT_STUD_D[i // FIT_COLS]))
    for k in range(n):
        x0 = -lx / 2 + (k + 0.5) * STUD_PITCH * FIT_COLS - (2.0 + 3.6 * k) / 2.0      # the group sits mid-section
        for m in range(k + 1):                    # cut above where a LEGO stud reaches, so the wall still grips
            notches.append(box(x0 + 3.6 * m, x0 + 2.0 + 3.6 * m, ly / 2 - LEGO_EDGE - 0.7, ly / 2 + 1, 2.0, SHELF_T + 1))
    return strip - hollow + union(tubes) + union(studs) - union(notches)


def cradle_profile():
    """Side view of the cradle (x forward, z up), as closed outlines."""
    t = math.tan(math.radians(CR_LEAN))
    rest_x = -5.0                                   # front face of the rest at the slot floor
    lip_x = rest_x + CR_SLOT                        # inner face of the lip
    back = CR_REST_T / math.cos(math.radians(CR_LEAN))
    top_z = CR_FLOOR_Z + CR_REST_LEN
    top_x = rest_x - CR_REST_LEN * t
    strut_z = CR_FLOOR_Z + CR_STRUT_UP
    strut_x = rest_x - back - CR_STRUT_UP * t       # back face of the rest at that height
    polys = [
        [(CR_BASE_X0, 0), (CR_BASE_X1, 0), (CR_BASE_X1, CR_BASE_T), (CR_BASE_X0, CR_BASE_T)],            # base plate
        [(rest_x - back - 0.5, CR_BASE_T - 0.5), (lip_x + CR_LIP_T, CR_BASE_T - 0.5),
         (lip_x + CR_LIP_T, CR_FLOOR_Z), (rest_x - back - 0.5, CR_FLOOR_Z)],                             # riser
        [(lip_x, CR_FLOOR_Z - 0.5), (lip_x + CR_LIP_T, CR_FLOOR_Z - 0.5),
         (lip_x + CR_LIP_T, CR_FLOOR_Z + CR_LIP_H), (lip_x, CR_FLOOR_Z + CR_LIP_H)],                     # lip
        [(rest_x - back, CR_FLOOR_Z - 0.5), (rest_x, CR_FLOOR_Z - 0.5),
         (top_x, top_z), (top_x - back, top_z)],                                                         # rest
        [(-26.0, CR_BASE_T - 0.5), (-23.0, CR_BASE_T - 0.5), (strut_x + 2.4, strut_z), (strut_x - 0.6, strut_z)],  # strut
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
    for x, y in stud_spots(CR_BASE_X1 - CR_BASE_X0, CR_W):      # sockets so the base sits down over the studs
        cuts.append(cyl_z(x + (CR_BASE_X0 + CR_BASE_X1) / 2, y, -1, CLEAR_DEPTH, CLEAR_SOCKET_D, 32))
    up, nl, nd = CR_BAND_NOTCH
    for sy in (1, -1):
        y0, y1 = (CR_W / 2 - nd, CR_W / 2 + 1) if sy > 0 else (-CR_W / 2 - 1, -CR_W / 2 + nd)
        cx = rest_x - up * t
        cuts.append(box(cx - back - 2.9, cx + 3, y0, y1, CR_FLOOR_Z + up, CR_FLOOR_Z + up + nl))   # stops short of the strut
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
        shade = 0.32 + 0.68 * np.clip((n * light).sum(axis=1), 0, 1)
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


def preview(parts, prints, path):
    from PIL import Image, ImageDraw
    base, cradle, shelf, post20, post30, plate = parts
    top = DECK_TOP + PLATE_T                      # things with sockets sit here; flat things sit on the stud tops
    on_studs = top + STUD_H

    def servo_and_wheel(case_x, shaft_x, sy):
        y_face = sy * DECK_W / 2
        ya, yb = sorted((y_face - sy * SERVO_TAB_Z, y_face + sy * 6.8))
        case = box(case_x - SERVO_L / 2, case_x + SERVO_L / 2, ya, yb, AXLE_Z - SERVO_W / 2, AXLE_Z + SERVO_W / 2)
        ya, yb = sorted((y_face, y_face + sy * 2.5))
        tabs = box(case_x - 16.2, case_x + 16.2, ya, yb, AXLE_Z - SERVO_W / 2, AXLE_Z + SERVO_W / 2)
        ya, yb = sorted((y_face + sy * 14.0, y_face + sy * (14.0 + WHEEL_W)))
        return case + tabs, cyl_y(shaft_x, AXLE_Z, ya, yb, WHEEL_D, 64)

    phone = box(-9.5, 0, -37.5, 37.5, 0, 150).rotate([0, -CR_LEAN, 0]).translate([CRADLE_X + 6.0, 0, top + CR_FLOOR_Z + 9.5 * math.sin(math.radians(CR_LEAN)) + 0.1])
    servos, wheels = [], []
    for c in servo_centres():
        sv, wh = servo_and_wheel(*c)
        servos.append(sv); wheels.append(wh)
    # the stack: battery holder on the deck, board on shelf 1, an empty shelf 2 above it
    z1 = on_studs + POST_LENGTHS[0]
    battery = box(STACK_X - 29, STACK_X + 29, -31, 31, on_studs, on_studs + 16)
    s1 = z1 + SHELF_T + STUD_H                    # top of the studs on shelf 1
    z2 = s1 + POST_LENGTHS[1]
    board = box(STACK_X - 32.5, STACK_X + 32.5, -28, 28, s1 + 3, s1 + 4.6) \
        + box(STACK_X - 26, STACK_X + 25, -10.5, 10.5, s1 + 4.6, s1 + 15)
    posts = [post20.translate([STACK_X + sx * 40, sy * 32, on_studs]) for sx in (1, -1) for sy in (1, -1)] \
        + [post30.translate([STACK_X + sx * 40, sy * 24, s1]) for sx in (1, -1) for sy in (1, -1)]
    shelves = shelf.translate([STACK_X, 0, z1]) + shelf.translate([STACK_X, 0, z2])
    green, orange, blue, black, grey = (0.22, 0.62, 0.50), (0.96, 0.66, 0.20), (0.30, 0.42, 0.85), (0.22, 0.22, 0.24), (0.72, 0.76, 0.82)
    teal, white, red, pcb = (0.35, 0.78, 0.74), (0.93, 0.93, 0.90), (0.85, 0.30, 0.25), (0.10, 0.42, 0.22)
    yellow = (0.98, 0.84, 0.25)
    chassis = [(base, green), (union(servos), blue), (union(wheels), black)]
    plate_on = (plate.translate([0, 0, DECK_TOP]), yellow)
    stack = [(shelves, teal), (union(posts), white), (battery, red), (board, pcb)]
    cradle_on = (cradle.translate([CRADLE_X, 0, top]), orange)
    base_p, cradle_p, shelf_p, post20_p, post30_p, plate_p = prints
    bx = 270.0                                    # second bed, drawn beside the first
    bed = [(box(-128, 128, -128, 128, -1.5, 0) + box(bx - 128, bx + 128, -128, 128, -1.5, 0), (0.82, 0.82, 0.80)),
           (base_p.translate([-40, 64, 0]), green), (cradle_p.translate([-80, -62, 0]), orange),
           (union([post20_p.translate([0 + 14 * (k % 2), -90 + 14 * (k // 2), 0]) for k in range(4)]
                  + [post30_p.translate([40 + 14 * (k % 2), -90 + 14 * (k // 2), 0]) for k in range(4)]), white),
           (plate_p.translate([bx - 40, 64, 0]), yellow),
           (shelf_p.translate([bx - 74, -76, 0]) + shelf_p.translate([bx + 28, -76, 0]), teal)]
    w, h = 900, 640
    views = [
        ("Assembled, front left. Yellow = stud plate, grey = phone, red = battery holder", chassis + [plate_on] + stack + [cradle_on, (phone, grey)], -55, 22),
        ("Assembled, rear right, phone removed: two shelves on posts behind the cradle", chassis + [plate_on] + stack + [cradle_on], 125, 28),
        ("Bare platform with the stud plate on: build on it with LEGO, or bolt through the holes", chassis + [plate_on], -50, 40),
        ("As it prints, on two P1S beds: no supports", bed, -62, 40),
    ]
    sheet = Image.new("RGB", (2 * w, 2 * h), "white")
    for k, (title, scene, azim, elev) in enumerate(views):
        pic = Image.fromarray((np.clip(raster(scene, azim, elev, w, h), 0, 1) * 255).astype(np.uint8))
        ImageDraw.Draw(pic).text((14, 10), title, fill=(20, 20, 20))
        sheet.paste(pic, ((k % 2) * w, (k // 2) * h))
    sheet.save(path)
    print("wrote", path)


def main():
    base, cradle, shelf, plate = make_base(), make_cradle(), make_shelf(), make_stud_plate()
    posts = [make_post(n) for n in POST_LENGTHS]
    # turn each part the way it prints: base deck-down, cradle on its side, the rest as built
    base_print = base.rotate([180, 0, 0]).translate([0, 0, DECK_TOP])
    cradle_print = cradle.rotate([-90, 0, 0]).translate([0, 0, CR_W / 2])
    out = [("bot00_wheel_base_%s.stl" % VER, base_print), ("bot00_stud_plate_%s.stl" % VER, plate),
           ("bot00_phone_cradle_%s.stl" % VER, cradle_print), ("bot00_shelf_%s.stl" % VER, shelf)]
    out += [("bot00_post_%dmm_%s.stl" % (n, VER), p) for n, p in zip(POST_LENGTHS, posts)]
    fit = make_fit()
    out += [("bot00_lego_fit_test4b.stl", fit)]
    grow = 1.0 / SHRINK_XY
    for name, m in out:
        m = m.scale([grow, grow, 1.0])            # along the bed only: height does not shrink the same way
        tm = to_trimesh(m)
        report(name, m, tm)
        tm.export(os.path.join(HERE, name))
    print("belly %.1f mm, rim %.1f mm, servo brackets %.1f mm, deck top %.1f mm above the floor" % (
        DECK_UNDER, DECK_UNDER - RIM_H, LEG_BOTTOM, DECK_TOP))
    print("saved %.2f%% larger along the bed to cancel shrinkage" % ((grow - 1.0) * 100.0))
    if "--preview" in sys.argv:
        from PIL import Image, ImageDraw
        turned = fit.rotate([180, 0, 0]).translate([0, -14, SHELF_T])     # shown hollow side up; it prints hollow side down
        scene = [(fit.translate([0, 14, 0]), (0.22, 0.62, 0.50)), (turned, (0.96, 0.66, 0.20))]
        pic = Image.fromarray((np.clip(raster(scene, -72, 42, 1500, 480), 0, 1) * 255).astype(np.uint8))
        ImageDraw.Draw(pic).text((14, 10), "LEGO fit test 4: one strip, seen from the top (green) and turned over (orange). Notches in the top edge count the section: 1 to 4", fill=(20, 20, 20))
        pic.save(os.path.join(HERE, "preview_fit_test.png"))
        preview((base, cradle, shelf, posts[0], posts[1], plate), (base_print, cradle_print, shelf, posts[0], posts[1], plate),
                os.path.join(HERE, "preview_%s.png" % VER))


if __name__ == "__main__":
    main()
