#include "EventAction.hh"
#include "Run.hh"

#include "G4RunManager.hh"
#include "G4AnalysisManager.hh"
#include "G4SystemOfUnits.hh"

EventAction::EventAction()
: fFilmEdep(0.),
  fSensorEdep(0.),
  fAlphaFilmEdep(0.),
  fLi7FilmEdep(0.),
  fCaptureFlag(false),
  fAlphaEmitted(0),
  fLi7Emitted(0),
  fAlphaEscapeFlag(false),
  fLi7EscapeFlag(false),
  fAlphaToSensor(0),
  fLi7ToSensor(0),
  fAlphaForward(0),
  fLi7Forward(0),
  fGamma478(0),
  fGamma478Escaped(0)
{}

void EventAction::BeginOfEventAction(const G4Event*)
{
  fFilmEdep      = 0.;
  fSensorEdep    = 0.;
  fAlphaFilmEdep = 0.;
  fLi7FilmEdep   = 0.;

  fCaptureFlag   = false;

  fAlphaEmitted  = 0;
  fLi7Emitted    = 0;

  fAlphaEscapeFlag = false;
  fLi7EscapeFlag   = false;

  fAlphaToSensor = 0;
  fLi7ToSensor   = 0;

  fAlphaForward  = 0;
  fLi7Forward    = 0;

  fGamma478      = 0;
  fGamma478Escaped = 0;
}

void EventAction::EndOfEventAction(const G4Event*)
{
  Run* run = static_cast<Run*>(
    G4RunManager::GetRunManager()->GetNonConstCurrentRun());

  if (fCaptureFlag)     run->AddNeutronCapture();
  if (fAlphaEscapeFlag) run->AddAlphaEscape();
  if (fLi7EscapeFlag)   run->AddLi7Escape();

  run->AddFilmEdep(fFilmEdep);
  run->AddSensorEdep(fSensorEdep);
  run->AddAlphaFilmEdep(fAlphaFilmEdep);
  run->AddLi7FilmEdep(fLi7FilmEdep);
  if (fGamma478 > 0) run->AddGamma478();

  auto analysisManager = G4AnalysisManager::Instance();
  analysisManager->FillNtupleDColumn(0,  fFilmEdep/keV);
  analysisManager->FillNtupleDColumn(1,  fSensorEdep/keV);
  analysisManager->FillNtupleIColumn(2,  fCaptureFlag ? 1 : 0);
  analysisManager->FillNtupleIColumn(3,  fAlphaEscapeFlag ? 1 : 0);
  analysisManager->FillNtupleIColumn(4,  fLi7EscapeFlag ? 1 : 0);
  analysisManager->FillNtupleDColumn(5,  fAlphaFilmEdep/keV);
  analysisManager->FillNtupleDColumn(6,  fLi7FilmEdep/keV);
  analysisManager->FillNtupleIColumn(7,  fGamma478);
  analysisManager->FillNtupleIColumn(8,  fAlphaEmitted);
  analysisManager->FillNtupleIColumn(9,  fLi7Emitted);
  analysisManager->FillNtupleIColumn(10, fAlphaToSensor);
  analysisManager->FillNtupleIColumn(11, fLi7ToSensor);
  analysisManager->FillNtupleIColumn(12, fAlphaForward);
  analysisManager->FillNtupleIColumn(13, fLi7Forward);
  analysisManager->FillNtupleIColumn(14, fGamma478Escaped);
  analysisManager->AddNtupleRow();
}
