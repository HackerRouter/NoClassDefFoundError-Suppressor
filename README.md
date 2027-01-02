# NCDFE Suppressor (1.17.1)

[中文](README_ZH.md)

A machine that creates an update suppressor on vanilla 1.17.1. It makes a stack overflow land exactly inside the class initialization of `PrimedTnt` (lit TNT), which leaves that class broken until the server restarts. From then on, any powered TNT that receives an update throws `NoClassDefFoundError` (NCDFE) and cuts off the updates in progress.

# PURE AI SLOP ALERRRRRRRRRRRRT
# All documents were written by Claude Opus 5.6

## Files

| File | Content |
|---|---|
| `NCDFE Suppressor.litematic` | Schematic in 1.17.1 format, 77×11×32, 4,789 blocks |
| `USAGE_EN.md` | Operating steps and things to avoid |
| `PRINCIPLES_AND_TESTS_EN.md` | How it works, structure, test results, versions |
| `depth_table_en.csv` | Depth table: the depth for each reading, and the levers and start rail for each depth |
| `depth.py` | Depth simulator |
| `example_1051.png` | Reading example: the rail sheet at depth 1051 |

`depth_table.csv` is the same table with a Chinese header. `depth.py` reads that one, so keep both.

The schematic has two parts. All coordinates are schematic coordinates starting from 0: x east, y up, z south.

| Part | Range | Purpose |
|---|---|---|
| Trigger machine | x 0–67, 4,713 blocks | Breaks `PrimedTnt`; used once per server start |
| Suppressor chain | x 72–75, 76 blocks | Used afterwards: 27 rails, updating any of them cuts off the update, resets itself |

## Before you use it

- **Back up the world first.** In the formal tests of the trigger machine, 4 of 12 server starts ended in a crash.
- **Keep TNT off the suppressor chain until the class is broken**, or the first touch ignites it. The schematic includes this TNT; see `USAGE_EN.md` for what to do.
- Tested on 1.17.1 only. The machine does not work on 1.19 or later.

## Depth table

The columns are: depth, last rail to go dark, its coordinates, levers to set, start rail, start coordinates.

- All 501 depths from 940 to 1440 can be fired. 1441–1456 are for reading only and are marked `out of range`.
- `levers` lists the levers, out of 1–5, whose redstone blocks must be lowered. Leave the others raised. `none` means all five are raised.

## Depth simulator

Requires Python 3 and litemapy (tested with 0.11.0b0). It reads the schematic in the same folder and never writes to it.

| Command | Purpose |
|---|---|
| `python depth.py read F3-24` | Depth for the last rail that went dark |
| `python depth.py show 1051` | Draw which rails are lit and dark at this depth |
| `python depth.py fire B5-06 5` | Depth when fired from this start rail with these levers |
| `python depth.py check` | Recompute the whole depth table |
| `python depth.py cover` | Count the depths that can be reached |

`check` finds all 517 rows consistent. `cover` reports 54 start rails, 45 depths without levers, and all 501 depths with levers.
