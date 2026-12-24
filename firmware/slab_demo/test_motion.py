"""Run on a computer: python3 test_motion.py. Checks the flip and the wheels with a pretend robot."""
import demo_config as c
from motion import MID, Motion, mix

wheels, servos, t = {}, {}, 0.0


def new(trim=(0, 0)):
    servos.clear()
    return Motion(c, wheels.__setitem__, servos.__setitem__, {"trim": list(trim)})


def run(m, sec, each=None):
    global t
    seen = []
    for _ in range(int(sec * 50)):
        t += .02
        if each:
            each()
        m.tick(t, .02)
        seen.append((m.angle, dict(servos), dict(wheels)))
    return seen


def turned(us, side):                      # degrees each servo has turned back from its middle
    return (us - c.US_MID) / c.US_PER_DEG * (1 if side == 0 else -1)


m = new()
run(m, .2)
assert not servos, "the servos stay silent until the first flip"
m.flip(c.AWAKE)
seen = run(m, 4)
assert m.angle == 76 and abs(servos[0] + servos[1] - 2 * c.US_MID) <= 1
awake = turned(servos[0], 0)
steps = [(b[0] - a[0]) / .02 for a, b in zip(seen, seen[1:])]
assert max(steps) <= c.FLIP_SPEED + .01
m.flip(c.DOWN)
run(m, 4)
down = turned(servos[0], 0)
m.flip(c.ASLEEP)
seen = run(m, 5)
flat = turned([s[1][0] for s in seen if s[1][0]][-1], 0)
assert abs((flat - down) - 150) < .5 and abs((flat - awake) - 95) < .5, "20 on 25 teeth: 120 degrees of phone are 150 of servo"
assert servos == {0: None, 1: None} and m.angle == 0, "asleep it lets go"

for trim in ((9, -9), (-9, 9), (20, -20), (3, 0)):      # trims must never drive one servo into its limit while the other goes on
    m = new(trim)
    for goal in (c.AWAKE, c.DOWN, c.ASLEEP):
        m.flip(goal)
        for angle, s, _ in run(m, 5):
            if s.get(0) is not None:
                for side in (0, 1):
                    assert abs(turned(s[side], side) - trim[side] - (MID - angle) * c.GEAR) < .2, (trim, goal, angle, s)
    assert servos[0] is None
    print("trims", trim, "phone goes from %.1f to %.1f degrees" % m.reach())

m = new()
run(m, 1, lambda: m.drive(0, 1, 0, t))
assert wheels["fl"] == c.MAX_DUTY, "asleep: full sideways speed"
m.flip(c.AWAKE)
run(m, 4, lambda: m.drive(0, 1, 0, t))
assert wheels["fl"] < .8 * c.MAX_DUTY, "phone up: slower sideways"
run(m, 1)
assert not any(wheels.values()), "no word from the controls: stop"
assert mix(1, 0, 0) == dict.fromkeys(("fl", "fr", "bl", "br"), 1.0)
m.play()
seen = run(m, 32)
assert m.show is None and m.angle == 0 and not any(wheels.values()) and not m.state()["awake"]
print("all good; servos turn back %.0f, %.0f and %.0f degrees from their middle: asleep, awake, looking down" % (flat, awake, down))
