#include "DetectorConstruction.hh"
#include "DetectorMessenger.hh"
#include "ScintillatorMaterials.hh"

#include "G4Box.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4RunManager.hh"

DetectorConstruction::DetectorConstruction()
  : fMaterialName("NaI_Tl"),
    fThickness(1.0 * cm),
    fCrossSection(1.0 * cm)
{
  fMessenger = new DetectorMessenger(this);
}

DetectorConstruction::~DetectorConstruction()
{
  delete fMessenger;
}

G4VPhysicalVolume* DetectorConstruction::Construct()
{
  return BuildGeometry();
}

G4VPhysicalVolume* DetectorConstruction::BuildGeometry()
{
  G4NistManager* nist = G4NistManager::Instance();
  G4Material* vacuum = nist->FindOrBuildMaterial("G4_Galactic");
  G4Material* scintMat =
      ScintillatorMaterials::Instance()->GetMaterial(fMaterialName);

  // World margin: 5 cm on every side of the prism is generous for a
  // 1x1 cm^2 face and keeps the world valid across the full thickness
  // range seen in Part 1 (up to ~109 cm for EJ200).
  G4double worldHalfZ = fThickness / 2.0 + 5.0 * cm;
  G4double worldHalfXY = 5.0 * cm;

  G4Box* worldSolid = new G4Box("World", worldHalfXY, worldHalfXY, worldHalfZ);
  G4LogicalVolume* worldLogical = new G4LogicalVolume(worldSolid, vacuum, "World");
  G4VPhysicalVolume* worldPhys = new G4PVPlacement(
      nullptr, G4ThreeVector(), worldLogical, "World", nullptr, false, 0);

  G4Box* scintSolid = new G4Box("Scintillator",
                                 fCrossSection / 2.0,
                                 fCrossSection / 2.0,
                                 fThickness / 2.0);
  G4LogicalVolume* scintLogical =
      new G4LogicalVolume(scintSolid, scintMat, "Scintillator");
  new G4PVPlacement(nullptr, G4ThreeVector(), scintLogical, "Scintillator",
                     worldLogical, false, 0);

  return worldPhys;
}

void DetectorConstruction::UpdateGeometry()
{
  // G4RunManager::DefineWorldVolume() (default topologyIsChanged = true)
  // already deregisters the old physical/logical/solid volumes and
  // rebuilds the default region's volume tree internally. Manually
  // clearing G4RegionStore beforehand (the previous version of this
  // function did) deletes the region object that this internal rebuild
  // still needs to write into -- a heap-use-after-free, confirmed with
  // AddressSanitizer (the "malloc(): unaligned fastbin chunk" abort
  // during Step 2/3 testing traced to exactly this). Do not manually
  // touch any geometry store here; let DefineWorldVolume manage it.
  G4RunManager::GetRunManager()->DefineWorldVolume(BuildGeometry());
}

void DetectorConstruction::SetMaterial(const G4String& name)
{
  // GetMaterial() aborts with a clear message if the name is invalid,
  // so this doubles as validation before touching the geometry.
  ScintillatorMaterials::Instance()->GetMaterial(name);
  fMaterialName = name;
  UpdateGeometry();
}

void DetectorConstruction::SetThickness(G4double value)
{
  fThickness = value;
  UpdateGeometry();
}
