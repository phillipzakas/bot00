# Would it work? Mechanical review

Hand sums from the teams' geometry with the 233 g iPhone (stall: FS90R 1.3 kg cm, MG90S 1.8), plus one small simulation of the ring robots meeting a pencil. Friction and belt losses are not measured. I trust a servo to about 40% of stall. Part and print counts are estimates.

None is impossible; none works exactly as drawn. All nine: **works with changes**.

## Team A

**Stroll.** Moves 12/20, build 8/15
- Checked: it holds 11.8° unaided, but with the face swung right over; a 5° slope already tilts it 25°. Rocking 1.5 s. Ramp drive 30% of stall. Each stay needs 80% of its servo.
- Pencil: impossible from rest. With a run-up it crosses in simulation, the face swinging about 70°.
- Worst: only one off-centre pinion per ring carries the body, so it wedges.
- Change: two flanged rollers under the keel per ring; stays that lock.
- Phone well protected. About 20 parts, 4 to 5 test prints.

**Gather.** Moves 13/20, build 12/15
- Checked: rising without rubber bands needs grip of 1.2 at 20° (impossible on wood), 0.87 at 30°, 0.5 at 48°. Reaching 0.65 at 20° takes about 570 g of band pull. Lifting torque is fine; ramp drive 16% of stall.
- Worst: lying low, its wheels are 281 mm apart lengthwise and 120 across, so it cannot steer on a ramp.
- Change: widen the wheels to about 170 mm; stop the legs at 30°.
- Phone high and unprotected; tall, it tips sideways at 24°. About 10 simple parts, 2 to 3 test prints, easy wiring.

**Reed.** Moves 14/20, build 7/15
- Checked: cords carry about 0.85 kg at full lean, half of servo stall. But a solid 15 mm TPU core needs 4 to 8 kg cm to bend 32°, and the servos give about 2. At about 10 mm it barely stands by itself.
- Ramp drive 16% of stall.
- Worst: that narrow stiffness window under a heavy phone.
- Change: a replaceable 10 to 12 mm core, tested first; cords further out at the top.
- A fall lands on the phone. About 30 parts, 6 or more test prints, wires through a turning joint.

## Team B

**Deadpan.** Moves 14/20, build 10/15
- Checked: standing, it tips at 12.3°. A dead stop above 0.25 m/s puts it on its face, and it drives at 0.35. Leaning 20° it survives 0.37. Standing up needs 5.9 of 15.6 kg cm: good.
- Ramp 44% of stall before belt friction; turning on carpet while lying, 58%. Turn standing.
- Worst: falling forward at a carpet edge.
- Change: travel leaning 20 to 25°; add belt tensioners.
- Belts stand 5 mm proud of the screen. The slot is 80 mm: an 84 mm phone does not fit. About 15 parts, 3 to 4 test prints.

**Bureau.** Moves 15/20, build 12/15
- Checked: the drawer jams only if one front wheel pushes about three times harder than the other. Ramp drive 21% of stall.
- The front panel clears the foot of the ramp by 0.6 mm. Fully open, the belly hits the ramp's top edge by 2 mm; opened 45 mm, it clears by 1.5.
- Worst: going down drawer-first, 220 g of cabinet weight pushes the drawer shut, and shut it tips at 23°.
- Change: keep the drawer uphill, add a click stop at 45 mm, raise panel and tray 5 mm, lengthen the guides from 28 to 50 mm.
- Phone low, ends guarded. About 9 parts, two big; 2 to 3 test prints; one moving cable.

**Tare.** Moves 12/20, build 9/15
- Checked: it balances up to 165 g. Rolling resistance hides about 3 g on wood, 25 g on carpet. Ramp drive 27% of stall; the tail drags lightly.
- Worst: nothing holds the rings on. Lift the robot and they fall off.
- Change: a third, flanged roller per ring, and real teeth.
- Phone well protected. About 16 parts, 4 test prints.

## Team C

**Heft.** Moves 13/20, build 10/15
- Checked: a tennis ball gives 30° of lean, empty 5°: readable. Error about 3 g on wood, 24 g on carpet. Useful to about 80 g.
- Ramp: body level, the arm servos need 2.5 of about 3.0 kg cm; body swung 45° nose-up, 1.85. Grip needed 0.60 to 0.65.
- Pencil: arm up, the body tumbled right round in simulation; arm down behind, it swung 23°.
- Worst: overloaded arm servos on the ramp.
- Change: gear the arm for force, not travel; arm down when travelling.
- Real axles, phone well protected. About 16 parts, 3 to 4 test prints.

**Customs.** Moves 13/20, build 8/15
- Checked: ramp 30% of stall, turning on carpet 42%, both before belt friction.
- The middle belt hangs 3 mm higher, so on a hard ramp it never touches: "all three belts drive" is false, but unneeded.
- Worst: three belts on plain rollers, without crowns, flanges or tensioners, will walk off.
- Change: add all three.
- Phone wobbles on a one-sided neck; finger nips beside the middle belt. About 25 parts, 6 test prints.

**Dumbwaiter.** Moves 11/20, build 11/15
- Checked: winch 18% of stall, but about 3.5 s, not 2.5. Slider friction takes about 17% of the lift: no jam if the rods are parallel.
- Ramp in reverse: 47% of stall, grip 0.55. Forwards needs 1.0: impossible.
- Worst: raised, it tips at 23°, the longest fall of the nine.
- Change: widen the wheels; crawl when raised.
- About 14 parts, 3 test prints; wires follow the lift.

## Ranking (out of 35)

Bureau 27, Gather 25, Deadpan 24, Heft 23, Dumbwaiter 22, Reed 21, Tare 21, Customs 21, Stroll 20.

## My bet

**Gather, Bureau, Heft.** If the trio should include tracks, take Deadpan for Bureau; little is lost.

Test first: Gather's grip, Bureau's slide, Heft's arm.
