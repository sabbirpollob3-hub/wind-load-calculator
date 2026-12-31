"""Unit tests for glass_e1300 scaffold (no NFL charts required)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import pytest
from glass_e1300.thickness import nominal_to_minimum_mm, laminated_thickness_designation
from glass_e1300.factors import gtf_single, gtf_ig_double, load_share_factor
from glass_e1300.scope import check_scope
from glass_e1300.analysis import GlassInput, GlassLite, analyse_glass


def test_nominal_to_minimum():
    assert nominal_to_minimum_mm(6.0) == pytest.approx(5.56)
    assert nominal_to_minimum_mm(3.0) == pytest.approx(2.92)
    with pytest.raises(ValueError):
        nominal_to_minimum_mm(7.0)  # not in map


def test_laminated_designation():
    # Two 3 mm plies + 0.76 mm interlayer → designation near 6 mm
    des = laminated_thickness_designation([3.0, 3.0], 0.76)
    assert des in (5.0, 6.0, 8.0)  # depends on exact min sum


def test_gtf_single():
    assert gtf_single("AN", "short") == 1.0
    assert gtf_single("FT", "short") == 4.0
    assert gtf_single("AN", "long") == pytest.approx(0.43)
    with pytest.raises(ValueError):
        gtf_single("XX", "short")


def test_gtf_ig_and_lsf():
    g1, g2 = gtf_ig_double("AN", "FT", "short")
    assert g1 == 1.0 and g2 == 3.8
    lsf = load_share_factor([5.56, 5.56])
    assert lsf[0] == pytest.approx(0.5)
    assert sum(lsf) == pytest.approx(1.0)


def test_scope_in_and_out():
    ok = check_scope(2.0, 1200, 1500, "monolithic", 4)
    assert ok.in_scope and ok.status == "IN_SCOPE"

    over = check_scope(16.0, 1200, 1500, "monolithic", 4)
    assert not over.in_scope and over.status == "OUTSIDE_SCOPE"
    assert any("15 kPa" in r for r in over.reasons)

    bal = check_scope(2.0, 1200, 1500, "monolithic", 4, is_balustrade_floor_structural=True)
    assert bal.status == "OUTSIDE_SCOPE"

    ig_bad = check_scope(2.0, 1200, 1500, "ig_double", 2)
    assert ig_bad.status == "OUTSIDE_SCOPE"


def test_analyse_without_nfl():
    inp = GlassInput(
        width_mm=1200,
        height_mm=1500,
        design_load_kpa=1.5,
        make_up="monolithic",
        lites=[GlassLite(nominal_mm=6.0, glass_type="AN")],
    )
    res = analyse_glass(inp)
    assert res.status == "INCOMPLETE_INPUT"
    assert any("NFL" in n for n in res.notes)
    assert res.t_min_mm == [pytest.approx(5.56)]
    assert res.gtf == [1.0]


def test_analyse_with_nfl_monolithic():
    inp = GlassInput(
        width_mm=1200,
        height_mm=1500,
        design_load_kpa=1.5,
        make_up="monolithic",
        lites=[GlassLite(nominal_mm=6.0, glass_type="FT")],
        nfl_kpa=2.0,
        nfl_source="E1300-24 Fig A1.x – hand lookup (test only)",
    )
    res = analyse_glass(inp)
    assert res.status == "CALCULATED – ENGINEERING REVIEW REQUIRED"
    assert res.lr_kpa == pytest.approx(2.0 * 4.0)  # NFL × GTF
    assert res.pass_load is True
    assert res.load_ratio == pytest.approx(8.0 / 1.5)


def test_analyse_ig_double_with_nfl():
    inp = GlassInput(
        width_mm=1000,
        height_mm=1200,
        design_load_kpa=2.0,
        make_up="ig_double",
        lites=[
            GlassLite(nominal_mm=6.0, glass_type="AN"),
            GlassLite(nominal_mm=6.0, glass_type="FT"),
        ],
        nfl_kpa=1.5,
        nfl_source="test",
    )
    res = analyse_glass(inp)
    assert res.status == "CALCULATED – ENGINEERING REVIEW REQUIRED"
    assert len(res.gtf) == 2
    assert len(res.lsf) == 2
    assert res.lr_kpa is not None
    # Governing is the lower of the two lite LRs
    assert res.pass_load is not None
