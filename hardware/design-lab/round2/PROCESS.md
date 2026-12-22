# How the winning bot00 is chosen, third edition

Three teams design in parallel, experts review, a product lead decides. All are AI agents playing those roles: informed judgement, not test results. The test programs give calculations. Nothing here replaces building the robots and playing the game.

## How we got here

1. **Phase 1** (`phase1/`): the brief fixed four wheels and steering, and three teams drew the same car.
2. **Round 1** (`round1/`): form was set free. Nine very different concepts, and three reviews of them.
3. **Now:** the owner gave the robots one mission: win at hide-and-seek. That turns "is it interesting?" into something that can be tested and played.

## Roles

To keep the three apart, each team has its own job in the game. Each robot should still manage the basics of the other role.

| Team | Role |
|---|---|
| A | **Seeker.** The best hunter: finds people and bots, wherever they are |
| B | **Hider.** The hardest to find, and it watches you look for it |
| C | **Bot hunter and trickster.** Plays both sides in one game, and is built to beat the other two robots |

## Steps

| Step | What happens | What the owner sees |
|---|---|---|
| 1. Robots | Each team designs one robot for its role, as a true-size sketch with a clip, and puts it through the hunt test | Three robots, in the house scenes, with test results |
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
- **Balance** in every posture, and top speed.

It also draws the scenes, and what the robot's own camera sees in them.

**Limits.** Camera positions and viewing angles are typical values, not measured on the phone. 4 N for a door is an assumption: no source was found for household doors, and yours may need more. Speeds and pushing force are hand formulas. Noise is not measured.

## Experts

| Expert | Looks at |
|---|---|
| Game panel: a 7-year-old, a 17-year-old, a parent, a pet owner (imagined) | Is it fun to play against, is it fair, does it make you want another round |
| Hunt strategist (embodied AI) | Would it win? What it sees and hears, how it searches or picks a spot, what it learns |
| Mechanical engineer and print specialist | Would it work, survive and print |

## Gates

Holds the phone firmly on a 25 degree slope, in a sudden stop and when it falls over; crosses a pencil on wood and carpet; climbs and descends 25 degrees; looks under, peeks, and pushes the ajar door in the test; prints without supports; runs from today's electronics; no decoration.

## Scoring: 100 points

| Points | What |
|---|---|
| 40 | **Wins the game.** The hunt test, and the strategist's judgement of its role |
| 20 | **Learns.** Gets better from game to game, in a way that can be measured |
| 20 | **Fun and curiosity.** People want to play, and to play again |
| 20 | **Can be built.** Prints first time, reliable, protects the phone, room to grow |

The final is judged blind. Scores inform the lead's choice and do not make it; if the lead picks a lower score, the final document says why. The owner's preference overrules.
