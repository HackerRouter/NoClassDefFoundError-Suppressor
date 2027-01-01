import argparse
import csv
import re
import sys
from pathlib import Path

from litemapy import Schematic

HERE = Path(__file__).resolve().parent
LOCKS = [(8, 2), (4, 4), (6, 7), (3, 9), (6, 12)]
NOTE_RAIL = (10, 6, 2)
END_RAIL = (65, 5, 15)
AROUND = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
FIRST_X, FIRST_Z, ROWS = 10, 2, 29


def add(p, d):
    return p[0] + d[0], p[1] + d[1], p[2] + d[2]


def label(p):
    k = p[0] - FIRST_X
    return f"{'ABCDEFG'[k // 8]}{k % 8 + 1}-{p[2] - FIRST_Z:02d}"


def locate(name):
    m = re.fullmatch(r"([A-G])([1-8])-(\d{1,2})", name.strip().upper())
    if not m or int(m[3]) >= ROWS:
        raise SystemExit(f"Bad rail label: {name}")
    x = FIRST_X + "ABCDEFG".index(m[1]) * 8 + int(m[2]) - 1
    return x, 5 if m[2] == "8" else 6, FIRST_Z + int(m[3])


def load(path):
    region = next(iter(Schematic.load(str(path)).regions.values()))
    rails, power = {}, set()
    for x in region.range_x():
        for y in range(5, 8):
            for z in region.range_z():
                block = region[x, y, z]
                if block.id == "minecraft:powered_rail":
                    rails[x, y, z] = dict(block.properties())["shape"].startswith("ascending")
                elif block.id == "minecraft:redstone_block" and y == 5:
                    power.add((x, y, z))
    return rails, power


def simulate(rails, power, start, levers=()):
    power = power | {(LOCKS[i - 1][0], 7, LOCKS[i - 1][1]) for i in levers}
    lit = dict.fromkeys(rails, True)
    events = []

    def powered(p):
        return (p[0], p[1] - 1, p[2]) in power or (p[0], p[1] + 1, p[2]) in power

    def following(p, west):
        x, y, z = p
        if west:
            return [(x - 1, y + 1, z)] if rails[p] else [(x - 1, y, z), (x - 1, y - 1, z)]
        return [(x + 1, y, z), (x + 1, y - 1, z)]

    def search(p, west, step):
        return step < 8 and any(
            q in rails and lit[q] and (powered(q) or search(q, west, step + 1)) for q in following(p, west)
        )

    def notify(p, depth):
        for d in AROUND:
            update(add(p, d), depth)

    def update(p, depth):
        if p not in rails:
            return
        state = powered(p) or search(p, True, 0) or search(p, False, 0)
        if state == lit[p]:
            return
        lit[p] = state
        events.append((p, depth + 1))
        if rails[p]:
            notify(add(p, (0, 1, 0)), depth + 1)
        notify(p, depth + 1)
        notify(add(p, (0, -1, 0)), depth + 1)

    update(start, 0)
    return events


def end_depth(events):
    return next((d for p, d in events if p == END_RAIL), None)


def rows():
    with open(HERE / "depth_table.csv", newline="", encoding="utf-8") as f:
        return list(csv.reader(f))[1:]


def cut(events, depth):
    for i, (_, d) in enumerate(events):
        if d == depth:
            return events[: i + 1]
    raise SystemExit(f"Depth {depth} is never reached")


def show(rails, events):
    dark = {p for p, _ in events}
    last = events[-1][0]
    print("   " + "".join("  " + "ABCDEFG"[k] + "1     " for k in range(7)))
    for z in range(FIRST_Z, FIRST_Z + ROWS):
        line = ""
        for x in range(FIRST_X, FIRST_X + 56):
            p = next((q for q in ((x, 6, z), (x, 5, z)) if q in rails), None)
            line += (" " if (x - FIRST_X) % 8 == 0 else "") + (" " if p is None else "@" if p == last else "#" if p in dark else ".")
        print(f"{z - FIRST_Z:3d} {line}")
    print(f"last {label(last)}  dark {len(dark)}  (# dark, . lit, @ last)")


def main():
    sys.setrecursionlimit(200000)
    parser = argparse.ArgumentParser(description="Depth model of the powered rail sheet in the schematic")
    parser.add_argument("--schematic", default=HERE / "NCDFE Suppressor.litematic")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="recompute every row of depth_table.csv")
    sub.add_parser("cover", help="count reachable depths with and without the levers")
    p = sub.add_parser("read", help="depth for the last rail that went dark")
    p.add_argument("rail")
    p = sub.add_parser("show", help="draw the sheet after an overflow at the given depth")
    p.add_argument("depth", type=int)
    p = sub.add_parser("fire", help="depth at the TNT for a start rail and lever set")
    p.add_argument("rail")
    p.add_argument("levers", nargs="*", type=int, choices=range(1, 6))
    args = parser.parse_args()
    rails, power = load(args.schematic)

    if args.command == "check":
        events = simulate(rails, power, NOTE_RAIL)
        first, bad, tried = {}, 0, 0
        for q, d in events:
            first.setdefault(d, q)
        for depth, last, last_at, levers, start, start_at in rows():
            q = first[int(depth)]
            ok = label(q) == last and " ".join(map(str, q)) == last_at
            if start_at:
                tried += 1
                at = tuple(map(int, start_at.split()))
                ok = ok and label(at) == start
                ok = ok and end_depth(simulate(rails, power, at, map(int, re.findall(r"\d", levers)))) == int(depth)
            if not ok:
                bad += 1
                print("mismatch", depth, last, levers, start)
        print(f"rows {len(rows())}  with start {tried}  mismatched {bad}")
        return bad > 0
    if args.command == "cover":
        starts = {tuple(map(int, r[5].split())) for r in rows() if r[5]}
        plain, full = set(), set()
        for at in starts:
            for mask in range(32):
                d = end_depth(simulate(rails, power, at, [i + 1 for i in range(5) if mask >> i & 1]))
                if d and 940 <= d <= 1440:
                    full.add(d)
                    if not mask:
                        plain.add(d)
        print(f"starts {len(starts)}  depths without levers {len(plain)}  with levers {len(full)}  of 501")
    elif args.command == "read":
        target = locate(args.rail)
        best = 0
        for q, d in simulate(rails, power, NOTE_RAIL):
            if d > best:
                best = d
                if q == target:
                    print(f"depth {d}")
                    return 0
        print("That rail is never the deepest one so far")
        return 1
    elif args.command == "show":
        show(rails, cut(simulate(rails, power, NOTE_RAIL), args.depth))
    else:
        events = simulate(rails, power, locate(args.rail), args.levers)
        print(f"depth {end_depth(events)}  dark {len({p for p, _ in events})}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
