
import zlib
D="/home/lnrdbaumer/miniforge3/envs/geant4/share/Geant4/data/NDL4.7.1"
t=zlib.decompress(open(D+"/Inelastic/F27/5_10_Boron.z","rb").read()).decode("latin1").split("\n")
t=[x.strip() for x in t]
# first block: header 4 lines + cross-section pairs
for i in range(142,175): print(i, t[i][:150])
print("....")
# lines with <=4 tokens after the xs block
import re
for i in range(175,len(t)):
    if len(t[i].split())<=4 and t[i]: print(i,t[i][:120])
