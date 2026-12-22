# Round 4: one layout, three personalities

Read `../BRIEF.md` for the mission, the parts and the limits. Where they differ, this page wins.

The owner on round 3: "these all have creative elements but look boring. what can we do to spice up the personality and warmth of them? i like that the upstart can flip up the phone from flat to up. can the wheels be mounted so that the wide part of the vehicle faces front? the phone flip up and down mechanism could be with a servo driving a 1/4 gear to easily push the phone up and down, right?"

They were right to say so. Round 3 gave us good machines: boxes on wheels, dark green, flat faces, hard edges, no face to look back at you. This round is about who the robot is.

## Settled: the layout (`layout/`, drawn plainly on purpose)

- **Wide side to the front.** The phone lies sideways across the robot. Four wheels, short from front to back, wide from side to side. It turns on the spot easily.
- **The phone flips from flat to up** on a hinge near the middle: one servo, a small gear, a quarter gear on the phone's tray. Phone up, it is a face at a wide front; phone flat, it drives under things.
- **One turning nose** at the front carries the camera on its 10 cm cable: up, to either or one side, down.
- The phone may ride, or be in a person's hand. The robot must have character both ways, and must not look unfinished without the phone.
- No sit-up on a tail. No decoration, ears, tails or handles, as before.

Measured on the plain layout: 154 x 207 x 139 mm awake, 66 mm high flat, 587 g without the phone, 913 g with it, tips at 33 degrees forward and 43 back with the phone up, 4.0 N at the door with a 150 g steel plate, 1.06 m/s unloaded. The hinge needs 1.1 kg cm at worst with the phone's long edge on it, and half that if it is a quarter of the way up; a 2:1 gear makes this easy for an MG90S. It must hold the phone up and down with the servo off, give way when a hand pushes it, and pinch no finger. You may move, resize and reshape everything while these ideas stay.

Known faults to solve: the nose is long and clumsy and sits low at one corner; the bumper is a plank; the pinion and tray are only sketched.

## What we want: warmth and personality

Someone should want to pick it up, and smile before it does anything. Warmth comes from things that do a job:
- **Shape:** full, soft, generous curves; a stance; proportions with one clear idea; big wheels against a small body or the reverse. Not a rounded box.
- **Colour:** two or three warm colours with one surprise. None of the three may be green. Printable in PETG and TPU filaments, assembled in parts, no paint.
- **Touch:** materials that earn their place, such as soft TPU skin that is also the bumper, a cork or felt pad that grips the phone and quiets the landing.
- **Light:** a glow from inside with a meaning, if it can be off while hiding.
- **Movement:** this counts most. The flip is its waking up, nodding, peeking over, ducking, sulking, falling asleep. The nose, the wheels and the eyes act together. Design the timing: a small wind-up before, an overshoot, a settle. Give it habits.
- **The eyes** are the app's: two plain soft white shapes on black, no mouth.

## Three characters

- **Team A: the eager one.** Can't wait to play, hopeless at keeping still, delighted when found.
- **Team B: the dozy one.** Warm, slow to wake, sweetly grumpy, surprisingly good at hiding because it loves to lie down.
- **Team C: the scamp.** Cheeky, sure of itself, always just up to something, a terrible winner.

Take your character as far as it will go. The three must differ at a glance as black shapes, before colour.

## Deliver, in `round4/team_x/<name>/`

- `concept.py` with `LOOK = "cozy"`. `sketch.py` can now draw the eyes in moods: `p.phone(..., sideways=True, mood="happy", big=1.45)`, moods open, happy, sleepy, curious, wide. Fine gear teeth may be plain.
- Five SHOTS that show character: awake and greeting, waking or peeking over, flat and hiding, without the phone, and its best expression. A CLIP of about 7 seconds that tells one small story and makes a stranger smile.
- `hunt.py` run on it: 4 N at the door, 1.0 m/s, under 125 mm flat with the phone aboard, no tipping. If warmth and a number fight, say so.
- `NOTES.md`, under 700 words: who it is; what makes it warm, part by part, and what job each part does; six behaviours with timing in seconds (hello, thinking, hiding, found, sulking, goodnight); the flip mechanism with torque and what holds it; numbers; parts and rough cost; the biggest risk.
- Look at your own pictures at full size and redraw until you would want it on your shelf. Then be your harshest critic once more.
