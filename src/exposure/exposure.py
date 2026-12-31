"""Exposure category and Kz helpers for BNBC 2020 C&C.
Master plan §5.2.
"""
from typing import Optional, Tuple
from wind.core import kz_cc, EXPOSURE

# Floor heights (Case 1) already inside kz_cc
# Exposure definitions (terrain, upwind fetch) for documentation / future selection logic

EXPOSURE_DEFS = {
    "A": {
        "terrain": "Urban, suburban, wooded",
        "upwind_fetch": "≥ max(792 m, 20h); 457 m if h ≤ 9.1 m",
        "alpha": 7.0,
        "zg_m": 365.76,
        "floor_m": 9.14,
    },
    "B": {
        "terrain": "Open; water in cyclone-prone regions",
        "upwind_fetch": "Not A or C",
        "alpha": 9.5,
        "zg_m": 274.32,
        "floor_m": 4.57,
    },
    "C": {
        "terrain": "Flat unobstructed; water outside cyclone-prone regions",
        "upwind_fetch": "> max(1524 m, 20h)",
        "alpha": 11.5,
        "zg_m": 213.36,
        "floor_m": 4.57,
    },
}


def exposure_definition(exposure: str) -> dict:
    if exposure not in EXPOSURE_DEFS:
        raise ValueError(f"Unknown exposure {exposure}")
    return EXPOSURE_DEFS[exposure].copy()


def kz_at_heights(heights: list, exposure: str) -> dict:
    """Return {z: Kz} for a list of heights under given exposure."""
    return {z: kz_cc(z, exposure) for z in heights}


def worst_direction_exposure(
    exposures_by_sector: dict,
) -> str:
    """For C&C use the exposure giving the highest load from any direction
    (Sec 2.4.6.5). exposures_by_sector: e.g. {'N': 'A', 'NE': 'B', ...}
    Returns the exposure letter that produces the largest Kz at a reference height
    (caller still evaluates both 45° upwind sectors).
    """
    # Simple ranking: C > B > A (higher Kz for same z)
    order = {"C": 3, "B": 2, "A": 1}
    best = max(exposures_by_sector.values(), key=lambda e: order.get(e, 0))
    return best
