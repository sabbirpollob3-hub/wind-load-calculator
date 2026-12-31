"""Glass load-resistance analysis scaffold (ASTM E1300-24).

NFL chart lookup is intentionally not implemented: the charts are
copyrighted. Until a licensed data set is placed in
data/external/e1300/, the module returns INCOMPLETE_INPUT for any
path that requires NFL.

All results carry status CALCULATED – ENGINEERING REVIEW REQUIRED
or a blocking status.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Literal, Dict, Any
from pathlib import Path

from .thickness import nominal_to_minimum_mm, laminated_thickness_designation
from .factors import (
    gtf_single,
    gtf_ig_double,
    gtf_ig_triple,
    load_share_factor,
    GlassType,
    Duration,
)
from .scope import check_scope, ScopeResult, SupportEdges, GlassMakeUp

STANDARD = "ASTM E1300-24"
CLAUSE_BASIC = "Section 7.2 Basic Procedure"
STATUS_REVIEW = "CALCULATED – ENGINEERING REVIEW REQUIRED"
STATUS_INCOMPLETE = "INCOMPLETE_INPUT"
STATUS_OUTSIDE = "OUTSIDE_SCOPE"


@dataclass
class GlassLite:
    """One lite (or ply group treated as one for designation)."""
    nominal_mm: float
    glass_type: GlassType  # AN / HS / FT
    is_laminated: bool = False
    interlayer_mm: float = 0.76
    ply_nominals_mm: Optional[List[float]] = None  # for laminated designation


@dataclass
class GlassInput:
    """All inputs required for an E1300 check."""
    # Geometry
    width_mm: float
    height_mm: float
    support_edges: SupportEdges = 4
    slope_deg: float = 90.0  # 90 = vertical

    # Load (unfactored 3-s wind from BNBC C&C; add self-weight for sloped)
    design_load_kpa: float = 0.0
    load_duration: Duration = "short"  # short = wind, long = snow/sustained
    probability_target: float = 0.008

    # Construction
    make_up: GlassMakeUp = "monolithic"
    lites: List[GlassLite] = field(default_factory=list)

    # Flags that force OUTSIDE_SCOPE
    has_holes_notches: bool = False
    is_wired_patterned_sandblasted: bool = False
    is_balustrade_floor_structural: bool = False

    # Optional: pre-computed NFL from licensed chart (kPa)
    # When supplied, the module can finish the arithmetic.
    nfl_kpa: Optional[float] = None
    nfl_source: Optional[str] = None  # e.g. "E1300-24 Fig A1.6 – reviewed"


@dataclass
class GlassResult:
    status: str
    standard: str = STANDARD
    clause: str = CLAUSE_BASIC
    in_scope: bool = False
    scope_reasons: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    # Intermediates
    aspect_ratio: Optional[float] = None
    t_min_mm: List[float] = field(default_factory=list)
    gtf: List[float] = field(default_factory=list)
    lsf: List[float] = field(default_factory=list)
    nfl_kpa: Optional[float] = None
    lr_per_lite_kpa: List[float] = field(default_factory=list)
    lr_kpa: Optional[float] = None  # governing (lowest) LR

    design_load_kpa: Optional[float] = None
    load_ratio: Optional[float] = None  # LR / design_load
    pass_load: Optional[bool] = None

    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _aspect_ratio(width_mm: float, height_mm: float) -> float:
    long_side = max(width_mm, height_mm)
    short_side = min(width_mm, height_mm)
    return long_side / short_side if short_side > 0 else float("inf")


def analyse_glass(inp: GlassInput) -> GlassResult:
    """Run the E1300 basic procedure as far as licensed data allows.

    Without an NFL value (from charts or a reviewed external source)
    the result status is INCOMPLETE_INPUT.
    """
    result = GlassResult(status=STATUS_INCOMPLETE)
    result.design_load_kpa = inp.design_load_kpa

    # 1. Scope
    scope: ScopeResult = check_scope(
        design_load_kpa=inp.design_load_kpa,
        width_mm=inp.width_mm,
        height_mm=inp.height_mm,
        make_up=inp.make_up,
        support_edges=inp.support_edges,
        slope_deg=inp.slope_deg,
        has_holes_notches=inp.has_holes_notches,
        is_wired_patterned_sandblasted=inp.is_wired_patterned_sandblasted,
        is_balustrade_floor_structural=inp.is_balustrade_floor_structural,
        probability_target=inp.probability_target,
    )
    result.in_scope = scope.in_scope
    result.scope_reasons = scope.reasons
    result.warnings = list(scope.warnings)

    if scope.status == "OUTSIDE_SCOPE":
        result.status = STATUS_OUTSIDE
        result.notes.append("Configuration is outside ASTM E1300-24 scope.")
        return result
    if scope.status == "INCOMPLETE_INPUT":
        result.status = STATUS_INCOMPLETE
        result.notes.append("Missing or invalid inputs for scope check.")
        return result

    # 2. Geometry
    result.aspect_ratio = _aspect_ratio(inp.width_mm, inp.height_mm)

    if not inp.lites:
        result.status = STATUS_INCOMPLETE
        result.notes.append("At least one GlassLite is required.")
        return result

    # 3. Minimum thicknesses
    t_mins: List[float] = []
    for lite in inp.lites:
        if lite.is_laminated and lite.ply_nominals_mm:
            # Designation only; for strength we still use individual ply mins
            # or an effective thickness – here we record designation min
            des = laminated_thickness_designation(
                lite.ply_nominals_mm, lite.interlayer_mm
            )
            t_mins.append(nominal_to_minimum_mm(des))
        else:
            t_mins.append(nominal_to_minimum_mm(lite.nominal_mm))
    result.t_min_mm = t_mins

    # 4. GTF and LSF
    duration = inp.load_duration
    if inp.make_up == "monolithic" or inp.make_up == "laminated":
        if len(inp.lites) != 1:
            result.warnings.append(
                "Monolithic/laminated path expects a single lite entry; "
                "using first lite only."
            )
        gtf = gtf_single(inp.lites[0].glass_type, duration)
        result.gtf = [gtf]
        result.lsf = [1.0]
    elif inp.make_up == "ig_double":
        if len(inp.lites) != 2:
            result.status = STATUS_INCOMPLETE
            result.notes.append("ig_double requires exactly two GlassLite entries.")
            return result
        gtf1, gtf2 = gtf_ig_double(
            inp.lites[0].glass_type, inp.lites[1].glass_type, duration
        )
        result.gtf = [gtf1, gtf2]
        result.lsf = load_share_factor(t_mins)
    elif inp.make_up == "ig_triple":
        if len(inp.lites) != 3:
            result.status = STATUS_INCOMPLETE
            result.notes.append("ig_triple requires exactly three GlassLite entries.")
            return result
        result.gtf = [gtf_ig_triple(L.glass_type, duration) for L in inp.lites]
        result.lsf = load_share_factor(t_mins)
    else:
        result.status = STATUS_INCOMPLETE
        result.notes.append(f"Unsupported make_up: {inp.make_up}")
        return result

    # 5. NFL – must be supplied from licensed charts until data/ is populated
    if inp.nfl_kpa is not None:
        result.nfl_kpa = inp.nfl_kpa
        if inp.nfl_source:
            result.notes.append(f"NFL source: {inp.nfl_source}")
    else:
        result.status = STATUS_INCOMPLETE
        result.notes.append(
            "NFL (non-factored load) not supplied. "
            "Digitise or look up the appropriate E1300-24 Annex A1 chart "
            "under controlled conditions and pass nfl_kpa + nfl_source. "
            "See data/external/e1300/README.md."
        )
        return result

    # 6. Load resistance per lite and governing LR
    # Basic form used in recent editions:
    #   single:   LR = NFL × GTF
    #   IG:       LR_i = NFL × GTF_i / LSF_i   (or × LS depending on table form)
    # The scaffold uses LR_i = NFL × GTF_i / LSF_i so that the weaker lite
    # (smaller LR_i) governs; confirm exact algebra against licensed text
    # for the construction in use.
    lr_list: List[float] = []
    for gtf, lsf in zip(result.gtf, result.lsf):
        if lsf <= 0:
            result.status = STATUS_INCOMPLETE
            result.notes.append("Invalid load-share factor.")
            return result
        lr_list.append(result.nfl_kpa * gtf / lsf)
    result.lr_per_lite_kpa = lr_list
    result.lr_kpa = min(lr_list)

    # 7. Comparison
    result.load_ratio = result.lr_kpa / inp.design_load_kpa if inp.design_load_kpa else None
    result.pass_load = result.lr_kpa >= inp.design_load_kpa if inp.design_load_kpa else None

    result.status = STATUS_REVIEW
    result.notes.append(
        "Deflection check and edge bite/pull-out not yet implemented. "
        "Edge support stiffness ≤ L/175 under design load must be verified separately. "
        "Confirm all factors and NFL against licensed ASTM E1300-24."
    )
    if result.pass_load is False:
        result.notes.append(
            f"LR {result.lr_kpa:.3f} kPa < design load {inp.design_load_kpa:.3f} kPa – "
            "increase thickness, change heat treatment, or reduce span."
        )
    return result
