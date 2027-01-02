# Usage

All coordinates are schematic coordinates: x east, y up, z south.

## Controls

All of them are at the northwest corner of the trigger machine.

| Name | Coordinates | Purpose |
|---|---|---|
| Note block | (10,6,1) | Click while the rails are lit: fire and reset automatically. Click while they are dark: reset only |
| Lock lever | (10,5,0) | On: disables the automatic reset, used for reading the depth |
| Levers 1–5 | (8,10,3), (4,10,5), (6,10,8), (3,10,10), (6,10,13) | Lower or raise the redstone blocks on top of the rails to adjust the depth |

From west to east, the rail sheet is divided into seven sections, A–G. Each has 8 columns, and column 8 is the slope. Rows 0–28 run from north to south. `F3-24` is section F, column 3, row 24. Signs show the columns and rows. The 9 westernmost columns always stay lit and have no labels.

## Placement

- Paste the schematic without block updates, or the rails and TNT may act early.
- **Remove the TNT at (73,3,29) on the suppressor chain** and put it back only after the class is broken.
- When building in survival, leave this TNT for last as well.
- Keep the trigger machine's own TNT (66,6,15). How to place it without igniting it when building block by block has not been tested.

## Breaking PrimedTnt

No TNT may have been ignited, and no lit TNT may have been loaded, since the server started.

1. Back up the world and restart the server. Raise levers 1–5 and turn the lock lever off.
2. **Warm up**: click the note block 8 times. Wait for the whole sheet to light up again before each click. The first click freezes the server for a few seconds.
3. **Read the depth**: turn the lock lever on, wait a second or two, and click the note block. Find the last rail that went dark and look it up in `depth_table_en.csv`. This is the reading n. Turn the lock lever off and click the note block again to reset.
4. Repeat step 3. Use the reading only when **two in a row are the same**. Firing on an unstable reading may ignite the TNT.
5. **Fire**: look up the row for n+1, set the levers, place a block on top of the listed start rail, then break it.
6. If it does not hit, reset and try again with the depth reduced by 1. If the sheet has not lit up by itself after about a second, click the note block.
7. It has worked when the log shows `Could not initialize class bhe`, usually between n−3 and n−7. If nothing has appeared by n−8, reset and read the depth again.

**Start at n+1 and go down one at a time. Do not skip.** Starting directly at n−3 ignited the TNT in 3 of 3 server starts.

If n is outside the table, restart and begin again.

### Finding the last dark rail

The rails go dark section by section towards the east:

- Sections A, C, E and G run from row 0 to row 28. Sections B, D and F run the other way.
- Even rows run from west to east, odd rows from east to west.

Find the easternmost section that is only partly dark, then the row in it that is only partly dark. The dark rail at the edge between dark and lit is the one. Ignore column 8.

In the example below, yellow is lit, dark is unlit, and red is the last rail to go dark. Section F is partly dark, from row 28 up to row 24, and row 24 is dark from the west up to column 3. The rail is therefore `F3-24`, and the table gives 1051.

![Example at depth 1051](example_1051.png)

You can also run `python depth.py read F3-24`, or draw the sheet with `python depth.py show 1051` and compare.

## Using the suppressor chain

Once the class is broken:

1. Break the switch block, the quartz at (74,3,28).
2. Place TNT at (73,3,29).
3. Put the quartz back. The TNT is now powered.
4. From now on, updating any of the 27 rails (72,4,3)–(72,4,29) cuts off that update. The chain is fully reset after 6 gt and can be used again.

- **Before restarting the server, break the switch quartz to cut power to the TNT.** The broken state is not saved with the world. After a restart TNT works normally again, and touching the chain would ignite it.
- The update must reach a rail itself. Updating only the supporting blocks does nothing.
- Updates go west, east, down, up, north, south. Blocks that come before the rail in this order are still updated; only those after it are cut off.
- If a rail is touched again within 6 gt of firing, the update may not be cut off.

## Do not

| Action | Result |
|---|---|
| Click the note block twice 0.1–0.4 s apart | The trigger piston jams. Turning the lock lever on and off fixes it |
| Skip the first depths | The TNT ignites and damages the east end |
| Light TNT with flint and steel after the class is broken | Server crash |
| Place TNT where it is already powered after the class is broken | Server crash |
| Fire the suppressor chain with pistons, observers and the like | Server crash (inferred from the source code). Only a direct player action may fire it |

## If something goes wrong

| Situation | What to do |
|---|---|
| Server crash | Restore the backup. Some pistons of the machine may be out of position |
| TNT ignited | Restore the backup, or repair the east end from the schematic, then restart and begin again |
| Normal restart after success | The machine is intact; begin again from step 1 |
