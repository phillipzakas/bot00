"""Draws covers.png: what covers the Slab, from above and behind, and the covers lifted off. Run: python cover_pictures.py"""
import gear_pictures as p, gen_gears as t

p.PARTS = (t.old(), t.new())
LIFT = {"hood": (-20, 0, 52), "tail": (-62, 0, 0), "nose": (52, 0, 24), "middle": (6, 0, 70), "panel L": (0, 70, 0), "panel R": (0, -70, 0)}


def apart():
    A, (F, L) = p.PARTS; E = {**A, **F}
    return [(m.translate(list(LIFT.get(n, (0, 0, 0)))), p.R(n) if n != "tray" else p.sketch.rgb("#55585c"), False) for n, m in E.items()]


if __name__ == "__main__":
    p.sheet("covers.png", [(p.scene(0, False), 40, 38, "Asleep: the phone is the top", {}), (p.scene(76), 142, 30, "Awake, from behind", {}),
                           (p.scene(76, False, ("phone", "cradle", "arm", "gear")), 40, 50, "Without the phone: the middle panel", {}), (apart(), 140, 32, "The covers, lifted off", {}),
                           (p.scene(76), 38, 48, "Awake, from the front and above", {}), (p.scene(0, False), 142, 30, "Asleep, from behind", {})], w=900, h=640, cols=2, size=28)
