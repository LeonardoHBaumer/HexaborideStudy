#include "DetectorConstruction.hh"
#include "DetectorMessenger.hh"
#include "HexaborideMaterials.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"
#include "G4RunManager.hh"
#include "G4NistManager.hh"

#include "G4GeometryManager.hh"
#include "G4PhysicalVolumeStore.hh"
#include "G4LogicalVolumeStore.hh"
#include "G4SolidStore.hh"

DetectorConstruction::DetectorConstruction()
: fFilmMaterialName("CaB6"),
  fFilmThickness(3.*um),
  fGeometryMode("FilmSlab"),
  fFilmLogical(nullptr),
  fSensorLogical(nullptr),
  fActiveSiLogical(nullptr),
  fPppLogical(nullptr),
  fMessenger(nullptr)
{
  HexaborideMaterials::DefineMaterials();
  fMessenger = new DetectorMessenger(this);
}

DetectorConstruction::~DetectorConstruction()
{
  delete fMessenger;
}

G4VPhysicalVolume* DetectorConstruction::Construct()
{
  // Clean old geometry before rebuilding.
  // Without this, each rebuild leaves stale World/Film volumes in the
  // stores, and lookups by name return the wrong (obsolete) volume.
  G4GeometryManager::GetInstance()->OpenGeometry();
  G4PhysicalVolumeStore::GetInstance()->Clean();
  G4LogicalVolumeStore::GetInstance()->Clean();
  G4SolidStore::GetInstance()->Clean();

  fFilmLogical   = nullptr;
  fSensorLogical = nullptr;
  fActiveSiLogical  = nullptr;

if (fGeometryMode == "FilmOnSi") {
    return ConstructFilmOnSi();
  } else if (fGeometryMode == "PracticalPIN") {
    return ConstructPracticalPIN();
  } else {
    return ConstructFilmSlab();
  }
}
void DetectorConstruction::ConstructSDandField() {}

// ============================================================
// GEOMETRY 1: Film slab alone in vacuum
// Neutron enters from -Z, film centered at origin
// Corresponds to slides 6-14 of the presentation
// ============================================================
G4VPhysicalVolume* DetectorConstruction::ConstructFilmSlab()
{
  // Get film material
  G4Material* filmMat = nullptr;
  if      (fFilmMaterialName == "CaB6")     filmMat = HexaborideMaterials::GetCaB6();
  else if (fFilmMaterialName == "SrB6")     filmMat = HexaborideMaterials::GetSrB6();
  else if (fFilmMaterialName == "BaB6")     filmMat = HexaborideMaterials::GetBaB6();
  else if (fFilmMaterialName == "CaB6_B10") filmMat = HexaborideMaterials::GetCaB6_B10();
  else if (fFilmMaterialName == "B10_elem") filmMat = HexaborideMaterials::GetB10_elem();
  else if (fFilmMaterialName == "SrB6_B10") filmMat = HexaborideMaterials::GetSrB6_B10();
  else if (fFilmMaterialName == "BaB6_B10")     filmMat = HexaborideMaterials::GetBaB6_B10();
  else if (fFilmMaterialName == "CaB6_Li1")     filmMat = HexaborideMaterials::GetCaB6_Li1();
  else if (fFilmMaterialName == "CaB6_Li25")    filmMat = HexaborideMaterials::GetCaB6_Li25();
  else if (fFilmMaterialName == "SrB6_Li1")     filmMat = HexaborideMaterials::GetSrB6_Li1();
  else if (fFilmMaterialName == "SrB6_Li25")    filmMat = HexaborideMaterials::GetSrB6_Li25();
  else if (fFilmMaterialName == "BaB6_Li1")     filmMat = HexaborideMaterials::GetBaB6_Li1();
  else if (fFilmMaterialName == "BaB6_Li25")    filmMat = HexaborideMaterials::GetBaB6_Li25();
  else if (fFilmMaterialName == "CaB6_B10_Li1")  filmMat = HexaborideMaterials::GetCaB6_B10_Li1();
  else if (fFilmMaterialName == "CaB6_B10_Li25") filmMat = HexaborideMaterials::GetCaB6_B10_Li25();
  else if (fFilmMaterialName == "SrB6_B10_Li1")  filmMat = HexaborideMaterials::GetSrB6_B10_Li1();
  else if (fFilmMaterialName == "SrB6_B10_Li25") filmMat = HexaborideMaterials::GetSrB6_B10_Li25();
  else if (fFilmMaterialName == "BaB6_B10_Li1")  filmMat = HexaborideMaterials::GetBaB6_B10_Li1();
  else if (fFilmMaterialName == "BaB6_B10_Li25") filmMat = HexaborideMaterials::GetBaB6_B10_Li25();
  else {
    G4cerr << "Unknown material: " << fFilmMaterialName
           << ". Using CaB6." << G4endl;
    filmMat = HexaborideMaterials::GetCaB6();
  }
  G4Material* vacuum = HexaborideMaterials::GetVacuum();

  // World: vacuum box large enough to contain film
  G4double worldXY = 1.*cm;
  G4double worldZ  = fFilmThickness * 10.;
  if (worldZ < 1.*um) worldZ = 1.*um;

  auto solidWorld = new G4Box("World",
                               0.5*worldXY, 0.5*worldXY, 0.5*worldZ);
  auto logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
  auto physWorld  = new G4PVPlacement(nullptr, G4ThreeVector(),
                                      logicWorld, "World",
                                      nullptr, false, 0, true);

  // Film slab centered at origin
  auto solidFilm = new G4Box("Film",
                              0.5*worldXY, 0.5*worldXY, 0.5*fFilmThickness);
  fFilmLogical   = new G4LogicalVolume(solidFilm, filmMat, "Film");
  new G4PVPlacement(nullptr, G4ThreeVector(),
                    fFilmLogical, "Film",
                    logicWorld, false, 0, true);

  // No sensor in this geometry
  fSensorLogical = nullptr;

  // Visualization
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());
  G4VisAttributes filmVis(G4Colour(1.0, 0.5, 0.0, 0.7)); // orange
  filmVis.SetForceSolid(true);
  fFilmLogical->SetVisAttributes(filmVis);

  G4cout << "Geometry: FilmSlab" << G4endl
         << "  Material : " << fFilmMaterialName << G4endl
         << "  Thickness: " << fFilmThickness/um << " um" << G4endl;

  return physWorld;
}

// ============================================================
// GEOMETRY 2: Film on ideal Si sensor
// Neutron enters from -Z through film into Si sensor
// Corresponds to slides 15-16 of the presentation
// ============================================================
G4VPhysicalVolume* DetectorConstruction::ConstructFilmOnSi()
{
  G4Material* filmMat = nullptr;
  if      (fFilmMaterialName == "CaB6")     filmMat = HexaborideMaterials::GetCaB6();
  else if (fFilmMaterialName == "SrB6")     filmMat = HexaborideMaterials::GetSrB6();
  else if (fFilmMaterialName == "BaB6")     filmMat = HexaborideMaterials::GetBaB6();
  else if (fFilmMaterialName == "CaB6_B10") filmMat = HexaborideMaterials::GetCaB6_B10();
  else if (fFilmMaterialName == "B10_elem") filmMat = HexaborideMaterials::GetB10_elem();
  else if (fFilmMaterialName == "SrB6_B10") filmMat = HexaborideMaterials::GetSrB6_B10();
  else if (fFilmMaterialName == "BaB6_B10")     filmMat = HexaborideMaterials::GetBaB6_B10();
  else if (fFilmMaterialName == "CaB6_Li1")     filmMat = HexaborideMaterials::GetCaB6_Li1();
  else if (fFilmMaterialName == "CaB6_Li25")    filmMat = HexaborideMaterials::GetCaB6_Li25();
  else if (fFilmMaterialName == "SrB6_Li1")     filmMat = HexaborideMaterials::GetSrB6_Li1();
  else if (fFilmMaterialName == "SrB6_Li25")    filmMat = HexaborideMaterials::GetSrB6_Li25();
  else if (fFilmMaterialName == "BaB6_Li1")     filmMat = HexaborideMaterials::GetBaB6_Li1();
  else if (fFilmMaterialName == "BaB6_Li25")    filmMat = HexaborideMaterials::GetBaB6_Li25();
  else if (fFilmMaterialName == "CaB6_B10_Li1")  filmMat = HexaborideMaterials::GetCaB6_B10_Li1();
  else if (fFilmMaterialName == "CaB6_B10_Li25") filmMat = HexaborideMaterials::GetCaB6_B10_Li25();
  else if (fFilmMaterialName == "SrB6_B10_Li1")  filmMat = HexaborideMaterials::GetSrB6_B10_Li1();
  else if (fFilmMaterialName == "SrB6_B10_Li25") filmMat = HexaborideMaterials::GetSrB6_B10_Li25();
  else if (fFilmMaterialName == "BaB6_B10_Li1")  filmMat = HexaborideMaterials::GetBaB6_B10_Li1();
  else if (fFilmMaterialName == "BaB6_B10_Li25") filmMat = HexaborideMaterials::GetBaB6_B10_Li25();
  else {
    G4cerr << "Unknown material: " << fFilmMaterialName
           << ". Using CaB6." << G4endl;
    filmMat = HexaborideMaterials::GetCaB6();
  }
  G4Material* silicon = HexaborideMaterials::GetSi();
  G4Material* vacuum  = HexaborideMaterials::GetVacuum();

  // Si sensor thickness: 500 um (ideal sensor)
  G4double sensorThickness = 500.*um;
  G4double worldXY = 1.*cm;
  G4double worldZ  = fFilmThickness + sensorThickness + 10.*um;

  // World
  auto solidWorld = new G4Box("World",
                               0.5*worldXY, 0.5*worldXY, 0.5*worldZ);
  auto logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
  auto physWorld  = new G4PVPlacement(nullptr, G4ThreeVector(),
                                      logicWorld, "World",
                                      nullptr, false, 0, true);

  // Film placed at upstream half of world
  G4double filmZ = -0.5*sensorThickness;
  auto solidFilm = new G4Box("Film",
                              0.5*worldXY, 0.5*worldXY, 0.5*fFilmThickness);
  fFilmLogical   = new G4LogicalVolume(solidFilm, filmMat, "Film");
  new G4PVPlacement(nullptr, G4ThreeVector(0, 0, filmZ),
                    fFilmLogical, "Film",
                    logicWorld, false, 0, true);

  // Si sensor placed immediately downstream of film
  G4double sensorZ = filmZ + 0.5*fFilmThickness + 0.5*sensorThickness;
  auto solidSensor = new G4Box("Sensor",
                                0.5*worldXY, 0.5*worldXY, 0.5*sensorThickness);
  fSensorLogical   = new G4LogicalVolume(solidSensor, silicon, "Sensor");
  new G4PVPlacement(nullptr, G4ThreeVector(0, 0, sensorZ),
                    fSensorLogical, "Sensor",
                    logicWorld, false, 0, true);

  // Visualization
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());

  G4VisAttributes filmVis(G4Colour(1.0, 0.5, 0.0, 0.7)); // orange
  filmVis.SetForceSolid(true);
  fFilmLogical->SetVisAttributes(filmVis);

  G4VisAttributes sensorVis(G4Colour(0.0, 0.5, 1.0, 0.5)); // blue
  sensorVis.SetForceSolid(true);
  fSensorLogical->SetVisAttributes(sensorVis);

  G4cout << "Geometry: FilmOnSi" << G4endl
         << "  Material : " << fFilmMaterialName << G4endl
         << "  Thickness: " << fFilmThickness/um << " um" << G4endl
         << "  Si sensor: " << sensorThickness/um << " um" << G4endl;

  return physWorld;
}

// ============================================================
// PARAMETER SETTERS
// Called by DetectorMessenger at runtime
// ============================================================
void DetectorConstruction::SetFilmMaterial(const G4String& name)
{
  fFilmMaterialName = name;
  G4RunManager::GetRunManager()->ReinitializeGeometry();
}

void DetectorConstruction::SetFilmThickness(G4double thickness)
{
  fFilmThickness = thickness;
  G4RunManager::GetRunManager()->ReinitializeGeometry();
}

void DetectorConstruction::SetGeometryMode(const G4String& mode)
{
  fGeometryMode = mode;
  G4RunManager::GetRunManager()->ReinitializeGeometry();
}

// ============================================================
// GEOMETRY 3: Practical PIN converter
// Film + Al anode + p++ Si + ActiveSi (intrinsic) + n++ Si + Al cathode
// Neutron enters from -Z through film and front stack into ActiveSi.
// Only the ActiveSi volume is scored for detection efficiency.
//
// Layer thicknesses (from diapositiva 18):
//   Al anode  : 0.05 um
//   p++ Si    : 0.10 um
//   ActiveSi  : 499.60 um
//   n++ Si    : 0.20 um
//   Al cathode: 0.25 um
// ============================================================
G4VPhysicalVolume* DetectorConstruction::ConstructPracticalPIN()
{
  G4Material* filmMat = nullptr;
  if      (fFilmMaterialName == "CaB6")     filmMat = HexaborideMaterials::GetCaB6();
  else if (fFilmMaterialName == "SrB6")     filmMat = HexaborideMaterials::GetSrB6();
  else if (fFilmMaterialName == "BaB6")     filmMat = HexaborideMaterials::GetBaB6();
  else if (fFilmMaterialName == "CaB6_B10") filmMat = HexaborideMaterials::GetCaB6_B10();
  else if (fFilmMaterialName == "B10_elem") filmMat = HexaborideMaterials::GetB10_elem();
  else if (fFilmMaterialName == "SrB6_B10") filmMat = HexaborideMaterials::GetSrB6_B10();
  else if (fFilmMaterialName == "BaB6_B10")     filmMat = HexaborideMaterials::GetBaB6_B10();
  else if (fFilmMaterialName == "CaB6_Li1")     filmMat = HexaborideMaterials::GetCaB6_Li1();
  else if (fFilmMaterialName == "CaB6_Li25")    filmMat = HexaborideMaterials::GetCaB6_Li25();
  else if (fFilmMaterialName == "SrB6_Li1")     filmMat = HexaborideMaterials::GetSrB6_Li1();
  else if (fFilmMaterialName == "SrB6_Li25")    filmMat = HexaborideMaterials::GetSrB6_Li25();
  else if (fFilmMaterialName == "BaB6_Li1")     filmMat = HexaborideMaterials::GetBaB6_Li1();
  else if (fFilmMaterialName == "BaB6_Li25")    filmMat = HexaborideMaterials::GetBaB6_Li25();
  else if (fFilmMaterialName == "CaB6_B10_Li1")  filmMat = HexaborideMaterials::GetCaB6_B10_Li1();
  else if (fFilmMaterialName == "CaB6_B10_Li25") filmMat = HexaborideMaterials::GetCaB6_B10_Li25();
  else if (fFilmMaterialName == "SrB6_B10_Li1")  filmMat = HexaborideMaterials::GetSrB6_B10_Li1();
  else if (fFilmMaterialName == "SrB6_B10_Li25") filmMat = HexaborideMaterials::GetSrB6_B10_Li25();
  else if (fFilmMaterialName == "BaB6_B10_Li1")  filmMat = HexaborideMaterials::GetBaB6_B10_Li1();
  else if (fFilmMaterialName == "BaB6_B10_Li25") filmMat = HexaborideMaterials::GetBaB6_B10_Li25();
  else {
    G4cerr << "Unknown material: " << fFilmMaterialName
           << ". Using CaB6." << G4endl;
    filmMat = HexaborideMaterials::GetCaB6();
  }
  G4Material* silicon  = HexaborideMaterials::GetSi();
  G4Material* aluminum = G4NistManager::Instance()
                           ->FindOrBuildMaterial("G4_Al");
  G4Material* vacuum   = HexaborideMaterials::GetVacuum();

  // Layer thicknesses
  G4double tAl_anode   = 0.05*um;
  G4double tPpp        = 0.10*um;
  G4double tActiveSi   = 499.60*um;
  G4double tNpp        = 0.20*um;
  G4double tAl_cathode = 0.25*um;

  G4double tFrontStack = tAl_anode + tPpp;
  G4double tBackStack  = tNpp + tAl_cathode;
  G4double tTotal      = fFilmThickness + tFrontStack
                       + tActiveSi + tBackStack;

  G4double worldXY = 1.*cm;
  G4double worldZ  = tTotal + 10.*um;

  // World
  auto solidWorld = new G4Box("World",
                               0.5*worldXY, 0.5*worldXY, 0.5*worldZ);
  auto logicWorld = new G4LogicalVolume(solidWorld, vacuum, "World");
  auto physWorld  = new G4PVPlacement(nullptr, G4ThreeVector(),
                                      logicWorld, "World",
                                      nullptr, false, 0, true);

  // Build the stack from upstream (-Z) to downstream (+Z).
  // Each layer is placed immediately after the previous one.
  G4double zPos = -0.5*tTotal;

  // Film
  zPos += 0.5*fFilmThickness;
  auto solidFilm = new G4Box("Film",
    0.5*worldXY, 0.5*worldXY, 0.5*fFilmThickness);
  fFilmLogical = new G4LogicalVolume(solidFilm, filmMat, "Film");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    fFilmLogical, "Film", logicWorld, false, 0, true);
  zPos += 0.5*fFilmThickness;

  // Al anode
  zPos += 0.5*tAl_anode;
  auto solidAl = new G4Box("AlAnode",
    0.5*worldXY, 0.5*worldXY, 0.5*tAl_anode);
  auto logicAl = new G4LogicalVolume(solidAl, aluminum, "AlAnode");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    logicAl, "AlAnode", logicWorld, false, 0, true);
  zPos += 0.5*tAl_anode;

  // p++ Si
  zPos += 0.5*tPpp;
  auto solidPpp = new G4Box("Ppp",
    0.5*worldXY, 0.5*worldXY, 0.5*tPpp);
  fPppLogical = new G4LogicalVolume(solidPpp, silicon, "Ppp");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    fPppLogical, "Ppp", logicWorld, false, 0, true);
  zPos += 0.5*tPpp;

  // ActiveSi (intrinsic silicon — the scored volume)
  zPos += 0.5*tActiveSi;
  auto solidActiveSi = new G4Box("ActiveSi",
    0.5*worldXY, 0.5*worldXY, 0.5*tActiveSi);
  fActiveSiLogical = new G4LogicalVolume(solidActiveSi, silicon, "ActiveSi");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    fActiveSiLogical, "ActiveSi", logicWorld, false, 0, true);
  // fSensorLogical points to ActiveSi so existing scoring works unchanged
  fSensorLogical = fActiveSiLogical;
  zPos += 0.5*tActiveSi;

  // n++ Si
  zPos += 0.5*tNpp;
  auto solidNpp = new G4Box("Npp",
    0.5*worldXY, 0.5*worldXY, 0.5*tNpp);
  auto logicNpp = new G4LogicalVolume(solidNpp, silicon, "Npp");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    logicNpp, "Npp", logicWorld, false, 0, true);
  zPos += 0.5*tNpp;

  // Al cathode
  zPos += 0.5*tAl_cathode;
  auto solidAlC = new G4Box("AlCathode",
    0.5*worldXY, 0.5*worldXY, 0.5*tAl_cathode);
  auto logicAlC = new G4LogicalVolume(solidAlC, aluminum, "AlCathode");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,zPos),
                    logicAlC, "AlCathode", logicWorld, false, 0, true);

  // Visualization
  logicWorld->SetVisAttributes(G4VisAttributes::GetInvisible());

  G4VisAttributes filmVis(G4Colour(1.0, 0.5, 0.0, 0.8));
  filmVis.SetForceSolid(true);
  fFilmLogical->SetVisAttributes(filmVis);

  G4VisAttributes alVis(G4Colour(0.7, 0.7, 0.7, 0.6));
  alVis.SetForceSolid(true);
  logicAl->SetVisAttributes(alVis);
  logicAlC->SetVisAttributes(alVis);

  G4VisAttributes pppVis(G4Colour(0.5, 0.5, 0.8, 0.6));
  pppVis.SetForceSolid(true);
  fPppLogical->SetVisAttributes(pppVis);

  G4VisAttributes siVis(G4Colour(0.0, 0.5, 1.0, 0.4));
  siVis.SetForceSolid(true);
  fActiveSiLogical->SetVisAttributes(siVis);

  G4VisAttributes nppVis(G4Colour(0.3, 0.3, 0.7, 0.6));
  nppVis.SetForceSolid(true);
  logicNpp->SetVisAttributes(nppVis);

  G4cout << "Geometry: PracticalPIN" << G4endl
         << "  Material   : " << fFilmMaterialName << G4endl
         << "  Film       : " << fFilmThickness/um << " um" << G4endl
         << "  Al anode   : " << tAl_anode/um << " um" << G4endl
         << "  p++ Si     : " << tPpp/um << " um" << G4endl
         << "  ActiveSi   : " << tActiveSi/um << " um" << G4endl
         << "  n++ Si     : " << tNpp/um << " um" << G4endl
         << "  Al cathode : " << tAl_cathode/um << " um" << G4endl;

  return physWorld;
}

