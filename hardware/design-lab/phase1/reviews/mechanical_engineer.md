# Mechanical engineer, phase 1

**All three:** balance is solved (0.57 to 0.63 g braking margin nose-down; 0.06 today). Torque is enough: about 37% of stall at the downhill wheels on a carpet ramp. Grip is unproven: 0.50 needed, 0.7 assumed. Test a real wheel on a 25 degree board.

`drive.py` treats the phone as fixed, and the rig's phone has square corners. I rounded them to 12 to 14 mm (my estimate) and simulated each holder (friction 0.3 assumed). Phones also stand on their buttons: volume in A and B, **power** in C. Cut a 2.5 mm relief in each floor, placed from the real phone.

## A: GECKO

**Works:** best braking margin. Cradle layers run the strong way. The latch force checks out (about 3.5 N). The liner clamps the iPhone endways.

**Worst problem:** the claws miss a real phone. They reach 3 mm in, where a rounded corner has already dropped about 5 mm. Upward play grows from under 1 mm to 5 to 6 mm, about the lip's height. In hard nose-down stops the phone rocks 10 degrees but stays in.

**Changes**
1. Reshape the claws and the arm's nose as 45 degree faces reaching 5 mm in, touching the corner 4 to 5 mm below the phone's top edge.
2. iPhone rattle: put the liner in the tested model. Hold down the camera end (6.5 mm of lift today) and close the 0.35 mm at the lip with a spring rib.
3. Add a handle near the balance point (x = -4).

**Drives well: 17/20.** Best margins, best carpet obstacles, slowest turning.
**Phone: 11/15.** The only real clamp, but the claws miss.

## B: LOTL

**Works:** best hold in a stop: its 12 mm corner hooks catch rounded corners, and neither phone tipped in simulation. Turns fastest.

**Worst problem:** the gills are levers on the weakest section. They stick out 4 mm past the wheels, so they hit first. The cheeks are 4 mm thick with layers across the bend, and the plug window leaves 12 mm of their 31 mm depth. I estimate 6 to 14 N at the gill cracks one; the car weighs 8.4 N.

**Changes**
1. Make cheeks 6 mm thick around a window 14 mm high. Pull the gills inside the tyres and let them swing back.
2. iPhone rattle: fails the gate. End play is 3.9 mm each side (notes say 3.3), plus 0.5 mm in thickness. Fit a 6 mm end block with a plug hole at the port end and a sprung pad (2 to 4 N, 3 mm travel) at the other.
3. Extend the pillow pad to the floor and make it sprung and captive.

**Drives well: 16/20.** Stable and nimble, but 230 mm wide with fragile parts leading.
**Phone: 10/15.** Safest in a stop; the iPhone slides, and the pillow can be lost.

## C: Magpie

**Works:** lightest, easy to service.

**Worst problem:** the iPhone falls on its face. The rest leans 20 degrees, so on a 25 degree descent the phone leans 5 degrees forward, held by two 1 N thumbs 5 mm up. By hand and in simulation it falls at 0.15 to 0.18 g of braking; the firmware's normal stop is about 0.14 g. In simulation, hitting something there throws it out.

**Changes**
1. Add top-corner hooks like B's, 12 mm in, from 60 mm up. Lean back 25 degrees.
2. iPhone rattle: fails the gate. End play is 3.7 mm each side; slid across, one thumb misses the rounded corner. Move the thumbs to y = +-60 and add a sprung end pad.
3. The largest phone strains the thumbs 1.9%, so they will creep. Limit travel to 8 mm, with a spacer for thin phones.
4. Raise the end panels from 22 to 30 mm: C has the lowest carpet results (18 mm rod, 15 mm step).

**Drives well: 15/20.** Sound car, least clearance.
**Phone: 5/15.** Unsafe with the test phone; nothing holds it when tipped.

## Keep

- **A:** the sprung end wall, printed on its side.
- **B:** fixed top-corner hooks.
- **C:** the slide-out board tray with one gate screw.
