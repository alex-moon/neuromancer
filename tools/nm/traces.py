"""Trace candidate A-X phrases through the reconstructed puzzle structures.

Phase 3 harness:
    - trace_phrase(): map each letter to its jigsaw pair / element
    - trace_path(): apply each letter's move vector from a starting table cell
    - scan_paths(): try trace_path() from every periodic-table cell
    - page_trace(): expose the two jigsaw pages belonging to each letter
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .jigsaw import LETTERS, Jigsaw, LetterPair, build_jigsaw
from .pages import Page, load_pages
from .periodic import COLUMNS, PERIODS, Element, PeriodicTable

SPACES = set(" \t\r\n")


class InvalidPhraseError(ValueError):
    """Raised when a phrase contains characters outside A-X."""


def normalize_phrase(phrase: str) -> str:
    """Uppercase a phrase, ignore whitespace, and require only A-X letters."""
    text = "".join(ch for ch in phrase.upper() if ch not in SPACES)
    invalid = sorted(set(ch for ch in text if ch not in LETTERS))
    if invalid:
        raise InvalidPhraseError(
            f"phrase must use only letters A-X; invalid characters: {''.join(invalid)!r}"
        )
    if not text:
        raise InvalidPhraseError("phrase is empty")
    return text


@lru_cache(maxsize=1)
def default_jigsaw() -> Jigsaw:
    return build_jigsaw(load_pages())


@dataclass(frozen=True)
class LetterTrace:
    position: int  # 1-based position in the phrase
    letter: str
    pair: LetterPair

    @property
    def element(self) -> Element:
        return self.pair.element

    @property
    def symbol(self) -> str:
        return self.pair.element.symbol

    @property
    def atomic_number(self) -> int:
        return self.pair.element.atomic_number

    @property
    def period(self) -> int:
        return self.pair.period

    @property
    def column(self) -> int:
        return self.pair.column

    @property
    def move(self) -> tuple[int, int]:
        return self.pair.move

    @property
    def landing(self) -> tuple[int, int]:
        return self.pair.landing


@dataclass(frozen=True)
class PhraseTrace:
    phrase: str
    letters: tuple[LetterTrace, ...]

    @property
    def pairs(self) -> tuple[LetterPair, ...]:
        return tuple(lt.pair for lt in self.letters)

    @property
    def symbols(self) -> tuple[str, ...]:
        return tuple(lt.symbol for lt in self.letters)

    @property
    def atomic_numbers(self) -> tuple[int, ...]:
        return tuple(lt.atomic_number for lt in self.letters)

    @property
    def cells(self) -> tuple[tuple[int, int], ...]:
        """Landing (period, column) cell for each letter."""
        return tuple((lt.period, lt.column) for lt in self.letters)

    @property
    def moves(self) -> tuple[tuple[int, int], ...]:
        return tuple(lt.move for lt in self.letters)

    def symbol_string(self, sep: str = "") -> str:
        return sep.join(self.symbols)


def trace_phrase(
    phrase: str,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
) -> PhraseTrace:
    """Map every letter of an A-X phrase to its element via the jigsaw pair."""
    text = normalize_phrase(phrase)
    if jigsaw is None:
        jigsaw = default_jigsaw() if table is None else build_jigsaw(load_pages(), table)
    letters = tuple(
        LetterTrace(position=index, letter=letter, pair=jigsaw.pairs[letter])
        for index, letter in enumerate(text, start=1)
    )
    return PhraseTrace(phrase=text, letters=letters)


@dataclass(frozen=True)
class PathStep:
    step: int  # 0 = start cell, 1..n = after applying phrase letters
    letter: str | None
    move: tuple[int, int] | None
    period: int
    column: int
    in_bounds: bool
    element: Element | None

    @property
    def symbol(self) -> str | None:
        return self.element.symbol if self.element is not None else None


@dataclass(frozen=True)
class PathTrace:
    phrase: str
    start: tuple[int, int]  # (period, column)
    steps: tuple[PathStep, ...]

    @property
    def all_in_bounds(self) -> bool:
        return all(step.in_bounds for step in self.steps)

    @property
    def all_on_elements(self) -> bool:
        return all(step.element is not None for step in self.steps)

    @property
    def symbols(self) -> tuple[str | None, ...]:
        return tuple(step.symbol for step in self.steps)


def trace_path(
    phrase: str,
    start_period: int,
    start_column: int,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
) -> PathTrace:
    """Apply the phrase's letter move vectors in order from a table cell.

    Move vectors are in jigsaw coordinates, where x maps to table column and
    y maps to table period; (dx, dy) therefore updates (column, period).
    """
    if table is None:
        table = PeriodicTable()
    trace = trace_phrase(phrase, jigsaw=jigsaw, table=table)

    def cell(period: int, column: int) -> tuple[int, int, bool, Element | None]:
        in_bounds = 1 <= period <= PERIODS and 1 <= column <= COLUMNS
        return period, column, in_bounds, (table.element_at(period, column) if in_bounds else None)

    steps: list[PathStep] = []

    def add_step(step: int, letter: str | None, move: tuple[int, int] | None,
                 period: int, column: int) -> None:
        p, c, in_bounds, element = cell(period, column)
        steps.append(PathStep(step, letter, move, p, c, in_bounds, element))

    period, column = start_period, start_column
    add_step(0, None, None, period, column)
    for index, lt in enumerate(trace.letters, start=1):
        dx, dy = lt.move
        column += dx
        period += dy
        add_step(index, lt.letter, lt.move, period, column)

    return PathTrace(phrase=trace.phrase, start=(start_period, start_column), steps=tuple(steps))


def scan_paths(
    phrase: str,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
    all_in_bounds_only: bool = False,
    all_on_elements_only: bool = False,
) -> list[PathTrace]:
    """Run trace_path() from every periodic-table cell (row-major order)."""
    if table is None:
        table = PeriodicTable()
    results: list[PathTrace] = []
    for period in range(1, PERIODS + 1):
        for column in range(1, COLUMNS + 1):
            path = trace_path(
                phrase,
                period,
                column,
                jigsaw=jigsaw,
                table=table,
            )
            if all_in_bounds_only and not path.all_in_bounds:
                continue
            if all_on_elements_only and not path.all_on_elements:
                continue
            results.append(path)
    return results


@dataclass(frozen=True)
class TileOccurrence:
    """One of the two jigsaw tiles carrying a letter (1-based index)."""

    letter: str
    index: int
    position: tuple[int, int]
    page: Page


@dataclass(frozen=True)
class PairPath:
    """One directed path between two letter occurrences, plus repeated landing."""

    first_letter: str
    second_letter: str
    start_letter: str
    end_letter: str
    start_index: int
    end_index: int
    start: tuple[int, int]
    end: tuple[int, int]
    move: tuple[int, int]
    landing: tuple[int, int]
    element: Element | None
    start_page: Page
    end_page: Page

    @property
    def label(self) -> str:
        return f"{self.start_letter}{self.start_index}->{self.end_letter}{self.end_index}"

    @property
    def hit(self) -> bool:
        return self.element is not None

    @property
    def symbol(self) -> str | None:
        return self.element.symbol if self.element is not None else None


@dataclass(frozen=True)
class PhrasePairPaths:
    position: int  # 1-based index of first_letter in the phrase
    first_letter: str
    second_letter: str
    paths: tuple[PairPath, ...]  # 4 first->second then 4 second->first

    @property
    def hits(self) -> tuple[PairPath, ...]:
        return tuple(path for path in self.paths if path.hit)


def letter_occurrences(
    letter: str,
    *,
    jigsaw: Jigsaw | None = None,
) -> tuple[TileOccurrence, TileOccurrence]:
    """The two jigsaw occurrences of a letter, ordered by (x, y) position."""
    letter = letter.upper()
    if letter not in LETTERS:
        raise InvalidPhraseError(f"letter must be A-X, got {letter!r}")
    if jigsaw is None:
        jigsaw = default_jigsaw()
    pair = jigsaw.pairs[letter]
    items = [
        (jigsaw.positions[pair.start_page.page], pair.start_page),
        (jigsaw.positions[pair.end_page.page], pair.end_page),
    ]
    items.sort(key=lambda item: item[0])
    return tuple(
        TileOccurrence(letter=letter, index=index, position=pos, page=page)
        for index, (pos, page) in enumerate(items, start=1)
    )


def trace_pair_paths(
    first: str,
    second: str,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
) -> tuple[PairPath, ...]:
    """Return all eight occurrence paths for an unordered pair {first, second}.

    Four paths go first -> second and four go second -> first.  For each path
    the move vector is applied once more from the destination; `element` is
    set when that landing coordinate is an element cell.
    """
    first, second = first.upper(), second.upper()
    if jigsaw is None:
        jigsaw = default_jigsaw() if table is None else build_jigsaw(load_pages(), table)
    if table is None:
        table = PeriodicTable()

    occ_first = letter_occurrences(first, jigsaw=jigsaw)
    occ_second = letter_occurrences(second, jigsaw=jigsaw)

    paths: list[PairPath] = []
    for a_letter, b_letter, occ_a, occ_b in (
        (first, second, occ_first, occ_second),
        (second, first, occ_second, occ_first),
    ):
        for src in occ_a:
            for dst in occ_b:
                move = (
                    dst.position[0] - src.position[0],
                    dst.position[1] - src.position[1],
                )
                landing = (
                    dst.position[0] + move[0],
                    dst.position[1] + move[1],
                )
                element = table.element_at_jigsaw(*landing)
                paths.append(
                    PairPath(
                        first_letter=first,
                        second_letter=second,
                        start_letter=a_letter,
                        end_letter=b_letter,
                        start_index=src.index,
                        end_index=dst.index,
                        start=src.position,
                        end=dst.position,
                        move=move,
                        landing=landing,
                        element=element,
                        start_page=src.page,
                        end_page=dst.page,
                    )
                )
    return tuple(paths)


def trace_phrase_pairs(
    phrase: str,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
    cyclic: bool = False,
) -> tuple[PhrasePairPaths, ...]:
    """Trace the eight occurrence paths for every consecutive letter pair."""
    text = normalize_phrase(phrase)
    if jigsaw is None:
        jigsaw = default_jigsaw() if table is None else build_jigsaw(load_pages(), table)
    if table is None:
        table = PeriodicTable()
    letters = list(text)
    pairs = list(zip(letters, letters[1:]))
    if cyclic and len(letters) > 1:
        pairs.append((letters[-1], letters[0]))
    return tuple(
        PhrasePairPaths(
            position=index,
            first_letter=a,
            second_letter=b,
            paths=trace_pair_paths(a, b, jigsaw=jigsaw, table=table),
        )
        for index, (a, b) in enumerate(pairs, start=1)
    )


@dataclass(frozen=True)
class PageTraceEntry:
    position: int
    letter: str
    start_page: Page
    end_page: Page

    @property
    def page_numbers(self) -> tuple[int, int]:
        return (self.start_page.page, self.end_page.page)

    @property
    def headers(self) -> tuple[tuple[int, ...], tuple[int, ...]]:
        return (self.start_page.header, self.end_page.header)

    @property
    def centre_tokens(self) -> tuple[str, str]:
        return (self.start_page.centre, self.end_page.centre)

    @property
    def page_pair(self) -> tuple[Page, Page]:
        return (self.start_page, self.end_page)


def page_trace(
    phrase: str,
    *,
    jigsaw: Jigsaw | None = None,
    table: PeriodicTable | None = None,
) -> tuple[PageTraceEntry, ...]:
    """Return the two jigsaw pages for every letter of the phrase."""
    trace = trace_phrase(phrase, jigsaw=jigsaw, table=table)
    return tuple(
        PageTraceEntry(
            position=lt.position,
            letter=lt.letter,
            start_page=lt.pair.start_page,
            end_page=lt.pair.end_page,
        )
        for lt in trace.letters
    )


def format_phrase_trace(trace: PhraseTrace) -> str:
    lines = [
        f"Phrase: {trace.phrase}",
        f"Symbols: {' '.join(trace.symbols)}",
        f"Joined:  {trace.symbol_string()}",
        f"Atomic numbers: {list(trace.atomic_numbers)}",
        "Per letter:",
    ]
    for lt in trace.letters:
        lines.append(
            f"  {lt.position:2d} {lt.letter} -> {lt.symbol:2s} "
            f"(Z={lt.atomic_number:3d}, period {lt.period}, col {lt.column:2d}, "
            f"move {lt.move}, landing {lt.landing}, pages {lt.pair.start_page.page}/{lt.pair.end_page.page})"
        )
    return "\n".join(lines)


def format_path_trace(path: PathTrace) -> str:
    lines = [f"Path for {path.phrase} from start cell (period {path.start[0]}, col {path.start[1]}):"]
    for step in path.steps:
        label = "start" if step.step == 0 else f"{step.step:2d} {step.letter} {step.move}"
        symbol = step.symbol if step.symbol is not None else "·"
        bounds = "" if step.in_bounds else " [OUT OF BOUNDS]"
        lines.append(
            f"  {label:>14s} -> ({step.period}, {step.column:2d}) {symbol}{bounds}"
        )
    lines.append(
        f"All in bounds: {path.all_in_bounds}; all on elements: {path.all_on_elements}"
    )
    return "\n".join(lines)


def main() -> int:  # pragma: no cover - CLI helper
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("phrase")
    ap.add_argument("--path", nargs=2, type=int, metavar=("PERIOD", "COL"),
                    help="also trace sequential letter moves from a periodic-table cell")
    ap.add_argument("--scan-paths", action="store_true",
                    help="scan letter-move paths from all 7x32 starting cells")
    ap.add_argument("--pages", action="store_true", help="show page trace")
    ap.add_argument("--pairs", action="store_true",
                    help="show the eight occurrence paths for each consecutive letter pair")
    args = ap.parse_args()

    trace = trace_phrase(args.phrase)
    print(format_phrase_trace(trace))

    if args.pages:
        print("\nPage pairs:")
        for entry in page_trace(args.phrase):
            h1, h2 = entry.headers
            c1, c2 = entry.centre_tokens
            print(
                f"  {entry.position:2d} {entry.letter}: pages {entry.start_page.page}/{entry.end_page.page} "
                f"centres {c1}/{c2} headers {h1}/{h2}"
            )

    if args.path is not None:
        print()
        print(format_path_trace(trace_path(args.phrase, args.path[0], args.path[1])))

    if args.pairs:
        print("\nConsecutive letter-pair paths (8 per pair):")
        for pair in trace_phrase_pairs(args.phrase):
            hits = pair.hits
            hit_text = ", ".join(f"{p.label}->{p.symbol}" for p in hits) or "none"
            print(
                f"  {pair.position:2d} {pair.first_letter}{pair.second_letter}: "
                f"{len(hits)}/8 hits  [{hit_text}]"
            )

    if args.scan_paths:
        paths = scan_paths(args.phrase)
        in_bounds = [p for p in paths if p.all_in_bounds]
        on_elements = [p for p in paths if p.all_on_elements]
        print(
            f"\nScan from all {len(paths)} cells: "
            f"{len(in_bounds)} all-in-bounds paths, {len(on_elements)} all-on-elements paths"
        )
        for path in on_elements[:20]:
            print(f"  start {path.start}: {' '.join(s or '·' for s in path.symbols)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
