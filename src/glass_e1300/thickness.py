"""Nominal → minimum thickness map (ASTM C1036 / E1300 Table 4).

Values are the minimum thicknesses used for NFL charts and load-share
calculations. Glass may be manufactured thicker; using the minimum makes
the charts conservative.

Source: ASTM E1300 Table 4 / ASTM C1036 (publicly summarised values).
Confirm against controlled copies before production use.
"""
from typing import Dict, Tuple, Optional

# Nominal designation (mm) → minimum thickness (mm)
# Common architectural range; extend as needed from licensed Table 4.
NOMINAL_TO_MINIMUM_MM: Dict[float, float] = {
    2.0: 1.80,   # picture
    2.5: 2.16,   # 3/32
    2.7: 2.59,   # lami designation
    3.0: 2.92,   # 1/8
    4.0: 3.78,   # 5/32
    5.0: 4.57,   # 3/16
    6.0: 5.56,   # 1/4
    8.0: 7.42,   # 5/16
    10.0: 9.02,  # 3/8
    12.0: 11.91, # 1/2  (typical; confirm exact Table 4 value)
    16.0: 15.09, # 5/8
    19.0: 18.26, # 3/4
}

# Traditional inch designations often used in practice
INCH_TO_NOMINAL_MM = {
    "1/8": 3.0,
    "5/32": 4.0,
    "3/16": 5.0,
    "1/4": 6.0,
    "5/16": 8.0,
    "3/8": 10.0,
    "1/2": 12.0,
    "5/8": 16.0,
    "3/4": 19.0,
}


def nominal_to_minimum_mm(nominal_mm: float) -> float:
    """Return the minimum thickness (mm) corresponding to a nominal designation.

    Raises ValueError if the nominal is not in the supported map.
    """
    # Exact match first
    if nominal_mm in NOMINAL_TO_MINIMUM_MM:
        return NOMINAL_TO_MINIMUM_MM[nominal_mm]
    # Allow small floating-point tolerance
    for nom, tmin in NOMINAL_TO_MINIMUM_MM.items():
        if abs(nom - nominal_mm) < 0.05:
            return tmin
    raise ValueError(
        f"Nominal thickness {nominal_mm} mm not in supported map. "
        f"Supported: {sorted(NOMINAL_TO_MINIMUM_MM.keys())}. "
        "Confirm against licensed E1300 Table 4 / C1036."
    )


def laminated_thickness_designation(
    ply_nominals_mm: list,
    interlayer_mm: float = 0.76,
) -> float:
    """Compute the thickness designation for laminated glass (E1300 3.2.4.1).

    Sum minimum thicknesses of plies + interlayer (capped at 1.52 mm),
    then select the closest Table 4 nominal whose minimum is ≤ that sum.

    Exceptions (two 6 mm + 0.76 mm → 12 mm, etc.) are handled by the
    caller or by explicit override when the licensed text requires them.
    """
    if not ply_nominals_mm:
        raise ValueError("At least one ply required")
    t_sum = sum(nominal_to_minimum_mm(p) for p in ply_nominals_mm)
    inter = min(interlayer_mm, 1.52)
    t_sum += inter
    # Find largest Table 4 minimum ≤ t_sum, return its nominal
    candidates = [
        (nom, tmin) for nom, tmin in NOMINAL_TO_MINIMUM_MM.items() if tmin <= t_sum
    ]
    if not candidates:
        raise ValueError(f"Computed thickness {t_sum:.2f} mm below smallest Table 4 entry")
    # Closest minimum that is ≤ t_sum → corresponding nominal
    best = max(candidates, key=lambda x: x[1])
    return best[0]


# Convenience alias used by analysis
LAMINATED_DESIGNATION = laminated_thickness_designation
