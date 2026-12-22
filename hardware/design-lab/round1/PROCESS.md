# How the winning bot00 is chosen, second edition

Three teams design in parallel, experts review, a product lead decides. The teams, experts and lead are AI agents playing those roles: their opinions are informed judgement, not test results. The test programs give calculations. Nothing here replaces building the robot and trying it with people.

## Why there is a second edition

Phase 1 (in `phase1/`, with its own brief and rules) produced three sound cars that were nearly the same car. The cause was the brief: it fixed four wheels and the steering, then asked for a long list of features. The next direction tried to separate them with animal features, which would have been three costumes on one car. The owner stopped it: no fake ears or handles, three truly different platforms, freedom to choose tracks or anything else, thinner bodies, and a machine that makes people curious and gives an AI something to learn from.

What changed:

- Form and way of moving are free. Purpose is fixed.
- Ideas come before engineering: nine quick concepts are drawn and shown before any is developed.
- Difference is a requirement and is checked, by laying the outlines side by side.
- Movement counts. Every concept comes with a short clip, not only pictures.
- "Interacts and learns" is now worth as much as looks. Decoration is worth nothing.

## Rounds

| Round | What happens | What the owner sees |
|---|---|---|
| 1. Concepts | Each team invents three robots that differ from each other. Simple shapes, true sizes and weights | All nine, with pictures, clips and outlines side by side |
| 2. Choice | A panel says what each makes them wonder. The product lead picks one per team, so that the three are as different as possible. The owner's preference overrules | The three picked, and why |
| 3. Development | Each team engineers its robot for real: printable parts, phone hold, wiring. Experts review | Full designs, test results, reviews |
| 4. Final | Teams answer the reviews. Blind scoring, the lead picks the winner | Scores and the winner |
| 5. Finish | Faults fixed, best ideas from the other two added where they fit | Print files, build notes, design history |

## How the teams are kept different

- Each team starts from a different one of the three lessons in the brief: movement and voice; unexpected form and humour; interaction and doing things.
- Each team first writes down the obvious answer, and may not hand it in.
- A team's three concepts must differ from each other in at least three of these five: how it moves over the ground, the shape of the body, how the phone is carried, what else moves, what it does with people.
- Teams do not see each other's work until round 3.

## Experts

| Expert | Looks at |
|---|---|
| Curiosity panel: a 7-year-old, a 17-year-old, an artist, an engineer, a grandparent (imagined) | What do I think it is, what do I want to try, what would I ask it |
| Movement director | Whether it can express intent, attention, hesitation and humour with the joints it really has |
| Learning researcher | What an AI could try, sense and improve on this body; room to grow |
| Mechanical engineer | Would it work: balance, grip, torque, joints, strength, phone safety |
| Print and assembly specialist | Prints first time, few parts, easy to wire and repair |

Each works alone and names every design's single worst problem.

## Gates

A design that fails one at the final cannot win: holds the owner's phone firmly on a 25 degree slope and in a sudden stop; crosses a pencil on wood and on carpet; climbs and descends 25 degrees; prints without supports; runs from today's electronics; no decoration.

## Scoring: 100 points

| Points | What |
|---|---|
| 25 | **Curiosity.** People want to know what it is and what it will do next. It starts the imagination. |
| 25 | **Interacts and learns.** It can do things with people and objects, sense what happened and do better |
| 20 | **Moves well.** Ramps, carpet, obstacles, turning, and moving with expression |
| 15 | **A real platform.** Sensors, computer, storage, LEGO, cables, repair |
| 15 | **Can be built.** Prints first time, sensible number of parts, holds the phone safely |

The final is judged blind, as X, Y and Z, each judge in a different order. Scores inform the lead's choice and do not make it; if the lead picks a lower score, the final document says why.

## Tests

- `sketch.py` (round 1): weight, balance, tipping angles and size of a concept in each of its poses, plus pictures and a clip.
- `kit.py` and `drive.py` (from round 3): detailed measurements and driving in a physics simulator. They were written for wheels and are being extended to tracks and moving bodies. Their limits are described in `phase1/PROCESS.md`.
