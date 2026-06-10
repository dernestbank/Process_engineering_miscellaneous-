from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
PROC=ROOT/"data"/"processed"
ART=ROOT/"artifacts"

F=96485.33212  # C/mol e-
M_H2=0.00201588  # kg/mol
KWH_PER_KG_PER_V = 2*F/(3.6e6*M_H2)

p3=pd.read_csv(PROC/"polarization_3Acm2_by_cycle.csv")
rows=[]
for exp,g in p3.groupby("experiment"):
    g=g.sort_values("elapsed_h")
    for label,row in [("first",g.iloc[0]),("last",g.iloc[-1])]:
        v=float(row["voltage_V"])
        rows.append({
            "experiment":exp,
            "point":label,
            "elapsed_h":float(row["elapsed_h"]),
            "current_density_A_cm2":float(row["current_density_A_cm2"]),
            "cell_voltage_V":v,
            "ideal_faradic_cell_electricity_kWh_per_kg_H2":v*KWH_PER_KG_PER_V,
        })
out=pd.DataFrame(rows)
out.to_csv(ART/"cell_energy_proxy_3Acm2.csv",index=False)

summary=[]
for exp,g in out.groupby("experiment"):
    a=g[g.point.eq("first")].iloc[0]
    b=g[g.point.eq("last")].iloc[0]
    summary.append({
        "experiment":exp,
        "first_voltage_V":a.cell_voltage_V,
        "last_voltage_V":b.cell_voltage_V,
        "delta_voltage_mV":1000*(b.cell_voltage_V-a.cell_voltage_V),
        "first_cell_proxy_kWh_per_kg":a.ideal_faradic_cell_electricity_kWh_per_kg_H2,
        "last_cell_proxy_kWh_per_kg":b.ideal_faradic_cell_electricity_kWh_per_kg_H2,
        "delta_cell_proxy_kWh_per_kg":b.ideal_faradic_cell_electricity_kWh_per_kg_H2-a.ideal_faradic_cell_electricity_kWh_per_kg_H2,
    })
summary=pd.DataFrame(summary)
summary.to_csv(ART/"cell_energy_proxy_summary.csv",index=False)

print(f"kWh/kg per volt factor={KWH_PER_KG_PER_V:.6f}")
print(f"10 mV corresponds to {0.010*KWH_PER_KG_PER_V:.4f} kWh/kg H2 cell-only ideal Faradaic proxy")
print(summary.to_string(index=False))
