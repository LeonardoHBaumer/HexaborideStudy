#ifndef HexaborideMaterials_hh
#define HexaborideMaterials_hh 1

#include "G4Material.hh"
#include "G4NistManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4Isotope.hh"
#include "G4Element.hh"

// ============================================================
// HexaborideMaterials
// Centralized material definitions for the HexaborideStudy
// project. All executables (NeutronCapture, ChargedParticle-
// Range) access materials through this class.
//
// Boron isotopic composition:
//   B-10: 19.9%  (large neutron capture cross section)
//   B-11: 80.1%  (negligible neutron capture cross section)
//
// Densities (measured):
//   CaB6: 2.44 g/cm3
//   SrB6: 3.42 g/cm3
//   BaB6: 4.28 g/cm3
// ============================================================

class HexaborideMaterials
{
  public:
    static void DefineMaterials();

    // Getters for each material
    static G4Material* GetCaB6()      { return fCaB6; }
    static G4Material* GetSrB6()      { return fSrB6; }
    static G4Material* GetBaB6()      { return fBaB6; }
    // 100% B-10 enriched variants
    static G4Material* GetCaB6_B10()  { return fCaB6_B10; }
    static G4Material* GetSrB6_B10()  { return fSrB6_B10; }
    static G4Material* GetBaB6_B10()  { return fBaB6_B10; }
    // Elemental 100% B-10 reference film (validation vs. Guardiola et al. 2011), 2.46 g/cm3
    static G4Material* GetB10_elem()  { return fB10_elem; }
    // Li-doped variants — natural boron
    static G4Material* GetCaB6_Li1()    { return fCaB6_Li1; }
    static G4Material* GetCaB6_Li25()   { return fCaB6_Li25; }
    static G4Material* GetSrB6_Li1()    { return fSrB6_Li1; }
    static G4Material* GetSrB6_Li25()   { return fSrB6_Li25; }
    static G4Material* GetBaB6_Li1()    { return fBaB6_Li1; }
    static G4Material* GetBaB6_Li25()   { return fBaB6_Li25; }
    // Li-doped variants — 100% B-10
    static G4Material* GetCaB6_B10_Li1()  { return fCaB6_B10_Li1; }
    static G4Material* GetCaB6_B10_Li25() { return fCaB6_B10_Li25; }
    static G4Material* GetSrB6_B10_Li1()  { return fSrB6_B10_Li1; }
    static G4Material* GetSrB6_B10_Li25() { return fSrB6_B10_Li25; }
    static G4Material* GetBaB6_B10_Li1()  { return fBaB6_B10_Li1; }
    static G4Material* GetBaB6_B10_Li25() { return fBaB6_B10_Li25; }
    static G4Material* GetAir()       { return fAir; }
    static G4Material* GetSi()        { return fSi; }
    static G4Material* GetVacuum()    { return fVacuum; }
  
  private:
    static G4Material* fCaB6;
    static G4Material* fSrB6;
    static G4Material* fBaB6;
    // 100% B-10 enriched variants
    static G4Material* fCaB6_B10;
    static G4Material* fSrB6_B10;
    static G4Material* fBaB6_B10;
    static G4Material* fB10_elem;
   // Li-doped variants — natural boron
    static G4Material* fCaB6_Li1;
    static G4Material* fCaB6_Li25;
    static G4Material* fSrB6_Li1;
    static G4Material* fSrB6_Li25;
    static G4Material* fBaB6_Li1;
    static G4Material* fBaB6_Li25;
    // Li-doped variants — 100% B-10
    static G4Material* fCaB6_B10_Li1;
    static G4Material* fCaB6_B10_Li25;
    static G4Material* fSrB6_B10_Li1;
    static G4Material* fSrB6_B10_Li25;
    static G4Material* fBaB6_B10_Li1;
    static G4Material* fBaB6_B10_Li25;
    static G4Material* fAir;
    static G4Material* fSi;
    static G4Material* fVacuum;

};

#endif
