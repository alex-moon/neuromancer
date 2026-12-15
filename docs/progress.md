# Progress — Organometallic Designer III

Updated at end of 2026-12-15 session. Goal is a **15-character string over `[0-9A-Z]`** (the live site now says 15, not the old 14; see §5).

## 1. Status

- Full PDF structure verified end-to-end (board, border, video, jigsaw, hidden letters, π block pages).
- **Strongest new finding:** the 15 video X-stop positions select 15 mixed pages; taking the **centre cell (7,7) digit** of each selected page and decoding digits with the hidden-letter substitution gives:

  ```
  stop order digits: 628188075533158
  decoded letters:   THEBEEWCAALLBAE
  ```

  This is 15 characters and starts with `THEBEE` (very unlikely by chance), so this extraction chain is almost certainly intended. It is **not yet known** whether this is the final answer or an intermediate ciphertext (e.g. needing a jigsaw-derived key/transposition/cipher). No candidate has been submitted to the site yet.

## 2. Confirmed reconstruction (all re-verified from the PDF)

### 2.1 Page partition (585 grid pages)

- 28 π block pages (non-board)
- 216 border pages: 187 ALL-ODD / 29 ALL-EVEN (non-board; part of board)
  - Wait: border pages + mixed pages = 441 board pages; border pages are board border, mixed pages are board screen.
- 106 jigsaw tiles (non-board)
- 10 hidden 5×5 letter pages (non-board)
- 225 mixed pages = the 15×15 video screen (board pages)
- 441 board pages total = 21×21, every board page maps bijectively to one board cell:
  - row = `sum(header) mod int(header[-2:])` (all board pages give 1..21, never 0)
  - column = two-digit number at π digit index `N = int(header[:5])` after the decimal point; all board pages give 1..21, never 0/00.
  - `input/pi_digits.txt` only has 20k digits; board N values go up to ~99999. Generated 100k digits with Chudnovsky (`tmp/pi.py` worked; see §7).
- Border ring: 72 cells; white=dot / black=dash; clockwise from board (2,2)=page 427 gives `STATIC IN` (loop, so also `IN STATIC`).

### 2.2 Video

- 15×15 mixed pages = board rows/cols 4..18.
- 210 frames: frame k uses kth body digit (rows 1..14, row-major, 210 digits) of every mixed page.
- Exactly 15 X stops, each held 3 frames; all Xs verified:
  - frames `16-18, 29-31, 41-43, 54-56, 67-69, 79-81, 92-94, 104-106, 117-119, 130-132, 142-144, 155-157, 168-170, 180-182, 193-195`
  - centres in 15×15 picture (0-based): `(8,4) (11,7) (9,7) (11,5) (11,9) (11,8) (7,8) (8,7) (5,10) (5,8) (3,10) (3,5) (5,7) (3,7) (6,4)`
  - moves sequence: `SE3 N2 SW2 E4 W1 N4 SW1 NE3 W2 NE2 W5 SE2 N2 SW3`
  - X cell digit values are uniform conditioned only on parity (corners+centre odd, edges even); values do not look like a separate payload.

### 2.3 Hidden 5×5 letter pages and substitution key

Exact pages, letters and repeated digit values (all 5×5 patches contain page cell (7,7); all ten digit values 0-9 occur once):

| page | letter | digit |
|---|---|---|
| 26 | I | 4 |
| 56 | K | 9 |
| 61 | L | 3 |
| 97 | H | 2 |
| 147 | A | 5 |
| 235 | T | 6 |
| 380 | E | 8 |
| 415 | W | 0 |
| 418 | C | 7 |
| 521 | B | 1 |

Therefore digit→letter map (digits 0-9):

```
0 1 2 3 4 5 6 7 8 9
W B H L I A T C E K
```

Equivalently, even digits `0,2,4,6,8 -> W,H,I,T,E = WHITE`; odd digits `1,3,5,7,9 -> B,L,A,C,K = BLACK`. This both establishes the parity→colour convention and gives a usable digit→letter substitution.

### 2.4 Stop-page centre extraction

Screen coordinate `(r,c)` in the 15×15 picture corresponds to board `(r+4, c+4)`. Reading the centre cell `(7,7)` of the 15 selected mixed pages in stop order:

| stop | screen (r,c) | page | centre digit | decoded letter |
|---|---|---|---|---|
| 1 | (8,4) | 442 | 6 | T |
| 2 | (11,7) | 141 | 2 | H |
| 3 | (9,7) | 319 | 8 | E |
| 4 | (11,5) | 265 | 1 | B |
| 5 | (11,9) | 476 | 8 | E |
| 6 | (11,8) | 192 | 8 | E |
| 7 | (7,8) | 102 | 0 | W |
| 8 | (8,7) | 198 | 7 | C |
| 9 | (5,10) | 583 | 5 | A |
| 10 | (5,8) | 297 | 5 | A |
| 11 | (3,10) | 481 | 3 | L |
| 12 | (3,5) | 328 | 3 | L |
| 13 | (5,7) | 560 | 1 | B |
| 14 | (3,7) | 173 | 5 | A |
| 15 | (6,4) | 341 | 8 | E |

Result: `THEBEEWCAALLBAE`.

Note: `(7,7)` is the only fixed cell offset across all 15 stop pages that scores as readable English (`THEBEE...`); all 225 fixed offsets were scored, and other simple offsets/self-indexing gave gibberish.

### 2.5 Jigsaw (106 tiles)

- Edge matching is exact and unique (all 585 left-edge strings are distinct; top/bottom rows also unique).
- Horizontal matching (`right col == next left col`) gives 5 chains:
  - chain0 len 14: start page 7, end 92
  - chain1 len 24: start 558, end 327
  - chain2 len 14: start 572, end 584
  - chain3 len 24: start 64, end 414
  - chain4 len 30: start 300, end 170
- Vertical matching (`bottom row == next top row`) links chains uniquely into a 5-row ragged grid, top→bottom:
  - y=0: chain4, length 30, x offset 0 (normalised)
  - y=1: chain3, length 24, x offset 1
  - y=2: chain1, length 24, x offset 1
  - y=3: chain2, length 14, x offset 2
  - y=4: chain0, length 14, x offset 2
  - 6 tiles at the right end of chain4 have no vertical link (shape ragged).
- Full row page lists (left→right):
  - row0 (30): `300 360 472 182 81 110 516 370 145 163 349 580 77 432 66 82 386 485 411 250 196 434 326 119 17 446 234 389 401 170`
  - row1 (24): `64 406 375 187 153 475 538 330 334 340 405 41 483 114 433 443 445 45 352 35 286 8 547 414`
  - row2 (24): `558 554 364 332 367 454 172 206 10 452 373 107 385 301 293 562 274 215 223 27 435 244 348 327`
  - row3 (14): `572 502 493 448 490 441 178 312 98 420 512 22 506 584`
  - row4 (14): `7 256 525 132 570 100 390 258 518 29 130 142 394 92`
- Centre glyphs (cell (7,7)) in that row layout, raw:
  ```
  4O4QK2362N5L54545I7U683089D9D4
  5781FJ7078376WP85JE6WP2E
  53SB4GCV22K0MQRAG1NR3AIU
  5TVH9MX4378FLO
  9SB8508206TXCH
  ```
  - 48 letters A–X each exactly twice; 58 digits 0–9.
  - Centre digits mapped through the hidden-letter key give:
  ```
  IOIQKHLTHNALAIAIAICUTELWEKDKDI
  ACEBFJCWCELCTWPEAJETWPHE
  ALSBIGCVHHKWMQRAGBNRLAIU
  ATVHKMXILCEFLO
  KSBEAWEHWTTXCH
  ```
- Jigsaw tile bodies (parity/grayscale mosaic) look random; no image/text found. Assembled shape dimensions 30×5, 106 occupied cells; column heights `[1,3,5×14,3×9,1×5]`.

## 3. Tests already attempted on `THEBEEWCAALLBAE` / jigsaw

- All 225 constant cell-offset strings from the 15 stop pages scored; `(7,7)` uniquely gives `THEBEEWCAALLBAE` with a strong English-like prefix.
- Simple reorderings of the 15 letters (reverse, row/col sort, many linear projections) did not give an English phrase.
- Not a simple anagram: no 2-word or 3-word anagram with `THE` in `/usr/share/dict/words`; no obvious common phrase (though obscure word-list combinations exist).
- Tried Vigenère/Beaufort/Atbash-Vigenère with keys `WHITE`, `BLACK`, `WHITEBLACK`, `STATICIN`, `NEUROMANCER`, etc.; no readable output.
- Tried columnar transpositions with keys `WHITE`/`BLACK`/`WHITEBLACK`; no readable output.
- Tried ~1500 affine map variants from the 15 screen coordinates to the 30×5 jigsaw centre grid (plus row-mod/column-pair variants); none produced an obvious phrase.
- Applied simple jigsaw-letter first/second-occurrence permutations (24-letter permutation of A–X) to the 15-letter string; no readable output.
- Searched jigsaw centre grid for straight-line/Boggle dictionary words (mapped and raw); only random short words (as expected for a 10/24-letter alphabet).
- Tried using move directions/counts/stop coordinates/centre digits as Caesar/Vigenère keys; no readable output.
- Tried move-path tracing on jigsaw grid (with/without wrap): path bbox is 9×8, cannot fit the 5-row jigsaw without artificial wrap; wrapped outputs looked random.
- Perimeter/edge digits and jigsaw boundary mapped through hidden-letter key: no clear message; only random `THE` occurrence in 1050 chars.

## 4. Open leads / strongest hypotheses

1. **`THEBEEWCAALLBAE` is probably an intermediate ciphertext** (or a weird passphrase). It uses only the 10-letter alphabet `{W,H,I,T,E,B,L,A,C,K}` because of the hidden-letter substitution; maybe another layer uses the jigsaw.
2. The jigsaw's 48 letter tiles (A–X twice) / 58 digit tiles / ragged shape are not yet explained. Possible roles:
   - a key/permutation/substitution derived from paired letters A–X;
   - a 15-character key hidden in the centre grid or its rows;
   - a mask/filter for the 15 stops or for centre digits;
   - a decoy.
3. Could the final answer be a thematic 15-char string such as `ORGANOMETALLICS`? (Note `ORGANOMETALLICS` is exactly 15 chars, while `ORGANOMETALLIC` is 14.) Not derived; only a thematic candidate to consider against the oracle.
4. Site vault/forum/quiz may hold supplementary clues (see §5); forum article `short_story` contains `OFOMFHS`; irrelevant so far.

## 5. Live site investigation (runbeyondreality.com)

- The site was updated since the old notes:
  - background asset now `Desktop_OnoRoomEnv_p1_v17_AM_01-BX8fn80W.webp` (old was v16).
  - chapter bundle now `assets/1-BgGosXwo.js` (old was `1-BwNKB-U3.js`), main `assets/index-58-lhwKN.js`.
  - decoded UI strings confirm `application.body` now says: **"You'll prove your success with a 15-character string."**
  - Decoding tips: UI strings are a custom base64 (`lobes-C-Mivlqw.js` export `o` = decoder; alphabet uses `spoilers` rotation + base64) and decode to a 69-string JSON array; the full list was extracted during this session. `15-character` is string index 58.
- Browser/session:
  - `playwright-cli open --browser=chromium` works for browsing/screenshots but headless Chromium failed Cloudflare Turnstile (no GPU adapter; session 401), so puzzle submission is unavailable via that CLI path.
  - **Working Turnstile/session path:** launch Chromium **headed** via Node using Playwright core (`headless:false`, `DISPLAY=:0`), executable `~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`, args `['--no-sandbox','--disable-blink-features=AutomationControlled']`; page load calls `/api/session` and returns a JWT `sessionToken`.
  - Save token to `tmp/session_token.txt`; use header `Authorization: Bearer <token>`.
- APIs (with valid session):
  - `POST /api/console/questions` body `{}` returns Fabrication quiz Q1 (`stateToken`, question about founders meeting at Parisian computing conference; brochure says 1990s, so answer likely `D`). This quiz seems separate from the PDF puzzle.
  - `POST /api/console/vault` body `{"passwordHash": sha256("osos-entry:"+PASSWORD.toUpperCase())}`; tried `OFOMFHS` → 403 `incorrect password` (no other guesses tried).
  - `POST /api/console/solution` body `{"solutionHash": sha256("osos-entry:"+ANSWER.toUpperCase())}`; 403 = wrong, 200 returns `questionToken` (probably next step/lore). Do not brute force; server/client paces submissions (`[[1s,1],[60s,10]]`).
  - `POST /api/forum` body `{"forumKeys":[]}` (no auth needed) returns 5 articles: `mod_note`, `short_story` (contains `OFOMFHS` story about a friend/judge/lawyer + hints about password-protected file dumps), `vibe`, `terrible`, `leetspeak` (contains base64-ish image/ASCII). No clear link to PDF answer found.
- No solution candidate has been submitted yet. Only the failed vault guess `OFOMFHS` was made.

## 5.5 Official hint drop (`clue.txt`)

`clue.txt` contains 6 non-empty lines of Unicode Braille (12 Braille chars per line, blank lines between); it is a 2×4-dot-per-char bitmap, i.e. a **24×24 pixel image**.

- Important: use the correct Unicode Braille bit mapping (bit0=dot1 row0col0, bit1=dot2 row1col0, bit2=dot3 row2col0, bit3=dot4 row0col1, bit4=dot5 row1col1, bit5=dot6 row2col1, bit6=dot7 row3col0, bit7=dot8 row3col1). A first attempt with bit3 mapped to row3col0 gave a garbled image; corrected rendering is in `tmp/clue_clean2.png` and the corrected ASCII grid is below.
- Decoded image: a 2×2 grid of four ~11×11 rounded/filled icons:
  - top-left: filled round blob with a small vertical white slot containing the literal digit `3`
  - top-right: an outlined/hollow round blob (no digit)
  - bottom-left: filled round blob with a vertical white slot containing `5`
  - bottom-right: filled round blob with a vertical white slot containing `8`
- The only literal non-Braille symbols in `clue.txt` are therefore **3, 5, 8**. The rest is a four-lobe/circle motif (possibly related to the site's four-lobe loading logo).
- Not yet interpreted. Candidate interpretations for next steps: 1-based/0-based positions in the 15-char string / moves / stops / jigsaw rows; keypad/indices; four-lobe motif meaning "3 of 4" or which lobes are lit; positions in π or board coordinates.

Corrected 24×24 bitmap (`#` = raised dot; the digit slots were replaced by holes in this render):
```
   #####        ########
  #######      #       #
 #########    #        #
###########  #         #
####  #####  #         #
####  #####  #         #
####  #####  #         #
####  #####  #         #
 ##########  #        # 
  #########  #       #  
   ########  ########   
                        
                        
   ########  ########   
  #########  #########  
 ##########  ########## 
######  ###  #######  ##
######  ###  #######  ##
######  ###  #######  ##
######  ###  #######  ##
###########  ###########
 #########    ######### 
  #######      #######  
   #####        #####   
```

## 6. Reference counts / sanity

- 585 grid pages = 441 board (216 border + 225 mixed) + 144 non-board (28 blocks + 106 jigsaw + 10 hidden letters).
- 48 jigsaw letters A–X each twice; 58 jigsaw centre digits.
- 28 π block pages overlay to π; 28 block cells; block page list from prior plan is still valid.
- Font subset only has digits, A–X, block and title letters; answer keyboard supports full `0-9A-Z`.

## 7. Useful commands/files

- Rebuild extraction JSON:
  ```bash
  python3 tools/extract_pdf.py input/organometallic-designer-iii.pdf -o tmp/extracted.json
  python3 tools/analyze.py tmp/extracted.json
  ```
- Generate enough π digits (20k input is insufficient): use Chudnovsky binary splitting, set `sys.set_int_max_str_digits(0)`, request 100000 digits after decimal; verify `pi_digits[26676-1:26676+1] == '02'` (page 427 example). `tmp/pi.py` and `tmp/pi_digits_100k.txt` are kept in repo `tmp/`.
- Session-token helper: `tmp/get_session.js` (headed Chromium; prints JWT to stdout). See `AGENTS.md`.
- All analysis scripts and working files from this session were copied into repo `tmp/` (gitignored): `board.py`, `video.py`, `jigsaw.py`, `jigsaw2.py`, `test_mapping.py`, `test_keys.py`, `clue_clean2.png`, etc. Copy into `tools/` if they prove useful long-term.
