"""Team C, phase 1: MAGPIE. The learning machine first.

A wide face lying on its long side between the wheels, a brain rack on its back, a yellow crest that
folds over the rear cameras. Robot axes: +x forward, +y left, +z up, floor z = 0.

The cradle is drawn in its own "lean" axes (u = out of the screen, y = left, v = up along the back rest)
and then leaned back by LEAN degrees about the corner where the back rest meets the phone floor.
"""
import math

import kit
from kit import box, cyl_x, cyl_y, cyl_z, extrude_xz, rounded_rect, slab, union
from manifold3d import CrossSection

# ---- colours -------------------------------------------------------------------------------------
INK, WHITE, TEAL, BLUE, YELLOW = (0.10, 0.13, 0.22), (0.95, 0.95, 0.92), (0.05, 0.58, 0.62), (0.13, 0.25, 0.55), (0.99, 0.76, 0.10)
SERVO_BLUE, BLACK, RED, PCB, PINK = (0.30, 0.42, 0.85), (0.20, 0.20, 0.22), (0.85, 0.30, 0.25), (0.10, 0.42, 0.22), (0.85, 0.25, 0.75)

# ---- chassis -------------------------------------------------------------------------------------
DECK_L, DECK_W, DECK_T, CORNER_R = 200.0, 128.0, 3.0, 10.0      # 25 x 16 studs
AXLE_X = 72.0                                                   # wheelbase 144
AXLE_Z = kit.WHEEL_D / 2
DECK_UNDER = AXLE_Z + kit.SERVO_W / 2 + 0.75                    # 37: the belly
DECK_TOP = DECK_UNDER + DECK_T                                  # 40
PLATE_T = 2.0
TOP = DECK_TOP + PLATE_T                                        # 42: everything above stands on this
RIM_T, RIM_H = 4.0, 5.0
LEG_T, LEG_W, GUS_T, GUS_D = 5.0, 8.1, 3.5, 10.0
LEG_BOTTOM = AXLE_Z - kit.SERVO_W / 2 + 0.25
FASCIA_Z = 22.0                                                 # plain panels under each end of the deck
WHEEL_Y = DECK_W / 2 + 14.0 + kit.WHEEL_W / 2                   # 82: middle of the tread

# cable passages (x, y, diameter): one beside each servo, the centre, each end
CABLES = dict(wheel_fl=(64, 44, 10), wheel_fr=(64, -44, 10), wheel_rl=(-48, 44, 10), wheel_rr=(-48, -44, 10),
              center=(0, 0, 13), front=(88, 0, 13), rear=(-89, 0, 13))

# ---- phone cradle (lean axes) --------------------------------------------------------------------
LEAN = 20.0
XC, ZC = 22.0, 50.0             # where the corner between back rest and phone floor sits on the robot
PH_L, PH_W, PH_T = 170.0, 84.0, 21.0
END_GAP = 0.4
END_T = 3.0
HALF = PH_L / 2 + END_GAP + END_T          # 88.4: half the cradle's width. 176.8 in all, for a 170 phone
FLOOR_U = 31.5                  # the floor reaches this far out from the back rest
FENCE_V = 3.5                   # low fence behind the whole bottom edge (below any camera bump)
REST_V, REST_HALF = 58.0, 27.0  # centre back rest (the bump of the largest phone starts at y = 28.3)
RIB_V = 36.0                    # second back rest behind the port end
LIP_U0, LIP_U1, LIP_V, LIP_HALF = PH_T + 0.5, 24.0, 6.0, 22.0
ENDWALL_V = 14.0
THUMB_R = 3.6
THUMB_TRAVEL = 18.0             # with no phone the thumbs rest this much nearer the back rest than with the largest phone
DOOR_U0, DOOR_U1 = -17.2, -14.8
PIVOT_Y, PIVOT_V = 23.75, 49.5

# ---- brain rack ----------------------------------------------------------------------------------
RK_X0, RK_X1 = -100.0, -16.0
RK_IN = 32.0                    # half the inside width (AA holder is 62 wide)
RK_WALL = 2.4
RK_OUT = RK_IN + RK_WALL
RK_FLOOR = 2.0
TRAY_Z = 64.0                   # top of the ledges the tray slides on
ROOF_Z = 87.0
ROOF_T = 2.0
ROOF_HALF = 40.4
PIL = 6.0                       # the four outside pilasters the roof screws into


def lean(m):
    return m.rotate([0, -LEAN, 0]).translate([XC, 0, ZC])


def loc(u, v):
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    return (XC + u * c - v * s, ZC + u * s + v * c)


def phone_place(m):
    """Phone on its long side: camera end to the robot's left (+y), port end to the right, bottom long edge on the floor."""
    return lean(m.rotate([-90, 0, 0]).translate([0, -PH_L / 2, PH_W / 2]))


def yz_extrude(polys, x0, x1):
    """A cross-section given as (y, z) outlines pushed along x."""
    cs = CrossSection([polys[0]])
    for p in polys[1:]:
        cs = cs + CrossSection([p])
    return cs.extrude(x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def near_cable(x, y, extra):
    return any(math.hypot(x - cx, y - cy) < cd / 2 + extra for cx, cy, cd in CABLES.values())


def grid_points():
    """M3 holes on the corners between four studs."""
    out = []
    for i in range(-12, 12):
        for j in range(-7, 8):
            x, y = 4.0 + 8.0 * i, 8.0 * j
            if abs(y) >= 56 and 40 < abs(x) < 92:          # over the servo brackets
                continue
            if near_cable(x, y, 3.6):
                continue
            out.append((x, y))
    return out


def cable_cuts(z0, z1):
    return [cyl_z(x, y, z0, z1, dd, 32) for x, y, dd in CABLES.values()]


def servo_spots():
    out = []
    for sx in (1, -1):
        for sy in (1, -1):
            out.append((sx * AXLE_X, sx * (AXLE_X - kit.SERVO_SHAFT_OFF), sy, -sx))     # shaft x, case x, side, case_dir
    return out


def make_chassis():
    outline = rounded_rect(DECK_L, DECK_W, CORNER_R)
    deck = outline.extrude(DECK_T).translate([0, 0, DECK_UNDER])
    rim = (outline.extrude(RIM_H) - rounded_rect(DECK_L - 2 * RIM_T, DECK_W - 2 * RIM_T, CORNER_R - RIM_T).extrude(RIM_H + 2).translate([0, 0, -1])).translate([0, 0, DECK_UNDER - RIM_H])
    adds, cuts = [deck, rim], []
    for sx in (1, -1):                                       # plain fascia under each end (hides the belly)
        xa, xb = sorted((sx * (DECK_L / 2 - 2.4), sx * DECK_L / 2))
        adds.append(box(xa, xb, -44, 44, FASCIA_Z, DECK_UNDER + 0.5))
    half = kit.SERVO_GAP / 2 + LEG_W
    for _shaft, case_x, sy, _d in servo_spots():
        ya, yb = sorted((sy * (DECK_W / 2 - LEG_T), sy * DECK_W / 2))
        adds.append(box(case_x - half, case_x + half, ya, yb, LEG_BOTTOM, DECK_UNDER + 0.5))
        y_in = sy * (DECK_W / 2 - LEG_T)
        for side in (1, -1):
            xa, xb = sorted((case_x + side * (half - GUS_T), case_x + side * half))
            pts = []
            for x in (xa, xb):
                pts += [(x, y_in + sy * 0.5, LEG_BOTTOM), (x, y_in + sy * 0.5, DECK_UNDER + 0.5),
                        (x, y_in - sy * GUS_D, DECK_UNDER + 0.5), (x, y_in - sy * GUS_D, DECK_UNDER - 1.0)]
            adds.append(kit.hull(pts))
        cuts.append(box(case_x - kit.SERVO_GAP / 2, case_x + kit.SERVO_GAP / 2, ya - 1, yb + 1, LEG_BOTTOM - 1, DECK_UNDER))
        for dx in (-kit.SERVO_SCREW_PITCH / 2, kit.SERVO_SCREW_PITCH / 2):
            cuts.append(cyl_y(case_x + dx, AXLE_Z, ya - 1, yb + 1, kit.PILOT_D, 12))
    cuts += [cyl_z(x, y, DECK_UNDER - 1, DECK_TOP + 1, kit.M3_CLEAR, 12) for x, y in grid_points()]
    cuts += cable_cuts(DECK_UNDER - 1, DECK_TOP + 1)
    body = union(adds) ^ outline.extrude(DECK_TOP + 2).translate([0, 0, -1])
    return body - union(cuts)


def stud_here(x, y):
    porch = x >= 64
    shoulder = abs(y) >= 44 and x <= 8
    return (porch or shoulder) and not near_cable(x, y, kit.STUD_D / 2 + 0.3)


def make_stud_plate():
    """Bottom at z = 0. Studs on the porch (in front of the face) and the two shoulders beside the rack."""
    plate = rounded_rect(DECK_L, DECK_W, CORNER_R).extrude(PLATE_T)
    st, n = kit.studs(25, 16, PLATE_T, keep=stud_here)
    cuts = [cyl_z(x, y, -1, PLATE_T + 1, kit.M3_CLEAR, 12) for x, y in grid_points()] + cable_cuts(-1, PLATE_T + 1)
    return plate + st - union(cuts), n


def make_cradle():
    """In robot axes. One piece: wedge body, phone floor, fence, back rests, fixed lip, end walls, two buttresses."""
    D = loc(FLOOR_U, 0)
    A = loc(-4, FENCE_V)
    toe_x = D[0] + (D[1] - TOP) * math.tan(math.radians(LEAN))      # the front face is square to the phone floor
    wedge = extrude_xz([[(A[0], TOP), (toe_x, TOP), D, loc(0, 0), loc(0, FENCE_V), A]], -HALF, HALF)
    rest = lambda top: [loc(-4, -1), loc(0, -1), loc(0, top), loc(-4, top)]
    parts = [wedge,
             extrude_xz([rest(REST_V)], -REST_HALF, REST_HALF),
             extrude_xz([rest(RIB_V)], -PH_L / 2 + 1, -58),
             lean(box(LIP_U0, LIP_U1, -LIP_HALF, LIP_HALF, -0.5, LIP_V)),
             lean(box(LIP_U1 - 0.5, FLOOR_U, -LIP_HALF, LIP_HALF, -0.5, 0.5)),      # pad the spring bar sits on
             box(-8, A[0] + 1, -REST_HALF, REST_HALF, TOP, TOP + 3)]
    wall = [loc(-4, -1), loc(FLOOR_U, -1), loc(FLOOR_U, ENDWALL_V), loc(-4, ENDWALL_V)]
    for s in (1, -1):
        ya, yb = sorted((s * (PH_L / 2 + END_GAP), s * HALF))
        parts.append(extrude_xz([wall], ya, yb))
        ya, yb = sorted((s * 20.5, s * REST_HALF))            # buttress behind the rest; the left one carries the crest pivot
        parts.append(extrude_xz([[(-8, TOP), (A[0] + 1, TOP), loc(-4, 0), loc(-4, REST_V), loc(DOOR_U1, 55), loc(DOOR_U1, 21)]], ya, yb))
    body = union(parts)
    c = D[1] - 3.0 - D[0]                                     # 45 degree relief over each front tyre, 3 mm of floor left at the edge
    relief = [[(TOP - 1 - c, TOP - 1), (D[0] + 10, TOP - 1), (D[0] + 10, D[0] + 10 + c)]]
    tent = [[(24.6, TOP - 1), (49.4, TOP - 1), (37.0, TOP + 11.4)]]          # hollows with 45 degree roofs, open to the bed
    cuts = [extrude_xz(relief, 66, HALF + 2), extrude_xz(relief, -HALF - 2, -66),
            cyl_z(0, 0, TOP - 1, TOP + 5, 13, 32),            # the centre cable passage comes up through the base
            lean(cyl_x(PIVOT_Y, PIVOT_V, DOOR_U1 - 1, -5.0, kit.M3_TAP, 12))]
    cuts += [extrude_xz(tent, ya, yb) for ya, yb in ((6, 34), (-34, -6), (46, 64), (-64, -46))]
    for y in (-12, 12):                                       # the spring bar screws down into the wedge
        cuts.append(lean(cyl_z(27.75, y, -12, 1, kit.M3_TAP, 12)))
    for x, y in ((44, -40), (44, 0), (44, 40), (-4, -24), (-4, 24)):     # five M3 up from under the deck
        cuts.append(cyl_z(x, y, TOP - 1, TOP + 9, kit.M3_TAP, 12))
    return body - union(cuts), dict(tyre_gap=(AXLE_X - AXLE_Z + c) / math.sqrt(2) - AXLE_Z)


def make_thumbs(free):
    """The spring lip, in lean axes. A bar screwed in front of the fixed lip, with a leaf spring to each side
    ending in a round thumb with a sloped horn on top (the phone's bottom edge pushes the horns apart).
    free=False: as it sits flexed open by the largest phone (leaves straight).
    free=True: as it prints and as it rests with no phone (thumbs THUMB_TRAVEL nearer the back rest)."""
    z0, z1 = 0.5, 5.5
    bar = box(LIP_U1, FLOOR_U, -LIP_HALF, LIP_HALF, z0, z1) - union([cyl_z(27.75, y, -1, 7, kit.M3_CLEAR, 12) for y in (-12, 12)])
    root_u, root_y, tip_y = 25.8, LIP_HALF, 80.5
    uc = PH_T + THUMB_R
    horn = (cyl_z(uc, tip_y, z1 - 0.1, z1, 2 * THUMB_R, 40) + cyl_z(uc + 7.2, tip_y, z1 + 8.9, z1 + 9.0, 3.6, 40)).hull()
    arm = box(24.6, 27.0, root_y - 1.0, tip_y, z0, z1) + cyl_z(uc, tip_y, z0, z1, 2 * THUMB_R, 40) + horn
    ang = math.degrees(math.asin(THUMB_TRAVEL / (tip_y - root_y))) if free else 0.0
    left = arm.translate([-root_u, -root_y, 0]).rotate([0, 0, ang]).translate([root_u, root_y, 0])
    right = left.mirror([0, 1, 0])
    return bar + left + right


def make_door():
    """The crest: a flat door on one M3 pivot. Drawn flat (y, v) with the pivot at the origin, parked position."""
    plate = rounded_rect(54, 64, 8).translate([-37, 6])
    ear = CrossSection.circle(6.5, 32) + CrossSection.square([12, 13], True).translate([-6, 0])
    return (plate + ear - CrossSection.circle(kit.M3_CLEAR / 2, 16)).extrude(DOOR_U1 - DOOR_U0)


def make_rack():
    def side(s):
        polys = [
            [(RK_IN, TOP), (RK_OUT, TOP), (RK_OUT, ROOF_Z), (RK_IN, ROOF_Z)],                       # wall
            [(18, TOP), (RK_OUT, TOP), (RK_OUT, TOP + RK_FLOOR), (18, TOP + RK_FLOOR)],            # floor rail
            [(RK_IN, TRAY_Z - 4.5), (RK_IN - 2.5, TRAY_Z - 2), (RK_IN - 2.5, TRAY_Z), (RK_IN, TRAY_Z)][::-1],   # ledge
            [(RK_IN, TRAY_Z + 2.4), (RK_IN - 1.4, TRAY_Z + 3.8), (RK_IN, TRAY_Z + 5.2)][::-1],     # bead that keeps the tray down
        ]
        polys = [[(y + (0.2 if i >= 2 and y == RK_IN else 0.0), z) for y, z in p] for i, p in enumerate(polys)]
        m = yz_extrude(polys, RK_X0, RK_X1)
        return m if s > 0 else m.mirror([0, 1, 0])
    parts = [side(1), side(-1), box(RK_X1 - 6, RK_X1, -RK_IN - 0.2, RK_IN + 0.2, TOP, TOP + 8)]      # front lip: stops the battery
    cuts = []
    for s in (1, -1):
        ya, yb = sorted((s * (RK_OUT - 0.2), s * (RK_OUT + PIL)))
        for xa in (RK_X0, RK_X1 - 7):
            parts.append(box(xa, xa + 7, ya, yb, TOP, ROOF_Z))
            cuts.append(cyl_z(xa + 3.5, s * (RK_OUT + PIL / 2), ROOF_Z - 12, ROOF_Z + 1, kit.M3_TAP, 12))
        ya, yb = sorted((s * (RK_IN - 2.7), s * (RK_IN + 0.2)))
        parts.append(box(RK_X1 - 1.5, RK_X1, ya, yb, TRAY_Z - 0.2, TRAY_Z + 2.3))        # front stop for the tray
        cuts.append(cyl_z(-92, s * 24, TOP - 1, TOP + RK_FLOOR + 1, kit.M3_CLEAR, 12))          # rear: screw and nut
        cuts.append(cyl_z(-20, s * 16, TOP - 1, TOP + 7, kit.M3_TAP, 12))                         # front: M3 up from under the deck
        for x in (-72, -52, -32):                                                         # diamond vents by the board
            cuts.append(extrude_xz([[(x - 6, 77), (x, 71), (x + 6, 77), (x, 83)]], *sorted((s * (RK_IN - 1), s * (RK_OUT + 1)))))
    cuts.append(cyl_y(-88, TRAY_Z + 6.7, RK_IN - 1, RK_OUT + 1, kit.M3_CLEAR, 12))       # gate screw behind the tray's handle
    cuts.append(cyl_y(-84, TOP + 10, RK_IN - 1, RK_OUT + 1, kit.M3_CLEAR, 12))            # gate screw behind the battery holder
    return union(parts) - union(cuts)


def make_tray():
    """Board tray, bottom at z = 0. Slides in from the back, stopped by the front stops, locked by the gate screw."""
    x0, x1, w = -85.0, RK_X1 - 1.5, RK_IN - 0.3
    plate = box(x0, x1, -w, w, 0, 2) + box(x0, x0 + 2, -29, 29, 0, 8)
    posts = union([cyl_z(-50 + sx * 29.5, sy * 25, 1, 5, 6, 20) for sx in (1, -1) for sy in (1, -1)])
    return plate + posts - box(-64, -36, -14, 14, -1, 3)


def roof_stud(x, y):
    if abs(y) > 34 and (x < -92 or x > -24):
        return False
    return math.hypot(x + 58, y) > 9.2


def make_roof():
    plate = slab(RK_X1 - RK_X0, 2 * ROOF_HALF, 3, 0, ROOF_T, cx=(RK_X0 + RK_X1) / 2)
    st, n = kit.studs(10, 10, ROOF_T, cx=-58, keep=roof_stud)
    cuts = [cyl_z(-58, 0, -1, ROOF_T + 1, 13, 32)]
    for s in (1, -1):
        for xa in (RK_X0, RK_X1 - 7):
            cuts.append(cyl_z(xa + 3.5, s * (RK_OUT + PIL / 2), -1, ROOF_T + 1, kit.M3_CLEAR, 12))
    for i in range(-4, 5):
        for j in range(-4, 5):
            if math.hypot(8 * i, 8 * j) > 9:
                cuts.append(cyl_z(-58 + 8 * i, 8 * j, -1, ROOF_T + 1, kit.M3_CLEAR, 12))
    return plate + st - union(cuts), n


def build():
    d = kit.Design("Team C", "Magpie", "A wide-eyed collector: face between the wheels, brain rack on its back, a crest that folds over its camera")
    chassis = make_chassis()
    plate, n_deck = make_stud_plate()
    cradle, info = make_cradle()
    rack, tray = make_rack(), make_tray()
    roof, n_roof = make_roof()
    door = make_door()
    to_lean_plane = [[0, 0, 1, DOOR_U0], [1, 0, 0, PIVOT_Y], [0, 1, 0, PIVOT_V]]          # flat (y, v, thickness) -> lean axes

    d.add_print("chassis", chassis, chassis.rotate([180, 0, 0]).translate([0, 0, DECK_TOP]), INK)
    d.add_print("stud deck", plate.translate([0, 0, DECK_TOP]), plate, WHITE)
    d.add_print("face cradle", cradle, cradle.translate([0, 0, -TOP]), TEAL)
    d.add_print("spring thumbs", lean(make_thumbs(False)), make_thumbs(True).translate([0, 0, -0.5]), YELLOW)
    d.add_print("crest door", lean(door.transform(to_lean_plane)), door, YELLOW)
    d.add_print("brain rack", rack, rack.translate([0, 0, -TOP]), BLUE)
    d.add_print("board tray", tray.translate([0, 0, TRAY_Z]), tray, YELLOW)
    d.add_print("rack roof", roof.translate([0, 0, ROOF_Z]), roof, WHITE)

    for shaft_x, _case_x, sy, case_dir in servo_spots():
        servo, wheel, _ = kit.servo_and_wheel(shaft_x, AXLE_Z, sy, sy * DECK_W / 2, case_dir)
        d.add_bought("servo", servo, kit.SERVO_G, SERVO_BLUE, "servo")
        d.add_bought("wheel", wheel, kit.WHEEL_G, BLACK, "wheel")
        d.add_wheel(shaft_x, sy * WHEEL_Y)
    d.add_bought("battery 4xAA", kit.battery_4aa().translate([-51, 0, TOP + RK_FLOOR]), 105, RED, "battery")
    d.add_bought("board", kit.board_pico().translate([-50, 0, TRAY_Z + 5]), 45, PCB, "board")
    d.set_phone(phone_place, sideways=True)

    for name, (x, y, dd) in CABLES.items():
        d.add_cable_hole(name, kit.cable_probe_z(x, y, DECK_UNDER - 2, TOP + 3.5, dd - 0.4))

    # ---- room for later ----
    tof = box(-1.5, 1.5, -6.5, 6.5, 0, 18)
    for k, (x, y, a) in enumerate(((92, 56, 45), (92, -56, -45), (-92, 56, 135), (-92, -56, -135))):
        d.add_future("ToF corner %d" % (k + 1), tof.rotate([0, 0, a]).translate([x, y, TOP + kit.STUD_H + 0.3]), grams=2)
    for s in (1, -1):
        d.add_future("ToF cliff", box(78, 96, s * 30 - 6.5, s * 30 + 6.5, DECK_UNDER - 3.3, DECK_UNDER - 0.3), grams=2)
    d.add_future("mmWave radar", box(0, 4, -17.5, 17.5, 0, 30).rotate([0, -LEAN, 0]).translate([68, 0, TOP + kit.STUD_H + 0.3]), grams=5)
    d.add_future("ultrasound (rear)", box(RK_X0, RK_X0 + 15, -22.5, 22.5, TRAY_Z + 2.5, TRAY_Z + 22.5), grams=9)
    rz = ROOF_Z + ROOF_T + kit.STUD_H + 0.3
    d.add_future("SSD (NVMe base)", box(-86, -30, -42.5, 42.5, rz, rz + 7), grams=20)
    d.add_future("Raspberry Pi 5", box(-86, -30, -42.5, 42.5, rz + 7.3, rz + 24.3), grams=50)
    d.add_future("lidar LD19", box(-77.5, -38.5, -19.5, 19.5, rz + 27, rz + 61), grams=47)
    d.add_future("power bank", box(-75, 75, -35, 35, 20.5, 36.5), grams=200)

    d.notes = dict(studs_on_deck=n_deck, studs_on_roof=n_roof, cradle_width_mm=round(2 * HALF, 1), lean_deg=LEAN,
                   tyre_to_cradle_gap_mm=round(info["tyre_gap"], 1),
                   rig_labels_for_a_sideways_phone="left = down into the floor, right = up (the way out), down = toward the port end wall, up_and_out = toward the camera end wall")
    return d
