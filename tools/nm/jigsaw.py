"""Reconstruct the 106-tile jigsaw and pair its A-X letters via the periodic table."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .pages import KIND_JIGSAW, GRID_SIZE, Page, load_pages
from .periodic import Element, PeriodicTable

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWX"


def _edge(page: Page, side: str) -> tuple[str, ...]:
    grid = page.grid
    if side == "L":
        return tuple(grid[r][0] for r in range(GRID_SIZE))
    if side == "R":
        return tuple(grid[r][GRID_SIZE - 1] for r in range(GRID_SIZE))
    if side == "T":
        return tuple(grid[0])
    if side == "B":
        return tuple(grid[GRID_SIZE - 1])
    raise ValueError(side)


@dataclass(frozen=True)
class LetterPair:
    """The two tiles of a jigsaw letter and the element they point at."""

    letter: str
    start: tuple[int, int]  # normalized jigsaw (x, y)
    end: tuple[int, int]
    move: tuple[int, int]
    landing: tuple[int, int]
    period: int
    column: int
    element: Element
    start_page: Page
    end_page: Page


@dataclass(frozen=True)
class Jigsaw:
    rows: tuple[tuple[Page, ...], ...]
    offsets: tuple[int, ...]
    positions: dict[int, tuple[int, int]]  # page number -> (x, y)
    pairs: dict[str, LetterPair]

    def tile_at(self, x: int, y: int) -> Page:
        index = x - self.offsets[y]
        if not (0 <= index < len(self.rows[y])):
            raise KeyError(f"no jigsaw tile at ({x}, {y})")
        return self.rows[y][index]

    def position_of(self, page: int | Page) -> tuple[int, int]:
        if isinstance(page, Page):
            page = page.page
        return self.positions[page]

    def symbols(self) -> list[str]:
        return [self.pairs[letter].element.symbol for letter in LETTERS]

    def message(self) -> str:
        return "".join(self.symbols())


def _assemble_rows(pages: dict[int, Page]) -> tuple[list[list[Page]], list[int]]:
    jigsaw_pages = [p for p in pages.values() if p.kind == KIND_JIGSAW]
    left: dict[tuple[str, ...], Page] = {}
    right_edges: set[tuple[str, ...]] = set()
    for page in jigsaw_pages:
        l_edge, r_edge = _edge(page, "L"), _edge(page, "R")
        if l_edge in left:
            raise ValueError(f"duplicate jigsaw left edge on page {page.page}")
        left[l_edge] = page
        right_edges.add(r_edge)

    starts = [p for p in jigsaw_pages if _edge(p, "L") not in right_edges]
    chains: list[list[Page]] = []
    used: set[int] = set()
    for start in starts:
        chain = [start]
        used.add(start.page)
        current = start
        while True:
            nxt = left.get(_edge(current, "R"))
            if nxt is None:
                break
            if nxt.page in used:
                raise ValueError(f"jigsaw horizontal cycle involving page {nxt.page}")
            chain.append(nxt)
            used.add(nxt.page)
            current = nxt
        chains.append(chain)
    if len(used) != len(jigsaw_pages):
        raise ValueError(f"jigsaw rows cover {len(used)}/{len(jigsaw_pages)} pages")

    # Vertical matching: bottom edge of a tile equals top edge of the tile below.
    above_chain: dict[int, tuple[int, int]] = {}  # chain index -> (above chain index, delta)
    below_chain: dict[int, int] = {}
    for ai, a_row in enumerate(chains):
        top_of_b: dict[tuple[str, ...], int] | None = None
        for bi, b_row in enumerate(chains):
            if ai == bi:
                continue
            top_index = {_edge(page, "T"): j for j, page in enumerate(b_row)}
            deltas: set[int] = set()
            for i, page in enumerate(a_row):
                j = top_index.get(_edge(page, "B"))
                if j is not None:
                    deltas.add(i - j)
            if not deltas:
                continue
            if len(deltas) != 1:
                raise ValueError(f"inconsistent vertical offsets between rows {ai} and {bi}")
            if bi in above_chain:
                raise ValueError(f"row {bi} has multiple rows above it")
            above_chain[bi] = (ai, deltas.pop())
            below_chain[ai] = bi

    roots = [i for i in range(len(chains)) if i not in above_chain]
    if len(roots) != 1:
        raise ValueError(f"expected one top jigsaw row, found {len(roots)}")
    order: list[int] = []
    current = roots[0]
    while True:
        order.append(current)
        if current not in below_chain:
            break
        current = below_chain[current]
    if len(order) != len(chains):
        raise ValueError("jigsaw rows are not a single connected stack")

    ordered_rows = [chains[i] for i in order]
    offsets = [0] * len(ordered_rows)
    for pos in range(1, len(ordered_rows)):
        prev_idx, next_idx = order[pos - 1], order[pos]
        delta = above_chain[next_idx][1]
        offsets[pos] = offsets[pos - 1] + delta
    return ordered_rows, offsets


def _pair_letters(
    positions: dict[int, tuple[int, int]],
    page_by_pos: dict[tuple[int, int], Page],
    table: PeriodicTable,
) -> dict[str, LetterPair]:
    by_letter: dict[str, list[tuple[int, int]]] = {}
    for (x, y), page in page_by_pos.items():
        letter = page.centre_letter
        if letter:
            by_letter.setdefault(letter, []).append((x, y))

    missing = [letter for letter in LETTERS if len(by_letter.get(letter, [])) != 2]
    if missing:
        raise ValueError(f"expected exactly two jigsaw tiles for each A-X; bad: {missing}")
    extra = set(by_letter) - set(LETTERS)
    if extra:
        raise ValueError(f"unexpected centre letters: {sorted(extra)}")

    pairs: dict[str, LetterPair] = {}
    for letter in LETTERS:
        p1, p2 = by_letter[letter]
        candidates: list[LetterPair] = []
        for start, end in ((p1, p2), (p2, p1)):
            move = (end[0] - start[0], end[1] - start[1])
            landing = (end[0] + move[0], end[1] + move[1])
            element = table.element_at_jigsaw(*landing)
            if element is not None:
                candidates.append(
                    LetterPair(
                        letter=letter,
                        start=start,
                        end=end,
                        move=move,
                        landing=landing,
                        period=element.period,
                        column=element.column,
                        element=element,
                        start_page=page_by_pos[start],
                        end_page=page_by_pos[end],
                    )
                )
        if len(candidates) != 1:
            raise ValueError(
                f"letter {letter}: expected exactly one direction to land on an element, "
                f"got {[(c.move, c.element.symbol) for c in candidates]}"
            )
        pairs[letter] = candidates[0]
    return pairs


def build_jigsaw(
    pages: dict[int, Page],
    table: PeriodicTable | None = None,
) -> Jigsaw:
    if table is None:
        table = PeriodicTable()
    rows, offsets = _assemble_rows(pages)

    positions: dict[int, tuple[int, int]] = {}
    page_by_pos: dict[tuple[int, int], Page] = {}
    for y, (row, offset) in enumerate(zip(rows, offsets)):
        for index, page in enumerate(row):
            pos = (index + offset, y)
            if pos in page_by_pos:
                raise ValueError(f"duplicate jigsaw position {pos}")
            positions[page.page] = pos
            page_by_pos[pos] = page

    pairs = _pair_letters(positions, page_by_pos, table)
    return Jigsaw(
        rows=tuple(tuple(row) for row in rows),
        offsets=tuple(offsets),
        positions=positions,
        pairs=pairs,
    )


if __name__ == "__main__":
    pages = load_pages()
    jigsaw = build_jigsaw(pages)
    print("row offsets:", jigsaw.offsets)
    print("row lengths:", [len(row) for row in jigsaw.rows])
    print("symbols A-X:", " ".join(jigsaw.symbols()))
    print("message:", jigsaw.message())
