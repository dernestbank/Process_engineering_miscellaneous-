from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import theilslopes, linregress

ROOT=Path(__file__).resolve().parents[1]
PROC=ROOT/"data"/"processed"
ART=ROOT/"artifacts"

# H2 characterization: bin to the seven protocol current-density targets.
h2=pd.read_csv(PROC/"h2_char_gc_rows.csv")
h2["elapsed_h"]=h2["elapsed time in s"]/3600
h2["j_A_cm2"]=h2["I in mA"]/1000/4
targets=np.array([0.10,0.25,0.50,0.75,1.00,2.00,3.00])
vals=h2["j_A_cm2"].to_numpy()
idx=np.abs(vals[:,None]-targets[None,:]).argmin(axis=1)
h2["j_target_A_cm2"]=targets[idx]
h2["j_error"]=np.abs(h2["j_A_cm2"]-h2["j_target_A_cm2"])
h2=h2[h2["j_error"]<=0.03].copy()

h2agg=h2.groupby(["experiment","measurement_type_counter","j_target_A_cm2"],as_index=False).agg(
    elapsed_h=("elapsed_h","mean"),
    n_gc=("H2_corrected in vol.%","count"),
    h2_corrected_mean_vol_pct=("H2_corrected in vol.%","mean"),
    h2_corrected_median_vol_pct=("H2_corrected in vol.%","median"),
    h2_corrected_sd_vol_pct=("H2_corrected in vol.%","std"),
    mean_current_density_A_cm2=("j_A_cm2","mean"),
)
h2agg.to_csv(PROC/"h2_characterization_summary.csv",index=False)

# First/last like-for-like comparisons by experiment/current target.
comparisons=[]
for (exp,j),g in h2agg.groupby(["experiment","j_target_A_cm2"]):
    g=g.sort_values("elapsed_h")
    first,last=g.iloc[0],g.iloc[-1]
    comparisons.append({
        "experiment":exp,"j_A_cm2":j,
        "first_counter":int(first["measurement_type_counter"]),
        "first_elapsed_h":first["elapsed_h"],
        "first_h2_vol_pct":first["h2_corrected_median_vol_pct"],
        "last_counter":int(last["measurement_type_counter"]),
        "last_elapsed_h":last["elapsed_h"],
        "last_h2_vol_pct":last["h2_corrected_median_vol_pct"],
        "change_vol_pct":last["h2_corrected_median_vol_pct"]-first["h2_corrected_median_vol_pct"],
    })
pd.DataFrame(comparisons).to_csv(ART/"h2_first_last_by_current.csv",index=False)

# Polarization high-current matched point degradation, >250 h to separate run-in.
pol=pd.read_csv(PROC/"polarization_points.csv")
matched=[]
for (exp,ctr),g in pol.groupby(["experiment","measurement_type_counter"]):
    row=g.iloc[(g["current_density_A_cm2"]-3.0).abs().argmin()]
    matched.append(row)
p3=pd.DataFrame(matched)
p3.to_csv(PROC/"polarization_3Acm2_by_cycle.csv",index=False)

trend=[]
for exp,g in p3.groupby("experiment"):
    g=g.sort_values("elapsed_h")
    late=g[g["elapsed_h"]>=250].copy()
    lr=linregress(late["elapsed_h"],late["voltage_V"])
    ts=theilslopes(late["voltage_V"],late["elapsed_h"],alpha=0.95)
    trend.append({
        "experiment":exp,
        "n_curves_total":len(g),
        "n_curves_after_250h":len(late),
        "first_elapsed_h":g.iloc[0]["elapsed_h"],
        "first_voltage_3A_V":g.iloc[0]["voltage_V"],
        "last_elapsed_h":g.iloc[-1]["elapsed_h"],
        "last_voltage_3A_V":g.iloc[-1]["voltage_V"],
        "first_to_last_delta_mV":1000*(g.iloc[-1]["voltage_V"]-g.iloc[0]["voltage_V"]),
        "late_ols_slope_mV_per_1000h":lr.slope*1e6,
        "late_ols_r2":lr.rvalue**2,
        "late_theilsen_slope_mV_per_1000h":ts.slope*1e6,
        "late_theilsen_low_mV_per_1000h":ts.low_slope*1e6,
        "late_theilsen_high_mV_per_1000h":ts.high_slope*1e6,
    })
trenddf=pd.DataFrame(trend)
trenddf.to_csv(ART/"polarization_3A_degradation_trends.csv",index=False)

# QA summary.
qa={
    "h2_characterization_rows_aggregated":len(h2agg),
    "expected_h2_cells":4*8*7,
    "observed_h2_cells":len(h2agg),
    "polarization_3A_curves":len(p3),
    "expected_polarization_3A_curves":4*16,
    "all_h2_protocol_cells_present":len(h2agg)==4*8*7,
    "all_polarization_cycles_present":len(p3)==4*16,
}
(ART/"characterization_qa.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
print(json.dumps(qa,indent=2))
print("\n3 A/cm2 trend after 250 h:")
print(trenddf.to_string(index=False))
print("\nH2 first/last at 0.25 A/cm2:")
print(pd.DataFrame(comparisons).query("j_A_cm2 == 0.25").to_string(index=False))
