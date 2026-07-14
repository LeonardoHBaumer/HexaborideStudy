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

  if (fGeometryMode == "FilmOnSi") {
    return ConstructFilmOnSi();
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
  if      (fFilmMaterialName == "CaB6") filmMat = HexaborideMaterials::GetCaB6();
  else if (fFilmMaterialName == "SrB6") filmMat = HexaborideMaterials::GetSrB6();
  else if (fFilmMaterialName == "BaB6") filmMat = HexaborideMaterials::GetBaB6();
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
  if      (fFilmMaterialName == "CaB6") filmMat = HexaborideMaterials::GetCaB6();
  else if (fFilmMaterialName == "SrB6") filmMat = HexaborideMaterials::GetSrB6();
  else if (fFilmMaterialName == "BaB6") filmMat = HexaborideMaterials::GetBaB6();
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
