# Tacet Mini: print files

| File | What it is |
|---|---|
| `tacet_mini_base.stl` | The drive base and two smooth feet, on one plate. About 50 g at most |
| `tacet_fit_check.stl` | For later: a holder for a TT gear motor and a back plate for the WonderLLM P4C5 |

PETG, 0.2 mm layers, 3 walls, no supports, as the file opens. Sizes come from data sheets; nothing here has been printed yet.

**Put the base together**

1. Screw the feet on from inside with two M3 x 8 screws: the taller one (9 mm) at the back, the shorter one (7 mm) at the front, near the wheels.
2. Slide two FS90R servos down into their slots, shafts pointing out and nearer the front. The screw tabs go in the narrow slot.
3. Push the wheels on through the round openings and fix them with the servo's own screw.
4. Lay the 4 x AA holder on the servos and tape it. Tape the servo board on top.
5. Plug the left wheel into socket 0 and the right wheel into socket 1. Install the chip with `WHEELS=1 ./install-chip.sh` (see `firmware/README.md`).

The two uprights with a hole are for the upper body, which is not drawn for printing yet.
