#ifndef DetectorConstruction_hh
#define DetectorConstruction_hh 1

#include "G4VUserDetectorConstruction.hh"
#include "G4LogicalVolume.hh"
#include "G4Material.hh"
#include "globals.hh"

// ============================================================
// DetectorConstruction
// Supports two geometry modes:
//   0 = FilmSlab  : film alone in vacuum (slides 6-14)
//   1 = FilmOnSi  : film on ideal Si sensor (slides 15-16)
//
// Parameters controlled by macro commands:
//   /detector/setMaterial  [CaB6 | SrB6 | BaB6]
//   /detector/setThickness [value in um]
//   /detector/setGeometry  [FilmSlab | FilmOnSi]
// ============================================================

class G4VPhysicalVolume;
class DetectorMessenger;

class DetectorConstruction : public G4VUserDetectorConstruction
{
  public:
    DetectorConstruction();
    ~DetectorConstruction() override;

    G4VPhysicalVolume* Construct() override;
    void ConstructSDandField() override;

    // Setters called by DetectorMessenger
    void SetFilmMaterial(const G4String& name);
    void SetFilmThickness(G4double thickness);
    void SetGeometryMode(const G4String& mode);

    // Getters for scoring
    G4LogicalVolume* GetFilmVolume()   const { return fFilmLogical; }
    G4LogicalVolume* GetSensorVolume() const { return fSensorLogical; }
    G4LogicalVolume* GetActiveSiVolume()  const { return fActiveSiLogical; }
    // p++ layer: only defined in PracticalPIN, nullptr in other geometries
    G4LogicalVolume* GetPppVolume()       const { return fPppLogical; }


    // Current parameter values
    G4String  GetMaterialName()  const { return fFilmMaterialName; }
    G4double  GetFilmThickness() const { return fFilmThickness; }
    G4String  GetGeometryMode()  const { return fGeometryMode; }

  private:
    G4VPhysicalVolume* ConstructFilmSlab();
    G4VPhysicalVolume* ConstructFilmOnSi();
    G4VPhysicalVolume* ConstructPracticalPIN();

    // Film parameters
    G4String         fFilmMaterialName;
    G4double         fFilmThickness;
    G4String         fGeometryMode;

    // Logical volumes for scoring
    G4LogicalVolume* fFilmLogical;
    G4LogicalVolume* fSensorLogical;
    G4LogicalVolume* fActiveSiLogical;
    G4LogicalVolume* fPppLogical;

    // Messenger for runtime parameter changes
    DetectorMessenger* fMessenger;
};

#endif
