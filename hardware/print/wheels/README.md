# bot00 wheeled base, v3

A flat base on four wheels, to replace the two-leg body. Each wheel has its own FS90R continuous-rotation servo, so the base steers like a tank and can turn on the spot. Nothing hangs under the deck. The top is a LEGO-compatible stud plate, so you can build on it with ordinary bricks, and it keeps a grid of screw holes for anything that must not come loose.

**Status: third draft. Three rounds of fit-test strips have been printed; the robot parts have not.** Servo sizes come from the FS90R data sheet, not from a test fit. The stud and tube sizes are one small step past the best sections of the third fit test, so they are still estimates until the fourth strip below has been printed. The four-wheel firmware is written and tested on a computer, not yet on the chip: see [the firmware notes](../../../firmware/README.md#wheels-instead-of-legs).

![preview](preview_v3.png)

## Print the fourth fit test first

Printed studs only grip if they come out the right size, and that depends on the printer and the filament. A small strip finds the size before you print the big plates.

**What the first three rounds showed** (PETG on a P1S).

| Round | Studs (a real brick pressed on) | Underside (pressed onto real studs) |
|---|---|---|
| 1 | 4.7 to 5.0 mm: loose even at 5.0 | Round holes: 4.8 mm would not go on, 5.1 mm a little loose |
| 2 | 5.1 mm went on without grip; 5.2 mm and up would not go on | Four-flat holes, 4.8 to 5.1 mm: all loose, 4.8 the best, and too shallow for a stud to seat |
| 3 | 5.16 × 2.6 mm the best, still a bit loose. Measured: 4.92 mm across, 2.68 mm tall | LEGO underside (wall and tubes): tubes +0.40 mm with a 2.2 mm hollow the best, still a bit loose. The same tubes with a 3.0 mm hollow gripped less |

Round 3 also gave two measurements that the model now uses:

- **Shrinkage.** Both strips were drawn 143.8 mm long and measured 143.25 mm: the plastic shrinks 0.38% as it cools. Left alone, a row of 20 studs comes out 0.6 mm short of LEGO's spacing. Every file is now saved 0.38% larger along the bed (`SHRINK_XY`), so the printed parts come out at their drawn size and the studs land on LEGO's 8.0 mm pitch.
- **Small round shapes print small.** A stud drawn 5.16 mm measured 4.92 mm. That is why the studs and tubes are drawn larger than LEGO's.

**The shapes are a LEGO brick's own.**

- Underneath, a hollow with one outer wall and a hollow tube between every four studs. There are no walls inside. A stud is held between the tubes and the wall, and the thin tubes give a little. That give is what makes a real brick forgiving.
- On top, studs with a rounded top edge, so a brick finds its way on.
- LEGO's own numbers: 8.0 mm between studs, 1.5 mm walls, 0.1 mm held back at each outer edge, tube walls 0.855 mm.
- The departures are the ones the fit tests set: stud diameter and tube diameter are drawn larger, and the studs are taller than LEGO's 1.8 mm (they print 2.5 mm), with a 2.8 mm hollow so the shelf seats over them.

![fit test](preview_fit_test.png)

1. Print `bot00_lego_fit_test4b.stl` flat, as saved, studs up, in the filament and with the settings you will use for the robot. It is one strip, 2 × 24 studs, built and printed exactly like the shelf: studs on top, LEGO underside on the bed. Underneath it is a LEGO 2 × 24 plate: one outer wall and an unbroken row of 23 tubes, 8.0 mm apart.
2. It has four sections of 2 × 6 studs. The notches in the top edge sit at the middle of each section and count it, 1 to 4. Nothing separates the sections, so place the test part under the notches, in the middle four studs of a section, leaving one stud free at each end: there it touches only that section's studs and tubes. A 2 × 4 or smaller fits.
3. Top: press a real LEGO brick onto each section. Note the section that grips like real LEGO.
4. Underside: press each section down onto the studs of a real LEGO plate or brick. Note the section that grips best.
5. If section 2 wins both, the files in this folder are already right. Otherwise put the winning numbers into `STUD_D` and `TUBE_GROW` at the top of `gen_wheel_base.py` and run it again.

| Section (notches) | Stud diameter in the file | Tube allowance |
|---|---|---|
| 1 | 5.16 mm (the best of round 3) | +0.50 mm |
| 2 | 5.18 mm | +0.60 mm |
| 3 | 5.20 mm | +0.70 mm |
| 4 | 5.22 mm | +0.80 mm |

A higher number is tighter. The tube on the line between two sections has the looser section's size. All four sections have studs drawn 2.4 mm tall (2.5 mm printed) and a 2.8 mm hollow. The stud plate and the shelf use section 2.

The top and the underside are judged separately: the best section for studs need not be the best for the underside.

One trade-off of the taller studs: a LEGO plate is only 2.2 mm hollow, so a 2.5 mm stud holds LEGO plates and tiles 0.3 mm off the surface. Bricks are hollow all the way up and seat fully.

The phone cradle is bolted down, so its sockets are plain round clearance holes that only make room for the studs. It does not depend on the fit test.

**Another filament.** The sizes here are for PETG. For a different filament, print the strip, measure its length (drawn 191.8 mm), set `SHRINK_XY` to measured ÷ 191.8, and choose the sections again.

## Files

| File | What it is | Print | How it prints |
|------|------------|------:|---------------|
| `bot00_wheel_base_v3.stl` | The base: flat deck with four servo brackets | 1 | Deck down, as saved |
| `bot00_stud_plate_v3.stl` | LEGO-compatible top plate, 20 × 14 studs | 1 | Studs up, as saved |
| `bot00_phone_cradle_v3.stl` | Phone cradle, with clearance holes for the studs underneath | 1 | On its side, as saved |
| `bot00_shelf_v3.stl` | LEGO-compatible shelf, 12 × 10 studs, with a LEGO underside | 1 per level | Flat, studs up, as saved |
| `bot00_post_20mm_v3.stl` | Spacer post, 20 mm | 4 per level | Upright |
| `bot00_post_30mm_v3.stl` | Spacer post, 30 mm | 4 per level | Upright |
| `bot00_lego_fit_test4b.stl` | The fit-test strip, round 4 | 1 | Flat, studs up, as saved |
| `gen_wheel_base.py` | The model as code. Every size is a named number at the top | | `python gen_wheel_base.py --preview` |

Nothing needs supports. The parts fill two P1S beds. Every file is saved 0.38% larger than the sizes below, to cancel PETG's shrinkage: print them at 100% scale, and print the whole set from the same version of these files so the holes line up.

## Sizes

- Deck: 160 × 112 mm (20 × 14 studs), 3 mm thick, flat top 40 mm above the floor. The stud plate adds 2 mm, and its studs 2.5 mm more.
- With wheels: about 180 mm long and 157 mm wide. Axles are 120 mm apart.
- Floor clearance: 37 mm under the deck, 32 mm under the rim at its edge, 24 mm at the four servos. The servos sit on the axles, so 24 mm is the most a 60 mm wheel allows.
- Holes: M3, every 8 mm, the same in the deck and the stud plate. Every hole falls between four studs, so a screw head does not sit on a stud. There are no holes over the servos, where a nut could not go. The triangle hole marks the front.
- Cradle: 96 mm wide (12 studs), holds a phone up to 13 mm thick in its case, upright or sideways, leaning back 18°.
- Shelves: 95.8 × 79.8 mm (12 × 10 studs, LEGO's own outside size) and 4.4 mm thick, with studs on top, a LEGO underside (one outer wall, a hollow tube between every four studs, 2.8 mm hollow) and an M3 hole down the middle of every tube. A 65 × 56 mm board or a 4×AA holder fits between the posts.

## Parts

- 4 × FS90R continuous-rotation servo with the 60 mm wheel
- The Pico 2 W on its Waveshare Pico Servo Driver, and the 4×AA holder, from the leg body
- 8 small self-tapping screws (the ones packed with the servos)
- M3 screws with nuts, 12 mm: a few to hold the stud plate down, and 4 for the cradle
- M3 screws, 12 mm, 4 per shelf level from below, and M3 × 8 mm, 4 per level from above
- LEGO bricks and plates, as you like

Metal or nylon M3 standoffs work in place of the printed posts.

## Print settings

The stud and tube sizes are set for PETG. 0.2 mm layers (the stud height assumes it), 3 walls, 15% infill. Use the same filament and settings for the fit test and the real parts: a different wall order or speed changes how small the studs come out. Print the posts with 4 walls so the screws have plastic to bite into.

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
