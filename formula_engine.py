"""
AtomicLithosphere — Mineral formula parser & chemistry engine (Phase 2 core)

Parses chemical formulas (including subscripts, parentheses, hydration, solid solutions)
and computes molar mass, elemental wt%, and oxide wt%.

Usage:
    from formula_engine import parse_formula, molar_mass, elemental_wt_pct, oxide_wt_pct
    comp = parse_formula("CaMg(CO₃)₂")
    print(molar_mass(comp))
    print(elemental_wt_pct(comp))
"""
import re
from collections import defaultdict

# ── Atomic weights (IUPAC 2021) ──────────────────────────────

ATOMIC_WEIGHTS: dict[str, float] = {
    "H": 1.008, "He": 4.003, "Li": 6.941, "Be": 9.012, "B": 10.81,
    "C": 12.011, "N": 14.007, "O": 15.999, "F": 18.998, "Ne": 20.180,
    "Na": 22.990, "Mg": 24.305, "Al": 26.982, "Si": 28.086, "P": 30.974,
    "S": 32.06, "Cl": 35.45, "Ar": 39.948, "K": 39.098, "Ca": 40.078,
    "Sc": 44.956, "Ti": 47.867, "V": 50.942, "Cr": 51.996, "Mn": 54.938,
    "Fe": 55.845, "Co": 58.933, "Ni": 58.693, "Cu": 63.546, "Zn": 65.38,
    "Ga": 69.723, "Ge": 72.63, "As": 74.922, "Se": 78.971, "Br": 79.904,
    "Rb": 85.468, "Sr": 87.62, "Y": 88.906, "Zr": 91.224, "Nb": 92.906,
    "Mo": 95.95, "Ru": 101.07, "Rh": 102.91, "Pd": 106.42, "Ag": 107.87,
    "Cd": 112.41, "In": 114.82, "Sn": 118.71, "Sb": 121.76, "Te": 127.60,
    "I": 126.90, "Xe": 131.29, "Cs": 132.91, "Ba": 137.33, "La": 138.91,
    "Ce": 140.12, "Pr": 140.91, "Nd": 144.24, "Sm": 150.36, "Eu": 151.96,
    "Gd": 157.25, "Tb": 158.93, "Dy": 162.50, "Ho": 164.93, "Er": 167.26,
    "Tm": 168.93, "Yb": 173.05, "Lu": 174.97, "Hf": 178.49, "Ta": 180.95,
    "W": 183.84, "Re": 186.21, "Os": 190.23, "Ir": 192.22, "Pt": 195.08,
    "Au": 196.97, "Hg": 200.59, "Tl": 204.38, "Pb": 207.2, "Bi": 208.98,
    "Th": 232.04, "U": 238.03,
}

# Unicode subscript map
_SUB_MAP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

# Common oxide formulas for ceramic / geochemistry reporting
OXIDE_FORMULAS: dict[str, dict[str, float]] = {
    "SiO2":  {"Si": 1, "O": 2},
    "Al2O3": {"Al": 2, "O": 3},
    "Fe2O3": {"Fe": 2, "O": 3},
    "FeO":   {"Fe": 1, "O": 1},
    "MgO":   {"Mg": 1, "O": 1},
    "CaO":   {"Ca": 1, "O": 1},
    "CO2":   {"C": 1, "O": 2},
    "N2O5":  {"N": 2, "O": 5},
    "Na2O":  {"Na": 2, "O": 1},
    "K2O":   {"K": 2, "O": 1},
    "TiO2":  {"Ti": 1, "O": 2},
    "P2O5":  {"P": 2, "O": 5},
    "MnO":   {"Mn": 1, "O": 1},
    "BaO":   {"Ba": 1, "O": 1},
    "SrO":   {"Sr": 1, "O": 1},
    "ZnO":   {"Zn": 1, "O": 1},
    "Li2O":  {"Li": 2, "O": 1},
    "B2O3":  {"B": 2, "O": 3},
    "Cr2O3": {"Cr": 2, "O": 3},
    "NiO":   {"Ni": 1, "O": 1},
    "CuO":   {"Cu": 1, "O": 1},
    "CoO":   {"Co": 1, "O": 1},
    "ZrO2":  {"Zr": 1, "O": 2},
    "SO3":   {"S": 1, "O": 3},
    "Cl":    {"Cl": 1},
    "F":     {"F": 1},
    "H2O":   {"H": 2, "O": 1},
}

# Map each cation to its preferred reporting oxide
_CATION_OXIDE: dict[str, str] = {}
for ox, comp in OXIDE_FORMULAS.items():
    for el in comp:
        if el != "O":
            if el not in _CATION_OXIDE:
                _CATION_OXIDE[el] = ox


def _normalize(formula: str) -> str:
    """Convert Unicode subscripts to ASCII digits, strip whitespace."""
    s = formula.translate(_SUB_MAP)
    # Treat ASCII dot hydration notation (CaSO4.2H2O) like a middle dot.
    s = re.sub(r"\.(?=\d*[A-Z(])", "·", s)
    # Strip middot hydration separators: CaSO4·2H2O → CaSO4(H2O)2
    if "·" in s or "•" in s:
        parts = re.split(r"[·•]", s)
        base = parts[0]
        for part in parts[1:]:
            m = re.match(r"(\d+)?(.+)", part.strip())
            if m:
                n = m.group(1) or "1"
                grp = m.group(2)
                base += f"({grp}){n}"
        s = base
    return s.strip()


def _tokenize(formula: str) -> list[tuple[str, str]]:
    """Tokenize a normalized formula string into (type, value) pairs."""
    tokens = []
    i = 0
    while i < len(formula):
        ch = formula[i]
        if ch == "(":
            tokens.append(("OPEN", "("))
            i += 1
        elif ch == ")":
            tokens.append(("CLOSE", ")"))
            i += 1
        elif ch.isupper():
            # Element symbol: uppercase + optional lowercase(s)
            j = i + 1
            while j < len(formula) and formula[j].islower():
                j += 1
            tokens.append(("ELEM", formula[i:j]))
            i = j
        elif ch.isdigit() or ch == ".":
            j = i
            while j < len(formula) and (formula[j].isdigit() or formula[j] == "."):
                j += 1
            tokens.append(("NUM", formula[i:j]))
            i = j
        elif ch == ",":
            # Solid solution separator — treat as alternative (skip for now, average later)
            tokens.append(("COMMA", ","))
            i += 1
        else:
            i += 1  # skip unexpected chars
    return tokens


def parse_formula(formula: str) -> dict[str, float]:
    """
    Parse a mineral formula into {element: count} dict.
    Handles parentheses, subscripts, hydration (·), Unicode subscripts.
    For solid solutions like (Mg,Fe)₂SiO₄, splits equally among alternatives.
    """
    norm = _normalize(formula)
    # Strip charge annotations like ³⁺
    norm = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+", "", norm)
    tokens = _tokenize(norm)

    # Recursive descent
    stack: list[dict[str, float]] = [defaultdict(float)]
    alt_group: list[str] | None = None  # active solid-solution group

    i = 0
    while i < len(tokens):
        kind, val = tokens[i]

        if kind == "OPEN":
            stack.append(defaultdict(float))
            alt_group = None
            i += 1

        elif kind == "CLOSE":
            group = stack.pop()
            # Check for a following number
            mult = 1.0
            if i + 1 < len(tokens) and tokens[i + 1][0] == "NUM":
                mult = float(tokens[i + 1][1])
                i += 1
            for el, cnt in group.items():
                stack[-1][el] += cnt * mult
            alt_group = None
            i += 1

        elif kind == "ELEM":
            elem = val
            if elem not in ATOMIC_WEIGHTS:
                i += 1
                continue
            count = 1.0
            if i + 1 < len(tokens) and tokens[i + 1][0] == "NUM":
                count = float(tokens[i + 1][1])
                i += 1

            # If we're inside a comma group, track alternatives
            if alt_group is not None:
                alt_group.append(elem)
                # Don't add yet — will resolve at close or next non-comma token
            else:
                stack[-1][elem] += count
            i += 1

        elif kind == "COMMA":
            # Start or continue solid-solution alternatives
            if alt_group is None:
                # Backtrack: last element added should become part of alt group
                alt_group = []
                # Find the last element we added and move it to alt_group
                last_tokens = [(k, v) for k, v in tokens[:i] if k == "ELEM"]
                if last_tokens:
                    last_elem = last_tokens[-1][1]
                    if last_elem in stack[-1] and stack[-1][last_elem] > 0:
                        stack[-1][last_elem] -= 1.0
                        if stack[-1][last_elem] <= 0:
                            del stack[-1][last_elem]
                    alt_group.append(last_elem)
            i += 1

        elif kind == "NUM":
            # Stray number (shouldn't happen normally)
            i += 1
        else:
            i += 1

        # Resolve alt_group when we hit a non-ELEM/COMMA token or end
        if alt_group and (i >= len(tokens) or tokens[i][0] not in ("ELEM", "COMMA")):
            if alt_group:
                # Check for a following subscript
                share = 1.0
                if i < len(tokens) and tokens[i][0] == "NUM":
                    share = float(tokens[i][1])
                    i += 1
                fraction = share / len(alt_group)
                for el in alt_group:
                    if el in ATOMIC_WEIGHTS:
                        stack[-1][el] += fraction
                alt_group = None

    result = dict(stack[0])
    # Remove zero/negative entries
    return {k: v for k, v in result.items() if v > 0}


def molar_mass(composition: dict[str, float]) -> float:
    """Calculate molar mass from element counts."""
    return sum(ATOMIC_WEIGHTS.get(el, 0) * cnt for el, cnt in composition.items())


def elemental_wt_pct(composition: dict[str, float]) -> dict[str, float]:
    """Return weight percent by element."""
    mm = molar_mass(composition)
    if mm <= 0:
        return {}
    return {
        el: round(ATOMIC_WEIGHTS.get(el, 0) * cnt / mm * 100, 3)
        for el, cnt in composition.items()
    }


def oxide_wt_pct(composition: dict[str, float]) -> dict[str, float]:
    """
    Convert elemental composition to oxide weight percent.
    Uses standard geochemical oxide assignments and normalizes the reporting
    result to 100%. This is an ideal-formula reporting model, not a measured
    oxidation-state analysis.
    """
    mm = molar_mass(composition)
    if mm <= 0:
        return {}

    result: dict[str, float] = {}

    for el, cnt in composition.items():
        if el == "O":
            continue
        oxide_name = _CATION_OXIDE.get(el)
        if not oxide_name:
            continue
        oxide_comp = OXIDE_FORMULAS[oxide_name]
        cation_per_oxide = oxide_comp.get(el, 1)
        moles_oxide = cnt / cation_per_oxide

        oxide_mass = sum(
            ATOMIC_WEIGHTS.get(e, 0) * n for e, n in oxide_comp.items()
        )
        result[oxide_name] = round(moles_oxide * oxide_mass / mm * 100, 3)

    total = sum(result.values())
    if total <= 0:
        return {}
    result = {name: round(value / total * 100, 3) for name, value in result.items()}

    return result


# ── CLI demo ─────────────────────────────────────────────────

if __name__ == "__main__":
    test_formulas = [
        "SiO₂",
        "CaCO₃",
        "CaMg(CO₃)₂",
        "(Mg,Fe)₂SiO₄",
        "KAlSi₃O₈",
        "Fe₃O₄",
        "CaSO₄·2H₂O",
        "Ca₅(PO₄)₃(F,Cl,OH)",
        "Al₂Si₂O₅(OH)₄",
        "NaCl",
        "FeS₂",
    ]

    for f in test_formulas:
        comp = parse_formula(f)
        mm = molar_mass(comp)
        ewt = elemental_wt_pct(comp)
        print(f"\n{'─'*50}")
        print(f"  Formula:  {f}")
        print(f"  Parsed:   {dict(comp)}")
        print(f"  Molar M:  {mm:.3f} g/mol")
        print(f"  Elem wt%: {ewt}")
        owt = oxide_wt_pct(comp)
        if owt:
            print(f"  Oxide wt%: {owt}")
