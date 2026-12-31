"""Unit tests for BNBC 2020 facade C&C core (master plan §10)."""
import sys
from pathlib import Path

# Allow importing from src without package install
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import pytest
from wind.core import (
    kz_cc,
    velocity_pressure,
    ri_factor,
    gcp_interp,
    wall_cc_pressure,
    parapet_net,
    classify,
    mullion_limits_mm,
    importance_factor,
)


def test_kz_table():
    for z, e, v in [
        (3, "A", 0.70),
        (3, "B", 0.85),
        (3, "C", 1.03),
        (12.2, "A", 0.76),
        (12.2, "B", 1.04),
        (12.2, "C", 1.22),
    ]:
        assert kz_cc(z, e) == pytest.approx(v, abs=0.006)


def test_dhaka_q():
    assert velocity_pressure(65.7, kz_cc(3, "A"), 1.0, 1.0) == pytest.approx(1.575, abs=0.003)


def test_height_branches():
    assert wall_cc_pressure(18.3, 1, 2, 1, -1, "enclosed") == pytest.approx((2.36, -2.36))
    assert wall_cc_pressure(18.31, 1, 2, 1, -1, "enclosed") == pytest.approx((1.36, -2.36))
    assert wall_cc_pressure(40, 1, 2, 1, -1, "partially_enclosed", q_opening=1.5) == pytest.approx(
        (2.1, -2.825)
    )


def test_minimum_parapet_guard():
    assert wall_cc_pressure(10, 0.1, 0.1, 1, -1, "enclosed") == (0.5, -0.5)
    assert parapet_net(2, 1, -1, -2) == (6, -4)
    with pytest.raises(ValueError):
        wall_cc_pressure(25, 1, 2, 1, -1, "enclosed", use_2_4_11_5=True, width=20)


def test_helpers():
    assert gcp_interp(10, [(1, -1.4), (100, -1.0)]) == pytest.approx(-1.2)
    assert ri_factor(0, 1) == 1.0
    w = [(0, 100)] * 4
    assert classify(w, 0, 200) == "enclosed"
    assert classify([(10, 100)] + w[:3], 0, 200) == "partially_enclosed"
    assert classify([(90, 100)] * 4) == "open"
    lim = mullion_limits_mm(3500)
    assert lim["aama_at_1.0W"] == pytest.approx(20.0)
    assert lim["bnbc_at_0.7W"] == pytest.approx(14.583, abs=0.001)


def test_importance_factor():
    assert importance_factor("I", False, 40) == 0.87
    assert importance_factor("I", True, 50) == 0.77
    assert importance_factor("I", True, 40) == 0.87  # V <= 44
    assert importance_factor("II", False, 65.7) == 1.00
    assert importance_factor("III", True, 80) == 1.15


def test_kz_invalid():
    with pytest.raises(ValueError):
        kz_cc(-1, "A")
    with pytest.raises(ValueError):
        kz_cc(400, "A")  # > zg
    with pytest.raises(ValueError):
        kz_cc(3, "X")


def test_classify_open_partial():
    # All walls highly open → open
    assert classify([(90, 100)] * 4) == "open"
    # One large opening relative to others → partially enclosed
    walls = [(20, 100), (1, 100), (1, 100), (1, 100)]
    assert classify(walls) == "partially_enclosed"
