"""Map border + static pages onto the 21x21 board / parity mosaic."""

from __future__ import annotations

from dataclasses import dataclass

from .pages import (
    BOARD_KINDS,
    KIND_BORDER_EVEN,
    KIND_BORDER_ODD,
    KIND_STATIC,
    Page,
    load_pages,
)
from .pi import get_pi_digits

BOARD_SIZE = 21
STATIC_FIRST = 4
STATIC_LAST = 18  # static block is rows/cols 4..18 (1-based)

_TILE_BY_KIND = {
    KIND_BORDER_ODD: "B",
    KIND_BORDER_EVEN: "W",
    KIND_STATIC: "G",
}

MORSE_CODE = {
    ".-": "A",
    "-...": "B",
    "-.-.": "C",
    "-..": "D",
    ".": "E",
    "..-.": "F",
    "--.": "G",
    "....": "H",
    "..": "I",
    ".---": "J",
    "-.-": "K",
    ".-..": "L",
    "--": "M",
    "-.": "N",
    "---": "O",
    ".--.": "P",
    "--.-": "Q",
    ".-.": "R",
    "...": "S",
    "-": "T",
    "..-": "U",
    "...-": "V",
    ".--": "W",
    "-..-": "X",
    "-.--": "Y",
    "--..": "Z",
}


def row_for_header(header: tuple[int, ...]) -> int:
    """row = sum(header) mod (last two header digits as a number)."""
    if len(header) != 15:
        raise ValueError(f"header must have 15 digits, got {len(header)}")
    divisor = header[-2] * 10 + header[-1]
    if divisor == 0:
        raise ValueError("last two header digits form zero")
    return sum(header) % divisor


def column_for_header(header: tuple[int, ...], pi_digits: str) -> int:
    """Column = Nth+(N+1)th pi digits after decimal, N = first 5 header digits."""
    if len(header) != 15:
        raise ValueError(f"header must have 15 digits, got {len(header)}")
    n = 0
    for digit in header[:5]:
        n = n * 10 + digit
    if n < 1 or n + 1 > len(pi_digits):
        raise ValueError(f"header index N={n} out of range for {len(pi_digits)} pi digits")
    return int(pi_digits[n - 1 : n + 1])


@dataclass(frozen=True)
class Board:
    """The 21x21 board: 1-based (row, col) -> Page."""

    cells: dict[tuple[int, int], Page]
    page_positions: dict[int, tuple[int, int]]

    def page_at(self, row: int, col: int) -> Page:
        return self.cells[(row, col)]

    def position_of(self, page: int | Page) -> tuple[int, int]:
        if isinstance(page, Page):
            page = page.page
        return self.page_positions[page]

    def tile(self, row: int, col: int) -> str:
        """B = all-odd (black), W = all-even (white), G = mixed static (grey)."""
        return _TILE_BY_KIND[self.cells[(row, col)].kind]

    def mosaic(self) -> tuple[tuple[str, ...], ...]:
        return tuple(
            tuple(self.tile(row, col) for col in range(1, BOARD_SIZE + 1))
            for row in range(1, BOARD_SIZE + 1)
        )

    def mosaic_rows(self) -> tuple[str, ...]:
        return tuple("".join(row) for row in self.mosaic())

    def screen_position_of(self, page: int | Page) -> tuple[int, int]:
        """1-based 15x15 screen coordinate for a static page."""
        row, col = self.position_of(page)
        if not (STATIC_FIRST <= row <= STATIC_LAST and STATIC_FIRST <= col <= STATIC_LAST):
            raise ValueError(f"page {page if isinstance(page, int) else page.page} is not in the static block")
        return row - (STATIC_FIRST - 1), col - (STATIC_FIRST - 1)


def build_board(pages: dict[int, Page], pi_digits: str | None = None) -> Board:
    """Place all border+static pages on the 21x21 board using header rules."""
    if pi_digits is None:
        pi_digits = get_pi_digits(100000)

    cells: dict[tuple[int, int], Page] = {}
    for page in pages.values():
        if page.kind not in BOARD_KINDS:
            continue
        row = row_for_header(page.header)
        col = column_for_header(page.header, pi_digits)
        if not (1 <= row <= BOARD_SIZE and 1 <= col <= BOARD_SIZE):
            raise ValueError(f"page {page.page}: computed out-of-range cell ({row}, {col})")
        if (row, col) in cells:
            raise ValueError(
                f"cell collision at ({row}, {col}): pages {cells[(row, col)].page} and {page.page}"
            )
        cells[(row, col)] = page

    expected = BOARD_SIZE * BOARD_SIZE
    if len(cells) != expected:
        raise ValueError(f"expected {expected} board pages, placed {len(cells)}")

    positions = {page.page: pos for pos, page in cells.items()}
    if len(positions) != len(cells):
        raise ValueError("duplicate page placed on board")
    return Board(cells=cells, page_positions=positions)


def middle_ring_coords() -> tuple[tuple[int, int], ...]:
    """The 72 cells of the middle frame ring in clockwise order."""
    seq: list[tuple[int, int]] = []
    seq += [(2, col) for col in range(2, 21)]          # top edge: left -> right
    seq += [(row, 20) for row in range(3, 21)]         # right edge: top -> bottom
    seq += [(20, col) for col in range(19, 1, -1)]     # bottom edge: right -> left
    seq += [(row, 2) for row in range(19, 2, -1)]      # left edge: bottom -> top
    return tuple(seq)


def read_mosaic_morse(board: Board) -> str:
    """Read the middle ring clockwise from the lower-left bottom white tile."""
    ring = middle_ring_coords()
    start = None
    for col in range(2, 21):
        if board.tile(20, col) == "W":
            start = (20, col)
            break
    if start is None:
        raise ValueError("no white tile found on bottom side of middle ring")

    offset = ring.index(start)
    ordered = [ring[(offset + k) % len(ring)] for k in range(len(ring))]
    bits = "".join("W" if board.tile(row, col) == "W" else "B" for row, col in ordered)

    runs: list[tuple[str, int]] = []
    current = bits[0]
    count = 0
    for bit in bits:
        if bit == current:
            count += 1
        else:
            runs.append((current, count))
            current, count = bit, 1
    runs.append((current, count))

    words: list[str] = []
    letters: list[str] = []
    code = ""

    for color, length in runs:
        if color == "W":
            if length == 1:
                code += "."
            elif length == 3:
                code += "-"
            else:
                raise ValueError(f"unexpected white run of {length}")
        else:
            if length == 1:
                continue
            if length in (3, 8):
                if code:
                    letters.append(code)
                    code = ""
                if length == 8:
                    if letters:
                        words.append("".join(MORSE_CODE[c] for c in letters))
                        letters = []
            else:
                raise ValueError(f"unexpected black run of {length}")

    if code:
        letters.append(code)
    if letters:
        words.append("".join(MORSE_CODE[c] for c in letters))
    return " ".join(words)


if __name__ == "__main__":
    pages = load_pages()
    board = build_board(pages)
    print("\n".join(board.mosaic_rows()))
    print("Morse:", read_mosaic_morse(board))
