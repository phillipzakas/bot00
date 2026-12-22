# Team B, phase 1: LOTL

## Name and one-line pitch

**LOTL** (from axolotl): a wide, low floor creature whose face is the phone lying on its long side, tucked between the front wheels, with two frilled gills, a round back and a tail hoop.

## Design philosophy

Character first, and the character does the engineering. A phone on its side is a wide face, and a wide face wants a wide, low body: so the wheels go outside the phone, the face sits between the front paws, and the heaviest part rides 68 mm lower than on today's car. Everything a hand touches is mint (gills, tail hoop, tail, pillow); the body is one coral shape; the chassis is dark and disappears. Each character part has a job: the gills are swappable ears and a radar cover, the tail locks the battery, the tail hoop is the handle and the lidar perch, the nose carries the floor sensors.

## What is in the model

- **Chassis** (ink blue, prints deck-down): 172 x 178 mm deck with a rounded nose and a tail stub, a stiffening rim, and four servo brackets copied from the current car (legs, gussets, pilot holes, open-bottom gap). Wheelbase 136, track 214.
- **Skin** (peach, prints flat): 2 mm plate over the whole deck with 186 LEGO studs at the kit's sizes: two shoulders of 5 x 11 beside the back (less four each at a cable passage) and a porch of 4 to 5 rows in front of the face. A low fence stops the battery sliding forward. Plain underside.
- **Head** (coral, one piece, prints standing as it sits, no supports): a trough for the phone's long edge with its floor square to the back rest, a 6.5 mm front lip parallel to the back rest, a 4 mm cheek wall at each end with a window for the charging plug, a hook at each top corner, and a 48 mm wide back rest in the middle only, on two webs. Leans back 25 degrees. Two bosses carry the gills.
- **Gills** x 2 (mint, print flat): three-lobed plates bolted to the cheeks with two M3 each.
- **Pillow** (mint): a saddle that sits over the thin top of the back rest. One way round it is stowed behind the rest (as modelled); flipped, its 12.5 mm pad faces the phone.
- **Back** (coral, prints standing on its rear wall, no supports): an arched shell over the battery (on the skin) and the board (on two rails above it), with a battery door and a USB window in the rear wall. Its mouth is cut parallel to the back rest.
- **Tail hoop** (mint, prints flat): a handle bolted to the back's rear wall, 24 mm of finger room over the back.
- **Tail** (mint, prints flat): a bar on one M3 pivot that hangs across the battery door and the USB window.
- Bought parts: four FS90R and wheels, 4 x AA holder, Pico board. Seven cable passages. Nine future parts.

Rig result: **no problems found by the rig**. 854 g with the heaviest phone, balance point 65 mm up (97 today), tips at 47.7 forward / 44.5 backward / 57.8 sideways degrees, 0.57 g of braking nose-down on the 25 degree ramp, belly 23.8 mm, approach 90, departure 54, crest 55 degrees, 9 pieces on 3 beds, 302 g of PETG.

Grip: all four wheels are driven and carry all the weight, so the ramp needs a tyre friction of 0.47. I expect the kit wheels' rubber tyres to give roughly 0.7 on clean wood and more on carpet (not measured); on dusty wood it will be close. Climbing the ramp on carpet takes 25% of stall torque per wheel. Turning on the spot costs about 0.3 to 0.4 kg cm per wheel by my estimate (the wide track gives the wheels a long lever), under a third of stall.

## How the phone goes in, stays in and comes out

- **In:** one hand, straight down the back rest, like toast into a toaster. Either end first: the back rest is only 48 mm wide, so the camera bump passes beside it on the left or the right.
- **Stays in:** the trough floor carries it, the back rest and the lip hold the bottom edge, the two cheeks stop it sliding sideways, and the two corner hooks stop the top from tipping forward when the car brakes nose-down. Only up is free.
- **Out:** one hand, lift.
- **The rig's phone table for a sideways phone:** the rig moves the phone along the phone's own axes, so its labels turn with the phone. `left` is up out of the trough (the free direction), `right` is down onto the trough floor, `down` and `up_and_out` are toward the two cheeks. Largest phone: stopped within 1 mm every way except up.
- **iPhone 17 Pro Max:** it is 12 mm thinner than the slot. Flip the pillow so its pad faces the phone: the phone is then pressed forward against the lip and hooks with 0.55 mm to spare. I checked this outside the rig with the pillow flipped and the iPhone on the trough floor: no overlap, stopped within 1 mm toward the screen, toward the back and down. It still has 3.3 mm of room toward each cheek.
- The rig's iPhone row (13 mm toward the screen, 3 mm down, 7 mm to one cheek) shows the holder with the pillow stowed, and the rig holds the iPhone 3 mm above the floor and against one cheek because it shares one placement with the largest phone.
- Screen: the lip covers 3.7% of the largest phone's screen along the bottom edge; each hook covers a 12 x 16 mm top corner. The selfie camera is at mid height at one end, clear of both.
- Charging: a 19 x 19 to 28 mm window in each cheek, in line with the port.

## Cables

Seven straight passages down through skin and deck, all clear in the rig:
- one by each wheel, 10 mm, just inboard of each servo's cable end (66, 64 and mirrored);
- centre, 14 mm, at (0, 0): it comes up through the head's base between the two webs, under the leaning back rest, with 15 mm of room to turn back to the board;
- front, 14 mm, on the porch at the middle of the nose;
- rear, 14 mm, in the tail stub.

Servo leads run under the deck to the centre passage and up to the board. The deck and skin are the only plates.

## Room for later

- **Floor-edge and distance sensors (ToF, 2):** under the nose, left and right, looking forward and down: stairs, thresholds, table edges.
- **ToF (1):** rear, on the tail hoop: what is behind when reversing.
- **Ultrasound:** under the porch, looking forward below the nose: glass doors and mirrors that light sensors miss.
- **60 GHz radar:** behind the left gill, 128 to 161 mm up, above the left front wheel, looking forward. The gill is 4 mm of PETG and nothing else is in front. People and pets by their movement and breathing, without a camera.
- **Lidar (LD19):** on the tail hoop at 140 to 174 mm, above the gill tips at 162: a full ring.
- **Raspberry Pi 5:** standing on its long edge beside the back on the left shoulder studs.
- **SSD:** flat on the right shoulder, 10 mm high.
- **Power bank:** under the deck between the brackets as a keel, 200 g at 29 mm height. It lowers the balance point. Clearance with it is 21 mm.
- The four AA and the Pico stay where they are; N20 motors would need new brackets on the same deck.

## Known weaknesses

- **Wide:** 230 mm across the gills, 222 across the wheels (today's car is 156). It passes doors but not narrow chair legs.
- **Still partly a plate on wheels.** The deck is flat and the wheels are bare discs. Wheel arches would make them paws; not done.
- **iPhone side play:** 3.3 mm each way toward the cheeks. It will slide and click on a side slope. No part takes it up yet.
- **The pillow is a loose part** flipped by hand; nothing stops it being lost. A phone between 9 and 21 mm thick gets no exact fit.
- **Rear cameras look back and 25 degrees down.** The lower part of their picture is the robot's own right shoulder, and LEGO built there blocks more. The back and the hoop sit 15 to 25 mm inboard of the lens line.
- **Carried by the hoop it hangs about 50 degrees nose-down** (the hoop is 80 mm behind the balance point); the phone stays in on the lip and hooks. Two hands under the sides between the wheels is the better lift.
- **Head strength:** it prints with layers flat, so the back rest, cheeks and 3 mm hooks are weakest in bending. A drop on a gill or a cheek may crack it.
- **Gills reach 4 mm past the wheels** at 90 to 160 mm height and will touch table legs first.
- **Heavy plates:** chassis 91 g and skin 60 g, both the full size of the car, on two separate beds; 3 beds in all.
- **Battery change:** turn the tail, slide the holder out the back on its leads. The board comes out only after the back is unscrewed (4 screws).
- **Board rails** assume 1.5 mm of bare PCB along both long edges: not checked against the real board.
- **Sideways only.** An upright phone does not fit this head.
- **Power-bank keel** covers the centre passage from below, and the radar shows a few mm past the standard gill.
- Nothing is test-printed; servo and wheel sizes are from the data sheet.

## Not modelled

- Screws, nuts, wires, the battery holder's switch and leads.
- Felt or rubber pads on the trough, lip and pillow.
- The brackets for the lidar, radar, ToF, ultrasound, Pi 5 case and power-bank straps; a wider "radar gill".
- A Jetson Orin Nano: it does not fit beside the back; it would need a larger back shell.
- An end spacer for the iPhone's side play.
- Wheel arches.
