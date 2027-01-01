# Organometallic Designer III — completed

**Status: SOLVED.** Final answer: **`OURFUTUREBLOOMS`** ("Our future blooms"), accepted by
`runbeyondreality.com`.

- Full illustrated solution: `input/organometallic_designer_iii_walkthrough_of_the_solve.md`
  (community solve finished 16 Dec 2026; figures in `input/assets/walkthrough-*.png`).
- Verified tables, details, and corrections to earlier notes: `docs/progress.md`.

## What changed from the previous plan

The old plan's priority lead — decrypting `THEBEEWCAALLBAE` with the jigsaw — was a dead end: that
string was a coincidence from reading the fixed centre cell `(7,7)` of the stop pages. The real
solve:

1. Jigsaw shape = empty cells at the top of the wide 32-column periodic table; A–X letter pairs
   give 24 element symbols spelling **SUM THE FIRST LINE, MOD BY ITS FINAL PAIR, IS ROW** (header
   sum mod last two header digits = board row).
2. Column = two-digit number formed by the Nth and (N+1)th π digits after the decimal, where
   N = first five header digits.
3. 441 border+static pages form the 21×21 mosaic; Morse on the frame reads **IN STATIC**.
4. 225 static pages form 210 video frames; the X has 15 stops at frames 16–18, 29–31, …, 193–195.
5. Joining the stops in order draws a NE arrow with **3** and a SE arrow with **1**.
6. From each stop's page, start at the stop's own screen row/column (header = row 1); 3 cells
   up-right gives the tens digit, 1 cell down-right gives the units digit; 01–26 → A–Z →
   **OURFUTUREBLOOMS**.

The 3-5-8 Braille teaser (`clue.txt`) is not used in this solve.

## Remaining optional follow-ups (not required)

1. If a live session is available, submitting `OURFUTUREBLOOMS` (`sha256("osos-entry:OURFUTUREBLOOMS")`)
   may return a `questionToken` and unlock the next lore step; do not brute force the endpoint.
2. Separate/unresolved site modules if they become relevant: vault password (`OFOMFHS` failed),
   Fabrication quiz (`/api/console/questions`), `/api/forum` articles.
3. Unverified second-solution lead from recent hints: 12-letter phrases `GONEPHISHING`,
   `NLMFISLAWAFT`, and long-shot `TPMISOLLMOTA`; source/context and target input are not in the repo
   (see `docs/progress.md` §9).
4. If the walkthrough is re-exported as MHTML, regenerate the Markdown with:
   `python3 tools/mht_to_md.py <file.mht> -o input/organometallic_designer_iii_walkthrough_of_the_solve.md --assets-dir input/assets --prefix walkthrough-`

## Cautions

- The answer is 15 characters (`OURFUTUREBLOOMS`); the old 14-character assumption is obsolete.
- Rate-limited submission endpoint: only submit confirmed candidates.
- `tmp/`, `clue.txt`, `discord.txt` are gitignored and not in the clone; keep working files in
  `tmp/` on machines that have them.
