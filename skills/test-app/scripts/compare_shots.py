#!/usr/bin/env python3
"""Compare two folders of screenshots by pixel, to prove that nothing else changed.

  compare_shots.py before/ after/ [--ignore-top 162] [--level 6] [--out differences/]

Pictures are matched by file name. --ignore-top leaves out the clock (in pixels of the picture).
--out saves old, new and the changed spots side by side, for each picture that differs.
Needs Pillow (python3 -m pip install pillow). Exit codes: 0 all the same, 1 not, 2 could not compare.
"""
import argparse
import os

try:
    from PIL import Image, ImageChops
except ImportError:
    raise SystemExit("This needs Pillow: python3 -m pip install pillow")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--ignore-top", type=int, default=0)
    p.add_argument("--ignore-bottom", type=int, default=0)
    p.add_argument("--level", type=int, default=6, help="how much a colour may differ, 0-255")
    p.add_argument("--out")
    a = p.parse_args()
    old, new = ({f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg", ".jpeg"))} for d in (a.before, a.after))
    if not old & new:
        print("No picture is in both folders under the same name.")
        return 2
    same = differ = 0
    for f in sorted(old & new):
        x, y = (Image.open(os.path.join(d, f)).convert("RGB") for d in (a.before, a.after))
        if x.size != y.size:
            print(f"{f}: the size changed from {x.size} to {y.size}")
            differ += 1
            continue
        box = (0, a.ignore_top, x.width, x.height - a.ignore_bottom)
        # The strongest of the three colours: a change of hue alone must count too.
        r, g, b = ImageChops.difference(x.crop(box), y.crop(box)).split()
        mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > a.level else 0)
        where = mask.getbbox()
        if not where:
            same += 1
            continue
        differ += 1
        n = mask.histogram()[255]
        print(f"{f}: {n} pixels differ ({n / (mask.width * mask.height):.2%}), x {where[0]}-{where[2]}, y {where[1] + a.ignore_top}-{where[3] + a.ignore_top}")
        if a.out:
            os.makedirs(a.out, exist_ok=True)
            sheet = Image.new("RGB", (x.width * 3 + 32, x.height), (90, 90, 90))
            sheet.paste(x, (0, 0))
            sheet.paste(y, (x.width + 16, 0))
            sheet.paste(mask, (2 * x.width + 32, a.ignore_top))
            sheet.save(os.path.join(a.out, os.path.splitext(f)[0] + ".png"))
    for f in sorted(old ^ new):
        print(f"{f}: only in {'before' if f in old else 'after'}")
    print(f"{same} the same, {differ} different, {len(old ^ new)} without a partner")
    return 1 if differ or old ^ new else 0


if __name__ == "__main__":
    raise SystemExit(main())
