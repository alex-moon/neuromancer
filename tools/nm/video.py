"""Play the 225 static pages as a 210-frame 15x15 black/white film."""

from __future__ import annotations

from dataclasses import dataclass

from .board import Board
from .pages import Page
from .static import BODY_DIGITS_PER_PAGE, SCREEN_SIZE, StaticScreen, build_static_screen

# 3x3 X: black corners and centre, white edge-centres.
_X_OFFSETS_BLACK = ((-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1))
_X_OFFSETS_WHITE = ((-1, 0), (0, -1), (0, 1), (1, 0))


@dataclass(frozen=True)
class Stop:
    """One occurrence of the X shape, with decoded answer contribution."""

    index: int
    start_frame: int
    end_frame: int
    screen_row: int
    screen_col: int
    page: Page
    tens: int
    units: int
    number: int
    letter: str

    @property
    def frames(self) -> range:
        return range(self.start_frame, self.end_frame + 1)


@dataclass(frozen=True)
class Film:
    """The 210-frame parity film reconstructed from the static screen."""

    screen: StaticScreen
    frames: tuple[tuple[tuple[bool, ...], ...], ...]  # frames[f-1][r-1][c-1] True=black(odd)

    def frame_pixels(self, frame: int) -> tuple[tuple[bool, ...], ...]:
        if not (1 <= frame <= BODY_DIGITS_PER_PAGE):
            raise ValueError(f"frame must be 1..{BODY_DIGITS_PER_PAGE}, got {frame}")
        return self.frames[frame - 1]

    def frame_rows(self, frame: int) -> tuple[str, ...]:
        """'#' black (odd) / '.' white (even) rows for display."""
        return tuple(
            "".join("#" if odd else "." for odd in row)
            for row in self.frame_pixels(frame)
        )

    def is_x_centered_at(self, frame: int, screen_row: int, screen_col: int) -> bool:
        """True if the 3x3 X pattern is centred on a 1-based screen coordinate."""
        if not (2 <= screen_row <= SCREEN_SIZE - 1 and 2 <= screen_col <= SCREEN_SIZE - 1):
            return False
        pixels = self.frame_pixels(frame)
        for dr, dc in _X_OFFSETS_BLACK:
            if not pixels[screen_row - 1 + dr][screen_col - 1 + dc]:
                return False
        for dr, dc in _X_OFFSETS_WHITE:
            if pixels[screen_row - 1 + dr][screen_col - 1 + dc]:
                return False
        return True

    def x_centers(self, frame: int) -> list[tuple[int, int]]:
        """All 1-based centres where the complete X appears in a frame."""
        return [
            (row, col)
            for row in range(2, SCREEN_SIZE)
            for col in range(2, SCREEN_SIZE)
            if self.is_x_centered_at(frame, row, col)
        ]

    def decode_stop(self, index: int, start_frame: int, end_frame: int,
                    screen_row: int, screen_col: int) -> Stop:
        """Apply the NE-3 (tens) / SE-1 (units) read to a stop's page."""
        page = self.screen.page_at(screen_row, screen_col)
        tens = int(page.cell1(screen_row - 3, screen_col + 3))
        units = int(page.cell1(screen_row + 1, screen_col + 1))
        number = tens * 10 + units
        if not (1 <= number <= 26):
            raise ValueError(f"stop {index}: decoded number {number} outside 1..26")
        letter = chr(ord("A") + number - 1)
        return Stop(
            index=index,
            start_frame=start_frame,
            end_frame=end_frame,
            screen_row=screen_row,
            screen_col=screen_col,
            page=page,
            tens=tens,
            units=units,
            number=number,
            letter=letter,
        )

    def detect_stops(self) -> list[Stop]:
        """Find all consecutive-frame X runs and decode them in order."""
        raw_runs: list[tuple[int, int, int, int]] = []  # start, end, row, col
        active: tuple[int, int] | None = None
        active_center: tuple[int, int] | None = None

        for frame in range(1, BODY_DIGITS_PER_PAGE + 1):
            centers = self.x_centers(frame)
            if len(centers) > 1:
                raise ValueError(f"frame {frame}: multiple X centres found: {centers}")
            center = centers[0] if centers else None
            if center != active_center:
                if active_center is not None and active is not None:
                    raw_runs.append((active[0], frame - 1, active_center[0], active_center[1]))
                active_center = center
                active = (frame, frame) if center is not None else None
            elif center is not None:
                active = (active[0], frame)

        if active_center is not None and active is not None:
            raw_runs.append((active[0], BODY_DIGITS_PER_PAGE, active_center[0], active_center[1]))

        stops: list[Stop] = []
        for index, (start, end, row, col) in enumerate(raw_runs, start=1):
            stops.append(self.decode_stop(index, start, end, row, col))
        return stops

    def decode_answer(self) -> str:
        return "".join(stop.letter for stop in self.detect_stops())


def build_film(
    pages: dict[int, Page],
    board: Board | None = None,
    pi_digits: str | None = None,
    screen: StaticScreen | None = None,
) -> Film:
    """Build the 210-frame film from the static screen."""
    if screen is None:
        screen = build_static_screen(pages, board, pi_digits)

    frames: list[tuple[tuple[bool, ...], ...]] = []
    for frame in range(1, BODY_DIGITS_PER_PAGE + 1):
        grid = screen.frame_grid(frame)
        frames.append(tuple(tuple(bool(digit & 1) for digit in row) for row in grid))
    return Film(screen=screen, frames=tuple(frames))
