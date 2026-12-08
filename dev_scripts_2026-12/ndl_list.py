
import zlib, os, glob
D="/home/lnrdbaumer/miniforge3/envs/geant4/share/Geant4/data/NDL4.7.1"
for p in sorted(glob.glob(D+"/Inelastic/F*/5_10_Boron.z")):
    t=zlib.decompress(open(p,"rb").read()).decode("latin1").split("\n")
    print(os.path.basename(os.path.dirname(p)), len(t),"lines | head:", [x.strip()[:60] for x in t[:5]])
p=D+"/Capture/FS/5_10_Boron.z"
t=zlib.decompress(open(p,"rb").read()).decode("latin1").split("\n"); print("Capture/FS", len(t), [x.strip()[:60] for x in t[:5]])
