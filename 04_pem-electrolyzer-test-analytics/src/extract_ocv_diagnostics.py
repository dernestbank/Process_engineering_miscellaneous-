from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"/"pem_water_electrolysis_degradation_data"
PROC=ROOT/"data"/"processed"
ART=ROOT/"artifacts"
FILES={"Reference":"Reference_dataset.csv","PtNano":"PtNano_dataset.csv","PtBlack":"PtBlack_dataset.csv","PtC":"PtC_dataset.csv"}
USE=["elapsed time in s","I in mA","E in V","measurement_type","measurement_type_counter"]

parts=[]
for exp,fn in FILES.items():
    kept=[]
    for ch in pd.read_csv(RAW/fn,usecols=USE,chunksize=600_000,low_memory=False):
        x=ch[ch["measurement_type"].eq("OCV")].copy()
        if len(x):
            x.insert(0,"experiment",exp)
            kept.append(x)
    e=pd.concat(kept,ignore_index=True)
    parts.append(e)
    print(f"{exp}: OCV rows={len(e):,} cycles={e.measurement_type_counter.nunique()}")
d=pd.concat(parts,ignore_index=True)

def first_cross(t,v,threshold):
    m=np.flatnonzero(np.asarray(v)<=threshold)
    return float(t.iloc[m[0]]) if len(m) else np.nan

rows=[]
for (exp,ctr),g in d.groupby(["experiment","measurement_type_counter"]):
    g=g.sort_values("elapsed time in s")
    t=(g["elapsed time in s"]-g["elapsed time in s"].iloc[0]).reset_index(drop=True)
    v=pd.to_numeric(g["E in V"],errors="coerce").reset_index(drop=True)
    ok=v.notna()
    t=t[ok].reset_index(drop=True); v=v[ok].reset_index(drop=True)
    if len(v)<10: continue
    def nearest(sec):
        i=(t-sec).abs().idxmin()
        return float(v.loc[i])
    rows.append({
        "experiment":exp,
        "measurement_type_counter":int(ctr),
        "elapsed_h":float(g["elapsed time in s"].mean()/3600),
        "n_points":int(len(v)),
        "duration_s":float(t.max()),
        "initial_voltage_V":float(v.iloc[:min(len(v),20)].median()),
        "voltage_60s_V":nearest(60),
        "voltage_100s_V":nearest(100),
        "voltage_120s_V":nearest(120),
        "voltage_150s_V":nearest(150),
        "time_to_1p0V_s":first_cross(t,v,1.0),
        "time_to_0p5V_s":first_cross(t,v,0.5),
        "final_voltage_V":float(v.iloc[-min(len(v),20):].median()),
    })
ocv=pd.DataFrame(rows).sort_values(["experiment","measurement_type_counter"])
ocv.to_csv(PROC/"ocv_cycle_metrics.csv",index=False)

# Link same-counter 0.25 A/cm2 stress H2 cycle summary for diagnostic correlation.
h2=pd.read_csv(PROC/"constant_current_h2_by_cycle.csv")
h2=h2[h2["measurement_type"].eq("CstC_1A")][[
    "experiment","measurement_type_counter","elapsed_h","h2_median_vol_pct"
]].rename(columns={"elapsed_h":"h2_elapsed_h"})
merged=ocv.merge(h2,on=["experiment","measurement_type_counter"],how="inner")
merged.to_csv(PROC/"ocv_h2_linked_cycles.csv",index=False)

corr=[]
for exp,g in merged.groupby("experiment"):
    for metric in ["time_to_1p0V_s","time_to_0p5V_s","voltage_120s_V"]:
        x=g[[metric,"h2_median_vol_pct"]].dropna()
        rho,p=spearmanr(x[metric],x["h2_median_vol_pct"])
        corr.append({"experiment":exp,"ocv_metric":metric,"n":len(x),"spearman_rho":rho,"p_value":p})
corr=pd.DataFrame(corr)
corr.to_csv(ART/"ocv_h2_spearman.csv",index=False)

# Beginning/end comparison.
be=[]
for exp,g in ocv.groupby("experiment"):
    g=g.sort_values("elapsed_h")
    a,b=g.iloc[0],g.iloc[-1]
    be.append({"experiment":exp,"cycles":len(g),
       "first_elapsed_h":a.elapsed_h,"last_elapsed_h":b.elapsed_h,
       "first_t1V_s":a.time_to_1p0V_s,"last_t1V_s":b.time_to_1p0V_s,
       "change_t1V_s":b.time_to_1p0V_s-a.time_to_1p0V_s,
       "first_v120":a.voltage_120s_V,"last_v120":b.voltage_120s_V})
bedf=pd.DataFrame(be)
bedf.to_csv(ART/"ocv_begin_end.csv",index=False)

print("\nOCV beginning/end:")
print(bedf.to_string(index=False))
print("\nOCV-H2 Spearman:")
print(corr.to_string(index=False))
