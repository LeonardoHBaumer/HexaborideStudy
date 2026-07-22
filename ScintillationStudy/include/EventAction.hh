#ifndef EventAction_h
#define EventAction_h 1

#include "G4UserEventAction.hh"
#include "globals.hh"

class RunAction;
class G4Event;

// Accumulates total energy deposited in the Scintillator volume across
// one event, then reports the total to RunAction at the end of the
// event. SteppingAction feeds this via AddEdep().
class EventAction : public G4UserEventAction
{
public:
  explicit EventAction(RunAction* runAction);
  ~EventAction() override = default;

  void BeginOfEventAction(const G4Event* event) override;
  void EndOfEventAction(const G4Event* event) override;

  void AddEdep(G4double edep) { fEdep += edep; }

private:
  RunAction* fRunAction;
  G4double fEdep;
};

#endif
