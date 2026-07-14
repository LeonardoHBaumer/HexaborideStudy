#ifndef PhysicsList_hh
#define PhysicsList_hh 1

#include "G4VModularPhysicsList.hh"
#include "globals.hh"

// ============================================================
// PhysicsList
// Modular physics list for neutron capture in hexaborides.
//
// Modules included:
//   1. G4EmStandardPhysics       — EM processes for electrons,
//                                   gammas, positrons
//   2. G4HadronElasticPhysicsHP  — Neutron elastic scattering
//                                   with high-precision data
//                                   (G4NDL database)
//   3. G4HadronPhysicsQGSP_BIC_HP — Neutron capture, inelastic
//                                   scattering with HP data
//                                   Required for B-10(n,a)Li-7
//   4. G4IonPhysics               — Transport of alpha and Li-7
//                                   recoil ions
//   5. G4RadioactiveDecayPhysics  — Decay of any radioactive
//                                   isotopes produced
//   6. G4DecayPhysics             — General particle decay
//
// ============================================================

class PhysicsList : public G4VModularPhysicsList
{
  public:
    PhysicsList();
    ~PhysicsList() override = default;

    void SetCuts() override;
};

#endif
