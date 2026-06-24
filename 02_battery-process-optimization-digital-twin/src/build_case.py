from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data'/'synthetic_battery_process.csv'; ART=ROOT/'artifacts'; FIG=ROOT/'figures'; ART.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True); SEED=260829

def generate(n=480,seed=SEED):
 rng=np.random.default_rng(seed); coating=rng.normal(100,3,n); oven=rng.normal(120,4,n); line=rng.normal(18,1.8,n); cal_gap=rng.normal(82,1.8,n); tension=rng.normal(22,2.2,n)
 defect_latent=0.65+0.030*(coating-100)**2+0.018*(oven-122)**2+0.040*(line-17)**2+0.055*(cal_gap-82)**2+0.022*(tension-22)**2+0.018*(oven-122)*(line-17)
 defect=np.clip(defect_latent+rng.normal(0,0.18,n),0.05,None); yield_pct=np.clip(100-defect,90,99.95); thickness=cal_gap+rng.normal(0,0.65,n)
 defect_type=np.where(abs(thickness-82)>2,'Thickness OOS',np.where(oven<114,'Under-dry',np.where(tension>26,'Edge/Slit',np.where(line>21,'Coating streak','Other'))))
 return pd.DataFrame({'lot':np.arange(1,n+1),'coating_um':coating,'oven_C':oven,'line_m_min':line,'calender_gap_um':cal_gap,'tension_N':tension,'thickness_um':thickness,'defect_pct':defect,'yield_pct':yield_pct,'defect_type':defect_type})

def fit_quadratic(df):
 cols=['coating_um','oven_C','line_m_min','calender_gap_um','tension_N']; centers=np.array([100,122,17,82,22],float); X0=df[cols].to_numpy()-centers; names=['intercept']+cols+[c+'^2' for c in cols]+['oven_x_line']; X=np.column_stack([np.ones(len(df)),X0,X0**2,X0[:,1]*X0[:,2]]); y=df.defect_pct.to_numpy(); beta=np.linalg.lstsq(X,y,rcond=None)[0]; pred=X@beta; r2=1-float(np.sum((y-pred)**2))/float(np.sum((y-y.mean())**2)); return dict(zip(names,beta)),pred,r2

def capability(x,lsl=80,usl=84):
 x=np.asarray(x,float); mean=x.mean(); sd=x.std(ddof=1); cp=(usl-lsl)/(6*sd); cpk=min((usl-mean)/(3*sd),(mean-lsl)/(3*sd)); return mean,sd,cp,cpk

def run():
 df=generate(); df.to_csv(RAW,index=False); coef,pred,r2=fit_quadratic(df); mean,sd,cp,cpk=capability(df.thickness_um); center=df.yield_pct.mean(); sigma=df.yield_pct.std(ddof=1); ucl=center+3*sigma; lcl=center-3*sigma; out=int(((df.yield_pct>ucl)|(df.yield_pct<lcl)).sum())
 pareto=df.defect_type.value_counts().rename_axis('defect_type').reset_index(name='count'); pareto['share_pct']=100*pareto['count']/len(df); pareto.to_csv(ART/'defect_pareto.csv',index=False)
 grid=[]
 for oven in [118,120,122,124,126]:
  for line in [15,16,17,18,19]:
   row=pd.DataFrame({'coating_um':[100.0],'oven_C':[oven],'line_m_min':[line],'calender_gap_um':[82.0],'tension_N':[22.0]}); X0=row.to_numpy()-np.array([100,122,17,82,22]); X=np.column_stack([np.ones(1),X0,X0**2,X0[:,1]*X0[:,2]]); grid.append((oven,line,float((X@np.array(list(coef.values())))[0])))
 gw=pd.DataFrame(grid,columns=['oven_C','line_m_min','predicted_defect_pct']); gw['recommended']=gw.predicted_defect_pct<=1.0; gw.to_csv(ART/'operating_window.csv',index=False)
 metrics={'n_lots':len(df),'mean_yield_pct':float(center),'model_r2':float(r2),'thickness_mean_um':float(mean),'thickness_sd_um':float(sd),'Cp':float(cp),'Cpk':float(cpk),'yield_3sigma_LCL_pct':float(lcl),'yield_3sigma_UCL_pct':float(ucl),'yield_points_outside_3sigma':out,'recommended_grid_points':int(gw.recommended.sum()),'grid_points':len(gw),'seed':SEED}; (ART/'metrics.json').write_text(json.dumps(metrics,indent=2)); pd.DataFrame({'term':list(coef),'coefficient':list(coef.values())}).to_csv(ART/'quadratic_model_coefficients.csv',index=False)
 fig,ax=plt.subplots(figsize=(9,5)); sc=ax.scatter(df.oven_C,df.line_m_min,c=df.defect_pct,s=18); ax.set_xlabel('Drying oven temperature (°C)'); ax.set_ylabel('Line speed (m/min)'); ax.set_title('Synthetic battery coating case: defect response across operating space'); fig.colorbar(sc,ax=ax,label='Synthetic defect rate (%)'); fig.tight_layout(); fig.savefig(FIG/'process_window.png',dpi=160); plt.close(fig)
 fig,ax=plt.subplots(figsize=(10,4)); ax.plot(df.lot,df.yield_pct,linewidth=.7); ax.axhline(center); ax.axhline(ucl,linestyle='--'); ax.axhline(lcl,linestyle='--'); ax.set_xlabel('Synthetic lot'); ax.set_ylabel('Yield (%)'); ax.set_title('Yield control chart — synthetic manufacturing case'); fig.tight_layout(); fig.savefig(FIG/'yield_control_chart.png',dpi=160); plt.close(fig); return metrics
if __name__=='__main__': print(json.dumps(run(),indent=2))
