#ifndef RunAction_h
#define RunAction_h 1

#include "G4UserRunAction.hh"
#include "globals.hh"
#include <vector>
#include <fstream>

class DetectorConstruction;
class PrimaryGeneratorAction;
class G4Run;

// Accumulates one run's worth of scoring (Part 2 of the spec) and
// writes exactly one row per run to each of two shared CSV files:
//
//   run_summary.csv -- the 3 headline metrics (total interaction
//     efficiency, full-energy peak efficiency, peak-to-total ratio)
//
//   spectra.csv -- a 200-bin histogram of total energy deposited per
//     event, so the full spectral shape (photopeak + Compton
//     continuum) survives without writing one row per event.
//
// This class owns the histogram; EventAction reports each event's
// total deposited energy to it via RecordEvent().
class RunAction : public G4UserRunAction
{
public:
  RunAction(const DetectorConstruction* detector,
            const PrimaryGeneratorAction* generator);
  ~RunAction() override = default;

  void BeginOfRunAction(const G4Run* run) override;
  void EndOfRunAction(const G4Run* run) override;

  // Called once per event, from EventAction::EndOfEventAction.
  void RecordEvent(G4double totalEdep_keV);

  static constexpr G4int kNBins = 200;

private:
  void WriteRowIfMissingHeader(std::ofstream& out, const G4String& header,
                                const G4String& filename);

  const DetectorConstruction* fDetector;
  const PrimaryGeneratorAction* fGenerator;

  G4double fIncidentEnergy; // set at BeginOfRunAction, keV
  G4double fBinWidth;       // keV per bin, set at BeginOfRunAction

  G4long fNEvents;
  G4long fNInteracted;
  G4long fNFullPeak;
  std::vector<G4long> fHistogram;
};

#endif
