"""Joint movement requirements (BNBC Sec 1.7.3.2).
Master plan §8.3.
"""
from typing import Dict, Any, Optional


def required_joint_movement(
    storey_height_m: float,
    wind_drift_ratio: Optional[float] = None,
    seismic_drift_ratio: Optional[float] = None,
    analysed_wind_drift_mm: Optional[float] = None,
    analysed_seismic_drift_mm: Optional[float] = None,
    period_s: float = 0.5,
) -> Dict[str, Any]:
    """Joints and connections must accommodate the greatest of:
    2 × wind drift, 2 × seismic drift, or 12 mm.
    Add thermal movement separately (not computed here).

    Default wind drift limit Sec 1.5.6.1: 0.005h (T < 0.7 s) or 0.004h.
    """
    if analysed_wind_drift_mm is not None:
        wind_drift_mm = analysed_wind_drift_mm
    else:
        ratio = wind_drift_ratio if wind_drift_ratio is not None else (
            0.005 if period_s < 0.7 else 0.004
        )
        wind_drift_mm = ratio * storey_height_m * 1000.0

    if analysed_seismic_drift_mm is not None:
        seismic_drift_mm = analysed_seismic_drift_mm
    elif seismic_drift_ratio is not None:
        seismic_drift_mm = seismic_drift_ratio * storey_height_m * 1000.0
    else:
        seismic_drift_mm = 0.0

    candidates = [2 * wind_drift_mm, 2 * seismic_drift_mm, 12.0]
    required = max(candidates)
    return {
        "status": "CALCULATED – ENGINEERING REVIEW REQUIRED",
        "standard": "BNBC 2020",
        "clause": "Sec 1.7.3.2",
        "storey_height_m": storey_height_m,
        "wind_drift_mm": wind_drift_mm,
        "seismic_drift_mm": seismic_drift_mm,
        "required_movement_mm": required,
        "note": "Add thermal movement. Connection body / fastener force factors apply where seismic forces are present.",
    }
