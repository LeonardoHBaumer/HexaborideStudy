// AttenuationCalc.cc
//
// Standalone utility for ScintillationStudy.
//
// Part 1 of the spec: for each material, t99 at 2614 keV (Tl-208) --
// the thickness where total interaction probability (photoelectric +
// Compton + pair, no Rayleigh) reaches 99%. Sets the upper bound of
// the Part 2 thickness sweep per material.
//
// Also computes mu at all 7 spec energies for every material, and
// writes analysis/mu_reference.csv -- the reference table
// plot_validation.py uses to compare simulated total interaction
// efficiency against the analytic model P = 1 - exp(-mu*t), using the
// SAME physics (G4EmStandardPhysics cross sections) the full
// simulation runs on, rather than an external table like NIST XCOM.
//
// mu = mu_phot + mu_compt + mu_conv. Rayleigh (coherent) scattering is
// deliberately EXCLUDED: it is elastic and deposits no energy, so it
// would not register as an interaction under the "total interaction
// efficiency = any energy deposit" definition used in Part 2.
//
// This program builds no beam and runs no events beyond BeamOn(1),
// which only exists to force Geant4 to build physics/cross-section
// tables before G4EmCalculator is used (Initialize() alone does not
// build them -- see the header note below).
//
// Build:
//   cd ScintillationStudy/tools
//   mkdir -p build && cd build
//   cmake ..
//   make -j4
//
// Run (from tools/build/ -- writes to ../../analysis/mu_reference.csv,
// so that directory must already exist):
//   ./AttenuationCalc

#include "ScintillatorMaterials.hh"

#include "G4RunManagerFactory.hh"
#include "G4VUserDetectorConstruction.hh"
#include "G4VUserPhysicsList.hh"
#include "G4VUserPrimaryGeneratorAction.hh"
#include "G4VModularPhysicsList.hh"
#include "G4EmStandardPhysics.hh"
#include "G4DecayPhysics.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4ParticleGun.hh"
#include "G4ParticleTable.hh"
#include "G4Event.hh"

#include "G4EmCalculator.hh"

#include <iostream>
#include <iomanip>
#include <fstream>
#include <cmath>
#include <vector>

namespace {

// 7 spec energies (keV). Co-60's two lines are two independent
// monoenergetic points, not a coincidence source (see project notes).
const std::vector<G4double> kEnergiesKeV = {59.5, 186, 414, 662, 1173, 1332, 2614};

class MinimalDetector : public G4VUserDetectorConstruction
{
public:
  G4VPhysicalVolume* Construct() override
  {
    G4NistManager* nist = G4NistManager::Instance();
    G4Material* vacuum = nist->FindOrBuildMaterial("G4_Galactic");

    G4double worldSize = 10 * m;
    G4Box* worldBox = new G4Box("World", worldSize / 2, worldSize / 2, worldSize / 2);
    G4LogicalVolume* worldLog = new G4LogicalVolume(worldBox, vacuum, "World");
    G4VPhysicalVolume* worldPhys = new G4PVPlacement(
        nullptr, G4ThreeVector(), worldLog, "World", nullptr, false, 0);

    const auto& names = ScintillatorMaterials::Instance()->MaterialNames();
    G4double spacing = 0.5 * m;
    G4int i = 0;
    for (const auto& name : names) {
      G4Material* mat = ScintillatorMaterials::Instance()->GetMaterial(name);
      G4Box* box = new G4Box(name, 1 * cm, 1 * cm, 1 * cm);
      G4LogicalVolume* log = new G4LogicalVolume(box, mat, name);
      new G4PVPlacement(nullptr, G4ThreeVector(0, 0, (i - 3) * spacing),
                         log, name, worldLog, false, 0);
      ++i;
    }
    return worldPhys;
  }
};

class MinimalPhysics : public G4VModularPhysicsList
{
public:
  MinimalPhysics()
  {
    RegisterPhysics(new G4EmStandardPhysics());
    RegisterPhysics(new G4DecayPhysics());
  }
};

class MinimalGenerator : public G4VUserPrimaryGeneratorAction
{
public:
  MinimalGenerator()
  {
    fGun = new G4ParticleGun(1);
    G4ParticleDefinition* gamma =
        G4ParticleTable::GetParticleTable()->FindParticle("gamma");
    fGun->SetParticleDefinition(gamma);
    fGun->SetParticleEnergy(2614 * keV);
    fGun->SetParticlePosition(G4ThreeVector());
    fGun->SetParticleMomentumDirection(G4ThreeVector(0, 0, 1));
  }
  ~MinimalGenerator() override { delete fGun; }
  void GeneratePrimaries(G4Event* evt) override { fGun->GeneratePrimaryVertex(evt); }

private:
  G4ParticleGun* fGun;
};

G4double ComputeMuPerCm(G4EmCalculator& emCalc, const G4String& name, G4double energy)
{
  G4double muPhot = emCalc.ComputeCrossSectionPerVolume(energy, "gamma", "phot", name);
  G4double muCompt = emCalc.ComputeCrossSectionPerVolume(energy, "gamma", "compt", name);
  G4double muConv = emCalc.ComputeCrossSectionPerVolume(energy, "gamma", "conv", name);
  G4double mu = muPhot + muCompt + muConv; // internal units: 1/mm
  return mu / (1.0 / cm);
}

} // namespace

int main()
{
  auto* runManager = G4RunManagerFactory::CreateRunManager(G4RunManagerType::SerialOnly);

  runManager->SetUserInitialization(new MinimalDetector());
  runManager->SetUserInitialization(new MinimalPhysics());
  runManager->SetUserAction(new MinimalGenerator());

  runManager->Initialize();

  // Initialize() alone does NOT build EM physics/cross-section tables --
  // that happens during RunInitialization, which only runs inside
  // BeamOn(). Without this, G4EmCalculator dereferences unbuilt tables
  // and segfaults. One event is enough; its result is discarded (no
  // RunAction/EventAction is registered, so nothing is scored from it).
  runManager->BeamOn(1);

  G4EmCalculator emCalc;
  const auto& names = ScintillatorMaterials::Instance()->MaterialNames();

  // -- Part 1: t99 at 2614 keV -----------------------------------------
  const G4double target = 0.99;
  const G4double lnFactor = -std::log(1.0 - target); // -ln(0.01) = 4.60517

  std::cout << std::endl;
  std::cout << "================================================================" << std::endl;
  std::cout << " AttenuationCalc -- Part 1: t99 at 2614 keV (Tl-208)" << std::endl;
  std::cout << "================================================================" << std::endl;
  std::cout << std::left << std::setw(12) << "Material"
            << std::right << std::setw(14) << "mu (1/cm)"
            << std::setw(14) << "t99 (cm)" << std::endl;
  std::cout << "----------------------------------------------------------------" << std::endl;

  for (const auto& name : names) {
    G4double mu = ComputeMuPerCm(emCalc, name, 2614 * keV);
    G4double t99_cm = (mu > 0) ? (lnFactor / mu) : 0.0;
    std::cout << std::left << std::setw(12) << name
              << std::right << std::setw(14) << std::fixed << std::setprecision(4) << mu
              << std::setw(14) << std::setprecision(3) << t99_cm << std::endl;
  }

  // -- mu at all 7 spec energies, for plot_validation.py -----------------
  std::cout << std::endl;
  std::cout << "================================================================" << std::endl;
  std::cout << " mu (1/cm) at all 7 spec energies" << std::endl;
  std::cout << "================================================================" << std::endl;
  std::cout << std::left << std::setw(12) << "Material";
  for (auto e : kEnergiesKeV) std::cout << std::right << std::setw(12) << e;
  std::cout << std::endl;

  std::ofstream csv("../../analysis/mu_reference.csv");
  csv << "Material,Energy_keV,Mu_per_cm\n";

  for (const auto& name : names) {
    std::cout << std::left << std::setw(12) << name;
    for (auto e : kEnergiesKeV) {
      G4double mu = ComputeMuPerCm(emCalc, name, e * keV);
      std::cout << std::right << std::setw(12) << std::fixed << std::setprecision(4) << mu;
      csv << name << "," << e << "," << mu << "\n";
    }
    std::cout << std::endl;
  }
  csv.close();
  std::cout << "----------------------------------------------------------------" << std::endl;
  std::cout << "Wrote ../../analysis/mu_reference.csv" << std::endl;
  std::cout << std::endl;

  std::exit(0); // avoids the known Geant4 teardown-order crash in minimal standalone apps
}
