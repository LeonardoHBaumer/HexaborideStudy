#include "PhysicsList.hh"

#include "G4EmStandardPhysics.hh"
#include "G4HadronElasticPhysicsHP.hh"
#include "G4HadronPhysicsQGSP_BIC_HP.hh"
#include "G4IonPhysics.hh"
#include "G4RadioactiveDecayPhysics.hh"
#include "G4DecayPhysics.hh"
#include "G4SystemOfUnits.hh"

PhysicsList::PhysicsList()
: G4VModularPhysicsList()
{
  SetVerboseLevel(1);

  // Electromagnetic processes
  RegisterPhysics(new G4EmStandardPhysics());

  // General particle decay
  RegisterPhysics(new G4DecayPhysics());

  // Radioactive decay of produced isotopes
  RegisterPhysics(new G4RadioactiveDecayPhysics());

  // Neutron high-precision elastic scattering
  RegisterPhysics(new G4HadronElasticPhysicsHP());

  // Neutron high-precision inelastic and capture processes
  // Includes B-10(n,alpha)Li-7 reaction
  RegisterPhysics(new G4HadronPhysicsQGSP_BIC_HP());

  // Ion transport for alpha and Li-7 recoil
  RegisterPhysics(new G4IonPhysics());
}

void PhysicsList::SetCuts()
{
  // Production threshold: 1 um for all particles
  // Appropriate for micrometer-scale film geometries
  SetCutValue(1.*um, "gamma");
  SetCutValue(1.*um, "e-");
  SetCutValue(1.*um, "e+");
  SetCutValue(1.*um, "proton");
}
