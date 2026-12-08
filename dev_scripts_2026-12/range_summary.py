
import glob, os, re, pandas as pd, numpy as np
R=os.path.expanduser("~/HexaborideStudy/NeutronCapture/build/range_test2")
rows=[]
for sp in ["alpha","Li7"]:
    files=glob.glob(f"{R}/{sp}/NeutronCapture_*_FilmOnSi_*um_nt_NeutronCapture_t*.csv")
    keys=sorted(set(re.sub(r"_nt_NeutronCapture_t\d+\.csv$","",f) for f in files))
    for k in keys:
        m=re.search(r"NeutronCapture_(\w+?)_FilmOnSi_([0-9p]+)um",k); mat=m.group(1); t=float(m.group(2).replace("p","."))
        dfs=[pd.read_csv(f,comment="#",header=None) for f in glob.glob(k+"_nt_NeutronCapture_t*.csv")]
        d=pd.concat(dfs); N=len(d); fe=d[0].values; se=d[1].values
        rows.append(dict(species=sp,material=mat,t_um=t,N=N,trans=(se>0).mean(),film_edep_keV=fe.mean(),film_edep_sd=fe.std(),sensor_edep_keV=se.mean()))
pd.DataFrame(rows).sort_values(["species","material","t_um"]).to_csv(os.path.expanduser("~/.claude-science-scratch/range_test_summary.csv"),index=False)
print(len(rows))
