
import glob, os
S=os.path.expanduser("~/HexaborideStudy/NeutronCapture/build/sweep_v5li")
cat=["Ca","Sr","Ba"]; dop=["","_Li1","_Li25"]
mats=[f"{m}B6{d}" for d in ["_Li1","_Li25"] for m in cat]+[f"{m}B6_B10{d}" for d in ["_Li1","_Li25"] for m in cat]
TS={"FilmSlab":"0.1 0.2 0.3 0.5 0.7 1 1.5 2 2.5 3 3.5 4 5 6 7 8 9 10 12 14 16 18 20 25 30 40 50 70 90 110".split(),
    "PracticalPIN":"1 1.5 2 2.5 3 3.5 4 4.5 5 5.5 6 6.5 7 8 9 10".split()}
TS["FilmOnSi"]=TS["FilmSlab"]
def tag(t):
    t=float(t); return f"{t:.1f}".replace(".","p")+"um"
bad=[]; n=0
for m in mats:
    for g,ts in TS.items():
        N=500000 if g=="PracticalPIN" else 200000
        for t in ts:
            p=f"{S}/NeutronCapture_{m}_{g}_{tag(t)}_nt_NeutronCapture_t"
            fs=sorted(glob.glob(p+"*.csv")); rows=0; ncol=set()
            for f in fs:
                for line in open(f):
                    if line.startswith("#"): continue
                    rows+=1; ncol.add(len(line.strip().split(",")))
            n+=1
            if len(fs)!=4 or rows!=N or ncol!={19}: bad.append((m,g,t,len(fs),rows,ncol))
print("points",n,"bad",len(bad)); print(bad[:10])
