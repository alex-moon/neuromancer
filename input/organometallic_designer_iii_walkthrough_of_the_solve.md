# Organometallic Designer III: walkthrough of the solve

16 Dec 2026 · @someone

The answer is **OURFUTUREBLOOMS**, "Our future blooms". It comes out in six steps, each found by looking at the same pages of numbers in a different way. No special knowledge is needed, only patience and a way to sort 585 pages.

## The puzzle

You are given one PDF and asked for a 15-letter password. The PDF is the "test packet" for the Organometallic Designer III role on the Tessier-Ashpool recruitment site, part of the Neuromancer "Run Beyond Reality" game.

- The PDF has a cover and 585 pages. Each page is a square grid of 15 rows and 15 columns, with one character in every cell.
- Almost every character is a digit from 0 to 9. A few pages have one letter or one black square in place of a digit.
- The answer box takes 15 characters, capital letters and digits only, with no spaces.

Page numbers in this walkthrough are the PDF's own. The cover is page 1, so the first grid is page 2 and the last is page 586.

One idea runs through the whole solve: the pages are not meant to be read one at a time. Each step lays many pages side by side, or on top of each other, until a picture appears.

## Step 1: Sort the pages

The 585 pages come in five kinds, and telling them apart is the first job. Two kinds can be spotted by eye; the rest are quicker to sort with a short computer script.

| Kind | Pages | How to recognise it | What it is for |
| --- | --- | --- | --- |
| Letter pictures | 10 | A 7×7 box in which one repeated digit draws a large letter | Hint: the colour rule |
| Black-square pages | 28 | One cell is a black square instead of a digit | Hint: the number π |
| Border pages | 216 | Below the top row, every digit is odd (187 pages) or every digit is even (29 pages) | The frame of the mosaic |
| Static pages | 225 | Ordinary mixed digits, nothing unusual | The centre of the mosaic, and the answer |
| Jigsaw pages | 106 | Each edge row or column is identical to an edge of another page; 48 of them have a letter in the centre cell | The clue for the row rule in Step 3 |

On border and static pages the top row is special. It is a label, called the **header** in this walkthrough. The 14 rows under it are the page's **body**.

## Step 2: Read the two hints

The letter pictures and the black squares are instructions for the later steps: one gives a colour rule, the other names a number.

**The colour rule.** Ten pages each hide a large letter, drawn with one digit. Sorted by that digit, the letters spell two words.

| Digit | 1 | 3 | 5 | 7 | 9 | 0 | 2 | 4 | 6 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Letter | B | L | A | C | K | W | H | I | T | E |
| PDF page | 521 | 61 | 147 | 418 | 56 | 415 | 97 | 26 | 235 | 380 |

The odd digits spell BLACK and the even digits spell WHITE. So the rule is: **odd digits are black, even digits are white.** With it, any page of digits becomes a black-and-white picture.

**The number π.** Twenty-eight pages each have one black square, every time in a different cell. Mark all 28 squares on a single grid, as if the pages were stacked and held up to the light, and they draw the Greek letter π. That says the digits of π (3.14159…) will be needed.

![Left: PDF page 521, where the digit 1 draws a letter B inside a 7 by 7 box. Right: the 28 black squares marked on one grid, forming the letter pi.](assets/walkthrough-step-2-read-the-two-hints.png)

## Step 3: Build the mosaic

The 441 border and static pages tile a square of 21 by 21, and each page's header says which square it belongs on. The finished picture carries a two-word message.

**Where the row rule comes from: the jigsaw.** The 106 jigsaw pages join edge to edge into a stepped shape: 30 pages in the top row, 24 in each of the next two rows and 14 in each of the last two. That is exactly the empty space at the top of the periodic table of elements in its wide, 32-column layout, where the two rows usually printed underneath are moved back into the table. The job title, Organometallic Designer, is the hint.

Forty-eight of the jigsaw pages have a letter in the centre cell, A to X, each letter twice. For each letter:

1. Find its two pages in the jigsaw and note the move from one to the other, for example “two squares to the right”.
2. Make the same move once more, starting from the second page.
3. You land on an element. Write down its symbol.

Each pair works in one direction only; the other way does not land on an element.

![The wide periodic table with the jigsaw, in blue, filling the empty cells at the top. Two examples are drawn: the move from D to D repeated once lands on He, and the move from B to B repeated once lands on U. The 24 elements the pairs point at are shaded orange.](assets/walkthrough-step-3-build-the-mosaic-1.png)

Taken in alphabetical order of the letters, the 24 symbols are S U Mt He F Ir S Tl I Ne Mo Db Y I Ts F In Al Pa Ir I Sr O W. Run together they read **SUM THE FIRST LINE, MOD BY ITS FINAL PAIR, IS ROW**. The first line is the header, and “mod” means the remainder after dividing.

**Finding the row.**

1. Add up all 15 digits of the header.
2. Read the last two header digits as one number.
3. Divide the sum by that number. The remainder is the row.

**Finding the column.**

1. Read the first five header digits as one number, N.
2. Count to the N-th digit of π after the decimal point. In 3.14159…, digit 1 is the 1 and digit 2 is the 4.
3. That digit and the next one, read as a two-digit number, are the column.

The column rule uses π, as the black squares hinted. No clue for its exact recipe has turned up so far; solvers found it by trial.

**A worked example.** PDF page 359 has the header 2 2 3 5 4 3 3 0 4 1 2 2 8 1 9.

- The digits add up to 49. The last two digits make 19. 49 divided by 19 leaves 11, so the page goes in row 11.
- The first five digits make 22354. The 22,354th and 22,355th digits of π are 0 and 7, so the page goes in column 7.

All 441 pages land on different squares and fill the grid exactly, which shows the rule is right.

**Reading the picture.** Treat each page as one tile: black if its body is all odd, white if all even, grey if mixed. The result is a frame three tiles thick around a 15 by 15 block of grey static pages.

The frame is black apart from 29 white tiles in its middle ring. Start at the white tile on the bottom side next to the lower-left corner, follow the ring clockwise, and read it as Morse code.

- One white tile is a dot. Three white tiles in a row are a dash.
- One black tile separates the dots and dashes inside a letter, three separate letters, and eight separate words.

![The 21 by 21 mosaic: a black frame with 29 white tiles in its middle ring, around a 15 by 15 block of grey static pages. The Morse reading starts at the white tile in the bottom row, third column, and runs clockwise.](assets/walkthrough-step-3-build-the-mosaic-2.png)

It spells **IN STATIC**. The answer is hidden in the 225 static pages in the middle.

## Step 4: Play the static as a film

The 225 static pages are a tiny film: 210 frames on a screen of 15 by 15 pixels, in which a small X stops at 15 places.

**How to build it.**

- The screen is the 15 by 15 block of static pages in the middle of the mosaic. Each page is one pixel.
- A page's body holds 210 digits: 14 rows of 15, read left to right and top to bottom.
- Frame 1 shows the first body digit of every page, frame 2 the second, and so on up to frame 210.
- Colour each pixel with the rule from Step 2: odd is black, even is white.

**What it shows.** Almost all of it is random flicker, like an untuned television. One thing is not random: an X three pixels wide and three tall, with black corners, a black centre and white in between.

- The X appears 15 times and holds still for 3 frames each time.
- The first stop is on frames 16 to 18 and the last on frames 193 to 195, evenly spaced.
- It never shows up anywhere else. Pure chance would scatter about 69 such X shapes through the film, so the designer removed every accidental one.

![Frame 16 of the film as a 15 by 15 black-and-white picture, with the X outlined at row 9, column 5.](assets/walkthrough-step-4-play-the-static-as-a-film.png)

Write down where the centre of the X sits at each stop, as a row and a column of the screen, in the order the stops happen.

## Step 5: Join the stops

Joining the 15 stops in order draws a small sign, and the sign is an instruction. Mark each X centre on a 15 by 15 grid, then connect stop 1 to stop 2, stop 2 to stop 3, and so on to stop 15.

![The 15 stops numbered and joined in order on the 15 by 15 screen. The upper part, in blue, is an arrow pointing north-east and a 3. The lower part, in orange, is an arrow pointing south-east and a 1.](assets/walkthrough-step-5-join-the-stops.png)

The line draws two arrows, each with a number beside it:

- an arrow pointing up and to the right (north-east), with a **3** beside it;
- an arrow pointing down and to the right (south-east), with a **1** beside it.

In the picture, the north-east arrow and its 3 are blue, and the south-east arrow and its 1 are orange. The tail of the 3 and the top of the 1 share one stroke.

Read as an instruction, it says: **go three steps north-east, and go one step south-east.**

## Step 6: Read the answer

Each stop gives one letter, so the 15 stops give the 15-letter answer. For every stop, do the same four things.

1. Open the static page that sits at the centre of the X.
2. On that page, find the starting cell: the same row and column as the stop's place on the screen. Count the header as row 1.
3. From the starting cell, move three cells up and to the right. That digit is the **tens**.
4. From the starting cell again, move one cell down and to the right. That digit is the **units**.

The two digits make a number from 1 to 26, which is a position in the alphabet: 01 is A, 02 is B, up to 26 for Z.

**A worked example.** At stop 1 the X is centred on screen row 9, column 5, and the page there is PDF page 442.

- Start at row 9, column 5 of that page.
- Three cells up and to the right is row 6, column 8, which holds a 1.
- One cell down and to the right of the start is row 10, column 6, which holds a 5.
- The number is 15, and the 15th letter is O.

![PDF page 442 with the starting cell at row 9, column 5 circled. A blue arrow runs three cells up-right to a 1, and an orange arrow one cell down-right to a 5.](assets/walkthrough-step-6-read-the-answer.png)

| Stop | Screen (row, column) | PDF page | Number | Letter |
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

Read down the last column: **OUR FUTURE BLOOMS**. Typed without spaces as OURFUTUREBLOOMS, the site accepts it.

## What turned out not to matter

Two things in and around the PDF look important and are not needed for the answer. They may be decoys, or material for a later stage of the game.

- **The exact letters of BLACK and WHITE.** Only "odd is black, even is white" is used. Which digit drew which letter makes no difference.
- **The 3-5-8 teaser.** The game's makers posted a logo with the numbers 3, 5 and 8 while players were stuck. It plays no part in this solve.

## Credit

The solve was a community effort on the game's Discord server, finished on 16 December 2026. The mosaic rule, the periodic-table reading of the jigsaw, the film and the final read-out were found there. Every step in this walkthrough was re-run from the PDF and gave the same result.
