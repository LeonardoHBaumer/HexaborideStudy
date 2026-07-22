#include "SteppingAction.hh"
#include "EventAction.hh"

#include "G4Step.hh"
#include "G4VPhysicalVolume.hh"
#include "G4StepPoint.hh"

SteppingAction::SteppingAction(EventAction* eventAction)
  : fEventAction(eventAction)
{
}

void SteppingAction::UserSteppingAction(const G4Step* step)
{
  G4double edep = step->GetTotalEnergyDeposit();
  if (edep <= 0.0) return;

  G4VPhysicalVolume* volume = step->GetPreStepPoint()->GetPhysicalVolume();
  if (!volume) return;

  if (volume->GetName() == "Scintillator") {
    fEventAction->AddEdep(edep);
  }
}
