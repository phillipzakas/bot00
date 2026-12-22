# bot00 car: design brief

bot00 is a small home robot. A phone is its face, voice, eyes and brain: the screen shows two animated eyes and faces forward. Today the phone rides on a 3D-printed car with four wheels (`../print/wheels`, measured in `baseline/`). The owner wants a better car. Three teams compete over several phases; experts review each phase; a product lead decides.

## What the car is for

1. **A character people love.** It should create excitement and real wonder in kids and young adults who see it move. Cool and interesting. Not a science-fair project, not a NASA rover. It talks, plays hide and seek, gets picked up and carried.
2. **A learner.** It will be online most of the time, gather real-world data, and share what it learns publicly: how it moves through space, how people and pets react to it, how homes, outdoor spaces and gathering places are laid out.
3. **A platform.** The owner builds on it with LEGO and will add sensors and a stronger computer later.

## Hard requirements

**Drive (fixed for now).** Four FS90R continuous-rotation servos, each with its 60 mm wheel, steered like a tank (left pair, right pair). The firmware for this exists. Electronics: a Pico 2 W on a Waveshare Pico Servo Driver (65 x 56 mm board) and a 4 x AA holder (58 x 62 x 16 mm, 105 g with cells). The owner also has N20 gear motors, Bambu CyberBrick kits and ESP32-C5 boards: you may plan for them as a later option, but the design must work with the four FS90R.

**Phone holder.**
- Largest phone: 84 wide x 170 high x 21 deep, and up to 35 deep in its upper third (a camera bump on the back). Up to 326 g (11.5 oz).
- The test phone is an iPhone 17 Pro Max: 78 x 163.4 x 8.75 mm, 233 g. It must be held without rattling too, though the holder is sized for the largest phone.
- **The phone may stand upright or lie on its long side.** Sideways it is 170 wide and 84 high, the camera bump is at one end, and the port is at the other end. Choose the orientation that makes the better robot, or support both. Sideways puts 326 g much lower.
- No wider than the phone needs (today's holder is 96 mm for an upright phone).
- Side walls, so the phone cannot slide out sideways while driving.
- The front lip is parallel to the back rest.
- The floor under the phone's bottom edge is square to the back rest, so the leaning phone sits flat on it.
- A simple, non-magnetic way to secure the phone, such as small side arms. One hand in, one hand out.
- The screen stays visible (the face lives there). The selfie camera at the top of the screen faces forward and must stay clear. The rear cameras are in the camera bump and look backward: keep their view clear. Leave a way to plug a cable into the phone's bottom port.

**Cables.** Plug-sized passages (9 mm or more; 13 mm for a USB plug) down through the decks: one near each wheel, one in the very centre of every plate, and one at the centre of each end of the car.

**Terrain.** Medium-pile carpet and wooden floors. Over pencils (about 8 mm) and similar small obstacles under the wheels. Up and down 25 degree ramps with an iPhone 17 Pro Max in the holder, easily, and still safe with the largest phone.

**Printing.** Bambu P1S (250 mm usable), PETG, no supports unless you justify them. Every part one closed solid that sits flat on the bed. M3 screws and nuts are the only bought fasteners (3.4 mm clearance holes, 2.8 mm holes to cut a thread into), plus the small screws packed with the servos.

**LEGO.** Keep a useful area of LEGO studs on top, with the kit's stud sizes (they are final, from four rounds of printed tests). Printed undersides stay plain: printed LEGO sockets did not work.

**Room for later.** Show where these would go, with `add_future`, and say what each would see:
- IR or time-of-flight distance sensors (about 13 x 18 mm boards)
- a 60 GHz mmWave radar (about 30 x 35 mm board, needs a plastic-only path in front of it)
- a spinning lidar (LD19 class: 39 x 39 x 34 mm, 47 g; or RPLIDAR C1: 56 x 56 x 41 mm, 110 g) with a clear ring of view
- ultrasound (HC-SR04: 45 x 20 x 15 mm)
- a computer with a GPU and more memory (Raspberry Pi 5: 85 x 56 x 17 mm; Jetson Orin Nano: 100 x 79 x 21 mm plus cooler), large storage (an SSD), and the bigger battery they need (a power bank about 150 x 70 x 16 mm, 200 g)

These sizes are typical, not measured.

## Targets the rig measures (heaviest phone on board)

| Measure | Baseline today | Target |
|---|---|---|
| Tips forward at | 28 degrees | 40 or more |
| Tips backward at | 35 degrees | 40 or more |
| Tips sideways at | 37 degrees | 40 or more |
| Braking it survives nose-down on a 25 degree ramp | 0.06 g | 0.25 g or more |
| Belly clearance | 24 mm | 20 or more |
| Approach and departure angle | 90 degrees | 35 or more |
| Crest it can straddle | 57 degrees | 30 or more |
| Grip needed on a 25 degree ramp | 0.47 | say how the tyres get it |
| Largest phone fits, and is stopped in every direction but up | no | yes |
| Cable passages | none | all seven |

The baseline's real weakness is balance: a 326 g phone standing 150 mm up puts the balance point 97 mm above the floor on a 120 mm wheelbase.

## How you work

Your folder holds one file you write, `design.py`, with `build()` returning a `kit.Design`. Read `kit.py` (the helpers and the rig) and `baseline/design.py` (a worked example). `../print/wheels/gen_wheel_base.py` has a servo bracket that is known to be reasonable: copy from it freely.

```
PY=/private/tmp/claude-501/s/682694265625/scratchpad/sim/bin/python
$PY kit.py phaseN/team_x --no-picture      # numbers only, a few seconds
$PY kit.py phaseN/team_x                   # numbers and preview.png, about half a minute
```

If the iPhone needs a spacer, liner or a part turned round, tell the rig with `d.fit_iphone(place, swap)`, so that it measures the iPhone the way it would really be used. If a future part takes the place of another, say so with `add_future(..., replaces=("battery 4xAA",))`; otherwise the rig reports a clash.

Real phones have rounded corners. The rig checks that a square-cornered phone fits and that one with 12 mm corners is still held, and it measures how far the phone can rock forward (2 degrees at most).

Privacy is out of scope for now: the owner wants the vehicle proven first. Physical safety is in scope.

Run from `hardware/design-lab`. Look at `preview.png` yourself (open the image) and fix what looks wrong: floating parts, parts that pass through each other, walls too thin to print (under 1.6 mm), overhangs flatter than 45 degrees. Keep going until the rig says "no problems found by the rig", or say exactly which problem remains and why.

From phase 2 on, also drive the car in the physics test and fix what it finds (about 15 seconds; needs `mujoco`):

```
$PY drive.py phaseN/team_x
```

`PROCESS.md` says how the phases run, which gates a design must pass and how it is scored.

Rules:
- Write only inside your own team folder. Do not edit `kit.py`, the brief, other teams' folders or anything else in the repository. Do not run git.
- Real geometry only. If a feature is in your notes it must be in the model, or be listed under "not modelled".
- Honest numbers. Do not tune a part's declared weight or a wheel position to flatter the rig.
- Colours are part of the design: choose them.

Save `design.py` to disk early and often. If your folder already holds files when you start, continue from them.

Hand in, in your folder:
- `design.py`
- `metrics.json` and `preview.png` (the rig writes them)
- `NOTES.md` with these headings: **Name and one-line pitch**; **Design philosophy** (under 120 words); **What is in the model** (bullets); **How the phone goes in, stays in and comes out**; **Cables**; **Room for later**; **What changed since the last phase and why** (from phase 2); **Known weaknesses**; **Not modelled**.

## Who judges

- **Mechanical engineer:** carpet, wood, pencils, 25 degree ramps, balance, grip, torque, strength of the printed parts, printability.
- **Designer:** how it looks and whether it makes people feel wonder. Character, proportion, colour, motion.
- **AI reviewer:** whether it can gather useful, interesting real-world data, and how well it can grow: sensors, compute, storage, power, connectivity.
- **Product lead:** final say on which features and ideas stay, and on the winner. The winning design should be smart, clever, useful and memorable.
