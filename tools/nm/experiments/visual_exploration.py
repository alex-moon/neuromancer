"""Generate the visual exploration PNGs for the second-solution search.

Run from repo root:
    python3 -m tools.nm.experiments.visual_exploration [--out DIR]

Requires numpy + matplotlib.  Outputs are regenerated into the gitignored
tmp/visuals/ directory by default (the reviewed set lives in Spaces at
s3://neuromancer/visuals/).
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from ..board import build_board
from ..jigsaw import build_jigsaw
from ..pages import REPO_ROOT, load_pages
from ..periodic import PeriodicTable
from ..static import build_static_screen
from ..video import build_film

OUT_DEFAULT = REPO_ROOT / "tmp" / "visuals"
HIDDEN = {str(d): ch for d, ch in enumerate("WBHLIATCEK")}
HINTS = ("GONEPHISHING", "NLMFISLAWAFT", "TPMISOLLMOTA")


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT_DEFAULT)
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    plt = _plt()
    pages = load_pages()
    table = PeriodicTable()
    board = build_board(pages)
    screen = build_static_screen(pages, board)
    jig = build_jigsaw(pages, table)

    # 1. Static screen centre digits and mapped letters.
    grid = np.array([[int(p.centre) for p in row] for row in screen.pages])
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(grid, cmap="gray_r", vmin=0, vmax=9)
    ax.set_title("Static screen centre digits (15x15)")
    ax.axis("off")
    fig.savefig(out / "static_centre_digits.png", dpi=120, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow(grid, cmap="Greys", alpha=0.15)
    for r in range(15):
        for c in range(15):
            ax.text(c, r, HIDDEN[str(grid[r, c])], ha="center", va="center",
                    fontsize=10, fontweight="bold")
    ax.set_title("Static screen centre digits -> hidden-shape letters")
    ax.axis("off")
    fig.savefig(out / "static_centre_letters.png", dpi=120, bbox_inches="tight")
    plt.close(fig)

    # 2. Jigsaw assembled centre tokens, letter-only grid, pair lines.
    row_order = []
    for y, row in enumerate(jig.rows):
        for i, page in enumerate(row):
            row_order.append((i + jig.offsets[y], y, page))
    token_grid = {(x, y): page.centre for x, y, page in row_order}

    def draw_jigsaw(ax, title, highlight=None, only_letters=False):
        ax.set_xlim(-0.5, 30.5)
        ax.set_ylim(5.5, -0.5)
        for (x, y), ch in token_grid.items():
            hit = highlight is not None and ch.isalpha() and ch in highlight
            is_letter = ch.isalpha()
            if only_letters and not is_letter:
                continue
            if not only_letters:
                ax.add_patch(plt.Rectangle(
                    (x - 0.5, y - 0.5), 1, 1,
                    facecolor="#ffcccc" if hit else ("#f8d7da" if is_letter else "#eef2ff"),
                    edgecolor="#999", lw=0.5))
            ax.text(x, y, ch,
                    ha="center", va="center",
                    fontweight="bold" if (is_letter or hit) else "normal",
                    fontsize=15 if only_letters else (11 if is_letter else 8),
                    color="red" if hit else ("crimson" if is_letter else "#333"))
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title)

    fig, ax = plt.subplots(figsize=(15, 5))
    draw_jigsaw(ax, "Jigsaw assembled centre tokens (red=letters A-X)")
    fig.savefig(out / "jigsaw_tokens.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(15, 5))
    draw_jigsaw(ax, "Jigsaw letter cells only", only_letters=True)
    fig.savefig(out / "jigsaw_letters_only.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(15, 5))
    ax.set_xlim(-0.5, 30.5)
    ax.set_ylim(5.5, -0.5)
    pair_coords = defaultdict(list)
    for (x, y), ch in token_grid.items():
        if ch.isalpha():
            pair_coords[ch].append((x, y))
            ax.text(x, y, ch, ha="center", va="center", fontsize=8, color="crimson")
    for coords in pair_coords.values():
        if len(coords) == 2:
            (x1, y1), (x2, y2) = coords
            ax.plot([x1, x2], [y1, y2], "-o", color="blue", lw=1, ms=2, alpha=0.7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Jigsaw same-letter pair connections")
    fig.savefig(out / "jigsaw_pair_lines.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    for idx, hint in enumerate(HINTS):
        fig, ax = plt.subplots(figsize=(15, 5))
        draw_jigsaw(ax, f"Jigsaw cells whose letter occurs in {hint}", highlight=set(hint))
        fig.savefig(out / f"hint_grid_{idx}.png", dpi=140, bbox_inches="tight")
        plt.close(fig)

    # 3. Expanded static screen (parity + digits) and full board parity.
    img_p = np.zeros((225, 225), dtype=int)
    img_g = np.zeros((225, 225), dtype=int)
    for sr in range(15):
        for sc in range(15):
            page = screen.page_at(sr + 1, sc + 1)
            for r in range(15):
                for c in range(15):
                    tok = page.grid[r][c]
                    if tok.isdigit():
                        img_p[sr * 15 + r, sc * 15 + c] = int(tok) % 2
                        img_g[sr * 15 + r, sc * 15 + c] = int(tok)
    fig, axes = plt.subplots(1, 2, figsize=(16, 8))
    axes[0].imshow(img_p, cmap="gray", aspect="equal")
    axes[0].set_title("Static screen: expanded parity")
    axes[0].axis("off")
    axes[1].imshow(img_g, cmap="gray_r", vmin=0, vmax=9, aspect="equal")
    axes[1].set_title("Static screen: expanded digits")
    axes[1].axis("off")
    fig.savefig(out / "static_expanded.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    full = np.zeros((315, 315), dtype=int)
    for br in range(1, 22):
        for bc in range(1, 22):
            page = board.page_at(br, bc)
            for r in range(15):
                for c in range(15):
                    tok = page.grid[r][c]
                    full[(br - 1) * 15 + r, (bc - 1) * 15 + c] = 1 if tok.isdigit() and int(tok) % 2 else 0
    fig, ax = plt.subplots(figsize=(12, 12))
    ax.imshow(full, cmap="gray", aspect="equal")
    ax.set_title("Full 21x21 board: expanded page parity")
    ax.axis("off")
    fig.savefig(out / "board_expanded_parity.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # 4. Film contact sheet.
    film = build_film(pages, board, screen=screen)
    cols, rows = 15, 14
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 1.15, rows * 1.15))
    for i in range(rows * cols):
        ax = axes[i // cols, i % cols]
        fr = i + 1
        if fr <= 210:
            g = np.array([[1 if v else 0 for v in row] for row in film.frame_pixels(fr)])
            ax.imshow(g, cmap="gray", interpolation="nearest")
            ax.set_title(str(fr), fontsize=6, pad=1)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Film frames 1-210", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.98])
    fig.savefig(out / "film_contact_sheet.png", dpi=150)
    plt.close(fig)

    # 5. Board centre digits.
    arr = np.zeros((21, 21), dtype=int)
    chars = [["" for _ in range(21)] for _ in range(21)]
    for r in range(1, 22):
        for c in range(1, 22):
            page = board.page_at(r, c)
            tok = page.centre
            arr[r - 1, c - 1] = int(tok) if tok.isdigit() else 5
            chars[r - 1][c - 1] = tok
    fig, ax = plt.subplots(figsize=(11, 11))
    ax.imshow(arr, cmap="gray_r", vmin=0, vmax=9)
    for r in range(21):
        for c in range(21):
            ax.text(c, r, chars[r][c], ha="center", va="center",
                    fontsize=7, color="red" if arr[r, c] >= 5 else "blue")
    ax.set_title("Board 21x21 page centre characters")
    ax.axis("off")
    fig.savefig(out / "board_centres.png", dpi=140, bbox_inches="tight")
    plt.close(fig)

    # 6. Page order (585 = 15x39) kind / centre / parity / header sum.
    pgs = [pages[i] for i in range(2, 587)]
    H, W = 15, 39
    kmap = {"letter_picture": 0, "black_square": 1, "border_odd": 2,
            "border_even": 3, "static": 4, "jigsaw": 5}
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    axes[0, 0].imshow(np.array([kmap[p.kind] for p in pgs]).reshape(H, W), cmap="tab10", vmin=0, vmax=9)
    axes[0, 0].set_title("Page order 15x39: kind")
    axes[0, 1].imshow(np.array([int(p.centre) if p.centre.isdigit() else 9 for p in pgs]).reshape(H, W),
                      cmap="gray_r", vmin=0, vmax=9)
    axes[0, 1].set_title("Page order: centre digit")
    odd = [sum(int(t) % 2 for row in p.body for t in row if t.isdigit()) for p in pgs]
    axes[1, 0].imshow(np.array(odd).reshape(H, W) / 210, cmap="gray")
    axes[1, 0].set_title("Page order: body odd fraction")
    axes[1, 1].imshow(np.array([sum(p.header) for p in pgs]).reshape(H, W), cmap="viridis")
    axes[1, 1].set_title("Page order: header sum")
    for ax in axes.flat:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "page_order_grids.png", dpi=120)
    plt.close(fig)

    # 7. Non-board 144 pages (12x12).
    nb = [pages[i] for i in sorted(pages)
          if pages[i].kind not in ("border_odd", "border_even", "static")]
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    km = {"jigsaw": 0, "letter_picture": 1, "black_square": 2}
    axes[0, 0].imshow(np.array([km[p.kind] for p in nb]).reshape(12, 12), cmap="tab10", vmin=0, vmax=9)
    axes[0, 0].set_title("144 non-board pages: kind")
    axes[0, 1].imshow(np.array([int(p.centre) if p.centre.isdigit() else 9 for p in nb]).reshape(12, 12),
                      cmap="gray_r", vmin=0, vmax=9)
    axes[0, 1].set_title("non-board: centre")
    odd = [sum(int(t) % 2 for row in p.body for t in row if t.isdigit()) for p in nb]
    axes[0, 2].imshow(np.array(odd).reshape(12, 12) / 210, cmap="gray")
    axes[0, 2].set_title("non-board: odd fraction")
    for ax, k in zip(axes[1], (0, 4, 14)):
        ax.imshow(np.array([p.header[k] for p in nb]).reshape(12, 12), cmap="gray_r", vmin=0, vmax=9)
        ax.set_title(f"non-board: header[{k}]")
    for ax in axes.flat:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "nonboard_12x12.png", dpi=120)
    plt.close(fig)

    # 8. Class average digit/parity overlays.
    classes = defaultdict(list)
    for p in pages.values():
        classes[p.kind].append(p)
        if p.kind == "jigsaw":
            classes["jigsaw_lettered" if p.centre_letter else "jigsaw_letterless"].append(p)
        if p.kind in ("border_odd", "border_even"):
            classes["border_all"].append(p)
    classes["all_grid_pages"] = list(pages.values())

    fig, axes = plt.subplots(3, 4, figsize=(18, 13))
    for ax, (name, plist) in zip(axes.flat, classes.items()):
        total = np.zeros((15, 15))
        cnt = np.zeros((15, 15))
        for p in plist:
            for r in range(15):
                for c in range(15):
                    t = p.grid[r][c]
                    if t.isdigit():
                        total[r, c] += int(t)
                        cnt[r, c] += 1
        avg = np.divide(total, cnt, out=np.zeros_like(total), where=cnt > 0)
        im = ax.imshow(avg, cmap="viridis", vmin=0, vmax=9)
        ax.set_title(f"{name} n={len(plist)} avg digit")
        ax.axis("off")
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(out / "class_averages.png", dpi=120)
    plt.close(fig)

    print(f"Wrote visual exploration PNGs to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
