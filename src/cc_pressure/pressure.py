"""Façade wall C&C pressures (BNBC 2020 Eqs 6.2.24 / 6.2.25).
Master plan §6.
"""
from typing import Optional, Tuple, Dict, Any
from wind.core import wall_cc_pressure, velocity_pressure, kz_cc, P_MIN


def compute_wall_pressures(
    h: float,
    V: float,
    I: float,
    exposure: str,
    kzt: float,
    gcp_pos: float,
    gcp_neg: float,
    enclosure: str,
    z_for_qz: Optional[float] = None,
    q_opening: Optional[float] = None,
    ri: float = 1.0,
    use_2_4_11_5: bool = False,
    width: Optional[float] = None,
    kd: float = 0.85,
) -> Dict[str, Any]:
    """Compute net inward (+) and outward (−) wall pressures.

    Returns dict with intermediates and final pressures (kN/m²).
    Status always includes 'CALCULATED – ENGINEERING REVIEW REQUIRED'.
    """
    if z_for_qz is None:
        z_for_qz = h
    kz_h = kz_cc(h, exposure)
    kz_z = kz_cc(z_for_qz, exposure)
    qh = velocity_pressure(V, kz_h, I, kzt, kd)
    qz = velocity_pressure(V, kz_z, I, kzt, kd)

    inward, outward = wall_cc_pressure(
        h=h,
        qz=qz,
        qh=qh,
        gcp_pos=gcp_pos,
        gcp_neg=gcp_neg,
        enclosure=enclosure,
        q_opening=q_opening,
        ri=ri,
        use_2_4_11_5=use_2_4_11_5,
        width=width,
    )
    return {
        "status": "CALCULATED – ENGINEERING REVIEW REQUIRED",
        "standard": "BNBC 2020",
        "clause": "Eq. 6.2.24 or 6.2.25, Sec 2.4.11",
        "h_m": h,
        "exposure": exposure,
        "Kz_h": kz_h,
        "Kz_z": kz_z,
        "qh_kNm2": qh,
        "qz_kNm2": qz,
        "GCp_pos": gcp_pos,
        "GCp_neg": gcp_neg,
        "enclosure": enclosure,
        "ri": ri,
        "inward_kNm2": inward,
        "outward_kNm2": outward,
        "P_min_applied": abs(inward) == P_MIN or abs(outward) == P_MIN,
    }
