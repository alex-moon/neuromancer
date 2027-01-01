"""Phase 4 experiments for the second-solution / 12-letter A-X search.

Run from repo root:
    python3 -m tools.nm.experiments.second_solution_ideas

Covers the plan items:
  - offset_vector and hidden-shape digit->letter channels
  - jigsaw letter layout as straight-line / Boggle path grid
  - exhaustive 2^12 occurrence-walk search for each candidate
  - bipartite pairing/matching search between the two 12-letter phrases
  - 3-5-8 index checks
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from ..board import build_board
from ..jigsaw import LETTERS, build_jigsaw
from ..pages import REPO_ROOT, load_pages
from ..periodic import PeriodicTable
from ..pi import get_pi_digits
from ..static import build_static_screen
from ..traces import letter_occurrences, trace_pair_paths

CANDIDATES = ("GONEPHISHING", "NLMFISLAWAFT", "TPMISOLLMOTA")
A, B = "GONEPHISHING", "NLMFISLAWAFT"
HIDDEN_MAP = {str(d): ch for d, ch in enumerate("WBHLIATCEK")}  # 0..9 -> W B H L I A T C E K


def offset_channel() -> dict[str, int]:
    data = json.load(open(REPO_ROOT / "pages_metadata.json", encoding="utf-8"))
    vals: dict[str, set[int]] = defaultdict(set)
    for entry in data.values():
        off = entry.get("offset_vector")
        letter = entry.get("center_character")
        if off and letter in LETTERS:
            vals[letter].add(off["index_diff"])
    bad = {k: v for k, v in vals.items() if len(v) != 1}
    if bad or set(vals) != set(LETTERS):
        raise AssertionError(f"unexpected offset map: missing={set(LETTERS)-set(vals)} bad={bad}")
    return {letter: next(iter(vals[letter])) for letter in LETTERS}


def test_offsets(pages, table: PeriodicTable, jigsaw) -> None:
    offsets = offset_channel()
    print("=== offset_vector channel ===")
    print("A-X -> index_diff:", " ".join(f"{k}{offsets[k]}" for k in LETTERS))
    pi = get_pi_digits(1000)
    for phrase in CANDIDATES:
        vals = [offsets[c] for c in phrase]
        mod26 = "".join(chr(ord("A") + (v - 1) % 26) for v in vals)
        pi_digit = "".join(HIDDEN_MAP[pi[v - 1]] for v in vals)
        pi_pair = "".join(
            chr(ord("A") + ((int(pi[v - 1 : v + 1]) - 1) % 26)) for v in vals
        )
        # metadata page at index v (page_index == v while v <= 585)
        data = json.load(open(REPO_ROOT / "pages_metadata.json", encoding="utf-8"))
        meta_chars = []
        for v in vals:
            entry = data.get(str(v))
            if entry and entry.get("center_character"):
                meta_chars.append(entry["center_character"])
            else:
                meta_chars.append("?")
        print(f"  {phrase}")
        print(f"    offset mod26: {mod26}")
        print(f"    pi digit@idx->hidden: {pi_digit}")
        print(f"    pi pair@idx mod26: {pi_pair}")
        print(f"    metadata centre@idx: {''.join(meta_chars)}")


def test_hidden_map(pages, board, screen, jigsaw) -> None:
    print("\n=== hidden-shape digit->letter channel ===")
    print("map 0..9 ->", "".join(HIDDEN_MAP[str(d)] for d in range(10)))
    alpha = set(HIDDEN_MAP.values())
    print("map alphabet:", "".join(sorted(alpha)))
    for phrase in CANDIDATES:
        missing = sorted(set(phrase) - alpha)
        print(f"  {phrase}: letters outside map alphabet: {''.join(missing) or 'none'}")

    # Natural digit streams in reading order.
    static_centre = "".join(p.centre for p in screen.stop_pages())
    static_mapped = "".join(HIDDEN_MAP.get(ch, ch) for ch in static_centre)
    jig_letterless = []
    for row, offset in zip(jigsaw.rows, jigsaw.offsets):
        for idx, page in enumerate(row):
            if page.centre.isdigit():
                jig_letterless.append(page.centre)
    jig_mapped = "".join(HIDDEN_MAP[ch] for ch in jig_letterless)
    print(f"  static centre digits ({len(static_centre)}) mapped prefix: {static_mapped[:80]}")
    print(f"  jigsaw letterless centre digits ({len(jig_letterless)}) mapped: {jig_mapped}")
    for phrase in CANDIDATES:
        print(
            f"  {phrase} in static mapped/jigsaw mapped/static raw:",
            phrase in static_mapped,
            phrase in jig_mapped,
            phrase in static_centre,
        )


def test_jigsaw_spatial(pages, jigsaw) -> None:
    print("\n=== jigsaw spatial letter grid ===")
    cells: dict[tuple[int, int], str] = {}
    for pg, (x, y) in jigsaw.positions.items():
        letter = pages[pg].centre_letter
        if letter:
            cells[(x, y)] = letter

    ys = sorted({y for _, y in cells})
    print("letter grid:")
    for y in range(len(jigsaw.rows)):
        xs = range(jigsaw.offsets[y], jigsaw.offsets[y] + len(jigsaw.rows[y]))
        row = "".join(cells.get((x, y), ".") for x in xs)
        print(f"  row {y}: {row}")

    # Straight-line letter sequences (8 directions, no gaps).
    straight = set()
    for (x, y) in cells:
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1), (-1, 0), (0, -1), (-1, 1), (-1, -1)):
            seq = []
            cx, cy = x, y
            while (cx, cy) in cells:
                seq.append(cells[(cx, cy)])
                cx += dx
                cy += dy
            if len(seq) >= 12:
                straight.add("".join(seq))
    print(f"straight-line runs >=12 letters: {len(straight)}")
    for s in sorted(straight):
        print("  ", s)
    for phrase in CANDIDATES:
        print(
            f"  {phrase} straight/reverse present:",
            phrase in straight or phrase[::-1] in straight,
        )

    # Boggle-style adjacency paths spelling each candidate.
    def neighbors(cell):
        x, y = cell
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nb = (x + dx, y + dy)
                if nb in cells:
                    yield nb

    for phrase in CANDIDATES:
        found = []
        count = 0
        max_record = 50

        def dfs(i, cell, visited):
            nonlocal count
            if i == len(phrase):
                count += 1
                if len(found) < max_record:
                    found.append(tuple(visited))
                return
            want = phrase[i]
            for nb in neighbors(cell):
                if nb in visited or cells[nb] != want:
                    continue
                visited.add(nb)
                dfs(i + 1, nb, visited)
                visited.remove(nb)
                if count >= 100000:
                    return

        for cell, ch in cells.items():
            if ch == phrase[0]:
                dfs(1, cell, {cell})
                if count >= 100000:
                    break
        print(f"  {phrase}: Boggle paths={count}{'+' if count >= 100000 else ''}")
        for path in found[:3]:
            print("    path:", " ".join(f"{cells[c]}{c}" for c in path))


def test_occurrence_walks(pages, table: PeriodicTable, jigsaw) -> None:
    print("\n=== 2^12 occurrence walks ===")
    occ = {
        letter: [o.position for o in letter_occurrences(letter, jigsaw=jigsaw)]
        for letter in LETTERS
    }
    for phrase in CANDIDATES:
        n = len(phrase)
        # Precompute landing element for each step and pair of occurrence bits.
        landings = []
        for i in range(n - 1):
            pair = {}
            for ca in (0, 1):
                for cb in (0, 1):
                    ax, ay = occ[phrase[i]][ca]
                    bx, by = occ[phrase[i + 1]][cb]
                    vx, vy = bx - ax, by - ay
                    lx, ly = bx + vx, by + vy
                    el = table.element_at_jigsaw(lx, ly)
                    pair[(ca, cb)] = el.symbol if el else None
            landings.append(pair)

        dist = Counter()
        best = -1
        best_examples = []
        # 2 occurrences per letter -> 2^n choices.
        for mask in range(1 << n):
            bits = [(mask >> i) & 1 for i in range(n)]
            hits = []
            for i in range(n - 1):
                hits.append(landings[i][(bits[i], bits[i + 1])])
            cnt = sum(1 for h in hits if h)
            dist[cnt] += 1
            if cnt > best:
                best = cnt
                best_examples = [(bits, hits)]
            elif cnt == best and len(best_examples) < 5:
                best_examples.append((bits, hits))
        print(f"  {phrase}: max element landings {best}/11; distribution {dict(sorted(dist.items()))}")
        for bits, hits in best_examples[:3]:
            print("    bits", "".join(map(str, bits)), "->", hits)


def test_bipartite_pairing(table: PeriodicTable, jigsaw) -> None:
    print("\n=== bipartite pairing GONEPHISHING <-> NLMFISLAWAFT ===")
    cache = {}

    def stats(a, b):
        key = (a, b)
        if key not in cache:
            paths = trace_pair_paths(a, b, jigsaw=jigsaw, table=table)
            total = sum(1 for p in paths if p.hit)
            fwd = sum(1 for p in paths if p.hit and p.start_letter == a)
            cache[key] = (total, fwd, total - fwd)
        return cache[key]

    n = len(A)
    crits = {
        "exactly_one_of_8": lambda s: s[0] == 1,
        "exactly_one_forward": lambda s: s[1] == 1,
        "exactly_one_forward_no_reverse": lambda s: s[1] == 1 and s[2] == 0,
        "forward_only_any": lambda s: s[1] >= 1 and s[2] == 0,
    }
    for name, crit in crits.items():
        mat = [[crit(stats(A[i], B[j])) for j in range(n)] for i in range(n)]
        deg = [sum(row) for row in mat]
        # Count perfect matchings with subset DP.
        dp = {0: 1}
        for i in range(n):
            nd = defaultdict(int)
            for mask, cnt in dp.items():
                for j in range(n):
                    if mat[i][j] and not (mask >> j) & 1:
                        nd[mask | (1 << j)] += cnt
            dp = nd
        total = dp.get((1 << n) - 1, 0)
        example = None

        def find(i, used):
            nonlocal example
            if example is not None:
                return
            if i == n:
                example = list(path)
                return
            for j in range(n):
                if mat[i][j] and not (used >> j) & 1:
                    path.append(j)
                    find(i + 1, used | (1 << j))
                    path.pop()
                    if example is not None:
                        return

        path: list[int] = []
        find(0, 0)
        print(f"  criterion {name}: row degrees={deg}, perfect matchings={total}")
        if example:
            pairs = [(A[i], B[j]) for i, j in enumerate(example)]
            print("    example matching:", " ".join(f"{a}/{b}" for a, b in pairs))
            print(
                "    pair stats:",
                " ".join(
                    f"{a}{b}:{stats(a, b)}" for a, b in pairs
                ),
            )
    same_pos = [stats(A[i], B[i]) for i in range(n)]
    print("  same-position stats (total,fwd,rev):", same_pos)


def test_358(candidates=CANDIDATES) -> None:
    print("\n=== 3-5-8 index checks ===")
    for phrase in candidates:
        one_based = "".join(phrase[i - 1] for i in (3, 5, 8))
        zero_based = "".join(phrase[i] for i in (3, 5, 8))
        print(f"  {phrase}: 1-based [3,5,8]={one_based}, 0-based [3,5,8]={zero_based}")


def main() -> int:
    pages = load_pages()
    table = PeriodicTable()
    board = build_board(pages)
    screen = build_static_screen(pages, board)
    jigsaw = build_jigsaw(pages, table)

    test_offsets(pages, table, jigsaw)
    test_hidden_map(pages, board, screen, jigsaw)
    test_jigsaw_spatial(pages, jigsaw)
    test_occurrence_walks(pages, table, jigsaw)
    test_bipartite_pairing(table, jigsaw)
    test_358()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
