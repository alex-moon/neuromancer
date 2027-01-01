"""The wide 32-column periodic table used by the jigsaw clue."""

from __future__ import annotations

from dataclasses import dataclass

PERIODS = 7
COLUMNS = 32

SYMBOLS = (
    "H", "He",
    "Li", "Be", "B", "C", "N", "O", "F", "Ne",
    "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar",
    "K", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn",
    "Ga", "Ge", "As", "Se", "Br", "Kr",
    "Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd",
    "In", "Sn", "Sb", "Te", "I", "Xe",
    "Cs", "Ba", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
    "Ho", "Er", "Tm", "Yb", "Lu", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt",
    "Au", "Hg", "Tl", "Pb", "Bi", "Po", "At", "Rn",
    "Fr", "Ra", "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf",
    "Es", "Fm", "Md", "No", "Lr", "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds",
    "Rg", "Cn", "Nh", "Fl", "Mc", "Lv", "Ts", "Og",
)
assert len(SYMBOLS) == 118


@dataclass(frozen=True)
class Element:
    atomic_number: int
    symbol: str
    period: int
    column: int

    @property
    def cell(self) -> tuple[int, int]:
        return (self.period, self.column)


def _wide_coordinate(atomic_number: int) -> tuple[int, int]:
    """Return (period, 32-column position) for an atomic number.

    Layout: s-block cols 1-2; group 3 col 3; f-block cols 4-17 (periods 6-7);
    d-block (groups 4-12) cols 18-26; p-block cols 27-32.
    """
    z = atomic_number
    if z == 1:
        return (1, 1)
    if z == 2:
        return (1, 32)
    if 3 <= z <= 10:
        return (2, z - 2) if z <= 4 else (2, 27 + (z - 5))
    if 11 <= z <= 18:
        return (3, z - 10) if z <= 12 else (3, 27 + (z - 13))
    if 19 <= z <= 36:
        if z <= 20:
            return (4, z - 18)
        if z == 21:
            return (4, 3)
        if z <= 30:
            return (4, 18 + (z - 22))
        return (4, 27 + (z - 31))
    if 37 <= z <= 54:
        if z <= 38:
            return (5, z - 36)
        if z == 39:
            return (5, 3)
        if z <= 48:
            return (5, 18 + (z - 40))
        return (5, 27 + (z - 49))
    if 55 <= z <= 86:
        if z <= 56:
            return (6, z - 54)
        if z == 57:
            return (6, 3)
        if z <= 71:
            return (6, 4 + (z - 58))
        if z <= 80:
            return (6, 18 + (z - 72))
        return (6, 27 + (z - 81))
    if 87 <= z <= 118:
        if z <= 88:
            return (7, z - 86)
        if z == 89:
            return (7, 3)
        if z <= 103:
            return (7, 4 + (z - 90))
        if z <= 112:
            return (7, 18 + (z - 104))
        return (7, 27 + (z - 113))
    raise ValueError(f"atomic number out of range: {z}")


class PeriodicTable:
    """The 7x32 wide periodic table, indexed by cell, symbol, or atomic number."""

    def __init__(self) -> None:
        self.elements: tuple[Element, ...] = tuple(
            Element(z, symbol, *_wide_coordinate(z))
            for z, symbol in enumerate(SYMBOLS, start=1)
        )
        self.by_atomic: dict[int, Element] = {e.atomic_number: e for e in self.elements}
        self.by_symbol: dict[str, Element] = {e.symbol: e for e in self.elements}
        self.by_cell: dict[tuple[int, int], Element] = {e.cell: e for e in self.elements}
        if len(self.by_cell) != 118:
            raise AssertionError("periodic table coordinates are not unique")

    def element_at(self, period: int, column: int) -> Element | None:
        return self.by_cell.get((period, column))

    def element_at_jigsaw(self, x: int, y: int) -> Element | None:
        """Map a normalized jigsaw cell (x, y) to the periodic table cell."""
        return self.element_at(y + 1, x + 2)

    def empty_top_cells(self) -> tuple[tuple[int, int], ...]:
        """Empty cells in periods 1-5 (where the jigsaw tiles sit)."""
        return tuple(
            (period, column)
            for period in range(1, 6)
            for column in range(1, COLUMNS + 1)
            if (period, column) not in self.by_cell
        )


if __name__ == "__main__":
    table = PeriodicTable()
    print(f"{len(table.elements)} elements; {len(table.empty_top_cells())} empty top cells")
    for z in (1, 2, 21, 39, 57, 58, 71, 72, 89, 90, 103, 104, 118):
        e = table.by_atomic[z]
        print(f"  {z:3d} {e.symbol:2s} period {e.period} col {e.column}")
