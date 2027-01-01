"""Core data structures for reconstructing the Organometallic Designer III puzzle.

Phase 0 package:
    pages.py  — parse the 585 15x15 grid pages and classify them
    pi.py     — generate/cache digits of pi
    board.py  — map border+static pages onto the 21x21 board / mosaic
    validate.py — golden tests for the verified solution
"""

from .pages import Page, load_pages
from .pi import get_pi_digits
from .board import Board, build_board
from .static import StaticScreen, build_static_screen
from .video import Film, Stop, build_film
from .periodic import Element, PeriodicTable
from .jigsaw import Jigsaw, LetterPair, build_jigsaw
from .traces import (
    InvalidPhraseError,
    LetterTrace,
    PairPath,
    PathStep,
    PathTrace,
    PageTraceEntry,
    PhrasePairPaths,
    PhraseTrace,
    TileOccurrence,
    default_jigsaw,
    format_path_trace,
    format_phrase_trace,
    letter_occurrences,
    normalize_phrase,
    page_trace,
    scan_paths,
    trace_pair_paths,
    trace_path,
    trace_phrase,
    trace_phrase_pairs,
)

__all__ = [
    "Page",
    "load_pages",
    "get_pi_digits",
    "Board",
    "build_board",
    "StaticScreen",
    "build_static_screen",
    "Film",
    "Stop",
    "build_film",
    "Element",
    "PeriodicTable",
    "Jigsaw",
    "LetterPair",
    "build_jigsaw",
    "InvalidPhraseError",
    "LetterTrace",
    "PairPath",
    "PathStep",
    "PathTrace",
    "PageTraceEntry",
    "PhrasePairPaths",
    "PhraseTrace",
    "TileOccurrence",
    "default_jigsaw",
    "format_path_trace",
    "format_phrase_trace",
    "letter_occurrences",
    "normalize_phrase",
    "page_trace",
    "scan_paths",
    "trace_pair_paths",
    "trace_path",
    "trace_phrase",
    "trace_phrase_pairs",
]
