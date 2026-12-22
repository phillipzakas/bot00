# Team C, phase 1: Magpie

## Name and one-line pitch

**Magpie.** A wide-eyed collector: the phone lies on its long side as a face between the wheels, a slide-in brain rack rides on its back, and a yellow crest folds over its rear cameras when you want it to stop looking.

## Design philosophy

The robot's job is to learn, so every sensor gets a deliberate place and nothing is glued shut. The heaviest part, the phone, lies sideways and low between the axles: balance stops being the problem, and the height above it is freed for a lidar with a clear ring. Everything the owner will change sits where a hand reaches it: boards on a tray that slides out the back, LEGO in front of the face and on the shoulders, M3 holes between every four studs, a cable hole wherever a wire will want to go. Privacy is a part you can see from across the room, not a setting.

## What is in the model

Eight printed pieces, three beds, no supports. Rig: no problems found.

- **Chassis** (ink blue, 71 g, prints deck-down): 200 x 128 x 3 mm deck with a 5 mm rim, four FS90R brackets copied from the v3 car (same legs, gussets, pilot holes, open-bottom gap) moved out to a 144 mm wheelbase and 164 mm track, plain fascia panels under each end, M3 clearance holes on the 8 mm grid, seven cable holes.
- **Stud deck** (white, 43 g): 2 mm plate with 154 studs: a porch of 5 x 16 in front of the face and two shoulders of 3 x 14 beside the rack. Plain under the cradle and rack. Same holes as the chassis.
- **Face cradle** (teal, 84 g, prints as it stands): 176.8 mm wide for a 170 mm phone (0.4 mm gap and a 3 mm wall at each end). Phone floor square to the back rest, both leaned back 20 degrees. Low fence behind the whole bottom edge, a 54 mm wide centre back rest that stays clear of any camera bump, a second back rest behind the port end, a fixed centre lip parallel to the rest, 14 mm end walls, two buttresses to the deck. The ends hang over the gap between front and rear tyres with a 45 degree relief (4.1 mm from the tyre). Hollowed from below with 45 degree roofs. Held by five M3 from under the deck.
- **Spring thumbs** (yellow, 3 g, prints flat): a bar screwed in front of the fixed lip with a 58 mm leaf spring to each side, ending in a round thumb with a sloped horn. Printed relaxed, 18 mm nearer the back rest than drawn on the robot; on the robot it is drawn flexed open by the largest phone.
- **Crest door** (yellow, 7 g): a 54 x 64 mm flat door on one M3 pivot in the left buttress, 0.8 mm behind the deepest camera bump. Drawn parked behind the rest, its top showing 4 mm above the phone.
- **Brain rack** (blue, 28 g): 84 x 69 x 45 mm open-ended channel. Battery bay 20 mm high on the floor rails, ledges and hold-down beads for a sliding tray above it, diamond vents, four outside pilasters with tapped holes for the roof, a front lip that stops the battery, two gate-screw holes (battery, tray).
- **Board tray** (yellow, 7 g): slides in from the rear on the ledges, stopped at the front, locked by the gate screw behind its handle. Four 3 mm posts for the board, a 28 x 28 mm window under it.
- **Rack roof** (white, 14 g): 84 x 81 mm, 92 studs, M3 holes between them, a 13 mm hole in the centre.
- Bought parts placed: four servos and wheels, the 4 x AA holder in the battery bay, the board on the tray.

Headline numbers (heaviest phone): 808 g, balance point 67 mm up and 3.5 mm behind the middle; tips forward at 48.3, backward at 45.6, sideways at 49.6 degrees; survives 0.60 g braking nose-down on a 25 degree ramp; belly 23.8 mm (37 in the middle); approach and departure 90 degrees; crest 54 degrees; 135 mm tall; climbing 25 degrees on carpet takes 24% of stall torque.

## How the phone goes in, stays in and comes out

- **In:** hold the phone on its long side, camera end to the robot's left, and push its bottom edge down between the back rest and the two yellow horns. The horns are 45 degree ramps 9 mm deep: the phone's edge spreads the thumbs and they snap onto its front face. This works one-handed for phones up to about 12 mm thick (the iPhone with or without a case). A thicker phone needs the yellow bar pulled forward with a finger first.
- **Stays in:** the floor is square to the rest and both lean back 20 degrees, so weight pushes the phone into the corner. Fence and rests stop it backward, the fixed lip and thumbs forward, the end walls sideways, the floor down. Up is the way out.
- **No rattle:** the thumbs take up the slack in thickness. With the iPhone 17 Pro Max each leaf is bent 5.75 mm and presses with about 1 N (PETG, 2.4 x 5 mm leaf, 58.5 mm long); with the largest phone 18 mm, about 3 N, 1.9% strain. These are beam-formula figures, not measured.
- **Out:** lift straight up.
- **Reading the rig's phone section.** For a sideways phone the labels are: `left` = down into the floor, `right` = up (meant to be open), `down` = toward the port end wall, `up_and_out` = toward the camera end wall. The largest phone is stopped at 0 mm in all five closed directions. The iPhone shows 12 mm toward the screen, 7 mm lengthwise and 3 mm to the floor because the rig holds both phones in the same place and sees the thumbs in their open position. In reality it sits on the floor, the thumbs remove the 12 mm, and the 6.6 mm of lengthwise slack is held only by friction (see weaknesses).
- Port: on the right end, 42 mm up, above the 14 mm end wall. Selfie camera: left end of the screen, nothing in front of it. Rear cameras: left end, looking back and 20 degrees down past the rack, which is 81 mm wide so the outer 45 mm of each side is open.

## Cables

All seven passages go through chassis and stud deck; the rig finds none blocked.

- One beside each servo, 10 mm, where the servo lead leaves the case: (64, +-44) front, (-48, +-44) rear.
- Centre, 13 mm, at (0, 0): comes up in the open strip between cradle and rack, through the cradle's base.
- Front end, 13 mm, at (88, 0) on the porch. Rear end, 13 mm, at (-89, 0): comes up inside the rack behind the battery, where the tray stops 15 mm short to leave a chimney to the board.
- Rack floor is open in the middle, the tray has a window, the roof has a 13 mm hole: a cable can run from belly to roof.

## Room for later

Twelve `add_future` items, none touching today's parts.

- **Time-of-flight, corners (4):** on the studs at the four deck corners, 45 degrees outward, 45 to 63 mm above the floor: walls, furniture legs, ankles, pets beside the car.
- **Time-of-flight, cliff (2):** flat under the porch, looking down ahead of the front wheels: stair edges.
- **mmWave radar:** on the porch 46 mm ahead of the face, leaned back with it, 45 to 73 mm up, nothing ahead of it: people and pets in front, breathing at rest. It needs a plain printed nose over it.
- **Ultrasound:** in the rack's rear opening above the cable chimney, looking backward for reversing.
- **Lidar (LD19):** top of the stack on the roof. Its beam is about 145 mm up, 9 mm above the top of the largest phone, so the ring is clear all round.
- **Computer and storage:** Raspberry Pi 5 on an NVMe base on the roof studs, under the lidar. A Jetson Orin Nano (100 x 79 mm) is too big for the 84 x 81 mm roof: it would overhang and narrow the rear cameras' view. Not drawn.
- **Power bank (150 x 70 x 16):** in the belly between the servos, 20.5 to 36.5 mm up, replacing the AA holder.
- **Estimate with all of that fitted** (power bank, Pi, SSD, lidar, small sensors, no AA holder; hand sum, not a rig run): 1046 g, balance point 66.5 mm up, tips 49 forward, 45 backward, 50 sideways. The belly drops to about 19 mm with a sling under the bank and the crest it can straddle to about 29 degrees.

## Known weaknesses

- **Lengthwise slack with the iPhone.** 3.3 mm each end, held by thumb friction only (about 0.6 N). Hard tank turns may walk the phone between the end walls.
- **Nothing holds the phone down.** If the car is turned over or dropped the phone falls out.
- **Thick phones are not one-hand in.** Above about 12 mm the bar has to be pulled.
- **The thumbs are a PETG spring.** Force figures are calculated. A thick phone left in for weeks will relax them.
- **Wider than the wheels.** The cradle ends stand 2.4 mm outside the tyres, 42 to 75 mm up: they touch a wall or door frame first.
- **Front tyre to cradle gap is 4.1 mm.** Carpet fluff or a bent bracket could rub.
- **The cradle is heavy and solid** (84 g by the rig's estimate) and the car needs three beds.
- **Lidar ring depends on the stack.** Without the Pi under it the lidar needs two or three LEGO bricks to see over the phone.
- **Radar hides a strip of the face** (about 8 mm at the bottom centre) from a viewpoint level with the car.
- **Front servo cable holes** overlap the servo case edge by 1 mm seen from above; 9 mm stays clear.
- **Crest door:** covers the rear cameras only, 0.8 to 10 mm behind them, so it blocks the view but is not light-tight. Its closed position was checked by hand, not by the rig.
- **Character:** the rack is a plain box and nothing on the car moves except the wheels and the crest.
- **Unverified fits:** the servo bracket is copied, not test-printed at this deck width; the board's mounting hole pattern is assumed (four corner posts).

## Not modelled

- Screws, nuts, the two gate screws, wiring.
- A detent to hold the crest door open or closed (today: friction of its pivot screw).
- A cover for the selfie camera.
- Tyre grip: all four wheels are driven, so a 25 degree ramp needs a friction of 0.47 from the stock rubber tyre bands. Wider silicone bands would add margin on polished wood.
- The radar's nose cover, the power bank's belly sling, standoffs between Pi and lidar, brackets for the corner sensors.
- A mirrored cradle for phones whose camera end should face right.
- The Jetson Orin Nano.
