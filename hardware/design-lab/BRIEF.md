# bot00: design brief, third edition. Win at hide-and-seek

bot00 is a small robot whose brain, face, eyes, ears and voice are a phone. The owner's goal now: **build robots that win at hide-and-seek**, against people and against other bots, in an ordinary home.

It is still a proof of concept for something bigger: an AI that interacts with people and the world around it and learns from what happens. Hide-and-seek is a perfect test of that. It needs moving, seeing, guessing what someone else can see, patience and humour, and every game ends with a result the AI can learn from.

## The mission

A robot must be able to **hide**, or to **search** for people and bots that are hiding, or both.

It must be able to:
1. **Look under** tables, beds and sofas from outside, and drive under what it fits under.
2. **Peek round** an open door, a door frame or a corner, showing as little of itself as it can.
3. **Push open a door that is already ajar**, gently, and get through. It never has to work a handle or a latch.
4. Cross a home to do it: wood, medium carpet, door strips, a pencil (8 mm), and ramps up to 25 degrees with an iPhone 17 Pro Max aboard.

It does not have to carry or move objects.

What wins:
- **A hider** gets into places people do not expect, fits low or narrow gaps, turns its screen away or dark, keeps silent (servos whine: it must hold its position with the motors off), can see out without being seen, and may slip to a new place when the seeker's back is turned.
- **A seeker** covers rooms quickly, sees low and high, looks behind and under things without driving round all of them, notices a foot, a giggle or a glow, remembers where it has looked, and guesses where you will hide next time.

Today's app already plays one half: a person hides the phone, it stays silent and gives a whistle now and then. It cannot yet hide itself or seek.

## What makes people love it

- **Character comes from form, movement, timing, sound and behaviour.** Never costume: no fake ears, tails, gills, wings or beaks, no stuck-on handles, no decoration. If a part can come off and nothing stops working, it goes.
- Seeing it peek round a door, or finding it under your bed, should be a moment people tell others about.
- Do not copy existing robots, toys or film characters.

## What is free

How it moves (tracks, wheels of any number and size, rings, legs, anything), its shape and size, how the phone sits and whether it turns, tilts, rises or lies flat, what else moves, colours and materials. You may start from any of the nine concepts of round 1 (`round1/`), your own or another team's, combine them, or start again. Credit what you use. The three teams' robots must not look alike or move alike.

## What is fixed

- **The phone.** An iPhone 17 Pro Max (78 x 163.4 x 8.75 mm, 233 g; the owner's phone), and adjustable or sized for one up to 84 x 170 x 21 mm, 35 mm deep in the upper third where the cameras are, 326 g. Held firmly without magnets, also when the robot falls over; in and out with one hand; charging port reachable. The selfie camera and the rear cameras each keep a clear view in the postures that use them.
- **Electronics.** A Pico 2 W on a Waveshare servo board (65 x 56 mm, 16 servo outputs, 5 V, 3 A in total) and a 4 x AA holder (58 x 62 x 16 mm, 105 g with cells), or a small USB power bank instead.
- **Motors.** On hand: four FS90R continuous servos (23 x 12.5 x 22 mm, 10 g, 1.3 kg cm stall, 110 rpm, no position feedback) with 60 mm wheels; some N20 gear motors, which need a small driver board; Bambu CyberBrick kits. You may add up to six small servos (SG90 or MG90S class, about 1.8 kg cm, 180 degrees). Trust any servo to 40% of its stall torque, not more. Cheap common parts are fine: bearings, O-rings, springs, rod, a mirror, a small LED light, a distance sensor. List what to buy, about $40 at most.
- **Making it.** Bambu P1S (250 mm usable), PETG, and TPU for tyres, tracks and bumpers. No supports. A clear way to wire it and to change the battery.
- **Growing.** Some LEGO studs (sizes in `kit.py`; printed sockets do not work), and room for later sensors (distance, 60 GHz radar, lidar, ultrasound), a Raspberry Pi 5 and storage. The hunt comes first: do not grow the robot to make room.
- **Safe to touch.** No sharp tips, no finger traps, nothing small that comes off, and it cannot hurt a pet or tip itself down on someone's fingers.

Privacy is out of scope until the concept is proven.

## What the phone can do today

The app is a web page in Safari. It has: one camera at a time (selfie, or a rear lens), microphone, loudspeaker, motion sensors, touch, and a screen that can go black. It has no lidar and no exact position. The rear light may be switchable from a web page: treat that as unproven. A robot that needs something more must say so and say what it costs.

## Useful sizes

**The gap under the bed is 100 mm** (confirmed by the owner). With 5 mm to spare, a robot that goes under it is at most 95 mm high in its lowest posture, phone included. Gaps under sofas and tables are not known. Our phone alone is 78 mm wide on its long edge and 9 mm thick lying flat.

## What it must learn

Say what your robot gets better at from game to game, how it knows the result by itself, and what it changes next time. Cloud AI takes a second or more to answer, so reflexes (stop, duck, freeze) run on the phone and the Pico.
