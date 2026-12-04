#include "HexaborideMaterials.hh"

// Static member initialization
G4Material* HexaborideMaterials::fCaB6         = nullptr;
G4Material* HexaborideMaterials::fSrB6         = nullptr;
G4Material* HexaborideMaterials::fBaB6         = nullptr;
G4Material* HexaborideMaterials::fCaB6_B10     = nullptr;
G4Material* HexaborideMaterials::fSrB6_B10     = nullptr;
G4Material* HexaborideMaterials::fBaB6_B10     = nullptr;
G4Material* HexaborideMaterials::fB10_elem     = nullptr;
G4Material* HexaborideMaterials::fCaB6_Li1     = nullptr;
G4Material* HexaborideMaterials::fCaB6_Li25    = nullptr;
G4Material* HexaborideMaterials::fSrB6_Li1     = nullptr;
G4Material* HexaborideMaterials::fSrB6_Li25    = nullptr;
G4Material* HexaborideMaterials::fBaB6_Li1     = nullptr;
G4Material* HexaborideMaterials::fBaB6_Li25    = nullptr;
G4Material* HexaborideMaterials::fCaB6_B10_Li1  = nullptr;
G4Material* HexaborideMaterials::fCaB6_B10_Li25 = nullptr;
G4Material* HexaborideMaterials::fSrB6_B10_Li1  = nullptr;
G4Material* HexaborideMaterials::fSrB6_B10_Li25 = nullptr;
G4Material* HexaborideMaterials::fBaB6_B10_Li1  = nullptr;
G4Material* HexaborideMaterials::fBaB6_B10_Li25 = nullptr;
G4Material* HexaborideMaterials::fAir          = nullptr;
G4Material* HexaborideMaterials::fSi           = nullptr;
G4Material* HexaborideMaterials::fVacuum       = nullptr;

void HexaborideMaterials::DefineMaterials()
{
  G4NistManager* nist = G4NistManager::Instance();

  // ============================================================
  // BORON WITH EXPLICIT ISOTOPIC COMPOSITION
  // B-10: 19.9% -- large capture cross section (~3840 barns)
  // B-11: 80.1% -- negligible capture cross section (~0.005 b)
  // ============================================================
  G4Isotope* isoB10 = new G4Isotope("B10", 5, 10, 10.0129*g/mole);
  G4Isotope* isoB11 = new G4Isotope("B11", 5, 11, 11.0093*g/mole);

  G4Element* elBoron = new G4Element("Boron", "B", 2);
  elBoron->AddIsotope(isoB10, 19.9*perCent);
  elBoron->AddIsotope(isoB11, 80.1*perCent);

  // ============================================================
  // BORON 100% B-10
  // ============================================================
  G4Element* elBoron_B10 = new G4Element("Boron_B10", "B10", 1);
  elBoron_B10->AddIsotope(isoB10, 100.*perCent);

  // ============================================================
  // LITHIUM WITH NATURAL ISOTOPIC COMPOSITION
  // Li-6: 7.5%  (~940 barns at 25 meV)
  // Li-7: 92.5% (negligible)
  // Li atomic fraction -> atoms per MB6: x = 7p/(1-p)
  // 1.0 at%: x = 0.07071   2.5 at%: x = 0.17949
  // ============================================================
  G4Isotope* isoLi6 = new G4Isotope("Li6", 3, 6, 6.0151*g/mole);
  G4Isotope* isoLi7 = new G4Isotope("Li7", 3, 7, 7.0160*g/mole);

  G4Element* elLi = new G4Element("Lithium", "Li", 2);
  elLi->AddIsotope(isoLi6,  7.5*perCent);
  elLi->AddIsotope(isoLi7, 92.5*perCent);

  const G4double xLi1  = 0.07071;
  const G4double xLi25 = 0.17949;

  // ============================================================
  // METAL ELEMENTS FROM NIST
  // ============================================================
  G4Element* elCa = nist->FindOrBuildElement("Ca");
  G4Element* elSr = nist->FindOrBuildElement("Sr");
  G4Element* elBa = nist->FindOrBuildElement("Ba");

  // ============================================================
  // UNDOPED HEXABORIDES — NATURAL BORON
  // Densities: X-ray densities from the undoped lattice parameters of Hirales et al.,
  // Inorg. Chem. 65 (2026) 11641 (a = 4.154 / 4.203 / 4.268 A): rho = M x 1.66054 / a^3, M(B) = 10.811 g/mol.
  // ============================================================
  fCaB6 = new G4Material("CaB6", 2.4311*g/cm3, 2);
  fCaB6->AddElement(elCa, 1);
  fCaB6->AddElement(elBoron, 6);

  fSrB6 = new G4Material("SrB6", 3.4104*g/cm3, 2);
  fSrB6->AddElement(elSr, 1);
  fSrB6->AddElement(elBoron, 6);

  fBaB6 = new G4Material("BaB6", 4.3186*g/cm3, 2);
  fBaB6->AddElement(elBa, 1);
  fBaB6->AddElement(elBoron, 6);

  // ============================================================
  // UNDOPED HEXABORIDES — 100% B-10
  // Same unit-cell volume as the natural-boron compound: only the mass of
  // the formula unit changes (6 x 10.013 instead of 6 x 10.811 g/mol), so
  // rho(B-10) = rho(natural) x M(B-10) / M(natural).
  // ============================================================
  // CaB6_B10: 2.4311 x 100.156 / 104.944 = 2.3202 g/cm3
  fCaB6_B10 = new G4Material("CaB6_B10", 2.3202*g/cm3, 2);
  fCaB6_B10->AddElement(elCa, 1);
  fCaB6_B10->AddElement(elBoron_B10, 6);

  // SrB6_B10: 3.4104 x 147.698 / 152.486 = 3.3033 g/cm3
  fSrB6_B10 = new G4Material("SrB6_B10", 3.3033*g/cm3, 2);
  fSrB6_B10->AddElement(elSr, 1);
  fSrB6_B10->AddElement(elBoron_B10, 6);

  // BaB6_B10: 4.3186 x 197.405 / 202.193 = 4.2163 g/cm3
  fBaB6_B10 = new G4Material("BaB6_B10", 4.2163*g/cm3, 2);
  fBaB6_B10->AddElement(elBa, 1);
  fBaB6_B10->AddElement(elBoron_B10, 6);

  // B10_elem: elemental boron, 100% B-10, density 2.46 g/cm3 (Guardiola et al. 2011, JINST 6 T09001, Table 3)
  fB10_elem = new G4Material("B10_elem", 2.46*g/cm3, 1);
  fB10_elem->AddElement(elBoron_B10, 1);

  // ------------------------------------------------------------
  // DENSITY RULE FOR ALL Li-DOPED MATERIALS (changed 2026-12-04, "rule B"):
  // rho(doped) = rho(undoped compound with the same boron isotopic composition),
  // i.e. the cell expands just enough to absorb the Li mass. Natural boron:
  // CaB6 2.4311, SrB6 3.4104, BaB6 4.3186 g/cm3 (Hirales et al. 2026 lattice
  // parameters of the undoped powders). Before this date the Li-doped materials
  // kept the unit-cell volume (rho x M_doped / M_undoped, +0.2 to +1.2 %).
  // Only the density changes; the mass fractions below are unchanged.
  // ------------------------------------------------------------

  // ============================================================
  // LI-DOPED HEXABORIDES — NATURAL BORON
  // Built by mass fraction to allow non-integer Li stoichiometry.
  // M(Li_nat) = 6.941 g/mol
  // 1.0 at%: x=0.07071 Li per MB6
  // 2.5 at%: x=0.17949 Li per MB6
  // ============================================================

  // CaB6_Li1: M = 40.078 + 6*10.811 + 0.07071*6.941 = 105.435 g/mol
  fCaB6_Li1 = new G4Material("CaB6_Li1", 2.4311*g/cm3, 3);
  fCaB6_Li1->AddElement(elCa,    40.078/105.435);
  fCaB6_Li1->AddElement(elBoron, 64.866/105.435);
  fCaB6_Li1->AddElement(elLi,     0.491/105.435);

  // CaB6_Li25: M = 40.078 + 64.866 + 0.17949*6.941 = 106.189 g/mol
  fCaB6_Li25 = new G4Material("CaB6_Li25", 2.4311*g/cm3, 3);
  fCaB6_Li25->AddElement(elCa,    40.078/106.189);
  fCaB6_Li25->AddElement(elBoron, 64.866/106.189);
  fCaB6_Li25->AddElement(elLi,     1.245/106.189);

  // SrB6_Li1: M = 87.620 + 64.866 + 0.491 = 152.977 g/mol
  fSrB6_Li1 = new G4Material("SrB6_Li1", 3.4104*g/cm3, 3);
  fSrB6_Li1->AddElement(elSr,    87.620/152.977);
  fSrB6_Li1->AddElement(elBoron, 64.866/152.977);
  fSrB6_Li1->AddElement(elLi,     0.491/152.977);

  // SrB6_Li25: M = 87.620 + 64.866 + 1.245 = 153.731 g/mol
  fSrB6_Li25 = new G4Material("SrB6_Li25", 3.4104*g/cm3, 3);
  fSrB6_Li25->AddElement(elSr,    87.620/153.731);
  fSrB6_Li25->AddElement(elBoron, 64.866/153.731);
  fSrB6_Li25->AddElement(elLi,     1.245/153.731);

  // BaB6_Li1: M = 137.327 + 64.866 + 0.491 = 202.684 g/mol
  fBaB6_Li1 = new G4Material("BaB6_Li1", 4.3186*g/cm3, 3);
  fBaB6_Li1->AddElement(elBa,    137.327/202.684);
  fBaB6_Li1->AddElement(elBoron,  64.866/202.684);
  fBaB6_Li1->AddElement(elLi,      0.491/202.684);

  // BaB6_Li25: M = 137.327 + 64.866 + 1.245 = 203.438 g/mol
  fBaB6_Li25 = new G4Material("BaB6_Li25", 4.3186*g/cm3, 3);
  fBaB6_Li25->AddElement(elBa,    137.327/203.438);
  fBaB6_Li25->AddElement(elBoron,  64.866/203.438);
  fBaB6_Li25->AddElement(elLi,      1.245/203.438);

  // ============================================================
  // LI-DOPED HEXABORIDES — 100% B-10
  // M(B-10) = 10.013 g/mol. Li mass per MB6: 0.491 g/mol (1.0 at%) and
  // 1.245 g/mol (2.5 at%), the same values as for natural boron.
  // Density: that of the undoped compound with the same boron isotopic composition
  // (rule B, 2026-12-04): CaB6_B10 2.3202, SrB6_B10 3.3033, BaB6_B10 4.2163 g/cm3.
  // ============================================================
  // CaB6_B10_Li1: M = 40.078 + 60.078 + 0.491 = 100.647 g/mol
  fCaB6_B10_Li1 = new G4Material("CaB6_B10_Li1", 2.3202*g/cm3, 3);
  fCaB6_B10_Li1->AddElement(elCa,         40.078/100.647);
  fCaB6_B10_Li1->AddElement(elBoron_B10,   60.078/100.647);
  fCaB6_B10_Li1->AddElement(elLi,           0.491/100.647);

  // CaB6_B10_Li25: M = 40.078 + 60.078 + 1.245 = 101.401 g/mol
  fCaB6_B10_Li25 = new G4Material("CaB6_B10_Li25", 2.3202*g/cm3, 3);
  fCaB6_B10_Li25->AddElement(elCa,         40.078/101.401);
  fCaB6_B10_Li25->AddElement(elBoron_B10,   60.078/101.401);
  fCaB6_B10_Li25->AddElement(elLi,           1.245/101.401);

  // SrB6_B10_Li1: M = 87.620 + 60.078 + 0.491 = 148.189 g/mol
  fSrB6_B10_Li1 = new G4Material("SrB6_B10_Li1", 3.3033*g/cm3, 3);
  fSrB6_B10_Li1->AddElement(elSr,         87.620/148.189);
  fSrB6_B10_Li1->AddElement(elBoron_B10,   60.078/148.189);
  fSrB6_B10_Li1->AddElement(elLi,           0.491/148.189);

  // SrB6_B10_Li25: M = 87.620 + 60.078 + 1.245 = 148.943 g/mol
  fSrB6_B10_Li25 = new G4Material("SrB6_B10_Li25", 3.3033*g/cm3, 3);
  fSrB6_B10_Li25->AddElement(elSr,         87.620/148.943);
  fSrB6_B10_Li25->AddElement(elBoron_B10,   60.078/148.943);
  fSrB6_B10_Li25->AddElement(elLi,           1.245/148.943);

  // BaB6_B10_Li1: M = 137.327 + 60.078 + 0.491 = 197.896 g/mol
  fBaB6_B10_Li1 = new G4Material("BaB6_B10_Li1", 4.2163*g/cm3, 3);
  fBaB6_B10_Li1->AddElement(elBa,         137.327/197.896);
  fBaB6_B10_Li1->AddElement(elBoron_B10,   60.078/197.896);
  fBaB6_B10_Li1->AddElement(elLi,           0.491/197.896);

  // BaB6_B10_Li25: M = 137.327 + 60.078 + 1.245 = 198.650 g/mol
  fBaB6_B10_Li25 = new G4Material("BaB6_B10_Li25", 4.2163*g/cm3, 3);
  fBaB6_B10_Li25->AddElement(elBa,         137.327/198.650);
  fBaB6_B10_Li25->AddElement(elBoron_B10,   60.078/198.650);
  fBaB6_B10_Li25->AddElement(elLi,           1.245/198.650);

  // ============================================================
  // SUPPORT MATERIALS
  // ============================================================
  fAir    = nist->FindOrBuildMaterial("G4_AIR");
  fSi     = nist->FindOrBuildMaterial("G4_Si");
  fVacuum = nist->FindOrBuildMaterial("G4_Galactic");

  // Print material table for verification
  G4cout << G4endl << "========================================" << G4endl;
  G4cout << "HexaborideStudy Material Table:" << G4endl;
  G4cout << "  CaB6         density = " << fCaB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  SrB6         density = " << fSrB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  BaB6         density = " << fBaB6->GetDensity()/(g/cm3)
         << " g/cm3  (natural B)" << G4endl;
  G4cout << "  CaB6_B10     density = " << fCaB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;
  G4cout << "  SrB6_B10     density = " << fSrB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;
  G4cout << "  BaB6_B10     density = " << fBaB6_B10->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10)" << G4endl;
  G4cout << "  CaB6_Li1     density = " << fCaB6_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 1.0 at% Li)" << G4endl;
  G4cout << "  CaB6_Li25    density = " << fCaB6_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 2.5 at% Li)" << G4endl;
  G4cout << "  SrB6_Li1     density = " << fSrB6_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 1.0 at% Li)" << G4endl;
  G4cout << "  SrB6_Li25    density = " << fSrB6_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 2.5 at% Li)" << G4endl;
  G4cout << "  BaB6_Li1     density = " << fBaB6_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 1.0 at% Li)" << G4endl;
  G4cout << "  BaB6_Li25    density = " << fBaB6_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (natural B, 2.5 at% Li)" << G4endl;
  G4cout << "  CaB6_B10_Li1  density = " << fCaB6_B10_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 1.0 at% Li)" << G4endl;
  G4cout << "  CaB6_B10_Li25 density = " << fCaB6_B10_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 2.5 at% Li)" << G4endl;
  G4cout << "  SrB6_B10_Li1  density = " << fSrB6_B10_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 1.0 at% Li)" << G4endl;
  G4cout << "  SrB6_B10_Li25 density = " << fSrB6_B10_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 2.5 at% Li)" << G4endl;
  G4cout << "  BaB6_B10_Li1  density = " << fBaB6_B10_Li1->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 1.0 at% Li)" << G4endl;
  G4cout << "  BaB6_B10_Li25 density = " << fBaB6_B10_Li25->GetDensity()/(g/cm3)
         << " g/cm3  (100% B-10, 2.5 at% Li)" << G4endl;
  G4cout << "========================================" << G4endl << G4endl;
}
