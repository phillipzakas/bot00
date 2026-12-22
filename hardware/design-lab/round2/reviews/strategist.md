# Strategist's review

**Slip wins its role, narrowly. Sweep searches best. Alibi has the best trick and the weakest foundation.** All lack software to recognise a hider and remember where they looked.

| | Wins (40) | Learns (20) |
|---|---|---|
| **Slip** | **28** | 12 |
| **Sweep** | 25 | **14** |
| **Alibi** | 21 | 10 |

## What the cameras really get

- **Today's app would miss them all.** It asks for "front" or "back" at 320 x 240 and detects only faces, at short range. Slip, 1.5 m away in an ultra-wide picture, would be about 10 x 6 pixels; at 1280 wide, 41 x 23.
- **Ultra-wide:** Safari has listed rear lenses separately since iOS 16.4, but with translated names and no angles [1]. Test it.
- **Rear light:** a WebKit report describes a page switching it on [2].
- **Two cameras:** opening one stops the other [3].
- **Position:** Safari on iPhone has no AR tracking [4]. Motion sensors give turns, not distance; the wheels report nothing.

## Who beats whom

My simulation: five rooms, 24 hiding places, 10 minutes to seek (a person gets 3). Recognition, getting lost and looking times are **my guesses**; only speeds and sizes are the teams'. Alibi's parts always rejoin. Compare with it; do not predict.

| Seeker | finds a person | finds Slip | finds Sweep | finds Alibi |
|---|---|---|---|---|
| Person | | 60% | 78% | 57% (73% unsplit) |
| Sweep | 41% (22 to 61) | 38% (18 to 60) | | 42% |
| Slip | 24% (14 to 37) | | 38% | 30% |
| Alibi | 30% (16 to 46) | 41% (20 to 65) | 49% | |

Brackets: poor to good recognition.

- **Hiders beat robot seekers** unless recognition is good.
- **Slip v Sweep:** even over two halves.
- **Alibi v either:** slightly ahead on paper, behind once it fails to pick up its face.
- **People beat every robot** using a wardrobe, bath or duvet. Ruling those out lifts Sweep to 51%.

## Sweep: 25 + 14

**Would it win?** The best seeker of people: eye from 20 to 354 mm, looking from the doorway. Its whine and glow matter little.

**Worst problem: it needs the most navigation and has none.** It cannot tell which place it is at. Simulated, often getting lost cuts its finds of a person from 48% to 28%; poor recognition, 53% to 27%.

**Also:** its white screen is a weak lamp: a page cannot set brightness, and the phone may dim itself in the dark.

**Best change:** about ten printed markers on door frames and furniture, plus a $1 lamp in the front bumper.

**Cheapest test:** phone on a stick, 20 mm up, at a dark bed: 30 pictures with a black box beneath, 30 without. Ask the cloud model.

**Learning:** the best plan: asking "where were you?" gives the true answer even after a loss. But seconds are too noisy: against a player of moderate habit, ten learned and ten fixed games show a clear difference one time in four. **Score where the true place stood on its list, against a fixed list, in the same game.** That takes about 15 games, or 5 to 10 for a strong habit.

## Slip: 28 + 12

**Would it win?** Usually against robots, often against people. It reaches gaps the others cannot, rests with motors off, and needs the least navigation: find a dark gap, turn round, stop. Its mirror shows a flipped picture of feet, enough to know when to freeze.

**Gives it away:** the whining drive there. A 30 second count buys only about 5 m. If nothing is heard, a person's finds fall from 60% to 49%. The green camera dot points up at the bed.

**Worst problem: everything rests on one lens through one mirror.** If Safari opens or switches to another lens, Slip is blind while flat.

**Best change:** prove the mirror, then use an undersold strength: lid up, the same rear lens looks forward from 187 mm. One hinge, two eye heights, no camera change.

**Cheapest test:** the team's wedge and mirror, but in Safari, choosing the lens by its ID, in a dark room.

**Learning:** being lifted is the most trustworthy result signal. But seconds survived depend on the seeker's route; record **how many places were checked first**. Expect dozens of games.

## Alibi: 21 + 10

**Would it win?** The false exit would fool people for a few games. Then they ignore the noise. Lift the legs and the face is stranded.

**Lens glint:** weak. Researchers needed lamps at several angles, still had 7% false alarms, and lost accuracy from about 1 m [5].

**Worst problem: rejoining.** It needs 2 to 3 mm fore and aft, from wheels without feedback, steered by camera over radio.

**Best change:** play whole; add the split when it docks 19 times in 20.

**Cheapest test:** today's base, an LED, a taped 3 mm target, 30 tries.

**Learning:** judging a trick on six games is close to a coin toss; use 20.

**Ranking: Slip, Sweep, Alibi.**

## Best single robot

**Slip's body and two-height eye, Sweep's search book, Alibi's lamp.** Let it grow to about 70 mm for bigger wheels: still under the bed, about 0.28 m/s, but it loses the lowest gaps. Simulated, it finds people 32% of the time (Slip 24%, Sweep 41%). No arm, no split.

**Software, in this order:**
1. Choose lens, resolution and light in Safari; flip the mirror picture.
2. Recognise feet, people and robots.
3. Drive safely; notice being stuck.
4. Recognise places from markers; keep the searched list.
5. Record games and scores.

If 1 or 4 fails, a small native app would give Apple's position tracking and lidar: the owner's decision.

**Sources:** WebKit bugs [1] 253186, [2] 280970, [3] 179363; [4] caniuse.com/webxr; [5] SweepLED, cybersecuritynews.com/sweepled-gadget (news report; paper not read).
