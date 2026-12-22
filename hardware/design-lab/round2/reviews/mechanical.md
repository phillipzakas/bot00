# Mechanical review, round 2

Calculated or simulated; nothing was printed. iPhone 17 Pro Max aboard. Assumed: walls print nearly solid, tyre grip 0.5 to 0.7.

**Ranking: Slip 14, Sweep 12, Alibi 11 (of 20, "can be built").** All three work only with changes.

| | Sweep | Slip | Alibi |
|---|---|---|---|
| Real weight | 804 g | 711 g | 720 g |
| Grip needed to push 4 N | 0.51 | 0.57 | 0.57 |
| Push at grip 0.6 | 4.7 N | 4.2 N | 4.2 N |
| Grip to climb a fixed pencil | 0.45 | 0.56 | 0.60 |
| Pencil under the 100 mm bed | **hits** (105 mm) | clears (60 mm) | **hits** (100 to 105 mm) |
| 25° ramp | both ways, arm part up | both ways, barely | **nose uphill only** |
| Pieces / test prints (estimates) | 22 / 5 | 16 / 5 | 23 / 4 |

**All three:** `hunt.json` pushes with the heaviest phone's weight; with yours the margin over 4 N is thin. Solids overlap only trivially; the trouble is in what is not drawn. Phone holders need reliefs for the side buttons: Alibi's phone stands on its volume buttons.

## Sweep: works with changes

**Worst problem: the phone can slide out.** The notes say the camera bump stops it. It is the other way round: I moved the phone 40 mm tip-ward and nothing touched. At six o'clock only a jaw, not drawn, holds 233 g by friction.

- **Sway:** about 5 Hz, 0.4 to 1.2 N/mm sideways. Allow about 2 s to settle before a sharp picture (damping guessed). A diagonal makes it 3 to 11 times stiffer sideways.
- **Arm:** 6.0 kg cm low, 3.0 high. Springs can follow that; servos then carry about 31% of stall. Remove the phone and the arm springs up.
- **Hand:** 24% of stall, strong enough. But an FS90R does not hold position and may droop at three and nine. At six it has 3° each way before the phone hits the body. The phone's motion sensor can measure the angle.
- **Folded:** 93.5 mm high, 8.7 mm off the floor: flat floors only.
- **Fall:** arm high, it tips back at 19°; the bare camera end lands at roughly 3 m/s.
- **Fit:** plugs just fit; the battery is sealed in.

**Changes, in order**
1. Hook over the phone's tip; real locking jaw.
2. Turn the hand with a high-ratio N20 and driver, or add a brake.
3. Diagonal in the lower links; spacers for the 5.5 mm wrist gap.
4. TPU cap on the camera end.
5. Battery hatch, drawn spring drums, arm lock pin.

**Score: 12/20.** Ordinary mechanisms, but many, and the most exposed phone.

## Slip: works with changes

**Worst problem: the stack does not close.** Board to deck is 14 mm; a straight servo plug with its wire needs about 20. The board's pins are upright, so "right-angle pins" means desoldering.

- **Stack, mm above floor:** motors 10.8 to 23.3; belly to 18.4; battery 18.5 to 34.5; deck to 36.5; lid 37.7 to 39.3; phone to 48.3; rails 49.7. Gaps of 0.8 and 1.2 mm: slight warping closes them.
- **Lid:** 33% of stall without springs. But its 2.26:1 gears need 208° of servo travel and the servo has 180°: **it stops near 80°, not 92°.**
- **Wheels:** strong enough, but only 0.5 mm from the skirt; a wobbling hub rubs.
- **Mirror:** works if the lens is 17 to 25 mm from the phone's top edge. At 28 mm it sees only floor, at 32 mm nothing. I found no published position: **measure your phone.**
- **Heat:** 3 W through the screen means about 24 °C above the room; it may throttle. Watch at a few pictures a second.
- **Ramp crest:** clears by about 0.2°; carpet will rub.
- **Phone hold:** rails overlap the glass by only 1.1 mm, but the screen sits 1.4 mm below them: good in a fall.

**Changes, in order**
1. Measure the lenses; place the mirror for the ultra-wide.
2. Raise it 6 mm (still 56 mm), or solder the servo wires.
3. Gears 1.85:1, with springs.
4. Rails 2 mm over the glass; 1.5 mm round the wheels.
5. Split the shell for printing.

**Score: 14/20.** Fewest moving parts, safest phone. Its faults are dimensions, not principles.

## Alibi: works with changes

**Worst problem: finding its way back to the face.**

- **Pick-up (MuJoCo):** driving up to 15 mm too far works, because the stand slides; stopping 2 mm short fails. Sideways 8 mm or heading 6° is fine, not both.
- **Arrival (assumed motor errors):** heading known to 2°, 150 of 150 pick-ups; 5° heading error, about 84%; **one lamp and no heading, 43%.**
- **Arm:** 39% of stall, 170° of servo travel: at the limit.
- **Latch:** the servo is drawn 13 mm deep; a real one is about 29 and hits the body, arm down.
- **Face alone:** 0.6 to 0.8 N at the top tips it; a cat will. The screen is protected, the camera end is bare.
- **Ramp:** nose down it tips at 19 to 24°. Nose uphill, arm at 15°, is safe both ways.
- **Battery:** sealed in.

**Changes, in order**
1. Second lamp, motion sensor for heading, drive 5 mm past contact, retry.
2. Redraw the coupler round a real latch servo.
3. Rubber band on the arm; gears 1.7:1.
4. Wider feet and a guard at the camera end.
5. Battery hatch.

**Score: 11/20.** Better than expected, but needs the most tuning.

## Cheapest print that settles each risk

- **Sweep:** cradle, hook and jaw (40 g). Hang a 233 g dummy tip down and shake.
- **Slip:** mirror wedge (10 g), tried with each lens.
- **Alibi:** two sockets and pegs (20 g) on today's wheeled base; 30 camera-driven returns.

First, for all: pull your door with a kitchen scale.
