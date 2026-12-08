
import re,sys,shutil,json
p="materials/HexaborideMaterials.cc"
shutil.copy(p,p+".bak_dens_v3")
s=open(p).read()
D=json.loads(open("/tmp/dens.json").read())
base={"2.44":"2.4311","3.42":"3.4104","4.28":"4.3186"}
n=0
for name,v in D.items():
    pat=re.compile(r'(new G4Material\("'+name+r'", )([\d.]+)(\*g/cm3)')
    s,k=pat.subn(lambda m:m.group(1)+("%.4f"%v)+m.group(3),s); assert k==1,(name,k); n+=k
s=s.replace("// Densities: Materials Project (calculated) values; see README.txt.","// Densities: X-ray densities from the undoped lattice parameters of Hirales et al.,\n  // Inorg. Chem. 65 (2026) 11641 (a = 4.154 / 4.203 / 4.268 A): rho = M x 1.66054 / a^3, M(B) = 10.811 g/mol.")
def fix(m):
    b=base[m.group(1)]; num=float(m.group(2)); den=float(m.group(3)); res=float(b)*num/den
    return "%s x %s / %s = %.4f"%(b,m.group(2),m.group(3),res)
s,k1=re.subn(r'\b(2\.44|3\.42|4\.28) x ([\d.]+) / ([\d.]+) = [\d.]+',fix,s)
s,k2=re.subn(r'\b(2\.44|3\.42|4\.28) x ([\d.]+) / ([\d.]+)(?! =)',lambda m:"%s x %s / %s"%(base[m.group(1)],m.group(2),m.group(3)),s)
open(p,"w").write(s); print("densities",n,"comments",k1,k2)
