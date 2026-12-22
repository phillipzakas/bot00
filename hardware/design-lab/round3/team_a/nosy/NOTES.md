# Nosy

**In one sentence:** a quick little robot whose nose turns like a clock hand with its eye at the tip, so from one spot it looks over, round and under, and is never blind.

One extra motor. The camera board sits still in the middle of the face; the cable bends round it and never twists.

## Designs considered

| Design | Verdict |
|---|---|
| **Nodding arm:** swings up and down | Cannot look round an edge without showing the body |
| **Rearing plank:** two big wheels, body sits up | Eye near 250 mm; must balance, pushes badly, can topple |
| **Rocking front wheels** lift the body | Strong extra motor for about 50 mm |
| **Turning nose** (chosen) | One motor, three looks, nothing to snap off |

## One game each

**Hiding.** You hold the phone while it counts. Nosy dashes off, backs in, tucks its nose down, stops its motors and watches from 17 mm up. Each minute the phone shows a photo: *your own feet*, seen from the hiding place. Everyone guesses where. Found: the nose springs to twelve and it whistles.

**Seeking.** You hide with the phone, silent and dark. It shows only a clock hand: where the nose points. Nosy dashes to a doorway, puts 14 mm of nose round it, ducks to look under the bed, pops up. It never uses your phone's position. "Found you", or: "Where were you?"

The phone does not ride.

## Results (calculated)

| Hunt test | Result | |
|---|---|---|
| Gets under | 100 mm; 103 mm high on a pencil | Good for 125 |
| Slot | 107 mm | Good |
| Bed floor seen | 76%; 98% in two looks (my sum) | Good |
| Shows when peeking | 14 mm, 1.8 cm² | Good |
| Eye height | 17 to 130 mm | **Cannot see onto a chair or bed** |
| Push | 4.2 N at grip 0.7, 3.6 N at 0.6 | Thin |
| Speed | 1.59 m/s unloaded | About 1.35 loaded (guess) |
| Tips | forward 35°, other ways 44° or more | Good |

It sees people on chairs from across the room, not flat things on seats.

## Hand sums

- **Weight:** 615 g drawn, about 660 real; 4 N then needs grip 0.62.
- **Cable:** 95 of the 100 mm at full turn, 57 at twelve.
- **Drive:** N20 75:1 held at 6 V, 76 mm wheels. Ramp 20% of stall, turning on the spot 30%.
- **Battery:** six AA NiMH (7.2 V), one hatch, any AA charger. The servo board accepts 6 to 12 V.
- **Stopping from 1.0 m/s:** 206 mm if it reacts in 60 ms (guess), 296 mm at 150 ms. On new floor: 0.8 m/s at most, because of stairs. It would tip at 0.70 g; it brakes at 0.35.
- **Ramp, 25°:** clears at 29°. Nose down it can brake at only 0.2 g, so it goes down tail first.
- **Pencil:** needs grip 0.35. It drives with its nose up.
- **Nose:** 2% of stall; a quarter turn in 0.25 s. Held by gear friction, motors off.
- **Shake:** the nose is stiff (hundreds of Hz); bearing play not counted.
- **Current:** 0.8 A cruising, 3 A peak; about 2 hours (guesses).

## Learning

It records place, look used, seconds, and who noticed. It knows results by being lifted, recognising you, or asking. Seeking, it searches the best chance per second first. Hiding, it learns which spots and nose positions get noticed. **Measure:** where your true place stood on its list, against a fixed list. About 15 games.

## Buy: about $62, mostly guesses

Camera $15, five N20 $18, drivers $4.50, nose bearing $3, distance sensors $7.50, motion sensor $2, sound $4, two extra cells $4, holders $2, lamp and wire $2. US shops ask $7.50 to $12.50 per motor: $82 to $107 in all, **over budget**, unless your own N20s fit.

## If the link drops

Reflexes are on board. It stops, waits 20 s, raises its nose, lights the lamp and whistles.

## Risks, and the cheapest test

1. **The cable:** only 5 mm spare, and I guessed which way it leaves the board. Print core and nose alone; turn them 1,000 times. If too tight, stop at 120°: eye 34 mm up.
2. **Push.** Pull your door with a kitchen scale.
3. **Low eye, dim picture.** Hold the camera 17 mm up at a dark bed.

**Safety:** closed wheels, round nose, motor current limited so the tip presses with about 2 N. Wires have 20 mm above the board. Room for one later sensor.

## Borrows

Sweep's clock hand, Yonder's drive and photo game, the strategist's list score.
