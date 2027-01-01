"""Compare the current second-solution candidate phrases through the trace harness.

Run from repo root:
    python3 -m tools.nm.experiments.second_solution
"""

from __future__ import annotations

from ..jigsaw import build_jigsaw
from ..pages import load_pages
from ..periodic import COLUMNS, PERIODS, PeriodicTable
from ..traces import page_trace, scan_paths, trace_phrase, trace_phrase_pairs

CANDIDATES = (
    "GONEPHISHING",
    "NLMFISLAWAFT",
    "TPMISOLLMOTA",
)


def main() -> int:
    table = PeriodicTable()
    jigsaw = build_jigsaw(load_pages(), table)

    for phrase in CANDIDATES:
        trace = trace_phrase(phrase, jigsaw=jigsaw, table=table)
        print(f"=== {phrase} (len {len(trace.phrase)}) ===")
        print("symbols:", " ".join(trace.symbols))
        print("joined: ", trace.symbol_string(""))
        print("Z:      ", list(trace.atomic_numbers))
        print("cells:  ", list(trace.cells))
        print("moves:  ", list(trace.moves))
        pages = page_trace(phrase, jigsaw=jigsaw, table=table)
        print("pages:  ", " ".join(f"{e.start_page.page}/{e.end_page.page}" for e in pages))

        pair_traces = trace_phrase_pairs(phrase, jigsaw=jigsaw, table=table)
        hit_counts = [len(pt.hits) for pt in pair_traces]
        print("pair hit counts (first->second or second->first /8):", hit_counts)
        for pt in pair_traces:
            hits = ", ".join(f"{p.label}->{p.symbol}" for p in pt.hits) or "none"
            print(f"  {pt.first_letter}{pt.second_letter}: {len(pt.hits)}/8  {hits}")

        paths = scan_paths(phrase, jigsaw=jigsaw, table=table)
        in_bounds = [p for p in paths if p.all_in_bounds]
        on_elements = [p for p in paths if p.all_on_elements]
        print(
            f"path scan over {PERIODS}x{COLUMNS}={len(paths)} starts: "
            f"{len(in_bounds)} all-in-bounds, {len(on_elements)} all-on-elements"
        )
        for path in on_elements[:10]:
            print("  all-elements start", path.start, "->",
                  " ".join(s or "·" for s in path.symbols))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
