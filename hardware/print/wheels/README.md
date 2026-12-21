# bot00 wheeled base, v2

A flat base on four wheels, to replace the two-leg body. Each wheel has its own FS90R continuous-rotation servo, so the base steers like a tank and can turn on the spot. Nothing hangs under the deck: the electronics stand on shelves behind the phone.

**Status: second draft. Not printed or driven yet.** Sizes come from the FS90R data sheet, not from a test fit, so expect one or two rounds of changes. The chip firmware still drives two servo sockets only; a four-servo wheels firmware is the next step.

![preview](preview_v2.png)

## Files

| File | What it is | Print | How it prints |
|------|------------|------:|---------------|
| `bot00_wheel_base_v2.stl` | The base: flat deck with four servo brackets | 1 | Deck down, as saved |
| `bot00_phone_cradle_v2.stl` | Phone cradle | 1 | On its side, as saved |
| `bot00_shelf_v2.stl` | Shelf plate, 90 × 70 mm | 1 per level | Flat |
| `bot00_post_20mm_v2.stl` | Spacer post, 20 mm | 4 per level | Upright |
| `bot00_post_30mm_v2.stl` | Spacer post, 30 mm | 4 per level | Upright |
| `gen_wheel_base.py` | The model as code. Every size is a named number at the top | | `python gen_wheel_base.py --preview` |

Nothing needs supports.

## Sizes

- Deck: 160 × 110 mm, 3 mm thick, flat top 40 mm above the floor.
- With wheels: about 180 mm long and 155 mm wide. Axles are 120 mm apart.
- Floor clearance: 37 mm under the deck, 32 mm under the rim at its edge, 24 mm at the four servos. The servos sit on the axles, so 24 mm is the most a 60 mm wheel allows.
- Deck holes: M3, every 10 mm. The triangle hole marks the front. There are no holes over the servos, where a nut could not go.
- Cradle: 90 mm wide, holds a phone up to 13 mm thick in its case, upright or sideways, leaning back 18°. The phone's bottom edge sits above the wheel tops.
- Shelves: 90 × 70 mm with the same hole grid. A 65 × 56 mm board or a 4×AA holder fits between the posts.

## Parts

- 4 × FS90R continuous-rotation servo with the 60 mm wheel
- The Pico 2 W on its Waveshare Pico Servo Driver, and the 4×AA holder, from the leg body
- 8 small self-tapping screws (the ones packed with the servos)
- M3 screws, 8 mm: 4 for the cradle (with nuts) and 8 per shelf level
- Double-sided foam tape or zip ties for the board and the battery holder

Metal or nylon M3 standoffs work in place of the printed posts.

## Print settings

PLA or PETG, 0.2 mm layers, 3 walls, 15% infill. Print the posts with 4 walls so the screws have plastic to bite into.

## Assembly

1. Push each servo into its bracket from the outside, wire end first, with the output shaft toward the nearer end of the base. The tabs rest on the outside of the bracket. Fix each with two screws, then press the wheels on.
2. Cradle at the front, lip forward: its four screws go in the holes 20 and 70 mm ahead of the middle, 30 mm either side of the centre line.
3. Battery holder on the deck behind the cradle, held with tape or a zip tie through the grid. It is the heaviest part after the phone, so it goes lowest.
4. First shelf: four 20 mm posts on the holes 70 mm behind and 10 mm ahead of the middle, 30 mm either side of the centre line. Screw each post from under the deck, then screw the shelf onto the post tops. The board goes on this shelf.
5. Each further shelf: four 30 mm posts one hole in from the corners of the shelf below (20 mm either side of the centre line), screwed from under that shelf. Keep the whole stack under about 110 mm so it stays clear of the phone.
6. Loop a rubber band through the two notches in the back rest to hold the phone.

## Things to check on the first print

- The servo slides into its bracket without force (the gap is 23.8 mm wide).
- The screw holes line up with the servo tabs (27.8 mm apart).
- The wheels clear the brackets and the screw heads.
- An M3 screw cuts its thread in a post without splitting it (the bore is 2.8 mm).
- The robot does not pitch forward on a sudden stop. With a 220 g phone the balance point works out about 83 mm above the floor, so it is expected to tip at roughly 0.7 g of braking: the firmware should slow down over a moment, not stop dead.
