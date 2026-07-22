// ScintillatorMaterials.hh
//
// Material definitions for the ScintillationStudy module.
// Shared by every executable in the module (AttenuationCalc,
// ScintillationStudy main app, future optical extension).
//
// Analogous in role to HexaboriteMaterials.hh in NeutronCapture:
// this is the single place where the 7 scintillator materials are
// defined. To add a new scintillator, edit ScintillatorMaterials.cc.

#ifndef ScintillatorMaterials_h
#define ScintillatorMaterials_h 1

#include "globals.hh"
#include "G4Material.hh"
#include <map>
#include <vector>

class ScintillatorMaterials
{
public:
  static ScintillatorMaterials* Instance();

  // Returns the built G4Material* for one of the 7 scintillators.
  // Aborts with a clear message if the name is not recognised.
  G4Material* GetMaterial(const G4String& name);

  // Names of all 7 materials, in a fixed, stable order.
  // Used by AttenuationCalc and by macro/sweep generation.
  const std::vector<G4String>& MaterialNames() const { return fNames; }

private:
  ScintillatorMaterials();
  ~ScintillatorMaterials();
  ScintillatorMaterials(const ScintillatorMaterials&) = delete;
  ScintillatorMaterials& operator=(const ScintillatorMaterials&) = delete;

  void DefineMaterials();

  static ScintillatorMaterials* fInstance;
  std::map<G4String, G4Material*> fMaterials;
  std::vector<G4String> fNames;
};

#endif
