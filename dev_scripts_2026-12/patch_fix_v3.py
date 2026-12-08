
import pathlib, re
H=pathlib.Path.home()/"HexaborideStudy/NeutronCapture"
# 1) PhysicsList.cc: fine ion step function (set AFTER G4EmStandardPhysics is built, because its constructor calls SetDefaults)
p=H/"src/PhysicsList.cc"; s=open(p).read()
old="""  // Electromagnetic processes
  RegisterPhysics(new G4EmStandardPhysics());
"""
new="""  // Electromagnetic processes
  auto* emPhysics = new G4EmStandardPhysics();

  // Step limitation for ions and electrons. The Geant4 default (step <= 20 %
  // of the range, <= 0.1 mm for ions) is far too coarse for the 1-5 um ranges
  // of the B-10(n,alpha)Li-7 products: it shortens the Li-7 range by ~20 %
  // and distorts the straggling (see verificacion_fisica_NeutronCapture.md).
  // (0.01, 0.05 um) reproduces SRIM ranges in silicon within ~3 %.
  // It must be set AFTER G4EmStandardPhysics is constructed, because that
  // constructor resets the parameters to their defaults.
  auto* emPar = G4EmParameters::Instance();
  emPar->SetStepFunction(0.01, 0.05*um);
  emPar->SetStepFunctionIons(0.01, 0.05*um);
  emPar->SetStepFunctionLightIons(0.01, 0.05*um);

  RegisterPhysics(emPhysics);
"""
assert s.count(old)==1; s=s.replace(old,new)
s=s.replace('#include "G4EmStandardPhysics.hh"','#include "G4EmStandardPhysics.hh"\n#include "G4EmParameters.hh"',1)
open(p,"w").write(s)
# 2) generate_macros.sh: unique seeds per beamOn
p=H/"macros/generate_macros.sh"; s=open(p).read()
assert s.count("EVENTS=200000")==1
s=s.replace("EVENTS=200000","# Counter used to give every run its own random seeds (otherwise every macro\n# starts from the same sequence and the results of different materials are\n# statistically correlated).\nK=0\n\nEVENTS=200000",1)
o1="""    for T in $THICKNESSES; do
      cat >> "$OUTFILE" << MACEOF
/detector/setThickness $T um
/run/beamOn $EVENTS
"""
n1="""    for T in $THICKNESSES; do
      K=$((K+1))
      cat >> "$OUTFILE" << MACEOF
/detector/setThickness $T um
/random/setSeeds $((100003*K+17)) $((7919*K+101))
/run/beamOn $EVENTS
"""
assert s.count(o1)==1; s=s.replace(o1,n1)
o2="""  for T in $THICKNESSES_PIN; do
    cat >> "$OUTFILE" << MACEOF
/detector/setThickness $T um
/run/beamOn $EVENTS_PIN
"""
n2="""  for T in $THICKNESSES_PIN; do
    K=$((K+1))
    cat >> "$OUTFILE" << MACEOF
/detector/setThickness $T um
/random/setSeeds $((100003*K+17)) $((7919*K+101))
/run/beamOn $EVENTS_PIN
"""
assert s.count(o2)==1; s=s.replace(o2,n2)
open(p,"w").write(s); print("patched")
