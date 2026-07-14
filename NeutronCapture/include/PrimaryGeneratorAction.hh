#ifndef PrimaryGeneratorAction_hh
#define PrimaryGeneratorAction_hh 1

#include "G4VUserPrimaryGeneratorAction.hh"
#include "G4ParticleGun.hh"
#include "globals.hh"

class G4Event;

// ============================================================
// PrimaryGeneratorAction
// Generates thermal neutrons incident on the hexaboride film.
//
// Default configuration:
//   Particle : neutron
//   Energy   : 25 meV (thermal neutron at room temperature)
//   Direction: along +Z axis (perpendicular to film surface)
//   Position : upstream of film, along beam axis
// ============================================================

class PrimaryGeneratorAction : public G4VUserPrimaryGeneratorAction
{
  public:
    PrimaryGeneratorAction();
    ~PrimaryGeneratorAction() override;

    void GeneratePrimaries(G4Event* event) override;

    const G4ParticleGun* GetParticleGun() const { return fParticleGun; }

  private:
    G4ParticleGun* fParticleGun;
};

#endif
