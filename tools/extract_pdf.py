#!/usr/bin/env python3
"""Extract the 585 15x15 digit grids from organometallic-designer-iii.pdf.

The PDF's title page is page 1; pages 2..586 are grid pages.  Each grid page is
15 lines of 15 glyphs.  76 pages contain one non-digit glyph (48 letters A-X,
each twice, all at the centre cell; 28 U+2588 FULL BLOCK glyphs).

Usage:
    python tools/extract_pdf.py input/organometallic-designer-iii.pdf -o extracted.json
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def pdf_to_text(pdf_path: Path) -> str:
    return subprocess.run(
        ["pdftotext", str(pdf_path), "-"],
        check=True, capture_output=True, text=True,
    ).stdout


def parse_pages(raw: str):
    """Yield dicts for each grid page. Title page is skipped."""
    pages = raw.split("\f")
    for page_index, page in enumerate(pages[1:], start=2):
        lines = [ln for ln in page.strip().splitlines() if ln.strip()]
        if len(lines) != 15:
            continue
        grid = [ln.split() for ln in lines]
        if any(len(row) != 15 for row in grid):
            raise ValueError(f"page {page_index}: not 15x15")
        yield page_index, grid


def classify(grid):
    """Page class from the parity of rows 1-14.

    ALLODD / ALLEVEN pages have every row1-14 digit odd / even.
    Row 0 is always exempt (uniform random) and is not used.
    """
    vals = [int(tok) for row in grid[1:] for tok in row if tok.isdigit()]
    odd = sum(1 for v in vals if v % 2)
    even = len(vals) - odd
    if odd == 0:
        return "ALLEVEN"
    if even == 0:
        return "ALLODD"
    return "MIXED"


def extract(pdf_path: Path):
    pages = []
    for index, grid in parse_pages(pdf_to_text(pdf_path)):
        letters, blocks = [], []
        for r in range(15):
            for c in range(15):
                tok = grid[r][c]
                if tok.isdigit():
                    continue
                if tok == "\u2588":
                    blocks.append({"row": r, "col": c})
                elif tok.isalpha():
                    letters.append({"row": r, "col": c, "letter": tok})
        pages.append({
            "page": index,
            "class": classify(grid),
            "grid": [[int(tok) if tok.isdigit() else tok for tok in row]
                     for row in grid],
            "letters": letters,
            "blocks": blocks,
        })
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()

    data = {
        "source": str(args.pdf),
        "pages": extract(Path(args.pdf)),
    }
    if args.out == "-":
        json.dump(data, sys.stdout, indent=1)
    else:
        Path(args.out).write_text(json.dumps(data, indent=1))
        print(f"wrote {args.out}: {len(data['pages'])} grid pages")


if __name__ == "__main__":
    main()
