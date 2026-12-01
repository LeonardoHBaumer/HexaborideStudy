#include "RunAction.hh"
#include "Run.hh"
#include "DetectorConstruction.hh"

#include "G4AnalysisManager.hh"
#include "G4RunManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4Run.hh"

#include <algorithm>
#include <cmath>
#include <sstream>

RunAction::RunAction()
{
  auto analysisManager = G4AnalysisManager::Instance();
  analysisManager->SetDefaultFileType("csv");
  analysisManager->SetVerboseLevel(1);

  // Ntuple: one row per event
  analysisManager->CreateNtuple("NeutronCapture", "Per-event data");
  analysisManager->CreateNtupleDColumn("FilmEdep_keV");       // col 0
  analysisManager->CreateNtupleDColumn("SensorEdep_keV");     // col 1
  analysisManager->CreateNtupleIColumn("Captured");           // col 2
  analysisManager->CreateNtupleIColumn("AlphaEscaped");       // col 3
  analysisManager->CreateNtupleIColumn("Li7Escaped");         // col 4
  analysisManager->CreateNtupleDColumn("AlphaFilmEdep_keV");  // col 5
  analysisManager->CreateNtupleDColumn("Li7FilmEdep_keV");    // col 6
  // Energy deposited in the film by particles other than alpha and Li-7.
  // Used to compute the tight residual bound on direct ionisation (H1).
  analysisManager->CreateNtupleDColumn("OtherFilmEdep_keV"); // col 7
  analysisManager->CreateNtupleIColumn("Gamma478");           // col 8
  // Emitted: product was created by the capture, regardless of fate
  analysisManager->CreateNtupleIColumn("AlphaEmitted");       // col 9
  analysisManager->CreateNtupleIColumn("Li7Emitted");         // col 10
  // ToSensor: product crossed the film/sensor boundary into the silicon
  analysisManager->CreateNtupleIColumn("AlphaToSensor");      // col 11
  analysisManager->CreateNtupleIColumn("Li7ToSensor");        // col 12
  // Forward: product left the film through the +Z face. Defined even
  // when no sensor is present, so it is valid in FilmSlab geometry.
  analysisManager->CreateNtupleIColumn("AlphaForward");       // col 13
  analysisManager->CreateNtupleIColumn("Li7Forward");         // col 14
  // Capture gamma that left the film without Compton-scattering,
  // i.e. still carrying its full 478 keV at the boundary.
  analysisManager->CreateNtupleIColumn("Gamma478Escaped");    // col 15
  // Products that traversed the full front stack (Al anode + p++ Si)
  // and entered the ActiveSi. Only non-zero in PracticalPIN geometry.
  analysisManager->CreateNtupleIColumn("AlphaThroughStack"); // col 16
  analysisManager->CreateNtupleIColumn("Li7ThroughStack");   // col 17
  // 478 keV gammas (counted at creation) that interacted at least once
  // inside the film (any post-step process other than Transportation).
  analysisManager->CreateNtupleIColumn("Gamma478Interacted"); // col 18
  analysisManager->FinishNtuple();
  analysisManager->FinishNtuple();
  analysisManager->FinishNtuple();
}

G4Run* RunAction::GenerateRun()
{
  return new Run();
}

void RunAction::BeginOfRunAction(const G4Run*)
{
  auto analysisManager = G4AnalysisManager::Instance();

  // Build output filename from current detector parameters
  const DetectorConstruction* det =
    static_cast<const DetectorConstruction*>(
      G4RunManager::GetRunManager()->GetUserDetectorConstruction());

  G4String material  = det->GetMaterialName();
  G4double thickness = det->GetFilmThickness() / um;
  G4String geometry  = det->GetGeometryMode();

  // Format: NeutronCapture_CaB6_FilmSlab_3um
  // Replace decimal point with 'p' to avoid file extension confusion
  // e.g. 0.5um -> 0p5um
  G4String thicknessStr = std::to_string(thickness);
  std::replace(thicknessStr.begin(), thicknessStr.end(), '.', 'p');
  // Remove trailing zeros: 3.000000 -> 3p000000 -> 3p0
  size_t last = thicknessStr.find_last_not_of('0');
  if (last != std::string::npos && thicknessStr[last] == 'p')
    thicknessStr = thicknessStr.substr(0, last + 2);
  else if (last != std::string::npos)
    thicknessStr = thicknessStr.substr(0, last + 1);

  std::ostringstream filename;
  filename << "NeutronCapture_" << material
           << "_" << geometry
           << "_" << thicknessStr << "um";
  analysisManager->OpenFile(filename.str());
}

void RunAction::EndOfRunAction(const G4Run* run)
{
  G4int nEvents = run->GetNumberOfEvent();
  if (nEvents == 0) return;

  auto analysisManager = G4AnalysisManager::Instance();
  analysisManager->Write();
  analysisManager->CloseFile();

  // Print run summary
  const Run* myRun = static_cast<const Run*>(run);

  G4double captureProb = (G4double)myRun->GetNCapture() / nEvents;
  G4double alphaEscapeProb =
    myRun->GetNCapture() > 0 ?
    (G4double)myRun->GetAlphaEscape() / myRun->GetNCapture() : 0.;
  G4double li7EscapeProb =
    myRun->GetNCapture() > 0 ?
    (G4double)myRun->GetLi7Escape() / myRun->GetNCapture() : 0.;

  G4double meanFilmEdep = myRun->GetFilmEdep() / nEvents;
  G4double rmsFilmEdep  = 0.;
  if (nEvents > 1) {
    G4double var = myRun->GetFilmEdep2()/nEvents
                 - meanFilmEdep*meanFilmEdep;
    if (var > 0.) rmsFilmEdep = std::sqrt(var);
  }

  const DetectorConstruction* det =
    static_cast<const DetectorConstruction*>(
      G4RunManager::GetRunManager()->GetUserDetectorConstruction());

  G4cout << G4endl
    << "============================================" << G4endl
    << " Run Summary" << G4endl
    << " Material  : " << det->GetMaterialName() << G4endl
    << " Geometry  : " << det->GetGeometryMode() << G4endl
    << " Thickness : " << det->GetFilmThickness()/um << " um" << G4endl
    << " Events    : " << nEvents << G4endl
    << "--------------------------------------------" << G4endl
    << " Neutron capture probability : "
    << captureProb * 100. << " %" << G4endl
    << " Alpha escape probability    : "
    << alphaEscapeProb * 100. << " %" << G4endl
    << " Li-7 escape probability     : "
    << li7EscapeProb * 100. << " %" << G4endl
    << " Mean film Edep              : "
    << meanFilmEdep/keV << " +- " << rmsFilmEdep/keV << " keV" << G4endl
    << "============================================" << G4endl;
}
