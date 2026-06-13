from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from pem_analysis import (
    current_density_a_cm2, validate_polarization_frame, cycle_split,
    fit_linear_model, predict, regression_metrics, md5_file
)

def test_current_density_reconciliation():
    assert current_density_a_cm2(12000.0) == pytest.approx(3.0, abs=1e-12)
    assert current_density_a_cm2(1000.0) == pytest.approx(0.25, abs=1e-12)

def test_invalid_active_area_rejected():
    with pytest.raises(ValueError):
        current_density_a_cm2(1000.0, 0.0)

def test_raw_archive_md5_matches_zenodo():
    p=ROOT/"data"/"raw"/"pem_water_electrolysis_degradation_data.zip"
    assert p.stat().st_size == 199_357_168
    assert md5_file(p) == "b161b3a2eb0d655266bd13618da386a7"

def test_dataset_profile_reconciles_source_notebook():
    p=json.loads((ROOT/"artifacts"/"dataset_profile.json").read_text())
    expected={"Reference":5904798,"PtNano":5948728,"PtBlack":6003898,"PtC":5906897}
    for exp,n in expected.items():
        prof=p["profiles"][exp]
        assert prof["rows"] == n
        assert prof["protocol_unique_counter_count"]["POL_GEIS"] == 16
        assert prof["protocol_unique_counter_count"]["H2_char"] == 8
        assert prof["protocol_unique_counter_count"]["CstC_12A"] == 138
        assert prof["protocol_unique_counter_count"]["CstC_1A"] == 138

def test_characterization_grid_complete():
    q=json.loads((ROOT/"artifacts"/"characterization_qa.json").read_text())
    assert q["all_h2_protocol_cells_present"] is True
    assert q["all_polarization_cycles_present"] is True
    assert q["observed_h2_cells"] == 224
    assert q["polarization_3A_curves"] == 64

def test_polarization_extraction_shape():
    d=pd.read_csv(ROOT/"data"/"processed"/"polarization_points.csv")
    assert len(d) == 1088
    per=d.groupby("experiment").agg(curves=("measurement_type_counter","nunique"),points=("step","size"))
    assert (per["curves"]==16).all()
    assert (per["points"]==272).all()
    assert d["current_density_A_cm2"].max() == pytest.approx(3.0,abs=0.01)

def test_cycle_holdout_has_no_leakage():
    d=pd.read_csv(ROOT/"data"/"processed"/"polarization_points.csv")
    g=d[d["experiment"].eq("Reference") & d["current_density_A_cm2"].between(0.05,3.05) & d["voltage_V"].between(1.30,2.50)]
    train,test=cycle_split(g,4)
    assert train["measurement_type_counter"].nunique()==12
    assert test["measurement_type_counter"].nunique()==4
    assert set(train["measurement_type_counter"]).isdisjoint(set(test["measurement_type_counter"]))

def test_malformed_model_input_rejected():
    bad=pd.DataFrame({"experiment":["x"],"voltage_V":[1.8]})
    with pytest.raises(ValueError):
        validate_polarization_frame(bad)

def test_heldout_model_acceptance():
    m=pd.read_csv(ROOT/"artifacts"/"performance_model_metrics.csv")
    assert len(m)==4
    assert (m["test_MAE_mV"] < 20.0).all()
    assert (m["test_RMSE_mV"] < 30.0).all()
    assert (m["test_R2"] > 0.98).all()
    assert (m["bootstrap_MAE_p97p5_mV"] < 40.0).all()

def test_pressure_artifacts_are_not_silent():
    d=pd.read_csv(ROOT/"artifacts"/"pressure_outlier_rows.csv")
    assert set(d["experiment"].unique()) == {"PtNano","PtBlack"}
    assert d["pressure in bar abs"].max() > 100_000
    assert len(d) == 3605

def test_publication_reconciliation_not_forced():
    d=pd.read_csv(ROOT/"artifacts"/"h2_phase2_method_sensitivity.csv")
    med=d[(d["stat"].eq("h2_median_vol_pct")) & (d["cutoff_h"].eq(250))]
    vals=dict(zip(med["experiment"],med["slope_volpct_per_1000h"]))
    assert vals["PtBlack"] == pytest.approx(0.0752119,rel=1e-4)
    assert vals["PtC"] == pytest.approx(0.0745843,rel=1e-4)
    # PtNano mismatch is deliberately preserved rather than tuned away.
    assert abs(vals["PtNano"]-0.035)/0.035 > 0.50

def test_ocv_direction_reconciles_publication_qualitatively():
    d=pd.read_csv(ROOT/"artifacts"/"ocv_begin_end.csv").set_index("experiment")
    assert d.loc["Reference","change_t1V_s"] > 0
    assert d.loc["PtBlack","change_t1V_s"] < 0
    assert d.loc["PtC","change_t1V_s"] < 0

def test_energy_proxy_factor_and_direction():
    F=96485.33212
    M=0.00201588
    factor=2*F/(3.6e6*M)
    assert factor == pytest.approx(26.590354,rel=1e-6)
    d=pd.read_csv(ROOT/"artifacts"/"cell_energy_proxy_summary.csv").set_index("experiment")
    assert d.loc["PtC","delta_cell_proxy_kWh_per_kg"] > 0
    assert d.loc["Reference","delta_cell_proxy_kWh_per_kg"] < 0
