# Upstart

**A 48 mm high tile that dashes under your furniture, lies still, then sits up on its own tail to look at you.**

| Idea | Verdict |
|---|---|
| **Upstart**: flat tile, steel foot in its belly tips it up, short lens arm | **Won.** Low and high from one shape |
| **Belt tile**: 36 mm, rubber belts round both ends | Lost. 125 mm spaces do not need it |
| **Coin**: thin body between two big wheels, for slots | Lost. Must balance to see |

A 36 mm version on small wheels stuck on a ramp's top edge in simulation; hence 48 mm wheels.

## One game

**It hides.** You shut your eyes; the phone counts. It dashes under something, turns and stops: motors and lamp off, lens watching. The phone shows a timer and sleepy eyes, never its view. Press "hint" and the body whistles. When your feet leave, it may move once, and says so. Found, it drives out, sits up, shows its yellow belly and nods.

**It seeks.** At each door only the lens comes round the edge. Inside, it looks under things, then sits up and looks round. Your phone is your radar: footsteps get louder as it nears. Others can watch its view on a tablet. When it sees you it nods and the phone shouts "Found you!"

## Results

| | Alone | iPhone aboard |
|---|---|---|
| Size, mm | 217 x 91 x 48 | 217 x 163 x 58 flat, 128 tilted up |
| Weight (solid walls: +48 g) | 609 g | 842 g |
| Gets under | **53 mm** | 63 mm |
| Tips at, worst direction | 57° flat; **30° sitting up** | 49° flat, 41° tilted |
| Push | 4.2 N (grip) | 4.5 N (motors) |
| Top speed | 1.19 m/s | about the same |
| 25° ramp, share of stall | 24% | 33% |

- Peeking shows **11 mm, 2.2 cm²**, but only to its right; left edges show more.
- Eye height: 36 mm lying, **231 mm sitting**: not onto a bed or chair seat.
- Sees 77% of the floor under the bed without turning. Narrowest slot 101 mm: poor.

**The phone rides across, facing forward**, hinged at mid-body. Lengthwise is narrower, but the face would point sideways as it drives. The jaws fold flush; the panel is also the battery hatch. The seat costs the hunt one servo and about 30 g. With it aboard, a switch forbids sitting up.

## Sums (calculated; grip and friction assumed)

- **Drive:** N20 at 50:1. 4 N needs 36% of stall and grip 0.67: thin.
- **Stopping from 1.0 m/s:** about 300 mm, with 150 ms to react.
- **Sitting up:** 0.9 s, 36% of servo stall with a 0.22 N m spring; servo travel 168°. Phone panel 33%, 134°.
- **Simulated, simply:** crosses a fixed pencil, top at 58 mm. Climbs, crests and descends 25° at 0.8 m/s; at 0.4 it sticks on the crest if grip is 0.5, at 0.2 always.
- **Carpet:** 16.5 mm under the belly; turning on the spot takes up to 48% of stall.
- **Battery (currents guessed):** 0.3 A hiding, 1 A hunting, 5 A if all stall; 2000 mAh NiMH lasts 6 or 2 hours. Normal charger.
- **Lens cable:** at most 74 mm in a straight line, of 100.

## Learning

It records its place, how many places were checked first, and where you were (it asks if it lost). **Score:** where your true place stood on its list, against a fixed list, in the same game. It then reorders the list per player.

**Link drops:** it stops, waits 20 s, comes into the open, sits up and whistles.

## Parts, about $73 (all prices are guesses)

Motors $18, drivers $4, camera $14, three MG90S $9, distance, floor and motion sensors $10, speaker and amplifier $5, booster $2, steel and springs $5, tyres $3, small parts $3. US shops: perhaps $95, over budget.

## Biggest risks

1. **Sitting up:** *Print the tail and foot (40 g); hang 420 g at the balance point.*
2. **The picture:** low, dim, and turned on its side when sitting. *Tape the lens to a stick at 36 and 231 mm; take 30 pictures.*
3. **Grip.** *Pull a 600 g block on the chosen tyre with a kitchen scale.*

Also open: stairs. The floor sensor sees only under the nose, so unknown rooms are driven at 0.3 m/s. The shell needs splitting to print.

**Borrows:** the flat hider and hinge from Slip; "where were you?" from Sweep.
