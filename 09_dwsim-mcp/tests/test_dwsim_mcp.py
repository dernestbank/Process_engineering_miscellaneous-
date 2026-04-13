from __future__ import annotations

import math

from src.server import _invoke

def test_version_is_real_dwsim_9():
    out=_invoke("version")
    assert "DWSIM version 9.0.3.0" in out["version"]
    assert out["automation"]=="Automation3"

def test_inspect_has_expected_sample_objects():
    out=_invoke("inspect")
    tags={str(o["tag"]) for o in out["objects"]}
    assert out["object_count"] >= 6
    assert {"Water Feed","H2-rich","O2+H2O","Solar Panel","4"}.issubset(tags)

def test_baseline_mass_balance_and_solve():
    out=_invoke("run",PanelArea=5.0,WaterFeed=0.01)
    assert out["set_panel_area"] is True
    assert out["set_water_feed"] is True
    assert out["solved"] is True
    assert abs(out["mass_balance_residual_kg_s"]) < 1e-12
    assert out["h2_kg_s"] > 0
    assert out["generated_power_kW"] > 0

def test_panel_area_sweep_scales_power_and_hydrogen():
    out=_invoke("sweep",Areas="2.5,5,10")
    rows=out["rows"]
    assert [r["panel_area_m2"] for r in rows]==[2.5,5.0,10.0]
    assert rows[0]["power_kW"] < rows[1]["power_kW"] < rows[2]["power_kW"]
    assert rows[0]["h2_kg_s"] < rows[1]["h2_kg_s"] < rows[2]["h2_kg_s"]
    for r in rows:
        assert abs(r["mass_balance_residual_kg_s"]) < 1e-12

def test_nonwritable_cell_voltage_is_rejected():
    out=_invoke("negative-write")
    assert out["property"]=="Cell Voltage"
    assert out["write_accepted"] is False

def test_invalid_python_input_rejected():
    from src.server import run_water_electrolyzer_case
    try:
        run_water_electrolyzer_case(panel_area_m2=-1)
    except ValueError:
        return
    raise AssertionError("negative panel area should be rejected")
