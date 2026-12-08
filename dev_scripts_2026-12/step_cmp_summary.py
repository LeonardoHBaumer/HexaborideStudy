
import glob, os, re, pandas as pd, numpy as np
R=os.path.expanduser("~/HexaborideStudy/NeutronCapture/build/step_cmp")
rows=[]
for d in sorted(glob.glob(R+"/*_*_*/")):
    name=os.path.basename(d.rstrip("/")); setting,mat,geom=name.split("_")
    files=glob.glob(d+"NeutronCapture_*_nt_NeutronCapture_t*.csv")
    keys=sorted(set(re.sub(r"_nt_NeutronCapture_t\d+\.csv$","",f) for f in files))
    for k in keys:
        m=re.search(r"_([0-9p]+)um$",k); t=float(m.group(1).replace("p","."))
        dd=pd.concat([pd.read_csv(f,comment="#",header=None) for f in glob.glob(k+"_nt_NeutronCapture_t*.csv")])
        N=len(dd); cap=(dd[2]==1).sum()
        r=dict(setting=setting,material=mat,geometry=geom,t_um=t,N=N,n_cap=int(cap),capture=cap/N,
               alpha_esc=dd[3].sum()/cap, li7_esc=dd[4].sum()/cap, alpha_fwd=dd[13].sum()/dd[9].sum(), li7_fwd=dd[14].sum()/dd[10].sum(),
               readout=(dd[11].sum()+dd[12].sum())/N, readout_err=np.sqrt(dd[11].sum()+dd[12].sum())/N,
               alpha_to_sensor=dd[11].sum()/N, li7_to_sensor=dd[12].sum()/N,
               pin=(dd[1]>100).mean(), pin_err=np.sqrt((dd[1]>100).sum())/N, sensor_mean=dd[1].mean())
        rows.append(r)
pd.DataFrame(rows).to_csv(os.path.expanduser("~/.claude-science-scratch/step_cmp_summary.csv"),index=False); print(len(rows))
