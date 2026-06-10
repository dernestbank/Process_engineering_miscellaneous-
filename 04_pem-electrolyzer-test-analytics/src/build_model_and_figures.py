from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from pem_analysis import (
    model_filter, cycle_split, fit_linear_model, predict,
    regression_metrics, bootstrap_test_mae
)

PROC=ROOT/"data"/"processed"
ART=ROOT/"artifacts"
FIG=ROOT/"figures"
FIG.mkdir(parents=True,exist_ok=True)

pol=pd.read_csv(PROC/"polarization_points.csv")
clean=pol[model_filter(pol)].copy()

results=[]
pred_parts=[]
for exp,g in clean.groupby("experiment"):
    train,test=cycle_split(g,n_test_cycles=4)
    fit=fit_linear_model(train)
    train_pred=predict(train,fit)
    test_pred=predict(test,fit)
    tm=regression_metrics(train["voltage_V"].to_numpy(),train_pred)
    vm=regression_metrics(test["voltage_V"].to_numpy(),test_pred)
    boot=bootstrap_test_mae(train,test,n_boot=300,seed=20260829)
    rec={
        "experiment":exp,
        "train_cycles":sorted(train["measurement_type_counter"].astype(int).unique().tolist()),
        "test_cycles":sorted(test["measurement_type_counter"].astype(int).unique().tolist()),
        "train_n":len(train),"test_n":len(test),
        "filter_j_min_A_cm2":0.05,"filter_j_max_A_cm2":3.05,
        "filter_v_min_V":1.30,"filter_v_max_V":2.50,
        "coefficients":{c:float(v) for c,v in zip(fit.columns,fit.coefficients)},
        "train_metrics":tm,"test_metrics":vm,"bootstrap_test_mae":boot,
    }
    results.append(rec)
    q=test.copy()
    q["predicted_voltage_V"]=test_pred
    q["residual_V"]=q["voltage_V"]-test_pred
    pred_parts.append(q)

pred=pd.concat(pred_parts,ignore_index=True)
pred.to_csv(ART/"heldout_model_predictions.csv",index=False)
(ART/"performance_model_results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")

# Metrics table
metric_rows=[]
for r in results:
    metric_rows.append({
        "experiment":r["experiment"],
        "train_cycles":f'{r["train_cycles"][0]}-{r["train_cycles"][-1]}',
        "test_cycles":f'{r["test_cycles"][0]}-{r["test_cycles"][-1]}',
        "test_n":r["test_n"],
        "test_MAE_mV":1000*r["test_metrics"]["mae_V"],
        "test_RMSE_mV":1000*r["test_metrics"]["rmse_V"],
        "test_max_abs_mV":1000*r["test_metrics"]["max_abs_error_V"],
        "test_R2":r["test_metrics"]["r2"],
        "test_bias_mV":1000*r["test_metrics"]["bias_V"],
        "bootstrap_MAE_p2p5_mV":1000*r["bootstrap_test_mae"]["test_mae_p2p5_V"],
        "bootstrap_MAE_median_mV":1000*r["bootstrap_test_mae"]["test_mae_median_V"],
        "bootstrap_MAE_p97p5_mV":1000*r["bootstrap_test_mae"]["test_mae_p97p5_V"],
    })
metrics=pd.DataFrame(metric_rows)
metrics.to_csv(ART/"performance_model_metrics.csv",index=False)

# Figure 1: beginning/end polarization, source-derived measured points only.
fig,ax=plt.subplots(figsize=(7.2,4.8))
for exp,g in pol.groupby("experiment"):
    first=int(g["measurement_type_counter"].min())
    last=int(g["measurement_type_counter"].max())
    gf=g[g["measurement_type_counter"].eq(first)]
    gl=g[g["measurement_type_counter"].eq(last)]
    # Exclude the isolated transition-voltage anomalies visually with the documented engineering window.
    gf=gf[model_filter(gf)]
    gl=gl[model_filter(gl)]
    line=ax.plot(gf["current_density_A_cm2"],gf["voltage_V"],marker="o",markersize=3,label=f"{exp} start")[0]
    ax.plot(gl["current_density_A_cm2"],gl["voltage_V"],marker="s",markersize=3,linestyle="--",color=line.get_color(),label=f"{exp} end")
ax.set_xlabel("Current density [A cm$^{-2}$]")
ax.set_ylabel("Cell voltage [V]")
ax.set_title("PEM electrolyzer polarization: beginning vs end of ~1,500 h test")
ax.grid(alpha=0.25)
ax.legend(ncol=2,fontsize=7)
fig.tight_layout()
fig.savefig(FIG/"polarization_begin_end.svg")
fig.savefig(FIG/"polarization_begin_end.png",dpi=180)
plt.close(fig)

# Figure 2: held-out predictions.
fig,ax=plt.subplots(figsize=(6.4,5.0))
for exp,g in pred.groupby("experiment"):
    ax.scatter(g["voltage_V"],g["predicted_voltage_V"],s=12,alpha=0.65,label=exp)
lo=min(pred["voltage_V"].min(),pred["predicted_voltage_V"].min())
hi=max(pred["voltage_V"].max(),pred["predicted_voltage_V"].max())
ax.plot([lo,hi],[lo,hi],linestyle="--",linewidth=1)
ax.set_xlabel("Measured voltage [V]")
ax.set_ylabel("Held-out predicted voltage [V]")
ax.set_title("Semi-empirical polarization model: cycles 13-16 held out")
ax.grid(alpha=0.25)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(FIG/"performance_model_heldout.svg")
fig.savefig(FIG/"performance_model_heldout.png",dpi=180)
plt.close(fig)

# Figure 3: 0.25 A/cm2 stress crossover cycle medians.
h2=pd.read_csv(PROC/"constant_current_h2_by_cycle.csv")
h2=h2[h2["measurement_type"].eq("CstC_1A")].copy()
fig,ax=plt.subplots(figsize=(7.2,4.6))
for exp,g in h2.groupby("experiment"):
    ax.plot(g["elapsed_h"],g["h2_median_vol_pct"],marker="o",markersize=2,linewidth=1,label=exp)
ax.axvline(250,linestyle="--",linewidth=1,label="~250 h run-in boundary")
ax.set_xlabel("Elapsed test time [h]")
ax.set_ylabel("Corrected H$_2$ in O$_2$ [vol.%]")
ax.set_title("Hydrogen crossover indicator at 0.25 A cm$^{-2}$ stress holds")
ax.grid(alpha=0.25)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(FIG/"h2_crossover_025Acm2.svg")
fig.savefig(FIG/"h2_crossover_025Acm2.png",dpi=180)
plt.close(fig)

# Figure 4: OCV diagnostic.
ocv=pd.read_csv(PROC/"ocv_cycle_metrics.csv")
fig,ax=plt.subplots(figsize=(7.2,4.6))
for exp,g in ocv.groupby("experiment"):
    ax.plot(g["elapsed_h"],g["time_to_1p0V_s"],linewidth=1,label=exp)
ax.set_xlabel("Elapsed test time [h]")
ax.set_ylabel("OCV decay time to 1.0 V [s]")
ax.set_title("Project-defined OCV decay diagnostic across repeated stress cycles")
ax.grid(alpha=0.25)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(FIG/"ocv_time_to_1V.svg")
fig.savefig(FIG/"ocv_time_to_1V.png",dpi=180)
plt.close(fig)

print(metrics.to_string(index=False))
print(f"model_input_rows={len(clean)}, heldout_predictions={len(pred)}")
