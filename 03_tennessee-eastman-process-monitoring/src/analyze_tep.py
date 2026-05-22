from pathlib import Path
import json, numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data'/'raw'; OUT=ROOT/'artifacts'; FIG=ROOT/'figures'; OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
def load_train(): return np.loadtxt(RAW/'d00.dat').T
def load_test(fid): return np.loadtxt(RAW/f'd{fid:02d}_te.dat')
def fit(train, calib=None, var=0.90):
 s=StandardScaler().fit(train); z=s.transform(train); p=PCA(n_components=var, svd_solver='full').fit(z)
 base=train if calib is None else calib
 zc=s.transform(base); scores=p.transform(zc); recon=p.inverse_transform(scores)
 spe=((zc-recon)**2).sum(1); eig=p.explained_variance_; t2=((scores**2)/eig).sum(1)
 return s,p,float(np.quantile(t2,.99)),float(np.quantile(spe,.99))
def stats(x,s,p,t2lim,spelim):
 z=s.transform(x); sc=p.transform(z); rec=p.inverse_transform(sc); resid=z-rec
 t2=((sc**2)/p.explained_variance_).sum(1); spe=(resid**2).sum(1); alarm=(t2>t2lim)|(spe>spelim)
 return t2,spe,alarm,resid**2

def run():
 tr=load_train(); normal=load_test(0); s,p,t2lim,spelim=fit(tr, normal[:480]); rows=[]; contributions={}
 for fid in [0,1,4,6]:
  x=load_test(fid); t2,spe,alarm,c=stats(x,s,p,t2lim,spelim)
  pre=alarm[:160].mean(); post=alarm[160:].mean(); idx=np.flatnonzero(alarm[160:]); delay=int(idx[0]) if idx.size else None
  top=(np.argsort(c[160:].mean(0))[::-1][:5]+1).astype(int); contributions[fid]=top.tolist()
  rows.append({'fault':int(fid),'pre_alarm_rate':float(pre),'post_alarm_rate':float(post),'detection_delay_samples':delay,'top_spe_variables':','.join(map(str,top))})
 pd.DataFrame(rows).to_csv(OUT/'monitoring_metrics.csv',index=False)
 meta={'n_train':len(tr),'n_features':tr.shape[1],'pca_components':int(p.n_components_),'variance_explained':float(p.explained_variance_ratio_.sum()),'t2_limit_99pct':t2lim,'spe_limit_99pct':spelim,'fault_start_sample_assumption':160,'metrics':rows}
 (OUT/'results.json').write_text(json.dumps(meta,indent=2))
 x=load_test(4); t2,spe,alarm,c=stats(x,s,p,t2lim,spelim)
 fig,ax=plt.subplots(figsize=(9,4)); ax.plot(spe,label='SPE/Q'); ax.axhline(spelim,ls='--',label='99% normal threshold'); ax.axvline(160,ls=':',label='documented fault-onset convention'); ax.set(xlabel='Sample',ylabel='SPE',title='TEP Fault 4 monitoring timeline'); ax.legend(); fig.tight_layout(); fig.savefig(FIG/'fault4_monitoring.png',dpi=180); plt.close(fig)
 print(json.dumps(meta,indent=2))
if __name__=='__main__': run()
