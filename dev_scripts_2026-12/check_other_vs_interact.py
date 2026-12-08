
import pandas as pd, os
O=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
rows=[]
for mat in ["CaB6","SrB6","BaB6"]:
  for t in ["30p0","110p0"]:
    d=pd.read_csv(f"{O}/NeutronCapture_{mat}_FilmSlab_{t}um.csv",comment="#",header=None)
    cap=d[2]==1; oth=d[7]>30; g=d[8]>0; i=d[18]>0
    rows.append(dict(mat=mat,t=t,n_cap=int(cap.sum()),n_gamma_emitted=int(g.sum()),n_interacted=int(i.sum()),
      n_other_gt30=int((cap&oth).sum()),both=int((cap&oth&i).sum()),
      other_gt30_no_gamma=int((cap&oth&~g).sum()),other_gt30_gamma_not_interacted=int((cap&oth&g&~i).sum()),
      interacted_but_other_le30=int((i&~oth).sum()),
      mean_other_keV_per_capture=round(float(d.loc[cap,7].mean()),3),mean_other_keV_interacted=round(float(d.loc[i,7].mean()),1)))
print(pd.DataFrame(rows).to_string(index=False))
