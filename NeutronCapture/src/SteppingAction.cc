#include "SteppingAction.hh"
#include "EventAction.hh"
#include "DetectorConstruction.hh"

#include "G4Step.hh"
#include "G4Track.hh"
#include "G4LogicalVolume.hh"
#include "G4SystemOfUnits.hh"
#include "G4VProcess.hh"

SteppingAction::SteppingAction(EventAction* eventAction,
                               const DetectorConstruction* detector)
: fEventAction(eventAction),
  fDetector(detector)
{}

void SteppingAction::UserSteppingAction(const G4Step* step)
{
  G4LogicalVolume* filmVol   = fDetector->GetFilmVolume();
  G4LogicalVolume* sensorVol = fDetector->GetSensorVolume();

  if (!filmVol) return;

  G4LogicalVolume* preVol = step->GetPreStepPoint()
    ->GetTouchableHandle()->GetVolume()->GetLogicalVolume();

  G4LogicalVolume* postVol = nullptr;
  if (step->GetPostStepPoint()->GetTouchableHandle()->GetVolume()) {
    postVol = step->GetPostStepPoint()
      ->GetTouchableHandle()->GetVolume()->GetLogicalVolume();
  }

  G4Track*  track        = step->GetTrack();
  G4String  particleName = track->GetDefinition()->GetParticleName();
  G4double  edep         = step->GetTotalEnergyDeposit();

  const G4bool isAlpha = (particleName == "alpha");
  const G4bool isLi7   = (particleName == "Li7");

  // ---- Energy deposition ----
  if (preVol == filmVol && edep > 0.) {
    fEventAction->AddFilmEdep(edep);
    if (isAlpha) {
      fEventAction->AddAlphaFilmEdep(edep);
    } else if (isLi7) {
      fEventAction->AddLi7FilmEdep(edep);
    } else {
      fEventAction->AddOtherFilmEdep(edep);
    }
  }

  // ---- Energy deposition in sensor ----
  if (sensorVol && preVol == sensorVol && edep > 0.) {
    fEventAction->AddSensorEdep(edep);
  }

  // ---- Neutron capture ----
  if (particleName == "neutron" && preVol == filmVol) {
    const G4VProcess* process =
      step->GetPostStepPoint()->GetProcessDefinedStep();
    if (process) {
      G4String pname = process->GetProcessName();
      if (pname == "nCapture" || pname == "neutronInelastic") {
        fEventAction->SetCaptureFlag();
      }
    }
  }

  // ---- 478 keV capture gamma ----
  const G4bool isGamma = (particleName == "gamma");

  // Emission: counted on the gamma's first step, using the energy at the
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
  // ---- Escape from film, ANY direction (including backwards) ----
  // Boolean flag: at most one per event per species.
  if (preVol == filmVol && postVol != filmVol) {
    if (isAlpha) fEventAction->SetAlphaEscapeFlag();
    if (isLi7)   fEventAction->SetLi7EscapeFlag();

    // Forward escape: leaving through the +Z face, towards where a
    // readout would sit. Uses the momentum direction at the boundary,
    // so it is well defined whether or not a sensor is actually there.
    G4double pz = step->GetPostStepPoint()
                      ->GetMomentumDirection().z();
    if (pz > 0.) {
      if (isAlpha) fEventAction->AddAlphaForward();
      if (isLi7)   fEventAction->AddLi7Forward();
    }
  }

  // ---- Crossing INTO the silicon sensor ----
  // This is the quantity that can produce signal. A track crosses the
  // film/sensor boundary at most once, so no double counting.
  if (sensorVol && preVol == filmVol && postVol == sensorVol) {
    if (isAlpha) fEventAction->AddAlphaToSensor();
    if (isLi7)   fEventAction->AddLi7ToSensor();
  }

  // ---- Crossing p++ -> ActiveSi (PracticalPIN only) ----
  // Counts products that traversed the full front stack.
  // GetPppVolume() returns nullptr in FilmSlab and FilmOnSi,
  // so this block is safely inactive in those geometries.
  G4LogicalVolume* pppVol      = fDetector->GetPppVolume();
  G4LogicalVolume* activeSiVol = fDetector->GetActiveSiVolume();
  if (pppVol && activeSiVol
      && preVol == pppVol && postVol == activeSiVol) {
    if (isAlpha) fEventAction->AddAlphaThroughStack();
    if (isLi7)   fEventAction->AddLi7ThroughStack();
  }
}

