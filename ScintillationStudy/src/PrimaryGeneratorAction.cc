#include "PrimaryGeneratorAction.hh"
#include "DetectorConstruction.hh"

#include "G4ParticleGun.hh"
#include "G4ParticleTable.hh"
#include "G4ParticleDefinition.hh"
#include "G4SystemOfUnits.hh"
#include "G4Event.hh"

PrimaryGeneratorAction::PrimaryGeneratorAction(const DetectorConstruction* detector)
  : fDetector(detector)
{
  fParticleGun = new G4ParticleGun(1);

  G4ParticleDefinition* gamma =
      G4ParticleTable::GetParticleTable()->FindParticle("gamma");
  fParticleGun->SetParticleDefinition(gamma);

  // Default: Cs-137, 662 keV, the canonical RDD source from the spec.
  // Override per run with /gun/energy <value> <unit>.
  fParticleGun->SetParticleEnergy(662 * keV);
  fParticleGun->SetParticleMomentumDirection(G4ThreeVector(0, 0, 1));
}

PrimaryGeneratorAction::~PrimaryGeneratorAction()
{
  delete fParticleGun;
}

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event)
{
  // Normal-incidence pencil beam entering exactly at the slab's front
  // face. Queried every event (not cached) so the source stays
  // correctly positioned even if thickness changes mid-session.
  G4double halfZ = fDetector->GetThickness() / 2.0;
  fParticleGun->SetParticlePosition(G4ThreeVector(0, 0, -halfZ));
  fParticleGun->GeneratePrimaryVertex(event);
}
