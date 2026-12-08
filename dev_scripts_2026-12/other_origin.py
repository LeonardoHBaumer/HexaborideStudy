
import pandas as pd, numpy as np, os
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
cols=["FilmEdep","SensorEdep","Captured","AlphaEsc","Li7Esc","AlphaFilmEdep","Li7FilmEdep","OtherFilmEdep","Gamma478","AlphaEm","Li7Em","AlphaToS","Li7ToS","AlphaFwd","Li7Fwd","Gamma478Esc","AlphaThru","Li7Thru"]
for mat,t in [("CaB6","10p0"),("CaB6_B10","110p0")]:
    x=pd.read_csv(f"{d}/NeutronCapture_{mat}_FilmSlab_{t}um.csv",comment="#",header=None,names=cols)
    c=x[x.Captured==1]
    o=c[c.OtherFilmEdep>0]
    print(mat,t,"captures",len(c),"with Other>0:",len(o),"%.3f"%(len(o)/len(c)))
    print(" P(Other>0 | Gamma478=1) %.3f   P(Other>0 | Gamma478=0) %.3f"%((c[c.Gamma478>0].OtherFilmEdep>0).mean(),(c[c.Gamma478==0].OtherFilmEdep>0).mean()))
    print(" P(Other>0 | AlphaEsc=1) %.3f  P(Other>0 | AlphaEsc=0) %.3f"%((c[c.AlphaEsc==1].OtherFilmEdep>0).mean(),(c[c.AlphaEsc==0].OtherFilmEdep>0).mean()))
    print(" Other quantiles (Other>0):",o.OtherFilmEdep.quantile([.05,.25,.5,.75,.95,.99]).round(3).to_dict())
    print(" gamma 478 present but escaped=0 events:",int(((c.Gamma478>0)&(c.Gamma478Esc==0)).sum()),"of",int((c.Gamma478>0).sum()))
    print(" Li7FilmEdep mean %.1f alpha mean %.1f Other mean %.3f"%(c.Li7FilmEdep.mean(),c.AlphaFilmEdep.mean(),c.OtherFilmEdep.mean()))
    print(o.head(6).to_string())
