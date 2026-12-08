
import pandas as pd, numpy as np, os, glob
O=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
ref=pd.read_csv(os.path.expanduser("~/.claude-science-scratch/barrido_natB_parcheado_conteos.csv"))
bad=0; rows=0
for r in ref.itertuples():
    f=f"{O}/NeutronCapture_{r.material}_{r.geom}_{str(r.t_um).replace('.','p')}um.csv"
    d=pd.read_csv(f,comment="#",header=None)
    ok = d.shape[1]==19 and len(d)==r.N and int(d[2].sum())==int(r.new_Captured) and int(d[8].sum())==int(r.new_Gamma478) and int(d[15].sum())==int(r.new_Gamma478Escaped) and int(d[18].sum())==int(r.new_Gamma478Interacted)
    rows+=1; bad+= (not ok)
    if not ok and bad<5: print("MISMATCH",f,d.shape,len(d),r.N)
print("verified",rows,"merged files; mismatches:",bad)
hdr=open(f"{O}/NeutronCapture_CaB6_FilmSlab_3p0um.csv").read().split("\n")[:25]
print([h for h in hdr if h.startswith('#column')][-2:])
