"""Wheel drive for a bot00 on continuous-rotation servos - hardware-free, Mac-testable.

On legs, the two numbers the app sends are ANGLES and holding one is standing still.
On wheels they are SPEEDS: 90 is stopped, further from 90 is faster, and a number
that is held is motion that continues. So this layer sits between the wire and the
servos and does the three things a rolling body needs that a standing one does not:

  * RAMP. Speed changes are spread over a moment (ramp units per second), so a
    tall robot with a phone on top does not pitch over on a dead stop or a jump start.
  * TRUE STOP. A continuous servo told "90" still creeps if its centre is a little
    off. At stop the servo signal is switched off, which cannot creep.
  * CUT. watchdog() is called from a timer, outside the main loop. If the main
    loop has not ticked for cut_ms while the wheels turn (a stalled network read,
    a crash), it switches the servos off at once: a stale speed is a runaway.

The wire values are passed through as they come: l to the left side, r to the right.
The app already mirrors the left side for bodies whose two servos face opposite ways,
which is how wheel servos are mounted, so equal-and-opposite numbers roll straight.
If "forward" rolls backward on your servos, set invert=True.

No MicroPython imports here. The firmware injects the servo writer, the release
function and the tick functions; the Mac test injects fakes.
"""

STOP = 90.0


class WheelDrive:
    def __init__(self, write_side, release_side, ticks_ms, ticks_diff,
                 ramp=150.0, stop_ramp=300.0, deadband=1.5, invert=False, cut_ms=400):
        self.write_side = write_side        # fn(side, deg_int): side 0 = left, 1 = right
        self.release_side = release_side    # fn(side): signal off
        self.ticks_ms = ticks_ms
        self.ticks_diff = ticks_diff
        self.ramp = float(ramp)             # normal speed change, wire units per second
        self.stop_ramp = float(stop_ramp)   # a stop is allowed to be quicker than a start
        self.deadband = float(deadband)     # closer to 90 than this counts as stopped
        self.invert = bool(invert)
        self.cut_ms = cut_ms
        self.tgt = [STOP, STOP]
        self.cur = [STOP, STOP]
        self.out = [None, None]             # last value written per side; None = signal off
        self.rate = self.ramp
        self.last = None                    # time of the last tick
        self.cuts = 0

    # ---------- commands ----------

    def set(self, l, r):
        """New target speeds, as they came off the wire."""
        try:
            self.tgt = [max(0.0, min(180.0, float(l))), max(0.0, min(180.0, float(r)))]
        except (ValueError, TypeError):
            return
        self.rate = self.ramp

    def stop(self):
        """Come to rest, at the quicker ramp."""
        self.tgt = [STOP, STOP]
        self.rate = self.stop_ramp

    def halt(self):
        """Signal off NOW, no ramp. For a lost link, where nothing will tick the ramp."""
        self.tgt = [STOP, STOP]
        self.cur = [STOP, STOP]
        self.last = None                    # the next start ramps from rest, whatever the gap was
        for side in (0, 1):
            self._off(side)

    @property
    def moving(self):
        return self.out[0] is not None or self.out[1] is not None

    # ---------- playing ----------

    def _off(self, side):
        if self.out[side] is not None:
            self.out[side] = None
            self.release_side(side)

    def tick(self):
        """Call every main-loop pass (~every 20 ms). Returns True while a wheel is turning."""
        now = self.ticks_ms()
        dt = 0 if self.last is None else self.ticks_diff(now, self.last)
        self.last = now
        if dt < 0:
            dt = 0
        elif dt > 100:
            dt = 100                        # a long gap must not turn into one big jump
        step = self.rate * dt / 1000.0
        for side in (0, 1):
            c, t = self.cur[side], self.tgt[side]
            if c < t:
                c = min(t, c + step)
            elif c > t:
                c = max(t, c - step)
            if abs(c - STOP) < self.deadband and abs(t - STOP) < self.deadband:
                self.cur[side] = STOP
                self._off(side)
                continue
            self.cur[side] = c
            v = int(c + 0.5)
            if self.invert:
                v = 180 - v
            if self.out[side] != v:
                self.out[side] = v
                self.write_side(side, v)
        return self.moving

    def watchdog(self):
        """Call from a timer (~every 100 ms). Cuts the wheels if tick() has gone quiet."""
        if self.last is None or not self.moving:
            return False
        if self.ticks_diff(self.ticks_ms(), self.last) <= self.cut_ms:
            return False
        self.halt()
        self.cuts += 1
        return True
