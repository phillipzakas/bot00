# Tacet Slab: prototype on mecanum wheels

One question to answer: does a phone that flips up and down work on a small body with four mecanum wheels? Two CyberBrick
receiver boards drive it. The cradle rests down when it is empty. You lay the iPhone 17 Pro Max (no case) in face down and turn four
small arms over its back; four more hold the front.

![Loading the phone, awake, looking down, and from behind](slab.png)

**Status: drawn and checked on a computer. Nothing has been printed, wired or driven.** The battery and the board are measured.
Motor, wheel and servo sizes are common or listed ones.

| | Calculated |
|---|---|
| Printed plastic | 67 g at most (the first version: 261 g) |
| Asleep / looking down / awake | 82 / 164 / 174 mm tall |
| Body width, across the side plates | 74 mm (was 94) |
| Across the wheels | 142 mm |
| Overall length x width | 190 x 169 mm; the phone sets the width |
| Weight with phone | about 750 g |
| Tips over at | 38 degrees or more, in every pose |
| Pushed sideways, phone up | stands up to about 0.6 g; locked wheels on rubber can pull about 0.57 g |
| Load on the flip servos | 38% of what two MG90S can push at 4.8 V |

**Why not narrower than 74 mm:** any closer together and a sideways slide that stops dead could tip it with the phone up, and the
battery packs would no longer fit between the motors. The program also limits sideways speed to 60% while the phone is up, so that a
door strip should not trip it. Thick carpet can still catch the wheels: try sideways on a hard floor first.

## Print

PETG, 0.2 mm layers, 3 walls, 25% infill, no supports, 100% scale, as each file opens.

| Order | File | What it is |
|---|---|---|
| 1 | `slab_1_left_side.stl` | Left side plate, 16 g. Try your motor, wheel and servo in it before you print the rest |
| 2 | `slab_2_right_side_and_tray.stl` | Right side plate and the tray, 33 g |
| 3 | `slab_3_phone_cradle.stl` | Cradle and eight turning arms, 18 g |

Try in the left side plate:

- **Motor:** on the inside, shaft out through the round opening. An M3 screw must pass both long slots and the motor.
- **Wheel:** on the shaft it must turn without rubbing the plate.
- **Servo:** an MG90S goes in from the outside, shaft out and nearer the front, until its two tabs lie flat.
- **A motor with a shaft on both sides:** the inner end points at the middle, where there is little room. Cut it off.

## You also need

- From the Hiwonder kit: 4 motors in their yellow gear housings, 4 wheels with couplings, 8 M3 x 25 screws and 8 nuts. The metal frame is not used
- From CyberBrick: 2 receiver boards, each with its chip, 2 battery packs (7.4 V), 2 switches, the charger, and leads with the small two-pin SH1.0 plug
- 2 MG90S servos that turn 180 degrees (not the continuous kind), with their horns and small screws
- 6 M3 x 10 screws (tray), 8 M3 x 6 screws (arms), thin zip ties (two of them at least 200 mm long), thin felt or foam tape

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

Solder a lead with an SH1.0 plug to each motor. Which wire goes where does not matter: the set-up page can reverse a motor. Keep
the red and black battery wires as they are.

## Build

1. **Chips first.** With the battery off, plug one chip into the computer: `cd firmware/slab_demo && ./install-demo.sh front`. Then the other: `./install-demo.sh back`. Mark them. The script first copies what is on the chip to `~/.bot00`, and `./install-demo.sh --restore` puts Bambu Lab's program back.
2. Bolt two motors inside each side plate, long ends toward the middle. Screw a servo into each plate from outside.
3. Screw the tray onto the six blocks. Stack the two packs flat, one under the other, and tie them under its spine with two long ties that run front to back. They sit between the motors with about 1 mm to spare on each side, so lead the motor wires up through the middle opening, not past the packs. Tie the boards and switches on top at the back.
4. Fit the wheels so that, **seen from above, the rollers of all four point toward the middle** (an X).
5. Stand the robot on a box with the wheels free. Switch both boards on, join the Wi-Fi `bot00` (password `wakeywakey`), open `http://192.168.4.1/setup` and follow both steps on that page. The servo horns end up pointing straight down.
6. Screw the eight arms onto the cradle, the four on the screen side turned inward. Put felt on the arms and on the two posts of the tray, where they touch the phone.
7. With the servos at Upright, bring the cradle down over them, its hinge arms outside the horns. Put two small screws through each slot into the horn. A small gap can be filled with washers behind the servo's tabs.
8. Press Asleep **without the phone**. The cradle should come down onto its two rests without buzzing.

## Put the phone in

1. Cradle down, four back arms turned aside.
2. Lay the phone in face down, camera on the robot's left.
3. Turn the four back arms over the phone and tighten their screws a little. Tug the phone gently before the first flip.

## Drive

- On another phone or the computer, join `bot00` and open `http://192.168.4.1`. Hold an arrow to move; let go to stop. The robot also stops by itself half a second after it last hears from you, and when the two boards lose each other.
- On the robot's phone, open `http://192.168.4.1/face` before you lay it in. Set Auto-Lock to Never and leave rotation unlocked.
- Press Sleep before you switch off: without power the servos let go and the phone drops.
- **Play the show** runs about 20 seconds of flips, slides and turns. Use the floor, not a table.

Change pins, Wi-Fi name and speeds in `firmware/slab_demo/demo_config.py`; one Pico 2 W or ESP32-S3 with two DRV8833 boards also
works, with the pins listed there. Change sizes at the top of `gen_slab.py` and run it again: it re-checks that nothing touches, all
through the flip.
