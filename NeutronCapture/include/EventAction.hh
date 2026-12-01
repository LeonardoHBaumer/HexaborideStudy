#ifndef EventAction_hh
#define EventAction_hh 1

#include "G4UserEventAction.hh"
#include "globals.hh"
#include <map>

class G4Event;

// Three distinct quantities are scored per event, and they must not be
// confused with one another:
//
//   Emitted  : the product was created by the capture reaction, whether
//              or not it ever leaves the film.
//   Escaped  : the product left the film in ANY direction, including
//              backwards, away from the sensor.
//   ToSensor : the product crossed the film/sensor boundary and entered
//              the silicon. This is the only one that can produce signal.
//
// Emitted >= Escaped >= ToSensor, always.

class EventAction : public G4UserEventAction
{
  public:
    EventAction();
    ~EventAction() override = default;

    void BeginOfEventAction(const G4Event*) override;
    void EndOfEventAction(const G4Event*)   override;

    // Energy deposition
    void AddFilmEdep(G4double e)      { fFilmEdep += e; }
    void AddSensorEdep(G4double e)    { fSensorEdep += e; }
    void AddAlphaFilmEdep(G4double e) { fAlphaFilmEdep += e; }
    void AddLi7FilmEdep(G4double e)   { fLi7FilmEdep += e; }
    // Energy deposited in the film by any particle other than alpha and
    // Li-7. Includes gamma Compton electrons, delta rays, and any other
    // secondary. Used to compute the tight residual bound on H1.
    void AddOtherFilmEdep(G4double e) { fOtherFilmEdep += e; }


    // Capture flag
    void SetCaptureFlag()             { fCaptureFlag = true; }

    // Production (called from TrackingAction when the track is created)
    void AddAlphaEmitted()            { fAlphaEmitted++; }
    void AddLi7Emitted()              { fLi7Emitted++; }

    // Escape from film in any direction
    void SetAlphaEscapeFlag()         { fAlphaEscapeFlag = true; }
    void SetLi7EscapeFlag()           { fLi7EscapeFlag = true; }

    // Crossing into the silicon sensor
    void AddAlphaToSensor()           { fAlphaToSensor++; }
    void AddLi7ToSensor()             { fLi7ToSensor++; }
    // Forward escape: product leaves the film through the +Z face,
    // i.e. towards where a readout would sit. Defined with or without
    // an actual sensor present, so it works in FilmSlab geometry.

    void AddAlphaForward()            { fAlphaForward++; }
    void AddLi7Forward()              { fLi7Forward++; }
    // Crossed the full front stack (Al anode + p++ Si) into ActiveSi.
    // Only defined in PracticalPIN geometry.
    void AddAlphaThroughStack()       { fAlphaThroughStack++; }
    void AddLi7ThroughStack()         { fLi7ThroughStack++; }
    // Emitted inside the film by the de-excitation of the Li-7 recoil.
    void AddGamma478()                { fGamma478++; }

    // Left the film still carrying its full 478 keV, i.e. it crossed
    // the boundary without having Compton-scattered on the way out.
    void AddGamma478Escaped()         { fGamma478Escaped++; }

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

  private:
    G4double fFilmEdep;
    G4double fSensorEdep;
    G4double fAlphaFilmEdep;
    G4double fLi7FilmEdep;
    G4double fOtherFilmEdep;

    G4bool   fCaptureFlag;

    G4int    fAlphaEmitted;
    G4int    fLi7Emitted;

    G4bool   fAlphaEscapeFlag;
    G4bool   fLi7EscapeFlag;

    G4int    fAlphaToSensor;
    G4int    fLi7ToSensor;

    G4int    fAlphaForward;
    G4int    fLi7Forward;

    G4int    fAlphaThroughStack;
    G4int    fLi7ThroughStack;

    G4int    fGamma478;
    G4int    fGamma478Escaped;
    G4int    fGamma478Interacted;
    std::map<G4int, G4bool> fGamma478Tracks;
};

#endif
