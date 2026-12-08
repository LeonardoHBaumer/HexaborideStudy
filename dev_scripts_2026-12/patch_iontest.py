import re
p="src/DetectorConstruction.cc"; s=open(p).read()
old = """  else {
    G4cerr << "Unknown material: " << fFilmMaterialName
           << ". Using CaB6." << G4endl;
    filmMat = HexaborideMaterials::GetCaB6();
  }"""
new = """  else {
    filmMat = G4NistManager::Instance()->FindOrBuildMaterial(fFilmMaterialName);
    if (!filmMat) { G4cerr << "Unknown material: " << fFilmMaterialName << ". Using CaB6." << G4endl; filmMat = HexaborideMaterials::GetCaB6(); }
  }"""
print("occurrences", s.count(old)); s=s.replace(old,new)
if "G4NistManager.hh" not in s: s='#include "G4NistManager.hh"\n'+s
open(p,"w").write(s)
p="src/DetectorMessenger.cc"; s=open(p).read()
s2=re.sub(r'  fSetMaterialCmd->SetCandidates\(.*?BaB6_B10_Li25"\);\n','',s,flags=re.S); print("messenger changed", s2!=s); open(p,"w").write(s2)
