# Team A, phase 1

## Name and one-line pitch

**GECKO.** A low, wide creature with a landscape face: the phone lies on its long side, slung between the four wheels, so no ramp, pencil or hard stop can put it on its face.

## Design philosophy

Terrain first, solved by layout rather than by add-ons. The heaviest part (the phone, 326 g) lies on its side, leans back 25 degrees and sits in the gap between the front and rear tyres, almost exactly over the middle of the wheelbase. The battery and board ride in a pack directly behind it, which also props the back rest. Nothing hangs below the deck except the servos, and nothing reaches past the tyres at either end, so the tyres are the bumpers. Identity comes from the same parts: a wide face, two swept-back ears that are the phone's side walls (the orange one is the latch), a LEGO hood, and a LEGO brick as the battery door.

## Rig numbers (largest phone, 326 g)

| Measure | GECKO | Target |
|---|---|---|
| Mass | 829 g (275 g printed, by the rig's fill factor) | |
| Balance point | x -4.3, y 1.0, 69 mm above the floor | |
| Wheelbase, track | 152, 172 mm | |
| Tips forward / backward / sideways | 49.2 / 46.0 / 50.8 degrees | 40 |
| Braking nose-down on a 25 degree ramp | 0.63 g (nose-up start: 0.52 g) | 0.25 |
| Belly clearance | 23.8 mm (the servo undersides; 37 mm in the middle) | 20 |
| Approach, departure, crest | 90, 90, 51.9 degrees | 35, 35, 30 |
| Torque per wheel on a 25 degree carpet ramp | 0.32 kg cm, 25% of stall at 4.8 V | |
| Largest phone | fits, 0 mm play in all six directions | |
| Cable passages | all seven clear | |
| Print | 7 pieces on 2 beds, no supports | |
| Rig problems | none | |

Our own extra checks (`check_extras.py`, same method as the rig):

- iPhone 17 Pro Max with its liner: no overlap; play 0 toward the screen, the back, the floor and both ends; 0.5 mm up the rest at the port end.
- iPhone 17 Pro Max on board (754 g): tips 51.5 / 47.0 / 51.8 degrees, braking margin 0.72 g.
- Everything in "room for later" on board with the largest phone (1076 g): tips 50.7 / 41.5 / 49.7 degrees, braking 0.69 g, nose-up start 0.38 g.

**Grip (needs 0.47 on the ramp).** All four wheels are driven, so all of the car's weight is on driven tyres: the car climbs if the rubber tyre bands of the FS90R wheels reach 0.47 on the surface. Clean rubber on wood or carpet does; dusty tyres on polished wood may not, and nothing in this design raises grip beyond the stock tyres. On the ramp about 74% of the weight sits on the downhill axle, so those two servos work at about 36% of stall on carpet (our arithmetic, not a rig number).

## What is in the model

- **Chassis** (graphite, prints deck-down): 192 x 136 x 3 mm deck with a 5 mm rim, four servo brackets copied from the current car (legs, gussets, pilot holes, open-bottom gap), axles at x = +-76. M3 clearance holes on the 8 mm grid, seven cable holes, and three windows cut in the front and rear rim for distance sensors under the deck.
- **Stud plate** (green): 207 LEGO studs at the kit's sizes. The hood in front of the face is 6 x 17 studs, less those lost to three cable holes. Flat where the cradle and pack stand.
- **Cradle** (white, prints standing on its left end, 172 mm tall): floor square to the back rest, 6 mm lip parallel to the back rest, 21.6 mm slot, back rest 4 mm thick and 76 mm high. The left end wall is the fixed ear: it has a claw over the phone's top edge and down its front, and a 21 x 20 mm window for the charging plug. The back rest stops 59 mm short of the right end so a camera bump up to 14 mm deep hangs free and the rear cameras see out. A brow along the top of the rest lies on the pack roof and is screwed to it. Two cable tunnels run under its foot. Eight M3 screws come up through the deck into it.
- **Latch arm** (orange, prints lying on its side so the layers run along the spring): the right end wall. A 2.4 mm sprung upright with a pad on the phone's end, a nose over its top edge and an ear tip to pull. Its tongue slides into a pocket under the cradle floor and is held by one M3 screw from below. It is printed bent 1.2 mm inward so it always pushes; the rig model shows it in its loaded (straight) position.
- **Pack** (green, prints on its end): a tube 67 mm wide, open at both sides. Lower cell 16.6 mm high for the 4 x AA holder; shelf with two rails for the board; upper cell 47 mm high; roof at 115 mm with a 6 mm thick front beam for the brow screws; rear wall ("tailgate") with a grid of M3 holes and a 14 mm cable port. Its leaning front wall backs the cradle's rest with 0.2 mm of air. Four countersunk M3 screws through its floor.
- **Roof plate** (orange): 34 studs on top of the pack, with a 14 mm centre hole.
- **iPhone liner** (orange, printed, drawn on the bed only): see below.
- **Bought parts drawn:** four FS90R and wheels, the AA holder, the board, and one LEGO 1 x 4 brick that is the battery door.
- **Colours:** day-gecko green body, white face frame, graphite underneath, orange for everything a hand is meant to touch.

## How the phone goes in, stays in and comes out

The phone lies on its long side, screen forward, port end to the robot's left, camera end to the right, leaning back 25 degrees. Its lower back edge is 51 mm above the floor and the middle of the screen 98 mm.

- **In (one hand):** rest the phone's camera end against the orange pad, push about 3.5 mm toward it, lower the phone into the slot, let go. The arm pushes the phone back under the fixed ear's claw. It is the motion of fitting an AA cell.
- **Stays in:** floor below; back rest behind; lip in front along the whole bottom edge; fixed ear on the left and sprung ear on the right (the side walls the brief asks for); the claw over the top edge and down the front at the left; the arm's nose over the top edge at the right. The rig finds the largest phone stopped within 1 mm in all six directions. The arm's push is about 4 N at rest and about 16 N to release (calculated for PETG at 2 GPa, not tested), so the largest phone would need more than 4 g sideways to free itself.
- **Out (one hand):** push the phone toward the orange ear, lift the left end, take it out. Or pull the orange ear outward.
- **Thinner phones:** the holder is sized for the largest phone, so an iPhone 17 Pro Max alone would have 12 mm of slack toward the screen and 6.5 mm endways (the rig's iPhone numbers show this, because the rig carries the largest phone and the liner cannot be in the model at the same time). What takes up the slack is the **liner**, one printed piece dropped into the slot: a bar fills the slot between the screen and the lip (no higher than the lip), a block fills the gap at the port end and is trapped under the cradle's claw, and the block carries a smaller claw over the iPhone's top corner. The phone still leans on the back rest and stands on the floor, and the same arm clamps it. Checked in `check_extras.py`. One liner fits one phone model.
- **Screen and cameras:** 2.1% of the largest phone's screen is covered (the lip and one claw). The selfie camera is at the right end, clear of the arm. The rear cameras look backward and 25 degrees down past the right side of the pack. The charging plug goes through the window in the left ear.

## Cables

- Seven passages through the chassis and the stud plate, all clear in the rig: centre (13 mm plug), front and rear on the centre line (13 mm), and one beside each servo (10 mm).
- The centre passage also goes through the pack floor and opens into a duct in front of the battery (22 mm wide at its narrowest) that leads out of both open sides of the pack. A servo plug passes; a USB-A plug should use the front or rear passage.
- The pack is open on both sides at board height, so every lead reaches the board without threading. The shelf, the roof and the roof plate each have a centre hole; the tailgate has a 14 mm port.
- Front servo leads run under the deck, inside the rim, to the centre passage. Leads from sensors on the hood can instead pass through the two tunnels under the cradle (10 x 4.5 and 9 x 4.5 mm, servo-plug size).
- The phone's cable leaves through the window in the left ear.

## Room for later

- **Time-of-flight, four spots (13 x 18 mm boards):** two under the front of the hood looking forward through windows in the rim, about 30 mm above the floor (obstacles the phone cannot see below its own chin); one under the hood looking straight down (stair edges and ramp crests); one under the rear rim (reversing).
- **60 GHz mmWave:** standing on the front edge of the hood, facing forward with only its plastic cover in front. Sees people and pets ahead, including breathing and presence through thin furniture fabric.
- **Ultrasound HC-SR04:** on the hood, front right, facing forward. Catches glass doors and mirrors that light-based sensors miss.
- **Lidar LD19:** on the roof plate. Its base is at 119 mm, so its beam (taken as 26 mm above the base, not measured) is about 10 mm above the largest phone's top edge and 3 mm above the ear tips: a full ring. An RPLIDAR C1 overhangs the roof plate by 8 mm front and back and needs an adapter.
- **Raspberry Pi 5:** on the tailgate's M3 grid, in free air, above the rear cable passages. **SSD:** in the pack's upper cell above the board.
- **Power bank (150 x 70 x 16):** crosswise through the pack's lower cell in place of the AA holder, after removing the LEGO door and the two stop screws. It sticks out 28 mm on the left and 55 mm on the right but stays inside the tyres. Nothing stops it sliding sideways yet.
- **Jetson Orin Nano:** does not fit this pack. The pack is one part held by six screws, so a taller, wider pack is the upgrade path.
- The fully loaded balance is in the table above: every tip angle stays over 40 degrees.

## What changed since the last phase and why

First phase. Against the baseline: phone turned on its side and moved from above the front axle to between the wheels (balance point 97 mm down to 69 mm); wheelbase 120 to 152 mm and track 148 to 172 mm; 13 printed pieces down to 7.

## Known weaknesses

- **Low eye line.** The cameras are about 100 mm above the floor. The lean lets the selfie camera see faces, but the robot sees the underside of a room: table tops and counters are out of view, and to a standing adult the face is small and far down.
- **Cameras are off to one side.** The selfie camera is 75 mm right of centre. The rear cameras look down at the floor behind, and part of their view is the right rear deck and tyre.
- **Thin phones need a liner made for that phone.** Without it the iPhone rattles. With it, the iPhone's camera end can still lift 6.5 mm before the arm's nose stops it; only weight and the arm's friction hold that end down.
- **The latch is an untested printed spring.** PETG creeps, so the largest phone left in for weeks may relax the preload. The force numbers are calculated.
- **The cradle is a 172 mm tall print** on a 72 x 102 mm footprint: slow, needs a brim, and a failure wastes 88 g.
- **The pack looks like a box** and its sides are open: electronics on show, pet hair gets in. The tailgate is a plain plate of holes.
- **Width.** 180 mm across the tyres, and a straight charging plug sticks out past the left tyres. It wants a right-angle plug.
- **Tight spots.** 4.6 mm between the cradle's ends and the front tyres. 0.6 mm of headroom over the battery.
- **Battery swap** means pulling a LEGO brick and sliding the holder out to the right; it cannot come out to the left (the tyre is in the way). The holder's size is the brief's, not measured.
- **Hood sensors stand in front of the face** and hide the bottom of the screen from a viewer at floor level.
- **No handle.** It is lifted by the pack roof or the chassis. A lidar on the roof takes the best grip away.
- **With every later item on board** the backward tip angle drops to 41.5 degrees and the nose-up margin to 0.38 g.
- **Front servo leads run under the deck** with no clips modelled.
- **Printed weight is the rig's estimate.** The pack and cradle are thin walls, which print denser than the rig's 65% fill; expect 40 to 60 g more.
- **Tank steering on carpet is not tested.** Track 172 mm on a 152 mm wheelbase is a favourable ratio, but the sideways scrub of four narrow tyres is unknown.
- **Overhangs the rig reports:** 365 mm2 on the pack and 202 mm2 on the cradle, all tops of round holes printed sideways (up to 14 mm across).

## Not modelled

- Screws, nuts and wires; the two battery stop screws (their holes are in the model); the rubber tyre bands.
- The latch arm's bending: the car shows it straight and loaded, the print file is the pre-bent shape.
- The liner in place on the car (it is a printed part on the bed, and `check_extras.py` puts it in the cradle).
- The board's mounting holes: their pattern is not measured, so the rails have no pilot holes.
- The underside of the LEGO brick; any LEGO built on the studs.
- Housings, brackets and adapters for the later sensors, the lidar and the Pi; stops for a power bank.
- Cable clips under the deck; side covers for the pack; a carry handle; any camera privacy cover.
- N20 motors, CyberBrick and ESP32-C5 options: not planned for in this phase.
