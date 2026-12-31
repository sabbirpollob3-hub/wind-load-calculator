"""BNBC 2020 Part 6 Ch. 2: facade C&C core. Units: m, m/s, kN/m2, mm where named.
GCp values are INPUTS taken from a reviewed figure dataset.
Status: CALCULATED – ENGINEERING REVIEW REQUIRED
"""
from math import isfinite, log10, sqrt
from typing import List, Tuple, Optional, Dict

EXPOSURE = {"A": (7.0, 365.76), "B": (9.5, 274.32), "C": (11.5, 213.36)}  # alpha, zg
GCPI = {"enclosed": 0.18, "partially_enclosed": 0.55}
P_MIN = 0.5  # minimum net C&C pressure, Sec 2.4.1


def kz_cc(z: float, exposure: str) -> float:
    """Table 6.2.11, Case 1 (all C&C)."""
    if exposure not in EXPOSURE:
        raise ValueError(f"exposure must be one of {list(EXPOSURE)}")
    alpha, zg = EXPOSURE[exposure]
    if not 0 <= z <= zg:
        raise ValueError("z outside 0..zg")
    floor = 9.14 if exposure == "A" else 4.57
    return 2.01 * (max(z, floor) / zg) ** (2 / alpha)


def velocity_pressure(V: float, kz: float, I: float, kzt: float, kd: float = 0.85) -> float:
    """Eq. 6.2.17. kzt has no default: it must come from the Sec 2.4.7 assessment."""
    if not all(isfinite(x) and x > 0 for x in (V, kz, I, kzt, kd)):
        raise ValueError("inputs must be positive numbers")
    return 0.000613 * kz * kzt * kd * V**2 * I


def ri_factor(vi_m3: float, aog_m2: float) -> float:
    """Eq. 6.2.18. Only for partially enclosed, single unpartitioned volume."""
    if aog_m2 <= 0:
        raise ValueError("aog_m2 must be positive")
    return min(1.0, 0.5 * (1 + 1 / sqrt(1 + vi_m3 / (6951 * aog_m2))))


def gcp_interp(area: float, points: List[Tuple[float, float]]) -> float:
    """points = [(area, GCp), ...] by rising area; flat ends, linear in log10(A)."""
    if area <= 0:
        raise ValueError("area must be positive")
    if not points:
        raise ValueError("points must not be empty")
    if area <= points[0][0]:
        return points[0][1]
    for (a1, g1), (a2, g2) in zip(points, points[1:]):
        if area <= a2:
            return g1 + (g2 - g1) * log10(area / a1) / log10(a2 / a1)
    return points[-1][1]


def wall_cc_pressure(
    h: float,
    qz: float,
    qh: float,
    gcp_pos: float,
    gcp_neg: float,
    enclosure: str,
    q_opening: Optional[float] = None,
    ri: float = 1.0,
    use_2_4_11_5: bool = False,
    width: Optional[float] = None,
) -> Tuple[float, float]:
    """(inward, outward) net wall pressure; + acts toward the outer face."""
    if gcp_pos < 0 or gcp_neg > 0:
        raise ValueError("check GCp signs")
    if enclosure not in GCPI:
        raise ValueError(f"enclosure must be one of {list(GCPI)}")
    partial = enclosure == "partially_enclosed"
    gcpi = GCPI[enclosure] * (ri if partial else 1.0)
    if use_2_4_11_5 and not (18.3 < h < 27.4 and width is not None and h / width <= 1):
        raise ValueError("Sec 2.4.11.5 not eligible")
    if h <= 18.3 or use_2_4_11_5:  # Eq. 6.2.24
        q_pos, qi_out = qh, qh
    else:  # Eq. 6.2.25
        q_pos = qz
        qi_out = q_opening if partial and q_opening is not None else qh
    inward = q_pos * gcp_pos + qh * gcpi
    outward = qh * gcp_neg - qi_out * gcpi
    return max(inward, P_MIN), min(outward, -P_MIN)


def parapet_net(qp: float, wall_pos: float, wall_neg: float, roof_neg: float) -> Tuple[float, float]:
    """Net pressure across a solid parapet, load cases A and B; + acts from front to back."""
    if wall_pos < 0 or wall_neg > 0 or roof_neg > 0:
        raise ValueError("check GCp signs")
    case_a = qp * (wall_pos - roof_neg)
    case_b = qp * (wall_neg - wall_pos)
    return max(case_a, P_MIN), min(case_b, -P_MIN)


def classify(
    walls: List[Tuple[float, float]],
    roof_open: float = 0.0,
    roof_gross: float = 0.0,
) -> str:
    """walls: [(opening_area, gross_area), ...]."""
    if not walls:
        raise ValueError("walls must not be empty")
    if all(ao >= 0.8 * ag for ao, ag in walls):
        return "open"
    tot_o = sum(a for a, _ in walls) + roof_open
    tot_g = sum(g for _, g in walls) + roof_gross
    for ao, ag in walls:  # each wall as windward
        aoi, agi = tot_o - ao, tot_g - ag
        if ao > 1.10 * aoi and ao > min(0.37, 0.01 * ag) and (agi == 0 or aoi / agi <= 0.20):
            return "partially_enclosed"
    return "enclosed"


def mullion_limits_mm(span_mm: float, brittle: bool = True) -> Dict[str, float]:
    """BNBC Table 6.1.2 (check at 0.7 x C&C wind) and AAMA TIR-A11 (check at full
    design wind). Both checks must pass; do not apply 0.7 to the AAMA check."""
    if span_mm <= 0:
        raise ValueError("span_mm must be positive")
    bnbc = span_mm / (240 if brittle else 120)
    aama = span_mm / 175 if span_mm <= 4115 else span_mm / 240 + 6.35
    return {"bnbc_at_0.7W": bnbc, "aama_at_1.0W": aama}


# Importance factor table (Sec 5.1 master plan)
IMPORTANCE = {
    # (category, cyclone_prone_V_gt_44): I
    ("I", False): 0.87,
    ("I", True): 0.77,
    ("II", False): 1.00,
    ("II", True): 1.00,
    ("III", False): 1.15,
    ("III", True): 1.15,
    ("IV", False): 1.15,
    ("IV", True): 1.15,
}


def importance_factor(category: str, cyclone_prone: bool, V: float) -> float:
    """Return I from occupancy category and cyclone-prone status.
    For Category I, cyclone-prone uses the V>44 branch when applicable.
    """
    cat = category.upper()
    if cat not in ("I", "II", "III", "IV"):
        raise ValueError("category must be I, II, III or IV")
    # For non-I categories the table is the same regardless of cyclone flag
    if cat == "I":
        # master plan: non-cyclone, or cyclone-prone with V 38–44 → 0.87
        # cyclone-prone with V > 44 → 0.77
        key = (cat, cyclone_prone and V > 44)
    else:
        key = (cat, cyclone_prone)  # values identical, but keep consistent
    return IMPORTANCE[key]
