"""Parapet net pressures (BNBC 2020 Eq. 6.2.26).
Master plan §6.3.
"""
from typing import Dict, Any
from wind.core import parapet_net, velocity_pressure, kz_cc


def compute_parapet_pressures(
    parapet_top_z: float,
    V: float,
    I: float,
    exposure: str,
    kzt: float,
    wall_pos: float,
    wall_neg: float,
    roof_neg: float,
    kd: float = 0.85,
) -> Dict[str, Any]:
    """Net pressure across a solid parapet for Cases A and B.
    + acts from front to back.
    """
    kz = kz_cc(parapet_top_z, exposure)
    qp = velocity_pressure(V, kz, I, kzt, kd)
    case_a, case_b = parapet_net(qp, wall_pos, wall_neg, roof_neg)
    return {
        "status": "CALCULATED – ENGINEERING REVIEW REQUIRED",
        "standard": "BNBC 2020",
        "clause": "Eq. 6.2.26",
        "parapet_top_z_m": parapet_top_z,
        "qp_kNm2": qp,
        "case_A_kNm2": case_a,
        "case_B_kNm2": case_b,
        "GCp_wall_pos": wall_pos,
        "GCp_wall_neg": wall_neg,
        "GCp_roof_neg": roof_neg,
    }
