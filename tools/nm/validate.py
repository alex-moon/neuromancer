"""Golden validation checks for the Organometallic Designer III solve.

Run from the repo root:
    python3 -m tools.nm.validate
"""

from __future__ import annotations

from collections import Counter

from .board import BOARD_SIZE, build_board, column_for_header, read_mosaic_morse, row_for_header
from .pages import (
    BOARD_KINDS,
    EXPECTED_COUNTS,
    KIND_BORDER_EVEN,
    KIND_BORDER_ODD,
    KIND_JIGSAW,
    KIND_STATIC,
    REPO_ROOT,
    load_pages,
)
from .jigsaw import LETTERS, build_jigsaw
from .periodic import COLUMNS, PERIODS, PeriodicTable
from .pi import compute_pi_digits, get_pi_digits
from .static import BODY_DIGITS_PER_PAGE, build_static_screen
from .traces import InvalidPhraseError, trace_pair_paths, trace_path, trace_phrase
from .video import build_film

# (stop, 1-based screen row, 1-based screen col, stop page, expected number, letter)
STOP_TABLE = (
    (1, 9, 5, 442, 15, "O"),
    (2, 12, 8, 141, 21, "U"),
    (3, 10, 8, 319, 18, "R"),
    (4, 12, 6, 265, 6, "F"),
    (5, 12, 10, 476, 21, "U"),
    (6, 12, 9, 192, 20, "T"),
    (7, 8, 9, 102, 21, "U"),
    (8, 9, 8, 198, 18, "R"),
    (9, 6, 11, 583, 5, "E"),
    (10, 6, 9, 297, 2, "B"),
    (11, 4, 11, 481, 12, "L"),
    (12, 4, 6, 328, 15, "O"),
    (13, 6, 8, 560, 15, "O"),
    (14, 4, 8, 173, 13, "M"),
    (15, 7, 5, 341, 19, "S"),
)
EXPECTED_ANSWER = "OURFUTUREBLOOMS"
EXPECTED_LETTER_SYMBOLS = (
    "S", "U", "Mt", "He", "F", "Ir", "S", "Tl", "I", "Ne", "Mo", "Db",
    "Y", "I", "Ts", "F", "In", "Al", "Pa", "Ir", "I", "Sr", "O", "W",
)
EXPECTED_JIGSAW_MESSAGE = "SUMTHEFIRSTLINEMODBYITSFINALPAIRISROW"
EXPECTED_STOP_RANGES = (
    (16, 18),
    (29, 31),
    (41, 43),
    (54, 56),
    (67, 69),
    (79, 81),
    (92, 94),
    (104, 106),
    (117, 119),
    (130, 132),
    (142, 144),
    (155, 157),
    (168, 170),
    (180, 182),
    (193, 195),
)


def run_checks() -> list[tuple[str, bool, str]]:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, bool(condition), detail))

    pages = load_pages()
    check("585 grid pages loaded (2..586)", len(pages) == 585 and min(pages) == 2 and max(pages) == 586)
    check(
        "all grids are 15x15 with 15-digit headers",
        all(
            len(page.grid) == 15
            and all(len(row) == 15 for row in page.grid)
            and len(page.header) == 15
            for page in pages.values()
        ),
    )

    counts = Counter(page.kind for page in pages.values())
    counts_ok = all(counts[k] == v for k, v in EXPECTED_COUNTS.items())
    check("page-kind counts match", counts_ok, str(dict(sorted(counts.items()))))

    check(
        "48 jigsaw letters A-X each twice",
        (letters := [p.centre_letter for p in pages.values() if p.kind == KIND_JIGSAW and p.centre_letter])
        and len(letters) == 48
        and sorted(Counter(letters).values()) == [2] * 24
        and set(letters) == set("ABCDEFGHIJKLMNOPQRSTUVWX"),
    )

    pi_digits = get_pi_digits(100000)
    reference_pi = (REPO_ROOT / "input" / "pi_digits.txt").read_text(encoding="utf-8").strip()
    check(
        "pi generator matches input/pi_digits.txt prefix + reference check",
        pi_digits.startswith(reference_pi)
        and pi_digits[26676 - 1 : 26676 + 1] == "02"
        and compute_pi_digits(20) == "14159265358979323846",
    )

    board = build_board(pages, pi_digits)
    board_pages = [p for p in pages.values() if p.kind in BOARD_KINDS]
    check(
        "441 border+static pages map bijectively onto 21x21",
        len(board.cells) == BOARD_SIZE * BOARD_SIZE == 441
        and len(board.page_positions) == 441
        and {p.page for p in board_pages} == set(board.page_positions)
        and set(board.cells) == {(r, c) for r in range(1, 22) for c in range(1, 22)},
    )

    example = pages[359]
    check(
        "worked example page 359 -> (11, 7)",
        example.header == (2, 2, 3, 5, 4, 3, 3, 0, 4, 1, 2, 2, 8, 1, 9)
        and row_for_header(example.header) == 11
        and column_for_header(example.header, pi_digits) == 7
        and board.position_of(359) == (11, 7),
    )

    mosaic = board.mosaic_rows()
    white_tiles = [(r, c) for r in range(1, 22) for c in range(1, 22) if board.tile(r, c) == "W"]
    static_block = all(
        board.page_at(r, c).kind == KIND_STATIC
        for r in range(4, 19)
        for c in range(4, 19)
    )
    check(
        "mosaic frame has 29 white tiles on middle ring, grey 15x15 centre",
        len(white_tiles) == 29
        and static_block
        and all(r in (2, 20) or c in (2, 20) for r, c in white_tiles)
        and all(board.page_at(r, c).kind in (KIND_BORDER_ODD, KIND_BORDER_EVEN)
                for r in range(1, 22) for c in range(1, 22)
                if not (4 <= r <= 18 and 4 <= c <= 18)),
    )
    check("mosaic Morse reads IN STATIC", read_mosaic_morse(board) == "IN STATIC", read_mosaic_morse(board))

    stop_positions_ok = True
    answer_letters: list[str] = []
    stop_calc_details: list[str] = []
    for stop, screen_row, screen_col, page_no, expected_num, expected_letter in STOP_TABLE:
        page = pages[page_no]
        if page.kind != KIND_STATIC:
            stop_positions_ok = False
        try:
            if board.screen_position_of(page) != (screen_row, screen_col):
                stop_positions_ok = False
        except ValueError:
            stop_positions_ok = False
        tens = int(page.cell1(screen_row - 3, screen_col + 3))
        units = int(page.cell1(screen_row + 1, screen_col + 1))
        number = tens * 10 + units
        letter = chr(64 + number)
        answer_letters.append(letter)
        if (number, letter) != (expected_num, expected_letter):
            stop_calc_details.append(f"stop {stop}: got {number}/{letter}, expected {expected_num}/{expected_letter}")

    check(
        "15 stop pages sit at their screen positions in the static block",
        stop_positions_ok,
    )
    check(
        "15-stop NE-3/SE-1 extraction matches walkthrough table and answer",
        not stop_calc_details and "".join(answer_letters) == EXPECTED_ANSWER,
        "".join(answer_letters) if not stop_calc_details else "; ".join(stop_calc_details),
    )

    # Phase 1: rebuild the static screen and 210-frame film, then detect stops.
    screen = build_static_screen(pages, board)
    screen_pages = screen.stop_pages()
    check(
        "15x15 static screen built from all 225 static pages",
        len(screen_pages) == 225
        and len({p.page for p in screen_pages}) == 225
        and all(p.kind == KIND_STATIC for p in screen_pages)
        and all(screen.position_of(p) == board.screen_position_of(p) for p in screen_pages),
    )

    film = build_film(pages, board, screen=screen)
    check("film has 210 frames", len(film.frames) == BODY_DIGITS_PER_PAGE == 210)

    expected_x_frames = [f for start, end in EXPECTED_STOP_RANGES for f in range(start, end + 1)]
    actual_x_frames = [
        frame for frame in range(1, BODY_DIGITS_PER_PAGE + 1) if film.x_centers(frame)
    ]
    check(
        "X appears only on the 45 expected stop frames (3 frames x 15 stops)",
        actual_x_frames == expected_x_frames and len(actual_x_frames) == 45,
    )

    detected = film.detect_stops()
    video_details: list[str] = []
    if len(detected) != 15:
        video_details.append(f"detected {len(detected)} stops, expected 15")
    for stop, exp_range, exp_row in zip(detected, EXPECTED_STOP_RANGES, STOP_TABLE):
        _, exp_screen_row, exp_screen_col, exp_page, exp_num, exp_letter = exp_row
        if (
            (stop.start_frame, stop.end_frame) != exp_range
            or (stop.screen_row, stop.screen_col) != (exp_screen_row, exp_screen_col)
            or stop.page.page != exp_page
            or stop.number != exp_num
            or stop.letter != exp_letter
        ):
            video_details.append(
                f"stop {stop.index}: got frames {stop.start_frame}-{stop.end_frame} "
                f"({stop.screen_row},{stop.screen_col}) p{stop.page.page} "
                f"{stop.number}/{stop.letter}"
            )
    check(
        "film-detected stops match walkthrough table (frames, coordinates, pages, letters)",
        not video_details,
        "; ".join(video_details),
    )
    check(
        "film-detected answer equals OURFUTUREBLOOMS",
        film.decode_answer() == EXPECTED_ANSWER == "".join(s.letter for s in detected),
        film.decode_answer(),
    )

    # Phase 2: wide periodic table and jigsaw letter-pair decoding.
    table = PeriodicTable()
    empty_top = table.empty_top_cells()
    check(
        "wide 32-column periodic table has 118 elements and correct empty top shape",
        len(table.elements) == 118
        and len(table.by_cell) == 118
        and all(1 <= e.period <= PERIODS and 1 <= e.column <= COLUMNS for e in table.elements)
        and Counter(period for period, _ in empty_top) == {1: 30, 2: 24, 3: 24, 4: 14, 5: 14},
        str(dict(sorted(Counter(period for period, _ in empty_top).items()))),
    )

    jigsaw = build_jigsaw(pages, table)
    row_lengths = [len(row) for row in jigsaw.rows]
    tile_cells = {(y + 1, x + 2) for x, y in jigsaw.positions.values()}
    check(
        "jigsaw reconstructs into 30/24/24/14/14 rows filling the table's empty top cells",
        row_lengths == [30, 24, 24, 14, 14]
        and jigsaw.offsets == (0, 1, 1, 2, 2)
        and len(jigsaw.positions) == 106
        and tile_cells == set(empty_top),
        f"lengths={row_lengths}, offsets={jigsaw.offsets}, cells={len(tile_cells)}",
    )

    symbols = tuple(jigsaw.symbols())
    check(
        "A-X letter pairs land on the 24 walkthrough elements (D→He, B→U)",
        symbols == EXPECTED_LETTER_SYMBOLS
        and len(jigsaw.pairs) == 24
        and set(jigsaw.pairs) == set(LETTERS)
        and jigsaw.pairs["D"].element.symbol == "He"
        and jigsaw.pairs["B"].element.symbol == "U",
        " ".join(symbols),
    )
    check(
        "24 element symbols spell SUM THE FIRST LINE, MOD BY ITS FINAL PAIR, IS ROW",
        jigsaw.message().upper() == EXPECTED_JIGSAW_MESSAGE,
        jigsaw.message().upper(),
    )

    # Phase 3: trace harness.
    alphabet_trace = trace_phrase("abcdefghijklmnopqrstuvwx")
    invalid_ok = False
    try:
        trace_phrase("ABCY")
    except InvalidPhraseError:
        invalid_ok = True
    path = trace_path("D", 1, 30)
    check(
        "trace harness maps A-X phrases and move paths correctly",
        alphabet_trace.symbols == EXPECTED_LETTER_SYMBOLS
        and alphabet_trace.symbol_string().upper() == EXPECTED_JIGSAW_MESSAGE
        and trace_phrase("gone phishing").phrase == "GONEPHISHING"
        and invalid_ok
        and path.steps[-1].symbol == "He",
    )

    pair_paths = trace_pair_paths("G", "O")
    go_hits = [p for p in pair_paths if p.hit]
    check(
        "ordered-pair trace returns 8 paths and expected G/O landing",
        len(pair_paths) == 8
        and len(go_hits) == 1
        and go_hits[0].symbol == "Cd"
        and sum(1 for p in pair_paths if p.start_letter == "G") == 4
        and sum(1 for p in pair_paths if p.start_letter == "O") == 4,
    )

    return checks


def main() -> int:
    checks = run_checks()
    failed = 0
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail and not ok else ""))
        if not ok:
            failed += 1
    print(f"\n{len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
