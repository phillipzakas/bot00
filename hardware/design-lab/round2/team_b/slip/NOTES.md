# Slip

**A 50 mm high tile that lies in gaps nobody checks and watches your feet through a mirror under its chin.**

| Idea | Verdict |
|---|---|
| **Tile**: phone flat as the lid, mirror to see out | **Won.** Lowest, and sees out with motors off |
| **Plank**: a slab that lies flat or stands on edge, for 60 mm slots behind sofas | Lost. Needs a second set of wheels; shows from above |
| **Caterpillar**: three thin linked cars along the skirting board | Lost. Too many joints for motors to hold |

## One game

1. **Count.** It drives off, screen black. The rear camera looks down into a 45° mirror and so sees ahead, 27 mm up.
2. **Hide.** Under the bed (100 mm) it has 50 mm of air above it and turns in a 250 mm circle. The selfie camera looks up to check it is covered. It faces out, motors off.
3. **Watch.** It sees feet and shins, not faces.
4. **Slip away.** When the feet have passed, it may move to a place already searched.
5. **Found, or "I give up".** It drives out, turns round and sits up: the lid lifts and two eyes open. Stuck, it whistles; its tail has a hole for a hook.

## Results

| Hunt test, iPhone | |
|---|---|
| Gets under | **55 mm**; fits the bed |
| Narrowest slot | 98 mm: behind a door, not behind a tight sofa |
| Peeking | 27 mm, 12 cm² |
| Bed floor seen from outside | 90% |
| Camera height, lid up | 187 mm (the test's 200 is the selfie camera, facing back) |
| Push | 4.6 N, limited by grip: only just enough |
| Top speed | **0.20 m/s: slow.** 5 m takes about 30 s |
| Tips at | 49° flat, 26° lid up (heaviest phone) |

Tracing real reflections gave 93%, or 86% if Safari crops the picture. The view reaches 18° up, 22° down, 40° right, 45° left.

**Calculated** (667 g with the iPhone; share of motor stall):
- Ramp 10%; turning on carpet 35% (heaviest phone 40%).
- Lifting the lid 41%, so two small springs help: 22%. Heaviest phone 37%.
- Power, from assumed currents: about 0.8 A driving, 2.6 A if all wheels stall, of 3 A; 0.15 A hiding, over 10 hours on 2000 mAh cells.
- Simple physics model: climbs a fixed pencil, peaking at 60 mm; pushes a loose one along; climbs, crests and descends 25°.

**Guesses:** motor noise and currents, 0.7 grip, 4 N door, lens position, carpet.

## Learning

- **Records:** place, light, when feet came near, where they stopped, whether it moved.
- **Knows the result:** being lifted, hearing "found you" or "I give up", and the clock.
- **Changes:** scores places by seconds survived, per player, with a bonus for unused ones; learns each player's search order.
- **Measure:** median seconds hidden, against games where it picks at random. Freezing runs on the phone; the cloud only picks places.

## Phone

It slides into side rails; a rubber bumper stretched over its front corners is catch, bumper and door pusher. Charge with a right-angle USB-C plug; a straight one hits the lid gear. The largest phone needs 10 mm spacers, a longer bumper and its own mirror wedge: about 72 mm high, still under the bed.

## Buy, about $33

Two MG90S $8, acrylic mirror $4, two 8 x 8 x 100 mm steel bars (grip) $4, pins and springs $4, right-angle USB-C lead $5, right-angle board pins $2, TPU $3, screws $3. Printed 34 mm wheels on the four FS90R.

## Biggest risks

1. **The mirror view:** lens position, focus, dim light. *Print the wedge (10 g), tape on a mirror, set the phone on books.*
2. **Slow, and whining while it moves.** *Print one wheel; time it and record it from 2 m.*
3. **Tight stack:** wires have about 5 mm, and straight servo plugs do not fit. *Print the tail with hinge and gear; fit board, plugs and lid.*

Also open: the shell needs splitting and sloped steps to print without supports; the green camera dot may glow upward; a Pi 5 does not fit (LEGO studs do, on the tail).

**Borrows:** the hinged slab from Deadpan, lying low from Gather.
