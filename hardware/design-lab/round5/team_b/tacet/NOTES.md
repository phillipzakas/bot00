# Tacet

In a score, *tacet* tells an instrument to be silent. **One sentence: a hull with one cut in it; the phone stands in the cut, and one red gear moves it.** Nothing has been built.

**Removed:** camera, nose, spring, magnets on the phone, buttons, lights, visible wheels, half the fasteners, and LEGO studs (the brief wants some; a studded prow hatch would fit).

**Grid: 8 mm (the LEGO pitch), half steps allowed.** Wheels 48. Hull split 24, notch floor 32, prow 52, block and hinge 64 high. Hull 128 x 172. Hinge to small gear: 32 across, 24 down, so 40 apart, a 3-4-5 triangle. Gear radii 24 and 16; the red gear's pitch circle is a wheel. Slopes are 45 degrees, except the notch's rear face: 30 off vertical, parallel to the phone at 120. That face and the block's top are the stops.

**Colour rule:** off-white is hull, graphite is works, rust red opens or moves: gear, sensor-bay hatch, USB hatch, switch.

**Every line has a job:** four plates let wheels onto their shafts; slots cool the board; 40 holes (2 mm, every 4) sit over the loudspeaker. Flat, the phone lays felt over them: a mute. Effect unmeasured.

**Flip:** module 1.333, 20 degree involutes, 24 teeth driving half of a 36-tooth wheel. One tooth is ten degrees; twelve carry the phone from flat to 120. Hinging 24 mm inside the phone's edge nearly balances it: 0.38 kg cm flat, 0 near 63 degrees, 0.36 at 120, and 0.03 empty. A friction washer of 0.45 (to be tuned) holds any angle with the servo off and yields to a hand. Servo load is then 0.55 kg cm, 31% of an MG90S. Checked every 2.5 degrees: nothing touches; the smallest gap, 0.15 mm at the hinge knuckles, may need opening up.

**Making:** two PETG half-hulls joined on the 24 mm line, printed upright; the roof needs hidden ribs, not yet drawn. Screws sit behind the wheel plates and the steel battery hatch. TPU tyres. Phone clicks between two sprung lips.

**Character, by movement alone**
- Hello: 1.0 s rise to 76, 0.3 s stillness, one blink.
- Thinking: back one tooth, 0.8 s, return.
- Found: straight to 120 in 0.7 s, holds 1 s.
- Goodnight: 0.8 s down; eyes close only after the felt lands.

**Numbers (calculated)**

| | |
|---|---|
| Size | 173 x 163 x 121 mm at 76; 78 flat |
| Weight | 585 g; 818 with iPhone |
| Tips forward | 45 degrees at 76 and at 120 (heaviest phone) |
| Door | 4.5 N; 4.0 without phone, no margin |
| Speed | 1.19 m/s unloaded (N20 50:1) |
| Peek | shows 14 mm |

With grip 0.7 the tyres slide before it tips, also at 120. There the lens is 70 mm up and looks at the floor 65 mm ahead of the prow. The prow hides part of the floor straight ahead, so it turns its camera side to things, as a bird does.

**Cost, all guesses, about $75:** motors 20, drivers 4, servo 4, loudspeaker and amplifier 6, four distance sensors 12, motion sensor 3, cells and holder 12, rod, steel, felt, magnets, screws 8, filament 6. Pico and servo board not included.

**Risks:** 3:2 gearing needs a true 180 degrees from the servo; many fall short. Fallback: a 26-tooth pinion at the same spacing needs 166. The exposed gears can nip skin: limit servo current. The lips must miss the phone's side buttons: not measured.
