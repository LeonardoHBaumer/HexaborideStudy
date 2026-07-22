#include "EventAction.hh"
#include "RunAction.hh"
#include "G4SystemOfUnits.hh"
#include "G4Event.hh"

EventAction::EventAction(RunAction* runAction)
  : fRunAction(runAction), fEdep(0.0)
{
}

void EventAction::BeginOfEventAction(const G4Event* /*event*/)
{
  fEdep = 0.0;
}

void EventAction::EndOfEventAction(const G4Event* /*event*/)
{
  fRunAction->RecordEvent(fEdep / keV);
}
