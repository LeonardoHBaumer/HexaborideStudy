
import zlib
D="/home/lnrdbaumer/miniforge3/envs/geant4/share/Geant4/data/NDL4.7.1"
t=zlib.decompress(open(D+"/Inelastic/F27/5_10_Boron.z","rb").read()).decode("latin1").split("\n")
t=[x.strip() for x in t]
for i in range(682,len(t)): print(i, t[i][:140])
