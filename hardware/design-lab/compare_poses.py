#!/usr/bin/env python3
"""Robots side by side at one scale, four poses each: python compare_poses.py OUT.png folder "caption" folder "caption" ..."""
import sys

import numpy as np
from PIL import Image, ImageDraw
import sketch

W, H = 660, 520
ROWS = [("Awake, 76 degrees", lambda j: j.get("up") == 76), ("Looking down, 120 degrees", lambda j: j.get("up") == 120),
        ("Completely flat, hiding", lambda j: j.get("up", 0) == 0 and j.get("phone", 1) > 0.5), ("Phone in your hand", lambda j: j.get("phone", 1) < 0.5)]


def main(out, args):
    pairs = list(zip(args[::2], args[1::2]))
    scenes = []
    for folder, _ in pairs:
        for m in [m for m, v in sys.modules.items() if "round" in str(getattr(v, "__file__", "")) and v is not sys.modules["__main__"]]:
            del sys.modules[m]                     # each robot gets its own copy of a shared common.py
        c = sketch.load(folder)
        row = []
        for _, want in ROWS:
            j = next(j for _, j in c.SHOTS if want(j))
            row.append(sketch.shot(c, {a: b for a, b in j.items() if a not in sketch.WHOLE and a not in ("thing", "coin")}, scenery=False))
        scenes.append((c.NAME, row))
    b = [sketch.bounds(s) for _, row in scenes for s in row]
    box = (np.min([q[0] for q in b], axis=0), np.max([q[1] for q in b], axis=0))
    img = Image.new("RGB", (len(pairs) * (W + 10) - 10, 110 + 4 * (H + 10)), "white")
    dr = ImageDraw.Draw(img)
    for k, ((name, row), (_, cap)) in enumerate(zip(scenes, pairs)):
        dr.text((k * (W + 10) + 16, 12), name, fill=(20, 20, 20), font=sketch.font(42))
        dr.text((k * (W + 10) + 18, 66), cap, fill=(90, 90, 90), font=sketch.font(24))
        for r, s in enumerate(row):
            q = sketch.render(s, -34, 17, W, H, box_=box, margin=1.0)
            ImageDraw.Draw(q).text((14, 10), ROWS[r][0], fill=(60, 60, 60), font=sketch.font(22))
            img.paste(q, (k * (W + 10), 110 + r * (H + 10)))
    img.save(out)


main(sys.argv[1], sys.argv[2:])
