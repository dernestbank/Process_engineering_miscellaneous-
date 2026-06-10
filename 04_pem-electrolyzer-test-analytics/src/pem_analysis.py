from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import math
import numpy as np
import pandas as pd

ACTIVE_AREA_CM2 = 4.0
MODEL_J_MIN = 0.05
MODEL_J_MAX = 3.05
MODEL_V_MIN = 1.30
MODEL_V_MAX = 2.50

@dataclass
class LinearFit:
    coefficients: np.ndarray
    columns: tuple[str, ...]
    rmse: float
    mae: float
    r2: float
    n: int

def current_density_a_cm2(current_ma: pd.Series | np.ndarray | float, area_cm2: float = ACTIVE_AREA_CM2):
    if area_cm2 <= 0:
        raise ValueError("active area must be positive")
    return np.asarray(current_ma, dtype=float) / 1000.0 / area_cm2

def validate_polarization_frame(df: pd.DataFrame) -> None:
    required = {
        "experiment", "measurement_type_counter", "elapsed_h",
        "current_density_A_cm2", "voltage_V",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"missing required columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("polarization dataframe is empty")
    if not np.isfinite(df["current_density_A_cm2"]).all():
        raise ValueError("non-finite current density")
    if not np.isfinite(df["voltage_V"]).all():
        raise ValueError("non-finite voltage")

def model_filter(df: pd.DataFrame) -> pd.Series:
    validate_polarization_frame(df)
    return (
        df["current_density_A_cm2"].between(MODEL_J_MIN, MODEL_J_MAX)
        & df["voltage_V"].between(MODEL_V_MIN, MODEL_V_MAX)
    )

def design_matrix(df: pd.DataFrame) -> tuple[np.ndarray, tuple[str, ...]]:
    j = df["current_density_A_cm2"].to_numpy(dtype=float)
    t = df["elapsed_h"].to_numpy(dtype=float) / 1000.0
    if np.any(j <= 0):
        raise ValueError("current density must be > 0 for log term")
    X = np.column_stack([
        np.ones(len(df)),
        np.log(j),
        j,
        t,
        j * t,
    ])
    return X, ("intercept", "ln_j", "j", "time_kh", "j_x_time_kh")

def fit_linear_model(df: pd.DataFrame) -> LinearFit:
    validate_polarization_frame(df)
    X, cols = design_matrix(df)
    y = df["voltage_V"].to_numpy(dtype=float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    resid = y - pred
    sse = float(np.sum(resid**2))
    sst = float(np.sum((y - y.mean())**2))
    return LinearFit(
        coefficients=beta,
        columns=cols,
        rmse=float(np.sqrt(np.mean(resid**2))),
        mae=float(np.mean(np.abs(resid))),
        r2=float(1 - sse/sst) if sst > 0 else float("nan"),
        n=len(y),
    )

def predict(df: pd.DataFrame, fit: LinearFit) -> np.ndarray:
    X, cols = design_matrix(df)
    if cols != fit.columns:
        raise ValueError("design-matrix columns do not match fit")
    return X @ fit.coefficients

def regression_metrics(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    y = np.asarray(y, dtype=float)
    pred = np.asarray(pred, dtype=float)
    if y.shape != pred.shape or y.size == 0:
        raise ValueError("metric arrays must be same nonzero shape")
    resid = y - pred
    sse = float(np.sum(resid**2))
    sst = float(np.sum((y-y.mean())**2))
    return {
        "n": int(y.size),
        "mae_V": float(np.mean(np.abs(resid))),
        "rmse_V": float(np.sqrt(np.mean(resid**2))),
        "max_abs_error_V": float(np.max(np.abs(resid))),
        "r2": float(1-sse/sst) if sst > 0 else float("nan"),
        "bias_V": float(np.mean(pred-y)),
    }

def cycle_split(df: pd.DataFrame, n_test_cycles: int = 4) -> tuple[pd.DataFrame, pd.DataFrame]:
    validate_polarization_frame(df)
    cycles = sorted(pd.to_numeric(df["measurement_type_counter"], errors="raise").astype(int).unique())
    if len(cycles) <= n_test_cycles:
        raise ValueError("not enough cycles for requested holdout")
    test_cycles = set(cycles[-n_test_cycles:])
    train = df[~df["measurement_type_counter"].astype(int).isin(test_cycles)].copy()
    test = df[df["measurement_type_counter"].astype(int).isin(test_cycles)].copy()
    if set(train["measurement_type_counter"]) & set(test["measurement_type_counter"]):
        raise AssertionError("cycle leakage detected")
    return train, test

def bootstrap_test_mae(train: pd.DataFrame, test: pd.DataFrame, n_boot: int = 300, seed: int = 20260829) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    cycles = np.array(sorted(train["measurement_type_counter"].astype(int).unique()))
    maes = []
    for _ in range(n_boot):
        sampled = rng.choice(cycles, size=len(cycles), replace=True)
        parts = []
        for new_i, c in enumerate(sampled):
            g = train[train["measurement_type_counter"].astype(int).eq(int(c))].copy()
            # Give duplicate sampled cycles unique IDs only for bookkeeping; model does not use counter.
            g["_boot_cycle"] = new_i
            parts.append(g)
        boot = pd.concat(parts, ignore_index=True)
        f = fit_linear_model(boot)
        p = predict(test, f)
        maes.append(float(np.mean(np.abs(test["voltage_V"].to_numpy()-p))))
    q = np.quantile(maes, [0.025,0.5,0.975])
    return {
        "bootstrap_n": int(n_boot),
        "test_mae_p2p5_V": float(q[0]),
        "test_mae_median_V": float(q[1]),
        "test_mae_p97p5_V": float(q[2]),
    }

def md5_file(path: str | Path, chunksize: int = 1024*1024) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunksize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def load_profile(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
