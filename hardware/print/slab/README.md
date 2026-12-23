# Tacet Slab: prototype on mecanum wheels

One question to answer: does a phone that flips up and down work on a small body with four mecanum wheels? The iPhone 17 Pro Max
(no case) lies face down asleep and stands up awake. A Pico 2 W or an ESP32-S3 drives it from a web page the chip serves itself.

![Slab awake, looking down, asleep, and its insides](slab.png)

**Status: drawn and checked on a computer. Nothing has been printed, wired or driven.** Motor, wheel and servo sizes are common
or listed ones, not measured from your parts.

| | Calculated |
|---|---|
| Asleep / looking down / awake | 85 / 166 / 176 mm tall |
| Length x width | 189 x 169 mm |
| Weight with phone | about 920 g |
| Tips over at | 37 degrees or more, in every pose |
| Load on the flip servos | 39% of what two MG90S can push at 4.8 V |

## Print

PETG, 0.2 mm layers, 3 walls, 15% infill, no supports, 100% scale, as each file opens.

| Order | File | What it is |
|---|---|---|
| 1 | `slab_test_first.stl` | Fit test, about 8 g: a piece of motor wall, one servo bracket, one arm |
| 2 | `slab_plate_1.stl` | Body, deck, board tray, two servo brackets, two latches (175 g at most) |
| 3 | `slab_plate_2.stl` | Phone tray and rear cover (86 g at most) |

Check with the test print, before the big plates:

- **Motor:** its shaft goes through the round opening and an M3 screw passes both long slots and the motor. Push the wheel on: it must turn without rubbing the wall.
- **Servo:** the MG90S drops into the bracket and its two screw tabs lie flat on the wall.
- **Arm:** the hub of the servo horn goes in the round hole, and two of the horn's small holes line up with the slot.
- **A motor with a shaft on both sides:** the inner one would hit the battery. Cut it off.

## You also need

- 4 motors and 4 wheels from the Hiwonder kit, 2 MG90S servos that turn 180 degrees (not the continuous kind)
- 2 dual motor driver boards: DRV8833, or L9110S, or TB6612 with its PWM pins tied to 3.3 V
- A Pico 2 W **or** an ESP32-S3 board up to 84 mm long. The Waveshare servo board is not used
- The 18650 UPS, **only after a meter shows 4.9 to 5.2 V at its output**
- A capacitor of 470 µF or more (10 V or higher), and a switch for 3 A or more (the cut-out is 13.4 x 8.8 mm)
- M3 screws: 8 of 25 mm with nuts (motors), 4 of 12 mm (cover), 2 of 10 mm (front of the deck), 4 of 10 mm with nuts (brackets), 2 of 8 mm (latches); the small screws packed with the servos; two 6 mm straps or zip ties

## Wire it

| Signal | Pico 2 W | ESP32-S3 |
|---|---|---|
| Front left motor, IN1 and IN2 | GP2, GP3 | 4, 5 |
| Front right motor | GP4, GP5 | 6, 7 |
| Back left motor | GP6, GP7 | 15, 16 |
| Back right motor | GP8, GP9 | 17, 18 |
| Left flip servo, signal | GP14 | 8 |
| Right flip servo, signal | GP15 | 9 |

- **5 V:** UPS+ through the switch to the motor supply of both drivers, the red wire of both servos, and VSYS on the Pico (the 5V pin on an ESP32-S3).
- **Ground:** UPS−, both drivers, both servos and the chip all joined together.
- **Capacitor:** across 5 V and ground, near the drivers. The stripe goes to ground.
- **DRV8833:** its sleep pin (SLP, EEP or nSLEEP) goes to 3.3 V, or the motors stay off.
- Switch the battery off while the chip is plugged into the computer.

## Build

1. Put the program on the chip first, over USB: `cd firmware/slab_demo && ./install-demo.sh`. It keeps the program already on the chip; `./install-demo.sh --restore` puts it back. An ESP32-S3 needs MicroPython on it first.
2. Screw the motors inside the body, shafts out, long ends toward the middle. Fit the wheels so that, **seen from above, the rollers of all four point toward the middle** (an X).
3. Lay the UPS between the motors, socket at the rear window. Strap it down. Tie the boards to the tray, lay it on the front motors, wire everything.
4. Screw a servo into each bracket with its shaft outward and nearer the front. Bolt the brackets loosely under the deck's round holes, then screw the front of the deck on.
5. Stand the robot on a box. Switch on, join the Wi-Fi `bot00` (password `wakeywakey`), open `http://192.168.4.1/setup` and follow both steps on that page. The servo horns end up pointing straight down.
6. With the servos at Upright, lower the tray over them, arms outside the horns. Slide the brackets until horn and arm touch, tighten them, and put two small screws through each arm's slot into the horn.
7. Press Asleep **without the phone**. The tray should lie down level, just above the deck, without buzzing. Then screw on the rear cover.
8. Put the phone in: lower long edge under the lip, camera in its window, then turn both latches over the glass.

## Drive

- On another phone or the computer, join `bot00` and open `http://192.168.4.1`. Hold an arrow to move; let go to stop. The robot also stops by itself half a second after it last hears from you.
- On the robot's phone, join `bot00` too and open `http://192.168.4.1/face`. Set Auto-Lock to Never and leave rotation unlocked.
- Press Sleep before you switch off: without power the servos let go and the phone drops onto the deck.
- **Play the show** runs about 20 seconds of flips, slides and turns. Use the floor, not a table.

Change pins, Wi-Fi name and speeds in `firmware/slab_demo/demo_config.py`. Change sizes at the top of `gen_slab.py` and run it again: it re-checks that nothing touches, all through the flip.
