"""ASTM E1300 glass load-resistance module for BNBC 2020 façade calculator.

Status: Scaffold – NFL charts require licensed E1300-24 data.
Do not treat any result as design approval.
"""
from .thickness import nominal_to_minimum_mm, LAMINATED_DESIGNATION
from .factors import gtf_single, gtf_ig_double, load_share_factor
from .scope import check_scope, ScopeResult
from .analysis import GlassInput, GlassLite, analyse_glass, GlassResult

__all__ = [
    "nominal_to_minimum_mm",
    "LAMINATED_DESIGNATION",
    "gtf_single",
    "gtf_ig_double",
    "load_share_factor",
    "check_scope",
    "ScopeResult",
    "GlassInput",
    "GlassLite",
    "analyse_glass",
    "GlassResult",
]
