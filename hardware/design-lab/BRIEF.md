# bot00: design brief, second edition

bot00 is a small robot whose brain, face, eyes, ears and voice are a phone. It needs a body. The body is a **platform from which an AI model can interact with people and the world around it, and learn from what happens**. This stage proves that concept.

The first edition fixed four wheels, tank steering and a list of features. Three teams obeyed it and drew the same car three times. This edition fixes the purpose and leaves the form to you.

## What it must do to people

Someone who sees it should want to know what it is, what it can do and what it will do next. It should make them imagine things.

Think about how different R2-D2, C-3PO and the slab robot from Interstellar look, and that each one's form comes from what it does. One wins you with interaction and character, one with humour and a form nobody expected, one with voice and movement. That is the standard. Do not copy them or any other existing robot, toy or character: take the lesson, not the look.

- **Character comes from form, movement, timing, sound and behaviour.** Never from costume.
- **No fake ears, tails, gills, wings, beaks or other animal parts. No stuck-on handles. No decoration.** Every part does a job. If a part were removed and nothing stopped working, remove it.
- It can be picked up by its own body.

## What is free

Everything not listed under "What is fixed". In particular:

- **How it moves:** tracks, two wheels, three, four, six, wheels of any size, a ball, legs, legs that are wheels, rolling its whole body, sliding, tilting, something new. Across the nine concepts of round 1, at least one uses 4 to 6 wheels, at least one uses tracks, and at least one is a thin body much smaller than the phone.
- **The body:** thin, tall, flat, split, folding, a frame, a ring, a single slab. It may be much smaller than the phone, with the phone sticking out at the sides or the top. It may be almost nothing but the phone.
- **The phone:** upright, sideways, or able to turn, tilt, rise or lie down. It may be part of the structure.
- **What else moves.** The servo board drives 16 motors. The first cars used four. A robot that can nod, lean, rise, turn its face without turning its body, point, push or change shape can say far more, and learn far more.
- Colours, materials, proportions, posture.

## What is fixed

- **The phone.** Must take an iPhone 17 Pro Max (78 x 163.4 x 8.75 mm, 233 g, the owner's phone) and be adjustable or sized for one up to 84 x 170 x 21 mm, 35 mm deep in the upper third where the cameras are, 326 g. It is held firmly, without magnets, and goes in and out with one hand. The screen, the selfie camera and the rear cameras stay clear and the charging port can be reached.
- **Ground.** Medium-pile carpet and wooden floors, over a pencil (8 mm), and up and down a 25 degree ramp with the iPhone aboard.
- **Electronics.** A Pico 2 W on a Waveshare servo board (65 x 56 mm, 16 servo outputs, 5 V, 3 A in total) and a 4 x AA holder (58 x 62 x 16 mm, 105 g with cells). Either may be placed anywhere, or the battery replaced by a small USB power bank.
- **Motors.** On hand: four FS90R continuous servos (23 x 12.5 x 22 mm, 10 g, 1.3 kg cm stall, 110 rpm, no position feedback) with 60 mm wheels; some N20 gear motors, which need a small driver board; Bambu CyberBrick kits. You may add up to **six** ordinary small servos (SG90 or MG90S class, 23 x 12.5 x 22 mm, about 1.8 kg cm, 180 degrees, a few dollars each) and other cheap common parts: bearings, rubber bands or O-rings, springs, steel rod, M3 screws. List every part to buy, about $40 at most.
- **Making it.** Bambu P1S (250 mm usable), PETG; soft TPU is allowed for tyres, tracks or bumpers. No supports. Printed LEGO studs fit real LEGO (sizes in `kit.py`); printed LEGO sockets do not.
- **Growing.** A place for LEGO studs, and for later sensors (distance, 60 GHz radar, lidar, ultrasound), a Raspberry Pi 5 and storage. Cables with plugs on (9 mm) can get from each motor to the board and through the middle of any plate.
- **Safe to touch.** No sharp tips, no finger-crushing joints, no small parts that come off.

Privacy is out of scope until the concept is proven.

## The two questions every robot must answer

1. **What does it do that makes someone lean in?** Describe ten seconds with a person: what it does, what they do, what it does back.
2. **What does it learn by doing that?** Name what it tries, what it senses with today's phone (camera, microphone, motion sensors, touch screen), and what it would do differently the next time.
