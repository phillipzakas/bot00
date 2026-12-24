"""Wheels and flip for the Slab demo. No hardware imports: the chip or a test hands in the outputs."""
import math

WHEELS = ("fl", "fr", "bl", "br")
MID = 60.0                             # the phone's angle with both servos in the middle


def mix(f, r, w):
    """Forward, right and clockwise turn (each -1 to 1) to four wheel speeds. Seen from above the rollers point to the middle."""
    v = {"fl": f + r + w, "fr": f - r - w, "bl": f - r + w, "br": f + r - w}
    top = max(1.0, max(abs(x) for x in v.values()))
    return {k: x / top for k, x in v.items()}


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


class Motion:
    def __init__(self, cfg, motor, servo, saved=None):
        self.cfg, self.motor, self.servo = cfg, motor, servo      # motor(name, -1..1), servo(side, microseconds or None)
        s = saved or {}
        self.set_up = {"rev": dict(s.get("rev", {})), "srev": bool(s.get("srev", False)), "trim": list(s.get("trim", [0, 0]))}
        self.want = {k: 0.0 for k in WHEELS}
        self.now = {k: 0.0 for k in WHEELS}
        self.go = (0.0, 0.0, 0.0)
        self.heard = None                # when the controls last spoke
        self.angle = self.goal = cfg.ASLEEP
        self.speed = 0.0
        self.live = False                # servos stay silent until the first flip
        self.rest = 0.0
        self.show = None                 # steps still to play
        self.left = 0.0
        self.whole = True                # False while the other board is missing: then no wheel turns

    # ---- orders
    def drive(self, f, r, w, t):
        self.show = None
        self._drive(f, r, w)
        self.heard = t

    def _drive(self, f, r, w):
        side = self.cfg.SIDE_UP if max(self.angle, self.goal) > self.cfg.ASLEEP + 25 else 1.0
        self.go = (clamp(f, -1, 1), clamp(r, -side, side), clamp(w, -1, 1))
        self.want = mix(*self.go)

    def one_wheel(self, k, v, t):
        self.show = None
        self.go = (0.0, 0.0, 0.0)
        self.want = {q: (clamp(v, -1, 1) if q == k else 0.0) for q in WHEELS}
        self.heard = t

    def flip(self, a):
        lo, hi = self.reach()
        self.goal, self.angle = clamp(float(a), lo, hi), clamp(self.angle, lo, hi)
        self.live, self.rest = True, 0.0

    def reach(self):
        """Lowest and highest angle that BOTH servos can still follow with their trims; past it one would stop early and fight the other."""
        c, far = self.cfg, self.cfg.US_REACH / self.cfg.US_PER_DEG
        return max(c.ASLEEP, MID - (far - max(self.set_up["trim"])) / c.GEAR), min(c.DOWN, MID + (far + min(self.set_up["trim"])) / c.GEAR)

    def stop(self):
        """At once, no ramp; the phone stays where it is."""
        self.show = None
        self._drive(0, 0, 0)
        for k in WHEELS:
            self.now[k] = 0.0
            self.motor(k, 0.0)
        self.goal, self.speed = self.angle, 0.0

    def play(self):
        c = self.cfg
        self.show = [("flip", c.AWAKE, 2.2), ("go", (.6, 0, 0), 1.2), ("go", (0, 0, 0), .5), ("go", (0, .7, 0), 1.5), ("go", (0, 0, 0), .5), ("go", (0, -.7, 0), 1.5),
                     ("go", (0, 0, 0), .5), ("go", (.6, .6, 0), 1.0), ("go", (-.6, -.6, 0), 1.0), ("go", (0, 0, .6), 1.6), ("go", (0, 0, -.6), 1.6), ("go", (0, 0, 0), .5),
                     ("flip", c.DOWN, 2.0), ("flip", c.AWAKE, 1.6), ("go", (-.6, 0, 0), 1.2), ("go", (0, 0, 0), .5), ("flip", c.ASLEEP, 2.5)]
        self.left = 0.0

    # ---- settings
    def reverse(self, k):
        self.set_up["rev"][k] = not self.set_up["rev"].get(k, False)

    def trim(self, side, d):
        self.set_up["trim"][side] = clamp(self.set_up["trim"][side] + d, -20, 20)
        self.flip(self.goal)

    def swap_servos(self):
        self.set_up["srev"] = not self.set_up["srev"]

    # ---- every 20 ms
    def pulse(self, side):
        d = ((MID - self.angle) * self.cfg.GEAR + self.set_up["trim"][side]) * self.cfg.US_PER_DEG
        if (side == 1) != self.set_up["srev"]:                    # the two servos face opposite ways
            d = -d
        return int(clamp(self.cfg.US_MID + d, self.cfg.US_MID - self.cfg.US_REACH, self.cfg.US_MID + self.cfg.US_REACH))

    def tick(self, t, dt):
        c = self.cfg
        dt = clamp(dt, 0.0, 0.1)
        if self.show is not None:
            self.left -= dt
            if self.left <= 0:
                if self.show:
                    kind, a, self.left = self.show.pop(0)
                    self.flip(a) if kind == "flip" else self._drive(*a)
                else:
                    self.show = None
                    self._drive(0, 0, 0)
        elif any(self.want.values()) and (self.heard is None or t - self.heard > c.CUT_MS / 1000):
            self._drive(0, 0, 0)
        if not self.whole:
            self.show = None
            self._drive(0, 0, 0)
            self.now = {k: 0.0 for k in WHEELS}
        for k in WHEELS:
            a, b, step = self.now[k], self.want[k], c.RAMP * dt
            a = min(b, a + step) if a < b else max(b, a - step)
            self.now[k] = a
            out = 0.0 if abs(a) < .04 else math.copysign(c.MIN_DUTY + (c.MAX_DUTY - c.MIN_DUTY) * abs(a), a)
            self.motor(k, -out if self.set_up["rev"].get(k) else out)
        if self.live:
            gap = self.goal - self.angle
            fast = min(c.FLIP_SPEED, 12 + 5.0 * abs(gap), abs(self.speed) + 160 * dt)      # start and stop softly
            self.speed = fast if abs(gap) > .05 else 0.0
            self.angle = self.goal if abs(gap) <= fast * dt else self.angle + math.copysign(fast * dt, gap)
            self.rest = self.rest + dt if self.angle == self.goal else 0.0
            if self.angle <= self.reach()[0] and self.rest > 1.5:           # lying down it needs no strength: let go
                self.live = False
            for side in (0, 1):
                self.servo(side, self.pulse(side) if self.live else None)

    def state(self):
        c = self.cfg
        return {"angle": round(self.angle), "goal": round(self.goal), "go": [round(x, 2) for x in self.go], "show": self.show is not None,
                "awake": self.angle > c.ASLEEP + 25, "whole": self.whole, "set": self.set_up}
