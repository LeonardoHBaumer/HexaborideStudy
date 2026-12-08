
import zlib, os, glob
D=os.environ.get("G4NEUTRONHPDATA")
fs=glob.glob(D+"/Inelastic/*/5_10_Boron*")+glob.glob(D+"/Capture/*/5_1[01]_Bor*")
print(fs)
f=[x for x in fs if "Inelastic/F01" in x]
p=f[0]
t=zlib.decompress(open(p,"rb").read()).decode("latin1").split("\n")
print(len(t),"lines; first 45:")
for l in t[:45]: print(l[:110])
