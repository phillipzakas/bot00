# bot00 wheeled base, v1

A flat, low base on four wheels, to replace the two-leg body. Each wheel has its own FS90R continuous-rotation servo, so the base steers like a tank and can turn on the spot.

**Status: first draft. Not printed or driven yet.** Sizes come from the FS90R data sheet, not from a test fit, so expect one or two rounds of changes. The chip firmware still drives two servo sockets only; a four-servo wheels firmware is the next step.

![preview](preview_v1.png)

## Files

| File | What it is | How it prints |
|------|------------|---------------|
| `bot00_wheel_base_v1.stl` | The base: flat deck with four servo windows | Deck down, as saved. No supports |
| `bot00_phone_cradle_v1.stl` | Phone cradle that bolts to the deck | On its side, as saved. No supports |
| `gen_wheel_base.py` | The model as code. Every size is a named number at the top | `python gen_wheel_base.py --preview` |

## Sizes

- Base: 140 × 110 mm, flat top 45 mm above the floor, 18 mm clear under the side walls.
- With wheels: about 150 mm long and 155 mm wide. Axles are 90 mm apart.
- Deck: 3 mm thick, M3 holes every 10 mm. The triangle hole marks the front.
- Cradle: 90 mm wide, holds a phone up to 13 mm thick in its case, upright or sideways, leaning back 18°. The phone's bottom edge sits above the wheel tops.

## Parts

- 4 × FS90R continuous-rotation servo with the 60 mm wheel
- The Pico 2 W on its Waveshare Pico Servo Driver, and the 4×AA holder, from the leg body
- 8 small self-tapping screws (the ones packed with the servos)
- 4 × M3 screw, 8 to 10 mm, with nuts, for the cradle
- Double-sided foam tape or zip ties for the board and the battery holder

## Print settings

PLA or PETG, 0.2 mm layers, 3 walls, 15% infill. The base takes about 75 cm³ of plastic before infill savings and the cradle about 70 cm³.

## Assembly

1. Push each servo into a window from the outside, wire end first, with the output shaft toward the nearer end of the base. The tabs rest on the outside of the wall. Fix each with two screws.
2. Press the wheels on.
3. Turn the base over. Tape the battery holder and the board to the underside of the deck, in the middle, and run the servo leads to the board. Everything is reached by turning the robot over: no lid.
4. Bolt the cradle to the deck with the lip toward the front. Holes are 50 mm apart front to back and 80 mm apart side to side, so it fits anywhere on the grid. Start with the front screws in the first row of holes behind the front axle, and move it if the robot tips.
5. Loop a rubber band through the two notches in the back rest to hold the phone.

## Things to check on the first print

- The servo slides into its window without force (window is 23.8 × 13.0 mm).
- The screw holes line up with the servo tabs (27.8 mm apart).
- The wheels clear the walls and the screw heads.
- The board, with its servo plugs, stays clear of the floor: there is 42 mm from the floor to the underside of the deck, and the side walls cover the top 24 mm of that.
