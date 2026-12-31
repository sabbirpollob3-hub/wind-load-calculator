"""Scope validation against ASTM E1300-24.

Any configuration outside scope returns OUTSIDE_SCOPE with reasons.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Literal

SupportEdges = Literal[1, 2, 3, 4]
GlassMakeUp = Literal["monolithic", "laminated", "ig_double", "ig_triple"]


@dataclass
class ScopeResult:
    in_scope: bool
    status: str  # "IN_SCOPE" | "OUTSIDE_SCOPE" | "INCOMPLETE_INPUT"
    reasons: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def check_scope(
    design_load_kpa: float,
    width_mm: float,
    height_mm: float,
    make_up: GlassMakeUp,
    support_edges: SupportEdges,
    slope_deg: float = 90.0,
    has_holes_notches: bool = False,
    is_wired_patterned_sandblasted: bool = False,
    is_balustrade_floor_structural: bool = False,
    probability_target: float = 0.008,
) -> ScopeResult:
    """Validate that the glass configuration is within E1300-24 scope."""
    reasons: List[str] = []
    warnings: List[str] = []

    if design_load_kpa is None or design_load_kpa <= 0:
        return ScopeResult(False, "INCOMPLETE_INPUT", ["design_load_kpa missing or non-positive"])

    if width_mm is None or height_mm is None or width_mm <= 0 or height_mm <= 0:
        return ScopeResult(False, "INCOMPLETE_INPUT", ["width_mm / height_mm missing or non-positive"])

    # Load limit
    if design_load_kpa > 15.0:
        reasons.append(
            f"Design load {design_load_kpa:.2f} kPa exceeds E1300-24 limit of 15 kPa "
            "(wind + snow + self-weight)"
        )

    # Geometry
    if is_balustrade_floor_structural:
        reasons.append(
            "Balustrades, glass floors, aquariums, structural glass members and shelves "
            "are outside E1300 scope"
        )

    if has_holes_notches or is_wired_patterned_sandblasted:
        reasons.append(
            "Wired, patterned, sandblasted, drilled, notched or grooved glass "
            "(or strength-reducing surface treatments) is outside E1300 scope"
        )

    # Support
    if make_up in ("ig_double", "ig_triple") and support_edges != 4:
        reasons.append(
            "Insulating glass units are limited to four-sided continuous edge support "
            "in E1300"
        )

    if support_edges not in (1, 2, 3, 4):
        reasons.append("support_edges must be 1, 2, 3 or 4")

    # Probability
    if probability_target > 0.008 + 1e-9:
        warnings.append(
            f"Requested probability {probability_target} is higher than the standard "
            "8/1000 charts; analytical procedure or adjusted factors required"
        )

    # Slope
    if not (0.0 <= slope_deg <= 90.0):
        reasons.append("slope_deg must be between 0 (horizontal) and 90 (vertical)")

    if reasons:
        return ScopeResult(False, "OUTSIDE_SCOPE", reasons, warnings)

    return ScopeResult(True, "IN_SCOPE", [], warnings)
