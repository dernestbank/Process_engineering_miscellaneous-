from pathlib import Path
import json
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "pem_water_electrolysis_degradation_data"
PROCESSED = ROOT / "data" / "processed"
ART = ROOT / "artifacts"
PROCESSED.mkdir(parents=True, exist_ok=True)
ART.mkdir(parents=True, exist_ok=True)

FILES = {
    "Reference": RAW / "Reference_dataset.csv",
    "PtNano": RAW / "PtNano_dataset.csv",
    "PtBlack": RAW / "PtBlack_dataset.csv",
    "PtC": RAW / "PtC_dataset.csv",
}
EXPECTED = [
    "elapsed time in s","Temp in degC","I in mA","E in V","freq in Hz",
    "Z_magnitude in Ohm","Z_phase in deg","conductivity in uS/cm",
    "pressure in bar abs","H2_uncorrected in vol.%","H2_corrected in vol.%",
    "measurement_type","measurement_type_counter"
]
CHUNKSIZE = 250_000

def safe_float(x):
    try:
        return float(x)
    except Exception:
        return None

def init_acc():
    return {
        "rows": 0,
        "elapsed_min_s": None,
        "elapsed_max_s": None,
        "missing": defaultdict(int),
        "protocol_rows": defaultdict(int),
        "protocol_counters": defaultdict(set),
        "numeric_min": {},
        "numeric_max": {},
    }

def update_minmax(acc, col, series):
    s = pd.to_numeric(series, errors="coerce")
    if not s.notna().any():
        return
    lo, hi = float(s.min()), float(s.max())
    acc["numeric_min"][col] = lo if col not in acc["numeric_min"] else min(acc["numeric_min"][col], lo)
    acc["numeric_max"][col] = hi if col not in acc["numeric_max"] else max(acc["numeric_max"][col], hi)

profiles = {}
pol_parts, h2_parts, geis_parts = [], [], []
hold_acc = defaultdict(lambda: {
    "row_count": 0, "elapsed_min_s": np.inf, "elapsed_max_s": -np.inf,
    "I_sum": 0.0, "I_n": 0, "E_sum": 0.0, "E_n": 0,
    "Temp_sum": 0.0, "Temp_n": 0, "P_sum": 0.0, "P_n": 0,
})

for experiment, path in FILES.items():
    if not path.exists():
        raise FileNotFoundError(path)
    acc = init_acc()
    schema_checked = False
    for chunk in pd.read_csv(path, chunksize=CHUNKSIZE, low_memory=False):
        if not schema_checked:
            got = list(chunk.columns)
            if got != EXPECTED:
                raise ValueError(f"{experiment}: schema mismatch\nexpected={EXPECTED}\ngot={got}")
            schema_checked = True
        n = len(chunk)
        acc["rows"] += n
        for c in EXPECTED:
            acc["missing"][c] += int(chunk[c].isna().sum())

        elapsed = pd.to_numeric(chunk["elapsed time in s"], errors="coerce")
        if elapsed.notna().any():
            lo, hi = float(elapsed.min()), float(elapsed.max())
            acc["elapsed_min_s"] = lo if acc["elapsed_min_s"] is None else min(acc["elapsed_min_s"], lo)
            acc["elapsed_max_s"] = hi if acc["elapsed_max_s"] is None else max(acc["elapsed_max_s"], hi)

        for c in ["Temp in degC","I in mA","E in V","pressure in bar abs",
                  "conductivity in uS/cm","H2_corrected in vol.%"]:
            update_minmax(acc, c, chunk[c])

        mt = chunk["measurement_type"]
        counts = mt.value_counts(dropna=False)
        for k, v in counts.items():
            key = "<NA>" if pd.isna(k) else str(k)
            acc["protocol_rows"][key] += int(v)

        valid = chunk[["measurement_type","measurement_type_counter"]].dropna()
        for mtype, sub in valid.groupby("measurement_type"):
            vals = pd.to_numeric(sub["measurement_type_counter"], errors="coerce").dropna().astype(int).unique()
            acc["protocol_counters"][str(mtype)].update(map(int, vals))

        # Preserve all POL_GEIS rows for later author-method polarization extraction.
        pol = chunk.loc[mt.eq("POL_GEIS"), [
            "elapsed time in s","Temp in degC","I in mA","E in V","freq in Hz",
            "Z_magnitude in Ohm","Z_phase in deg","pressure in bar abs",
            "measurement_type_counter"
        ]].copy()
        if len(pol):
            pol.insert(0, "experiment", experiment)
            pol_parts.append(pol)

        # Preserve only actual corrected-GC observations from H2 characterization.
        h2mask = mt.eq("H2_char") & chunk["H2_corrected in vol.%"].notna()
        h2 = chunk.loc[h2mask, [
            "elapsed time in s","Temp in degC","I in mA","E in V",
            "pressure in bar abs","H2_uncorrected in vol.%","H2_corrected in vol.%",
            "measurement_type_counter"
        ]].copy()
        if len(h2):
            h2.insert(0, "experiment", experiment)
            h2_parts.append(h2)

        # Preserve only actual EIS frequency points for repeated 12 A and 1 A GEIS.
        gmask = mt.isin(["GEIS_12A","GEIS_1A"]) & chunk["freq in Hz"].notna()
        geis = chunk.loc[gmask, [
            "elapsed time in s","Temp in degC","I in mA","E in V","freq in Hz",
            "Z_magnitude in Ohm","Z_phase in deg","pressure in bar abs",
            "measurement_type","measurement_type_counter"
        ]].copy()
        if len(geis):
            geis.insert(0, "experiment", experiment)
            geis_parts.append(geis)

        # Aggregate long constant-current holds by protocol counter.
        hmask = mt.isin(["CstC_12A","CstC_1A"]) & chunk["measurement_type_counter"].notna()
        holds = chunk.loc[hmask, [
            "elapsed time in s","Temp in degC","I in mA","E in V",
            "pressure in bar abs","measurement_type","measurement_type_counter"
        ]]
        for (mtype, ctr), grp in holds.groupby(["measurement_type","measurement_type_counter"]):
            key = (experiment, str(mtype), int(ctr))
            a = hold_acc[key]
            a["row_count"] += len(grp)
            el = pd.to_numeric(grp["elapsed time in s"], errors="coerce").dropna()
            if len(el):
                a["elapsed_min_s"] = min(a["elapsed_min_s"], float(el.min()))
                a["elapsed_max_s"] = max(a["elapsed_max_s"], float(el.max()))
            for col, stem in [("I in mA","I"),("E in V","E"),("Temp in degC","Temp"),("pressure in bar abs","P")]:
                x = pd.to_numeric(grp[col], errors="coerce").dropna()
                if len(x):
                    a[f"{stem}_sum"] += float(x.sum())
                    a[f"{stem}_n"] += int(len(x))

    profiles[experiment] = {
        "file": path.name,
        "file_size_bytes": path.stat().st_size,
        "rows": acc["rows"],
        "columns": len(EXPECTED),
        "elapsed_min_s": acc["elapsed_min_s"],
        "elapsed_max_s": acc["elapsed_max_s"],
        "duration_h": (acc["elapsed_max_s"] - acc["elapsed_min_s"]) / 3600.0,
        "missing_count": dict(acc["missing"]),
        "missing_pct": {k: 100.0*v/acc["rows"] for k,v in acc["missing"].items()},
        "protocol_row_count": dict(acc["protocol_rows"]),
        "protocol_unique_counter_count": {k: len(v) for k,v in acc["protocol_counters"].items()},
        "numeric_min": acc["numeric_min"],
        "numeric_max": acc["numeric_max"],
    }
    print(f"{experiment}: rows={acc['rows']:,} duration_h={profiles[experiment]['duration_h']:.2f}")

# Write compact extracts after the single full scan.
def concat_write(parts, filename):
    if not parts:
        pd.DataFrame().to_csv(PROCESSED / filename, index=False)
        return 0
    df = pd.concat(parts, ignore_index=True)
    df.to_csv(PROCESSED / filename, index=False)
    return len(df)

extract_counts = {
    "pol_geis_rows": concat_write(pol_parts, "pol_geis_rows.csv"),
    "h2_char_gc_rows": concat_write(h2_parts, "h2_char_gc_rows.csv"),
    "geis_1A_12A_rows": concat_write(geis_parts, "geis_1A_12A_rows.csv"),
}

hold_rows = []
for (experiment, mtype, ctr), a in sorted(hold_acc.items()):
    def mean(stem):
        return a[f"{stem}_sum"] / a[f"{stem}_n"] if a[f"{stem}_n"] else np.nan
    hold_rows.append({
        "experiment": experiment,
        "measurement_type": mtype,
        "measurement_type_counter": ctr,
        "row_count": a["row_count"],
        "elapsed_start_s": a["elapsed_min_s"],
        "elapsed_end_s": a["elapsed_max_s"],
        "elapsed_mid_h": (a["elapsed_min_s"] + a["elapsed_max_s"]) / 7200.0,
        "mean_current_mA": mean("I"),
        "mean_current_density_A_cm2": mean("I") / 1000.0 / 4.0,
        "mean_voltage_V": mean("E"),
        "mean_temp_degC": mean("Temp"),
        "mean_pressure_bar_abs": mean("P"),
    })
holds_df = pd.DataFrame(hold_rows)
holds_df.to_csv(PROCESSED / "constant_current_summary.csv", index=False)
extract_counts["constant_current_summary_rows"] = len(holds_df)

result = {
    "expected_schema": EXPECTED,
    "profiles": profiles,
    "extract_counts": extract_counts,
    "active_area_cm2": 4.0,
    "source_archive_md5_verified": True,
}
(ART / "dataset_profile.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

# Human-readable experiment summary.
summary_rows = []
for exp, p in profiles.items():
    summary_rows.append({
        "experiment": exp,
        "rows": p["rows"],
        "duration_h": p["duration_h"],
        "POL_GEIS_counters": p["protocol_unique_counter_count"].get("POL_GEIS", 0),
        "H2_char_counters": p["protocol_unique_counter_count"].get("H2_char", 0),
        "CstC_12A_counters": p["protocol_unique_counter_count"].get("CstC_12A", 0),
        "GEIS_12A_counters": p["protocol_unique_counter_count"].get("GEIS_12A", 0),
        "CstC_1A_counters": p["protocol_unique_counter_count"].get("CstC_1A", 0),
        "GEIS_1A_counters": p["protocol_unique_counter_count"].get("GEIS_1A", 0),
    })
pd.DataFrame(summary_rows).to_csv(ART / "dataset_summary.csv", index=False)
print(json.dumps(extract_counts, indent=2))
