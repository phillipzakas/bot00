# Fib

**One sentence:** a quick two-wheeled robot whose voice comes off: it sets down a "stone" with its own eye, ear and loudspeaker, drives on, and you follow the wrong sound.

## Designs considered

| Idea | What | Verdict |
|---|---|---|
| **Litter** | Two self-driving halves | Truly two places; two drives, over budget |
| **Bookend** | Flat robot that stands on end among books | Lovely disguise; needs a strong lever, falls over |
| **Lead** | Camera left on a cord, wound back | Snags; the cord gives it away |
| **Fib** | Stone, fork, camera on a clock hand | **Won:** one drive, two servos; losing the stone never stops the game |

## How it works

- **Stone:** 64 g, 60 mm across. The fork lowers it and Fib drives on. To collect it, Fib finds it by eye, turns round and backs up. It fits any way round.
- **Hand:** one servo swings the lens across the nose: low left, up, out right. The board rides on the hand, 77 mm from the lens, so the 10 cm cable never bends; soft wires cross the hinge.
- **Only the stone can speak.**

## Fib hides

You count, phone in hand. Fib leaves the stone somewhere and hides elsewhere, or keeps it aboard. The phone shows only two eyes. Three times it asks: *"That whistle: am I there?"* You tap **Believe** or **Fib**, then go. The stone sees you come; Fib may move meanwhile. Stone found: one point. Body: two. Afterwards the phone replays both cameras.

## Fib seeks

You hide with the phone, which goes dark and silent and buzzes once when either eye sees something move. Was that you? The stone watches the door, so nobody slips back into a searched room, while Fib looks under things. Best trick: Fib stops, and the stone plays the sound of wheels *leaving*. You breathe out. It is still there.

## Results

| Test | Result | |
|---|---|---|
| Hiding | 94 mm high, about 103 on a pencil | fits 125 |
| Bed floor seen | 76%; all, turning 40° each way (own run) | good |
| Peek, right | 14 mm, 1.8 cm² | very good |
| Peek, left | body shows | poor: turn round |
| Eye height | 28 to 212 mm | cannot see onto a sofa |
| Push | 4.0 N at grip 0.7; **3.4 at 0.6** | no margin |
| Top speed | 1.27 m/s unloaded | good |
| Narrowest slot | 148 mm | fair |
| Pick-up (own simulation) | works 30 mm sideways, 20° crooked, or 20 mm short | good |

## Sums (calculated)

- **Weight** 691 g, thin walls counted as solid.
- **Gears:** four N20 50:1, printed 1.75:1, 90 mm wheels. Share of stall: door 38%, ramp 29%, fork 25%, hand 7%.
- **Stopping:** at 0.3 g, 170 mm plus 150 to react. Grip allows 0.38 g, 0.34 without the stone; it tips at 1.4 g.
- **Ramp 25°:** nose uphill both ways, fork low, creeping: balance stays only **2.5 mm** ahead of the axle.
- **Pencil:** a fixed one needs grip 0.69 from standstill; take it at 0.4 m/s.
- **Power (guesses):** 0.8 A driving, 2 hours; 2.1 A pushing. Stone 2 hours.
- **Hidden:** fork down, hand on its stop, motors off.

## Learning

Before each whistle it writes down whether you will believe it. Your tap, and the stone's eye, give the truth. It bluffs when it expects belief, and tells the truth when it does not. Measure: right guesses against a coin toss; 65% shows after about 60 whistles, 20 games.

## If the link drops

The two camera boards talk directly, so reflexes and collecting need no phone. Fib stops, raises its hand and blinks; the stone whistles every ten seconds.

## Buy, about $80 (all prices guesses)

Two camera boards $28, four N20 (two with encoders) $17, two drivers $3, lithium cell $4 (charges through the stone's USB socket), loudspeaker and amplifier $5, two distance sensors $6, motion sensor $3, two MG90S $7, bearings and axle $3, TPU, lamp, screws $4. AA cells: belly hatch, ordinary charger.

## Risks, and the cheapest test

1. **Bluffing gets old.** *No print: a second phone as the stone, ten games.*
2. **Grip and balance have no margin; printed gears may be loud.** *Print one wheel and gears; pull with a kitchen scale, and listen.*
3. **Finding the stone and backing up blind.** *Print fork and stone, 45 g; 30 tries on today's base.*

The phone does not ride along.

## Borrowed

Alibi's bluff; Slip's watching of feet; the panel's points rule.
