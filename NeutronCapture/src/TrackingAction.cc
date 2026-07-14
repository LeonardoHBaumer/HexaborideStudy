#include "TrackingAction.hh"
#include "EventAction.hh"

#include "G4Track.hh"
#include "G4VProcess.hh"
#include "G4SystemOfUnits.hh"

TrackingAction::TrackingAction(EventAction* eventAction)
: fEventAction(eventAction)
{}

void TrackingAction::PreUserTrackingAction(const G4Track* track)
{
  // Primaries are not capture products
  if (track->GetParentID() == 0) return;

  G4String particleName = track->GetDefinition()->GetParticleName();

  G4String creatorProcess = "";
  if (track->GetCreatorProcess()) {
    creatorProcess = track->GetCreatorProcess()->GetProcessName();
  }

  // Only count products of the neutron-induced reaction.
  // B-10(n,alpha)Li-7 is registered by Geant4 as "neutronInelastic".
  const G4bool fromCapture = (creatorProcess == "nCapture" ||
                              creatorProcess == "neutronInelastic");
  if (!fromCapture) return;

  // Emission counters: incremented once, at track creation, regardless
  // of whether the product ever leaves the film.
  if (particleName == "alpha") {
    fEventAction->AddAlphaEmitted();
    fEventAction->SetCaptureFlag();
  }
  else if (particleName == "Li7") {
    fEventAction->AddLi7Emitted();
  }
}

void TrackingAction::PostUserTrackingAction(const G4Track*)
{}
