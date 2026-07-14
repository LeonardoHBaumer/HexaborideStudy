#include "Run.hh"
#include "G4Event.hh"

Run::Run()
: G4Run()
{}

void Run::RecordEvent(const G4Event* event)
{
  G4Run::RecordEvent(event);
}

void Run::Merge(const G4Run* run)
{
  const Run* localRun = static_cast<const Run*>(run);

  fNCapture      += localRun->fNCapture;
  fNElastic      += localRun->fNElastic;
  fFilmEdep      += localRun->fFilmEdep;
  fFilmEdep2     += localRun->fFilmEdep2;
  fSensorEdep    += localRun->fSensorEdep;
  fSensorEdep2   += localRun->fSensorEdep2;
  fAlphaEscape   += localRun->fAlphaEscape;
  fLi7Escape     += localRun->fLi7Escape;
  fAlphaFilmEdep += localRun->fAlphaFilmEdep;
  fLi7FilmEdep   += localRun->fLi7FilmEdep;
  fGamma478      += localRun->fGamma478;

  G4Run::Merge(run);
}
