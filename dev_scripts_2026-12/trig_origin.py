
import pandas as pd, numpy as np, os
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
for mat,t in [("CaB6_B10","10p0"),("CaB6_B10","3p0"),("CaB6","3p0")]:
    raw=pd.read_csv(f"{d}/NeutronCapture_{mat}_PracticalPIN_{t}um.csv",comment="#",header=None)
    trig=raw[1]>100; thru=(raw[16]+raw[17])>0
    x=raw[trig&~thru]
    print(mat,t,"n events trig&~thru:",len(x),"| with Gamma478>0: %.3f"%((x[8]>0).mean()),"| captured flag: %.3f"%((x[2]==1).mean()),
          "| alphaEm>0: %.3f"%((x[9]>0).mean()),"| AlphaToS>0 %.3f"%(((x[11]+x[12])>0).mean()))
    q=x[1].quantile([0.05,0.25,0.5,0.75,0.95,0.99,1.0]).round(1).to_dict(); print("  SensorEdep quantiles keV",q)
    print("  hist 100-1000 by 50keV:",np.histogram(x[1],bins=np.arange(100,1050,50))[0].tolist())
