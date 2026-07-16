#include "HexaborideMaterials.hh"

// Static member initialization
G4Material* HexaborideMaterials::fCaB6      = nullptr;
G4Material* HexaborideMaterials::fSrB6      = nullptr;
G4Material* HexaborideMaterials::fBaB6      = nullptr;
G4Material* HexaborideMaterials::fCaB6_B10  = nullptr;
G4Material* HexaborideMaterials::fSrB6_B10  = nullptr;
G4Material* HexaborideMaterials::fBaB6_B10  = nullptr;
G4Material* HexaborideMaterials::fAir       = nullptr;
G4Material* HexaborideMaterials::fSi        = nullptr;
G4Material* HexaborideMaterials::fVacuum    = nullptr;

void HexaborideMaterials::DefineMaterials()
{
  G4NistManager* nist = G4NistManager::Instance();

  // ============================================================
  // BORON WITH EXPLICIT ISOTOPIC COMPOSITION
  // Required for neutron HP physics to use correct cross
  // sections for each isotope separately.
  // B-10: 19.9% — large capture cross section (~3840 barns)
  // B-11: 80.1% — negligible capture cross section (~0.005 b)
  // ============================================================
  G4Isotope* isoB10 = new G4Isotope("B10", 5, 10, 10.0129*g/mole);
  G4Isotope* isoB11 = new G4Isotope("B11", 5, 11, 11.0093*g/mole);

  G4Element* elBoron = new G4Element("Boron", "B", 2);
  elBoron->AddIsotope(isoB10, 19.9*perCent);
  elBoron->AddIsotope(isoB11, 80.1*perCent);

  // ============================================================
  // METAL ELEMENTS FROM NIST
  // ============================================================
  G4Element* elCa = nist->FindOrBuildElement("Ca");
  G4Element* elSr = nist->FindOrBuildElement("Sr");
  G4Element* elBa = nist->FindOrBuildElement("Ba");

  // ============================================================
  // CaB6 — Calcium Hexaboride
  // Formula: 1 Ca + 6 B
  // Density: 2.44 g/cm3 (measured)
  // ============================================================
  fCaB6 = new G4Material("CaB6", 2.44*g/cm3, 2);
  fCaB6->AddElement(elCa, 1);
  fCaB6->AddElement(elBoron, 6);

  // ============================================================
  // SrB6 — Strontium Hexaboride
  // Formula: 1 Sr + 6 B
  // Density: 3.42 g/cm3 (measured)
  // ============================================================
  fSrB6 = new G4Material("SrB6", 3.42*g/cm3, 2);
  fSrB6->AddElement(elSr, 1);
  fSrB6->AddElement(elBoron, 6);

  // ============================================================
  // BaB6 — Barium Hexaboride
  // Formula: 1 Ba + 6 B
  // Density: 4.28 g/cm3 (measured)
  // ============================================================
  fBaB6 = new G4Material("BaB6", 4.28*g/cm3, 2);
  fBaB6->AddElement(elBa, 1);
  fBaB6->AddElement(elBoron, 6);

  // ============================================================
  // SUPPORT MATERIALS
  // ============================================================
 
  // ============================================================
  // HEXABORIDES WITH 100% B-10 ENRICHMENT
  // Same densities as natural-boron variants. Only the boron
  // isotopic composition changes.
  // ============================================================
  G4Element* elBoron_B10 = new G4Element("Boron_B10", "B10", 1);
  elBoron_B10->AddIsotope(isoB10, 100.*perCent);

  fCaB6_B10 = new G4Material("CaB6_B10", 2.44*g/cm3, 2);
  fCaB6_B10->AddElement(elCa, 1);
  fCaB6_B10->AddElement(elBoron_B10, 6);

  fSrB6_B10 = new G4Material("SrB6_B10", 3.42*g/cm3, 2);
  fSrB6_B10->AddElement(elSr, 1);
  fSrB6_B10->AddElement(elBoron_B10, 6);

  fBaB6_B10 = new G4Material("BaB6_B10", 4.28*g/cm3, 2);
  fBaB6_B10->AddElement(elBa, 1);
  fBaB6_B10->AddElement(elBoron_B10, 6);

  // Air — world volume
  fAir = nist->FindOrBuildMaterial("G4_AIR");

  // Silicon — ideal sensor substrate (film-on-Si geometry)
  fSi = nist->FindOrBuildMaterial("G4_Si");

  // Vacuum — for bare film geometry
  fVacuum = nist->FindOrBuildMaterial("G4_Galactic");

  // Print material table for verification
  G4cout << "  CaB6      density = " << fCaB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  SrB6      density = " << fSrB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  BaB6      density = " << fBaB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  CaB6_B10  density = " << fCaB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;
  G4cout << "  SrB6_B10  density = " << fSrB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;
  G4cout << "  BaB6_B10  density = " << fBaB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;

}
