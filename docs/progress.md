# Progress — Organometallic Designer III

Updated after importing the community solve walkthrough.

## Status: SOLVED

**Final answer: `OURFUTUREBLOOMS` ("Our future blooms")** — 15 characters, accepted by the live site (`runbeyondreality.com`).

- Full illustrated walkthrough (community solve, finished 16 Dec 2026):
  `input/organometallic_designer_iii_walkthrough_of_the_solve.md`
  (figures in `input/assets/walkthrough-*.png`, converted from an MHTML export with `tools/mht_to_md.py`).
- The walkthrough was re-checked against `input/all.txt` in this workspace: the final 15-stop
  extraction reproduces the full answer table exactly (see §6).
- `THEBEEWCAALLBAE` from the earlier session was a **false lead**, not an intermediate ciphertext
  (see §7). The jigsaw and the 3-5-8 Braille teaser are now explained too.

---

## 1. Page taxonomy

The PDF has a cover (page 1) and 585 grid pages (pages 2–586), each a 15×15 grid.
The pages come in five kinds:

| Kind | Pages | How to recognise it | What it is for |
| --- | --- | --- | --- |
| Letter pictures | 10 | A 7×7 box in which one repeated digit draws a large letter | Hint: the colour rule |
| Black-square pages | 28 | One cell is a black square instead of a digit | Hint: the number π |
| Border pages | 216 | Below the top row, every digit is odd (187 pages) or every digit is even (29 pages) | The frame of the mosaic |
| Static pages | 225 | Ordinary mixed digits, nothing unusual | The centre of the mosaic, and the answer |
| Jigsaw pages | 106 | Each edge row or column is identical to an edge of another page; 48 of them have a letter in the centre cell | The clue for the row rule in Step 3 |

On border and static pages the top row is special: the **header**. The 14 rows below it are the
**body** (14×15 = 210 digits).

Reference counts verified from `input/all.txt`: 369 mixed-parity pages (10 + 28 + 225 + 106),
216 border (187 ALL-ODD + 29 ALL-EVEN), 48 jigsaw centre letters (A–X each twice), 28 block pages.

## 2. The two hints

**Colour rule.** Ten pages each hide a large letter drawn with one repeated digit. Sorted by that
digit, the letters spell two words:

| Digit | 1 | 3 | 5 | 7 | 9 | 0 | 2 | 4 | 6 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Letter | B | L | A | C | K | W | H | I | T | E |
| PDF page | 521 | 61 | 147 | 418 | 56 | 415 | 97 | 26 | 235 | 380 |

So odd digits are black, even digits are white. Only the **parity rule** is actually needed; the
exact digit→letter assignment is not used in the answer.

**The number π.** The 28 black-square pages each show one black square in a different cell. Stacked
on one grid they draw the Greek letter π, hinting that the digits of π (3.14159…) are needed.

## 3. Build the mosaic

The 441 border + static pages tile a 21×21 square; each page's header gives its cell.

**Row rule (derived from the jigsaw):**

1. Add up all 15 digits of the header.
2. Read the last two header digits as one number.
3. The row is the remainder of the sum divided by that number:
   `row = sum(header) mod int(header[-2:])`.

**Column rule (found by solvers by trial; π hint):**

1. Read the first five header digits as a number `N`.
2. Take the Nth and (N+1)th digits of π after the decimal point (`3.14159…`: digit 1 is `1`,
   digit 2 is `4`).
3. Read those two digits as a two-digit number: that is the column.

Worked example — PDF page 359, header `2 2 3 5 4 3 3 0 4 1 2 2 8 1 9`:
sum = 49, last two digits = 19, `49 mod 19 = 11` → row 11.
`N = 22354`; π digits 22,354 and 22,355 are `0` and `7` → column 7.
All 441 pages land on distinct cells and fill the 21×21 grid bijectively.

**Where the row rule comes from (jigsaw = periodic table).**
The 106 jigsaw pages join edge to edge into a stepped shape of rows 30 / 24 / 24 / 14 / 14.
That is exactly the empty space at the top of the **wide 32-column periodic table** (with the two
f-block rows moved back into the table); the job title "Organometallic Designer" hints at the
periodic table.

Forty-eight jigsaw pages have a centre letter A–X, each letter twice. For each letter:

1. Find its two pages in the jigsaw and note the move vector from the first to the second.
2. Apply the same move again starting from the second page.
3. It lands on an element; write down that element's symbol.
   (Each pair works in only one direction.)

Taken in alphabetical order A–X, the 24 symbols are:

```
S U Mt He F Ir S Tl I Ne Mo Db Y I Ts F In Al Pa Ir I Sr O W
```

Read together: **SUM THE FIRST LINE, MOD BY ITS FINAL PAIR, IS ROW** — i.e. sum the header (first
line) modulo the final pair of header digits gives the row.

**Reading the mosaic.** Each page is one tile: black if its body is all odd, white if all even,
grey if mixed. The result is a black frame three tiles thick around a 15×15 block of grey static
pages, with 29 white tiles in the frame's middle ring. Start at the white tile in the bottom row,
third column (next to the lower-left corner), go clockwise, and read Morse:

- one white tile = dot; three white tiles in a row = dash;
- one black tile separates dots/dashes inside a letter; three separate letters; eight separate words.

It spells **IN STATIC** — the answer is hidden in the 225 static pages in the centre.

## 4. Play the static as a film

- The screen is the 15×15 block of static pages (each page is one pixel).
- Each page's body has 210 digits (14 rows of 15, row-major left→right, top→bottom).
- Frame 1 shows the first body digit of every page, frame 2 the second, …, frame 210 the last.
- Colour each pixel by parity: odd = black, even = white.

Almost all of it is random flicker, except a 3×3 **X**: black corners, black centre, white
in-between. It appears 15 times, holding still for 3 frames each time:

```
16-18, 29-31, 41-43, 54-56, 67-69, 79-81, 92-94,
104-106, 117-119, 130-132, 142-144, 155-157, 168-170, 180-182, 193-195
```

The first stop is frames 16–18 and the last 193–195, evenly spaced. It never appears elsewhere;
about 69 chance X shapes would be expected, so accidental ones were removed.

The 15 stop centres (walkthrough uses 1-based screen coordinates; subtract 1 for 0-based) and the
PDF page at each centre:

| Stop | Screen (row, col) | PDF page |
| --- | --- | --- |
| 1 | 9, 5 | 442 |
| 2 | 12, 8 | 141 |
| 3 | 10, 8 | 319 |
| 4 | 12, 6 | 265 |
| 5 | 12, 10 | 476 |
| 6 | 12, 9 | 192 |
| 7 | 8, 9 | 102 |
| 8 | 9, 8 | 198 |
| 9 | 6, 11 | 583 |
| 10 | 6, 9 | 297 |
| 11 | 4, 11 | 481 |
| 12 | 4, 6 | 328 |
| 13 | 6, 8 | 560 |
| 14 | 4, 8 | 173 |
| 15 | 7, 5 | 341 |

(0-based screen centres, matching the earlier session's list: `(8,4) (11,7) (9,7) (11,5) (11,9)
(11,8) (7,8) (8,7) (5,10) (5,8) (3,10) (3,5) (5,7) (3,7) (6,4)`.)

## 5. Join the stops → instruction

Mark each X centre on the 15×15 screen and connect stops 1→2→3→…→15 in order. The line draws two
arrows, each with a number:

- a blue arrow pointing north-east with a **3** beside it;
- an orange arrow pointing south-east with a **1** beside it.

Instruction: **go 3 steps north-east, and go 1 step south-east.**

## 6. Read the answer

For each of the 15 stops:

1. Open the static page at the centre of the X (table in §4).
2. Find the starting cell: the same row and column as the stop's place on the screen, counting the
   header as row 1 (so 0-based grid index `[row-1][col-1]`).
3. Move **three cells up and to the right** (−3 rows, +3 cols): that digit is the **tens**.
4. From the starting cell, move **one cell down and to the right** (+1 row, +1 col): that digit is
   the **units**.
5. The two digits give a number 01–26 → position in the alphabet (01 = A … 26 = Z).

Worked example, stop 1: page 442, start row 9, col 5 → (row 6, col 8) holds `1`, (row 10, col 6)
holds `5` → 15 → **O**.

| Stop | Screen (row, col) | PDF page | Number | Letter |
| --- | --- | --- | --- | --- |
| 1 | 9, 5 | 442 | 15 | O |
| 2 | 12, 8 | 141 | 21 | U |
| 3 | 10, 8 | 319 | 18 | R |
| 4 | 12, 6 | 265 | 06 | F |
| 5 | 12, 10 | 476 | 21 | U |
| 6 | 12, 9 | 192 | 20 | T |
| 7 | 8, 9 | 102 | 21 | U |
| 8 | 9, 8 | 198 | 18 | R |
| 9 | 6, 11 | 583 | 05 | E |
| 10 | 6, 9 | 297 | 02 | B |
| 11 | 4, 11 | 481 | 12 | L |
| 12 | 4, 6 | 328 | 15 | O |
| 13 | 6, 8 | 560 | 15 | O |
| 14 | 4, 8 | 173 | 13 | M |
| 15 | 7, 5 | 341 | 19 | S |

Reading down the last column: **OUR FUTURE BLOOMS** → typed without spaces as **`OURFUTUREBLOOMS`**;
the site accepts it.

Verification in this workspace: parsing the 15 pages from `input/all.txt` with the above rule
reproduces every tens/units digit, number, and letter in the table, giving `OURFUTUREBLOOMS`.

## 7. Corrections to earlier notes / dead ends

- **`THEBEEWCAALLBAE` was a false lead.** Reading cell `(7,7)` of the 15 stop pages and decoding via
  the hidden-letter substitution happened to start with `THEBEE`, but it is not the answer or an
  intermediate ciphertext. The real answer uses each stop's own screen coordinate plus the (3 NE,
  1 SE) offsets, then alphabet positions.
- **The 3-5-8 Braille teaser (`clue.txt`) plays no part in this PDF solve**, but it was not a dead
  decoy: per owner clarification, `538` was itself an accepted ARG solution entered in the same
  console input field (the ARG reuses one solution field across stages).
- **The exact BLACK/WHITE digit→letter mapping is not required** — only odd = black / even = white.
- **Jigsaw role is no longer unknown**: the shape is the periodic-table gap; A–X pairs give the 24
  element symbols encoding the row-rule message. The jigsaw centre digits and other tile body
  patterns were not needed.
- **Old move sequence / path-tracing attempts were not the intended read**: the stops are joined
  in order to form the NE/SE arrow instruction.
- **Thematic guess `ORGANOMETALLICS` was not the answer.**
- **"No candidate submitted yet" is obsolete**: per the walkthrough, `OURFUTUREBLOOMS` is accepted by
  the site. (Not independently re-submitted in this workspace — no live session token was used.)
- Earlier session's verified page-class counts, board mapping rules, hidden-letter table, stop
  frames and 0-based stop coordinates all match the walkthrough.
- `tmp/` scratch files, `clue.txt`, and `discord.txt` are gitignored and absent from the clone.

## 8. Live-site reference (for any next stage)

- UI string: *"You'll prove your success with a 15-character string."*
- Both solution and vault hash: `sha256("osos-entry:" + INPUT.toUpperCase())` hex.
- `POST /api/console/solution` body `{"solutionHash": "..."}` — 403 wrong, 200 returns
  `{questionToken}`. Rate-limited: do not brute force. All ARG stages/solutions use this same input
  field; `538` (the 3-5-8 clue) and `OURFUTUREBLOOMS` were both accepted here.
- `POST /api/console/vault` body `{"passwordHash": "..."}` — guess `OFOMFHS` returned 403.
- `POST /api/console/questions` body `{}` returns Fabrication quiz Q1 (separate from PDF puzzle;
  brochure suggests 1990s, likely answer D — not verified).
- `POST /api/forum` body `{"forumKeys":[]}` (no auth) returns 5 articles, including `short_story`
  mentioning `OFOMFHS`.
- Session/submission requires headed Chromium through Cloudflare Turnstile (see `AGENTS.md`).
- Open optional follow-ups: capture what `questionToken` unlocks after submitting the solution;
  explore vault/Fabrication quiz/forum for later lore. None are needed for this puzzle.

## 9. Open lead: possible second solution (unverified)

Recent hints outside this repo are believed to point to a second solution. The strings noted so far:

| String | Length | Notes |
| --- | --- | --- |
| `GONEPHISHING` | 12 | Reads as "GONE PHISHING"; plausible phrase/hint. |
| `NLMFISLAWAFT` | 12 | Opaque; no simple Caesar/Vigenère/columnar relation found. |
| `TPMISOLLMOTA` | 12 | Long shot; likely a red herring. |

- None occurs in the repo (text or binary files), and the source/context of the recent hints is not
  in the clone.
- All three are 12 characters, not the confirmed 15-character solution length; which input they
  might belong to (solution, vault, or something else) is unknown.
- Not verified against the live site. Treat as unverified leads only.

### Trace harness (Phase 3) and ruled-out pairing test

`tools/nm` now reconstructs all verified puzzle data (pages, board/mosaic, static film, wide
periodic table, jigsaw) and traces any A–X phrase through it:

- Every letter A–X maps via its jigsaw tile pair to an element: e.g.
  `GONEPHISHING -> S Ts I F F Tl I Pa Tl I I S`, `NLMFISLAWAFT -> I Db Y Ir I Pa Db S O S Ir Ir`,
  `TPMISOLLMOTA -> Ir F Y I Pa Ts Db Db Y Ts Ir S`.
- `tools/nm/traces.py` also exposes ordered-pair paths: between two letters there are 4 occurrence
  paths in one direction and 4 in the reverse direction (8 total), each with a move vector that can
  be repeated from the destination to test whether it lands on a periodic-table element.
- Tested same-position pairing `GONEPHISHING` vs `NLMFISLAWAFT`:
  `G/N, O/L, N/M, E/F, P/I, H/S, I/L, S/A, H/W, I/A, N/F, G/T`.
  - All-8-direction element hits per pair: `[1, 3, 3, 2, 2, 3, 1, 1, 0, 2, 2, 3]` (23/96 total).
  - Forward-only (`GONEPHISHING` letter → `NLMFISLAWAFT` letter) hits: `[0, 1, 2, 2, 1, 1, 1, 1, 0, 1, 1, 3]`.
  - **`H/W` has 0/8 hits in both directions**, so the hypothesis that a valid pair would have
    exactly one of eight paths landing on an element (and/or be ordered first→second) is not
    supported under the repeated-vector rule. The same-position pairing lead is therefore
    effectively dead unless the path rule or pairing convention is different.
- Reproduce:
  - `python3 -m tools.nm.validate` (22/22 golden checks)
  - `python3 -m tools.nm.traces GONEPHISHING --pairs`
  - `python3 -m tools.nm.experiments.second_solution`

### Phase 4 experiments (all negative so far)

Implemented in `tools/nm/experiments/second_solution_ideas.py`:

- **offset_vector channel**: A–X map to unique `index_diff` values 36–430 (`A318 … X36`).
  Offset mod26, π digit/pair at offset index, and metadata centre at offset index all produce
  gibberish for the three candidates.
- **Hidden-shape digit→letter map**: alphabet is only `{A,B,C,E,H,I,K,L,T,W}`, so all three
  candidates contain letters it cannot produce. No candidate substring occurs in mapped static or
  jigsaw digit streams.
- **Jigsaw spatial grid**: the 48 letters on the ragged 5-row grid have no straight-line run of
  ≥12 letters and no Boggle-style adjacent path spelling any candidate.
- **2^12 occurrence walks**: across all 4096 occurrence choices per phrase, the maximum number of
  consecutive repeated-vector element landings is 5/11 (`GONEPHISHING`), 7/11 (`NLMFISLAWAFT`),
  6/11 (`TPMISOLLMOTA`); no walk lands on an element at every step.
- **Bipartite pairing** (`GONEPHISHING` ↔ `NLMFISLAWAFT` positions): perfect matchings are **0**
  under “exactly one of 8 hits”, **0** under forward-only-no-reverse, **0** under forward-only-any;
  “exactly one forward hit” has 17952 matchings (weak, allows reverse hits and not selective).
- **3-5-8 indices** (1-based [3,5,8]): `NPS`, `MIA`, `MSL` for the three candidates — no signal
  (0-based: `EHH`, `FSW`, `IOM`).

### Experimental branch: visual + creative searches

`tools/nm/experiments/visual_exploration.py` generates PNGs in
`tools/nm/experiments/visuals/`; `creative_search.py` runs additional searches.

- **Visual checks (no new hidden image/message found):** static screen centre digits and
  hidden-map letters; expanded static/board page grids (parity + digits); jigsaw assembled centre
  tokens, letter-only grid, body digit/parity mosaic, pair-line drawing; film contact sheet all
  210 frames; board centre/header grids; class average/parity overlays; page-order 15×39 grids;
  non-board 144 pages in 12×12; digit masks; header-position sheets; hint-highlighted jigsaw grids;
  black-square page order plot.
- **Film pattern mining:** only the known 3×3 X bitmap is deliberately repeated (exactly 45
  occurrences, all at the 15 stops; no accidental X left). 4×4 pattern maxima are consistent with
  random noise; no second deliberate shape found.
- **P1/P2 observation:** reading the 48 jigsaw centre letters in row-major tile order and splitting
  first vs second occurrences gives two length-24 permutations of A–X:
  `first = OQKNLIUDFJWPESBGCVMRATHX`, `second = DJWPEKQGNRAIUVMFLOSBTXCH`. Tested as direct
  substitution keys and short compositions; no signal yet, but they are natural 24-letter key
  material.
- **Stop-page offset rescan:** scanning every valid pair of digit offsets from the 15 stop
  coordinates recovers only `OURFUTUREBLOOMS` at NE3/SE1 (-3,+3) / (+1,+1); no alternate 12-letter
  message.
- **Jigsaw letter-page same-cell offset scan:** combining same-cell digits from the two jigsaw pages
  of each hint letter across all 225 cells and simple rules (ab/ba/sum/diff/product) yields no
  readable output.
- **More negative searches:** jigsaw letter orderings (row/column/snake/page/offset/element/first-
  second) raw and under Vigenère/Beaufort/columnar hint keys; keyed window scans over mapped
  static/jigsaw/token streams; page-order header/centre/page-number stream miner; hint anagram and
  pattern checks (`GONE PHISHING`; `NLMFISLAWAFT` shares a substitution pattern with `TRANSCRIBING`
  but random 12-letter patterns match a word-list pattern ~33% of the time, so not significant).
- **Unexplained data point:** PDF page 538 (jigsaw tile at (7,1), no centre letter) has a 5×5 block
  of 24/25 digits ≥5 at rows 2–6, cols 4–8; across all non-border pages such an extreme is ~3%
  likely by chance, and it coincides with the accepted solution `538`. Maybe chance, but worth a
  second look.
- Branch: `experimental` (off `feature/12-letter-candidates`); main is untouched.

## 10. Working environment notes

- `pdftotext` is not installed in the current container, so `tools/extract_pdf.py` cannot run as-is;
  `input/all.txt` is the full text dump (cover + 585 pages) and serves the same purpose.
- `tools/mht_to_md.py` converts MHTML exports to Markdown (requires `beautifulsoup4`, `lxml`,
  `markdownify`); the walkthrough was imported with it.
