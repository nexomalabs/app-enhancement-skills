#!/usr/bin/env python3
"""Collect measurements for performance_report.py in one JSON file.

Time a command, several times:
  measure.py perf.json --metric "Production build" --side before --runs 5 -- npm run build

Take a number the command prints, instead of the time:
  measure.py perf.json --metric "Cold start" --side before --runs 5 --read "start: ([0-9.]+) ms" -- ./start-test.sh

Add numbers measured another way (a screen film, a profiler, a log in the app):
  measure.py perf.json --metric "Open Settings" --side after --values 34 36 33

Running it again for the same metric and side replaces the old numbers; --add keeps them.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--metric", required=True)
    p.add_argument("--side", required=True, choices=["before", "after"])
    p.add_argument("--unit", default=None, help="default: ms")
    p.add_argument("--better", choices=["lower", "higher"], default=None, help="default: lower")
    p.add_argument("--group", default=None, help="for example: Start, Screens, Memory, Size")
    p.add_argument("--budget", type=float, default=None, help="the limit this should stay within")
    p.add_argument("--note", default=None)
    p.add_argument("--exact", action="store_true", help="a value that is the same each time, such as a file size: one run is enough")
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--warmup", type=int, default=1, help="first runs that do not count (default: 1)")
    p.add_argument("--read", metavar="REGEX", help="take this number from the output; the first (...) is the number")
    p.add_argument("--values", type=float, nargs="+")
    p.add_argument("--add", action="store_true")
    argv = sys.argv[1:]
    command = []
    if "--" in argv:
        cut = argv.index("--")
        argv, command = argv[:cut], argv[cut + 1:]
    a = p.parse_args(argv)
    if bool(a.values) == bool(command):
        p.error("give either --values or a command after --")
    if a.runs < 1 or a.warmup < 0:
        p.error("--runs must be 1 or more, and --warmup 0 or more")

    if a.exact:
        a.runs, a.warmup = 1, 0
    values = a.values or []
    for i in range(a.warmup + a.runs if command else 0):
        t = time.perf_counter()
        r = subprocess.run(command, capture_output=True, text=True)
        took = (time.perf_counter() - t) * 1000
        if r.returncode:
            print((r.stdout + r.stderr)[-1500:], file=sys.stderr)
            print(f"The command failed (exit {r.returncode}). Nothing was saved.", file=sys.stderr)
            return 1
        v = took
        if a.read:
            m = re.search(a.read, r.stdout + r.stderr)
            try:
                v = float(m.group(1).replace(",", ""))
            except (AttributeError, IndexError, ValueError):
                print("No number found in the output with --read. Nothing was saved.", file=sys.stderr)
                return 1
        counts = i >= a.warmup
        print(f"{'run ' + str(i - a.warmup + 1) if counts else 'warm-up'}: {v:.1f} {a.unit or 'ms'}")
        if counts:
            values.append(round(v, 3))

    data = {}
    if os.path.exists(a.file):
        with open(a.file, encoding="utf-8") as f:
            data = json.load(f)
    metrics = data.setdefault("metrics", [])
    m = next((m for m in metrics if m["name"] == a.metric), None)
    if m is None:
        m = {"name": a.metric, "unit": "ms", "better": "lower"}
        metrics.append(m)
    for key in ("unit", "better", "group", "budget", "note"):
        if getattr(a, key) is not None:
            m[key] = getattr(a, key)
    if a.exact:
        m["exact"] = True
    m[a.side] = (m.get(a.side, []) if a.add else []) + values
    os.makedirs(os.path.dirname(os.path.abspath(a.file)), exist_ok=True)
    with open(a.file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Saved {len(values)} value(s): {a.metric}, {a.side}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
