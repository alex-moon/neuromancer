"""The 15x15 screen of 225 static pages at the centre of the board."""

from __future__ import annotations

from dataclasses import dataclass

from .board import Board, build_board
from .pages import KIND_STATIC, Page

SCREEN_SIZE = 15
BODY_ROWS = 14
BODY_DIGITS_PER_PAGE = BODY_ROWS * SCREEN_SIZE  # 210


@dataclass(frozen=True)
class StaticScreen:
    """15x15 grid of static pages; public screen coordinates are 1-based."""

    pages: tuple[tuple[Page, ...], ...]
    positions: dict[int, tuple[int, int]]

    def page_at(self, screen_row: int, screen_col: int) -> Page:
        """Page at 1-based screen row/column (1..15)."""
        if not (1 <= screen_row <= SCREEN_SIZE and 1 <= screen_col <= SCREEN_SIZE):
            raise ValueError(f"screen coordinate out of range: ({screen_row}, {screen_col})")
        return self.pages[screen_row - 1][screen_col - 1]

    def position_of(self, page: int | Page) -> tuple[int, int]:
        """1-based screen (row, col) for a static page."""
        if isinstance(page, Page):
            page = page.page
        return self.positions[page]

    def body_digits_at(self, screen_row: int, screen_col: int) -> tuple[int, ...]:
        """210 body digits for the page at a screen position (row-major)."""
        page = self.page_at(screen_row, screen_col)
        if not page.body_is_all_digits:
            raise ValueError(f"page {page.page} body contains non-digit tokens")
        digits = page.body_digits()
        if len(digits) != BODY_DIGITS_PER_PAGE:
            raise ValueError(f"page {page.page}: expected 210 body digits, got {len(digits)}")
        return digits

    def frame_grid(self, frame: int) -> tuple[tuple[int, ...], ...]:
        """15x15 grid of raw digits shown at 1-based film frame (1..210)."""
        if not (1 <= frame <= BODY_DIGITS_PER_PAGE):
            raise ValueError(f"frame must be 1..{BODY_DIGITS_PER_PAGE}, got {frame}")
        index = frame - 1
        return tuple(
            tuple(self.body_digits_at(row, col)[index] for col in range(1, SCREEN_SIZE + 1))
            for row in range(1, SCREEN_SIZE + 1)
        )

    def stop_pages(self) -> list[Page]:
        """All static pages in screen row-major order."""
        return [page for row in self.pages for page in row]


def build_static_screen(
    pages: dict[int, Page],
    board: Board | None = None,
    pi_digits: str | None = None,
) -> StaticScreen:
    """Assemble the 15x15 static block from the 21x21 board."""
    if board is None:
        board = build_board(pages, pi_digits)

    grid: list[tuple[Page, ...]] = []
    positions: dict[int, tuple[int, int]] = {}
    for screen_row in range(1, SCREEN_SIZE + 1):
        row_pages: list[Page] = []
        for screen_col in range(1, SCREEN_SIZE + 1):
            board_row = screen_row + 3
            board_col = screen_col + 3
            page = board.page_at(board_row, board_col)
            if page.kind != KIND_STATIC:
                raise ValueError(
                    f"board cell ({board_row}, {board_col}) is {page.kind}, expected static"
                )
            row_pages.append(page)
            positions[page.page] = (screen_row, screen_col)
        grid.append(tuple(row_pages))

    if len(positions) != SCREEN_SIZE * SCREEN_SIZE:
        raise ValueError(f"expected {SCREEN_SIZE * SCREEN_SIZE} static pages, got {len(positions)}")
    return StaticScreen(pages=tuple(grid), positions=positions)
