# Direction after phase 1

## 1. Verdict

Turning the phone sideways solved balance: ramp braking margin rose from 0.06 g to about 0.6 g. In simulation all three climb, stop and restart at 25 degrees. Nothing is printed yet.

But you built one car three times: flat deck, bare wheels, box behind. None holds the owner's iPhone. Phase 2: **become somebody, and hold the phone.**

## 2. Must-haves, all three

1. **Phone.** In the rig, using `fit_iphone`, both phones: 1 mm play or less in five directions, 2 degrees rock or less. "Up" is stopped within 5 mm by a catch that lets go at 10 to 16 N (calculated). One hand in, one hand out. Adjusters stay attached, no tools. 2.5 mm relief for side buttons.
2. **Body.** Cover the phone and wheels: a stranger can still name the creature from the side and from behind. No straight deck edge longer than 80 mm in side view. No board or battery on show.
3. **Carry and safety.** One hand lifts it, hanging within 30 degrees of level, by a grip that is not the phone release. Laid on its face or its back, it rests on plastic, not the phone. Tips have 5 mm radius or more. Nothing sticks out past the tyres. No loose small parts. The battery door needs two different motions, no tools.
4. **Driving.** At least 40 degrees of tip in every direction, 0.45 g nose-down, an 18 mm rod and 15 mm step on carpet, under 950 g with the largest phone.
5. **Building.** At most 10 printed pieces and 25 M3 screws, all reachable with a straight driver. Battery, USB and servo plugs reachable without removing the body. Servo brackets at least 7 mm thick, with 3 mm or more of plastic outside each screw hole, and the servo case bearing on the bracket so the screws only hold it in. (Corrected after the lead wrote it: more plastic between the holes and the opening was asked for, but the servo's own size allows 1.5 mm at most.) At most 40 small deck holes.
6. **Growing.** At least 96 studs, with one clear 5 x 8 patch. Clash-free places for: one level forward distance sensor, two cliff sensors ahead of the front axle tilted 35 degrees down, a downward flow sensor, radar, ultrasound, Pi 5, USB SSD, a power bank replacing the AAs, and a lidar seeing 300 degrees including straight ahead.

**Shared, with credit:** A's sprung end wall and rim-window sensors; B's top-corner hooks and one colour for everything hands touch; C's slide-out board tray.
**Not shared:** A's ears and toes; B's gills, arches and tail; C's crest and wings.

## 3. Teams

### A: GECKO
**Idea:** a crouched climber, one low wedge from nose to tail, face sunk between its shoulders, about to go over whatever is in front.

**Keep:** wheel layout, sprung ear, green and orange.
**Cut:** open bracket, loose liner, LEGO-brick battery door, white cradle (make it green).

**Fix first**
1. Claws: 45 degree faces reaching 5 mm in, touching the corner 4 to 5 mm below the phone's top edge. Hold down the camera end (6.5 mm of lift today). Attach the liner to the cradle.
2. A closed back: 67 mm wide at the roof, 115 at the deck, 12 mm edges, rear wall leaning forward 25 degrees. Finger scoops in both flanks, to lift it like a small animal.
3. Ears as a matched pair. Raised toes on the wheels, no open spokes.
4. Lean 18 degrees.
5. Pack screws driven from below; 2 mm clearance around the battery.

**Bold move:** sink the phone through the deck. Aim for 125 mm total height (145 today), keeping 24 mm of clearance.

### B: LOTL
**Idea:** a soft pond creature come out to meet you, with restless gills, round paws and a tail you carry it by.

**Keep:** corner hooks, round back, coral and mint, 25 degree lean, high radar.
**Cut:** square hoop, loose pillow, peach deck (make it coral).

**Fix first**
1. iPhone: a 6 mm block with a plug hole at the port end, a sprung pad (2 to 4 N, 3 mm travel) at the other, and an attached back pad reaching the floor.
2. Cheeks 6 mm thick, window 14 mm high, thicker hooks.
3. A tail arching over the back to its front edge: grip 16 mm thick, 25 mm of finger room.
4. Four wheel arches, the front pair heavier, like paws. Overall width 215 mm or less (230 today).
5. Board on C's tray, loaded from the rear. Bigger USB window. Separate the power bank and ultrasound.

**Bold move:** living gills. Three fronds a side, each balanced on an M3 pivot with a small counterweight, so they sway as it moves and fold when hit. No motor.

### C: Magpie
**Idea:** a curious bird that wakes when you give it its face, raises its crest, and keeps its finds and its growing brain under folded wings.

**Keep:** slide-out tray, crest, upgrade plan, roof studs as a nest for found things.
**Cut:** spring thumbs, plain rack, teal except on wing edges.

**Fix first**
1. Phone: today the iPhone falls on its face at 0.15 to 0.18 g on the ramp. Use B's hooks (12 mm in, from 60 mm up), A's sprung end wall, and an attached back pad.
2. Wings meeting in a bar above the rack: the handle. Blue-black body, white wings and deck.
3. A yellow beak below the screen, 44 x 15 mm, doubling as radar cover.
4. End panels up from 22 to 30 mm: C is weakest on carpet.
5. Level forward sensor (C is blind dead ahead). Lean 18 degrees. Board fixed to its tray. A catch instead of both gate screws.

**Bold move:** the phone's weight raises the crest. Phone in, three feathers rise 20 to 25 mm above it; phone out, it sleeps. Fallback: by hand, with click stops.

## 4. Overruled

- **Engineer, 25 degree lean for C.** Hooks hold the phone; the lean can serve the camera.
- **AI reviewer, 15 to 18 degrees for all.** B stays at 25: looking up at faces is its job.
- **AI reviewer, charging dock.** Right, but later.
- **Brief, Jetson.** Too big and power-hungry. Home server now, Pi 5 later.
- **Teams, full lidar ring.** 300 degrees is enough, and frees ears, crest and tail.
- **Designer, 1.8 mm gill roots.** They could snap. Pivots move more.
- **Family, snap-off gills.** Loose small parts. Fold instead.
- **Family, handle exactly over the balance point.** The phone leaves through that space. Within 30 degrees will do.

**For the owner, before phase 3:** print and twist one servo corner; try a real wheel on a 25 degree board. The ramp needs 0.50 grip; 0.7 is only assumed.
