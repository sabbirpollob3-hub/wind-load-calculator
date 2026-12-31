"""Debris region and impact-protection rules (BNBC 2020).
Master plan §5.4.
"""
from typing import Optional

# Cyclone-prone areas listed in the master plan
CYCLONE_PRONE_AREAS = {
    "Sundarbans",
    "southern Barisal",
    "Patuakhali",
    "Hatia",
    "Bhola",
    "eastern Chittagong",
    "Cox's Bazar",
}


def is_debris_region(
    cyclone_prone: bool,
    V_ms: float,
    distance_to_coast_km: Optional[float] = None,
    coastal_V_kmh_threshold: float = 180.0,
    inland_V_kmh_threshold: float = 200.0,
) -> bool:
    """Debris region: inside a cyclone-prone region, and
    (within 1.6 km of coastal mean high water with V ≥ 180 km/h)
    or V ≥ 200 km/h.
    """
    if not cyclone_prone:
        return False
    V_kmh = V_ms * 3.6
    if V_kmh >= inland_V_kmh_threshold:
        return True
    if distance_to_coast_km is not None and distance_to_coast_km <= 1.6 and V_kmh >= coastal_V_kmh_threshold:
        return True
    return False


def glazing_requires_impact_protection(
    debris_region: bool,
    occupancy_category: str,
    height_above_ground_m: float,
    height_above_aggregate_roof_m: float = 0.0,
    distance_to_aggregate_roof_m: float = 999.0,
) -> bool:
    """Glazing in debris region must be impact resistant or protected,
    with exceptions for Category I and for elevated glazing on taller buildings.
    """
    if not debris_region:
        return False
    cat = occupancy_category.upper()
    if cat == "I":
        return False
    # Category II–IV: exception when glazing > 18.3 m above ground
    # and > 9.2 m above aggregate roofs within 458 m
    if (
        height_above_ground_m > 18.3
        and height_above_aggregate_roof_m > 9.2
        and distance_to_aggregate_roof_m <= 458.0
    ):
        return False
    return True


def unprotected_glazing_as_opening(debris_region: bool, impact_protected: bool) -> bool:
    """Unprotected glazing in a debris region is treated as an opening."""
    return debris_region and not impact_protected
