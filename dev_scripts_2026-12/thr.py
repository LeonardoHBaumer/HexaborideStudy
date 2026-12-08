
import pandas as pd, glob, os
R=os.path.expanduser("~/HexaborideStudy_iontest/NeutronCapture/build/rt_ref/G4_Si_a147")
for t in ["4p5um","5p5um","5p75um"]:
    for f in sorted(glob.glob(f"{R}/NeutronCapture_G4_Si_FilmOnSi_{t}_nt_NeutronCapture_t*.csv")):
        d=pd.read_csv(f,comment="#",header=None)
        print(t,os.path.basename(f)[-6:-4],len(d),"T=%.3f"%(d[1]>0).mean(),"meanSensor=%.1f"%d[1].mean(),"meanFilm=%.1f"%d[0].mean())
d=pd.concat([pd.read_csv(f,comment="#",header=None) for f in glob.glob(f"{R}/NeutronCapture_G4_Si_FilmOnSi_5p5um_nt_NeutronCapture_t*.csv")])
import numpy as np
print(np.histogram(d[0],bins=[0,500,1000,1200,1300,1350,1400,1420,1440,1460,1470,1473])[0])
print(np.histogram(d[1],bins=[0,1e-9,5,20,50,100,200,500,1000])[0])
