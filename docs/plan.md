# Organometallic Designer III — plan

## Status

Primary puzzle: **SOLVED** — `OURFUTUREBLOOMS` ("Our future blooms"), accepted by the live site.

- Full illustrated solution: `input/organometallic_designer_iii_walkthrough_of_the_solve.md`
- Verified tables, corrections, and dead ends: `docs/progress.md`

## Active focus: second-solution phrase search

Recent hints outside the repo are believed to point to a possible second solution. Current
12-letter candidates (all unverified; source/context not in repo; not tested against live site):

| Phrase | Notes |
| --- | --- |
| `GONEPHISHING` | Reads as "GONE PHISHING" |
| `NLMFISLAWAFT` | Opaque; no simple Caesar/Vigenère/columnar match to known keys |
| `TPMISOLLMOTA` | Real long shot; likely a red herring |

**Why this route looks promising:** all three use only letters **A–X**, the exact alphabet of the
48 jigsaw centre letters and of `index.html` Phrase Mode (`/^[A-X]$/`). Build the verified puzzle
data structures first, then trace the candidates through them instead of brute-forcing ciphers.

### Phase 0 — core data package (build first)

Proposed location: `tools/nm/` (pure Python dataclasses).

- `pages.py` — load `input/all.txt` into `Page` records: PDF page number, 15×15 grid, header,
  body, kind (`letter_picture`, `black_square`, `border_odd`, `border_even`, `static`, `jigsaw`),
  centre letter/block.
- `pi.py` — generate/cache 100k π digits (Chudnovsky; needs `sys.set_int_max_str_digits(0)`).
- `board.py` — 21×21 board mapping via header rules, parity mosaic, `cell_to_page`/`page_to_cell`.
- `validate.py` — golden checks: page-kind counts, 441-page bijection, page 359 → (11,7),
  Morse `IN STATIC`, 15 stops, final `OURFUTUREBLOOMS`.

### Phase 1 — static builder

- `static.py` / `video.py` — 225 static pages as the 15×15 screen; body extraction (14×15);
  210 parity frames; 3×3-X detector; 15 stops with frame ranges and 1-based screen coordinates;
  helpers for stop-page lookup and NE-3/SE-1 offsets.

### Phase 2 — periodic table / jigsaw

- `periodic.py` + `jigsaw.py` — embedded 118-element dataset with wide 32-column positions
  (f-block merged into periods 6–7); validate the 106 empty top cells against jigsaw rows
  30/24/24/14/14; assemble jigsaw tiles, pair A–X centre letters, compute move vectors, and land
  on elements.
- Golden checks: 24 symbols in A–X order concatenate to
  `SUMTHEFIRSTLINE MODBYITSFINALPAIR ISROW`; walkthrough anchors D→D→He and B→B→U.

### Phase 3 — trace harness

- `traces.py` + `experiments/` — candidate string → transformations:
  - **Pair trace**: letter → its two jigsaw tiles/pages, move vector, landing element; collect
    symbols, atomic numbers, coordinates.
  - **Path trace**: apply letter moves in sequence from candidate starts (table cells, jigsaw
    tiles, static/board coordinates) and inspect visited cells/symbols/parities.
  - **Page trace**: letter → its two page grids → centre digits, headers, body parity/bitmaps
    (programmatic equivalent of `index.html` Phrase Mode).
  - Compare the three candidates side by side; record findings in `docs/progress.md`.
- Avoid building a large cipher-search framework until the static/periodic-table route shows
  evidence.

### Phase 4 — next investigation plan (second-solution data mining)

The simple same-position 8-path rule is falsified (`H/W` has 0/8 element landings), so the next
pass focuses on unused channels and direct searches for a 12-letter A–X plaintext:

1. **Mine underused channels**
   - **`offset_vector` (`index_diff`)** — 48 lettered jigsaw pages, one unique value per A–X letter
     (36–430). Test as book-cipher indices into π / pages / headers / centre digits, or as a
     24-letter numeric key.
   - **Hidden-shape digit→letter map** (`0..9 -> W B H L I A T C E K`) — exact letter assignment
     was unused in the first solve; apply to centre digits, headers, jigsaw digits, and other digit
     streams (note the map covers only 10 letters, so it cannot directly produce most A–X phrases).
   - **58 letterless jigsaw tiles** — inspect their centre digits, headers and bodies (not read in
     Phase 2), plus the 10 letter-picture pages beyond their digit→letter summary.
   - **3-5-8 clue** — `538` was an accepted ARG solution in the shared input field; test 3/5/8 as
     indices/positions (1-based and 0-based) into candidate phrases, jigsaw data, and letter pairs.

2. **Re-examine jigsaw geometry**
   - Treat the 48 jigsaw letters on the ragged 5-row grid as a word-search / route grid: rows,
     columns, diagonals, and Boggle-style adjacent paths matching candidate phrases or natural
     12-letter A–X streams.

3. **Occurrence-walk brute force**
   - Each letter has two jigsaw occurrences: enumerate all 2^12 = 4096 occurrence choices per
     candidate phrase. Score every walk under several consecutive-step criteria (repeated-vector
     element landings, all-in-bounds, etc.) instead of relying on same-position pairing.

4. **Pairing / matching search**
   - Build a bipartite graph between the 12 positions of `GONEPHISHING` and `NLMFISLAWAFT` where an
     edge satisfies a unique-landing criterion (exactly one of 8 paths, forward-only, etc.); count /
     inspect perfect matchings (2^12 subset DP) to see whether a different pairing works.

5. **Direct 12-letter stream search**
   - Generate natural A–X letter streams (jigsaw rows/columns, mapped digit streams, offset-derived
     transforms) and scan for candidate phrases and plausible 12-letter A–X strings; record
     positive or negative findings in `docs/progress.md`.

*(Phase 4 experiments are implemented in `tools/nm/experiments/second_solution_ideas.py`; all
tested approaches were negative — see `docs/progress.md` §9.)*

## Other optional threads (lower priority)

- Capture `questionToken` / next lore by submitting `OURFUTUREBLOOMS` if a live session is
  available (`sha256("osos-entry:OURFUTUREBLOOMS")`); rate-limited — never brute force.
- Separate site modules: vault (`OFOMFHS` failed), Fabrication quiz (`/api/console/questions`),
  `/api/forum` articles.
- Regenerate the walkthrough from MHTML with `tools/mht_to_md.py <file.mht> -o
  input/organometallic_designer_iii_walkthrough_of_the_solve.md --assets-dir input/assets
  --prefix walkthrough-`.

## Cautions

- The confirmed primary answer is 15 chars; the second-solution candidates are 12 chars, so they
  may target a different input (solution, vault, or another stage).
- Validate any trace transform against the known solve first; `THEBEEWCAALLBAE` was a failed PDF
  extraction. The 3-5-8 clue itself was an accepted ARG solution (`538`) in the same console input
  field, though it is not part of the Organometallic Designer III PDF solve.
- `tmp/`, `clue.txt`, `discord.txt` are gitignored and absent from fresh clones.
