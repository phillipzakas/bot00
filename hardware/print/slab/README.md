# Tacet Slab: prototype on mecanum wheels

One question to answer: does a phone that flips up and down work on a small body with four mecanum wheels? Two CyberBrick
receiver boards drive it. The cradle rests down when it is empty. You lay the iPhone 17 Pro Max (no case) in face down and turn four
small arms over its back; the cradle's thin rim holds the front.

![Loading the phone, awake, looking down, and from behind](slab.png)

**Status: side plates, tray, motors and servos are assembled and fit. A first cradle (R8) was printed: its arms stood about 1 mm too far out per side and two hinge rings came loose, so R10 replaces it, with hinge arms 8 mm thick instead of 4. R10 and the covers are only checked on a computer, and nothing has been wired or driven yet.** Battery, board, motor and servo sizes come
from caliper photos, a few of them read off the picture. The wheels are read off photos with a ruler: about 65 mm across and 33 mm wide, 2.1 to 2.7 mm from the plate.

| | Calculated |
|---|---|
| Printed plastic, without covers | 100 g at most (the first version: 261 g) |
| Asleep / looking down / awake | 84 / 164 / 176 mm tall |
| Body width, across the side plates | 74 mm (was 94) |
| Across the wheels | 142 mm |
| Overall length x width | 192 x 170 mm; the phone sets the width |
| Weight with phone | about 770 g |
| Tips over at | 35 degrees or more, in every pose |
| Pushed sideways, phone up | stands up to about 0.6 g; locked wheels on rubber can pull about 0.57 g |
| Load on the flip servos | 41% of what two MG90S can push at 4.8 V |
| Wheels lean, standing with the phone | about 0.8 degrees; 2.2 when a sideways slide stops dead (a flat tray without ribs: 2.8 and 6.5) |
| Side plate, one servo lifting alone | gives about 0.2 mm, twists about 0.6 degrees (outside frame not counted) |
| Side plate, stopped dead sideways, phone up | gives about 1 mm, twists about 3.4 degrees and springs back: under a third of what printed PETG can take |

**Why not narrower than 74 mm:** much closer together and a sideways slide that stops dead could tip it with the phone up.
The program also limits sideways speed to 60% while the phone is up, so that a
door strip should not trip it. Thick carpet can still catch the wheels: try sideways on a hard floor first.

## Print

PETG, 0.2 mm layers, 3 walls, 25% infill, no supports, 100% scale, as each file opens.

**Revisions.** The number at the end of a file name (`_R9`) goes up only when that part changes, so parts of one robot can have
different numbers. The folder holds only the newest of each; older ones are in the git history. Write the number on a print with a marker.

| Order | File | What it is |
|---|---|---|
| 1 | `slab_1_left_side_R9.stl` | Left side plate and the outside half of its servo shelf, 22 g. Try your motor, wheel and servo in it, and do the two checks below, before you print the rest |
| 2 | `slab_2_right_side_and_tray_R12.stl` | Right side plate, the outside half of its servo shelf and the tray, 48 g. Already printed R11? Keep it: only the tray's two square posts changed. Shave about 1 mm off their outer sides if the front screw heads touch |
| 3 | `slab_3_phone_cradle_R10.stl` | Cradle and five turning arms (one spare), 35 g. Print it with 5 walls and 50% infill, so the two hinge arms come out nearly solid. Do check 1 first |

Try in the left side plate:

- **Motor:** on the inside, shaft out through the round opening. An M3 screw must pass both long slots and the motor. Put the end screw in first: M3 x 19 from outside, through the plate, its spacer and the motor's end tab, with a locking nut on the tab ([picture](motor_mount.png)). Its nut sits close to the motor, so turn a flat side toward it. Tighten it only until it is snug, then tighten the two long screws.
- **Wheel:** on the shaft it must turn without touching the plate or the two motor screws. The screw heads lie on the plate, which leaves the wheel about 1 mm or less: spin every wheel by hand after tightening.
- **Servo:** an MG90S goes in from the **inside**, **with its shaft pointing out of the robot, on the smooth side where the wheels go**, and nearer the front, until its two tabs lie flat against the plate's inner face ([picture](servo_mount.png)). Pushed in from the wheel side the tabs end up on the outside frame, and the horn sits 7.7 mm too far out ([right and wrong](servo_side.png)). Its body and cable stay inside: lead the cable down and back, away from the cradle. Then screw the outside frame on with two M3 x 10 screws, and put two small servo screws through the tabs from inside.
- **Check 1, horns:** do this on the screwed-together frame, because it came out about 1 mm narrower than drawn (82.92 across the servo frames, drawn 84). Press a one-armed horn onto **both** servos, tighten their screws, and measure straight across the robot from one flat arm to the other. Print the cradle R10 if you read 92.4 to 93.4 mm: its two arms stand 93.4 mm apart. The owner read 92.99 across the flat arms and 94.30 across the hubs, so R10 has about 0.2 mm of play per side and each hub reaches about 0.45 mm into its hole. Outside that range change `HORN` in `gen_slab.py` and run it again.
- **Check 2, wheel:** with the wheel pushed on, measure the gap between the plate and the nearest roller. It is drawn as 2.5 mm; at least 1 mm is needed.

## You also need

- From the Hiwonder kit: 4 motors in their gear housings, with their leads, 4 wheels with couplings, 8 M3 x 25 screws and 8 nuts, plus 4 M3 x 19 screws with locking nuts for the motors' end tabs. The metal frame is not used
- From CyberBrick: 2 receiver boards, each with its chip, 2 battery packs (7.4 V), 2 switches, the charger, and leads with the small two-pin SH1.0 plug
- 2 MG90S servos that turn 180 degrees (not the continuous kind), with their horns and small screws
- 10 M3 x 10 screws (6 tray, 4 servo frames), 4 M3 x 6 screws (arms), 4 M3 x 8 screws (covers), thin zip ties, up to 2.5 mm wide (four of them at least 120 mm long), thin felt or foam tape

**No Pico and no other ESP32.** The chip on each CyberBrick board is an ESP32-C3. The front board runs the web page, the front
wheels and both servos; the back board follows it over Wi-Fi, so no wire joins the two halves.

**Do not run the boards from four AA cells:** Bambu Lab lists 7.4 to 12.6 V for them, and four AAs give about 6 V or less. **Never join
the two packs together:** one pack per board. The motors are rated 6 V, so the program never gives them more than 70% of a full pack.

## Wire it

| Board | Socket | Goes to |
|---|---|---|
| Front | M1 / M2 | Front left / front right motor |
| Front | S1 / S2 | Left / right flip servo (V in the middle, G and S as printed on the board) |
| Front | Battery | Switch, then the first pack |
| Back | M1 / M2 | Back left / back right motor |
| Back | Battery | Switch, then the second pack |

The leads on the Hiwonder motors end in a white plug that looks like a 2.0 mm type, too big for the small M1 and M2 sockets (SH1.0). Do not force it. Cut
each CyberBrick motor cable in half, cut the plug off each motor lead, and join them wire to wire: solder and heat-shrink, or small splice
connectors. Which wire goes to which does not matter: the set-up page can reverse a motor. Keep
the red and black battery wires as they are.

## Build

1. **Chips first.** With the battery off, plug one chip into the computer: `cd firmware/slab_demo && ./install-demo.sh front`. Then the other: `./install-demo.sh back`. Mark them. The script first copies what is on the chip to `~/.bot00`, and `./install-demo.sh --restore` puts Bambu Lab's program back.
2. Bolt two motors inside each side plate, long ends toward the middle. Leave the servos out for now: they would cover the two middle screws of the next step.
3. Screw the tray onto the six blocks: it is what joins the two sides ([picture](frame.png)), so tighten all six M3 x 10 screws well, not longer ones: the motors are right below. The tray's two square posts go in front ([picture](tray_mount.png)). Start with the two middle screws. They sit just under the servo shelf, so use a thin driver, 4 mm or less, and tilt its handle about 10 degrees toward the middle of the robot. Stand the two packs on edge under its spine, end to end, and tie each one with two zip ties through the slots. Tie the switches on top, and the boards at the back on their three ribs.
4. Now push each servo in from inside, horn off, shaft outward. Screw on its outside frame and its two small screws before you fit the second servo.
5. Fit the wheels so that, **seen from above, the rollers of all four point toward the middle** (an X), as in [this picture](wheels.png). The two wheels on one side are never the same kind.
6. Stand the robot on a box with the wheels free. Switch both boards on, join the Wi-Fi `bot00` (password `wakeywakey`), open `http://192.168.4.1/setup` and follow both steps on that page. The servo horns end up pointing straight down.
7. Screw the four arms onto the back of the cradle. Put felt on the arms and on the two posts of the tray, where they touch the phone.
8. With the servos at Upright and the horns pointing straight down, lower the cradle over them, screen side to the front, its hinge arms **outside** the horns ([picture](cradle_mount.png)). Spread the arms a little: each horn's hub reaches about 0.5 mm into the round hole. The horn lies flat on the **inside** of the arm, toothed socket toward the servo; it does not go into the slot or the ring ([picture](horn_place.png)). Then put two small screws per side from outside through the slot into the horn. The slot shows the horn's last three holes: use the **last one and the third from the end**. Screws about 6 to 8 mm long, no thicker than 2.2 mm, heads no wider than 4 mm. A small gap can be filled with washers between the arm and the horn.
9. Press Asleep **without the phone**. The cradle should come down onto its two rests without buzzing.

## Put the phone in

1. Cradle down, four back arms turned aside.
2. Lay the phone in face down, camera on the robot's left.
3. Turn the four back arms over the phone and tighten their screws a little. Tug the phone gently before the first flip.

## Covers: two looks from one frame

All covers come off again. **Print them only after the bare frame drives and flips well:** they hide the wiring and make the robot
a little easier to tip. Drawn and checked on a computer, not printed yet.

**Look 1: open frame, bone white top**

![Look 1: awake, asleep, looking down, from behind, covers lifted off](look_1_open_frame.png)

**Look 2: the full design, with a closed black body**

![Look 2: the same views](look_2_full_body.png)

| File | What it is | Colour | Look | Held by |
|---|---|---|---|---|
| `cover_1_top_R6.stl`, 33 g | Top cover over boards and servos, rolls down over the hinge | bone white | 1, 2 | Two snap fingers under the catches behind the servos, two M3 x 8 screws from below at the back |
| `cover_2_phone_lid_R4.stl`, 24 g | Lid over the phone's back | bone white | 1, 2 | Four snap tongues inside the ends of the cradle |
| `cover_3_hatch_R1.stl`, 1 g | Button over the opening for both power switches | dark wine red | 1, 2 | Clicks in; pull it out with two fingernails |
| `cover_4_body_nose_tail_sides_R1.stl`, 22 g | Front deck with nose, tail, two side panels | black | 2 | Nose: two M3 x 8 from below. Tail: the top cover's two screws. Panels hook over the side plates; a bit of tape stops rattling |

- PETG, no supports. Frame and tray in black, cradle in bone white, its arms in dark wine red. File 3 holds cradle and arms together: split it into objects in the slicer to print two colours.
- Use a brim for file 4: tail and side panels stand on edge.
- Order: front deck, side panels, tail and top cover, then the phone and its arms, and the lid last. The lid comes off first when you take the phone out.
- Calculated: 829 g for look 1, 850 g for look 2, 85 mm tall asleep. Servo load 45%. With the phone up they stand a sideways pull of 0.57 and 0.58 g; sliding wheels can pull 0.57 g. **That is hardly any margin: keep sideways driving slow while the phone is up**, or lower the phone first.
- The turning parts pass the top cover with 0.7 mm to spare, so do check 1 before printing cradle and covers.
- The lid covers the phone's rear cameras. The front camera stays free.
- Change them in `gen_covers.py`; it checks both looks through the whole flip.

## Drive

- On another phone or the computer, join `bot00` and open `http://192.168.4.1`. Hold an arrow to move; let go to stop. The robot also stops by itself half a second after it last hears from you, and when the two boards lose each other.
- On the robot's phone, open `http://192.168.4.1/face` before you lay it in. Set Auto-Lock to Never and leave rotation unlocked.
- Press Sleep before you switch off: without power the servos let go and the phone drops.
- **Play the show** runs about 20 seconds of flips, slides and turns. Use the floor, not a table.

Change pins, Wi-Fi name and speeds in `firmware/slab_demo/demo_config.py`; one Pico 2 W or ESP32-S3 with two DRV8833 boards also
works, with the pins listed there. Change sizes at the top of `gen_slab.py` and run it again: it re-checks that nothing touches, all
through the flip. `--release` then saves each changed part under its next revision number; correct the file names in this guide too.

## Concept: two gears, phone face up (no print files yet)

![Concept: asleep with the screen up, awake, looking down, the gears, from behind](concept_gears.png)

`concept_gears.py` keeps the printed side plates, tray, motors and servos. A 20-tooth gear on each servo horn turns a half gear (25 teeth to the full
circle, 8 mm wide) on the cradle, which hangs on its own pins. Checked on a computer from 0 to 120 degrees: nothing touches, the teeth mesh with about
1 degree of play, the servos need 23% of what they can push instead of 45%, and it stands a sideways pull of 0.62 g with the phone up instead of 0.58.
It is 106 mm tall asleep instead of 85.
