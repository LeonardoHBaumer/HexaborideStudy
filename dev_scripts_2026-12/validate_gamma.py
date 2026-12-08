
import pandas as pd, numpy as np, glob, os, re
V=os.path.expanduser("~/HexaborideStudy_gammafix/NeutronCapture/build/val")
O=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
def load(prefix):
    fs=sorted(glob.glob(prefix+"_nt_NeutronCapture_t*.csv"))
    assert fs, prefix
    return pd.concat([pd.read_csv(f,comment="#",header=None) for f in fs],ignore_index=True)
rows=[]
for geom,ts in [("FilmSlab",["0.1","1","3","10","30","110"]),("PracticalPIN",["3","10"])]:
  for mat in ["CaB6","SrB6","BaB6"]:
    for t in ts:
        s=str(float(t)).replace(".","p")
        d=load(f"{V}/NeutronCapture_{mat}_{geom}_{s}um")
        assert d.shape[1]==19, d.shape
        cap=(d[2]==1).values
        r=dict(material=mat,geom=geom,t_um=float(t),N=len(d),n_cap=int(cap.sum()),
               n_emit_new=int(d[8].sum()),n_interact=int(d[18].sum()),n_escaped=int(d[15].sum()),
               n_interact_and_escaped=int(((d[18]>0)&(d[15]>0)).sum()),
               n_interact_without_emit=int(((d[18]>0)&(d[8]==0)).sum()),
               max_g478_per_event=int(d[8].max()),
               sum_filmedep_new=float(d[0].sum()))
        fo=f"{O}/NeutronCapture_{mat}_{geom}_{s}um.csv"
        if os.path.exists(fo):
            o=pd.read_csv(fo,comment="#",header=None)
            r.update(n_cap_old=int((o[2]==1).sum()),n_emit_old=int(o[8].sum()),n_escaped_old=int(o[15].sum()),sum_filmedep_old=float(o[0].sum()))
        rows.append(r)
pd.DataFrame(rows).to_csv(os.path.expanduser("~/.claude-science-scratch/validacion_parche_gamma.csv"),index=False)
print("ok",len(rows))
