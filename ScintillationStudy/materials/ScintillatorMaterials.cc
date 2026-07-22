// 7 scintillator materials for ScintillationStudy:
//   NaI_Tl, CsI_Tl, EJ200, LaBr3_Ce, CeBr3, CLYC, CLLB
//
// Densities, doping, and stoichiometry (source: lab-mate-provided
// Material.pdf, cross-checked against the values used in the
// first version of this file):
//
//   NaI(Tl)   rho = 3.67  g/cm3   Na(1-x)Tl(x)I, x = 0.001  (0.1 mol% Tl)
//   CsI(Tl)   rho = 4.51  g/cm3   Cs(1-x)Tl(x)I, x = 0.0011 (0.11 mol% Tl,
//                                 midpoint of the quoted 0.10-0.12 mol% range)
//   EJ-200    rho = 1.023 g/cm3   H:C atoms = 5.17e22 : 4.69e22 cm^-3
//             (Eljen EJ-200 datasheet). Fluor-doped, not activator-doped;
//             fluor concentration does not affect photon attenuation, so
//             no dopant term is added here.
//   LaBr3(Ce) rho = 5.08  g/cm3   La(1-x)Ce(x)Br3, x = 0.05  (5 mol% Ce,
//                                 standard commercial formulation)
//   CeBr3     rho = 5.2   g/cm3   CeBr3, Ce:Br = 1:3 (Ce is the host
//                                 cation, not a dopant -- no substitution)
//   CLYC      rho = 3.31  g/cm3   Cs2Li Y(1-x)Ce(x) Cl6, x = 0.005
//                                 (0.5 mol% Ce, standard)
//   CLLB      rho = 4.2   g/cm3   Cs2Li La(1-x)Ce(x) Br6, x = 0.005
//                                 (0.5 mol% Ce -- LOW END of the quoted
//                                 0.5-3.5 mol% commercial range.
//                                 *** PENDING CONFIRMATION *** -- change
//                                 x below if the lab's actual CLLB uses a
//                                 different Ce fraction.)
//
// All dopant fractions above are non-integer mole fractions of a lattice
// site, so every doped material is built EXCLUSIVELY by mass fraction
// (never mixed with AddElement by atom count in the same material --
// lesson from NeutronCapture, guide section 5.8).
//
// Mass fraction derivations (formula unit basis, atomic masses in u):
//   Na=22.990  Tl=204.383  I=126.904  Cs=132.905  La=138.905  Ce=140.116
//   Br=79.904  Y=88.906    Li=6.94    Cl=35.453
//
//   NaI(Tl), x=0.001:
//     m_Na = 0.999*22.990 = 22.967, m_Tl = 0.001*204.383 = 0.204,
//     m_I = 126.904, total = 150.075
//     mass fractions: Na=0.15303, Tl=0.00136, I=0.84561
//
//   CsI(Tl), x=0.0011:
//     m_Cs = 0.9989*132.905 = 132.759, m_Tl = 0.0011*204.383 = 0.2248,
//     m_I = 126.904, total = 259.888
//     mass fractions: Cs=0.51083, Tl=0.000865, I=0.48831
//
//   LaBr3(Ce), x=0.05:
//     m_La = 0.95*138.905 = 131.960, m_Ce = 0.05*140.116 = 7.006,
//     m_Br3 = 3*79.904 = 239.712, total = 378.678
//     mass fractions: La=0.34850, Ce=0.01850, Br=0.63300
//
//   CLYC, x=0.005:
//     m_Cs2 = 2*132.905 = 265.810, m_Li = 6.94,
//     m_Y = 0.995*88.906 = 88.462, m_Ce = 0.005*140.116 = 0.7006,
//     m_Cl6 = 6*35.453 = 212.718, total = 574.631
//     mass fractions: Cs=0.46261, Li=0.01208, Y=0.15393, Ce=0.00122,
//                     Cl=0.37017
//
//   CLLB, x=0.005 (PENDING CONFIRMATION, see above):
//     m_Cs2 = 265.810, m_Li = 6.94, m_La = 0.995*138.905 = 138.211,
//     m_Ce = 0.005*140.116 = 0.7006, m_Br6 = 6*79.904 = 479.424,
//     total = 891.086
//     mass fractions: Cs=0.29829, Li=0.00779, La=0.15511, Ce=0.00079,
//                     Br=0.53809
//
//   EJ-200 (unchanged from the original derivation):
//     n(H) = 5.17e22 cm^-3, n(C) = 4.69e22 cm^-3 (Eljen datasheet)
//     m_H = 5.17e22 * 1.008 / 6.02214076e23 = 0.0865 g/cm3
//     m_C = 4.69e22 * 12.011 / 6.02214076e23 = 0.9354 g/cm3
//     sum = 1.0219 g/cm3 (matches datasheet density 1.023 g/cm3 to 0.1%)
//     mass fractions: H=0.0847, C=0.9153
//
// LITHIUM ISOTOPES IN CLYC/CLLB
// ------------------------------
// Fielded CLYC/CLLB are often 6Li-enriched for neutron detection, but for
// pure photon attenuation the Li isotope composition is irrelevant (same
// electron cloud). Natural Li (G4 default) is used here.

#include "ScintillatorMaterials.hh"
#include "G4NistManager.hh"
#include "G4Element.hh"
#include "G4SystemOfUnits.hh"
#include <iostream>

ScintillatorMaterials* ScintillatorMaterials::fInstance = nullptr;

ScintillatorMaterials* ScintillatorMaterials::Instance()
{
  if (!fInstance) {
    fInstance = new ScintillatorMaterials();
  }
  return fInstance;
}

ScintillatorMaterials::ScintillatorMaterials()
{
  DefineMaterials();
}

ScintillatorMaterials::~ScintillatorMaterials() {}

void ScintillatorMaterials::DefineMaterials()
{
  G4NistManager* nist = G4NistManager::Instance();

  G4Element* elH  = nist->FindOrBuildElement("H");
  G4Element* elC  = nist->FindOrBuildElement("C");
  G4Element* elNa = nist->FindOrBuildElement("Na");
  G4Element* elI  = nist->FindOrBuildElement("I");
  G4Element* elCs = nist->FindOrBuildElement("Cs");
  G4Element* elLa = nist->FindOrBuildElement("La");
  G4Element* elBr = nist->FindOrBuildElement("Br");
  G4Element* elCe = nist->FindOrBuildElement("Ce");
  G4Element* elLi = nist->FindOrBuildElement("Li");
  G4Element* elY  = nist->FindOrBuildElement("Y");
  G4Element* elCl = nist->FindOrBuildElement("Cl");
  G4Element* elTl = nist->FindOrBuildElement("Tl");

  // -- NaI(Tl), 0.1 mol% Tl, built by mass fraction --------------------
  G4Material* NaI_Tl = new G4Material("NaI_Tl", 3.67 * g / cm3, 3);
  NaI_Tl->AddElement(elNa, 0.15303);
  NaI_Tl->AddElement(elTl, 0.00136);
  NaI_Tl->AddElement(elI,  0.84561);
  fMaterials["NaI_Tl"] = NaI_Tl;

  // -- CsI(Tl), 0.11 mol% Tl (midpoint of 0.10-0.12), by mass fraction --
  G4Material* CsI_Tl = new G4Material("CsI_Tl", 4.51 * g / cm3, 3);
  CsI_Tl->AddElement(elCs, 0.51083);
  CsI_Tl->AddElement(elTl, 0.000865);
  CsI_Tl->AddElement(elI,  0.48831);
  fMaterials["CsI_Tl"] = CsI_Tl;

  // -- EJ-200 (PVT), fluor dopant not modelled (no attenuation effect) --
  G4Material* EJ200 = new G4Material("EJ200", 1.023 * g / cm3, 2);
  EJ200->AddElement(elH, 0.0847);
  EJ200->AddElement(elC, 0.9153);
  fMaterials["EJ200"] = EJ200;

  // -- LaBr3(Ce), 5 mol% Ce, by mass fraction ---------------------------
  G4Material* LaBr3_Ce = new G4Material("LaBr3_Ce", 5.08 * g / cm3, 3);
  LaBr3_Ce->AddElement(elLa, 0.34850);
  LaBr3_Ce->AddElement(elCe, 0.01850);
  LaBr3_Ce->AddElement(elBr, 0.63300);
  fMaterials["LaBr3_Ce"] = LaBr3_Ce;

  // -- CeBr3, Ce is the host cation (no substitution) --------------------
  G4Material* CeBr3 = new G4Material("CeBr3", 5.2 * g / cm3, 2);
  CeBr3->AddElement(elCe, 1);
  CeBr3->AddElement(elBr, 3);
  fMaterials["CeBr3"] = CeBr3;

  // -- CLYC = Cs2LiYCl6, 0.5 mol% Ce, by mass fraction --------------------
  G4Material* CLYC = new G4Material("CLYC", 3.31 * g / cm3, 5);
  CLYC->AddElement(elCs, 0.46261);
  CLYC->AddElement(elLi, 0.01208);
  CLYC->AddElement(elY,  0.15393);
  CLYC->AddElement(elCe, 0.00122);
  CLYC->AddElement(elCl, 0.37017);
  fMaterials["CLYC"] = CLYC;

  // -- CLLB = Cs2LiLaBr6, 0.5 mol% Ce (PENDING CONFIRMATION -- see file
  //    header; update x and the mass fractions below if the lab's CLLB
  //    uses a different Ce content within the 0.5-3.5 mol% range) -------
  G4Material* CLLB = new G4Material("CLLB", 4.2 * g / cm3, 5);
  CLLB->AddElement(elCs, 0.29829);
  CLLB->AddElement(elLi, 0.00779);
  CLLB->AddElement(elLa, 0.15511);
  CLLB->AddElement(elCe, 0.00079);
  CLLB->AddElement(elBr, 0.53809);
  fMaterials["CLLB"] = CLLB;

  // Fixed, stable order -- used for sweep/macro generation later.
  fNames = { "NaI_Tl", "CsI_Tl", "EJ200", "LaBr3_Ce", "CeBr3", "CLYC", "CLLB" };
}

G4Material* ScintillatorMaterials::GetMaterial(const G4String& name)
{
  auto it = fMaterials.find(name);
  if (it == fMaterials.end()) {
    std::cerr << "ScintillatorMaterials::GetMaterial -- unknown material \""
              << name << "\". Valid names: ";
    for (const auto& n : fNames) std::cerr << n << " ";
    std::cerr << std::endl;
    G4Exception("ScintillatorMaterials::GetMaterial", "MatNotFound",
                FatalException, "Unknown scintillator material name.");
    return nullptr;
  }
  return it->second;
}
