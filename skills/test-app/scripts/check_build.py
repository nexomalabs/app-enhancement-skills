#!/usr/bin/env python3
"""Stop before a test copy of an app can reach real services.

  check_build.py --env ../app/.env --env ../app/.env.local BUILD [BUILD ...]

Reads the values in the .env files and looks for them in each BUILD (a file, a folder, or the
http address of a local development bundle). Prints only the names, never the values.
Exit codes: 0 none found, 1 found, 2 could not check.
"""
import argparse
import os
import re
import urllib.request


def settings(path):
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*?)\s*$", line)
        if m:
            v = m[2]
            v = v[1:v.find(v[0], 1)] if v[:1] in ('"', "'") and v.find(v[0], 1) > 0 else re.sub(r"\s+#.*$", "", v)
            yield m[1], v


def contents(build):
    if re.match(r"https?://", build):
        host = re.match(r"https?://(\[[^\]]+\]|[^/:]+)", build)[1]
        if host not in ("localhost", "127.0.0.1", "[::1]"):
            raise OSError("only local addresses are read")
        with urllib.request.urlopen(build, timeout=180) as r:
            yield build, r.read()
    elif os.path.isdir(build):
        for folder, _, names in os.walk(build):
            for n in names:
                with open(os.path.join(folder, n), "rb") as f:
                    yield os.path.join(folder, n), f.read()
    else:
        with open(build, "rb") as f:
            yield build, f.read()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--env", action="append", required=True)
    p.add_argument("--allow", action="append", default=[], help="the name of a setting that may be in there")
    p.add_argument("build", nargs="+")
    a = p.parse_args()
    found, size = set(), 0
    try:
        real = [(k, v) for e in a.env for k, v in settings(e) if k not in a.allow]
        short = sorted({k for k, v in real if 0 < len(v) < 6})  # "true" or "3000" would be found in any app
        for name, data in (x for b in a.build for x in contents(b)):
            size += len(data)
            found |= {(k, name) for k, v in real if len(v) >= 6 and (v.encode() in data or v.encode("utf-16-le") in data)}
    except OSError as error:
        print("Could not check:", error)
        return 2
    if not size:
        print("Could not check: the build is empty.")
        return 2
    for k, name in sorted(found):
        print(f"REAL SETTING: {k} is in {name}")
    if short:
        print("Too short to look for, check by hand:", ", ".join(short))
    print("Do not start this build." if found else f"None of the real settings are in there ({size / 1e6:.1f} MB read).")
    if not found:
        print("Compiled or compressed files can hide a value: check the plain JavaScript where there is one.")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
