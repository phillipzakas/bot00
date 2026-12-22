"""Team A's own checks, for things the shared rig cannot see. Run from the lab folder:

    python phase1/team_a/check_extras.py

1. The iPhone 17 Pro Max with the liner in: does it fit, and how far can it move (same method as the rig).
2. Balance with the iPhone on board, and with every "room for later" item on board.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import kit
import design as g


def play(place, spec, solids):
    ph = kit.phone_solid(spec)
    hit = kit._overlap(place(ph), solids)
    out = {}
    for name, vec in (("toward_screen", (1, 0, 0)), ("toward_back", (-1, 0, 0)), ("up_the_rest", (0, 1, 0)), ("into_the_floor", (0, -1, 0)),
                      ("toward_port_end", (0, 0, -1)), ("toward_camera_end", (0, 0, 1))):
        free = "not stopped within 40 mm"
        for s in np.arange(0.5, 40.01, 0.5):
            if kit._overlap(place(ph.translate([vec[0] * s, vec[1] * s, vec[2] * s])), solids) > hit + 2.0:
                free = round(float(s) - 0.5, 1)
                break
        out[name] = free
    return hit, out


def balance(items, wheels):
    mass = sum(m for _, m, _ in items)
    cg = sum(m * c for _, m, c in items) / mass
    xf, xr, half = max(w["x"] for w in wheels), min(w["x"] for w in wheels), min(abs(w["y"]) for w in wheels)
    deg = lambda a: round(math.degrees(math.atan2(a, cg[2])), 1)
    sl = math.radians(25)
    return dict(mass_g=round(mass), balance_point_mm=[round(float(v), 1) for v in cg], tips_forward_deg=deg(xf - cg[0]), tips_backward_deg=deg(cg[0] - xr),
                tips_sideways_deg=deg(half - abs(cg[1])), brake_g_nose_down_25deg=round(float(math.cos(sl) * (xf - cg[0]) / cg[2] - math.sin(sl)), 2),
                accel_g_nose_up_25deg=round(float(math.cos(sl) * (cg[0] - xr) / cg[2] - math.sin(sl)), 2))


def main():
    d = g.build()
    printed = kit.union([s for p in d.printed for s in p["placed"]])
    liner = g.loc(g.make_liner())
    print("liner against the car's printed parts, overlap mm3:", round(kit._overlap(liner, printed), 2))
    hit, pl = play(g.place_iphone_in_liner, kit.PHONE_17PM, printed + liner)
    print("iPhone 17 Pro Max with the liner: overlap %.1f mm3, play before stopped (0.5 mm steps): %s" % (hit, pl))
    hit, pl = play(g.place_iphone_in_liner, kit.PHONE_17PM, printed)
    print("iPhone 17 Pro Max in the same place WITHOUT the liner: overlap %.1f mm3, play: %s" % (hit, pl))

    base = [(p["name"], s.volume() / 1000.0 * kit.PETG * kit.FILL, kit._centroid(s)) for p in d.printed for s in p["placed"]]
    base += [(b["name"], b["grams"], kit._centroid(b["solid"])) for b in d.bought]
    big = ("phone", kit.PHONE_MAX["grams"], kit._centroid(d.phone_place(kit.phone_solid(kit.PHONE_MAX))))
    iph = ("phone", kit.PHONE_17PM["grams"], kit._centroid(g.place_iphone_in_liner(kit.phone_solid(kit.PHONE_17PM))))
    lin = ("liner", liner.volume() / 1000.0 * kit.PETG * kit.FILL, kit._centroid(liner))
    print("largest phone (as the rig):       ", balance(base + [big], d.wheels))
    print("iPhone 17 Pro Max + liner:        ", balance(base + [iph, lin], d.wheels))
    fut = [(f["name"], f["grams"], kit._centroid(f["solid"])) for f in d.future]
    no_aa = [i for i in base if not i[0].startswith("battery")]
    print("everything for later, largest phone (power bank instead of the AA holder; grams are the brief's or typical):")
    print("                                  ", balance(no_aa + fut + [big], d.wheels))
    print("everything for later, iPhone:     ", balance(no_aa + fut + [iph, lin], d.wheels))


if __name__ == "__main__":
    main()
