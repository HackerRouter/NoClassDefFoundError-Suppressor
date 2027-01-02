# Principles and tests

All coordinates are schematic coordinates. "Source" means derived from the 1.17.1 source code, "tested" means run on a vanilla 1.17.1 server, and "simulated" means computed with `depth.py`.

## How it works

1. **Updates are recursive.** Up to 1.18.2, block updates call each other directly. A powered rail that goes dark updates its neighbors, and the next rail goes dark inside that call, one nested in another. Each rail adds 10 Java stack frames. (Source)
2. **The path ends at a powered TNT block.** When updated, it has to create a `PrimedTnt`. The first time this class is used after a server start, the JVM runs its static initialization.
3. **The stack runs out exactly during the static initialization**, which throws `StackOverflowError`. The JVM never retries a class whose initialization failed. Every later use throws `NoClassDefFoundError` until the process ends.
4. **The update chain wraps the error in an ordinary exception**, and the player's packet handling catches it. The server keeps running and all updates in progress are cut off. This is what makes the suppressor.

Only rails on the path to the TNT count towards the depth. Rails in dead ends also go dark but add no depth, so more rails go dark than the depth says.

### Why the depth has to match

| Depth on reaching the TNT | Result |
|---|---|
| Too deep | The stack runs out in the rails before the TNT, or at the TNT before `PrimedTnt` is touched. Nothing happens and you can try again |
| Just right | The static initialization fails and the class is broken |
| Too shallow | The initialization completes and the TNT ignites. No further attempt is possible until a restart |

The "just right" window is about 2 KB, only one or two rails wide.

### Why the depth must be read after every start

Just-in-time compilation changes how much stack each rail uses. Each time a method on the chain is recompiled, the number of rails that fit jumps: about 560–630 right after a start and about 950–1400 after warming up, different on every start. Warming up lets the compilation settle, and two equal readings in a row show that it has.

### Why to start at n+1 and go down

The class breaks close to the reading, but the log only shows it a few rails shallower. When the error is thrown, the outer code has to build a crash report. If the stack is too full, this overflows again and hides the original error. Two server starts with class initialization logging:

| Reading n | Depth where the class broke | Depth of the first error in the log |
|---|---|---|
| 1177 | 1176 | 1171 |
| 1069 | 1069 | 1064 |

If you skip the depths around n and start shallower, the class is not broken yet and the TNT ignites.

How far below the reading the first error in the log appeared, over 21 hits:

| Below the reading by | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Hits | 1 | 2 | 4 | 10 | 4 |

## Structure of the trigger machine

| Part | Coordinates | Purpose |
|---|---|---|
| Rail sheet | x 1–65, y 5–6, z 2–30 | 1,885 powered rails that fold the update into one long path |
| Depth adjustment | Redstone blocks (8,8,2), (4,8,4), (6,8,7), (3,8,9), (6,8,12) | When lowered onto the rails, the rails nearby cannot go dark. The update takes another route and the depth changes |
| TNT end | TNT (66,6,15), target (67,5,16), hopper (66,5,16) | End of the path |
| Trigger | Note block (10,6,1), piston (10,5,1) | Starts one overflow and the reset |
| Reset line | y 0–2, z 1, turning to (67,1,4) at the east end | Loses power along its whole length in the same tick and carries the reset signal to the east end |
| Reset chain | y 1–3, z 16 | Cuts power to the TNT first, then lights the whole sheet |

- 54 start rails combined with 5 levers reach every depth from 940 to 1440. Changing only the start rail gives 45. (Simulated)
- The effects of several levers do not add up. Follow `depth_table_en.csv`.
- During a reset, the target is first pushed next to the redstone dust. The dust turns and the TNT loses power, and only then do the rails light up. When the target returns, the dust turns back. This step does not update the TNT, so it does not ignite.
- After firing with a placed block, you usually have to click the note block to reset: 67 of 73 times.

Blocks that must not be replaced:

| Block | Position | Reason |
|---|---|---|
| Hopper | (66,5,16) | Supports the dust. A solid block would power the sloped rail next to it, and glass would be pulled away by the slime block |
| Glazed terracotta | (10,4,0) and above each segment of the reset chain | Not moved by slime blocks |
| Redstone torch | (67,2,3) | Brings the redstone block of the last segment back in time |

## Structure of the suppressor chain

- At rest, the dust (73,3,28) sits between the target and the TNT and powers the TNT. The rails are lit but have no power source.
- When any rail is touched, the rails go dark one after another, updating the pistons on the way and the TNT last, which throws the error.
- The pistons then push away the targets and the switch quartz. The dust turns east–west, the TNT loses power and the rails light up. When the pistons retract, the dust turns back and the TNT is powered again.
- The chain must run north–south with the TNT at the south end. In any other direction the TNT would be updated before the pistons and the chain could not reset.

## Test results

Environment: official 1.17.1 server, Java 17, Linux x64, default stack size and default just-in-time compilation, empty server. Player actions were sent as normal packets by a scripted client; commands were used for moving and for getting items.

### Trigger machine

The trigger machine in the schematic has 4,713 blocks. The formal tests used a 4,554-block version with fewer signs. The rail sheet, depth adjustment, trigger and reset are laid out the same.

| Version | Condition | Server starts | Hits | Crashes | TNT ignited |
|---|---|---|---|---|---|
| 4,554 blocks | Depth read once | 6 | 3 | 2 | 1 |
| 4,554 blocks | Two equal readings in a row | 6 | 4 | 2 | 0 |
| 4,713 blocks | Three equal readings in a row | 3 | 3 | 0 | 0 |

- From joining to the hit takes about a minute, not counting walking.
- Cause of the crashes: an overflow occasionally interrupts the locking and unlocking of block storage. The lock is never released, and the next write fails with `Accessing PalettedContainer from multiple threads`. This happened in 4 of 346 overflows with the 4,554-block version. The machine cannot prevent it.
- After the 4 crashes, 2 machines were intact and 2 had pistons out of position.
- After the 7 hits with the 4,554-block version, the machines were all intact after a restart.

### Suppressor chain

3 server starts, fired once at each of 8 positions per start: all 24 cut off the update and reset.

### Not tested

- The combined schematic has not been run in the game as a whole; the two parts were tested separately.
- Building block by block in survival.
- Other operating systems, other Java versions, or readings while other players and machines are active.
- Versions other than 1.17.1.

## Versions

| Version | Assessment |
|---|---|
| 1.8.9 and earlier | No. The TNT entity class has no static fields to initialize |
| 1.9–1.16.5 | The conditions for the principle are met, but it has not been tried. The machine uses target blocks, added in 1.16, so it has to be changed for earlier versions |
| 1.17.1 | Tested |
| 1.17, 1.18–1.18.2 | Expected to work, not tried. The class name `bhe` in the error will differ |
| 1.19 and later | No. Neighbor updates are queued instead, so a rail chain no longer deepens the stack |
