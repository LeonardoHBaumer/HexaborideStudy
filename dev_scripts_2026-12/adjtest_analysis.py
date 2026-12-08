
import pandas as pd, numpy as np, glob, os, re
R=os.path.expanduser("~/HexaborideStudy_diag/NeutronCapture/build/run/adjtest")
rows=[]
pat=re.compile(r"NeutronCapture_(.+)_(FilmSlab|FilmOnSi|PracticalPIN)_(\d+p\d+)um_nt_NeutronCapture_t\d+\.csv")
for mode in ("ref","noadj"):
    groups={}
    for f in glob.glob(f"{R}/{mode}/*.csv"):
        m=pat.match(os.path.basename(f))
        if m: groups.setdefault((m.group(1),m.group(2),m.group(3)),[]).append(f)
    for (mat,geom,ts),fs in sorted(groups.items()):
        d=pd.concat([pd.read_csv(f,comment="#",header=None) for f in sorted(fs)],ignore_index=True)
        cap=(d[2]==1); thru=((d[16]+d[17])>0); trig=d[1]>100
        r=dict(mode=mode,material=mat,geom=geom,t_um=float(ts.replace("p",".")),N=len(d),n_cap=int(cap.sum()),
          n_trig100=int(trig.sum()),n_ion_trig=int((trig&thru).sum()),n_noion_trig_cap=int((trig&~thru&cap).sum()),n_thru=int(thru.sum()),
          n_prod_to_sensor=int((d[11]+d[12]).sum()),n_ev_prod_to_sensor=int(((d[11]+d[12])>0).sum()),
          sum_film=float(d[0].sum()),sum_alpha=float(d[5].sum()),sum_li7=float(d[6].sum()),sum_other=float(d[7].sum()),
          sum_alpha_emit=int(d[9].sum()),sum_li7_emit=int(d[10].sum()),n_g478=int(d[8].sum()),n_alpha_esc=int(d[3].sum()),n_li7_esc=int(d[4].sum()),
          n_sensor_gt300=int((d[1]>300).sum()))
        rows.append(r)
out=pd.DataFrame(rows); out.to_csv(os.path.expanduser("~/.claude-science-scratch/adjtest_summary.csv"),index=False); print(len(out))
