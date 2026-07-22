#ifndef PrimaryGeneratorAction_h
#define PrimaryGeneratorAction_h 1

#include "G4VUserPrimaryGeneratorAction.hh"
#include "globals.hh"

class DetectorConstruction;
class G4ParticleGun;
class G4Event;

class PrimaryGeneratorAction : public G4VUserPrimaryGeneratorAction
{
public:
  explicit PrimaryGeneratorAction(const DetectorConstruction* detector);
  ~PrimaryGeneratorAction() override;

  void GeneratePrimaries(G4Event* event) override;

  // /gun/energy is registered automatically by G4ParticleGun -- no
  // custom messenger needed. Select one of the 7 spec lines per run:
  //   /gun/energy 59.5 keV    Am-241
  //   /gun/energy 186 keV     U-235 (HEU signature)
  //   /gun/energy 414 keV     Pu-239
  //   /gun/energy 662 keV     Cs-137 (default, canonical RDD source)
  //   /gun/energy 1173 keV    Co-60 line 1
  //   /gun/energy 1332 keV    Co-60 line 2
  //   /gun/energy 2614 keV    Tl-208
  G4ParticleGun* GetParticleGun() const { return fParticleGun; }

private:
  G4ParticleGun* fParticleGun;
  const DetectorConstruction* fDetector;
};

#endif

