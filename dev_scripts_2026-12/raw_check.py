
import pandas as pd, numpy as np, glob, os
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
def load(mat,geom,t):
    f=f"{d}/NeutronCapture_{mat}_{geom}_{t}um.csv"
    return pd.read_csv(f,comment="#",header=None,names=["FilmEdep","SensorEdep","Captured","AlphaEsc","Li7Esc","AlphaFilmEdep","Li7FilmEdep","OtherFilmEdep","Gamma478","AlphaEm","Li7Em","AlphaToS","Li7ToS","AlphaFwd","Li7Fwd","Gamma478Esc","AlphaThru","Li7Thru"])
print("FILMSLAB: Other energy")
for mat in ["CaB6","CaB6_B10","BaB6_B10","CaB6_B10_Li25"]:
    for t in ["3p0","10p0","110p0"]:
        x=load(mat,"FilmSlab",t); cap=x[x.Captured==1]
        print(mat,t,"N",len(x),"cap",len(cap),
              "meanOther/neutron keV %.3e"%x.OtherFilmEdep.mean(),
              "mean Other/capture keV %.3e"%(cap.OtherFilmEdep.mean() if len(cap) else float('nan')),
              "frac events Other>0: %.4f"%(x.OtherFilmEdep>0).mean(),
              "frac noncapture events with FilmEdep>0: %.2e"%((x.Captured==0)&(x.FilmEdep>0)).mean(),
              "max Other keV %.2f"%x.OtherFilmEdep.max(),
              "mean(FilmEdep-A-Li-O) %.2e"%(x.FilmEdep-x.AlphaFilmEdep-x.Li7FilmEdep-x.OtherFilmEdep).mean())
print("PIN triggers")
for mat in ["CaB6","CaB6_B10","BaB6_B10","CaB6_B10_Li25"]:
    for t in ["1p0","3p0","10p0"]:
        x=load(mat,"PracticalPIN",t); N=len(x)
        trig=x.SensorEdep>100
        thru=(x.AlphaThru+x.Li7Thru)>0
        print(mat,t,"N",N,"trig %.5f"%trig.mean(),"thru %.5f"%thru.mean(),"trig&thru %.5f"%(trig&thru).mean(),
              "trig&~thru %.2e"%(trig&~thru).mean(),"trig&~captured %.2e"%(trig&(x.Captured==0)).mean(),
              "capture %.5f"%x.Captured.mean(),"thru&~trig %.5f"%((~trig)&thru).mean())
print("FILMONSI: sensor edep when product crosses")
for mat in ["CaB6","CaB6_B10"]:
    for t in ["3p0"]:
        x=load(mat,"FilmOnSi",t); tos=(x.AlphaToS+x.Li7ToS)
        print(mat,t,"P(toS>=1) %.5f"%(tos>=1).mean(),"P(toS==2) %.2e"%(tos==2).mean(),"mean toS %.5f"%tos.mean(),"P(SensorEdep>0)%.5f"%(x.SensorEdep>0).mean(), "P(Sedep>100) %.5f"%(x.SensorEdep>100).mean())
