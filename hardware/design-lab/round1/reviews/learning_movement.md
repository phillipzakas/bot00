# Learning and movement review, round 1

Judged from pictures, clips and notes; nothing was built. Tries per hour are my estimates, with a willing person unless marked "alone".

## The nine

**Customs, 22/25.** The object arrives in front of the selfie camera, and your yes or no is a clear answer. About 60 tries an hour. People invent new rules, so it lasts beyond a month. It only nods, but advancing, retreating and sending things back say a lot.
*Worst problem:* the motor shaking the object may drown its rattle. Shake, stop, then listen.

**Heft, 20/25.** Widest physical range: catch, lift, weigh, push, roll back, gesture with the arm. The motion sensor reads the lean. About 60 an hour, perhaps 30 alone. It weighs only 10 to 80 g.
*Worst problem:* a loaded arm tips the face towards the floor, losing the person just as the result arrives.

**Reed, 19/25.** Best at attention: it bends any way and turns without moving its feet. Its camera sits high enough for faces. Alone, it can practise stopping its wobble, 100 or more an hour; with people, about 40 noisy turns. It does little with objects.
*Worst problem:* the servos strain to hold the lean, so the column may bounce and hum while listening.

**Dumbwaiter, 18/25.** The longest ladder of skills: place, stack, measure, then harder shapes. The camera checks the landing. About 25 an hour, and someone must load it. Its slow rise makes good suspense.
*Worst problem:* drive motors without position feedback, plus a swaying frame, may miss by more than a block allows.

**Tare, 18/25.** The cleanest right answer: guess, then weigh. The rear cameras see the object, the selfie camera sees the person, though probably only one at a time. About 40 an hour, and it can practise settling its swing alone.
*Worst problem:* one number per object. After a month it is a scale unless the questions grow ("is the cup full?").

**Gather, 17/25.** Height, turn and nod give real body language. About 30 social tries an hour, with vague results.
*Worst problem:* four motors that do not know their position set the height. The 3 mm "breath" is probably lost in their slack.

**Deadpan, 16/25.** The best joke, with a fall and rise of about 1 to 2 seconds. It can practise crossings alone, about 30 an hour, feeling tilt and bumps.
*Worst problem:* it cannot see what it is learning about. Lying down, it sees ceiling and floor. Bolt upright to see the pencil, it tips forward at 3 degrees.

**Bureau, 15/25.** A clear give-and-return game with a good drawer view. About 40 an hour, none alone. Customs does this and more.
*Worst problem:* open, shut and nod are soon used up.

**Stroll, 14/25.** Lovely rocking, easily sensed: 100 or more practice stops an hour alone, then little left to learn. At 0.26 m/s it cannot keep up with a walking person.
*Worst problem:* it travels sideways while its cameras look forward and back, blind to where it is going.

## Ranking

1 Customs, 2 Heft, 3 Reed, 4 Dumbwaiter, 5 Tare, 6 Gather, 7 Deadpan, 8 Bureau, 9 Stroll.

**Room to grow:** Reed simply adds a disc. Dumbwaiter's top bar suits sensors best. Tare must rebalance for each addition. Deadpan and Heft need deeper bodies for a computer; in Customs it replaces the drawer.

## What must run locally

The cloud model takes one to a few seconds, too slow for reactions.

- **On the servo board:** smooth starts and stops, joint limits, stop if messages cease.
- **On the phone:** following a face, noticing speech start and stop, tilt and bump reactions, belt stops, Heft's catch, Tare's settling, Reed's lean.
- **In the cloud:** naming, guessing, working out rules, choosing the next try, what to say.

Small servos can swing 60 degrees in roughly 0.1 to 0.2 seconds. Slow them to 0.5 to 1 second, or gestures look like twitches. Each robot needs a local "thinking" pose to fill the wait.

## First experiments

**Customs: the secret rule.** You choose a rule, such as "keep round things".
- *Tries:* predicts keep or return for each object before you answer.
- *Measures:* objects needed to get 8 of the last 10 right.
- *Improved if:* over ten rules it needs clearly fewer than with its memory erased.

**Heft: guess the lean.** Use 15 objects under 80 g on a hard floor.
- *Tries:* predicts the lean from a picture, then lifts.
- *Measures:* error in degrees, average of three lifts.
- *Improved if:* on five objects it has never lifted, the error halves and beats always guessing the average.

**Reed: when to draw itself up.**
- *Tries:* straightening 0.3, 0.6, 1.0 or 1.5 seconds after you stop talking, while the cloud prepares the answer.
- *Measures:* how often you carry on talking after it moves; length of silence.
- *Improved if:* over 100 turns, its timing causes fewer clashes than a fixed 0.6 seconds on alternate turns, without longer silences.

## The trio that teaches most

**Reed, Tare, Customs.** They learn different things: timing with people, physical facts, and what a person means.

Tare beats Deadpan because its answers are clearer and its cameras see the lesson. Deadpan would also make all three depend on printed belts. If Reed's column fails an early test with the real phone's weight, take Gather.
