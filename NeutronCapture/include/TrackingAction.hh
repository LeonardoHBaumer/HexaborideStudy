#ifndef TrackingAction_hh
#define TrackingAction_hh 1

#include "G4UserTrackingAction.hh"
#include "globals.hh"

class EventAction;

class TrackingAction : public G4UserTrackingAction
{
  public:
    TrackingAction(EventAction* eventAction);
    ~TrackingAction() override = default;

    void PreUserTrackingAction(const G4Track*)  override;
    void PostUserTrackingAction(const G4Track*) override;

  private:
    EventAction* fEventAction;
};

#endif
