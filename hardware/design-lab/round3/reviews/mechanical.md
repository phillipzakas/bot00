# Mechanical review, round 3

Calculated or simulated (MuJoCo); nothing was printed. Assumed: thin walls print solid, cells sag, floor grip 0.5 to 0.6.

**Ranking: Nosy 16, Upstart 14, Fib 11 (of 20, "can be built").** All need changes.

| | Nosy | Upstart | Fib |
|---|---|---|---|
| Real weight | 680 g | 651 g (884 with phone) | 675 g |
| Grip needed for 4 N | 0.60 | 0.63 (0.46 with phone) | **0.71** |
| Speed on wood / carpet | 1.6 / 1.5 m/s | 1.15 / 1.1 | 1.2 / 1.15 |
| With tired cells | same | 1.05 / 1.0 | 1.1 / 1.05 |
| Current: 4 N push / all stalled | 2.1 / 4.4 A | 2.2 / 3.9 A | 2.5 / 3.9 A |
| Braking from 1 m/s, grip 0.5, plus reaction | 102 mm | 102 mm | 138 mm |
| Slow over a fixed pencil | yes | yes | needs grip 0.5 |
| 25° foot / top edge | 29° / 43° | 33° / **24.5°** | 27° / 38° |
| Pieces / test prints (estimates) | 18 / 4 | 23 / 5 | 22 / 5 |

**For all three**
- **Bumpers.** A skirting board at 1 m/s squashes a TPU bumper about 1.5 to 3 mm, with a peak of 230 to 450 N. Nosy's bumper stands 1 mm ahead of its core, Upstart's 0.8 mm ahead of its lens. **The camera end takes the knock.** Make bumpers hollow and 6 to 8 mm proud: about 50 N on average.
- **Motors, drivers and AA cells** stand these currents, if firmware cuts a stall quickly.
- **N20 shafts** carry the weight easily. A pencil at 1 m/s gives about 47 N per wheel (estimate): hard on Nosy, whose tread sits 10.5 mm out. Cross strips and pencils at 0.4 m/s.
- Solids fit, wheels turn.

## Nosy: works with changes

**Worst problem: the front.** Nose bearing, core and sensor sit right behind the bumper.

- **Cable:** I solved the ribbon's shape over the whole swing. It fits, never crosses itself, pulls under 1.5 N, and needs about 94 of its 100 mm.
- **Its life is the real question.** It flips over near 85° past centre, bending as tightly as 2 mm. Camera ribbons are not made for thousands of those.
- **Nose bearing:** a standard size (30 x 42 x 7 mm), far stronger than needed. Its printed seat is the weak part.
- **Ramp:** nose down it can brake at only 0.19 g, so tail first is right.

**Changes, in order**
1. Bumper 6 to 8 mm proud, full width.
2. Widen the cable groove by 4 to 5 mm; make the lens a two-screw spare part.
3. A 3 mm ball bearing in the wall at each drive shaft ($2).
4. A stop so the nose finds zero.

**Score: 16/20.** Sturdy, one extra motor.

## Upstart: works with changes

**Worst problem: the lift spring as drawn.** In 2.7 mm of width, wire strong enough for 0.22 N m has two coils and is spent after 57° of the 73°. The servo then reaches about **80% of stall** in mid-lift, not 36%.

- **Sitting up does not tip it.** Simulated: on wood (even in 0.3 s), on soft carpet, and on carpet tilted 10°. Sitting, it tips at 29 to 30°. A steady 1.6 N at the top topples it: a cat can.
- **Linkage:** 168° of servo travel, 15 N in the link: fine. It locks at the top.
- **Top of a ramp:** the belly touches at 24.5°, so it sticks when slow.
- **Wheels** grip their shafts over only 2.5 mm: they will wobble loose.
- **Phone panel:** 34% of stall, low and stable, as the owner asked. But hinge walls of 0.9 mm are too weak for a 233 g phone in a knock.

**Changes, in order**
1. A wider spring, or one each side.
2. Wheels 52 mm: clears 28°.
3. Bumper ahead of the lens.
4. Hubs gripping 6 mm of shaft; steel crank pin.
5. Panel hinge with a 3 mm pin and 2 mm walls.

**Score: 14/20.** The big move works; several small parts are too slight.

## Fib: works with changes

**Worst problem: ramps with the stone aboard.** With the fork low, the stone slides out backwards. With it at travelling height, the robot rears up on to its fork. It climbed only with the fork at 15 to 20°, creeping.

- **Pushing:** only the big wheels drive, and they carry 74% of the weight. At grip 0.6 it pushes **3.3 N, not 4**.
- **Pick-up:** as good as claimed. It worked 20 mm sideways and 20° crooked together.
- **Over a pencil at 0.9 m/s:** the stone stayed aboard; the nose rose 19°.
- **Printed gears:** tooth loads are low. Drawn with no play, they will bind; expect noise. Wheels on real bearings give the best shaft life.
- **Fork arms:** snap if it reverses into a wall at 1 m/s (76 MPa; PETG breaks near 45). Stay below 0.5.
- **Power:** the servo board wants 6 V or more. Fib has 4.8 V and lists no booster.

**Changes, in order**
1. Move the battery and axle for 10 mm more balance; raised lips on the tines.
2. Drive the front wheels too, or add weight over the axle.
3. Add a 5 V booster ($2).
4. Gear centres 0.2 mm further apart; grease.
5. Thicker fork arms, soft tips, slow reversing.

**Score: 11/20.** Clever pick-up, but balance and push are short.

## Cheapest print that settles each risk

- **Nosy:** core, nose and a spare camera (30 g). Turn it 2,000 times, picture running.
- **Upstart:** tail, foot and linkage (40 g) with the real spring. Lift 460 g fifty times.
- **Fib:** fork and stone (45 g) on a board tilted 25°.

For all: one TPU tyre on a 650 g block, pulled with a kitchen scale.
