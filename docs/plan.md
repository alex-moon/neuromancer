# Organometallic Designer III — working plan

Goal: crack `input/organometallic-designer-iii.pdf`. Final answer is a **15-character string over `[0-9A-Z]`**. (The live site now explicitly says 15 characters; previous 14-character assumption is obsolete.)

Full verified findings, tables and scripts are in `docs/progress.md`; working files and `extracted.json` live in the gitignored `tmp/` directory.

## Current state (short version)

- Board 21×21 reconstructed from page headers: row = sum(header) mod last-two-digit number; col = 2-digit π substring at index first five header digits. All 441 board pages fill it bijectively.
- Border Morse = `STATIC IN` / `IN STATIC`.
- Video 15×15 screen gives 15 X-stops and 14 moves, all verified.
- Hidden 5×5 letter pages give digit→letter substitution:
  `0..9 -> W B H L I A T C E K` (even = WHITE letters, odd = BLACK letters).
- **Main finding:** reading cell (7,7) of each of the 15 stop pages (stop order) gives digits `628188075533158`, which decode to **`THEBEEWCAALLBAE`**. This is 15 chars and starts `THEBEE` (strong signal, not chance). Unknown whether this is final answer or intermediate ciphertext.
- Jigsaw reconstructed (106 tiles, 5 ragged rows of lengths 30/24/24/14/14, offsets 0/1/1/2/2); centre cells have 48 letters A–X each twice + 58 digits. Role still unknown.
- `clue.txt` (new Apple TV hint) is a 24×24 Braille bitmap showing a 2×2 four-lobe/circle motif: three filled circles containing literal digits **3**, **5**, **8**, and one hollow outline circle. Not yet interpreted.
- No candidate submitted yet. Site submission oracle works via headed Chromium session token (see `AGENTS.md`).

## Proposed next steps (priority order)

1. **Decrypt / explain `THEBEEWCAALLBAE` using the jigsaw.** 
   - Treat it as an intermediate ciphertext over the 10-letter alphabet; test jigsaw-derived keys/transpositions/substitutions systematically.
   - Attack the 48 jigsaw centre letters A–X twice as a permutation/codebook: pair occurrences, first/second occurrence orders, differences/vectors, boundary/interior splits, and how they could produce a 15-letter key or a reorder of the 15 letters.
   - Also test whether jigsaw centre grid rows/columns/columns-pairs (`30 = 2×15`) hide a 15-char key; test more natural coordinate maps from the 15 stop coords to the 30×5 jigsaw grid.
   - Reconsider whether the 58 centre digits or the `A–X` letter multiplicities encode a route/path or mask.

2. **Integrate `clue.txt`: 3, 5, 8 + four-lobe motif.**
   - Test 3/5/8 as 1-based or 0-based indices into `THEBEEWCAALLBAE`, the 15 stops, 14 moves, jigsaw rows, π digits, or board coordinates.
   - Compare the 2×2 filled/hollow icon motif with the site's four-lobe loading logo/console UI; see whether it means "3 of 4 lobes lit", a keypad/button pattern, or selects three of four something.
   - See `docs/progress.md` §5.5 for the corrected Braille rendering (do not use the earlier wrong bit mapping).

3. **Use the live-site oracle sparingly.** 
   - Get a session token via headed Chromium (Turnstile passes; see `AGENTS.md`).
   - Only submit high-confidence candidates with `POST /api/console/solution` (`{"solutionHash": sha256("osos-entry:"+ANSWER.toUpperCase())}`); do not brute force/spam (rate-limited). No submissions made as of end of session.
   - Thematic candidate to test if derivation stalls: `ORGANOMETALLICS` (15 chars vs 14-char `ORGANOMETALLIC`) — unverified, not derived yet.

4. **Supplementary site exploration (only if needed).**
   - `/api/forum` with `forumKeys:[]` returns articles incl. `short_story` containing `OFOMFHS`; vault password guess `OFOMFHS` failed.
   - `/api/console/questions` with `{}` returns Fabrication quiz Q1 (probably unrelated); brochure/brain quiz could be solved for lore only.
   - If spending more time here, check whether solving the Fabrication quiz unlocks a vault/forum clue relevant to the PDF.

5. **Housekeeping.**
   - Promote useful scripts from `tmp/` to `tools/` if they become part of final solution.
   - Keep updates in `docs/progress.md`; update this plan only when status/next steps change.

## Ruled out / cautions

- Do not trust the old 14-char statement.
- Center-digit extraction at other fixed cell offsets, self-indexing, and simple move-offset variants did not give readable text; `(7,7)` uniquely gave `THEBEE...`.
- Simple anagram/columnar/Vigenère attempts with obvious keys (`WHITE`, `BLACK`, `STATICIN`, etc.) failed; plaintext is probably not a simple transposition of the 15 letters.
- Jigsaw mosaic parity/grayscale looks random; move path (bbox 9×8) cannot fit the 5-row jigsaw without artificial wrap.
- Braille hint: must use correct Unicode dot mapping (bit3=row0col1, not row3col0).
- Do not store working artifacts in `/tmp`; keep them in repo `tmp/` (gitignored).
