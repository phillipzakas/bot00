# Tacet, three bodies

One nose (`common.py`): hinge, gears, 45° cut, drum, 32 mm wheels. Calculated from the drawing; nothing has been built.

| | compact | long | cross |
|---|---|---|---|
| Flat, mm | 97x168x74 | 185x88x74 | 145x88x74, phone 163 wide |
| Height at 76° | 121 | 204 | 121 |
| Box volume vs round 5 | 55% | 55% | 43%, with phone 80% |
| Weight without / with heaviest phone | 591 / 917 g | 588 / 914 g | 600 / 926 g |
| Tips at 76°: forward, back, side | 33, 35, 59° | 41, 42, 29° | 47, 47, 36° |
| Tips at 120°: forward, side | 30, 61° | 33, 31° | 46, 38° |
| Push with / without phone | 4.5 / 4.1 N | 4.5 / 4.0 N | 4.5 / 4.1 N |
| Top speed, no load | 1.34 m/s | 1.34 m/s | 1.34 m/s |
| Servo share | 37% | 26%, bigger servo | 37% |
| Turning on the spot, share of stall | 19% | 43% | 41% |
| Middle of view at 120°, from prow | 106 mm | 337 mm | 106 mm |
| Stops it shrinking | phone length; battery behind board | phone length plus prow | two motors end to end; battery behind drum |

## Round 5 faults
- **Table look:** the phone lies level with the rim. On cross it still overhangs 37 mm each side.
- **View at 120°:** the robot hides none of the floor its camera sees.
- **Flag:** the upper lip folds into a notch in the stern.
- **Gears:** a strap of hull covers where the teeth meet. Other teeth stay exposed, and the phone still closes onto a rim. Limit the servo's current.

## Fit
Checked every 5°, 0 to 120: nothing touches. The tray clears the hull by only 0.2 mm; loosen after a test print. Bought parts have 1.5 mm, except where seated (motors 0.1, small servo 0.6, loudspeaker 0.9). Wires: not drawn. The battery leaves through the belly plate (compact, cross) or red side door (long).

## Weak points
- 104 to 209 g is steel, only for pushing doors without the phone. Without it, push drops to about 3 N.
- On a 25° ramp crest long scrapes by 1 mm and cross clears by 0.1 mm.
- Carpet is not calculated.
- The servo must really turn 180°.

## Guesses
Battery holder and large servo sizes, motor figures, hinge friction, tyre grip, and that the lips miss the phone's buttons.

## Best
**Compact.** It turns with half the effort, protects the phone and clears ramps. Weak spot: tips forward at 30°. **Cross** has the best shape and is steadiest forward and back, but its phone hits door frames first. **Long** is narrowest, but tall, tips sideways soonest and cannot look at anything close.
