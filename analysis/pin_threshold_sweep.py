
import pandas as pd, numpy as np, os, time
d=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
mats="CaB6 SrB6 BaB6 CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 BaB6_Li1 BaB6_Li25 CaB6_B10 SrB6_B10 BaB6_B10 CaB6_B10_Li1 CaB6_B10_Li25 SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25".split()
thP="1 1.5 2 2.5 3 3.5 4 4.5 5 5.5 6 6.5 7 8 9 10".split()
thetas=np.arange(20,601,10)
bins=np.arange(0,1501,10)
rows=[]; spec=[]; t0=time.time()
for mat in mats:
    for t in thP:
        f=f"{d}/NeutronCapture_{mat}_PracticalPIN_{str(float(t)).replace('.','p')}um.csv"
        raw=pd.read_csv(f,comment="#",header=None,usecols=[1,2,16,17,8])
        se=raw[1].values; cap=(raw[2]==1).values; thru=((raw[16]+raw[17])>0).values; g=(raw[8]>0).values
        N=len(raw); ncap=int(cap.sum())
        for th in thetas:
            tr=se>th
            rows.append(dict(material=mat,t_um=float(t),theta_keV=int(th),N=N,n_cap=ncap,n_total=int(tr.sum()),
                n_ion=int((tr&thru).sum()),n_noion=int((tr&~thru).sum()),n_noion_nocap=int((tr&~thru&~cap).sum()),n_noion_gamma=int((tr&~thru&cap&g).sum())))
        if mat in ("CaB6","SrB6","BaB6") and t in ("3","10"):
            for lab,mask in (("ion",thru),("noion_cap",~thru&cap),("noion_nocap",~thru&~cap)):
                h,_=np.histogram(np.clip(se[mask&(se>0)],0,1499.9),bins=bins)
                for lo,n in zip(bins[:-1],h): spec.append(dict(material=mat,t_um=float(t),pop=lab,bin_lo_keV=int(lo),n=int(n)))
    print(mat,round(time.time()-t0),flush=True)
sc=os.path.expanduser("~/.claude-science-scratch/")
pd.DataFrame(rows).to_csv(sc+"umbral_barrido_PIN_v4.csv",index=False)
pd.DataFrame(spec).to_csv(sc+"espectro_sensor_PIN_v4.csv",index=False)
print("DONE",flush=True)
