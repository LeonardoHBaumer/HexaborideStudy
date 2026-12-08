
import pandas as pd, numpy as np, os
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
cols=["FilmEdep","SensorEdep","Captured","AlphaEsc","Li7Esc","AlphaFilmEdep","Li7FilmEdep","OtherFilmEdep","Gamma478","AlphaEm","Li7Em","AlphaToS","Li7ToS","AlphaFwd","Li7Fwd","Gamma478Esc","AlphaThru","Li7Thru"]
for mat,t in [("BaB6_B10","110p0"),("CaB6_B10","110p0")]:
    x=pd.read_csv(f"{d}/NeutronCapture_{mat}_FilmSlab_{t}um.csv",comment="#",header=None,names=cols)
    c=x[x.Captured==1]
    print(mat,t,"captures",len(c),"gamma emitted",int((c.Gamma478>0).sum()),"escaped",int(c.Gamma478Esc.sum()))
    for th in [10,30,60,100]:
        s_=c[c.OtherFilmEdep>th]
        print("  Other>%d keV: n=%d (%.3e of captures); with Gamma478>0: %d; with Gamma478Esc==0 & Gamma478>0: %d"%(th,len(s_),len(s_)/len(c),int((s_.Gamma478>0).sum()),int(((s_.Gamma478>0)&(s_.Gamma478Esc==0)).sum())))
    s_=c[c.OtherFilmEdep>30]; print(s_.OtherFilmEdep.describe().round(1).to_dict())
    print(s_[["FilmEdep","AlphaFilmEdep","Li7FilmEdep","OtherFilmEdep","Gamma478","Gamma478Esc"]].head(8).to_string())
    # capture-free events with film deposit
    n=x[(x.Captured==0)&(x.FilmEdep>0)]
    print("  noncapture events with deposit:",len(n),"mean dep keV %.4f max %.2f"%(n.FilmEdep.mean() if len(n) else 0, n.FilmEdep.max() if len(n) else 0))
