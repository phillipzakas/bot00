# Hush

**A seamless white hull with a lit room inside, and the phone is its door.**

Nothing is built. Sizes, weight, balance and clearances come from the model, torque from hand sums; friction, light and prices are guesses.

**Removed:** visible gear, tray, phone clips, camera, vents, buttons, second accent; the wheels are almost hidden. Without the phone it looks nearly the same: the black slab stays, lined with black felt.

**Family of numbers (mm): steps of 6.** Hinge 6 deep and 12 in; hull edge 12 off the floor; panels 24; wheels 42; widest line at 48; height 66; wheelbase 78; depth 156; width 210. Every gap is 2.

**Colours:** white, black, one red point. The point is the window of the front distance sensor. All lights can go dark.

**Making.** The hull is two PETG prints that meet at its widest line. The upper half needs supports, inside only. 0.08 mm layers on the shallow curves, then filler, sanding, satin white paint. The room is thin natural PETG over an LED strip. The slab is a PETG back with a TPU rim that grips the phone like a case. Screws and battery door are underneath.

**Hinge.** MG90S, small gear (14 teeth), quarter gear (20), then a steel rod between two equal 9 mm arms. (On the hinge itself, the gear would break through the top surface.) Smallest clearance in the swing: 0.4 mm, at 120. Tight for a print.

**Torque.** Phone and slab, 267 g: 0.78 kg cm flat, 0 at 90, 0.38 the other way at 120. A spring gives 0.5 when flat, fading to nothing at 95. Friction washers of 0.4 hold any angle with the servo off. Worst case is about 30% of stall, 35% with gear losses. A slipping coupling lets it yield to a hand. The slot in front of the glass narrows from 9 to 4 mm between 76 and 120 and could squeeze a small finger.

**Character, by movement only**
- *Hello, 2 s:* light fills the gap, the slab rises, the eyes open.
- *Thinking:* shut; the line of light breathes once every 4 s.
- *Found, 1.5 s:* stops dead, leans from 76 to 100, holds, one blink.
- *Goodnight, 2 s:* eyes shut, slab down, light out last.

**Numbers**

| | |
|---|---|
| Size, flat | 156 x 210 x 66 mm; 130 high at 76 |
| Weight | 588 g; 821 g with iPhone |
| Tips forward, iPhone (326 g phone) | 38 (34) at 76; 32 (27) at 120 |
| Door | 5.2 N; **4.0 N without the phone, no margin** |
| Speed | 1.04 m/s unloaded |
| Lens at 120 | 82 mm up; view meets the floor 114 mm ahead of the hull |
| Under a bed | sees 83% of the floor |
| Peeking | 37 mm shows (bare layout 20) |

At 120 the brakes must stay under 0.45 g.

**To buy, about $77, all prices guessed:** four N20 50:1 with encoders 26, two drivers 4, MG90S 5, three distance sensors 9, LED strip 4, speaker and amplifier 6, battery holder and cells 10, steel 3, filament, paint and felt 8, small parts 2. Pico and servo board: on hand (assumed).

**Biggest risk:** the white surface. If it looks printed, the idea is lost. Print and paint one corner first.

**Costs of the form:** bigger than the bare layout, no LEGO studs, and the hull hides the lowest 12 mm of the screen, so the app must draw the eyes higher.

**Pictures:** `dim_room.png` is an extra: a dim room, glare added. `pictures.py` makes it and re-saves `clip.gif`, because sketch.py's palette loses the red point.
