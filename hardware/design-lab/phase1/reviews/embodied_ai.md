# Embodied AI review, phase 1

Positions are robot x, y, z in mm. Views are my ray-casts through the models with assumed lens angles (selfie 60° tall, main rear 53°). [M] = from memory, unchecked.

## True of all three

- **Selfie camera** (92 to 98 up). Leaning 25° (A, B), it first sees floor 1.1 m ahead; at 20° (C), 0.55 m; at 15°, 0.35 m. A standing adult's face appears only beyond 1.05, 1.25 and 1.5 m, seen from below. **Use 15 to 18°.**
- **Rear cameras** look down at the robot's own deck; the main lens barely reaches the horizon. Useful for floor texture only.
- **Distance moved is unknown.** Servo commands are not motion, so maps would be guesses. Encoders would still mislead, because tank steering slips the wheels. Simplest fix: a downward optical-flow sensor (PAA5100 class, works 15 to 35 up [M]) plus the phone's gyro. Shiny floors may defeat it.
- **Time.** Use the Pico's clock, exchanging pings with the phone every few seconds. Start and end recordings with a wiggle that gyro, flow and video all see.
- **Power [M], average watts:** Pi 5 6, accelerator 2, SSD 1, lidar 1, small sensors 1, servos 1, phone 4: 16 W. A 200 g bank gives about 31 Wh: **2 hours**. Without the computer and lidar: about 5. Nobody drew a charging dock, which matters more for staying online than any computer.
- **No Jetson** costs little: it draws 7 to 25 W and needs more than 5 V [M]. Use a home server now, a Pi 5 later. NVMe and accelerator compete for the Pi's one PCIe connector [M], so use a USB SSD.

## A, GECKO: learns 10/15

**Works:** clear lidar ring, Pi in free air, forward sensors behind rim windows, belly left free.

**Worst problem:** the cliff sensor (x 56 to 74) sits behind the front axle (x 76). The wheels go over first.

**Changes**
1. Two cliff sensors at (90, ±15, 30), tilted 35° down, reading floor 55 mm ahead of the axle.
2. Flow sensor at (0, 25, 28).
3. Lean 18°.
4. Tilt the radar up 20°.

*Score: sound layout and cooling; dangerous cliff sensor.*

## B, LOTL: learns 7/15

**Works:** the radar behind the gill, 128 to 161 up and tilted up 25°, is the best-aimed people sensor.

**Worst problem:** the robot's own body blocks about 75% of the main rear camera (A 50%, C 55%); the planned SSD blocks more.

**Changes**
1. Power bank and ultrasound occupy the same space (10,800 mm³; the rig does not test this). Move the ultrasound onto the porch.
2. Move the SSD left, beside the Pi.
3. Flow sensor at (0, 50, 28), beside the bank; tilt the front distance sensors 35° down (drawn level).
4. A wider lidar seat: on a 5 mm hoop it will shake, and it costs the handle.

*Score: one excellent sensor position; the rest fills leftover space.*

## C, Magpie: learns 11/15

**Works:** best forward view, slide-out board tray, real computer stack, visible cover for the rear cameras.

**Worst problem:** nothing measures straight ahead. Distance sensors face 45° outward, ultrasound faces backward, and the camera misses the first 0.55 m.

**Changes**
1. Forward distance sensor at (97, 25, 53), level.
2. Tilt both cliff sensors 35° below level, facing forward. Now they look straight down 15 mm ahead of the axle: 40 ms of warning at full speed.
3. Raise the lidar 10 mm; only 2.7 mm of air separates it from the Pi.
4. Flow sensor at (0, 48, 28), beside the bank.

*Score: the only car planned around change, but blind dead ahead.*

## Keep

- **A:** sensors behind rim windows.
- **B:** the high, tilted radar behind a character part.
- **C:** the slide-out rack.

## First month, honestly

1. **Command versus motion:** servo commands, gyro, flow, floor type, slope, battery. No people, so publishable.
2. **Where a small robot gets stuck:** thresholds, rug edges and gaps, with floor-level photos checked before sharing.
3. **Approach and reaction:** consented encounters logging approach, look, touch or retreat. Publish counts, never video.

Room layouts must wait for lidar and flow.
