# bot00 wheeled base, v3

A flat base on four wheels, to replace the two-leg body. Each wheel has its own FS90R continuous-rotation servo, so the base steers like a tank and can turn on the spot. Nothing hangs under the deck. The top is a LEGO-compatible stud plate, so you can build on it with ordinary bricks, and it keeps a grid of screw holes for anything that must not come loose.

**Status: ready to print; the robot parts have not been printed yet.** The stud size comes from four rounds of printed fit tests in PETG. Servo sizes come from the FS90R data sheet, not from a test fit. The four-wheel firmware is written and tested on a computer, not yet on the chip: see [the firmware notes](../../../firmware/README.md#wheels-instead-of-legs).

![preview](preview_v3.png)

## How LEGO fits

LEGO bricks press onto the studs of the stud plate and the shelves. The printed parts are plain and solid underneath: they are bolted, and LEGO builds upward from them.

The stud size was found with printed test strips (PETG on a P1S):

| Round | Studs, with a real brick pressed on |
|---|---|
| 1 | 4.7 to 5.0 mm: loose even at 5.0 |
| 2 | 5.1 mm went on without grip; a sharp-edged 5.2 mm would not go on |
| 3 | 5.16 × 2.6 mm the best, a bit loose. It measured 4.92 mm across and 2.68 mm tall |
| 4 | 5.16 to 5.22 mm in the file, 2.5 mm tall, rounded top edge: all good. 5.22 mm chosen |

- **Studs:** 5.22 mm across in the file and 2.5 mm tall when printed, 8.0 mm apart. A printer makes small round shapes come out smaller than drawn, which is why they are drawn larger than LEGO's 4.8 mm.
- **Shrinkage:** two strips drawn 143.8 mm long measured 143.25 mm, so the plastic shrinks 0.38% as it cools. Left alone, a row of 20 studs comes out 0.6 mm short of LEGO's spacing. Every file is saved 0.38% larger along the bed (`SHRINK_XY`), so the printed parts come out at their drawn size.
- **Taller than LEGO's studs:** a LEGO plate is only 2.2 mm hollow, so LEGO plates and tiles sit 0.3 mm off the surface. Bricks are hollow all the way up and seat fully.
- **No printed LEGO undersides:** a printed underside with LEGO's wall and tubes was tried in two rounds and did not grip, so the shelf is solid underneath.
- **The cradle** is bolted down. The round holes under its base only make room for the studs.

**Another filament.** The sizes here are for PETG. For a different filament, measure a printed part against its drawn size, set `SHRINK_XY` to measured ÷ drawn, and adjust `STUD_D` if bricks are loose or will not go on.

## Files

| File | What it is | Print | How it prints |
|------|------------|------:|---------------|
| `bot00_wheel_base_v3.stl` | The base: flat deck with four servo brackets | 1 | Deck down, as saved |
| `bot00_stud_plate_v3.stl` | LEGO-compatible top plate, 20 × 14 studs | 1 | Studs up, as saved |
| `bot00_phone_cradle_v3.stl` | Phone cradle, with clearance holes for the studs underneath | 1 | On its side, as saved |
| `bot00_shelf_v3.stl` | Shelf with LEGO studs on top, 12 × 10 studs, solid underneath | 1 per level | Flat, studs up, as saved |
| `bot00_post_20mm_v3.stl` | Spacer post, 20 mm | 4 per level | Upright |
| `bot00_post_30mm_v3.stl` | Spacer post, 30 mm | 4 per level | Upright |
| `gen_wheel_base.py` | The model as code. Every size is a named number at the top | | `python gen_wheel_base.py --preview` |

Nothing needs supports. The parts fill two P1S beds. Every file is saved 0.38% larger than the sizes below, to cancel PETG's shrinkage: print them at 100% scale, and print the whole set from the same version of these files so the holes line up.

## Sizes

- Deck: 160 × 112 mm (20 × 14 studs), 3 mm thick, flat top 40 mm above the floor. The stud plate adds 2 mm, and its studs 2.5 mm more.
- With wheels: about 180 mm long and 157 mm wide. Axles are 120 mm apart.
- Floor clearance: 37 mm under the deck, 32 mm under the rim at its edge, 24 mm at the four servos. The servos sit on the axles, so 24 mm is the most a 60 mm wheel allows.
- Holes: M3, every 8 mm, the same in the deck and the stud plate. Every hole falls between four studs, so a screw head does not sit on a stud. There are no holes over the servos, where a nut could not go. The triangle hole marks the front.
- Cradle: 96 mm wide (12 studs), holds a phone up to 13 mm thick in its case, upright or sideways, leaning back 18°.
- Shelves: 95.8 × 79.8 mm (12 × 10 studs, LEGO's own outside size) and 3 mm thick, with studs on top, a flat solid underside and an M3 hole between every four studs. A 65 × 56 mm board or a 4×AA holder fits between the posts.

## Parts

- 4 × FS90R continuous-rotation servo with the 60 mm wheel
- The Pico 2 W on its Waveshare Pico Servo Driver, and the 4×AA holder, from the leg body
- 8 small self-tapping screws (the ones packed with the servos)
- M3 screws with nuts, 12 mm: a few to hold the stud plate down, and 4 for the cradle
- M3 screws, 12 mm, 4 per shelf level from below, and M3 × 8 mm, 4 per level from above
- LEGO bricks and plates, as you like

Metal or nylon M3 standoffs work in place of the printed posts.

## Print settings

The stud size is set for PETG. 0.2 mm layers (the stud height assumes it), 3 walls, 15% infill. Use the same filament and settings as the fit-test strips were printed with: a different wall order or speed changes how small the studs come out. Print the posts with 4 walls so the screws have plastic to bite into.

## Assembly

1. Push each servo into its bracket from the outside, wire end first, with the output shaft toward the nearer end of the base. The tabs rest on the outside of the bracket. Fix each with two screws, then press the wheels on. Servo plugs go to the board's sockets 0 (left front), 1 (right front), 2 (left rear) and 3 (right rear).
2. Lay the stud plate on the deck with the triangle holes lined up. Hold it with a few screws and nuts through matching holes, or glue it.
3. Cradle at the front, lip forward, pressed down over the studs with its front edge level with the front of the deck. Bolt it through its four holes: it carries the phone, so LEGO grip alone is not enough.
4. Battery holder on the plate behind the cradle. It is the heaviest part after the phone, so it goes lowest. A ring of LEGO bricks around it, a zip tie through the holes, or both.
5. First shelf: four 20 mm posts on the holes 72 mm behind and 8 mm ahead of the middle, 32 mm either side of the centre line. Screw each post from under the deck, then screw the shelf onto the post tops. The board goes on this shelf.
6. Each further shelf: four 30 mm posts one hole in from the corners of the shelf below, screwed from under that shelf. Keep the whole stack under about 110 mm so it stays clear of the phone.
7. Loop a rubber band through the two notches in the back rest to hold the phone.
8. Build on the stud plate and the shelves with LEGO.

The shelves are flat underneath, so they do not press onto bricks: they stand on the posts. Bolt or glue anything heavy or tall that you build in LEGO: a bump can pop pressed-on bricks off.

## Things to check on the first print

- The servo slides into its bracket without force (the gap is 23.8 mm wide).
- The screw holes line up with the servo tabs (27.8 mm apart).
- The wheels clear the brackets and the screw heads.
- An M3 screw cuts its thread in a post without splitting it (the bore is 2.8 mm).
- The robot does not pitch forward on a sudden stop. With a 220 g phone the balance point works out about 82 mm above the floor, so it is expected to tip at roughly 0.7 g of braking: the firmware should slow down over a moment, not stop dead.
