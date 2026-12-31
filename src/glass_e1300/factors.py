"""Glass Type Factors (GTF) and Load Share Factors (LS/LSF).

Values taken from publicly consistent tables in ASTM E1300 (recent editions).
Confirm against licensed E1300-24 before production use.
"""
from typing import Dict, Tuple, Literal

GlassType = Literal["AN", "HS", "FT"]
Duration = Literal["short", "long"]

# Table 1 – Single lite monolithic or laminated
# Short = 3 s, Long ≈ 30 days
GTF_SINGLE: Dict[Tuple[GlassType, Duration], float] = {
    ("AN", "short"): 1.0,
    ("AN", "long"): 0.43,
    ("HS", "short"): 2.0,
    ("HS", "long"): 1.3,
    ("FT", "short"): 4.0,
    ("FT", "long"): 3.0,
}

# Table 2 – Double-glazed IG, short duration
# Key: (lite1_type, lite2_type) → (GTF1, GTF2)
GTF_IG_DOUBLE_SHORT: Dict[Tuple[GlassType, GlassType], Tuple[float, float]] = {
    ("AN", "AN"): (0.9, 0.9),
    ("AN", "HS"): (1.0, 1.9),
    ("AN", "FT"): (1.0, 3.8),
    ("HS", "AN"): (1.9, 1.0),
    ("HS", "HS"): (1.8, 1.8),
    ("HS", "FT"): (1.9, 3.8),
    ("FT", "AN"): (3.8, 1.0),
    ("FT", "HS"): (3.8, 1.9),
    ("FT", "FT"): (3.6, 3.6),
}

# Table 3 – Double-glazed IG, long duration (publicly summarised)
GTF_IG_DOUBLE_LONG: Dict[Tuple[GlassType, GlassType], Tuple[float, float]] = {
    ("AN", "AN"): (0.39, 0.39),
    ("AN", "HS"): (0.43, 1.25),
    ("AN", "FT"): (0.43, 2.85),
    ("HS", "AN"): (1.25, 0.43),
    ("HS", "HS"): (1.25, 1.25),
    ("HS", "FT"): (1.25, 2.85),
    ("FT", "AN"): (2.85, 0.43),
    ("FT", "HS"): (2.85, 1.25),
    ("FT", "FT"): (2.85, 2.85),
}

# Table 7 – Triple-glazed IG GTF (per lite type, independent of position in simple form)
GTF_IG_TRIPLE: Dict[Tuple[GlassType, Duration], float] = {
    ("AN", "short"): 0.81,
    ("AN", "long"): 0.34,
    ("HS", "short"): 1.62,
    ("HS", "long"): 1.03,
    ("FT", "short"): 3.24,
    ("FT", "long"): 2.58,
}


def gtf_single(glass_type: GlassType, duration: Duration) -> float:
    """Glass Type Factor for a single monolithic or laminated lite (Table 1)."""
    key = (glass_type.upper(), duration.lower())  # type: ignore
    if key not in GTF_SINGLE:
        raise ValueError(f"Unknown glass type / duration: {glass_type}, {duration}")
    return GTF_SINGLE[key]  # type: ignore


def gtf_ig_double(
    type1: GlassType,
    type2: GlassType,
    duration: Duration,
) -> Tuple[float, float]:
    """GTF pair for double-glazed IG (Tables 2 / 3)."""
    t1, t2 = type1.upper(), type2.upper()  # type: ignore
    table = GTF_IG_DOUBLE_SHORT if duration.lower() == "short" else GTF_IG_DOUBLE_LONG
    key = (t1, t2)
    if key not in table:
        raise ValueError(f"Unknown IG type pair: {type1}, {type2}")
    return table[key]  # type: ignore


def gtf_ig_triple(glass_type: GlassType, duration: Duration) -> float:
    """GTF for one lite of a triple-glazed IG (Table 7)."""
    key = (glass_type.upper(), duration.lower())  # type: ignore
    if key not in GTF_IG_TRIPLE:
        raise ValueError(f"Unknown glass type / duration: {glass_type}, {duration}")
    return GTF_IG_TRIPLE[key]  # type: ignore


def load_share_factor(t_min_list: list) -> list:
    """Load-share factors from cubed minimum thicknesses.

    LSF_i = t_i³ / Σ(t_j³)

    Used for multi-lite IG units when the standard applies the cubed-thickness
    model. Returns a list of LSF values summing to 1.0.
    """
    if not t_min_list or any(t <= 0 for t in t_min_list):
        raise ValueError("All minimum thicknesses must be positive")
    cubes = [t ** 3 for t in t_min_list]
    total = sum(cubes)
    return [c / total for c in cubes]
