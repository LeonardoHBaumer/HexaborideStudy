
import re, shutil
p='/home/lnrdbaumer/HexaborideStudy/materials/HexaborideMaterials.cc'
shutil.copy(p,p+'.bak_cellconst_v4')
s=open(p).read()
dens={'CaB6':2.4311,'SrB6':3.4104,'BaB6':4.3186,'CaB6_B10':2.3202,'SrB6_B10':3.3033,'BaB6_B10':4.2163}
n=0
for cat in ('Ca','Sr','Ba'):
    for enr in ('','_B10'):
        base=cat+'B6'+enr; d=dens[base]
        for li in ('Li1','Li25'):
            name=cat+'B6'+enr+'_'+li
            pat=re.compile(r'(new G4Material\("'+name+r'", )([0-9.]+)(\*g/cm3)')
            s,k=pat.subn(lambda m: m.group(1)+('%.4f'%d)+m.group(3),s); n+=k
print('densities replaced:',n)
s=s.replace(' (constant cell volume)','')
s=re.sub(r'; rho = [0-9.]+ x [0-9.]+ / [0-9.]+ = [0-9.]+','',s)
s=re.sub(r'; rho = [0-9.]+ x [0-9.]+ / [0-9.]+\n','\n',s)
old='''  // Density at constant unit-cell volume of the natural undoped compound:
  //   rho = rho_undoped(natural) x M(B-10 doped) / M(natural undoped).'''
new='''  // Density: that of the undoped compound with the same boron isotopic composition
  // (rule B, 2026-12-04): CaB6_B10 2.3202, SrB6_B10 3.3033, BaB6_B10 4.2163 g/cm3.'''
assert old in s
s=s.replace(old,new)
hdr='''  // ------------------------------------------------------------
  // DENSITY RULE FOR ALL Li-DOPED MATERIALS (changed 2026-12-04, "rule B"):
  // rho(doped) = rho(undoped compound with the same boron isotopic composition),
  // i.e. the cell expands just enough to absorb the Li mass. Natural boron:
  // CaB6 2.4311, SrB6 3.4104, BaB6 4.3186 g/cm3 (Hirales et al. 2026 lattice
  // parameters of the undoped powders). Before this date the Li-doped materials
  // kept the unit-cell volume (rho x M_doped / M_undoped, +0.2 to +1.2 %).
  // Only the density changes; the mass fractions below are unchanged.
  // ------------------------------------------------------------

'''
marker='  // ============================================================\n  // LI-DOPED HEXABORIDES'
i=s.index(marker)
s=s[:i]+hdr+s[i:]
open(p,'w').write(s)
