# Pronto, the eager one

*Pronto*: Italian for "ready", and how Italians answer the phone. It cannot wait, cannot keep still, loves being found.

**The idea of form:** a body caught in the moment before it jumps. High round rump on big back wheels, low chest on small front ones, everything sloping down to one round nose. Even "flat", the phone leans 14 degrees forward.

Nothing has been built. Numbers are calculated unless marked *guess*; clip timing assumes servo speeds, untested.

## What makes it warm, and the job each part does

| Part | Job |
|---|---|
| Big soft nose, raspberry TPU | Bumper, door opener, and a switch that feels a door or your finger. |
| Glow in the nose | "I'm playing." Off while hiding. |
| Camera arm | Looks up, sideways and under beds. Straight up, it is a hand in class: *pick me!* |
| Two TPU mitts, one tongue | Hold the phone. |
| Fat tyres | Grip, quiet, and a little bounce (*guess*). |
| Sky-blue felt, the surprise | Grips the phone, quiets the landing. Hidden until the phone flips up. |

Filaments: sunshine and cream PETG, raspberry TPU. Without the phone, the tongue folds onto the blue pillow. The rump has 16 LEGO studs.

## Six behaviours

- **Hello (1.2 s):** dips 0.15, flips up in 0.4, overshoots to 90 degrees, settles at 80.
- **Thinking (2 s, repeats):** phone at 70, one eye larger, arm ticking left and right every 0.4.
- **Hiding:** phone down in 0.4, light out, motors off. For laughs it peeks after 0.7 s; in a real game, only the arm may move.
- **Found (2.5 s):** flips up smiling, then wags its whole body, 13 degrees each way, about three times a second, phone nodding along.
- **Sulking (3 s):** phone sinks to 30 over 1.2, arm droops, turns 40 degrees away. Peeks back at 2.2.
- **Goodnight (4 s):** sinks to 40, jerks up to 60, sinks again, eyes close, nose fades last.

## The flip

An MG90S turns a 16-tooth gear, driving a quarter gear of a 32-tooth wheel on the tray: 2 to 1. The tray moves 84 degrees, the servo 168. Lifting the iPhone needs 1.3 kg cm at the hinge, 0.66 at the servo: 36% of stall. The heaviest phone (326 g) needs 0.86, or 48%: over our 40% limit, so it needs a spring and deeper mitts.

Up, only 0.1 kg cm tries to close it. A TPU bump clicking into a notch (about 0.6, *guess*) holds it with the servo off and gives way to a hand. Down, gravity holds it. The gears mesh inside the body; the slot beside the hinge still needs a finger guard.

## Numbers

| | |
|---|---|
| Size awake | 181 x 206 x 164 mm |
| Height flat | 107 mm with phone, 98 without |
| Weight | 659 g; 885 g with the iPhone; 978 g with the heaviest phone |
| Tips, phone up | 27 degrees forward, 35 back; 25 leaning at you |
| Tips, phone flat | 43 forward, 29 back |
| Door push | 4.2 N, limited by motors |
| Speed | 1.34 m/s, no load |
| Hunt | sees 75% under the bed; peeking shows 10 mm, body turned 36 degrees |

Motors: 75:1 behind, 50:1 in front, for equal ground speed.

## Where warmth fought a number

- The round rump and leaning phone cost 41 mm of height: 107, not 66.
- The higher phone tips sooner: 27 degrees, not 33. So: full speed only with the phone down, half speed with it up.
- On a 25 degree ramp a flat phone leaves only 4 degrees backward. Climb with it up.
- The door push has 5% to spare.

## To buy, about $78 (prices are guesses)

Four N20 with encoders 24, two drivers 5, camera 15, two distance sensors 8, motion sensor 3, MG90S 4, SG90 3, amplifier and speaker 6, light and switch 1, felt 2, steel plate 78 g 3, rod and screws 4. Not counted: board, battery holder, cells, filament.

## Biggest risk

The camera cable. At its lowest the arm uses about 90 of its 100 mm, and it flexes at every wave. Test it first with a cardboard arm.

Also: it still looks a little like a toy car, and the round shells may need supports or a changed split.
