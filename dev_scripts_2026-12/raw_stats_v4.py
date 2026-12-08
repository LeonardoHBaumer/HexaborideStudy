
import pandas as pd, numpy as np, os, sys, time
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
sc=os.path.expanduser("~/.claude-science-scratch/")
mats="CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10 CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 BaB6_Li1 BaB6_Li25 CaB6_B10_Li1 CaB6_B10_Li25 SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25".split()
thS="0.1 0.2 0.3 0.5 0.7 1 1.5 2 2.5 3 3.5 4 5 6 7 8 9 10 12 14 16 18 20 25 30 40 50 70 90 110".split()
thP="1 1.5 2 2.5 3 3.5 4 4.5 5 5.5 6 6.5 7 8 9 10".split()
def fn(mat,geom,t):
    return f"{d}/NeutronCapture_{mat}_{geom}_{str(float(t)).replace('.','p')}um.csv"
rows=[]; t0=time.time()
for mat in mats:
    for t in thP:
        raw=pd.read_csv(fn(mat,"PracticalPIN",t),comment="#",header=None)
        thru=((raw[16]+raw[17])>0).values; cap=(raw[2]==1).values
        row=dict(geom="PracticalPIN",material=mat,t=float(t),N=len(raw),n_cap=int(cap.sum()),n_thru=int(thru.sum()),n_sedep_pos=int((raw[1]>0).sum()))
        for th in (100,300):
            trig=(raw[1]>th).values
            row.update({f"n_trig{th}":int(trig.sum()),f"n_trig_thru{th}":int((trig&thru).sum()),f"n_trig_nothru{th}":int((trig&~thru).sum()),f"n_trig_nocap{th}":int((trig&~cap).sum())})
        rows.append(row)
    print("PIN",mat,round(time.time()-t0),flush=True)
pd.DataFrame(rows).to_csv(sc+"pin_decomp_v4.csv",index=False)
rows=[]
for mat in mats:
    for t in thS:
        raw=pd.read_csv(fn(mat,"FilmSlab",t),comment="#",header=None)
        cap=(raw[2]==1).values; fe=raw[0].values; oth=raw[7].values
        rows.append(dict(geom="FilmSlab",material=mat,t=float(t),N=len(raw),n_cap=int(cap.sum()),sum_filmedep=float(fe.sum()),sum_other=float(oth.sum()),
          n_other_pos=int((oth>0).sum()),n_nocap_edep=int(((~cap)&(fe>0)).sum()),sum_nocap_edep=float(fe[~cap].sum()),max_nocap_edep=float(fe[~cap].max() if (~cap).any() else 0),
          n_g478=int(raw[8].sum()),n_g478esc=int(raw[15].sum()),n_g478int=int(raw[18].sum()),n_alpha_em=int(raw[9].sum()),n_li7_em=int(raw[10].sum()),
          n_alpha_esc=int(raw[3].sum()),n_li7_esc=int(raw[4].sum()),sum_alpha_edep=float(raw[5].sum()),sum_li7_edep=float(raw[6].sum())))
    print("SLAB",mat,round(time.time()-t0),flush=True)
pd.DataFrame(rows).to_csv(sc+"slab_raw_stats_v4.csv",index=False)
print("DONE",flush=True)
