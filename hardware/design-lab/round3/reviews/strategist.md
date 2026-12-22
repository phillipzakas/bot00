# Strategist's review, round 3

**Upstart wins narrowly, because it hides best. Nosy searches best. Fib's bluff works until people learn it.** Robot against robot is even: software will decide.

| | Hider (20) | Seeker (20) | Wins (40) | Learns (20) |
|---|---|---|---|---|
| **Upstart** | 17 | 13 | **30** | **15** |
| **Nosy** | 13 | 16 | 29 | 14 |
| **Fib** | 14 | 14 | 28 | 13 |

## Who beats whom

My simulation: five rooms, 24 places, robots seek for 5 minutes, people for 3. Speeds and gaps are the teams'; looking times, recognition and getting lost are **my guesses**. Differences under about 5 points mean nothing.

| Seeker | finds a person | finds Nosy | finds Upstart | finds Fib |
|---|---|---|---|---|
| Person | | 71% | 58% | 55% (69% once the bluff is known) |
| Nosy | 35% (19 to 51) | | 38% | 43% |
| Upstart | 30% (16 to 46) | 39% | | 37% |
| Fib | 34% (18 to 50) | 43% | 36% | |

Brackets: poor to good recognition. Speed did matter: Nosy at round 2's speed finds 21%, not 35%. Answers three times quicker would lift it to 50%.

## What a small lens sees

Second simulation: random furnished rooms, seen from the doorway, light ignored.

- **Height hardly matters.** Turning on the spot at 60 degrees, a noticeable part of a person shows in 67% of rooms from 17 mm, 63% from 130 mm and 47% from 231 mm. Higher eyes lose feet under curtains and tables.
- **Low plus high** adds 1 or 2 points for people, up to 12 for small robots. None sees onto a seat or bed.
- **From 212 or 231 mm, 400 mm away,** the bed frame hides all but the first half metre underneath. Look under from low down.
- **A 120 degree lens is worse for seeking:** 44% against 67%, because everything has a quarter of the pixels. Still pictures twice as wide bring it level. I would fit 90 degrees at most.
- **Wide modules mostly have 75 mm cables** [1]. Then Nosy's nose turns only 66 degrees each way, too little to peek; Upstart's needs 74 mm in a straight line. Fib needs 77 mm: shorten the hand slightly.

**Is the board good enough?** Yes, for stop, look, think.
- **Pictures:** an older, similar board measured 14 a second at 640 x 480 and 2 at 1280 x 720, at about 71 °C [2].
- **Delay:** not measured on this board. Similar video on other hardware added 0.23 s [3], or 23 cm at 1 m/s. Distance sensors must do the stopping.
- **Dim light:** I found no measurement. Assume a lamp is needed.
- **On board:** a pedestrian detector takes 0.125 s on this chip [4], but probably needs retraining for feet.

**Fib is right to put the board on the moving hand.** The lens cable never bends, short cables fit, and the board gets air. The cost: flexing power wires.

## Finding the way

Encoders alone fail, because four wheels skid when turning: about 1 m wrong after 10 m. With a motion sensor (one good board claims 0.5 degrees drift a minute [5]) I estimate 0.2 m after 10 m and 0.9 m after 40 m on mixed floors. A doorway is 0.8 m wide.

**So the ten markers remain, with a smaller job:** say which room this is, and reset the error at each door. A 50 mm marker has been read from over 1.5 m [6]; use 100 mm.

## Upstart

- **Hider:** fits 53 mm gaps; the others need about 100.
- **Worst problem:** it drives with its eye at 36 mm, and rooms it does not know at 0.3 m/s. Sitting up costs about 2 seconds a look and hardly helps to find people.
- **Best change:** turn the neck's axis to point forward, like Nosy's nose. One servo then gives low, high and both sides while driving.
- **Learning: the most real.** It scores where your true place stood on its list, against a fixed list, in the same game: about 15 games. As hider it counts places checked first.

## Nosy

- **Seeker:** quickest, fastest looks, peeks both ways.
- **Worst problem:** 94 mm high, it hides only in the obvious places.
- **Also:** 5 mm of spare cable is too little.
- **Best change:** move the board onto the nose, as Fib does, then lower the body.
- **Learning:** the same good score. Learning which nose positions get noticed would take too many games.

## Fib

- **Good:** a stone guarding a door is useful, and losing it does not end the game.
- **Worst problem:** its edge is one trick. Without it, people find Fib as often as Nosy. It also has no grip to spare at the door.
- **Best change:** make the stone an optional extra for a better hider.
- **Learning:** three clean answers a game is excellent, but people change their guessing as it learns.

**Ranking: Upstart, Nosy, Fib.**

## Best single robot

**Upstart's flat body, Nosy's turning motion, Fib's board on the hand.** Lens about 60 to 70 degrees, eye from about 25 to 120 mm, a lamp, and studs where a stone could ride later. No sitting up.

**Software, in this order:**
1. Pictures from robot to server, without the phone: a web page stops when a hiding person's phone locks.
2. On-board reflexes: stop, stairs, feet, lost link.
3. Wheels plus motion sensor, corrected by markers.
4. Recognise feet and robots from floor height. Collect 200 pictures now, with the lens on a stick.
5. Searched list, game record, list score.

**Sources:** [1] shop listings, e.g. makerselectronics.com. [2] arxiv.org/abs/2505.24081. [3] discourse.openrobotics.org/t/60233. [4] components.espressif.com, pedestrian_detect 0.3.3. [5] sparkfun.com/products/retired/14686. [6] github.com/raspiduino/apriltag-esp32. For 1, 3 and 5 I saw search summaries only.
