"""Simple text report generator for façade wind results.
"""
from typing import Dict, Any
import json
from datetime import datetime, timezone


def format_pressure_report(result: Dict[str, Any]) -> str:
    lines = [
        "=" * 60,
        "BNBC 2020 Façade C&C Wind Pressure Report",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Status: {result.get('status', 'UNKNOWN')}",
        f"Standard: {result.get('standard')}  Clause: {result.get('clause')}",
        "=" * 60,
        f"Mean roof height h = {result.get('h_m')} m",
        f"Exposure = {result.get('exposure')}",
        f"Kz(h) = {result.get('Kz_h'):.4f}   Kz(z) = {result.get('Kz_z'):.4f}",
        f"qh = {result.get('qh_kNm2'):.4f} kN/m²   qz = {result.get('qz_kNm2'):.4f} kN/m²",
        f"GCp(+) = {result.get('GCp_pos')}   GCp(−) = {result.get('GCp_neg')}",
        f"Enclosure = {result.get('enclosure')}   Ri = {result.get('ri')}",
        "-" * 60,
        f"Inward  (toward outer face) = {result.get('inward_kNm2'):+.4f} kN/m²",
        f"Outward (away from outer)   = {result.get('outward_kNm2'):+.4f} kN/m²",
        f"Minimum ±0.5 kN/m² applied: {result.get('P_min_applied')}",
        "=" * 60,
        "ENGINEERING REVIEW REQUIRED – not a design approval.",
        "GCp values must come from reviewed BNBC figures.",
        "=" * 60,
    ]
    return "\n".join(lines)


def to_json(result: Dict[str, Any], indent: int = 2) -> str:
    return json.dumps(result, indent=indent)
