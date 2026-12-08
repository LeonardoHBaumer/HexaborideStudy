
import pandas as pd, glob, os, numpy as np
R=os.path.expanduser("~/HexaborideStudy/NeutronCapture/build/range_test2/alpha")
for t in ["0p5um","1p0um","2p0um","3p0um"]:
    d=pd.concat([pd.read_csv(f,comment="#",header=None) for f in glob.glob(f"{R}/NeutronCapture_CaB6_FilmOnSi_{t}_nt_NeutronCapture_t*.csv")])
    x=d[0].values; lo,hi=np.percentile(x,[0.5,99.5]); h,e=np.histogram(x,bins=20,range=(lo,hi))
    print(t,"mean %.1f sd %.1f"%(x.mean(),x.std()),"percentiles 1,25,50,75,99:",np.percentile(x,[1,25,50,75,99]).round(1))
    print("  hist",h.tolist(),"range",round(lo,1),round(hi,1))
