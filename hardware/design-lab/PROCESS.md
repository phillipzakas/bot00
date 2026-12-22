# How the winning bot00 is chosen, fourth edition

Three teams design in parallel, experts review, a product lead decides. All are AI agents playing those roles: informed judgement, not test results. The test programs give calculations. Nothing here replaces building the robots and playing the game.

## How we got here

1. **Phase 1** (`phase1/`): the brief fixed four wheels and steering, and three teams drew the same car.
2. **Round 1** (`round1/`): form was set free. Nine very different concepts, and three reviews of them.
3. **Round 2** (`round2/`): one mission, win at hide-and-seek. A seeker (Sweep), a hider (Slip) and a trickster (Alibi). All three carried the phone, crept at 0.20 to 0.35 m/s and could not tell how far they had driven.
4. **Now, round 3** (`round3/`): the owner wants one robot that plays both roles, moves quickly, and lifts and peeks with a small camera of its own, while a person holds the phone.

## Roles

Every robot now plays both roles. The teams stay apart by what they start from:

| Team | Starts from |
|---|---|
| A | Sweep: looks high, low and round edges from one spot |
| B | Slip: the lowest, simplest shape, and the surprise when it is found |
| C | Alibi: the bluff, and being in two places |

## Steps

| Step | What happens | What the owner sees |
|---|---|---|
| 1. Robots | Each team designs one robot for both roles, as a true-size sketch with a clip, and puts it through the hunt test | Three robots, in the house scenes, with test results |
| 2. Reviews | Experts review; the product lead gives direction | Reviews and direction |
| 3. Engineering | Each team engineers its robot for real: printable parts, phone hold, wiring, driving test | Full designs and results |
| 4. Match | Blind scoring and a paper tournament between the three; the lead picks the winner | Scores, winner |
| 5. Finish | Faults fixed, best ideas from the others added where they fit | Print files, build notes, design history |

## The hunt test, `hunt.py`

Puts the sketch in a small house and measures, from its geometry:

- **Hide:** the lowest gap it can get under and the narrowest it can back into.
- **Look under:** standing 400 mm outside a bed with a 100 mm gap (the owner's figure), how much of the floor under the bed its cameras can see past its own body and the bed frame.
- **Peek:** when its camera just clears a door edge, how much of the robot sticks out for the other player to see.
- **Look over:** how high its camera gets.
- **Push:** how hard it can push a door without slipping, stalling or tipping, against 4 N.
- **Balance** in every posture, top speed, and the load on the motors on a 25 degree ramp.
- **Fit:** bought parts that overlap other parts.

It also draws the scenes, and what the robot's own camera sees in them.

**Limits.** Camera viewing angles are typical values, not measured. 4 N for a door is an assumption: no source was found for household doors, and yours may need more. Speeds and pushing force are hand formulas. Noise is not measured.

## Experts

| Expert | Looks at |
|---|---|
| Game panel: a 7-year-old, a 17-year-old, a parent, a pet owner (imagined) | Is it fun to play against, is it fair, does it make you want another round |
| Hunt strategist (embodied AI) | Would it win? What it sees and hears, how it searches or picks a spot, what it learns |
| Mechanical engineer and print specialist | Would it work, survive and print |

## Gates

Plays both roles; reaches 1.0 m/s and stops without tipping; works with the phone in a person's hand, and stops safely when the link drops; crosses a pencil on wood and carpet; climbs and descends 25 degrees; looks under, peeks, and pushes the ajar door in the test; prints without supports; runs from today's electronics; no decoration.

## Scoring: 100 points

| Points | What |
|---|---|
| 40 | **Wins the game**, as seeker and as hider equally, speed included. The hunt test, and the strategist's judgement |
| 20 | **Learns.** Gets better from game to game, in a way that can be measured |
| 20 | **Fun and curiosity.** People want to play, and to play again |
| 20 | **Can be built.** Prints first time, reliable, survives a knock, room to grow |

The final is judged blind. Scores inform the lead's choice and do not make it; if the lead picks a lower score, the final document says why. The owner's preference overrules.
