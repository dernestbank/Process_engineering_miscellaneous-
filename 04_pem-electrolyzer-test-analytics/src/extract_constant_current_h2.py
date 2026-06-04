from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import linregress

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"/"pem_water_electrolysis_degradation_data"
PROC=ROOT/"data"/"processed"
ART=ROOT/"artifacts"
FILES={"Reference":"Reference_dataset.csv","PtNano":"PtNano_dataset.csv","PtBlack":"PtBlack_dataset.csv","PtC":"PtC_dataset.csv"}
USE=["elapsed time in s","I in mA","H2_corrected in vol.%","measurement_type","measurement_type_counter"]
parts=[]
for exp,fn in FILES.items():
    kept=[]
    for ch in pd.read_csv(RAW/fn,usecols=USE,chunksize=500_000,low_memory=False):
        m=ch["measurement_type"].isin(["CstC_1A","CstC_12A"]) & ch["H2_corrected in vol.%"].notna()
        x=ch.loc[m].copy()
        if len(x):
            x.insert(0,"experiment",exp)
            kept.append(x)
    e=pd.concat(kept,ignore_index=True) if kept else pd.DataFrame()
    parts.append(e)
    print(f"{exp}: retained_gc={len(e):,}")
d=pd.concat(parts,ignore_index=True)
d["elapsed_h"]=d["elapsed time in s"]/3600.0
d["current_density_A_cm2"]=d["I in mA"]/1000.0/4.0
d.to_csv(PROC/"constant_current_h2_gc_rows.csv",index=False)

# Aggregate each stress-protocol hold for stable visualization.
agg=d.groupby(["experiment","measurement_type","measurement_type_counter"],as_index=False).agg(
    elapsed_h=("elapsed_h","mean"),
    n_gc=("H2_corrected in vol.%","count"),
    h2_mean_vol_pct=("H2_corrected in vol.%","mean"),
    h2_median_vol_pct=("H2_corrected in vol.%","median"),
    h2_sd_vol_pct=("H2_corrected in vol.%","std"),
    mean_current_density_A_cm2=("current_density_A_cm2","mean"),
)
agg.to_csv(PROC/"constant_current_h2_by_cycle.csv",index=False)

# Published reconciliation target: linear phase-(ii) trend (>250 h) at 0.25 A/cm2.
rates=[]
for exp,g in d[d["measurement_type"]=="CstC_1A"].groupby("experiment"):
    late=g[g["elapsed_h"]>=250].dropna(subset=["elapsed_h","H2_corrected in vol.%"])
    lr=linregress(late["elapsed_h"],late["H2_corrected in vol.%"])
    rates.append({
        "experiment":exp,
        "n_gc_phase_ii":len(late),
        "start_h":late["elapsed_h"].min(),
        "end_h":late["elapsed_h"].max(),
        "slope_volpct_per_1000h":lr.slope*1000,
        "intercept":lr.intercept,
        "r2":lr.rvalue**2,
        "pvalue":lr.pvalue,
    })
rates=pd.DataFrame(rates)
published={"PtNano":0.035,"PtBlack":0.071,"PtC":0.073}
rates["published_volpct_per_1000h"]=rates["experiment"].map(published)
rates["abs_diff"]=abs(rates["slope_volpct_per_1000h"]-rates["published_volpct_per_1000h"])
rates["rel_diff_pct"]=100*rates["abs_diff"]/rates["published_volpct_per_1000h"]
rates.to_csv(ART/"h2_phase2_rate_reconciliation.csv",index=False)
print(rates.to_string(index=False))
