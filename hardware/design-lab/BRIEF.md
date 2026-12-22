# bot00: design brief, fourth edition. One quick robot that hides and seeks, with the phone in your hand

bot00 is a small robot with its own camera, and a phone that is its face and voice. A person can hold the phone while the body travels about. The owner's goal: **build robots that win at hide-and-seek**, against people and against other bots, in an ordinary home.

It is still a proof of concept for something bigger: an AI that interacts with people and the world around it and learns from what happens. Hide-and-seek is a perfect test of that. It needs moving, seeing, guessing what someone else can see, patience and humour, and every game ends with a result the AI can learn from.

## The mission

In the owner's words: "i would like for the robot to be able to play hider or seeker. also it should move pretty quickly. and we could use a small camera connected to the cpu to give it a lighter device to lift and peek, etc." And: "we could also assume that with the onboard camera, the phone could be held by a human while the body travels around hiding and seeking."

- **One robot plays both roles**, hider or seeker, and changes role by itself: nothing swapped or refitted.
- **Quick:** at least 1.0 m/s on a wood floor on its own battery, three times the robots of round 2, and still able to creep slowly and quietly. It stops from full speed without tipping, slows itself near feet, furniture and stairs, and cannot hurt an ankle.
- **A small camera** does the lifting and peeking, on a short, simple, sturdy carrier. **Its cable is 10 cm long and fixed**, so the lens stays within 10 cm of cable from its processor board, bends and slack included: about 80 mm of real reach. The owner finds a motorised measuring tape awkward: no tapes, reels or long masts.
- **The phone is in a person's hand.** The body works without it. Design the body for its job, not around a phone. Letting the phone ride along is allowed as an extra if it costs the hunt nothing; say so either way. If it rides, the owner prefers it sideways, low, and tilting from the middle of the robot, not folding up tall at one end, where it could tip the robot over.

It must be able to:
1. **Look under** tables, beds and sofas from outside, and drive under what it fits under.
2. **Peek round** an open door, a door frame or a corner, showing as little of itself as it can.
3. **Push open a door that is already ajar**, gently, and get through. It never has to work a handle or a latch.
4. Cross a home to do it: wood, medium carpet, door strips, a pencil (8 mm), and ramps up to 25 degrees.

It does not have to carry or move objects.

What wins:
- **A hider** gets into places people do not expect, fits low or narrow gaps, shows no light, keeps silent (servos whine: it must hold its position with the motors off), can see out without being seen, and may slip to a new place when the seeker's back is turned.
- **A seeker** covers rooms quickly, sees low and high, looks behind and under things without driving round all of them, notices a foot, a giggle or a glow, remembers where it has looked, and guesses where you will hide next time.

Today's app already plays one half: a person hides the phone, it stays silent and gives a whistle now and then. It cannot yet hide itself or seek.

## What makes people love it

- **The phone in your hand is half of the game.** Say what the holder sees, hears and does, in each role, and why it is fun and fair. When the robot hides from the holder, the phone must not give it away; when it hunts the holder, the phone could. Others in the room should be able to enjoy it too.
- With no screen on board, the body must show what it is thinking by how it moves and where it looks.
- **Character comes from form, movement, timing, sound and behaviour.** Never costume: no fake ears, tails, gills, wings or beaks, no stuck-on handles, no decoration. If a part can come off and nothing stops working, it goes.
- Seeing it peek round a door, or finding it under your bed, should be a moment people tell others about.
- Do not copy existing robots, toys or film characters.

## What is free

How it moves (tracks, wheels of any number and size, rings, legs, anything), its shape and size, what carries the camera, what else moves, colours and materials. You may start from any earlier robot in `round1/` and `round2/`, your own or another team's, combine them, or start again. Credit what you use. The three teams' robots must not look alike or move alike: keep your own idea strong rather than averaging the three.

## What is fixed

- **The phone** talks to the body by Wi-Fi and may be in another room. The body must not depend on it from moment to moment: reflexes (stop, duck, freeze, do not fall down stairs) run on board, and if the link drops it stops, waits, and makes itself easy to find. If a phone does ride along: an iPhone 17 Pro Max is 78 x 163.4 x 8.75 mm, 233 g, held without magnets.
- **Electronics.** A Pico 2 W on a Waveshare servo board (65 x 56 mm, 16 servo outputs, 5 V, 3 A in total). A 4 x AA holder (58 x 62 x 16 mm, 105 g with cells) or another common, safe battery that you name, price and place, with a clear way to charge it.
- **The small camera.** A thumb-sized Wi-Fi camera board (XIAO ESP32S3 Sense class, 21 x 17.5 x 15 mm, 5 V, with the lens module on its 10 cm cable, the board fixed in the body, about 140 mA on average and 340 mA at peaks, microphone on board). It has its own processor and radio, because the Pico 2 W is short of memory and speed for useful video. It needs two power wires. Frame rate, delay, warmth and view in dim light are **not yet measured**. Assume a lens of about 60 degrees in all (half angle 30); wider lenses exist and must be named and priced. `kit.camera_board()` draws it.
- **Drive motors.** The FS90R servos on hand reach only 0.35 m/s, so the drive becomes **N20 geared motors with encoders**, on DRV8833-class drivers (two motors each) fed straight from the battery, not through the servo board. At 6 V, high-power N20: 30:1 gives 1000 rpm and 0.57 kg cm stall; 50:1 gives 590 rpm and 0.86; about 75:1 scales to 400 rpm and 1.4; all 1.6 A stalled. Four NiMH cells give 4.8 V: take 80% of those figures. Example: four at 75:1 on 60 mm wheels do about 1.0 m/s. Encoders count wheel turns, so the robot knows how far it has gone. The owner has some N20 motors, ratio unknown. `kit.n20()` and `kit.motor_driver()` draw them.
- **Small servos** for the camera and other moves: up to six, SG90 or MG90S class (about 1.8 kg cm, 180 degrees). Trust any motor or servo to 40% of its stall torque.
- **Sensors and voice on board.** Expect to need a motion sensor, one or more distance sensors facing forward and down (stairs), and a small loudspeaker with amplifier for its whistle and noises. Cheap common parts are fine: bearings, O-rings, springs, rod, a small LED light.
- **Cost.** List everything to buy with rough prices, camera and motors included, about $80 in all at most. Say which prices are guesses.
- **The door needs 4 N of push** (figure accepted by the owner). A light robot pushes weakly: with grip 0.7, 4 N needs about 580 g on driven wheels. Solve this honestly: grippier tyres, weight that does another job, pushing at the door's free edge.
- **Making it.** Bambu P1S (250 mm usable), PETG, and TPU for tyres, tracks and bumpers. No supports. A clear way to wire it and to change the battery.
- **Growing.** Some LEGO studs (sizes in `kit.py`; printed sockets do not work), and a place for one or two later sensors. A Raspberry Pi 5 is no longer expected on board. The hunt comes first: do not grow the robot to make room.
- **Safe to touch.** No sharp tips, no finger traps, nothing small that comes off, and it cannot hurt a pet or tip itself down on someone's fingers.

Privacy is out of scope until the concept is proven.

## What the phone does

The app is a web page in Safari: screen with two eyes, voice, microphone, touch, motion sensors, and the way to the cloud AI. It shows or hides what the robot sees. The robot's own camera replaces the phone's cameras.

## Useful sizes

**Hiding spaces are 125 mm high** (the owner's figure, replacing 100 mm). With 5 mm to spare, a robot that goes under is at most 120 mm high in its lowest posture, and must still clear it when a wheel rolls over a pencil. Use the height where it helps (bigger wheels, room for wiring, a place for the phone to ride); lower still opens more hiding places. Gaps under sofas and tables are not known.

## What it must learn

Say what your robot gets better at from game to game, how it knows the result by itself, and what it changes next time. Cloud AI takes a second or more to answer, so reflexes (stop, duck, freeze) run on the robot itself.
