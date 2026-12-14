#!/usr/bin/env python3
"""Analyze the extracted grid pages: classes, letters, blocks (the pi glyph),
digit distributions, and the centre row/column cross statistics.

Usage:
    python tools/extract_pdf.py input/organometallic-designer-iii.pdf -o /tmp/extracted.json
    python tools/analyze.py /tmp/extracted.json
"""

import argparse
import collections
import json
import statistics


def load(path):
    return json.loads(open(path).read())["pages"]


def digit_values(page):
    return [int(t) for row in page["grid"] for t in row if isinstance(t, int)]


def pi_map(blocks):
    grid = [["." for _ in range(15)] for _ in range(15)]
    for b in blocks:
        grid[b["row"]][b["col"]] = "#"
    return "\n".join(" ".join(row) for row in grid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    args = ap.parse_args()
    pages = load(args.json)

    print(f"pages: {len(pages)}")
    print("classes:", dict(collections.Counter(p["class"] for p in pages)))

    all_digits = collections.Counter()
    for p in pages:
        all_digits.update(digit_values(p))
    n = sum(all_digits.values())
    print(f"digits: {n}")
    print("  " + "  ".join(f"{d}:{all_digits[d] / n:.3f}" for d in range(10)))

    letters = [(p["page"], l) for p in pages for l in p["letters"]]
    blocks = [(p["page"], b) for p in pages for b in p["blocks"]]
    print(f"letters: {len(letters)}  blocks: {len(blocks)}")
    print("letter values:", dict(sorted(collections.Counter(
        l["letter"] for _, l in letters).items())))
    print("letter cell positions:", dict(collections.Counter(
        (l["row"], l["col"]) for _, l in letters)))

    pair_pages = collections.defaultdict(list)
    for page, l in letters:
        pair_pages[l["letter"]].append(page)
    print("letter page pairs:")
    for ch in sorted(pair_pages):
        print(f"  {ch}: {pair_pages[ch]}")

    print("block cells (raster order):")
    ordered = sorted(blocks, key=lambda pb: (pb[1]["row"], pb[1]["col"]))
    for page, b in ordered:
        print(f"  p{page:>3} ({b['row']:>2},{b['col']:>2})")
    print("block map:")
    print(pi_map([b for _, b in blocks]))

    print("block rows:", dict(sorted(collections.Counter(
        b["row"] for _, b in blocks).items())))
    print("block cols:", dict(sorted(collections.Counter(
        b["col"] for _, b in blocks).items())))

    lp = sorted(p for p, _ in letters)
    bp = sorted(p for p, _ in blocks)
    for name, ps in (("letter", lp), ("block", bp)):
        print(f"{name} pages: n={len(ps)} min={min(ps)} max={max(ps)} "
              f"mean={statistics.mean(ps):.1f} median={statistics.median(ps)}")
        gaps = [b - a for a, b in zip(ps, ps[1:])]
        print(f"  gaps: min={min(gaps)} max={max(gaps)} mean={statistics.mean(gaps):.1f}")

    # Centre row/col cross stats: 14+14 digits around (7,7) on letter pages.
    print("centre cross (14 row + 14 col digits, letters excluded):")
    diffs = collections.Counter()
    for ch, pages_ in sorted(pair_pages.items()):
        crosses = []
        for page in pages_:
            grid = pages[page - 2]["grid"]
            row = [grid[7][c] for c in range(15) if c != 7 and isinstance(grid[7][c], int)]
            col = [grid[r][7] for r in range(15) if r != 7 and isinstance(grid[r][7], int)]
            crosses.append(row + col)
        if len(crosses) == 2:
            a, b = crosses
            for x, y in zip(a, b):
                diffs[x - y] += 1
    print("  pair-difference distribution:", dict(sorted(diffs.items())))


if __name__ == "__main__":
    main()
