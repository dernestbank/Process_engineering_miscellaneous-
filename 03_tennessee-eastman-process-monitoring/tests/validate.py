from pathlib import Path
import json, sys, numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src')); import analyze_tep as m
tr=m.load_train(); normal=m.load_test(0); assert tr.shape==(500,52); assert normal.shape==(960,52)
s,p,t2lim,spelim=m.fit(tr,normal[:480]);
for fid in [0,1,4,6]:
 x=m.load_test(fid); t2,spe,alarm,c=m.stats(x,s,p,t2lim,spelim); assert x.shape==(960,52); assert np.isfinite(t2).all() and np.isfinite(spe).all()
try: m.stats(np.zeros((5,51)),s,p,t2lim,spelim); raise AssertionError('bad shape accepted')
except ValueError: pass
r=json.loads((ROOT/'artifacts'/'results.json').read_text()); md={row['fault']:row for row in r['metrics']}; assert md[0]['post_alarm_rate']<0.05; assert all(md[f]['post_alarm_rate']>0.99 for f in [1,4,6]); assert md[1]['pre_alarm_rate']<0.05
print('VALIDATION PASS: 6 checks incl. dimensions, finite statistics, malformed-input rejection, held-out normal alarm sanity, and strong post-fault detection for faults 1/4/6')
