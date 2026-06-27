import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build_case import generate, fit_quadratic, capability

def test_reproducible_generation():
    a=generate(20,123); b=generate(20,123); pd.testing.assert_frame_equal(a,b)

def test_physical_ranges():
    d=generate(); assert (d.yield_pct.between(90,100)).all(); assert (d.defect_pct>0).all(); assert (d.thickness_um>0).all()

def test_model_recovers_signal():
    d=generate(); _,_,r2=fit_quadratic(d); assert r2>0.90

def test_optimum_better_than_bad_corner():
    d=generate(10000,42); coef,_,_=fit_quadratic(d); b=np.array(list(coef.values()))
    def pred(v):
        x=np.array(v)-np.array([100,122,17,82,22]); X=np.r_[1,x,x*x,x[1]*x[2]]; return float(X@b)
    assert pred([100,122,17,82,22]) < pred([106,112,22,87,30])

def test_capability_formula_reconciliation():
    x=np.array([81,82,83],float); mean,sd,cp,cpk=capability(x,80,84); assert mean==82; assert np.isclose(sd,1); assert np.isclose(cp,4/6); assert np.isclose(cpk,2/3)

def test_invalid_zero_variance_capability_is_not_finite():
    with np.errstate(divide='ignore',invalid='ignore'):
        _,sd,cp,cpk=capability([82,82,82],80,84)
    assert sd==0 and not np.isfinite(cp) and not np.isfinite(cpk)
