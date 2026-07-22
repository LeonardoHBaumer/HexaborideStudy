#include "PhysicsList.hh"
#include "G4EmStandardPhysics.hh"
#include "G4DecayPhysics.hh"
#include "G4RadioactiveDecayPhysics.hh"

// EM standard physics covers everything Part 1 and Part 2 need: gamma
// photoelectric/Compton/pair/Rayleigh, plus secondary e-/e+ transport
// so full-energy-peak events (multi-step Compton + photoelectric
// absorption chains) are tracked correctly. RadioactiveDecayPhysics is
// registered for completeness but is not expected to fire in this
// module -- all sources here are monoenergetic gamma guns, not decaying
// isotopes.
//
// No hadron/neutron physics is registered. Unlike NeutronCapture, this
// module never transports neutrons, so the mandatory HP physics lists
// that module needed (and the silent-zero-capture failure mode tied to
// their environment variables) do not apply here.
PhysicsList::PhysicsList()
{
  RegisterPhysics(new G4EmStandardPhysics());
  RegisterPhysics(new G4DecayPhysics());
  RegisterPhysics(new G4RadioactiveDecayPhysics());
}
