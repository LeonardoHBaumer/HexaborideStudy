
import pathlib, sys
root = pathlib.Path(sys.argv[1])
def sub(path, old, new):
    p = root/path; s = p.read_text(); assert s.count(old)==1,(path,old[:40],s.count(old)); p.write_text(s.replace(old,new))
sub("src/SteppingAction.cc", '#include "SteppingAction.hh"\n', '#include "SteppingAction.hh"\n#include "OtherDiag.hh"\n')
sub("src/SteppingAction.cc", "      fEventAction->AddOtherFilmEdep(edep);\n", "      fEventAction->AddOtherFilmEdep(edep);\n      OtherDiag::Add(track, edep);\n")
sub("src/TrackingAction.cc", '#include "TrackingAction.hh"\n', '#include "TrackingAction.hh"\n#include "OtherDiag.hh"\n')
sub("src/TrackingAction.cc", "  // Primaries are not capture products\n", "  OtherDiag::Register(track);\n  // Primaries are not capture products\n")
sub("src/EventAction.cc", '#include "Run.hh"\n', '#include "Run.hh"\n#include "OtherDiag.hh"\n')
sub("src/EventAction.cc", "  fFilmEdep      = 0.;\n  fSensorEdep    = 0.;\n", "  OtherDiag::BeginEvent();\n  fFilmEdep      = 0.;\n  fSensorEdep    = 0.;\n")
sub("src/EventAction.cc", "  if (fCaptureFlag)     run->AddNeutronCapture();\n", "  OtherDiag::EndEvent();\n  if (fCaptureFlag)     run->AddNeutronCapture();\n")
sub("src/RunAction.cc", '#include "G4Run.hh"\n', '#include "G4Run.hh"\n#include "G4Threading.hh"\n#include "OtherDiag.hh"\n')
sub("src/RunAction.cc", "    << \"============================================\" << G4endl;\n}", "    << \"============================================\" << G4endl;\n  if (G4Threading::IsMasterThread()) OtherDiag::Print(nEvents, myRun->GetNCapture());\n}")
print("diag patch OK")
