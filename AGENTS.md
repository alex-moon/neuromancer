# AGENTS.md — neuromancer ARG workspace

## Repo purpose
Solve the Neuromancer (Apple TV) ARG puzzles. Current target: `input/organometallic-designer-iii.pdf` → a **15-character string over `[0-9A-Z]`**.

- Current findings, verified tables, attempts, and open leads: `docs/progress.md`.
- Forward plan/next steps: `docs/plan.md`.
- `discord.txt` = community findings summary; `clue.txt` = latest official Apple TV hint.
- `input/` is source material: do not modify originals. `input/pi_digits.txt` has only 20k digits; board mapping needs up to ~100k π digits (generate with `tmp/pi.py`).

## Working directory / storage
- Do **not** store in-progress work in `/tmp` (it gets wiped). Keep working files/scripts/data in repo `tmp/` (already gitignored).
- Useful existing artifacts in `tmp/`:
  - `extracted.json` — extracted 585 pages (`tools/extract_pdf.py` output)
  - `pi.py`, `pi_digits_100k.txt` — 100k π digits
  - `board.py`, `board_full.py`, `video.py`, `jigsaw.py`, `jigsaw2.py`, `test_mapping.py`, etc. — session analysis scripts
  - `sitejs/` — downloaded live site JS bundles; `forum.json`
  - `clue_clean2.png` — corrected rendering of `clue.txt`
- Only copy scripts into `tools/` when they are stable/useful long-term.

## Rebuild core data
```bash
python3 tools/extract_pdf.py input/organometallic-designer-iii.pdf -o tmp/extracted.json
python3 tools/analyze.py tmp/extracted.json
```
If π digits missing:
```bash
python3 tmp/pi.py 100000   # writes tmp/pi_digits_100k.txt; verify pi[26676-1:26676+1]=='02'
```
(Chudnovsky big-int script needs `sys.set_int_max_str_digits(0)`.)

## Live site: runbeyondreality.com
- Browser browsing via `playwright-cli open --browser=chromium https://runbeyondreality.com` works (default browser chrome path fails; headless Chromium fails Cloudflare Turnstile).
- **Session/submission works only with headed Chromium** (DISPLAY=:0 exists):
  - Use Playwright core at `/usr/local/lib/node_modules/@playwright/cli/node_modules/playwright-core`.
  - Chromium executable: `~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`.
  - Launch `headless:false`, args `['--no-sandbox','--disable-blink-features=AutomationControlled']`.
  - `tmp/get_session.js` loads the site and prints the JWT returned by `/api/session`; save to `tmp/session_token.txt`. Token is ephemeral — never commit/share it.
- Current site facts:
  - Main JS `assets/index-58-lhwKN.js`, chapter JS `assets/1-BgGosXwo.js`.
  - UI strings are encoded via custom base64 decoder in `assets/lobes-C-Mivlqw.js` (export `o`); decoded JSON array has 69 strings; `application.body` (index 58) says **“You'll prove your success with a 15-character string.”**
  - Hash formula for both solution and vault: `sha256("osos-entry:" + INPUT.toUpperCase())` hex.
- APIs with `Authorization: Bearer <sessionToken>`:
  - `POST /api/console/solution` body `{"solutionHash": "..."}`; 403 wrong, 200 returns `{questionToken}`. **Rate-limited: do not brute force or submit low-confidence guesses.** No candidate submitted yet.
  - `POST /api/console/vault` body `{"passwordHash": "..."}`; guess `OFOMFHS` failed 403.
  - `POST /api/console/questions` body `{}` returns Fabrication quiz Q1 (separate from PDF puzzle).
- `POST /api/forum` body `{"forumKeys":[]}` (no auth required) returns 5 articles, including `short_story` with `OFOMFHS`; no confirmed link to PDF answer.

## Clue.txt decoding gotcha
`clue.txt` is 6 non-empty lines of Unicode Braille = 24×24 bitmap. Correct Unicode dot mapping:
- bits 0,1,2 = dots 1,2,3 = left col rows 0,1,2
- bits 3,4,5 = dots 4,5,6 = right col rows 0,1,2
- bit 6 = dot 7 = left col row 3
- bit 7 = dot 8 = right col row 3
(Bit3 is **not** row3col0; using the wrong mapping garbles the image.) Correct render: 2×2 four-lobe/circle motif; three filled blobs contain literal digits `3`, `5`, `8`; top-right is hollow/outline.

## Safety / workflow
- Never commit unless user explicitly asks. Do not add secrets.
- Keep output/tool use concise; record substantial discoveries in `docs/progress.md`.
- Use `tmp/` for scratch, `tools/` for reusable scripts, `docs/` for shared knowledge.
