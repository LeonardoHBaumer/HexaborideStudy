#include "DetectorMessenger.hh"
#include "DetectorConstruction.hh"

#include "G4UIdirectory.hh"
#include "G4UIcmdWithAString.hh"
#include "G4UIcmdWithADoubleAndUnit.hh"
#include "G4SystemOfUnits.hh"

DetectorMessenger::DetectorMessenger(DetectorConstruction* det)
: fDetector(det)
{
  // Directory for all detector commands
  fDetectorDir = new G4UIdirectory("/detector/");
  fDetectorDir->SetGuidance("Detector geometry control commands.");

  // /detector/setMaterial
  fSetMaterialCmd = new G4UIcmdWithAString("/detector/setMaterial", this);
  fSetMaterialCmd->SetGuidance("Set film material.");
  fSetMaterialCmd->SetGuidance("Options: CaB6, SrB6, BaB6");
  fSetMaterialCmd->SetParameterName("material", false);
  fSetMaterialCmd->SetCandidates(
    "CaB6 SrB6 BaB6 "
    "CaB6_B10 SrB6_B10 BaB6_B10 B10_elem "
    "CaB6_Li1 CaB6_Li25 "
    "SrB6_Li1 SrB6_Li25 "
    "BaB6_Li1 BaB6_Li25 "
    "CaB6_B10_Li1 CaB6_B10_Li25 "
    "SrB6_B10_Li1 SrB6_B10_Li25 "
    "BaB6_B10_Li1 BaB6_B10_Li25");
  fSetMaterialCmd->AvailableForStates(G4State_PreInit, G4State_Idle);

  // /detector/setThickness
  fSetThicknessCmd = new G4UIcmdWithADoubleAndUnit(
                         "/detector/setThickness", this);
  fSetThicknessCmd->SetGuidance("Set film thickness.");
  fSetThicknessCmd->SetGuidance("Example: /detector/setThickness 3 um");
  fSetThicknessCmd->SetParameterName("thickness", false);
  fSetThicknessCmd->SetRange("thickness > 0.");
  fSetThicknessCmd->SetUnitCategory("Length");
  fSetThicknessCmd->SetDefaultUnit("um");
  fSetThicknessCmd->AvailableForStates(G4State_PreInit, G4State_Idle);

  // /detector/setGeometry
  fSetGeometryCmd = new G4UIcmdWithAString("/detector/setGeometry", this);
  fSetGeometryCmd->SetGuidance("Set geometry mode.");
  fSetGeometryCmd->SetGuidance("Options: FilmSlab, FilmOnSi");
  fSetGeometryCmd->SetParameterName("geometry", false);
  fSetGeometryCmd->SetCandidates("FilmSlab FilmOnSi PracticalPIN");
  fSetGeometryCmd->AvailableForStates(G4State_PreInit, G4State_Idle);
}

DetectorMessenger::~DetectorMessenger()
{
  delete fSetMaterialCmd;
  delete fSetThicknessCmd;
  delete fSetGeometryCmd;
  delete fDetectorDir;
}

void DetectorMessenger::SetNewValue(G4UIcommand* command, G4String newValue)
{
  if (command == fSetMaterialCmd) {
    fDetector->SetFilmMaterial(newValue);
  }
  else if (command == fSetThicknessCmd) {
    fDetector->SetFilmThickness(
      fSetThicknessCmd->GetNewDoubleValue(newValue));
  }
  else if (command == fSetGeometryCmd) {
    fDetector->SetGeometryMode(newValue);
  }
}
