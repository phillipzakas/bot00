# Tacet Slab: prototype on mecanum wheels

One question to answer: does a phone that flips up and down work on a small body with four mecanum wheels? Two CyberBrick
receiver boards drive it. Asleep, the iPhone 17 Pro Max (no case) lies flat on top with its screen up. A gear on each servo turns a
half gear that raises it; their herringbone teeth, 10 mm wide, run smoothly and keep the pair in line. The cradle hangs on two pins of its own, so the servos' shafts do not carry the phone.

![Asleep, awake, looking down, the gears close up, and from behind](gears.png)

**Status: side plates, tray, motors and servos are assembled and fit. The gears, servo frames, cradle and rear hood are only checked on a computer, and nothing has been wired or driven yet.** Battery, board, motor and servo sizes come
from caliper photos, a few of them read off the picture; the horns were measured on the assembled frame. The wheels are read off photos with a ruler: about 65 mm across and 33 mm wide.

| | Calculated |
|---|---|
| Asleep / looking down / awake | 107 / 146 / 168 mm tall |
| Body width, across the side plates | 74 mm |
| Overall length x width | 183 x 173 mm; the phone sets the width |
| Weight with phone | about 820 g bare, 880 g with all covers |
| Tips over at | 33 degrees or more, in every pose |
| Pushed sideways, phone up | stands up to 0.58 g; locked wheels on rubber can pull about 0.57 g |
| Load on the flip servos | 24% of what two MG90S can push at 4.8 V |
| Play of the phone in the gears | about 1 degree each way |
| Most loaded spot, a servo stalled | about 7 MPa in the half gear's foot; PETG gives way at about 25 across its layers |

**The margin sideways is small.** The program limits sideways speed to 60% while the phone is up. Thick carpet or a door strip can
still catch the wheels: try sideways on a hard floor first.

## Print

PETG, 0.2 mm layers, 3 walls, 25% infill, no supports, 100% scale, as each file opens.

**Revisions.** The number at the end of a file name (`_R9`) goes up only when that part changes, so parts of one robot can have
different numbers. The folder holds only the newest of each; older ones are in the git history. Write the number on a print with a marker.

| Order | File | What it is |
|---|---|---|
| 1 | `slab_1_left_side_R9.stl` | Left side plate and a plain servo frame, 22 g |
| 2 | `slab_2_right_side_and_tray_R12.stl` | Right side plate, a plain servo frame and the tray, 48 g. R11 is fine too: only the tray's two square posts changed |
| 3 | `slab_4_servo_frames_R3.stl` | Two servo frames with the hinge pins, 23 g, **solid (100% infill)**. They replace the plain ones of files 1 and 2, and R2, whose arm was too weak beside the front screw ([old and new](servo_frame_R3.png)) |
| 4 | `slab_5_gears_R2.stl` | Two servo gears, two half gears, three caps (one spare), 33 g. Herringbone teeth, 10 mm wide |
| 5 | `slab_3_phone_cradle_R13.stl` | Cradle, 45 g. For the Moto G Power 5G (2024) and the iPhone 17 Pro Max |
| 6 | `slab_6_clips_R1.stl` | Five clips (one spare), 3 g |
| 7 | `slab_8_end_piece_and_strip_R1.stl` | End piece for the iPhone 17 Pro Max, strip for the Moto, 5 g |
| Only for an iPhone 14 | `slab_7_iphone_14_spacer_R2.stl` | Fills the space round the smaller phone, 12 g |
| Later | `cover_1_rear_hood_R2.stl` | Rear hood over the boards, 23 g |
| Later | `cover_5_middle_panel_R1.stl` | Panel over servos and switches, 10 g |

The servo frames: **100% infill**. The gears: **5 walls, 50% infill**, so the teeth come out nearly solid. Print and try them before the cradle: the gears should turn
freely by hand. Herringbone gears cannot be pushed into each other from the side: roll the pair together in your hand, then slide both on at once. If they bind, clean the first layer's edge off the teeth with a knife. Colours as drawn: frames and hood bone white, half gears and clips
dark wine red, servo gears silver, cradle and body black. Split a file into objects in the slicer to give its parts different colours.

Try in the left side plate:

- **Motor:** on the inside, shaft out through the round opening. An M3 screw must pass both long slots and the motor. Put the end screw in first: M3 x 19 from outside, through the plate, its spacer and the motor's end tab, with a locking nut on the tab ([picture](motor_mount.png)). Its nut sits close to the motor, so turn a flat side toward it. Tighten it only until it is snug, then tighten the two long screws.
- **Wheel:** on the shaft it must turn without touching the plate or the two motor screws. The screw heads lie on the plate, which leaves the wheel about 1 mm or less: spin every wheel by hand after tightening.
- **Servo:** an MG90S goes in from the **inside**, **with its shaft pointing out of the robot, on the smooth side where the wheels go**, and nearer the front, until its two tabs lie flat against the plate's inner face ([picture](servo_mount.png)). Pushed in from the wheel side the tabs end up on the outside frame, and the horn sits 7.7 mm too far out ([right and wrong](servo_side.png)). Its body and cable stay inside: lead the cable down and back, away from the cradle. Then screw the outside frame on with two M3 x 10 screws, and put two small servo screws through the tabs from inside.
- **Horns:** the owner read 92.99 mm across both flat arms and 94.30 across the hubs. The gears are drawn for that; half a millimetre more or less only shifts them sideways along their teeth.
- **Wheel gap:** with the wheel pushed on, measure the gap between the plate and the nearest roller. It is drawn as 2.5 mm; at least 1 mm is needed.

## You also need

- From the Hiwonder kit: 4 motors in their gear housings, with their leads, 4 wheels with couplings, 8 M3 x 25 screws and 8 nuts, plus 4 M3 x 19 screws with locking nuts for the motors' end tabs. The metal frame is not used
- From CyberBrick: 2 receiver boards, each with its chip, 2 battery packs (7.4 V), 2 switches, the charger, and leads with the small two-pin SH1.0 plug
- 2 MG90S servos that turn 180 degrees (not the continuous kind), with their horns and small screws
- 10 M3 x 10 screws (6 tray, 4 servo frames), 2 M3 x 20 screws (hinge pins; M3 x 25 with a locking nut on the inside is stronger still), 8 M3 x 8 screws (4 clips, 4 covers), 4 M3 x 6 screws (cradle), 4 thin screws for the horns: 6 to 8 mm long, no thicker than 2.2 mm, thin zip ties, up to 2.5 mm wide (four of them at least 120 mm long), thin felt or foam tape

**No Pico and no other ESP32.** The chip on each CyberBrick board is an ESP32-C3. The front board runs the web page, the front
wheels and both servos; the back board follows it over Wi-Fi, so no wire joins the two halves.

**Do not run the boards from four AA cells:** Bambu Lab lists 7.4 to 12.6 V for them, and four AAs give about 6 V or less. **Never join
the two packs together:** one pack per board. The motors are rated 6 V, so the program never gives them more than 70% of a full pack.

## Wire it

![Every plug, seen from above with the robot's front at the top](wiring.png)

The same to scale, with every lead on its route and the length it needs:

![Motor leads, power and servo leads, close-ups and a list of all ten leads](wiring_detail.png)

Lay both boards on the ribs at the back with their sockets up, the chip below and **the power plug toward the front of the robot**. Then left goes left and right goes right. The FRONT board (front wheels, both servos) is on the robot's left, the BACK board on its right. Push each board 2 mm outward before you tie it, so 8 mm stay free between them: the plugs of two motor leads face each other there.

| Board | Socket | Goes to |
|---|---|---|
| FRONT | M1 / M2 | Front left / front right motor |
| FRONT | S3 / S1 | Left / right flip servo: brown on G, red on V, orange on S |
| FRONT | Power | Front switch, then the front pack |
| BACK | M1 / M2 | Back left / back right motor |
| BACK | Power | Rear switch, then the rear pack |
| Both | S2, S4, D1, D2 | Stay empty |

- **Servos** plug straight onto the pins with their own Dupont plugs. One on each side of the board: Bambu Lab allows 2 A for the servos of one side and 3 A for both sides, and a blocked MG90S takes about 0.7 to 1 A.
- **Motors** can only be driven from M1 and M2. The black strips under the board hold the chip and carry its signals, which are far too weak for a motor; by the drawing their pins are about 2 mm apart, too close for Dupont plugs.
- **Motor joints:** the motor's white plug is too big for M1 and M2 (SH1.0). Cut the two 100 mm SH1.0 motor cables in the middle: that gives exactly four leads. Cut each white plug off right behind the plug, so the motor lead stays long. Join the two with a two-pin Dupont pair (sockets on the board's side, pins on the motor's side, a turn of tape so it cannot shake loose), or solder and heat-shrink. Which wire goes to which does not matter: the set-up page can reverse a motor.
- **Length:** the longest run, front right motor to M2, needs about 140 mm. Motor lead and half cable together give roughly 160 mm (read off photos). Lay all four out before you cut.
- **Packs:** try the leads to the switches before you tie the packs. The front pack may sit up to 5 mm further forward if its lead needs room; beyond that its rear zip tie misses it.
- **Do not hold a wheel or the phone still while it is powered.** A motor socket may give 1 A and the whole board 3 A; what these motors take when blocked has not been measured.

First power, in this order:

1. Load both chips over USB first, batteries unplugged. Once the boards are tied down, the USB sockets are hard to reach.
2. Both switches OFF. Plug pack to switch and switch to board; red must end at **+** on the board, black at **-**.
3. Switch on with nothing else plugged in: the small white light next to the power plug comes on. If anything gets warm or smells, switch off and unplug the pack.
4. Switch off, plug in motors and servos, look at the servo colours once more, then go to step 7 of the build. Always switch off before you plug or unplug anything.

## Build

1. **Chips first.** With the battery off, plug one chip into the computer: `cd firmware/slab_demo && ./install-demo.sh front`. Then the other: `./install-demo.sh back`. Mark them. The script first copies what is on the chip to `~/.bot00`, and `./install-demo.sh --restore` puts Bambu Lab's program back.
2. Bolt two motors inside each side plate, long ends toward the middle. Leave the servos out for now: they would cover the two middle screws of the next step.
3. Screw the tray onto the six blocks: it is what joins the two sides ([picture](frame.png)), so tighten all six M3 x 10 screws well, not longer ones: the motors are right below. The tray's two square posts go in front ([picture](tray_mount.png)). Start with the two middle screws. They sit just under the servo shelf, so use a thin driver, 4 mm or less, and tilt its handle about 10 degrees toward the middle of the robot. Stand the two packs on edge under its spine, end to end, and tie each one with two zip ties through the slots. Tie the switches on top, and the boards at the back on their three ribs.
4. Now push each servo in from inside, horn off, shaft outward. Screw on its outside frame, **the one with the hinge pin**, and its two small screws before you fit the second servo. Already built with the plain frames? Undo those four screws on one side, swap the frame, then do the other side.
5. Fit the wheels so that, **seen from above, the rollers of all four point toward the middle** (an X), as in [this picture](wheels.png). The two wheels on one side are never the same kind.
6. Lay a one-armed horn into the pocket on the back of each servo gear, hub and all, and fix it with two thin screws from the front, through the gear into the horn. The pocket turns the gear; the screws only keep it on. The horn's holes are 1 mm: widen those two with the screw or a pin first.
7. Stand the robot on a box with the wheels free. Switch both boards on, join the Wi-Fi `bot00` (password `wakeywakey`), open `http://192.168.4.1/setup` and follow both steps on that page. At **Awake** the servo gears' long arms point straight down. Do this with the servo gears alone, only pushed on, no screw yet.
8. Still at Awake, pull one servo gear off again. Hold it and its half gear together with **the two dots side by side**, the long arm straight down, the half gear's foot up and toward the middle. Slide **both on at once**: servo gear onto the same notch of the servo, half gear onto its pin. Put the servo's own small screw through the hole in the servo gear, then the cap and an M3 x 20 screw through the whole pin. It bites behind the pin and presses its printed layers together: tighten it firmly, but stop before the plastic gives. The half gear must still turn freely and can move about half a millimetre sideways. Then the other side. Both sides must match, or the servos fight each other.
9. Hold the cradle against the two feet, screen side to the front, charging opening on the robot's right, and put four M3 x 6 screws in from the front, no longer ones: they would touch the servo towers ([picture of steps 6 to 9](gear_mount.png)). The holes are 1.6 mm longer sideways, so nothing needs force.
10. Screw the four clips on with M3 x 8 screws, loosely, wide end free. Stick thin felt under them. Press Asleep **without the phone**: the cradle should come to lie on the two small posts behind the servos, without buzzing.

![How the flip goes together: horn, frame, servo gear, half gear, cradle, phone](gear_mount.png)

## Put the phone in

![The cradle with an iPhone 17 Pro Max, a Moto G Power 5G and an iPhone 14](phones.png)

1. Asleep, all four clips turned away from the pocket.
2. Put in the piece that belongs to the phone (table).
3. Lay the phone in, screen up, camera end on the robot's left, against the lower wall.
4. Turn the clips over the glass and tighten their screws a little. Tug the phone gently before the first flip.

| Phone, without a case | Piece | Upper clips | Under the clips |
|---|---|---|---|
| Moto G Power 5G (2024) | strip, on edge between the phone and the upper wall, after the phone | turned about 65 degrees toward the middle | felt, 0.5 mm |
| iPhone 17 Pro Max | end piece at the charging end, tongues under the phone, before the phone | turned sideways, toward the middle | felt, 0.3 mm |
| iPhone 14 | spacer (file 7), before the phone | straight down | foam, about 1 mm |

- The lower clips are always turned sideways **toward the middle**, never outward: looking down, they would touch the front wheels.
- Sideways a clip covers about 3 to 5 mm of the glass.
- Sizes are the published ones. The Moto's camera block is read off a photo and its height is assumed (up to 3.8 mm fits). Try the phone in the empty cradle before the first flip: it must lie flat without rocking.

The charging port stays open on the robot's right.

## Covers

![Asleep, awake from behind, without the phone, and the covers lifted off](covers.png)

All covers come off again. **Print them only after the bare frame drives and flips well:** they hide the wiring. Drawn and checked on a computer, not printed yet.

| File | What it is | Colour | Held by |
|---|---|---|---|
| `cover_1_rear_hood_R2.stl`, 23 g | Rear hood over the boards | bone white | Two M3 x 8 screws from below at the back, through tray and tail |
| `cover_4_body_nose_tail_sides_R3.stl`, 22 g | Front deck with nose, tail, two side panels. | black | Nose: two M3 x 8 from below. Tail: the hood's two screws. Panels hook over the side plates; a bit of tape stops rattling |
| `cover_5_middle_panel_R1.stl`, 10 g | Closes the middle over servos and switches, with an opening for both switches | black | No screws: deck and hood hold it down, the servos keep it from sliding |

- Do not use older ones: hood R1 blocks the servo leads and tail R2 presses on the outer motor plugs. R1's deck also misses the groove for the lower clips.
- Asleep, phone and cradle are the top. The middle panel shows when the phone is up; the robot works without it too.
- The two servo leads run under the middle panel, along the sides of its opening, so that they do not hang in front of the switches.
- When the tail goes on, lay the two outer motor leads above the low part of its side walls, clear of the wheels.
- PETG, no supports. Use a brim for file 4: tail and side panels stand on edge.
- Order, with the phone up: side panels; middle panel straight down between the servos; front deck over the panel's front end, from the front with its nose tilted up a little, two screws; tail from behind; hood from above, two screws. To take the middle panel out, take off hood and deck first.
- Print the middle panel upside down, as it lies in the file: its flat top on the bed.
- The power switches sit under the phone, 2 cm below the middle panel's opening. Raise the phone to reach them; use a pen if your finger is too wide.
- The earlier design, phone face down on the bare servo horns with a top cover, lid and hatch, is in the git history (last in commit `3884489`).

## Drive

- On another phone or the computer, join `bot00` and open `http://192.168.4.1`. Hold an arrow to move; let go to stop. The robot also stops by itself half a second after it last hears from you, and when the two boards lose each other.
- On the robot's phone, open `http://192.168.4.1/face` before you lay it in. Set Auto-Lock to Never and leave rotation unlocked.
- Lower the phone before you switch off: without power the servos let go and it drops. The switches are under it, so press Sleep, wait until it lies flat, then lift its back edge slowly by hand, switch off and let it down again.
- **Play the show** runs about 20 seconds of flips, slides and turns. Use the floor, not a table.

Change pins, Wi-Fi name and speeds in `firmware/slab_demo/demo_config.py`; one Pico 2 W or ESP32-S3 with two DRV8833 boards also
works, with the pins listed there. Change sizes at the top of `gen_gears.py` (flip, cradle, hood), `gen_slab.py` (frame)
or `gen_covers.py` (lower body) and run it again: it re-checks that nothing touches, all through the flip. `--release` then saves each changed part under its next revision number; correct the file names in this guide too.
