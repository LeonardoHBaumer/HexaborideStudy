
import numpy as np, pandas as pd, sys, os
from scipy.optimize import least_squares, minimize_scalar
exec(open('modelo_analitico_v4.py').read())
MATS_UND=['CaB6','SrB6','BaB6','CaB6_B10','SrB6_B10','BaB6_B10']
def binerr(k,n): 
    p=k/n; return np.sqrt(max(p*(1-p),1e-12)/n)
def wmean(v,e):
    v=np.asarray(v,float); e=np.asarray(e,float); w=1/np.maximum(e,1e-12)**2
    return float((w*v).sum()/w.sum()), float(1/np.sqrt(w.sum()))
# ---------------- 1. Beer-Lambert
def beer_lambert(S, mats=MATS_UND, tmax=200):
    d=S[(S.geometry=='FilmSlab')&S.material.isin(mats)&(S.thickness_um<=tmax)].copy()
    d['n10']=[comp(m)['n10'] for m in d.material]
    err=np.sqrt(np.maximum(d.capture_prob*(1-d.capture_prob),1e-9)/d.n_events)
    def res(p):
        mod=1-np.exp(-d.n10.values*p[0]*1e-24*d.thickness_um.values*1e-4)
        return (d.capture_prob.values-mod)/np.maximum(err.values,1e-6)
    r=least_squares(res,[3860.0]); J=r.jac; cov=np.linalg.inv(J.T@J); chi2=float((r.fun**2).sum())
    return dict(sigma_b=float(r.x[0]),err_b=float(np.sqrt(cov[0,0])),chi2=chi2,ndf=len(d)-1)
def beer_obs_pred(S,sig_b,mats=MATS_UND):
    rows=[]
    for m in mats:
        d=S[(S.geometry=='FilmSlab')&(S.material==m)]; n10=comp(m)['n10']
        pred=1-np.exp(-n10*sig_b*1e-24*d.thickness_um*1e-4)
        for lab,lo,hi in (('<1 um',0,0.99),('1-10 um',1,10),('12-30 um',12,30),('>=40 um',40,200)):
            k=(d.thickness_um>=lo)&(d.thickness_um<=hi)
            if k.sum()==0: continue
            r=d.capture_prob[k]/pred[k]; e=d.capture_err[k]/pred[k]
            v,ev=wmean(r,e); rows.append(dict(material=m,range=lab,obs_over_pred=v,err=ev,n=int(k.sum())))
    return pd.DataFrame(rows)
# ---------------- 2. effective escape ranges
def esc_frac_model(t,R,S1):
    x=np.linspace(0,t,801); d=t-x; w=S1*np.exp(-S1*x); w=w/np.trapezoid(w,x)
    p=lambda dd: np.where(dd<R,0.5*(1-dd/R),0.0)
    return float(np.trapezoid(w*(p(x)+p(d)),x))
def fit_escape(raw,mat,species):
    c=comp(mat); S1=sig_tot(c)*1e-4
    d=raw[(raw.material==mat)&(raw.n_cap>0)]
    em=d['n_alpha_em' if species=='alpha' else 'n_li7_em'].values; es=d['n_alpha_esc' if species=='alpha' else 'n_li7_esc'].values; t=d.t.values
    def chi(R): 
        mod=np.array([esc_frac_model(tt,R,S1) for tt in t]); obs=es/em; e=np.sqrt(np.maximum(obs*(1-obs),1e-6)/em)
        return float((((obs-mod)/np.maximum(e,1e-4))**2).sum())
    r=minimize_scalar(chi,bounds=(0.5,8),method='bounded'); R0=r.x; c0=r.fun
    # 1-sigma from delta chi2 = 1 (scan)
    Rs=np.linspace(R0*0.9,R0*1.1,41); cs=np.array([chi(x) for x in Rs]); ok=Rs[cs<c0+1]
    return R0,(ok.max()-ok.min())/2 if len(ok)>1 else np.nan,c0,len(t)-1
def catima_branch_range(mat,species):
    c=comp(mat); st=Stack('alpha' if species=='alpha' else 'Li7',c['w'],c['rho'],c['bscale'])
    sel=[(E,F) for sp,E,F in PROD if sp==('alpha' if species=='alpha' else 'Li7')]
    return sum(F*st.range(E) for E,F in sel)/sum(F for E,F in sel)

# ---------------- 3. readout and PIN: Geant4 vs analytic model
def readout_table(S,mats):
    rows=[]
    for m in mats:
        d=S[(S.geometry=='FilmOnSi')&(S.material==m)]
        for _,r in d.iterrows():
            ro=r.products_to_sensor_per_neutron; e=r.products_to_sensor_err
            mod=readout_model(m,r.thickness_um)
            rows.append(dict(material=m,t_um=r.thickness_um,sim=ro,err=e,model=mod,ratio=ro/mod,ratio_err=e/mod))
    return pd.DataFrame(rows)
def pin_table(S,P,mats,theta):
    rows=[]
    for m in mats:
        d=P[P.material==m]
        for _,r in d.iterrows():
            k=r[f'n_trig_thru{theta}']; N=r.N; p=k/N; e=binerr(k,N)
            kt=r[f'n_trig{theta}']; pt=kt/N; et=binerr(kt,N)
            mod=pin_model(m,r.t,theta)
            rows.append(dict(material=m,t_um=r.t,ion_sim=p,ion_err=e,total_sim=pt,total_err=et,model=mod,ratio_ion=p/mod,ratio_err=e/mod))
    return pd.DataFrame(rows)
def plateau(df,col,errcol,lo=4,hi=10):
    out={}
    for m,g in df.groupby('material'):
        g=g[(g.t_um>=lo)&(g.t_um<=hi)]; out[m]=wmean(g[col],g[errcol])
    return out
# ---------------- 4. Li doping ratios (paired by thickness)
def paired_ratio(df,base,var,col,errcol,tlo,thi):
    a=df[df.material==base].set_index('t_um'); b=df[df.material==var].set_index('t_um')
    idx=[t for t in a.index if t in b.index and tlo<=t<=thi]
    r=(b.loc[idx,col]/a.loc[idx,col]).values
    e=r*np.sqrt((b.loc[idx,errcol]/b.loc[idx,col])**2+(a.loc[idx,errcol]/a.loc[idx,col])**2).values
    v,ev=wmean(r,e); return v-1,ev
def li_summary(tabs,model_funcs):
    rows=[]
    for enr in ('nat','B10'):
        for dose in (1,25):
            for cat in ('Ca','Sr','Ba'):
                base=f'{cat}B6'+('_B10' if enr=='B10' else ''); var=base+f'_Li{dose}'
                for obs,(df,col,err,lo,hi) in tabs.items():
                    v,e=paired_ratio(df,base,var,col,err,lo,hi)
                    mf=model_funcs[obs]; ts=[t for t in df.t_um.unique() if lo<=t<=hi]
                    mod=np.mean([mf(var,t)/mf(base,t)-1 for t in ts])
                    rows.append(dict(enrichment=enr,dose_atpct=dose/ (1 if dose==1 else 10),cation=cat,observable=obs,change=100*v,err=100*e,model=100*mod))
    return pd.DataFrame(rows)
def li_aggregate(L):
    rows=[]
    for (enr,dose,obs),g in L.groupby(['enrichment','dose_atpct','observable']):
        v,e=wmean(g.change,g.err); rows.append(dict(enrichment=enr,dose_atpct=dose,observable=obs,change=v,err=e,model=float(g.model.mean())))
    return pd.DataFrame(rows)

def readout_model_band(mat,t,sa=1.0,sl=1.0):
    c=comp(mat); S=c['n10']*SIG10*1e-4
    tabs={sp:Stack(sp,c['w'],c['rho'],c['bscale']) for sp in('alpha','Li7')}
    x=np.linspace(0,t,2001); d=t-x; dens=S*np.exp(-S*x); tot=0.0
    for sp,E,F in PROD:
        R=tabs[sp].range(E)*(sa if sp=='alpha' else sl); f=np.where(d<R,0.5*(1-d/R),0.0); tot+=F*np.trapezoid(dens*f,x)
    return tot

def fit_escape2(raw,mat,species,sysfrac=0.02):
    c=comp(mat); S1=sig_tot(c)*1e-4
    d=raw[(raw.material==mat)&(raw.n_cap>0)]
    em=d['n_alpha_em' if species=='alpha' else 'n_li7_em'].values; es=d['n_alpha_esc' if species=='alpha' else 'n_li7_esc'].values; t=d.t.values
    obs=es/em; e=np.sqrt(np.maximum(obs*(1-obs),1e-6)/em); e=np.sqrt(e**2+(sysfrac*obs)**2)
    Rc=catima_branch_range(mat,'alpha' if species=='alpha' else 'Li7')
    def chi(R):
        mod=np.array([esc_frac_model(tt,R,S1) for tt in t]); return float((((obs-mod)/e)**2).sum())
    r=minimize_scalar(chi,bounds=(0.6*Rc,1.4*Rc),method='bounded'); R0=r.x; c0=r.fun
    Rs=np.linspace(R0*0.93,R0*1.07,29); cs=np.array([chi(x) for x in Rs]); ok=Rs[cs<c0+1]
    err=(ok.max()-ok.min())/2 if len(ok)>1 else np.nan
    return R0,err,c0,len(t)-1,Rc
