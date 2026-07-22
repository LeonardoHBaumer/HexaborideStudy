#ifndef DetectorConstruction_h
#define DetectorConstruction_h 1

#include "G4VUserDetectorConstruction.hh"
#include "globals.hh"

class DetectorMessenger;
class G4VPhysicalVolume;

// Builds a scintillator prism with a 1x1 cm^2 face and a variable
// thickness along Z, sitting in a vacuum world sized from that
// thickness (same convention as NeutronCapture: the source stays
// correctly positioned across the whole thickness sweep without
// manual adjustment).
class DetectorConstruction : public G4VUserDetectorConstruction
{
public:
  DetectorConstruction();
  ~DetectorConstruction() override;

  G4VPhysicalVolume* Construct() override;

  void SetMaterial(const G4String& name);
  void SetThickness(G4double value);

  G4double GetThickness() const { return fThickness; }
  const G4String& GetMaterialName() const { return fMaterialName; }

private:
  G4VPhysicalVolume* BuildGeometry();
  void UpdateGeometry();

  G4String fMaterialName;
  G4double fThickness;
  G4double fCrossSection; // fixed 1x1 cm^2 face, per the spec

  DetectorMessenger* fMessenger;
};

#endif
