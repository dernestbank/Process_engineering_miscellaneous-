from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"/"pem_water_electrolysis_degradation_data"
files={"PtNano":"PtNano_dataset.csv","PtBlack":"PtBlack_dataset.csv","Reference":"Reference_dataset.csv","PtC":"PtC_dataset.csv"}
rows=[]
for exp,fn in files.items():
  for ch in pd.read_csv(RAW/fn,usecols=["elapsed time in s","pressure in bar abs","conductivity in uS/cm","measurement_type"],chunksize=750000,low_memory=False):
    p=pd.to_numeric(ch["pressure in bar abs"],errors="coerce")
    bad=ch[p.gt(50) | p.lt(20)].copy()
    if len(bad):
      bad.insert(0,"experiment",exp)
      bad["elapsed_h"]=bad["elapsed time in s"]/3600
      rows.append(bad)
out=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
out.to_csv(ROOT/"artifacts"/"pressure_outlier_rows.csv",index=False)
if len(out):
 print(out.groupby("experiment").agg(rows=("elapsed_h","size"),first_h=("elapsed_h","min"),last_h=("elapsed_h","max"),pmin=("pressure in bar abs","min"),pmax=("pressure in bar abs","max")).to_string())
else:
 print("no outliers")
