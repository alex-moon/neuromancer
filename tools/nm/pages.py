"""Load and classify the 585 15x15 grid pages of organometallic-designer-iii.

Primary source is `input/all.txt` (a `pdftotext` dump; no PDF library needed).
PDF page 1 is the cover; grid pages are numbered 2..586.

Each page belongs to one of six detailed kinds (five puzzle categories, with
border pages split by parity):

    letter_picture  — 10 pages hiding a large digit-drawn letter (colour hint)
    black_square    — 28 pages containing one block glyph instead of a digit
    border_odd      — 187 pages whose body digits are all odd
    border_even     — 29 pages whose body digits are all even
    static          — 225 mixed-parity pages (the central 15x15 screen)
    jigsaw          — 106 pages whose edges match other pages
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ALL_TXT = REPO_ROOT / "input" / "all.txt"
DEFAULT_METADATA = REPO_ROOT / "pages_metadata.json"

GRID_SIZE = 15
BLOCK_CHAR = "█"

KIND_LETTER_PICTURE = "letter_picture"
KIND_BLACK_SQUARE = "black_square"
KIND_BORDER_ODD = "border_odd"
KIND_BORDER_EVEN = "border_even"
KIND_STATIC = "static"
KIND_JIGSAW = "jigsaw"

ALL_KINDS = (
    KIND_LETTER_PICTURE,
    KIND_BLACK_SQUARE,
    KIND_BORDER_ODD,
    KIND_BORDER_EVEN,
    KIND_STATIC,
    KIND_JIGSAW,
)

BOARD_KINDS = (KIND_BORDER_ODD, KIND_BORDER_EVEN, KIND_STATIC)

EXPECTED_COUNTS = {
    KIND_LETTER_PICTURE: 10,
    KIND_BLACK_SQUARE: 28,
    KIND_BORDER_ODD: 187,
    KIND_BORDER_EVEN: 29,
    KIND_STATIC: 225,
    KIND_JIGSAW: 106,
}

# Fallback identification of the ten letter-picture pages if metadata is absent.
KNOWN_LETTER_PICTURE_PAGES = frozenset({26, 56, 61, 97, 147, 235, 380, 415, 418, 521})


@dataclass(frozen=True)
class Page:
    """One 15x15 grid page (PDF page numbers 2..586)."""

    page: int
    grid: tuple[tuple[str, ...], ...]
    header: tuple[int, ...]
    body: tuple[tuple[str, ...], ...]
    kind: str
    hidden_shape: dict | None = None

    @property
    def centre(self) -> str:
        """Centre token grid[7][7]."""
        return self.grid[7][7]

    @property
    def centre_letter(self) -> str | None:
        tok = self.grid[7][7]
        return tok if tok.isalpha() else None

    @property
    def has_block(self) -> bool:
        return any(tok == BLOCK_CHAR for row in self.grid for tok in row)

    @property
    def body_digit_count(self) -> int:
        return sum(1 for row in self.body for tok in row if tok.isdigit())

    @property
    def body_is_all_digits(self) -> bool:
        return all(tok.isdigit() for row in self.body for tok in row)

    def cell(self, row: int, col: int) -> str:
        """0-based cell access."""
        return self.grid[row][col]

    def cell1(self, row: int, col: int) -> str:
        """1-based cell access, counting the header as row 1."""
        return self.grid[row - 1][col - 1]

    def body_digits(self) -> tuple[int, ...]:
        """Body digits in row-major order; raises if any body cell is non-digit."""
        return tuple(int(tok) for row in self.body for tok in row)


def load_grids(path: Path | str = DEFAULT_ALL_TXT) -> dict[int, tuple[tuple[str, ...], ...]]:
    """Parse `input/all.txt` into page number -> 15x15 token grid."""
    text = Path(path).read_text(encoding="utf-8")
    chunks = text.split("\f")
    grids: dict[int, tuple[tuple[str, ...], ...]] = {}
    for index, chunk in enumerate(chunks):
        lines = [ln for ln in chunk.strip().splitlines() if ln.strip()]
        if len(lines) != GRID_SIZE:
            continue  # cover or trailing empty chunk
        rows = tuple(tuple(ln.split()) for ln in lines)
        if any(len(row) != GRID_SIZE for row in rows):
            raise ValueError(f"page chunk {index}: grid is not {GRID_SIZE}x{GRID_SIZE}")
        grids[index + 1] = rows
    if sorted(grids) != list(range(2, 587)):
        raise ValueError(
            f"expected 585 grid pages numbered 2..586, got {len(grids)} pages"
        )
    return grids


def load_metadata(path: Path | str = DEFAULT_METADATA) -> dict[int, dict]:
    """Load pages_metadata.json keyed by 1-based PDF page number."""
    p = Path(path)
    if not p.exists():
        return {}
    raw = json.loads(p.read_text(encoding="utf-8"))
    out: dict[int, dict] = {}
    for key, value in raw.items():
        out[int(key) + 1] = value
    return out


def _edge_index(
    grids: dict[int, tuple[tuple[str, ...], ...]], edge_getter
) -> dict[tuple[str, ...], list[int]]:
    index: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for page_no, grid in grids.items():
        index[edge_getter(grid)].append(page_no)
    return index


def find_jigsaw_pages(grids: dict[int, tuple[tuple[str, ...], ...]]) -> set[int]:
    """Pages whose edge row/column matches an edge of another page."""
    left = _edge_index(grids, lambda g: tuple(g[r][0] for r in range(GRID_SIZE)))
    right = _edge_index(grids, lambda g: tuple(g[r][14] for r in range(GRID_SIZE)))
    top = _edge_index(grids, lambda g: tuple(g[0]))
    bottom = _edge_index(grids, lambda g: tuple(g[14]))

    def matches(edge: tuple[str, ...], index, page_no: int) -> bool:
        return any(other != page_no for other in index.get(edge, ()))

    jigsaw: set[int] = set()
    for page_no, grid in grids.items():
        l_edge = tuple(grid[r][0] for r in range(GRID_SIZE))
        r_edge = tuple(grid[r][14] for r in range(GRID_SIZE))
        t_edge = tuple(grid[0])
        b_edge = tuple(grid[14])
        if (
            matches(r_edge, left, page_no)
            or matches(l_edge, right, page_no)
            or matches(b_edge, top, page_no)
            or matches(t_edge, bottom, page_no)
        ):
            jigsaw.add(page_no)
    return jigsaw


def classify_grid(
    page_no: int,
    grid: tuple[tuple[str, ...], ...],
    jigsaw_pages: set[int],
    metadata: dict[int, dict],
) -> str:
    if any(tok == BLOCK_CHAR for row in grid for tok in row):
        return KIND_BLACK_SQUARE

    vals = [int(tok) for row in grid[1:] for tok in row if tok.isdigit()]
    if vals:
        odd = sum(v & 1 for v in vals)
        if odd == len(vals):
            return KIND_BORDER_ODD
        if odd == 0:
            return KIND_BORDER_EVEN

    if page_no in jigsaw_pages:
        return KIND_JIGSAW

    meta = metadata.get(page_no, {})
    if meta.get("hidden_shape") or page_no in KNOWN_LETTER_PICTURE_PAGES:
        return KIND_LETTER_PICTURE

    return KIND_STATIC


def load_pages(
    all_txt: Path | str = DEFAULT_ALL_TXT,
    metadata: Path | str = DEFAULT_METADATA,
) -> dict[int, Page]:
    """Load all 585 grid pages, classified, keyed by 1-based PDF page number."""
    grids = load_grids(all_txt)
    meta = load_metadata(metadata)
    jigsaw_pages = find_jigsaw_pages(grids)

    pages: dict[int, Page] = {}
    for page_no, grid in grids.items():
        header = tuple(int(tok) for tok in grid[0])
        body = grid[1:]
        kind = classify_grid(page_no, grid, jigsaw_pages, meta)
        pages[page_no] = Page(
            page=page_no,
            grid=grid,
            header=header,
            body=body,
            kind=kind,
            hidden_shape=meta.get(page_no, {}).get("hidden_shape"),
        )
    return pages


def kind_counts(pages: dict[int, Page]) -> Counter:
    return Counter(page.kind for page in pages.values())
