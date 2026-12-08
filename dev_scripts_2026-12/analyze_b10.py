
import os, numpy as np, pandas as pd, subprocess, sys
os.chdir(os.path.expanduser("~/HexaborideStudy/analysis"))
subprocess.run([sys.executable,"make_summary.py",os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple"),
                os.path.expanduser("~/.claude-science-scratch/summary_all_with_B10.csv"),"--all"],check=True,capture_output=True)
s=pd.read_csv(os.path.expanduser("~/.claude-science-scratch/summary_all_with_B10.csv"))
print(len(s), s.material.nunique())
old=pd.read_csv(os.path.expanduser("~/HexaborideStudy_backup_pre_parche_2026-12-01/summary_old_B10.csv")) if os.path.exists(os.path.expanduser("~/HexaborideStudy_backup_pre_parche_2026-12-01/summary_old_B10.csv")) else None
NA=6.02214e23
dens={'CaB6_B10':2.3287,'SrB6_B10':3.3126,'BaB6_B10':4.1786}
M={'CaB6_B10':40.078+60.078,'SrB6_B10':87.62+60.078,'BaB6_B10':137.327+60.078}
rows=[]
for m in dens:
    f=s[(s.material==m)&(s.geometry=="FilmSlab")].sort_values("thickness_um")
    nB10=6*dens[m]*NA/M[m]
    t=f.thickness_um.values*1e-4; k=f.n_captured.values; N=f.n_events.values
    # fit sigma_eff by minimizing chi2 with binomial errors
    def chi2(sig):
        P=1-np.exp(-nB10*sig*1e-24*t); e=np.sqrt(np.maximum(P*(1-P),1e-12)/N); return np.sum(((k/N-P)/e)**2)
    sg=np.linspace(3600,4100,5001); c2=np.array([chi2(x) for x in sg]); i=c2.argmin()
    ok=sg[c2<=c2[i]+1]; 
    P3=1-np.exp(-nB10*3840e-24*3e-4); P3f=1-np.exp(-nB10*sg[i]*1e-24*3e-4)
    r3=f[f.thickness_um==3.0].iloc[0]
    rows.append(dict(material=m,nB10=nB10,sigma_fit=sg[i],sig_lo=ok.min(),sig_hi=ok.max(),chi2=c2[i],ndf=len(t)-1,
        cap3_sim_pct=100*r3.capture_prob,cap3_err=100*r3.capture_err,cap3_analytic3840_pct=100*P3,cap3_analytic_fit_pct=100*P3f))
print(pd.DataFrame(rows).round(4).to_string())
for g,col in [("FilmOnSi","products_to_sensor_per_neutron"),("PracticalPIN","pin_eff_gt100keV")]:
    print(g)
    for m in ['CaB6_B10','SrB6_B10','BaB6_B10']:
        f=s[(s.material==m)&(s.geometry==g)].dropna(subset=[col]).set_index("thickness_um")
        pk=f[col].idxmax(); 
        v3=f.loc[3.0,col]
        pl=f[f.index>=4][col].mean() if g=="PracticalPIN" else np.nan
        print(m,"at3um %.3f%%"%(100*v3),"max %.3f%% at %.1f um"%(100*f[col].max(),pk),"plateau4-10 %.3f%%"%(100*pl) if g=="PracticalPIN" else "")
