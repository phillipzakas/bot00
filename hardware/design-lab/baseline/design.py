"""The current v3 car (hardware/print/wheels), measured on the lab rig against the new brief.
It is the starting point, not a competitor: its cradle was drawn for a 13 mm phone, so the largest phone does not fit."""
import math
import os
import sys

import kit
from kit import box

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "print", "wheels"))
import gen_wheel_base as g

GREEN, YELLOW, ORANGE, TEAL, WHITE = (0.22, 0.62, 0.50), (0.98, 0.84, 0.25), (0.96, 0.66, 0.20), (0.35, 0.78, 0.74), (0.93, 0.93, 0.90)
BLUE, BLACK, RED, PCB = (0.30, 0.42, 0.85), (0.22, 0.22, 0.24), (0.85, 0.30, 0.25), (0.10, 0.42, 0.22)


def build():
    d = kit.Design("Baseline", "v3 as it is today", "The current car, before the new phone and cable requirements")
    base, cradle, shelf, plate = g.make_base(), g.make_cradle(), g.make_shelf(), g.make_stud_plate()
    p20, p30 = g.make_post(20.0), g.make_post(30.0)
    top = g.DECK_TOP + g.PLATE_T
    on_studs = top + g.STUD_H
    z1 = on_studs + 20.0
    s1 = z1 + g.SHELF_T + g.STUD_H
    z2 = s1 + 30.0
    d.add_print("wheel base", base, base.rotate([180, 0, 0]).translate([0, 0, g.DECK_TOP]), GREEN)
    d.add_print("stud plate", plate.translate([0, 0, g.DECK_TOP]), plate, YELLOW)
    d.add_print("phone cradle", cradle.translate([g.CRADLE_X, 0, top]), cradle.rotate([-90, 0, 0]).translate([0, 0, g.CR_W / 2]), ORANGE)
    d.add_print("shelf", [shelf.translate([g.STACK_X, 0, z1]), shelf.translate([g.STACK_X, 0, z2])], shelf, TEAL)
    d.add_print("post 20", [p20.translate([g.STACK_X + sx * 40, sy * 32, on_studs]) for sx in (1, -1) for sy in (1, -1)], p20, WHITE)
    d.add_print("post 30", [p30.translate([g.STACK_X + sx * 40, sy * 24, s1]) for sx in (1, -1) for sy in (1, -1)], p30, WHITE)
    for case_x, shaft_x, sy in g.servo_centres():
        case_dir = 1 if case_x > shaft_x else -1
        servo, wheel, _ = kit.servo_and_wheel(shaft_x, g.AXLE_Z, sy, sy * g.DECK_W / 2, case_dir)
        d.add_bought("servo", servo, kit.SERVO_G, BLUE, "servo")
        d.add_bought("wheel", wheel, kit.WHEEL_G, BLACK, "wheel")
        d.add_wheel(shaft_x, sy * (g.DECK_W / 2 + 14.0 + kit.WHEEL_W / 2))
    d.add_bought("battery 4xAA", kit.battery_4aa().translate([g.STACK_X, 0, on_studs]), 105, RED, "battery")
    d.add_bought("board", kit.board_pico().translate([g.STACK_X, 0, s1 + 3]), 45, PCB, "board")
    lean = g.CR_LEAN
    d.set_phone(lambda m: m.rotate([0, -lean, 0]).translate([g.CRADLE_X - 5.0, 0, top + g.CR_FLOOR_Z + 0.1]))
    return d
