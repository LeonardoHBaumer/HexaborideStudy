
import glob, os, re, pandas as pd, numpy as np
R=os.path.expanduser("~/HexaborideStudy_iontest/NeutronCapture/build/rt_conv")
rows=[]
for d in sorted(glob.glob(R+"/*_*/")):
    tag=os.path.basename(d.rstrip("/"))
    files=glob.glob(d+"NeutronCapture_*_FilmOnSi_*um_nt_NeutronCapture_t*.csv")
    keys=sorted(set(re.sub(r"_nt_NeutronCapture_t\d+\.csv$","",f) for f in files))
    for k in keys:
        m=re.search(r"_FilmOnSi_([0-9p]+)um",k); t=float(m.group(1).replace("p","."))
        dd=pd.concat([pd.read_csv(f,comment="#",header=None) for f in glob.glob(k+"_nt_NeutronCapture_t*.csv")])
        se=dd[1].values; fe=dd[0].values
        rows.append(dict(run=tag,t_um=t,N=len(dd),trans=(se>0).mean(),film_edep_keV=fe.mean()))
pd.DataFrame(rows).sort_values(["run","t_um"]).to_csv(os.path.expanduser("~/.claude-science-scratch/range_conv_summary.csv"),index=False); print(len(rows))
