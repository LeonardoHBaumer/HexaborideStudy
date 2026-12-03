#include "PhysicsList.hh"

#include "G4EmStandardPhysics.hh"
#include "G4EmParameters.hh"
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
  auto* emPhysics = new G4EmStandardPhysics();

  // Step limitation for ions and electrons. The Geant4 default (step <= 20 %
  // of the range, <= 0.1 mm for ions) is far too coarse for the 1-5 um ranges
  // of the B-10(n,alpha)Li-7 products: it shortens the Li-7 range by ~20 %
  // and distorts the straggling (see verificacion_fisica_NeutronCapture.md).
  // (0.01, 0.05 um) reproduces SRIM ranges in silicon within ~3 %.
  // It must be set AFTER G4EmStandardPhysics is constructed, because that
  // constructor resets the parameters to their defaults.
  auto* emPar = G4EmParameters::Instance();
  emPar->SetStepFunction(0.01, 0.05*um);
  emPar->SetStepFunctionIons(0.01, 0.05*um);
  emPar->SetStepFunctionLightIons(0.01, 0.05*um);

  RegisterPhysics(emPhysics);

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
