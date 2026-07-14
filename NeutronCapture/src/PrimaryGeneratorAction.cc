#include "PrimaryGeneratorAction.hh"

#include "G4ParticleTable.hh"
#include "G4ParticleDefinition.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4LogicalVolumeStore.hh"
#include "G4LogicalVolume.hh"
#include "G4Box.hh"
#include "G4Event.hh"

PrimaryGeneratorAction::PrimaryGeneratorAction()
{
  fParticleGun = new G4ParticleGun(1);

  G4ParticleTable* particleTable = G4ParticleTable::GetParticleTable();
  G4ParticleDefinition* neutron =
    particleTable->FindParticle("neutron");
  fParticleGun->SetParticleDefinition(neutron);

  fParticleGun->SetParticleEnergy(25.*1e-3*eV);
  fParticleGun->SetParticleMomentumDirection(G4ThreeVector(0., 0., 1.));
}

PrimaryGeneratorAction::~PrimaryGeneratorAction()
{
  delete fParticleGun;
}

void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event)
{
  // Position the neutron at the upstream edge of the world volume
  // so it always starts just before the film regardless of thickness
  G4double worldZHalf = 0.5*mm;  // default fallback

  G4LogicalVolume* worldLV =
    G4LogicalVolumeStore::GetInstance()->GetVolume("World");
  if (worldLV) {
    G4Box* worldBox = dynamic_cast<G4Box*>(worldLV->GetSolid());
    if (worldBox) {
      worldZHalf = worldBox->GetZHalfLength();
    }
  }

  // Start at the upstream face of the world, on axis
  fParticleGun->SetParticlePosition(
    G4ThreeVector(0., 0., -worldZHalf + 1.*nm));

  fParticleGun->GeneratePrimaryVertex(event);
}
