# Round 6: smaller, and slimmer

The owner, looking at Hush, Tacet and Dusk: "how compact could tacet and hush become? what would the designs look like if the phone was mounted perpendicular to the skinny part of the bot body, with wheels moved back to their old positions?"

`../round5/BRIEF.md` still holds, film direction included. Each of the two designs is redrawn three times. Same character, same materials and colours; find the best form for each arrangement, do not just stretch the old one.

1. **compact:** wide side to the front as now, as small as it can honestly be. Every bought part inside with 1.5 mm to spare and a place for wires. State what stops it getting smaller.
2. **long:** a slim body, narrow end to the front, wheels along its two long sides as in the earlier rounds. **The phone lies lengthwise on it and stands up tall (portrait).** Flat, it is one slim bar.
3. **cross:** the same slim body and wheels. **The phone lies crossways over it**, sticking out left and right, and stands up wide (landscape).

In all three the phone goes from completely flat to 120 degrees forward, on a hinge, with a servo, small gear and sector gear. No camera on the body. Under 125 mm flat, 4 N at the door, about 1 m/s, no tipping at 120.

## First sums (body 560 g, phone and tray 268 g)

| | Lifting force, flat | Tips forward at 76 / 120 | Tips sideways, phone up | Height up |
|---|---|---|---|---|
| compact, about 120 deep, hinge 12 mm in from the phone's edge | 0.72 kg cm | 37 / 31 | 60 | |
| long, hinge 24 mm in from the phone's end, near the front | 1.55 | 41 / 33 | 37 | about 190 mm |
| long, hinge right at the phone's end | 2.25 | 34 / 19 | 34 | |
| cross, hinge 24 mm in from the edge | 0.40 | 48 / 45 | 46 | about 110 mm |

So a long phone needs its hinge set in from its end, and a stronger servo or a spring. The end of the phone in front of the hinge swings down through the front of the body: leave that space free, and keep the front motors out of it. Two N20 motors with encoders end to end and their wheels need about 92 mm of width, 82 without encoders; staggered motors, encoders on two only, or a right-angle gearbox may help. Slim bodies turn on the spot with more scrubbing: say how much.

In portrait the phone's front camera is at the top of the tall phone, so it looks from high up; crossways it sits at one end, out past the body. The eyes: `sideways=False` for portrait; keep them level and calm.

## Deliver, in `round6/<design>/compact`, `/long`, `/cross`

`concept.py` (LOOK = "studio", shots: awake at 76, 120 looking down, completely flat, without the phone, one more), concept.png, numbers.json, clip.gif (about 5 seconds: flat, up, 120, flat), hunt.json, hunt.png. One `NOTES.md` per design, under 500 words, comparing its three versions in a table: size flat, height up, volume compared with round 5, weight, tipping, push, speed, servo share, what stops it getting smaller, and which of the three is best and why.
