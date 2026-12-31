"""Deflection limits for framing (BNBC Table 6.1.2 + AAMA TIR-A11).
Master plan §8.2.
"""
from typing import Dict, Any
from wind.core import mullion_limits_mm


def check_mullion_deflection(
    span_mm: float,
    delta_at_0_7W_mm: float,
    delta_at_1_0W_mm: float,
    brittle_finish: bool = True,
    aluminium_glass_edge: bool = False,
    aluminium_whole_member: bool = False,
) -> Dict[str, Any]:
    """Run every applicable deflection check.

    - BNBC Table 6.1.2: l/240 (brittle) or l/120 (flexible) at 0.7 × C&C
    - BNBC note h (aluminium supporting glass edge): l/175 per lite or l/60 whole member
      (stricter; EoR to confirm applicability)
    - AAMA TIR-A11 (adopted project criterion): l/175 to 4115 mm; l/240 + 6.35 mm above
      at full design wind
    """
    limits = mullion_limits_mm(span_mm, brittle=brittle_finish)
    results = {
        "status": "CALCULATED – ENGINEERING REVIEW REQUIRED",
        "span_mm": span_mm,
        "checks": {},
    }

    # BNBC Table 6.1.2
    bnbc_limit = limits["bnbc_at_0.7W"]
    bnbc_ok = delta_at_0_7W_mm <= bnbc_limit
    results["checks"]["bnbc_table_6_1_2"] = {
        "limit_mm": bnbc_limit,
        "delta_mm": delta_at_0_7W_mm,
        "load_level": "0.7 × C&C",
        "pass": bnbc_ok,
        "clause": "BNBC Table 6.1.2",
    }

    # AAMA TIR-A11
    aama_limit = limits["aama_at_1.0W"]
    aama_ok = delta_at_1_0W_mm <= aama_limit
    results["checks"]["aama_tir_a11"] = {
        "limit_mm": aama_limit,
        "delta_mm": delta_at_1_0W_mm,
        "load_level": "1.0 × design wind",
        "pass": aama_ok,
        "clause": "AAMA TIR-A11 (project criterion)",
    }

    # Aluminium glass-edge (note h) – optional, flagged for EoR
    if aluminium_glass_edge:
        limit_edge = span_mm / 175
        results["checks"]["bnbc_note_h_edge"] = {
            "limit_mm": limit_edge,
            "note": "l/175 per lite – EoR to confirm applicability",
            "clause": "BNBC Table 6.1.2 note h",
        }
    if aluminium_whole_member:
        limit_whole = span_mm / 60
        results["checks"]["bnbc_note_h_whole"] = {
            "limit_mm": limit_whole,
            "note": "l/60 whole member – EoR to confirm applicability",
            "clause": "BNBC Table 6.1.2 note h",
        }

    results["all_mandatory_pass"] = bnbc_ok and aama_ok
    return results
