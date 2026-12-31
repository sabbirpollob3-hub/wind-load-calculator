"""Enclosure classification and GCpi (BNBC 2020).
Master plan §5.4 and core.classify.
"""
from typing import List, Tuple, Optional
from wind.core import classify, GCPI, ri_factor


def enclosure_status(
    walls: List[Tuple[float, float]],
    roof_open: float = 0.0,
    roof_gross: float = 0.0,
) -> str:
    """Return 'open', 'partially_enclosed' or 'enclosed'."""
    return classify(walls, roof_open, roof_gross)


def gcpi_magnitude(enclosure: str, ri: float = 1.0) -> float:
    """Positive magnitude of GCpi (apply ±)."""
    if enclosure == "open":
        # Open buildings are outside scope for this Release 1 façade calculator
        raise ValueError("Open buildings are OUTSIDE_SCOPE for façade C&C in Release 1")
    base = GCPI[enclosure]
    if enclosure == "partially_enclosed":
        return base * ri
    return base


def internal_pressure_coefficient(
    enclosure: str,
    volume_m3: Optional[float] = None,
    aog_m2: Optional[float] = None,
) -> Tuple[float, float]:
    """Return (+GCpi, -GCpi). For single unpartitioned partially-enclosed volume
    apply Ri reduction when volume and Aog supplied.
    """
    ri = 1.0
    if enclosure == "partially_enclosed" and volume_m3 is not None and aog_m2 is not None:
        ri = ri_factor(volume_m3, aog_m2)
    mag = gcpi_magnitude(enclosure, ri)
    return mag, -mag
