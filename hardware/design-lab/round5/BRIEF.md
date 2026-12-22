# Round 5: take things away

Read `../BRIEF.md` for the mission, parts and limits. Where they differ, this page wins.

The owner on round 4: "ok let's remove the front-facing camera completely from the designs. the designs are too childish (even though I like how the phones are mounted and move up and down -- i don't like the designs which look like they're toys for a 3 year old). what would jonny ive or teenage engineering or steve jobs design in their minimal aesthetic?" And then: "also, the phone should lay back/flat completely, and then raise up to 120 degrees to look down at something in front of it's body."

So: an object an adult is proud to leave out on a table. Quiet, exact, a little witty. Its personality is in how it moves, never in a painted-on face.

## Settled

- **No camera, nose or arm on the body.** The phone's own front camera sees. Sideways, that camera sits at one end of the phone, about 9 mm from the edge, so that end can lead round a door frame.
- **The phone lies sideways, wide side to the front, and turns on one hinge: 0 degrees completely flat, through upright, to 120, leaning forward and looking down at the floor in front of the body.** One servo, a small gear, a sector gear on the tray.
- Four wheels, unless you can truly do it better with fewer things to see.
- Hider and seeker, quick, 4 N at the door, under 125 mm. When the phone is in someone's hand the body cannot see, only feel its way (distance sensors, wheel encoders); it must still look complete.

The bare version is in `layout/`: 136 x 176 mm, 66 mm high flat, 647 g without phone, 880 g with; tips at 35 degrees forward at 76, **25 at 120**; 5.4 N; 1.06 m/s unloaded; sees 83% of the floor under a bed. At 120 the lens is about 95 mm up and the middle of its view meets the floor about 165 mm ahead.

Flip arithmetic (phone and tray 268 g, centre 46.5 mm from the hinge): 1.25 kg cm flat, 0 at 90, 0.62 the other way at 120. A 120 degree swing from a 180 degree servo allows at most 1.5:1; at 1.4:1 a flat phone asks an MG90S for 49% of its stall, over our 40% limit. A small torsion spring that helps it off its bed (0.65 kg cm flat, nothing at 95 degrees) brings the worst case to about 26%. Or hinge nearer the phone's middle, or hide a better servo. It must hold at any angle with the servo off, yield to a hand, and pinch no finger.

## How to be minimal here

- **One idea you can say in one sentence, and everything obeys it.** Fewer parts to see, fewer lines, fewer colours. Then remove one more thing.
- **Proportion before styling.** Let the phone set the measure: it is 163.4 x 78 x 8.75 mm. Width, radii, gaps and heights should come from a small family of numbers. State them.
- **Colour:** neutral (white, warm grey, graphite, black), and one accent at most, on the thing you touch or the thing that moves.
- **Honest making.** It is printed in PETG and TPU. Design so layer lines are a texture, seams fall in shadow gaps, no support scars or screws show. One bought material may appear (aluminium, steel, cork, felt) if it does a job.
- **The hinge and gear:** either invisible, or so well made you want to watch it. Nothing in between.
- **The unseen sides matter:** back, underside, and the bed where the phone lies.
- **No:** faces on the body, noses, mitts, freckles, balloon tyres, fat cartoon curves, bright toy colours, car looks, decoration, logos, or copies of any real product.
- The eyes are small and calm (`big` about 1.0, plain open or blinking).

## Three ways of thinking

- **Team A, in the spirit of Jony Ive's work:** one continuous form, one material, inevitable. Perfect transitions; it seems to have no parts, and the phone belongs to it.
- **Team B, in the spirit of Teenage Engineering:** flat planes, strict grid, exposed and beautiful function, dry wit, one sharp accent. A precise instrument that happens to play.
- **Team C, in the spirit of Steve Jobs's demand for focus:** ask what this is for, throw out the rest, and start again from the phone. What is the least there can be? One bold decision that others would be afraid of.

Work in the spirit; do not imitate a known product. The three must be plainly different objects.

## Deliver, in `round5/team_x/<name>/`

- `concept.py` with `LOOK = "studio"` (white room, soft light). SHOTS: the hero view; 120 degrees looking down; completely flat; without the phone; and one telling detail or the back. A calm CLIP of 6 to 8 seconds: flat, rise, a small look round, lean to 120 to inspect something small and plain on the floor in front, back, flat. Precise easing, hardly any bounce.
- `hunt.py` run on it, POSES as in the layout, plus `look_down=dict(up=120)`: 4 N, 1.0 m/s, no tipping at 120 when stopping.
- `NOTES.md`, under 600 words: the one sentence; what was removed; the family of numbers; materials and finish; how it is printed and assembled without visible screws; the hinge, gear, holding and torque; how it shows character through movement alone (hello, thinking, found, goodnight, in seconds); numbers; parts and rough cost; biggest risk.
- Look at your pictures at full size, take something away, and look again. Repeat until nothing is left to remove.

## Added by the owner while round 5 was under way

"for colors and design inspiration use star wars and 2001: space odyssey. don't let the designs look like boring hobby platforms."

This page still holds: minimal, exact, grown-up. But the object must now feel as if it came off the set of a great film, and it must have presence. Where "one accent, neutral" and this note differ, this note wins: up to three colours, chosen as a palette.

**A hobby platform is:** a box or plate with four exposed wheels at the corners, hub caps, a phone holder on top, parts bolted on. If a stranger could say "robot car kit", start again. Hide or half-hide the wheels in the form, give the body a silhouette that is recognisable as a black shape from the front and from the side, and design its shadow line.

What to take from the films:
- **2001: A Space Odyssey:** the black monolith and its exact proportion; seamless white interiors lit from within; the centrifuge; a single glowing red point; symmetry; slow, sure movement; silence.
- **Star Wars:** the used future: warm off-white hulls with panel lines, recesses and dense mechanical detail inside calm surfaces, faded blocks of rust red, mustard or slate blue, soft wear; and the other side: polished black, graphite, hard light, thin white and red lines. Droids that act with nothing but a tilt and a pause.

One corner each, so that the three stay different:
- **Team A: the white ship.** 2001's interiors and craft: seamless white, light from within, one red point.
- **Team B: the used future.** Star Wars' workshop side: hull panels, recesses, exposed mechanism, faded colour blocks. Detail is dense in few places, calm elsewhere, and every line is a real joint, vent, hatch or fastener.
- **Team C: the monolith.** The phone is a black slab that stands up by itself. Black on black, graphite, one thin line of light.

Take atmosphere, colour, proportion and light. Do not copy any ship, droid, character, helmet, emblem or name; this is a public project. Any glow must be able to go dark while hiding. In the pictures a glowing part is `p.add(..., glow=True)` if `Pose.add` allows it, or as `Pose.phone` does it.
