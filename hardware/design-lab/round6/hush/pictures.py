"""clip.gif with a palette that keeps the small red point (sketch.py's 96 colours drop it).
Run after sketch.py, from the design-lab folder:  python round6/hush/pictures.py compact"""
import os
import sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sketch

plain = Image.Image.quantize
REDS = [255, 40, 20, 235, 50, 35, 200, 70, 55, 160, 80, 70, 60, 14, 12, 120, 30, 25]


def keep_red(im, colors=256, **k):
    pal = plain(im, 90).getpalette()[:270] + REDS
    p = Image.new("P", (1, 1))
    p.putpalette(pal + pal[:3] * (256 - len(pal) // 3))
    return plain(im, palette=p, dither=0)


Image.Image.quantize = keep_red
for name in sys.argv[1:]:
    folder = os.path.join(HERE, name)
    sketch.clip(sketch.load(folder), folder)
