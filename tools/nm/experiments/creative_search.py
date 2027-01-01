"""Additional creative searches for the hidden 12-letter A-X solution.

Run from repo root:
    python3 -m tools.nm.experiments.creative_search

Requires wordfreq for readability scoring.
"""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache

from ..board import build_board
from ..jigsaw import build_jigsaw
from ..pages import load_pages
from ..periodic import PeriodicTable
from ..static import build_static_screen
from ..video import build_film

A = "ABCDEFGHIJKLMNOPQRSTUVWX"


def _scorer():
    try:
        from wordfreq import zipf_frequency
    except ImportError:  # pragma: no cover
        print("wordfreq not installed; readability scoring disabled")
        return lambda s: (0.0, None)

    @lru_cache(None)
    def zf(w):
        return zipf_frequency(w.lower(), "en")

    def score(s: str):
        """Best dictionary segmentation score for a string."""
        n = len(s)
        dp = [(-9e9, [])] * (n + 1)
        dp[0] = (0.0, [])
        for i in range(n):
            if dp[i][0] < -1e8:
                continue
            for j in range(i + 3, n + 1):
                z = zf(s[i:j])
                if z >= 2.5:
                    sc = dp[i][0] + z - (2.0 if dp[i][1] else 0.0)
                    if sc > dp[j][0]:
                        dp[j] = (sc, dp[i][1] + [s[i:j].lower()])
        return dp[n]

    return score


def rescan_stop_offsets(pages, board, screen) -> list:
    """Try every valid NE/SE-style offset pair on the 15 stop pages."""
    film = build_film(pages, board, screen=screen)
    stops = film.detect_stops()
    stop_pages = [(s.page.page, s.screen_row, s.screen_col) for s in stops]
    score = _scorer()
    valid = []
    for dr in range(-14, 15):
        for dc in range(-14, 15):
            if all(1 <= r + dr <= 15 and 1 <= c + dc <= 15 for _, r, c in stop_pages):
                valid.append((dr, dc))
    hits = []
    for dr1, dc1 in valid:
        for dr2, dc2 in valid:
            out = []
            ok = True
            for pg, r, c in stop_pages:
                p = pages[pg]
                t1 = p.grid[r - 1 + dr1][c - 1 + dc1]
                t2 = p.grid[r - 1 + dr2][c - 1 + dc2]
                if not (t1.isdigit() and t2.isdigit()):
                    ok = False
                    break
                n = int(t1 + t2)
                if not (1 <= n <= 26):
                    ok = False
                    break
                out.append(chr(64 + n))
            if not ok:
                continue
            s = "".join(out)
            sc, parts = score(s)
            if parts and sc > 8:
                hits.append((sc, s, (dr1, dc1), (dr2, dc2), parts))
    return sorted(hits, reverse=True)


def scan_jigsaw_page_offsets(pages, jig) -> list:
    """For hint letters, combine same-cell digits from their two jigsaw pages."""
    score = _scorer()
    hints = ("GONEPHISHING", "NLMFISLAWAFT", "TPMISOLLMOTA")
    pairs = {}
    for L in A:
        p = jig.pairs[L]
        items = sorted([
            (jig.positions[p.start_page.page], p.start_page),
            (jig.positions[p.end_page.page], p.end_page),
        ])
        pairs[L] = {"sol": (p.start_page, p.end_page), "pos": (items[0][1], items[1][1])}
    rules = {
        "num_ab": lambda a, b: (a * 10 + b, len(str(a * 10 + b)) == 2 and 1 <= a * 10 + b <= 26),
        "num_ba": lambda a, b: (b * 10 + a, 1 <= b * 10 + a <= 26),
        "sum": lambda a, b: ((a + b) % 26, True),
        "diff": lambda a, b: ((a - b) % 26, True),
        "prod": lambda a, b: ((a * b) % 26, True),
    }
    results = []
    for h in hints:
        for pname in ("sol", "pos"):
            for r in range(15):
                for c in range(15):
                    digs = []
                    ok = True
                    for L in h:
                        p1, p2 = pairs[L][pname]
                        t1, t2 = p1.grid[r][c], p2.grid[r][c]
                        if not (t1.isdigit() and t2.isdigit()):
                            ok = False
                            break
                        digs.append((int(t1), int(t2)))
                    if not ok:
                        continue
                    for rname, fn in rules.items():
                        out = []
                        valid = True
                        for a, b in digs:
                            n, yes = fn(a, b)
                            if not yes:
                                valid = False
                                break
                            if rname in ("num_ab", "num_ba"):
                                out.append(chr(64 + n))
                            else:
                                out.append(chr(65 + (n % 26)))
                        if not valid:
                            continue
                        s = "".join(out)
                        sc, parts = score(s)
                        if parts and sc >= 6.0:
                            results.append((sc, s, h[:3], pname, (r, c), rname, parts))
    seen = set()
    unique = []
    for row in sorted(results, reverse=True):
        if row[1] in seen:
            continue
        seen.add(row[1])
        unique.append(row)
    return unique[:30]


def permutation_report(pages, jig) -> dict:
    """First/second-occurrence row-major orders of the 48 jigsaw letters."""
    row_order = []
    for y, row in enumerate(jig.rows):
        for i, page in enumerate(row):
            row_order.append((i + jig.offsets[y], y, page))
    letters = [p.centre for *_, p in row_order if p.centre.isalpha()]
    first, second, seen = [], [], set()
    for ch in letters:
        if ch not in seen:
            first.append(ch)
            seen.add(ch)
        else:
            second.append(ch)
    return {
        "row_major": "".join(letters),
        "first_occurrence": "".join(first),
        "second_occurrence": "".join(second),
    }


def main() -> int:
    pages = load_pages()
    table = PeriodicTable()
    board = build_board(pages)
    screen = build_static_screen(pages, board)
    jig = build_jigsaw(pages, table)

    print("=== P1/P2 occurrence permutations ===")
    for name, s in permutation_report(pages, jig).items():
        print(f"  {name}: {s}")

    print("\n=== Stop-page offset rescan (hits) ===")
    hits = rescan_stop_offsets(pages, board, screen)
    for sc, s, off1, off2, parts in hits[:20]:
        print(f"  {sc:.2f} {s} offsets={off1},{off2} parts={parts}")

    print("\n=== Jigsaw letter-page same-cell offset scan (top) ===")
    for sc, s, hint, pname, pos, rule, parts in scan_jigsaw_page_offsets(pages, jig):
        print(f"  {sc:.2f} {s} ({hint} {pname} cell={pos} {rule}) {parts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
