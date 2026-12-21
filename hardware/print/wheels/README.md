# bot00 wheeled base, v3

A flat base on four wheels, to replace the two-leg body. Each wheel has its own FS90R continuous-rotation servo, so the base steers like a tank and can turn on the spot. Nothing hangs under the deck. The top is a LEGO-compatible stud plate, so you can build on it with ordinary bricks, and it keeps a grid of screw holes for anything that must not come loose.

**Status: third draft. Only the first fit-test strips have been printed; the robot parts have not.** Servo sizes come from the FS90R data sheet, not from a test fit, and the stud and socket sizes are estimates from the first fit test until the second one below has been printed. The four-wheel firmware is written and tested on a computer, not yet on the chip: see [the firmware notes](../../../firmware/README.md#wheels-instead-of-legs).

![preview](preview_v3.png)

## Print the second fit test first

Printed studs only grip if they come out the right size, and that depends on the printer and the filament. Small strips find the size before you print the big plates.

**Round 1 (printed 2026-12-21).** Studs of 4.7 to 5.0 mm: a brick only held on the largest, and loosely, so the printer makes studs come out small. Round sockets of 4.8 to 5.1 mm: the largest let a LEGO stud in but was a little loose. A bigger socket is a looser one, so the fix for the sockets is a smaller size, not a larger one. A round hole also grips over a very narrow range of sizes, so the sockets changed shape: four flat sides with relieved corners, which touch the stud along four thin lines and forgive a little print error.

**Round 2** is two new strips:

![fit test](preview_fit_test.png)

1. Print `bot00_lego_fit_test2_studs.stl` and `bot00_lego_fit_test2_sockets.stl` flat, as saved, in the filament you will use for the robot. The socket strip prints with its sockets facing the bed, the same way the shelf does, so the test matches the real part.
2. Each strip has four sections, named by the notches on one edge.
3. Studs strip, sections 5 to 8 (a wide notch counts five, each narrow notch adds one): press a real LEGO brick onto each section. More notches is a bigger stud and a tighter grip. Note the section that grips like real LEGO.
4. Sockets strip, sections 1 to 4: turn it over and press each section onto the studs of a real LEGO plate. **Fewer notches is a smaller socket and a tighter grip.** Note the section that grips best.
5. Put those two sizes into `STUD_D` and `SOCKET_FLAT` at the top of `gen_wheel_base.py` and run it again.

| Studs strip section | Stud size | | Sockets strip section | Socket size (flat to flat) |
|---|---|---|---|---|
| 5 | 5.1 mm | | 1 | 4.8 mm |
| 6 | 5.2 mm | | 2 | 4.9 mm |
| 7 | 5.3 mm | | 3 | 5.0 mm |
| 8 | 5.4 mm | | 4 | 5.1 mm |

The files in this folder use 5.2 mm studs and 5.0 mm sockets. Those are estimates from round 1, not test results: print round 2 before the stud plate and the shelves.

The phone cradle is bolted down, so its sockets are plain round clearance holes (0.6 mm wider than the studs) that only make room for the studs. It does not depend on the fit test.

## Files

| File | What it is | Print | How it prints |
|------|------------|------:|---------------|
| `bot00_wheel_base_v3.stl` | The base: flat deck with four servo brackets | 1 | Deck down, as saved |
| `bot00_stud_plate_v3.stl` | LEGO-compatible top plate, 20 × 14 studs | 1 | Studs up, as saved |
| `bot00_phone_cradle_v3.stl` | Phone cradle, with clearance holes for the studs underneath | 1 | On its side, as saved |
| `bot00_shelf_v3.stl` | LEGO-compatible shelf, 12 × 10 studs | 1 per level | Flat, studs up, as saved |
| `bot00_post_20mm_v3.stl` | Spacer post, 20 mm | 4 per level | Upright |
| `bot00_post_30mm_v3.stl` | Spacer post, 30 mm | 4 per level | Upright |
| `bot00_lego_fit_test2_*.stl` | The two fit-test strips, round 2 | 1 each | Flat, as saved |
| `gen_wheel_base.py` | The model as code. Every size is a named number at the top | | `python gen_wheel_base.py --preview` |

Nothing needs supports. The parts fill two P1S beds.

## Sizes

- Deck: 160 × 112 mm (20 × 14 studs), 3 mm thick, flat top 40 mm above the floor. The stud plate adds 2 mm.
- With wheels: about 180 mm long and 157 mm wide. Axles are 120 mm apart.
- Floor clearance: 37 mm under the deck, 32 mm under the rim at its edge, 24 mm at the four servos. The servos sit on the axles, so 24 mm is the most a 60 mm wheel allows.
- Holes: M3, every 8 mm, the same in the deck and the stud plate. Every hole falls between four studs, so a screw head does not sit on a stud. There are no holes over the servos, where a nut could not go. The triangle hole marks the front.
- Cradle: 96 mm wide (12 studs), holds a phone up to 13 mm thick in its case, upright or sideways, leaning back 18°.
- Shelves: 96 × 80 mm (12 × 10 studs) and as tall as a LEGO plate, with studs on top, sockets underneath and the same 8 mm hole grid. A 65 × 56 mm board or a 4×AA holder fits between the posts.

## Parts

- 4 × FS90R continuous-rotation servo with the 60 mm wheel
- The Pico 2 W on its Waveshare Pico Servo Driver, and the 4×AA holder, from the leg body
- 8 small self-tapping screws (the ones packed with the servos)
- M3 screws with nuts, 12 mm: a few to hold the stud plate down, and 4 for the cradle
- M3 screws, 12 mm, 4 per shelf level from below, and M3 × 8 mm, 4 per level from above
- LEGO bricks and plates, as you like

Metal or nylon M3 standoffs work in place of the printed posts.

## Print settings

PLA holds the stud size better than PETG. 0.2 mm layers, 3 walls, 15% infill. Print the posts with 4 walls so the screws have plastic to bite into.

## Assembly

1. Push each servo into its bracket from the outside, wire end first, with the output shaft toward the nearer end of the base. The tabs rest on the outside of the bracket. Fix each with two screws, then press the wheels on. Servo plugs go to the board's sockets 0 (left front), 1 (right front), 2 (left rear) and 3 (right rear).
2. Lay the stud plate on the deck with the triangle holes lined up. Hold it with a few screws and nuts through matching holes, or glue it.
3. Cradle at the front, lip forward, pressed down over the studs with its front edge level with the front of the deck. Bolt it through its four holes: it carries the phone, so LEGO grip alone is not enough.
4. Battery holder on the plate behind the cradle. It is the heaviest part after the phone, so it goes lowest. A ring of LEGO bricks around it, a zip tie through the holes, or both.
5. First shelf, the LEGO way: a pillar of bricks under each corner, two bricks high to clear the battery holder, and press the shelf on. The bolted way: four 20 mm posts on the holes 72 mm behind and 8 mm ahead of the middle, 32 mm either side of the centre line. Screw each post from under the deck, then screw the shelf onto the post tops. The board goes on this shelf.
6. Each further shelf: brick pillars again, or four 30 mm posts one hole in from the corners of the shelf below, screwed from under that shelf. Keep the whole stack under about 110 mm so it stays clear of the phone.
7. Loop a rubber band through the two notches in the back rest to hold the phone.

Brick pillars are quick to change and fine for light things. Bolt or glue anything heavy or tall: a bump can pop a pressed-on shelf off.

## Things to check on the first print

- The servo slides into its bracket without force (the gap is 23.8 mm wide).
- The screw holes line up with the servo tabs (27.8 mm apart).
- The wheels clear the brackets and the screw heads.
- An M3 screw cuts its thread in a post without splitting it (the bore is 2.8 mm).
- The robot does not pitch forward on a sudden stop. With a 220 g phone the balance point works out about 82 mm above the floor, so it is expected to tip at roughly 0.7 g of braking: the firmware should slow down over a moment, not stop dead.
