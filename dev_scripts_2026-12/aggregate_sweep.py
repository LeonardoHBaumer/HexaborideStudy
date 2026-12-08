
import pandas as pd, numpy as np, glob, os, re, sys
NEW=os.path.expanduser("~/HexaborideStudy_gammafix/NeutronCapture/build/sweep")
OLD=os.path.expanduser("~/HexaborideStudy/NeutronCapture/output/ntuple")
pat=re.compile(r"NeutronCapture_(.+)_(FilmSlab|FilmOnSi|PracticalPIN)_(\d+p\d+)um_nt_NeutronCapture_t\d+\.csv")
groups={}
for f in glob.glob(NEW+"/*.csv"):
    m=pat.match(os.path.basename(f))
    if m: groups.setdefault((m.group(1),m.group(2),m.group(3)),[]).append(f)
NAMES=["FilmEdep","SensorEdep","Captured","AlphaEscaped","Li7Escaped","AlphaFilmEdep","Li7FilmEdep","OtherFilmEdep","Gamma478",
       "AlphaEmitted","Li7Emitted","AlphaToSensor","Li7ToSensor","AlphaForward","Li7Forward","Gamma478Escaped","AlphaThroughStack","Li7ThroughStack","Gamma478Interacted"]
rows=[]
for (mat,geom,ts),fs in sorted(groups.items()):
    d=pd.concat([pd.read_csv(f,comment="#",header=None) for f in sorted(fs)],ignore_index=True)
    assert d.shape[1]==19,(mat,geom,ts,d.shape)
    r=dict(material=mat,geom=geom,t_um=float(ts.replace("p",".")),N=len(d))
    for i,nm in enumerate(NAMES): r["new_"+nm]=float(d[i].sum())
    r["new_gamma_emit_events"]=int((d[8]>0).sum()); r["new_g_int_events"]=int((d[18]>0).sum())
    fo=f"{OLD}/NeutronCapture_{mat}_{geom}_{ts}um.csv"
    if os.path.exists(fo):
        o=pd.read_csv(fo,comment="#",header=None)
        r["old_N"]=len(o)
        for i,nm in enumerate(NAMES[:18]): r["old_"+nm]=float(o[i].sum())
    rows.append(r)
out=pd.DataFrame(rows)
out.to_csv(os.path.expanduser("~/.claude-science-scratch/barrido_natB_parcheado_conteos.csv"),index=False)
print(len(out),"points; with old counterpart:",int(out.old_N.notna().sum()))
