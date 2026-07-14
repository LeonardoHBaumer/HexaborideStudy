#ifndef DetectorMessenger_hh
#define DetectorMessenger_hh 1

#include "G4UImessenger.hh"
#include "globals.hh"

class DetectorConstruction;
class G4UIdirectory;
class G4UIcmdWithAString;
class G4UIcmdWithADoubleAndUnit;

// ============================================================
// DetectorMessenger
// Provides macro commands to change detector parameters
// at runtime without recompiling.
//
// Available commands:
//   /detector/setMaterial  CaB6 | SrB6 | BaB6
//   /detector/setThickness <value> um
//   /detector/setGeometry  FilmSlab | FilmOnSi
// ============================================================

class DetectorMessenger : public G4UImessenger
{
  public:
    DetectorMessenger(DetectorConstruction* det);
    ~DetectorMessenger() override;

    void SetNewValue(G4UIcommand* command, G4String newValue) override;

  private:
    DetectorConstruction*       fDetector;
    G4UIdirectory*              fDetectorDir;
    G4UIcmdWithAString*         fSetMaterialCmd;
    G4UIcmdWithADoubleAndUnit*  fSetThicknessCmd;
    G4UIcmdWithAString*         fSetGeometryCmd;
};

#endif
