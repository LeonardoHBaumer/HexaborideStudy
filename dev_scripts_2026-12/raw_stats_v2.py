
import pandas as pd, numpy as np, os, sys, time
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
mats="CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10 CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 BaB6_Li1 BaB6_Li25 CaB6_B10_Li1 CaB6_B10_Li25 SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25".split()
thS="0.1 0.2 0.3 0.5 0.7 1 1.5 2 2.5 3 3.5 4 5 6 7 8 9 10 12 14 16 18 20 25 30 40 50 70 90 110".split()
thP="1 1.5 2 2.5 3 3.5 4 4.5 5 5.5 6 6.5 7 8 9 10".split()
def fn(mat,geom,t):
    s=str(float(t)); s=s.replace(".","p")
    return f"{d}/NeutronCapture_{mat}_{geom}_{s}um.csv"
rows=[]; t0=time.time()
for mat in mats:
    for t in thP:
        x=pd.read_csv(fn(mat,"PracticalPIN",t),comment="#",header=None,usecols=[1,2,11,12,16,17],names=["SensorEdep","Captured","AlphaToS","Li7ToS","AlphaThru","Li7Thru"]) if False else None
        raw=pd.read_csv(fn(mat,"PracticalPIN",t),comment="#",header=None)
        trig=(raw[1]>100).values; thru=((raw[16]+raw[17])>0).values; cap=(raw[2]==1).values
        rows.append(dict(geom="PracticalPIN",material=mat,t=float(t),N=len(raw),n_cap=int(cap.sum()),n_trig=int(trig.sum()),n_thru=int(thru.sum()),
          n_trig_thru=int((trig&thru).sum()),n_trig_nothru=int((trig&~thru).sum()),n_thru_notrig=int((~trig&thru).sum()),n_trig_nocap=int((trig&~cap).sum()),
          n_sedep_pos=int((raw[1]>0).sum())))
    print("PIN",mat,round(time.time()-t0),flush=True)
pd.DataFrame(rows).to_csv(os.path.expanduser("~/.claude-science-scratch/pin_decomp_v2.csv"),index=False)
rows=[]
for mat in mats:
    for t in thS:
        raw=pd.read_csv(fn(mat,"FilmSlab",t),comment="#",header=None)
        cap=(raw[2]==1).values; fe=raw[0].values; oth=raw[7].values
        rows.append(dict(geom="FilmSlab",material=mat,t=float(t),N=len(raw),n_cap=int(cap.sum()),sum_filmedep=float(fe.sum()),sum_other=float(oth.sum()),
          n_other_pos=int((oth>0).sum()),n_nocap_edep=int(((~cap)&(fe>0)).sum()),sum_nocap_edep=float(fe[~cap].sum()),max_nocap_edep=float(fe[~cap].max() if (~cap).any() else 0),
          n_g478=int(raw[8].sum()),n_g478esc=int(raw[15].sum()),n_alpha_em=int(raw[9].sum()),n_li7_em=int(raw[10].sum()),
          sum_alpha_edep=float(raw[5].sum()),sum_li7_edep=float(raw[6].sum())))
    print("SLAB",mat,round(time.time()-t0),flush=True)
pd.DataFrame(rows).to_csv(os.path.expanduser("~/.claude-science-scratch/slab_raw_stats_v2.csv"),index=False)
print("DONE",flush=True)
