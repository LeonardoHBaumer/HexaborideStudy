
import sys, pathlib
root = pathlib.Path(sys.argv[1])   # .../NeutronCapture (the COPY)

def sub(path, old, new, count=1):
    p = root / path
    s = p.read_text()
    assert s.count(old) == count, (path, old[:50], s.count(old))
    p.write_text(s.replace(old, new))

# ---------- EventAction.hh ----------
sub("include/EventAction.hh", '#include "globals.hh"\n', '#include "globals.hh"\n#include <map>\n')
sub("include/EventAction.hh",
"""    void AddGamma478Escaped()         { fGamma478Escaped++; }
""",
"""    void AddGamma478Escaped()         { fGamma478Escaped++; }

    // Bookkeeping of the 478 keV gammas that were COUNTED at creation.
    // The map value is true once that gamma has interacted in the film.
    void RegisterGamma478(G4int trackID)  { fGamma478Tracks[trackID] = false; }
    G4bool IsGamma478(G4int trackID) const
      { return fGamma478Tracks.count(trackID) > 0; }
    // Counts each registered gamma at most once, however many times it
    // interacts (a Compton-scattered gamma keeps its track ID).
    void MarkGamma478Interacted(G4int trackID) {
      auto it = fGamma478Tracks.find(trackID);
      if (it != fGamma478Tracks.end() && !it->second) {
        it->second = true;
        fGamma478Interacted++;
      }
    }
""")
sub("include/EventAction.hh",
"""    G4int    fGamma478Escaped;
};""",
"""    G4int    fGamma478Escaped;
    G4int    fGamma478Interacted;
    std::map<G4int, G4bool> fGamma478Tracks;
};""")

# ---------- EventAction.cc ----------
sub("src/EventAction.cc", "  fGamma478Escaped(0)\n{}", "  fGamma478Escaped(0),\n  fGamma478Interacted(0)\n{}")
sub("src/EventAction.cc", "  fGamma478Escaped = 0;\n}", "  fGamma478Escaped = 0;\n  fGamma478Interacted = 0;\n  fGamma478Tracks.clear();\n}")
sub("src/EventAction.cc",
"  analysisManager->FillNtupleIColumn(17, fLi7ThroughStack);\n",
"  analysisManager->FillNtupleIColumn(17, fLi7ThroughStack);\n  analysisManager->FillNtupleIColumn(18, fGamma478Interacted);\n")

# ---------- RunAction.cc ----------
sub("src/RunAction.cc",
'  analysisManager->CreateNtupleIColumn("Li7ThroughStack");   // col 17\n',
'  analysisManager->CreateNtupleIColumn("Li7ThroughStack");   // col 17\n'
'  // 478 keV gammas (counted at creation) that interacted at least once\n'
'  // inside the film (any post-step process other than Transportation).\n'
'  analysisManager->CreateNtupleIColumn("Gamma478Interacted"); // col 18\n')

# ---------- SteppingAction.cc ----------
old_start = "  // Emission: counted on the gamma's first step, while it still carries"
old_end = "  // ---- Escape from film, ANY direction (including backwards) ----"
p = root / "src/SteppingAction.cc"
s = p.read_text()
i = s.index(old_start); j = s.index(old_end)
new_block = r"""  // Emission: counted on the gamma's first step, using the energy at the
  // PRE-step point, i.e. the energy it was born with. (The old code read
  // track->GetKineticEnergy(), which Geant4 returns AFTER the step: a gamma
  // that interacted during its first step was then lost from the count.)
  if (isGamma && preVol == filmVol
      && track->GetParentID() > 0
      && track->GetCurrentStepNumber() == 1) {
    G4double ekin0 = step->GetPreStepPoint()->GetKineticEnergy();
    // Window is +-15 keV, not tighter: the Li-7 recoil emits the gamma
    // in flight, so Doppler shift spreads the line by several keV.
    if (std::abs(ekin0 - 477.6*keV) < 15.*keV) {
      fEventAction->AddGamma478();
      fEventAction->RegisterGamma478(track->GetTrackID());
    }
  }

  // Interaction: a counted gamma, while inside the film, whose step ends
  // in any process other than Transportation (photoelectric, Compton,
  // Rayleigh, conversion). Each gamma is counted at most once.
  const G4bool counted = isGamma && fEventAction->IsGamma478(track->GetTrackID());
  if (counted && preVol == filmVol) {
    const G4VProcess* gproc = step->GetPostStepPoint()->GetProcessDefinedStep();
    if (gproc && gproc->GetProcessName() != "Transportation"
              && gproc->GetProcessName() != "CoupledTransportation") {
      fEventAction->MarkGamma478Interacted(track->GetTrackID());
    }
  }

  // Escape: a counted gamma crosses out of the film still inside the
  // 478 keV window. The rule is applied only to counted gammas, so that
  // numerator and denominator refer to the same population.
  if (counted && preVol == filmVol && postVol != filmVol) {
    G4double ekinOut = step->GetPostStepPoint()->GetKineticEnergy();
    if (std::abs(ekinOut - 477.6*keV) < 15.*keV) {
      fEventAction->AddGamma478Escaped();
    }
  }
"""
s = s[:i] + new_block + s[j:]
p.write_text(s)
print("patched OK")
