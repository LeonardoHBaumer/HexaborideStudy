// PracticalPINViz.cc
//
// Standalone, visualization-only Geant4 app. Rebuilds the PracticalPIN
// layer stack from NeutronCapture/src/DetectorConstruction.cc, but with
// EXAGGERATED thicknesses so every layer is visible in a 3D render --
// the real geometry ranges from 0.05 um to 499.60 um (~10,000x), which
// would make the front/back stack invisible at true scale.
//
// This file does NOT modify, include, or link against
// NeutronCapture/src/DetectorConstruction.cc in any way. It only reuses
// materials/HexaborideMaterials.cc (already used read-only, exactly like
// DetectorConstruction.cc does), so NeutronCapture's validated results
// are completely unaffected by this tool's existence.
//
// This program never fires a beam -- it exists purely to open the Qt/
// OpenGL visualizer and let you navigate/screenshot the geometry.
//
// Build:
//   cd HexaborideStudy/PracticalPINViz
//   mkdir -p build && cd build
//   cmake ..
//   make -j4
//
// Run (interactive; opens the Qt visualizer and executes vis.mac):
//   ./PracticalPINViz

#include "HexaborideMaterials.hh"

#include "G4RunManagerFactory.hh"
#include "G4VUserDetectorConstruction.hh"
#include "G4VModularPhysicsList.hh"
#include "G4EmStandardPhysics.hh"
#include "G4VUserPrimaryGeneratorAction.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4ThreeVector.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4ParticleGun.hh"
#include "G4ParticleTable.hh"
#include "G4Event.hh"

#include "G4VisExecutive.hh"
#include "G4UIExecutive.hh"
#include "G4UImanager.hh"

namespace {

// Exaggerated layer thicknesses -- NOT physically representative, chosen
// only so every layer reads clearly in a 3D render. Real values (see
// NeutronCapture/src/DetectorConstruction.cc, ConstructPracticalPIN):
//   Film: variable (swept) | Al anode: 0.05 um | p++ Si: 0.10 um
//   ActiveSi: 499.60 um    | n++ Si:  0.20 um   | Al cathode: 0.25 um
constexpr G4double kFilmT    = 60.  * CLHEP::um;
constexpr G4double kAlAnodeT = 30.  * CLHEP::um;
constexpr G4double kPppT     = 40.  * CLHEP::um;
constexpr G4double kActiveT  = 250. * CLHEP::um;
constexpr G4double kNppT     = 40.  * CLHEP::um;
constexpr G4double kAlCathT  = 30.  * CLHEP::um;

// Transverse face also shrunk from the real 1x1 cm2 (purely so the
// overall shape reads as a stack of slabs from an oblique view, instead
// of an extremely thin, wide card).
constexpr G4double kFaceXY = 600. * CLHEP::um;

class DetectorConstructionViz : public G4VUserDetectorConstruction
{
public:
  G4VPhysicalVolume* Construct() override
  {
    HexaborideMaterials::DefineMaterials();

    G4Material* filmMat  = HexaborideMaterials::GetCaB6(); // representative MB6
    G4Material* silicon  = HexaborideMaterials::GetSi();
    G4Material* vacuum   = HexaborideMaterials::GetVacuum();
    G4Material* aluminum = G4NistManager::Instance()->FindOrBuildMaterial("G4_Al");

    G4double tTotal = kFilmT + kAlAnodeT + kPppT + kActiveT + kNppT + kAlCathT;
    G4double worldZ = tTotal * 1.4;
    G4double worldXY = kFaceXY * 1.4;

    auto solidWorld = new G4Box("World", 0.5 * worldXY, 0.5 * worldXY, 0.5 * worldZ);
    auto logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
    logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());
    auto physWorld = new G4PVPlacement(nullptr, G4ThreeVector(), logicWorld, "World",
                                        nullptr, false, 0, true);

    G4double z = -0.5 * tTotal;

    PlaceLayer("Film", filmMat, kFilmT, z, logicWorld, G4Colour(1.0, 0.5, 0.0, 1.0));
    z += kFilmT;
    PlaceLayer("AlAnode", aluminum, kAlAnodeT, z, logicWorld, G4Colour(0.6, 0.6, 0.6, 1.0));
    z += kAlAnodeT;
    PlaceLayer("Ppp", silicon, kPppT, z, logicWorld, G4Colour(0.5, 0.5, 0.8, 1.0));
    z += kPppT;
    PlaceLayer("ActiveSi", silicon, kActiveT, z, logicWorld, G4Colour(0.0, 0.5, 1.0, 1.0));
    z += kActiveT;
    PlaceLayer("Npp", silicon, kNppT, z, logicWorld, G4Colour(0.3, 0.3, 0.7, 1.0));
    z += kNppT;
    PlaceLayer("AlCathode", aluminum, kAlCathT, z, logicWorld, G4Colour(0.6, 0.6, 0.6, 1.0));

    return physWorld;
  }

private:
  void PlaceLayer(const G4String& name, G4Material* mat, G4double thickness,
                   G4double zStart, G4LogicalVolume* motherLog, const G4Colour& colour)
  {
    G4double zCenter = zStart + 0.5 * thickness;
    auto solid = new G4Box(name, 0.5 * kFaceXY, 0.5 * kFaceXY, 0.5 * thickness);
    auto logic = new G4LogicalVolume(solid, mat, name);
    auto vis = new G4VisAttributes(colour);
    vis->SetForceSolid(true);
    logic->SetVisAttributes(vis);
    new G4PVPlacement(nullptr, G4ThreeVector(0, 0, zCenter), logic, name,
                       motherLog, false, 0, true);
  }
};

class MinimalPhysics : public G4VModularPhysicsList
{
public:
  MinimalPhysics() { RegisterPhysics(new G4EmStandardPhysics()); }
};

// Registered because RunManager::Initialize() requires it, but never
// fired -- this tool never calls /run/beamOn.
class MinimalGenerator : public G4VUserPrimaryGeneratorAction
{
public:
  MinimalGenerator()
  {
    fGun = new G4ParticleGun(1);
    fGun->SetParticleDefinition(G4ParticleTable::GetParticleTable()->FindParticle("gamma"));
    fGun->SetParticleEnergy(1. * CLHEP::keV);
    fGun->SetParticlePosition(G4ThreeVector());
    fGun->SetParticleMomentumDirection(G4ThreeVector(0, 0, 1));
  }
  ~MinimalGenerator() override { delete fGun; }
  void GeneratePrimaries(G4Event* evt) override { fGun->GeneratePrimaryVertex(evt); }

private:
  G4ParticleGun* fGun;
};

} // namespace

int main(int argc, char** argv)
{
  auto* runManager = G4RunManagerFactory::CreateRunManager(G4RunManagerType::SerialOnly);
  runManager->SetUserInitialization(new DetectorConstructionViz());
  runManager->SetUserInitialization(new MinimalPhysics());
  runManager->SetUserAction(new MinimalGenerator());
  runManager->Initialize();

  auto* visManager = new G4VisExecutive();
  visManager->Initialize();

  auto* UImanager = G4UImanager::GetUIpointer();

  auto* ui = new G4UIExecutive(argc, argv);
  UImanager->ApplyCommand("/control/execute vis.mac");
  ui->SessionStart();
  delete ui;

  delete visManager;
  delete runManager;
  return 0;
}
