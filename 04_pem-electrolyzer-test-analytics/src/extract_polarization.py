from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/"data"/"processed"/"pol_geis_rows.csv"
OUT=ROOT/"data"/"processed"/"polarization_points.csv"

df=pd.read_csv(IN)
required={"experiment","elapsed time in s","I in mA","E in V","freq in Hz","measurement_type_counter"}
missing=required-set(df.columns)
if missing:
    raise ValueError(f"missing columns: {sorted(missing)}")

rows=[]
for (exp,counter),pol in df.groupby(["experiment","measurement_type_counter"],sort=True):
    pol=pol.sort_values("elapsed time in s").copy()
    cc=pol[pol["freq in Hz"].isna() | (pol["freq in Hz"]==0)]
    geis=pol[pol["freq in Hz"].notna() & (pol["freq in Hz"]>0)].copy()
    if geis.empty:
        continue
    geis=geis.sort_values("elapsed time in s").reset_index(drop=True)
    diffs=geis["elapsed time in s"].diff()
    large=diffs[diffs>10]
    thresh=max(10,float(large.min())*0.8) if not large.empty else 30.0
    splits=diffs[diffs>thresh].index.tolist()
    blocks=[]
    prev=0
    for sp in splits:
        blocks.append(geis.iloc[prev:sp])
        prev=sp
    blocks.append(geis.iloc[prev:])
    for step,blk in enumerate(blocks[:17],start=1):
        if blk.empty: continue
        t0=float(blk["elapsed time in s"].iloc[0])
        cc_before=cc[cc["elapsed time in s"]<t0].tail(20)
        if cc_before.empty: continue
        rows.append({
            "experiment":exp,
            "measurement_type_counter":int(counter),
            "step":step,
            "elapsed_h":float(cc_before["elapsed time in s"].mean()/3600.0),
            "current_mA":float(cc_before["I in mA"].mean()),
            "current_density_A_cm2":float(cc_before["I in mA"].mean()/1000.0/4.0),
            "voltage_V":float(cc_before["E in V"].mean()),
            "mean_temp_degC":float(cc_before["Temp in degC"].mean()),
            "mean_pressure_bar_abs":float(cc_before["pressure in bar abs"].mean()),
            "geis_block_points":int(len(blk)),
            "block_gap_threshold_s":float(thresh),
        })

out=pd.DataFrame(rows).sort_values(["experiment","measurement_type_counter","step"])
out.to_csv(OUT,index=False)

summary=out.groupby("experiment").agg(
    curves=("measurement_type_counter","nunique"),
    points=("step","count"),
    current_density_min=("current_density_A_cm2","min"),
    current_density_max=("current_density_A_cm2","max"),
    voltage_min=("voltage_V","min"),
    voltage_max=("voltage_V","max"),
    elapsed_min_h=("elapsed_h","min"),
    elapsed_max_h=("elapsed_h","max"),
).reset_index()
summary.to_csv(ROOT/"artifacts"/"polarization_extract_summary.csv",index=False)

# Author-method reconciliation: all experiments should expose 16 POL_GEIS curves.
if not (summary["curves"]==16).all():
    raise AssertionError(summary.to_string(index=False))
if not np.isfinite(out[["current_density_A_cm2","voltage_V"]].to_numpy()).all():
    raise AssertionError("non-finite polarization point")
print(summary.to_string(index=False))
print(f"polarization_points={len(out)}")
