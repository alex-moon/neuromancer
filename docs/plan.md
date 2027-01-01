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
- Validate any trace transform against the known solve first; treat `THEBEEWCAALLBAE` and the
  3-5-8 teaser as known false leads/decoys.
- `tmp/`, `clue.txt`, `discord.txt` are gitignored and absent from fresh clones.
