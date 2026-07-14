#ifndef Run_hh
#define Run_hh 1

#include "G4Run.hh"
#include "globals.hh"

class G4ParticleDefinition;

class Run : public G4Run
{
  public:
    Run();
    ~Run() override = default;

    void RecordEvent(const G4Event*) override;
    void Merge(const G4Run*) override;

    // Scoring accumulators
    void AddNeutronCapture()        { fNCapture++; }
    void AddNeutronElastic()        { fNElastic++; }
    void AddFilmEdep(G4double e)    { fFilmEdep += e; fFilmEdep2 += e*e; }
    void AddSensorEdep(G4double e)  { fSensorEdep += e; fSensorEdep2 += e*e; }
    void AddAlphaEscape()           { fAlphaEscape++; }
    void AddLi7Escape()             { fLi7Escape++; }
    void AddAlphaFilmEdep(G4double e)  { fAlphaFilmEdep += e; }
    void AddLi7FilmEdep(G4double e)    { fLi7FilmEdep += e; }
    void AddGamma478()              { fGamma478++; }

    // Getters
    G4int    GetNCapture()       const { return fNCapture; }
    G4int    GetNElastic()       const { return fNElastic; }
    G4double GetFilmEdep()       const { return fFilmEdep; }
    G4double GetFilmEdep2()      const { return fFilmEdep2; }
    G4double GetSensorEdep()     const { return fSensorEdep; }
    G4double GetSensorEdep2()    const { return fSensorEdep2; }
    G4int    GetAlphaEscape()    const { return fAlphaEscape; }
    G4int    GetLi7Escape()      const { return fLi7Escape; }
    G4double GetAlphaFilmEdep()  const { return fAlphaFilmEdep; }
    G4double GetLi7FilmEdep()    const { return fLi7FilmEdep; }
    G4int    GetGamma478()       const { return fGamma478; }

  private:
    G4int    fNCapture      = 0;
    G4int    fNElastic      = 0;
    G4double fFilmEdep      = 0.;
    G4double fFilmEdep2     = 0.;
    G4double fSensorEdep    = 0.;
    G4double fSensorEdep2   = 0.;
    G4int    fAlphaEscape   = 0;
    G4int    fLi7Escape     = 0;
    G4double fAlphaFilmEdep = 0.;
    G4double fLi7FilmEdep   = 0.;
    G4int    fGamma478      = 0;
};

#endif
