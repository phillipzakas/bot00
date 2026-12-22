"""Team A, phase 1: GECKO. Terrain first.

The phone lies on its long side, leaning back 25 degrees, slung between the four tyres (its ends hang in
the gap between the front and the rear wheel on each side). The battery and the board live in a "pack"
behind it that also props the back rest. Everything is a named number, in millimetres.
Robot axes: +x forward, +y left, +z up, the floor is z = 0.
"""
import math

import kit
from kit import box, cyl_x, cyl_y, cyl_z, rounded_rect, union
from manifold3d import CrossSection, Manifold

# ---- colours: day-gecko green body, white face frame, orange for everything a hand touches ------------
GRAPHITE, GREEN, WHITE, ORANGE = (0.20, 0.21, 0.24), (0.42, 0.78, 0.22), (0.95, 0.94, 0.90), (0.98, 0.52, 0.12)
BLUE, BLACK, RED, PCB = (0.30, 0.42, 0.85), (0.13, 0.13, 0.14), (0.80, 0.25, 0.22), (0.10, 0.42, 0.22)

# ---- chassis --------------------------------------------------------------------------------------------
DECK_L, DECK_W, DECK_T = 192.0, 136.0, 3.0      # 24 x 17 studs
CORNER_R = 6.0
AX = 76.0                                        # axles at x = +-76: wheelbase 152
AXLE_Z = kit.WHEEL_D / 2.0
DECK_UNDER = AXLE_Z + kit.SERVO_W / 2 + 0.75     # 37: the belly
DECK_TOP = DECK_UNDER + DECK_T                   # 40
PLATE_T = 2.0
TOP = DECK_TOP + PLATE_T                         # 42: the flat top the cradle and the pack stand on
RIM_T, RIM_H = 4.0, 5.0
LEG_T, LEG_W = 5.0, 8.1
LEG_BOTTOM = AXLE_Z - kit.SERVO_W / 2 + 0.25     # 24
GUS_T, GUS_D = 3.5, 10.0
Y_FACE = DECK_W / 2                              # 68: the servo tabs screw to this face
WHEEL_Y = Y_FACE + 14.0 + kit.WHEEL_W / 2        # 86: track 172

# cable passages through the deck and the stud plate: (name, x, y, hole diameter, plug diameter)
CABLES = [("center", 0.0, 0.0, 14.0, 13.0), ("front", 84.0, 0.0, 14.0, 13.0), ("rear", -84.0, 0.0, 14.0, 13.0),
          ("wheel_fl", 86.0, 46.0, 11.0, 10.0), ("wheel_fr", 86.0, -46.0, 11.0, 10.0),
          ("wheel_rl", -86.0, 46.0, 11.0, 10.0), ("wheel_rr", -86.0, -46.0, 11.0, 10.0)]

# ---- the phone and its cradle (local axes: u toward the screen, v up the back rest) --------------------------
LEAN = 25.0
CL, SL = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
X0, Z0 = 20.0, 51.0          # where the phone's lower back edge sits
PH_L, PH_W, PH_T = kit.PHONE_MAX["h"], kit.PHONE_MAX["w"], kit.PHONE_MAX["t"]   # 170 long, 84 high, 21 thick
SLOT = PH_T + 0.6            # between the back rest and the lip
REST_T, FLOOR_T, LIP_T, LIP_H = 4.0, 3.0, 3.0, 6.0
REST_V = 76.0                # the back rest reaches this far up the phone
Y_WALL = PH_L / 2 + 0.3      # inner face of the fixed end wall, on the left (the phone's port end)
WALL_T = 3.0
Y_END = -83.5                # the trough stops here on the right, just short of the phone's camera end
Y_REST = -26.0               # the back rest stops here: the camera bump (up to 14 mm) hangs free behind it
CAP_V = PH_W + 0.5           # underside of the claws over the phone's top edge
ARM_YI, ARM_T = -(PH_L / 2 + 1.15), 2.4          # inner face and thickness of the sprung arm
ARM_PAD = 1.0
ARM_U0, ARM_U1, ARM_UT = 2.0, SLOT + LIP_T, 19.0  # the arm is this wide; its tongue reaches from ARM_U0 to ARM_UT
ARM_PRELOAD = 1.2            # the arm is printed bent this far inward at mid height, so it always pushes

# ---- the pack behind the phone --------------------------------------------------------------------------------
PACK_Y0, PACK_Y1 = -20.0, 47.0       # 67 wide, off centre: clear of the camera end, and it balances the bump
PACK_YC = (PACK_Y0 + PACK_Y1) / 2
PACK_XB = -76.0                      # rear wall, outer face
PACK_WALL = 2.4
PACK_FLOOR = 4.0
CELL1_Z0, CELL1_Z1 = TOP + PACK_FLOOR, TOP + PACK_FLOOR + 16.6     # battery (or a power bank, crosswise)
SHELF_T = 2.4
RAIL_H = 3.0
BROW_L, BEAM_T = 13.7, 6.0           # the cradle's brow reaches this far back over the roof; the roof is thicker under it
BAT_X = PACK_XB + PACK_WALL + 0.3 + 29.0     # the AA holder sits against the rear wall
BAT_Y = PACK_Y0 + 0.1 + 31.0                 # and its right end is flush with the pack's open right side
BRICK_X, BRICK_Y = -40.0, -24.0              # a LEGO 1 x 4 brick on this row of deck studs is the battery door
STOP_SCREWS = [(BAT_X + 29.0 + 1.9, 16.0), (BAT_X, BAT_Y + 31.0 + 1.9)]   # two M3 screws up through the floor fence the holder: front and left
ROOF_PLATE = (40.0, 64.0)


def L(u, v):
    """Cradle axes to the side view: (x, z)."""
    return (X0 + u * CL - v * SL, Z0 + u * SL + v * CL)


def loc(m):
    """A solid drawn in cradle axes (u, y, v) to where it sits on the robot."""
    return m.rotate([0, -LEAN, 0]).translate([X0, 0, Z0])


def place_phone(m):
    """Phone on its long side: port end to the left (+y), camera end to the right, then leaned back."""
    return loc(m.rotate([90, 0, 0]).translate([0.05, PH_L / 2, PH_W / 2 + 0.05]))


def ccw(poly):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    return list(poly) if a > 0 else list(reversed(poly))


def prism_xz(cs, y0, y1):
    """A side view (x, z) pushed along y."""
    if not isinstance(cs, CrossSection):
        cs = CrossSection([ccw(cs)])
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def prism_yv(poly, u0, u1):
    """An end view (y, v) pushed along u, in cradle axes."""
    return CrossSection([ccw(poly)]).extrude(u1 - u0).rotate([90, 0, 0]).rotate([0, 0, 90]).translate([u0, 0, 0])


def rest_back_x(z, off=0.0):
    """x of the back rest's rear face (moved off mm further back, square to it) at height z."""
    u = -REST_T - off
    v = (z - Z0 - u * SL) / CL
    return X0 + u * CL - v * SL


ROOF_Z = L(-REST_T, REST_V)[1] - 3.2             # top of the pack roof; the cradle's brow lies on it
WB_X, WF_X = L(-REST_T, -FLOOR_T)[0], L(SLOT + LIP_T, -FLOOR_T)[0]      # back and front of the cradle's foot
PACK_XF = WB_X - 0.24
BEAM_X = rest_back_x(ROOF_Z) - BROW_L


# ---- chassis and stud plate ---------------------------------------------------------------------------------------
def servo_spots():
    """(x of the case middle, x of the shaft, side): the cases reach toward the middle of the car."""
    return [(sx * (AX - kit.SERVO_SHAFT_OFF), sx * AX, sy) for sx in (1, -1) for sy in (1, -1)]


def m3_spots():
    """The M3 grid: on the corners between four studs. None where a nut could not go."""
    out = []
    for i in range(-11, 12):
        for j in range(-8, 8):
            x, y = 8.0 * i, 8.0 * j + 4.0
            if abs(x) >= 48 and abs(y) >= 52:
                continue                                  # over the servos and their gussets
            if any(math.hypot(x - cx, y - cy) < d / 2 + 3.2 for _, cx, cy, d, _ in CABLES):
                continue
            if any(math.hypot(x - cx, y - cy) < 5.0 for cx, cy in STOP_SCREWS):
                continue
            out.append((x, y))
    return out


def deck_cuts(z0, z1):
    return [cyl_z(x, y, z0, z1, kit.M3_CLEAR, 16) for x, y in m3_spots() + STOP_SCREWS] + [cyl_z(x, y, z0, z1, d) for _, x, y, d, _ in CABLES]


def make_chassis():
    outline = rounded_rect(DECK_L, DECK_W, CORNER_R)
    deck = outline.extrude(DECK_T).translate([0, 0, DECK_UNDER])
    rim = (outline.extrude(RIM_H) - rounded_rect(DECK_L - 2 * RIM_T, DECK_W - 2 * RIM_T, max(CORNER_R - RIM_T, 0.5))
           .extrude(RIM_H + 2).translate([0, 0, -1])).translate([0, 0, DECK_UNDER - RIM_H])
    adds, cuts = [deck, rim], []
    half = kit.SERVO_GAP / 2 + LEG_W
    for case_x, _shaft_x, sy in servo_spots():
        ya, yb = sorted((sy * (Y_FACE - LEG_T), sy * Y_FACE))
        adds.append(box(case_x - half, case_x + half, ya, yb, LEG_BOTTOM, DECK_UNDER + 0.5))
        y_in = sy * (Y_FACE - LEG_T)
        for side in (1, -1):
            xa, xb = sorted((case_x + side * (half - GUS_T), case_x + side * half))
            pts = []
            for x in (xa, xb):
                pts += [(x, y_in + sy * 0.5, LEG_BOTTOM), (x, y_in + sy * 0.5, DECK_UNDER + 0.5),
                        (x, y_in - sy * GUS_D, DECK_UNDER + 0.5), (x, y_in - sy * GUS_D, DECK_UNDER - 1.0)]
            adds.append(Manifold.hull_points(pts))
        cuts.append(box(case_x - kit.SERVO_GAP / 2, case_x + kit.SERVO_GAP / 2, ya - 1, yb + 1, LEG_BOTTOM - 1, DECK_UNDER))
        for dx in (-kit.SERVO_SCREW_PITCH / 2, kit.SERVO_SCREW_PITCH / 2):
            cuts.append(cyl_y(case_x + dx, AXLE_Z, ya - 1, yb + 1, kit.PILOT_D, 12))
    cuts += deck_cuts(DECK_UNDER - 1, DECK_TOP + 1)
    # windows in the front and rear rim for distance sensors under the deck
    for sx, ys in ((1, (-34.0, 34.0)), (-1, (0.0,))):
        for yc in ys:
            xa, xb = sorted((sx * (DECK_L / 2 - RIM_T - 1), sx * (DECK_L / 2 + 1)))
            cuts.append(box(xa, xb, yc - 10, yc + 10, DECK_UNDER - RIM_H - 1, DECK_UNDER))
    body = union(adds) ^ outline.extrude(DECK_TOP + 2).translate([0, 0, -1])
    return body - union(cuts)


def stud_ok(x, y):
    if WB_X - 4.5 < x < WF_X + 2.6:
        return False                                      # under the cradle's foot
    if PACK_XB - 3.0 < x < PACK_XF + 0.6 and PACK_Y0 - 3.5 < y < PACK_Y1 + 3.5:
        return False                                      # under the pack, with room for a brick beside it
    return not any(math.hypot(x - cx, y - cy) < d / 2 + 3.0 for _, cx, cy, d, _ in CABLES)


def make_stud_plate():
    """Bottom on z = 0."""
    plate = rounded_rect(DECK_L, DECK_W, CORNER_R).extrude(PLATE_T)
    st, n = kit.studs(24, 17, PLATE_T, keep=stud_ok)
    return plate + st - union(deck_cuts(-1, PLATE_T + 1)), n


# ---- the cradle ------------------------------------------------------------------------------------------------------
CRADLE_SCREWS = [(40.0, y, 53.0) for y in (-60.0, -44.0, -12.0, 28.0, 60.0)] + [(24.0, y, 48.4) for y in (-52.0, 4.0, 60.0)]
MOUSE = ((-26.0, 5.0), (52.0, 4.5))   # cable tunnels under the cradle, either side of the pack: (y, half width)
EAR_V = 103.0                 # tip of the two ears
BROW_SCREWS = [(BEAM_X + 6.0, -10.0), (BEAM_X + 6.0, 35.0)]
TONGUE_V0, TONGUE_V1 = -8.1, -3.1
ARM_SCREW = (10.5, -75.0)     # u, y


def make_cradle():
    e = SLOT + LIP_T
    trough = [(WB_X, TOP), (WF_X, TOP), L(e, -FLOOR_T), L(e, LIP_H), L(SLOT, LIP_H), L(SLOT, 0), L(-REST_T, 0), L(-REST_T, -FLOOR_T)]
    brow_z = L(-REST_T, REST_V)[1]
    rest = [L(-REST_T, -1), L(0, -1), L(0, REST_V), L(-REST_T, REST_V), (BEAM_X, brow_z), (BEAM_X, ROOF_Z),
            (rest_back_x(ROOF_Z), ROOF_Z)]
    wall = [(WB_X, TOP), (WF_X, TOP), L(e, -FLOOR_T), L(e, 89.5), L(e - 8, 95), L(-REST_T, EAR_V), L(-REST_T, -FLOOR_T)]   # the fixed ear
    adds = [prism_xz(trough, Y_END, Y_WALL + WALL_T), prism_xz(rest, Y_REST, Y_WALL + WALL_T), prism_xz(wall, Y_WALL, Y_WALL + WALL_T),
            loc(box(-REST_T, e, Y_WALL - 3.0, Y_WALL + 0.1, CAP_V, CAP_V + 4.0)),            # claw over the top edge
            loc(box(SLOT, e, Y_WALL - 3.0, Y_WALL + 0.1, CAP_V - 5.5, CAP_V + 0.1))]          # and down the front of it
    cuts = [loc(box(0.5, 21.5, Y_WALL - 0.5, Y_WALL + WALL_T + 1, 33.0, 53.0)),               # window for the charging plug
            loc(box(ARM_U0 - 0.1, ARM_UT + 0.1, Y_END - 1, -65.5, TONGUE_V0 - 0.1, TONGUE_V1 + 0.1)),   # pocket for the arm's tongue
            loc(cyl_z(ARM_SCREW[0], ARM_SCREW[1], -40, TONGUE_V0, kit.M3_CLEAR, 16)),
            loc(cyl_z(ARM_SCREW[0], ARM_SCREW[1], -40, TONGUE_V0 - 4.5, 6.5, 24))]
    cuts += [cyl_z(x, y, TOP - 1, zt, kit.M3_TAP, 16) for x, y, zt in CRADLE_SCREWS]
    cuts += [prism_yv([(y + hw, TOP - 1), (y + hw, TOP + 4.5), (y - hw, TOP + 4.5), (y - hw - 5.5, TOP - 1)], WB_X - 1, WF_X + 1) for y, hw in MOUSE]
    cuts += [cyl_z(x, y, ROOF_Z - 1, brow_z + 1, kit.M3_CLEAR, 16) for x, y in BROW_SCREWS]
    return union(adds) - union(cuts)


def arm_polys(bend):
    """End view (y, v) of the sprung arm: the whole thing, and the upright alone. bend = how far the pad
    sits inward of the straight shape (the printed part is bent inward so that it presses on the phone)."""
    yi, yo = ARM_YI, ARM_YI - ARM_T
    up = [(yo, TONGUE_V0), (yi, TONGUE_V0), (yi, 15), (yi + ARM_PAD, 17), (yi + ARM_PAD, 53), (yi, 55), (yi, CAP_V + 0.1),
          (yi + 4.15, CAP_V + 0.1), (yi + 4.15, CAP_V + 2.4), (yi + 2.6, CAP_V + 4.0), (yi, CAP_V + 4.0), (yi, EAR_V), (yo, EAR_V)]
    full = [(yo, TONGUE_V0), (-66.0, TONGUE_V0), (-66.0, TONGUE_V1), (yi + 2.4, TONGUE_V1), (yi, -0.5)] + up[2:]

    def sh(p):
        y, v = p
        return (y + bend * (v - TONGUE_V1) / (35.0 - TONGUE_V1), v) if v > TONGUE_V1 else (y, v)
    return [sh(p) for p in full], [sh(p) for p in up]


def make_arm(bend):
    """The sprung arm (the orange ear) in cradle axes."""
    full, up = arm_polys(bend)
    m = prism_yv(full, ARM_U0, ARM_UT) + prism_yv(up, ARM_U0, ARM_U1)
    ear = [(ARM_U0, -10), (ARM_U1, -10), (ARM_U1, 89.5), (ARM_U1 - 8, 95), (ARM_U0, EAR_V)]       # same sweep as the fixed ear
    m = m ^ prism_xz(ear, -100, -50)
    return m - cyl_z(ARM_SCREW[0], ARM_SCREW[1], -20, 0, kit.M3_TAP, 16)


def arm_on_bed(m):
    """Lying on its side, the tongue on the bed: the layers run along the arm, so it can flex."""
    return m.translate([-ARM_U0, 0, 0]).rotate([0, 0, -90]).rotate([-90, 0, 0])


# the liner: takes up the room an iPhone 17 Pro Max leaves in a holder sized for the largest phone
LINER_END = 6.5                                   # 170 - 163.4, less a little
LINER_U = kit.PHONE_17PM["t"] + 0.35              # the bar starts this far from the back rest
LINER_TOP = kit.PHONE_17PM["w"] + 0.5             # underside of the liner's claw


def make_liner():
    """In cradle axes. The thin phone still leans on the back rest and stands on the floor. A bar fills the
    slot between its screen and the lip (no higher than the lip). A block fills the gap at the port end, sits
    under the cradle's claw, and carries a smaller claw for the thin phone."""
    y1 = Y_WALL - 0.3
    y0 = y1 - LINER_END
    bar = box(LINER_U, SLOT - 0.1, -70.0, y0 + 0.1, 0.0, LIP_H)
    block = box(0.0, SLOT - 0.1, y0, y1, 0.0, CAP_V - 0.2) - box(-1, LINER_U + 0.4, y0 - 1, y1 + 1, 33.0, 53.0)   # notch for the plug
    claw = box(0.0, SLOT - 0.1, y0 - 3.0, y0 + 0.1, LINER_TOP, CAP_V - 0.2)
    finger = box(LINER_U, SLOT - 0.1, y0 - 3.0, y0 + 0.1, LINER_TOP - 6.0, LINER_TOP + 0.1)
    return bar + block + claw + finger


def liner_on_bed(m):
    """Front face down: every feature is a column standing on the bed."""
    return m.rotate([0, 90, 0]).translate([0, 0, SLOT - 0.1]).rotate([0, 0, 90])


def place_iphone_in_liner(m):
    """Where the iPhone 17 Pro Max really sits once the liner is in: on the floor, against the back rest,
    its port end against the liner's block."""
    p = kit.PHONE_17PM
    return loc(m.rotate([90, 0, 0]).translate([0.05, Y_WALL - 0.3 - LINER_END - 0.05, p["w"] / 2 + 0.05]))


# ---- the pack -------------------------------------------------------------------------------------------------------------
def pack_front(z, inner=False):
    """x of the pack's front wall at height z (outer face, or inner face)."""
    lean = rest_back_x(z, 0.2 + (PACK_WALL if inner else 0.0))
    return min(lean, PACK_XF - (PACK_WALL if inner else 0.0))


def pack_kink(inner=False):
    """Height where the upright foot of the front wall turns into the leaning part."""
    x = PACK_XF - (PACK_WALL if inner else 0.0)
    u = -REST_T - 0.2 - (PACK_WALL if inner else 0.0)
    v = (X0 + u * CL - x) / SL
    return Z0 + u * SL + v * CL


BOARD_Z = CELL1_Z1 + SHELF_T + RAIL_H            # underside of the board
CELL2_Z0, CELL2_Z1 = CELL1_Z1 + SHELF_T, ROOF_Z - 3.0
BOARD_X = pack_front(BOARD_Z + 12.0, True) - 1.0 - 28.0
PACK_SCREWS = [(0.0, -12.0), (0.0, 36.0), (-64.0, -12.0), (-64.0, 36.0)]
BEVEL = 6.0
ROOF_C = (PACK_XB + BEVEL + ROOF_PLATE[0] / 2, PACK_YC)
ROOF_SCREWS = [(ROOF_C[0] + sx * 12.0, ROOF_C[1] + sy * 24.0) for sx in (1, -1) for sy in (1, -1)]
TAIL_PORT = (12.0, 90.0)       # y, z of the cable port in the rear wall


def tail_holes():
    return [(y, z) for y in range(-12, 37, 8) for z in range(74, 107, 8) if math.hypot(y - TAIL_PORT[0], z - TAIL_PORT[1]) > 10.5]


def make_pack():
    xi = PACK_XB + PACK_WALL
    outer = [(PACK_XB, TOP), (PACK_XF, TOP), (PACK_XF, pack_kink()), (pack_front(ROOF_Z), ROOF_Z), (PACK_XB + BEVEL, ROOF_Z), (PACK_XB, ROOF_Z - BEVEL)]
    cell1 = [(xi, CELL1_Z0), (PACK_XF - PACK_WALL, CELL1_Z0), (PACK_XF - PACK_WALL, max(pack_kink(True), CELL1_Z0)),
             (pack_front(CELL1_Z1, True), CELL1_Z1), (xi, CELL1_Z1)]
    cell2 = [(xi, CELL2_Z0), (pack_front(CELL2_Z0, True), CELL2_Z0), (pack_front(ROOF_Z - BEAM_T, True), ROOF_Z - BEAM_T),
             (BEAM_X, ROOF_Z - BEAM_T), (BEAM_X, CELL2_Z1), (xi + BEVEL, CELL2_Z1), (xi, CELL2_Z1 - BEVEL)]
    rails = [[(BOARD_X + s * 24.0 - 1.5, CELL2_Z0 - 0.5), (BOARD_X + s * 24.0 + 1.5, CELL2_Z0 - 0.5),
              (BOARD_X + s * 24.0 + 1.5, BOARD_Z), (BOARD_X + s * 24.0 - 1.5, BOARD_Z)] for s in (1, -1)]
    cs = CrossSection([ccw(outer)]) - CrossSection([ccw(cell1)]) - CrossSection([ccw(cell2)])
    for r in rails:
        cs = cs + CrossSection([ccw(r)])
    body = prism_xz(cs, PACK_Y0, PACK_Y1)
    cuts = []
    for x, y in PACK_SCREWS:                         # countersunk M3 into nuts under the deck
        cuts.append(cyl_z(x, y, TOP - 1, CELL1_Z0 + 1, kit.M3_CLEAR, 16))
        cuts.append(Manifold.cylinder(1.9, 1.7, 3.1, 24).translate([x, y, CELL1_Z0 - 1.8]))
    cuts.append(cyl_z(0, 0, TOP - 1, CELL1_Z0 + 1, 14.0))                                     # centre passage
    cuts += [cyl_z(x, y, TOP - 1, CELL1_Z0 + 1, kit.M3_TAP, 16) for x, y in STOP_SCREWS]
    cuts.append(cyl_z(BOARD_X, PACK_YC, CELL1_Z1 - 1, CELL2_Z0 + 1, 12.0))                    # shelf centre
    cuts.append(cyl_z(ROOF_C[0], ROOF_C[1], CELL2_Z1 - 1, ROOF_Z + 1, 14.0))                  # roof centre
    cuts += [cyl_z(x, y, CELL2_Z1 - 1, ROOF_Z + 1, kit.M3_CLEAR, 16) for x, y in ROOF_SCREWS]
    cuts += [cyl_z(x, y, ROOF_Z - BEAM_T - 1, ROOF_Z + 1, kit.M3_TAP, 16) for x, y in BROW_SCREWS]
    cuts += [cyl_x(y, z, PACK_XB - 1, xi + 1, kit.M3_CLEAR, 12) for y, z in tail_holes()]     # tailgate grid
    cuts.append(cyl_x(TAIL_PORT[0], TAIL_PORT[1], PACK_XB - 1, xi + 1, 14.0))
    return body - union(cuts)


def make_roof_plate():
    """Bottom on z = 0, centred."""
    lx, ly = ROOF_PLATE
    plate = rounded_rect(lx, ly, 2.0).extrude(PLATE_T)
    st, n = kit.studs(5, 8, PLATE_T, keep=lambda x, y: math.hypot(x, y) > 10.0)
    holes = [cyl_z(sx * 12.0, sy * 24.0, -1, PLATE_T + 1, kit.M3_CLEAR, 16) for sx in (1, -1) for sy in (1, -1)]
    return plate + st - union(holes + [cyl_z(0, 0, -1, PLATE_T + 1, 14.0)]), n


# ---- the whole car -----------------------------------------------------------------------------------------------------------
def build():
    d = kit.Design("Team A", "GECKO", "Terrain first: the phone lies on its side between the four wheels, so it cannot fall on its face")
    chassis, (plate, n_deck), cradle, pack = make_chassis(), make_stud_plate(), make_cradle(), make_pack()
    (roof, n_roof), liner = make_roof_plate(), make_liner()
    d.add_print("chassis", chassis, chassis.rotate([180, 0, 0]).translate([0, 0, DECK_TOP]), GRAPHITE)
    d.add_print("stud plate", plate.translate([0, 0, DECK_TOP]), plate, GREEN)
    d.add_print("cradle", cradle, cradle.rotate([-90, 0, 0]).translate([0, 0, Y_WALL + WALL_T]), WHITE)
    d.add_print("pack", pack, pack.rotate([-90, 0, 0]).translate([0, 0, PACK_Y1]), GREEN)
    d.add_print("roof plate", roof.translate([ROOF_C[0], ROOF_C[1], ROOF_Z]), roof, ORANGE)
    d.add_print("latch arm", loc(make_arm(0.0)), arm_on_bed(make_arm(ARM_PRELOAD)), ORANGE)
    # the liner is printed but not drawn on the car: the rig carries the largest phone, which needs no liner
    d.add_print("iphone liner", [], liner_on_bed(liner), ORANGE, count=1)

    for case_x, shaft_x, sy in servo_spots():
        servo, wheel, _ = kit.servo_and_wheel(shaft_x, AXLE_Z, sy, sy * Y_FACE, 1 if case_x > shaft_x else -1)
        d.add_bought("servo", servo, kit.SERVO_G, BLUE, "servo")
        d.add_bought("wheel", wheel, kit.WHEEL_G, BLACK, "wheel")
        d.add_wheel(shaft_x, sy * WHEEL_Y)
    d.add_bought("battery 4xAA", kit.battery_4aa().translate([BAT_X, BAT_Y, CELL1_Z0]), 105, RED, "battery")
    # the battery door: a LEGO 1 x 4 brick pressed on the deck studs beside the pack (drawn from just above the stud tops)
    d.add_bought("LEGO 1x4 brick (battery door)", box(BRICK_X - 15.9, BRICK_X + 15.9, BRICK_Y - 3.9, BRICK_Y + 3.9, TOP + kit.STUD_H + 0.1, TOP + 9.6), 2.0, (0.95, 0.80, 0.10))
    d.add_bought("board", kit.board_pico().rotate([0, 0, 90]).translate([BOARD_X, PACK_YC, BOARD_Z]), 45, PCB, "board")
    d.set_phone(place_phone, sideways=True)

    for name, x, y, _hole, plug in CABLES:
        d.add_cable_hole(name, kit.cable_probe_z(x, y, DECK_UNDER - 6, (CELL1_Z1 - 0.5) if name == "center" else TOP + 6, plug))

    # ---- room for later ----
    pink, violet, cyan = (0.90, 0.30, 0.70), (0.55, 0.40, 0.90), (0.20, 0.70, 0.90)
    stud_top = TOP + kit.STUD_H
    for sy in (1, -1):
        d.add_future("ToF front %s (under the hood, looks out of a rim window)" % ("L" if sy > 0 else "R"),
                     box(DECK_L / 2 - 7.5, DECK_L / 2 - 4.5, sy * 34 - 9, sy * 34 + 9, 24.0, 37.0), cyan, 2)
    d.add_future("ToF rear (under the deck, rim window)", box(-DECK_L / 2 + 4.5, -DECK_L / 2 + 7.5, -9, 9, 24.0, 37.0), cyan, 2)
    d.add_future("ToF cliff (under the hood, looks down)", box(56, 74, -6.5, 6.5, 34.0, 37.0), cyan, 2)
    d.add_future("mmWave 60 GHz (on the hood, plastic cover only)", box(90, 94, -17.5, 17.5, stud_top, stud_top + 30), pink, 8)
    d.add_future("ultrasound HC-SR04 (on the hood)", box(79, 94, -66, -21, stud_top, stud_top + 20), pink, 9)
    roof_top = ROOF_Z + PLATE_T + kit.STUD_H
    d.add_future("lidar LD19 (on the roof)", box(ROOF_C[0] - 19.5, ROOF_C[0] + 19.5, ROOF_C[1] - 19.5, ROOF_C[1] + 19.5, roof_top, roof_top + 34), violet, 47)
    d.add_future("Raspberry Pi 5 (on the tailgate)", box(PACK_XB - 17, PACK_XB, PACK_YC - 42.5, PACK_YC + 42.5, 58, 114), pink, 50)
    d.add_future("SSD (in the pack, over the board)", box(-70, -45, PACK_YC - 30, PACK_YC + 30, 96, 106), violet, 30)
    d.add_future("power bank 150 x 70 x 16 (replaces the AA holder, crosswise)", box(PACK_XB + PACK_WALL + 0.2, PACK_XB + PACK_WALL + 70.2, -75, 75, CELL1_Z0, CELL1_Z0 + 16), violet, 200)

    d.notes = dict(lean_deg=LEAN, phone="on its long side, port end left, camera end right", studs_on_deck=n_deck, studs_on_roof=n_roof,
                   phone_lower_back_edge_mm=[X0, Z0], roof_height_mm=round(ROOF_Z, 1),
                   liner="the iphone liner is printed but left off the car in the rig (see NOTES.md and check_extras.py)")
    return d
