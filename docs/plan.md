# Organometallic Designer III — working plan

Goal: crack `input/organometallic-designer-iii.pdf`. Final answer is a **14-character string over `[0-9A-Z]`**.

## 1. What the file is

- 586 pages: page 1 = title ("Organometallic Designer III"), pages 2–586 = **585 grid pages**.
- Every grid page is **15 rows × 15 cells**, one digit `0-9` per cell, drawn with an embedded `SFMono-Regular` subset (Identity-H).
- The pages are slices of one continuous generated document (text `Tm` y advances by 768 units per page, with a ~6-row gap between pages). The page breaks are cosmetic; page order 1..585 is the natural order.
- 585 = 15 × 39.
- Glyph inventory in the font subset: digits `0-9`, uppercase `A-X` **only** (no Y/Z), lowercase letters needed for the title, space, and `█` (U+2588 FULL BLOCK).
- Page size 576×576 pt; each page's 15×15 grid is centered, monospaced, exactly 15 tokens per line.

Extraction used: `pdftotext` → split on form feeds → parse 15 lines of 15 tokens. Verified against raw content streams (`qpdf --qdf`), including the position of every non-digit glyph.

## 2. Confirmed facts

### 2.1 Page classes (parity of rows 1–14)

| class | pages | digits in rows 1–14 |
|---|---|---|
| MIXED | 369 | i.i.d. uniform over 0–9 (≈10% each) |
| ALL-ODD | 187 | uniform over {1,3,5,7,9} (≈20% each) |
| ALL-EVEN | 29 | uniform over {0,2,4,6,8} (≈20% each) |

- Row 0 is **always exempt**: uniform 0–9 on every page.
- 187 + 29 = 216 = 6³. 
- The digit *values* inside each class are uniform; the only structure is the page-level parity class.
- **All 76 non-digit pages are MIXED pages.** No special glyph ever appears on an ALL-ODD/ALL-EVEN page.

### 2.2 Letters

- 48 letters, each of **A–X exactly twice** (24 letters × 2). No Y/Z in the document at all.
- All 48 sit at the exact centre cell **(row 7, col 7)**.
- Letter page pairs (page A, page B):

```
A 244 562   B 332 525   C 172 394   D 234 401   E 352 414   F  22 153
G 274 454   H  92 448   I 348 485   J  45 475   K  81 373   L 506 580
M 385 441   N 163 223   O 360 584   P   8 433   Q 182 301   R  27 293
S 256 364   T 130 502   U 250 327   V 206 493   W 114 286   X 142 178
```

- In page order they read `PFRJKHWTXFNCXQVNDAUSGWRQUBIEOSKMCDEPMHGJIVTLBALO` — not plaintext in page order.
- Page placement is close to uniform: 22 in the first half / 26 in the second; gaps 4–37, mean 12.3.
- Checked: the two occurrences of the same letter do **not** share the same row-7/col-7 digits.

### 2.3 Blocks (`█`) — the π

Exactly 28 blocks, max one per page. Their in-page coordinates overlay to a π. Raster-order map:

```
row 3 : . . . # # # # # # # # # # . .
row 4 : . . # . . # . . . # . . . . .
row 5 : . . . . . # . . . # . . . . .
row 6 : . . . . . # . . . # . . . . .
row 7 : . . . . . # . . . # . . . . .
row 8 : . . . . # . . . . # . . . . .
row 9 : . . . . # . . . . # . . . . .
row 10: . . . # . . . . . # . . . . .
row 11: . . . # . . . . . . # # . . .
```
(cols 0–14 shown, `#` = block; row 3 is cols 3–12.)

Block page → cell:

```
34 (5,5)    39 (6,9)    57 (3,7)    69 (9,9)    74 (6,5)    106 (3,5)
118 (4,9)  134 (10,9) 138 (11,10) 167 (3,12)  190 (3,9)   210 (3,3)
217 (11,3) 229 (7,9)  240 (4,2)   316 (8,9)   356 (3,11)  408 (3,4)
421 (3,6)  437 (3,10) 461 (10,3)  467 (7,5)   489 (8,4)   531 (9,4)
539 (5,9)  546 (4,5)  568 (11,11) 575 (3,8)
```

- Row counts: row 3 = 10, row 4 = 3, rows 5–10 = 2 each, row 11 = 3.
- Col counts: col 9 = 8, col 5 = 5, cols 3/4 = 3, cols 10/11 = 2, cols 2/6/7/8/12 = 1.
- Page numbers are spread across 34–575 (mean 290.6); one long gap 240→316.

### 2.4 Specials overall

- 76 special pages total (48 letters + 28 blocks); **at most one special per page**; all on MIXED pages.
- Special type sequence in page order (`L`=letter, `B`=block):

```
LLLBBLBBBLLBLBLBBLLLBLLLBLBBLBLBLLLLLLLBLLLLBLLLLLLBLBLBLLLBBLLBLLLLBBBLBBLL
```

- Page-number gaps between specials: mostly 4–12; a few up to 19.

## 3. Leads (ranked)

### 3.1 π = 28 = 14 × 2, and the cross idea (strongest)
- The π has **28 cells**. Split on the vertical centre line: cols ≤ 7 contain **14 cells**, cols ≥ 8 contain **14 cells**. So the glyph is naturally 14 + 14; answer is 14 chars.
- Independently, the **row 7 + column 7 cross** through a page's centre has 15 + 15 − 1 = 29 cells; dropping the centre gives **28 cells = 14 (row) + 14 (column)**. On the 48 letter pages the centre is the letter, so each such page literally contains a **14+14 digit cross** around its letter.
- This is the convergence to exploit: 28 = 14×2 appears both in the block stencil and in the centre cross of every letter page.
- First checks done: cross digits on the two pages of each letter pair do not match; cross digits are uniform; no simple correlation of cross sums with letter value (mod 24/34). Needs a proper encoding test (see §4.1).

### 3.2 585 = 15 × 39
Two natural page-coordinate maps:
- 39-wide layout: `p-1 = 39*R + C`, R∈0..14 (15 rows), C∈0..38 (39 cols).
- 15-wide layout: `p-1 = 15*R + C`, R∈0..38, C∈0..14. Here **C is a 0–14 digit** — the only coordinate in 0..14 besides the in-page cell coordinates.
- Both page and cell coordinates are 0–14, so block pairs could produce e.g. two base-15 digits, two hex-ish digits, or a 15×15 coordinate.

### 3.3 A–X = 24 = base-34 hint?
- 10 digits + 24 letters A–X = **34 symbols** actually used in the document (plus `█`). 24 divides as 4×6, 6×4, 3×8, 8×3, 2×12, 12×2.
- But the answer alphabet is `[0-9A-Z]` = **36** symbols, not 34, so base-34 may be a red herring. Keep as a secondary hypothesis (e.g. 4×6 Polybius, base-34 value of cross digits).

### 3.4 Page classes
- 187 ALL-ODD / 29 ALL-EVEN / 369 MIXED; 216 = 6³ special-class pages.
- Untested encodings: ternary (base-3) reading, positions of the 29 ALL-EVEN pages, arrangement of classes in the 15×39 page grid. Likely camouflage/decoy, but cheap to test.

## 4. Next experiments (actionable)

### 4.1 Cross extraction (per user's idea)
For every page, record:
- row 7 digits (15), column 7 digits (15).
For the 48 letter pages, remove the centre letter → `row7_L` (7), `row7_R` (7), `col7_U` (7), `col7_D` (7): **28 digits = 14 pairs**.
Test, in this order:
1. Pair each of the 14 row digits with the 14 column digits (left↔right, up↔down, symmetric offsets) → 14 two-digit values → ASCII/`[0-9A-Z]`/base-34/base-36.
2. Treat `left+right` (14 digits) and `up+down` (14 digits) as two 14-digit numbers; combine (difference/sum/mod) to 14 chars.
3. Same cross over block pages (block sometimes lies on row/col 7) and over all 585 pages, looking for the 14-char payload.
4. Use the letter value (A–X) as an ordering key for the 48 crosses, not just page order.

### 4.2 π half-pairing
Pair the 14 left-half cells with the 14 right-half cells (raster order, symmetry order, stroke order). For each pair use one of:
- page numbers (sum/diff mod 34/36/39/15),
- page coords R,C (both layouts),
- centre digits (as 2-digit values),
- cross digits at the corresponding cells.
Validate: all 14 results in `[0-9A-Z]` and readable.

### 4.3 Page-coordinate tests
For each block pair, form values from `(R1,C1,R2,C2)` in both layouts; test simple linear combinations mod 34/36/39, and intersections (row of one page, column of the other).

### 4.4 Page-class tests
- Read 216 class pages as bits/trits in page order and in 15×39 grid order; group by 5/6 trits → chars.
- Check the 29 ALL-EVEN page numbers as indices (mod 34/36, digits, sorted gaps).

## 5. Ruled out so far

- Letter sequence in page order is not readable (it is a double-occurrence word of A–X).
- The 28 centre digits (digit at (7,7) of block pages) cannot be perfectly paired into ASCII bytes in `[0-9A-Z]` (checked exhaustively).
- The 28 blocks have no domino tiling and no single symmetry/translation pairing; not literal adjacent-pixel glyphs.
- No π digits appear as substrings of the digit stream; no hidden text (white/invisible render modes), no extra fonts beyond the subset, no attachments/metadata.
- Letter values are not simple checksums of their page digits (sum/counts mod 26, etc.).

## 6. Reference data

- Total glyph cells: 585 × 225 = 131,625. Digits: 131,549; specials: 76.
- Digit frequencies: odd ≈ 12.5% each, even ≈ 7.4% each (explained entirely by page classes).
- Row 0 digits: uniform 0–9 across all pages.
- Font digit CIDs: `0=<043C>`, `1=<043E>`, `2..9=<0440>..<0447>`; block `=<05B7>`; letters have individual CIDs.

## 7. ARG context (from the live marketing site)

The puzzle is a job application in the *Neuromancer* (Apple TV) ARG:

- Trailhead: teaser IP -> `runbeyondreality.com` -> Ono-Sendai Model 7 console.
- Console: `DIX` -> Memory 1 -> *The Hard Line* / *Tessier-Ashpool* recruitment portal.
- Test packet is downloaded from **Organometallic Designer III -> Apply now -> Download Materials**; the page says:
  > "Our Organometallics team is the best, bar none. Prove you're one of them. ... You'll prove your success with a 14-character string."
- The solution entry is an on-screen keyboard: digits `0-9`, letters `A-Z`; submission is checked server-side.
- The check is `POST /api/console/solution` with `{"solutionHash": sha256("osos-entry:" + ANSWER.toUpperCase())}` (client code in `assets/1-BwNKB-U3.js`). A 403 means wrong; success returns a question token. Other console jobs ("Fabrication and Testing Research Associate", etc.) are lore quizzes from the brochure and are separate from this puzzle.
- Site assets downloaded to `input/assets/`: the Tessier-Ashpool brochure (front/back/flap/inside pages), room/environment images, prologue images, console screen, etc.

Community/ARG hints received (unverified):
- "marching squares", "moiré" — point at contour extraction from a scalar field and overlaying periodic grids/layers.
- Key words seen elsewhere in the ARG: `FABRICATIONS`, `TESTING`, `DECADE` (these look like answers to the *Fabrication and Testing* job quiz, not necessarily this puzzle).
- A possible 7-letter fragment: `OFOMFHS` (unconfirmed, source unclear).

## 8. Status and code

Not cracked. Best structural leads remain the π glyph (28 = 14×2, split into two 14-cell halves) and the 14+14 digit centre cross on letter pages. The digits themselves are provably i.i.d. noise (uniform per page class; no spatial, cross-page, or cross-cell correlation), so the payload must be in the specials/layout.

Tools added:

```bash
# 1) extract all 585 grids (JSON: grid, class, letters, blocks)
python3 tools/extract_pdf.py input/organometallic-designer-iii.pdf -o extracted.json

# 2) summary: page classes, digit stats, letter pairs, π overlay, cross stats
python3 tools/analyze.py extracted.json
```

Notes for future work:
- `input/all.txt` is the raw `pdftotext` dump (tracked).
- `input/pi_digits.txt` is the first 20k digits of π (tracked) used for the π-substring test (negative).
- The π block set is *not* edge-connected (components 21/2/2/1/2) — it behaves like a **contour trace**, consistent with the "marching squares" hint.
- The 28 blocks have no domino tiling and no single symmetry pairing; only their page-number parity splits perfectly 14 even / 14 odd.
- Submission format is hashed, so candidates can only be verified through the site.
