# How the winning bot00 car is chosen

Three teams design in parallel, experts review every phase, and a product lead decides. These rules were written before any finished design had been seen, so they could not be shaped to favour one. One change was made after phase 1, by the owner: this is a technical proof of concept, so privacy is out of scope until the vehicle is proven. The privacy reviewer left the panel, and the 10 points for trust became 10 points for being safe and tough. The privacy notes written in phase 1 are kept in `later/`.

The teams, experts and product lead are AI agents playing those roles. Their opinions are informed judgement, not test results. The two test programs give measurements, and even those are calculations: nothing here replaces printing the car and driving it.

## Phases

| Phase | Teams | Then |
|---|---|---|
| 1. Concepts | Three complete cars, each from a different belief: terrain first, character first, learning machine first | Tests, expert reviews, one page of direction per team |
| 2. Revision | Each team answers its reviews. Teams see each other's work and may borrow ideas, with credit | Same again. The weakest ideas are cut, not the weakest team |
| 3. Final | Each team's best and last car | Tests, blind scoring, the product lead picks the winner |
| 4. Finish | The winner only: remaining faults fixed, the best ideas from the other two added where they fit | Full re-test, print files, build notes, design history |

All three teams stay in until the end of phase 3. If a design still fails a gate then, it cannot win. If all three fail, there is another revision instead of a winner.

## Tests every design goes through

1. **The rig, `kit.py`** measures the car standing still: weight, balance, tipping angles, clearances, whether the phones fit and are held, cable passages, colliding parts, printability.
2. **The driving test, `drive.py`** puts the car in a physics simulator (MuJoCo) and drives it on wood and carpet: straight, stopping, turning on the spot, over rods and steps, and up, down and across a 25 degree ramp. The ramp test includes stopping half way and starting again. It runs with both the largest phone and an iPhone 17 Pro Max.

After phase 1 the rig was corrected: it now finds future parts that clash with each other, names the directions of a sideways phone correctly, measures the iPhone with the parts that belong to it in place, gives the phone round corners like a real one, and reports any phone that can move more than 1 mm or rock forward more than 2 degrees. The mechanical engineer's review prompted the last two. By the corrected rig none of the three phase 1 cars held the iPhone tightly enough.

I run both tests again on every submission. A team's own numbers are not used for judging.

**Limits of the driving test.** The car is one stiff body. Plastic does not flex, the phone does not shift, the battery does not sag, and tyre grip is an assumed number (0.7 on wood, 0.9 on carpet). Carpet is modelled as extra drag plus pile that takes up 6 mm of clearance. The friction and spin-up of the servo's gears are assumed too, because the data sheet does not give them. It is good for comparing designs with each other and for finding gross faults. It does not prove that a car will climb a particular ramp.

**How the driving test was checked.** On the current car the grip needed to climb 25 degrees comes out at 0.50; by hand it is tan 25 plus drag, 0.49. The rig gives the current car almost no braking margin nose down with the heaviest phone (0.06 g), and in the simulator that same car does tip over there, but not on a 20 degree slope or with an iPhone 17 Pro Max.

```
pip install mujoco manifold3d trimesh numpy scipy pillow
python kit.py baseline        # standing still: metrics.json and preview.png
python drive.py baseline      # driving: drive.json
```

## Experts

| Expert | Looks at |
|---|---|
| Mechanical engineer | Terrain, balance, grip, torque, strength of printed parts, battery safety |
| Print and assembly specialist | Whether it prints first time, how many pieces and screws, order of assembly, reaching screws, changing the battery and cables |
| Character and industrial designer | Silhouette, posture, colour, the sense of wonder |
| Family panel: a 7-year-old, a 17-year-old, a parent and a pet owner | Would I want it, would I pick it up, would it hurt someone or break |
| Embodied AI reviewer | What the sensors really see, data worth having, compute, storage, power, growth |

Each expert works alone and does not see the other reviews. Each must name the single worst problem of every design, so that no design gets only praise. The product lead reads all reviews, keeps the right to overrule them, and must say why when doing so.

## Gates: a design that fails one cannot win

- The largest phone fits and is held in every direction but up. The iPhone 17 Pro Max does not rattle.
- All seven cable passages are open.
- No parts collide. Every part is one closed solid that fits the printer and prints without supports, or gives a good reason for them.
- It does not tip on a 25 degree ramp in the driving test: climbing, stopping, restarting or coming down, with either phone.
- It crosses an 8 mm rod (a pencil) on wood and on carpet.
- It drives with the four FS90R servos and today's electronics.
- LEGO studs remain usable on top.

## Scoring: 100 points

| Points | What | Judged by |
|---|---|---|
| 25 | **Wonder and character.** Would people remember it and want it? | Designer, family panel |
| 20 | **Drives well.** Ramps, carpet, obstacles, turning, stopping | Driving test, mechanical engineer |
| 15 | **Learns.** Useful data today, and real room for sensors, computer, storage and power | AI reviewer |
| 15 | **Phone.** In and out with one hand, secure, screen and cameras clear, port reachable | Mechanical engineer, family panel |
| 15 | **Buildable.** Prints first time, few pieces, easy to assemble, wire and repair | Print specialist |
| 10 | **Safe and tough.** No sharp points, loose small parts or easy way to the battery; survives being carried, bumped and dropped from low furniture | Mechanical engineer, family panel |

In phase 3 the judges see designs as X, Y and Z, without team names or the teams' own sales pitch, and each judge gets them in a different order. The scores inform the product lead's choice and do not make it. If the lead picks a design that did not score highest, the final document says so and explains.
