# Snug, the dozy one

Nothing has been built. Numbers are calculated from this sketch unless marked as a guess.

**Who.** Somebody in bed. The body is a plump quilt with a dent worn in it; the phone is the person in the dent. Snug wakes in stages, resents it, is delighted to see you, and goes back to bed. It hides well because hiding is lying down.

## What makes it warm, and its job

- **Quilt** (soft cream TPU): bumper, mudguards, phone nest, landing cushion, and 176 g of ballast in place of the steel plate.
- **Low front, high back:** the phone looks over the quilt with its chin covered; the back is the pillow.
- **Mattress and roller** (sky blue, the surprise): felt grips the phone; the round edge turns with the hinge, so no gap opens for a finger.
- **Rosy nose** (TPU ball, plum arm): carries the camera to the right side, up and down. At rest it sits under the eyes and completes the face.
- **Night light** under the clear roller: "dozing, you may wake me". Off when hiding.
- **Without the phone:** a made bed, light left on.

## Six behaviours

| | Timing |
|---|---|
| Hello | 0.45 s heave to 84°, back to 72°, settled at 77° by 0.75 s; nose rubs an eye twice (0.7 s); smile, two wiggles |
| Thinking | Head sinks to 60° over 1.2 s, lids half shut; nose sways every 0.8 s; head up in 0.3 s |
| Hiding | Down in 0.6 s, no bounce, light off, servos off, no breathing |
| Found | Still for 0.5 s; peeps at 27°, looks left, right; then up and smiling |
| Sulking | Flops in 0.25 s, turns its back in 0.8 s; peeps after 3 s |
| Goodnight | One full turn in 0.9 s (a last look round the room), flop, 5° bounce, light on; five slow breaths, servos off |

## The flip

An MG90S turns a 16-tooth gear against a 32-tooth quarter gear on the tray, on a 4 mm steel rod. Torque at the hinge: 1.27 kg cm flat, 0.93 at 40°, 0.24 at 76°. The servo sees 0.64, 35% of stall. With the heaviest phone (326 g) it is 47%, over the 40% rule: use 2.5:1.

Flat, it lies on its bed. Up, a spring finger clicks into a notch in the gear (1.5 N, a guess). A felt clutch slips at about 2 kg cm (a guess), so a hand can push it down. Finger and clutch are **not drawn**.

## Numbers

| | |
|---|---|
| Size awake; flat | 182 x 212 x 142 mm; 89 mm high, goes under 94 |
| Weight | 657 g; 890 g with the iPhone; perhaps 40 g more for wires, sensors, speaker |
| Tips, phone up | 30° forward, 40° back (28° and 38° with the heaviest phone) |
| Door | 4.3 N, limited by tipping |
| Speed | 1.06 m/s unloaded |
| Under the bed; peeking | sees 75%; shows 20 mm, 4 cm² |
| Camera cable | about 82 of 100 mm: tight |

Sampled over the flip and the nose swing, only meshing gears and the servo shafts overlap.

## Warmth against numbers

- The quilt adds 23 mm of flat height and 28 mm of depth to the plain layout.
- The nose meets a door 62 mm up, so only 0.3 N is spare.
- The round nose shows 4 cm² when peeking; the plain one showed 2.
- Phone up, only felt and a small lip hold it: drive fast only when flat.

## Parts and cost (all guesses)

Four N20 $24, two drivers $4, camera $14, two MG90S $6, distance and stair sensors $6, motion sensor $3, amplifier and speaker $5, rod, felt, LEDs, screws $4, filament $8: **about $74**, without Pico board, battery holder or cells.

## Biggest risk

**The quilt:** a soft, curved, 212 mm TPU part without supports. Plan: split it at its widest line, print both halves flat side down. Its feel and weight (1.2 mm skin, 7% infill) are guesses. Print one corner first.

Also open: battery hatch, sensors, motor drivers, LEGO studs and wiring are not drawn; the nose needs a servo's full 180°; one rear tyre can be touched when the phone is up.
