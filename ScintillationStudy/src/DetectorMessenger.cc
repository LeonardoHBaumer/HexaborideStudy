#include "DetectorMessenger.hh"
#include "DetectorConstruction.hh"

#include "G4UIdirectory.hh"
#include "G4UIcmdWithAString.hh"
#include "G4UIcmdWithADoubleAndUnit.hh"

DetectorMessenger::DetectorMessenger(DetectorConstruction* detector)
  : fDetector(detector)
{
  fDetectorDir = new G4UIdirectory("/detector/");
  fDetectorDir->SetGuidance("Scintillator slab geometry control.");

  fMaterialCmd = new G4UIcmdWithAString("/detector/setMaterial", this);
  fMaterialCmd->SetGuidance("Set the scintillator material (see ScintillatorMaterials.cc for valid names).");
  fMaterialCmd->SetParameterName("material", false);
  fMaterialCmd->AvailableForStates(G4State_PreInit, G4State_Idle);

  fThicknessCmd = new G4UIcmdWithADoubleAndUnit("/detector/setThickness", this);
  fThicknessCmd->SetGuidance("Set the scintillator slab thickness.");
  fThicknessCmd->SetParameterName("thickness", false);
  fThicknessCmd->SetUnitCategory("Length");
  fThicknessCmd->AvailableForStates(G4State_PreInit, G4State_Idle);
}

DetectorMessenger::~DetectorMessenger()
{
  delete fMaterialCmd;
  delete fThicknessCmd;
  delete fDetectorDir;
}

void DetectorMessenger::SetNewValue(G4UIcommand* command, G4String newValue)
{
  if (command == fMaterialCmd) {
    fDetector->SetMaterial(newValue);
  } else if (command == fThicknessCmd) {
    fDetector->SetThickness(fThicknessCmd->GetNewDoubleValue(newValue));
  }
}
