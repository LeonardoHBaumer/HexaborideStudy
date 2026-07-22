#ifndef SteppingAction_h
#define SteppingAction_h 1

#include "G4UserSteppingAction.hh"
#include "globals.hh"

class EventAction;
class G4Step;

// Adds every energy deposit that happens inside the "Scintillator"
// volume to the current event's running total. Anything deposited
// upstream (world vacuum -- never happens) or by a secondary that
// leaves the crystal without depositing simply is not counted. This
// matches the spec's definitions exactly: "total interaction
// efficiency = any energy deposit in the crystal", "full-energy peak =
// deposit equals E_incident".
class SteppingAction : public G4UserSteppingAction
{
public:
  explicit SteppingAction(EventAction* eventAction);
  ~SteppingAction() override = default;

  void UserSteppingAction(const G4Step* step) override;

private:
  EventAction* fEventAction;
};

#endif
