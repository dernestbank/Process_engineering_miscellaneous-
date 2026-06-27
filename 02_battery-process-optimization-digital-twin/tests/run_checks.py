import sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from build_case import generate,fit_quadratic,capability
checks=[]
def ok(name,cond):
 assert cond,name; checks.append(name)
a=generate(20,123); b=generate(20,123); pd.testing.assert_frame_equal(a,b); checks.append('deterministic synthetic generation')
d=generate(); ok('physical response ranges',bool(d.yield_pct.between(90,100).all() and (d.defect_pct>0).all() and (d.thickness_um>0).all()))
coef,_,r2=fit_quadratic(d); ok('quadratic signal recovery R2 > 0.90',r2>0.90)
beta=np.array(list(coef.values()))
def pred(v):
 x=np.array(v)-np.array([100,122,17,82,22]); return float(np.r_[1,x,x*x,x[1]*x[2]]@beta)
ok('center better than adverse corner',pred([100,122,17,82,22])<pred([106,112,22,87,30]))
mean,sd,cp,cpk=capability([81,82,83],80,84); ok('capability formula reconciliation',mean==82 and np.isclose(sd,1) and np.isclose(cp,4/6) and np.isclose(cpk,2/3))
with np.errstate(divide='ignore',invalid='ignore'):
 _,sd0,cp0,cpk0=capability([82,82,82],80,84)
ok('zero-variance negative case is nonfinite',sd0==0 and not np.isfinite(cp0) and not np.isfinite(cpk0))
print(f'{len(checks)}/{len(checks)} checks passed')
for c in checks: print('PASS',c)
