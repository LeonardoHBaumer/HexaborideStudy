
import pandas as pd, glob, os
V=os.path.expanduser("~/HexaborideStudy_gammafix/NeutronCapture/build/val"); rows=[]
for mat in ["CaB6","SrB6","BaB6"]:
  for t in ["3p0","10p0"]:
    fs=sorted(glob.glob(f"{V}/NeutronCapture_{mat}_PracticalPIN_{t}um_nt_NeutronCapture_t*.csv"))
    d=pd.concat([pd.read_csv(f,comment="#",header=None) for f in fs])
    trig=d[1]>100; thru=(d[16]+d[17])>0; cap=d[2]==1
    sel=trig&~thru&cap
    rows.append(dict(material=mat,t=t,n_cap=int(cap.sum()),n_trig_ion=int((trig&thru).sum()),n_noion_cap=int(sel.sum()),
        n_noion_with_g478=int((sel&(d[8]>0)).sum()),n_noion_g478_interacted=int((sel&(d[18]>0)).sum()),
        n_noion_g478_escaped=int((sel&(d[15]>0)).sum()),n_noion_other_gt30=int((sel&(d[8]==0)&(d[7]>30)).sum())))
pd.DataFrame(rows).to_csv(os.path.expanduser("~/.claude-science-scratch/pin_noion_gamma_check.csv"),index=False)
print(pd.DataFrame(rows).to_string())
