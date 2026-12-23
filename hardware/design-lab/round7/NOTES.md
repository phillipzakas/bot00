# Round 7: Tacet round real parts, asleep face down

The owner asked for: the wheels and motors of the Hiwonder mecanum car without its metal frame, a face that lies screen down and
flips up only when awake, the Hiwonder WonderLLM P4C5 as an alternative to the iPhone, and a 5 V 18650 pack.

| | Slab | Rover | Mini |
|---|---|---|---|
| Face | iPhone 17 Pro Max | P4C5 | P4C5 |
| Wheels | 4 mecanum | 4 mecanum | 2 servo wheels and a ball |
| Asleep, mm (length x width x height) | 166 x 166 x 89 | 165 x 136 x 80 | 92 x 78 x 91 |
| Awake, height | 139 | 127 | 138 |
| Weight, estimated (Slab with the heaviest phone) | 932 g | 559 g | 297 g |
| Smallest tipping angle, any pose | 35 | 42 | 15 |

- The hinge sits behind the face: 180 degrees is asleep, 120 looks down, 76 is awake. The travel is 104 degrees, not 120.
- Rear motors rise 31 degrees and pass over the front ones: wheelbase 100 at 165 overall. The kit needs 186.
- A motor hangs 11 mm below its axle, so the most floor clearance with these motors is 21 mm (19.5 with a floor under them).
- Two mecanum wheels alone leave one direction free to slip. Use four, or none.

Sketches, not parts to print: in all three some parts still overlap by a few millimetres, and wires are not drawn. The battery's
size is assumed (75 x 40 x 21). Motor sizes are the common ones. First print: `hardware/print/tacet/tacet_fit_check.stl`.

**Mini with the 4 x AA holder** (`p4c5_mini/aa_fit.py`, `aa_fit.png`): as first drawn the 58 mm holder misses by 1 mm. With the body
4 mm wider and the back 2 mm longer, the holder, all three servos and a bare Pico fit without touching, 94 x 82 x 91 asleep; with the
Waveshare servo board 94 x 82 x 101. Wires, screws, the hinge gear and any voltage converter are not in this check. The P4C5 needs
5 V: four AAs give 4.8 to 6.4 V, so they need a 5 V converter for it.
