# Heft

**Idea.** Its body hangs between two big hoops like a pendulum, so whatever you put in its one swinging arm makes the whole robot sink: the lean is the weight.

**Moves.** Two FS90R drive toothed rings inside 180 mm hoops through 15 mm radius pinions, about 5:1: roughly 200 mm/s, about a third of stall on the ramp. Heavy parts and a steel bar sit under the axle, so it needs no balancing. Two MG90S (geared 1:1.2, about 200 degrees of travel) swing the arm over the top.

**Ten seconds.** You roll it a tennis ball. The arm drops and catches it, lifts, and the robot sinks 30 degrees and rocks. "Lighter than I guessed. 60 grams?" It rolls the ball back. Give it an apple (180 g) and the arm drops to the floor: "No."

**Learns.** Tries: looks at an object and predicts a lean. Senses: the phone's motion sensor reads the real one (calculated, arm at 60: 0 g 7, 20 g 13, 58 g 30, 80 g 43 degrees). Adjusts: its picture-to-weight guess, and which arm angle to use next time. The same loop teaches catching and rolling back.

**Ground.** 180 mm hoops roll over carpet and a pencil. On a ramp the arm always goes on the downhill side and becomes a third leg: behind going up, in front going down. Doubt: climbing needs tyre grip of about 0.75, because the arm carries a third of the weight.

**Phone.** Sideways, slides down between two sprung end grips onto a lip; cameras look through a window behind, port reached through the hoop.

**Growing.** Studs across the back of the hull; sensors on its rear edge; a Pi 5 needs the hull 25 mm deeper.

**Buy, about $25.** 2 MG90S $8, steel bar 170 x 12 x 8 $4, two 6806 bearings $6, TPU $4, screws and foam $3.

**Biggest risk.** The swing. Friction in carpet blurs the reading (it may need to rock and average), and a loosely damped body could sway in a tiresome way instead of a charming one.
