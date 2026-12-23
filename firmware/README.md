# Chip software (Pico 2 W)

What runs on the robot's chip. These are the files [bot.container23.com/build](https://bot.container23.com/build) installs, copied on 2026-11-12.

| file | what it does |
|---|---|
| `relay_chip.py` | The program. Goes on the Pico as `main.py`. Joins Wi-Fi, dials the bot00 relay, prints a pairing code, plays the moves the app sends, and heals its own link (heartbeat, re-dial, watchdog). |
| `PicoRobotics.py` | The servo driver. Finds a carrier board with a servo chip (Kitronik 5329, generic PCA9685) or drives GP0 and GP1 directly (Waveshare Pico Servo Driver, bare Pico). Kitronik Simply Robotics 5348: set `GPIO_PINS = {1: 15, 3: 13}`. |
| `act_engine.py` | Glides between keyframes at 50 Hz. No MicroPython imports, so it runs on normal Python too. |
| `wheel_drive.py` | Only used with `WHEELS = True`: turns the app's two numbers into ramped speeds for four wheel servos, switches the signal off at a stop, and cuts the wheels if the program stalls. No MicroPython imports either. |
| `secrets.example.py` | Template for your Wi-Fi. Copy it to `secrets.py`. |
| `wifi_store.py`, `wifi_recovery.py`, `wifi-recovery.html` | Travel Wi-Fi. The robot remembers up to 8 networks. If it can't join any after a power-on, it opens its own protected setup network (`bot00-Setup-xxxxxx`) so your phone can give it a new one. Optional, and only on MicroPython 1.28.0. |
| `hello_legs.py` | Servo check with no Wi-Fi. Copy it as `main.py`: it wiggles each leg, then holds both at 90. |
| `micropython-pico2w.uf2` | MicroPython 1.28.0 for the Pico 2 W. |

## Install

### Direct link: the phone drives the chip itself

No server sits between the phone and the legs. The chip listens on your own Wi-Fi at `wss://<pairing code>.local` and the app dials it. The app is a secure page (it has to be, for the microphone), and a secure page may only open a secure connection to a certificate the phone trusts, so the chip carries a certificate from your own small authority and the phone gets a trust profile once.

On a Mac or Linux computer, with the Pico on USB and MicroPython already on it (step 1 below):

```
./install-chip.sh
```

It asks for your Wi-Fi name and password, checks the chip can join, makes the authority (kept in `~/.bot00/ca`, able to vouch only for `.local` names and home-network addresses), gives the chip its certificate (825 days, the longest an iPhone accepts), copies the program, checks the secure link from the computer, and prints the four phone steps: send `~/.bot00/bot00-trust.mobileconfig` to the phone, install it, switch it on under Certificate Trust Settings, and open `https://<pairing code>.local` in Safari to see "the secure link works". After that the app's status line reads `robot gb-xxxxxx ✓ direct`.

The app tries the chip first and falls back to the relay when no robot answers there, so one app works with both kinds of install. `?direct=0` keeps to the relay, `?direct=<name or address>` dials another host, `?direct=1` returns to automatic. Only a page from your own site may connect to the chip; other devices on your Wi-Fi are not kept out. The brain and the voice still come from your server.

`./install-chip.sh --relay root@your-server` installs the relay kind instead and reads `RELAY_KEY` from the server.

### Wheels instead of legs

For the four-wheel base in [`hardware/print/wheels/`](../hardware/print/wheels/): four continuous-rotation servos (FS90R), one per wheel, on the same servo board.

```
WHEELS=1 ./install-chip.sh
```

That is the same install with one more line in the chip's `secrets.py` (`WHEELS = True`). Plug the servos into the Waveshare sockets like this:

| socket | wheel |
|---|---|
| 0 | left front |
| 1 | right front |
| 2 | left rear |
| 3 | right rear |

Then open the app with `?wheels=1` added to its address, so the brain knows it rolls.

What changes on the chip:

- The two numbers the app sends are speeds, not angles: 90 is stopped. Both left wheels get the first number and both right wheels the second.
- Speed changes are spread over about a sixth of a second, so a tall robot does not pitch over on a sudden stop.
- At a stop the servo signal is switched off, so a servo whose centre is a little off cannot creep.
- The wheels stop if no command arrives for 300 ms, if the link drops, and (from a timer outside the main loop) if the program itself stalls for 400 ms.
- No stretch at power-on: it would roll the robot.

First run, with the wheels off the floor:

1. Ask it to roll forward. All four wheels should turn forward. If all four turn backward, check the plugs against the table, then install again with `WHEELS=1 WHEELS_INVERT=1 ./install-chip.sh`.
2. Ask it to turn left. The left wheels should turn backward and the right wheels forward. If it is the other way round, the left and right plugs are swapped.
3. If a wheel creeps while the robot is talking or thinking, that servo's signal is not off: tell us, it is a bug.

Not yet run on a chip: the logic was tested on a computer against a stand-in board (every servo write checked), but the timer that cuts a stalled program and the real servos' direction are only proven by the first run above.

### Slab demo: mecanum wheels and a flipping phone

A separate small program in [`slab_demo/`](slab_demo/), for two CyberBrick receiver boards, or for one Pico 2 W or ESP32-S3 with motor drivers: the chip opens its own Wi-Fi and serves the controls. No server, no pairing, no secure link. Build steps are in [`hardware/print/slab`](../hardware/print/slab/README.md). Tested on a computer with a pretend chip only.

### Through the relay

Easiest: step 02 of [bot.container23.com/build](https://bot.container23.com/build), in Chrome or Edge on a computer. It installs all of this over USB and saves your Wi-Fi.

By hand:

1. Hold BOOTSEL while you plug the Pico in. Drag `micropython-pico2w.uf2` onto the `RP2350` drive.
2. Copy `secrets.example.py` to `secrets.py` and fill in your Wi-Fi. The Pico only joins 2.4 GHz.
3. `pip install mpremote`, then from this folder:
   ```
   mpremote cp PicoRobotics.py :PicoRobotics.py
   mpremote cp act_engine.py :act_engine.py
   mpremote cp secrets.py :secrets.py
   mpremote cp relay_chip.py :main.py
   mpremote reset
   mpremote repl
   ```
4. Note the `PAIRING CODE: gb-xxxxxx` it prints, then pair it ([BUILD.md](../BUILD.md) step 4).

Installed by hand, the robot uses the Wi-Fi in `secrets.py` and has no setup network. The setup network needs a password that the build page's installer creates and hands to your phone, so use the build page if you want travel Wi-Fi.

## Changing it

Motors are touched in two places only: `board.servoWrite(port, deg)` and `board.release(port)`, with port 1 = left and port 3 = right. Swap those for your hardware and the rest stays the same. The wire protocol is at [bot.container23.com/body-docs.html](https://bot.container23.com/body-docs.html), and [PORTING.md](../PORTING.md) covers other robots.

At power-on the chip runs a short movement check on both outputs. On a wheeled build, keep the wheels off the ground.

The carrier-board part of `PicoRobotics.py` follows Kitronik's Pico Robotics Board MicroPython code. Credit to Kitronik.
