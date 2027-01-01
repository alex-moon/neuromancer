"""Generate the prioritized 12-letter A-X candidate list for manual testing.

Run from repo root:
    python3 -m tools.nm.experiments.generate_candidates

Writes tools/nm/experiments/candidates_12.txt with sections ordered from
most puzzle-derived to broad English word-list coverage.
"""

from __future__ import annotations

import re
from collections import OrderedDict
from pathlib import Path

from ..board import build_board
from ..jigsaw import LETTERS, build_jigsaw
from ..pages import REPO_ROOT, load_pages
from ..periodic import PeriodicTable
from ..pi import get_pi_digits
from ..static import build_static_screen
from ..traces import letter_occurrences, trace_pair_paths

OUT_PATH = Path(__file__).with_name("candidates_12.txt")
AX12 = re.compile(r"^[A-X]{12}$")
HIDDEN_MAP = {str(d): ch for d, ch in enumerate("WBHLIATCEK")}
SEEDS = ("GONEPHISHING", "NLMFISLAWAFT", "TPMISOLLMOTA")
SITE_TOKENS = (
    "MATHEMATICAL", "CONTRIBUTORS", "INTERRUPTION", "INTERSECTION",
    "COORDINATING", "PHILOSOPHERS", "COMPETENCIES", "DEMONSTRATES",
    "DISENCHANTED", "DISASSEMBLED",
)


def caesar(text: str, shift: int) -> str:
    return "".join(chr((ord(c) - 65 + shift) % 26 + 65) for c in text)


def atbash(text: str) -> str:
    return "".join(chr(90 - (ord(c) - 65)) for c in text)


def vig(text: str, key: str, sign: int = -1) -> str:
    key = key.upper()
    return "".join(
        chr((ord(c) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65)
        for i, c in enumerate(text)
    )


def ngrams(s: str, n: int = 12):
    for i in range(len(s) - n + 1):
        yield s[i : i + n]


def generate() -> "OrderedDict[str, list[str]]":
    pages = load_pages()
    table = PeriodicTable()
    board = build_board(pages)
    screen = build_static_screen(pages, board)
    jigsaw = build_jigsaw(pages, table)
    pi = get_pi_digits(1000)

    sections: "OrderedDict[str, list[str]]" = OrderedDict()
    seen: set[str] = set()

    def add_section(name: str, values) -> None:
        bucket = []
        for value in values:
            value = value.upper()
            if not AX12.fullmatch(value) or value in seen:
                continue
            seen.add(value)
            bucket.append(value)
        sections[name] = sorted(bucket)

    # 1. Seed phrases and simple geometric reorderings.
    vals = set(SEEDS)
    for s in SEEDS:
        for k in range(1, 12):
            vals.add(s[k:] + s[:k])
        vals.add(s[::-1])
        vals.add("".join(s[i ^ 1] for i in range(12)))  # adjacent pair swaps
        vals.add(s[::2] + s[1::2])
        vals.add("".join(sorted(s)))
        vals.add("".join(sorted(s, reverse=True)))
    add_section("seed phrases and reorderings", vals)

    # 2. Classical cipher transforms of the seed phrases.
    vals = set()
    keys = (
        "WHITE", "BLACK", "STATICIN", "NEUROMANCER", "OURFUTUREBLOOMS",
        "ORGANOMETALLIC", "TESSIERASHPOOL", "WINTERMUTE", "RUNBEYONDREALITY",
        "OSOSENTRY", "GONE", "PHISHING",
    )
    for s in SEEDS:
        for shift in range(26):
            vals.add(caesar(s, shift))
        vals.add(atbash(s))
        for key in keys:
            vals.add(vig(s, key, -1))
            vals.add(vig(s, key, 1))
            vals.add(
                "".join(
                    chr((ord(key[i % len(key)]) - ord(c)) % 26 + 65)
                    for i, c in enumerate(s)
                )
            )
    add_section("cipher transforms of seed phrases", vals)

    # 3. offset_vector transforms of the seed phrases.
    import json
    meta = json.load(open(REPO_ROOT / "pages_metadata.json", encoding="utf-8"))
    off_sets: dict[str, set[int]] = {}
    for entry in meta.values():
        ov = entry.get("offset_vector")
        letter = entry.get("center_character")
        if ov and letter in LETTERS:
            off_sets.setdefault(letter, set()).add(ov["index_diff"])
    offsets = {k: next(iter(v)) for k, v in off_sets.items()}
    vals = set()
    for s in SEEDS:
        v = [offsets[c] for c in s]
        vals.add("".join(chr(ord("A") + (x - 1) % 26) for x in v))
        vals.add("".join(chr(ord("A") + (x - 1) % 24) for x in v))
        vals.add("".join(HIDDEN_MAP[pi[x - 1]] for x in v))
        vals.add(
            "".join(
                chr(ord("A") + ((int(pi[x - 1 : x + 1]) - 1) % 26)) for x in v
            )
        )
    add_section("offset_vector / pi transforms of seed phrases", vals)

    # 4. Element-based letter substitutions and seed arithmetic.
    first_symbol = {}
    atomic_mod24 = {}
    for letter in LETTERS:
        pair = jigsaw.pairs[letter].element
        first_symbol[letter] = pair.symbol[0]
        atomic_mod24[letter] = chr(ord("A") + (pair.atomic_number - 1) % 24)
    vals = set()
    for s in SEEDS:
        vals.add("".join(first_symbol[c] for c in s))
        vals.add("".join(atomic_mod24[c] for c in s))
    for i, x in enumerate(SEEDS):
        for y in SEEDS[i + 1 :]:
            for op in ("add", "sub_xy", "sub_yx", "abs"):
                out = []
                for a, b in zip(x, y):
                    av, bv = ord(a) - 65, ord(b) - 65
                    if op == "add":
                        z = (av + bv) % 24
                    elif op == "sub_xy":
                        z = (av - bv) % 24
                    elif op == "sub_yx":
                        z = (bv - av) % 24
                    else:
                        z = abs(av - bv) % 24
                    out.append(chr(ord("A") + z))
                vals.add("".join(out))
    add_section("element substitutions and seed arithmetic", vals)

    # 5. Puzzle-data 12-grams.
    vals = set()
    # Jigsaw letter grid row-major + per-row letter strips
    jig_cells = {}
    for pg, (x, y) in jigsaw.positions.items():
        letter = pages[pg].centre_letter
        if letter:
            jig_cells[(x, y)] = letter
    row_letters = []
    for y in range(len(jigsaw.rows)):
        xs = range(jigsaw.offsets[y], jigsaw.offsets[y] + len(jigsaw.rows[y]))
        strip = "".join(jig_cells.get((x, y), "") for x in xs)
        row_letters.append(strip)
        vals.update(ngrams(strip))
    vals.update(ngrams("".join(row_letters)))

    # Mapped static centre digits in reading order, plus grid rows/cols/diagonals.
    static_letters = [HIDDEN_MAP[p.centre] for p in screen.stop_pages()]
    vals.update(ngrams("".join(static_letters)))
    grid = [static_letters[r * 15 : (r + 1) * 15] for r in range(15)]
    lines = ["".join(row) for row in grid]
    lines += ["".join(grid[r][c] for r in range(15)) for c in range(15)]
    for start in range(15):
        lines.append("".join(grid[i][i - start] for i in range(start, 15)))
        lines.append("".join(grid[i][start - i] for i in range(start + 1)))
    for line in lines:
        vals.update(ngrams(line))

    # Jigsaw letterless centre digits mapped in tile reading order.
    jig_letterless = []
    for row in jigsaw.rows:
        for page in row:
            if page.centre.isdigit():
                jig_letterless.append(HIDDEN_MAP[page.centre])
    vals.update(ngrams("".join(jig_letterless)))

    # All jigsaw centre tokens mapped (letters unchanged, digits mapped).
    all_jig = []
    for row in jigsaw.rows:
        for page in row:
            tok = page.centre
            all_jig.append(HIDDEN_MAP.get(tok, tok))
    vals.update(ngrams("".join(all_jig)))
    add_section("puzzle-data 12-grams (mapped streams / jigsaw)", vals)

    # 6. Public site/forum text tokens observed 2027-01-01.
    add_section("public site/forum 12-letter A-X tokens", SITE_TOKENS)

    # 7. English dictionary words (lowercase entries) restricted to A-X letters.
    word_path = Path("/usr/share/dict/american-english")
    if word_path.exists():
        words = []
        for line in word_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if re.fullmatch(r"[a-z]{12}", line):
                w = line.upper()
                if AX12.fullmatch(w):
                    words.append(w)
        add_section("English 12-letter words over A-X", words)

    return sections


def main() -> int:
    sections = generate()
    lines = [
        "# 12-letter A-X candidates for the second-solution input field",
        "# Generated by tools/nm/experiments/generate_candidates.py",
        "# All lines below are exactly 12 chars over A-X (no Y/Z/digits).",
        "",
    ]
    total = 0
    for name, vals in sections.items():
        lines.append(f"# === {name} ({len(vals)}) ===")
        lines.extend(vals)
        lines.append("")
        total += len(vals)
        print(f"{name}: {len(vals)}")
    lines.append(f"# total unique candidates: {total}")
    OUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT_PATH} ({total} candidates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
