#ifndef DetectorMessenger_h
#define DetectorMessenger_h 1

#include "G4UImessenger.hh"
#include "globals.hh"

class DetectorConstruction;
class G4UIdirectory;
class G4UIcmdWithAString;
class G4UIcmdWithADoubleAndUnit;

// UI commands: /detector/setMaterial <name>, /detector/setThickness <value> <unit>
class DetectorMessenger : public G4UImessenger
{
public:
  explicit DetectorMessenger(DetectorConstruction* detector);
  ~DetectorMessenger() override;

  void SetNewValue(G4UIcommand* command, G4String newValue) override;

private:
  DetectorConstruction* fDetector;

  G4UIdirectory* fDetectorDir;
  G4UIcmdWithAString* fMaterialCmd;
  G4UIcmdWithADoubleAndUnit* fThicknessCmd;
};

#endif
