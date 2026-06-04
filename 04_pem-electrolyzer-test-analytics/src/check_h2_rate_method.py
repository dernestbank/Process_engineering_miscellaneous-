import pandas as pd
from scipy.stats import linregress
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
d=pd.read_csv(ROOT/"data"/"processed"/"constant_current_h2_by_cycle.csv")
pub={"PtNano":0.035,"PtBlack":0.071,"PtC":0.073}
rows=[]
for stat in ["h2_mean_vol_pct","h2_median_vol_pct"]:
  for cutoff in [250,300,350,400,500,600]:
    for exp,g in d[d.measurement_type.eq("CstC_1A")].groupby("experiment"):
      late=g[g.elapsed_h>=cutoff].dropna(subset=[stat])
      if len(late)<3: continue
      lr=linregress(late.elapsed_h,late[stat])
      target=pub.get(exp)
      rows.append({"stat":stat,"cutoff_h":cutoff,"experiment":exp,"n_cycles":len(late),
        "slope_volpct_per_1000h":lr.slope*1000,"r2":lr.rvalue**2,
        "published":target,"rel_diff_pct":(abs(lr.slope*1000-target)/target*100 if target else None)})
out=pd.DataFrame(rows)
out.to_csv(ROOT/"artifacts"/"h2_phase2_method_sensitivity.csv",index=False)
print(out[out.experiment.isin(pub)].sort_values(["experiment","rel_diff_pct"]).groupby("experiment").head(6).to_string(index=False))
