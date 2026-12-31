"""Command-line interface for BNBC 2020 façade wind calculator (Release 1 core).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wind.core import importance_factor, kz_cc, velocity_pressure
from cc_pressure.pressure import compute_wall_pressures
from parapet.parapet import compute_parapet_pressures
from deflection.deflection import check_mullion_deflection
from movement.movement import required_joint_movement
from report.report import format_pressure_report, to_json
from exposure.exposure import exposure_definition
from debris.debris import is_debris_region, glazing_requires_impact_protection
from enclosure.enclosure import enclosure_status, internal_pressure_coefficient


def cmd_pressure(args):
    res = compute_wall_pressures(
        h=args.h,
        V=args.V,
        I=args.I,
        exposure=args.exposure,
        kzt=args.kzt,
        gcp_pos=args.gcp_pos,
        gcp_neg=args.gcp_neg,
        enclosure=args.enclosure,
        z_for_qz=args.z,
        ri=args.ri,
        use_2_4_11_5=args.use_24115,
        width=args.width,
    )
    if args.json:
        print(to_json(res))
    else:
        print(format_pressure_report(res))


def cmd_example_dhaka(args):
    """Reproduce master-plan §11 check example."""
    V = 65.7
    I = 1.0
    kzt = 1.0
    exposure = "A"
    print("Dhaka check example (master plan §11)")
    print(f"V={V} m/s  Exposure={exposure}  I={I}  Kzt={kzt}")
    print(f"{'z (m)':>8}  {'Kz':>8}  {'q (kN/m²)':>10}")
    for z in [3, 9.14, 15, 30, 60]:
        kz = kz_cc(z, exposure)
        q = velocity_pressure(V, kz, I, kzt)
        print(f"{z:8.2f}  {kz:8.3f}  {q:10.3f}")


def cmd_importance(args):
    I = importance_factor(args.category, args.cyclone, args.V)
    print(f"Importance factor I = {I}")


def main():
    parser = argparse.ArgumentParser(
        description="BNBC 2020 Façade & Glazing Wind Load Calculator (Release 1 core)"
    )
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("pressure", help="Compute wall C&C pressures")
    p.add_argument("--h", type=float, required=True, help="Mean roof height (m)")
    p.add_argument("--V", type=float, required=True, help="Basic wind speed (m/s)")
    p.add_argument("--I", type=float, default=1.0, help="Importance factor")
    p.add_argument("--exposure", choices=["A", "B", "C"], default="A")
    p.add_argument("--kzt", type=float, default=1.0)
    p.add_argument("--gcp-pos", type=float, required=True)
    p.add_argument("--gcp-neg", type=float, required=True)
    p.add_argument("--enclosure", choices=["enclosed", "partially_enclosed"], default="enclosed")
    p.add_argument("--z", type=float, default=None, help="Height for qz (default = h)")
    p.add_argument("--ri", type=float, default=1.0)
    p.add_argument("--use-24115", action="store_true")
    p.add_argument("--width", type=float, default=None)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_pressure)

    e = sub.add_parser("example-dhaka", help="Print §11 Dhaka Kz/q table")
    e.set_defaults(func=cmd_example_dhaka)

    i = sub.add_parser("importance", help="Look up importance factor")
    i.add_argument("--category", required=True, choices=["I", "II", "III", "IV"])
    i.add_argument("--V", type=float, required=True)
    i.add_argument("--cyclone", action="store_true")
    i.set_defaults(func=cmd_importance)

    args = parser.parse_args()
    if not args.cmd:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
