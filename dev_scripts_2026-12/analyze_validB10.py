
import pandas as pd, numpy as np, glob, os, re, sys
S=os.path.expanduser(sys.argv[1] if len(sys.argv)>1 else "~/HexaborideStudy/NeutronCapture/build/sweep_validB10")
rows=[]
pre=sorted(set(re.sub(r"_t\d\.csv$","",os.path.basename(f)) for f in glob.glob(S+"/*_t0.csv")))
for p in pre:
    fs=sorted(glob.glob(f"{S}/{p}_t*.csv"))
    X=pd.concat([pd.read_csv(f,comment="#",header=None,usecols=[0,1,2,3,4,11,12,8,15]) for f in fs],ignore_index=True)
    X.columns=["FilmE","SensE","Cap","AEsc","LEsc","G478","A2S","L2S","G478Esc"]  # file order of usecols [0,1,2,3,4,8,11,12,15]
    t=float(re.search(r"FilmOnSi_([0-9p]+)um",p).group(1).replace("p","."))
    r=dict(t_um=t,N=len(X),n_cap=int((X.Cap==1).sum()),n_ions=int(((X.A2S+X.L2S)>0).sum()),n_files=len(fs))
    for thr in (0,10,50,100,200,300):
        m=(X.SensE>thr)
        r[f"n_gt{thr}"]=int(m.sum())
        r[f"n_gt{thr}_alphaOnly"]=int((m&(X.A2S>0)&(X.L2S==0)).sum())
        r[f"n_gt{thr}_Li7"]=int((m&(X.L2S>0)).sum())
    r["n_edep_noion"]=int(((X.SensE>0)&((X.A2S+X.L2S)==0)).sum())
    rows.append(r)
D=pd.DataFrame(rows).sort_values("t_um")
D.to_csv(os.path.expanduser(sys.argv[2] if len(sys.argv)>2 else "~/.claude-science-scratch/validacion_B10_elem_raw.csv"),index=False)
print(D[["t_um","N","n_cap","n_ions","n_gt0","n_gt100","n_gt300"]].to_string())
