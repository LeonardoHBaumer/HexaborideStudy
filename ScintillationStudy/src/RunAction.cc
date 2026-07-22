#include "RunAction.hh"
#include "DetectorConstruction.hh"
#include "PrimaryGeneratorAction.hh"

#include "G4Run.hh"
#include "G4ParticleGun.hh"
#include "G4SystemOfUnits.hh"

#include <fstream>
#include <sstream>
#include <algorithm>

namespace {
const char* kSummaryFile = "run_summary.csv";
const char* kSpectraFile = "spectra.csv";
} // namespace

RunAction::RunAction(const DetectorConstruction* detector,
                     const PrimaryGeneratorAction* generator)
  : fDetector(detector),
    fGenerator(generator),
    fIncidentEnergy(0.0),
    fBinWidth(0.0),
    fNEvents(0),
    fNInteracted(0),
    fNFullPeak(0),
    fHistogram(kNBins, 0)
{
}

void RunAction::BeginOfRunAction(const G4Run* /*run*/)
{
  fIncidentEnergy = fGenerator->GetParticleGun()->GetParticleEnergy() / keV;

  // Histogram spans 0 to 1.05 * E_incident so the photopeak never sits
  // exactly on the upper edge.
  G4double histMax = 1.05 * fIncidentEnergy;
  fBinWidth = histMax / kNBins;

  fNEvents = 0;
  fNInteracted = 0;
  fNFullPeak = 0;
  std::fill(fHistogram.begin(), fHistogram.end(), 0);
}

void RunAction::RecordEvent(G4double totalEdep_keV)
{
  ++fNEvents;

  if (totalEdep_keV > 0.0) {
    ++fNInteracted;
  }

  // Full-energy peak: deposited energy lands in the bin containing the
  // incident photon energy. No detector resolution is modelled (per
  // the spec), so a true full-absorption event deposits essentially
  // exactly E_incident; the bin width absorbs floating-point rounding.
  G4int photopeakBin = static_cast<G4int>(fIncidentEnergy / fBinWidth);

  G4int bin = static_cast<G4int>(totalEdep_keV / fBinWidth);
  if (bin >= 0 && bin < kNBins) {
    ++fHistogram[bin];
    if (bin == photopeakBin) {
      ++fNFullPeak;
    }
  }
  // Events landing outside the histogram range cannot physically occur
  // here (max possible edep is E_incident, range goes to 1.05x that),
  // but the bounds check above is kept as a safety net regardless.
}

void RunAction::WriteRowIfMissingHeader(std::ofstream& /*out*/,
                                        const G4String& header,
                                        const G4String& filename)
{
  std::ifstream check(filename);
  bool exists = check.good() && check.peek() != std::ifstream::traits_type::eof();
  check.close();
  if (!exists) {
    std::ofstream headerOut(filename, std::ios::app);
    headerOut << header << "\n";
  }
}

void RunAction::EndOfRunAction(const G4Run* /*run*/)
{
  G4double totalInteractionEfficiency =
      (fNEvents > 0) ? static_cast<G4double>(fNInteracted) / fNEvents : 0.0;
  G4double fullEnergyPeakEfficiency =
      (fNEvents > 0) ? static_cast<G4double>(fNFullPeak) / fNEvents : 0.0;
  G4double peakToTotal =
      (fNInteracted > 0) ? static_cast<G4double>(fNFullPeak) / fNInteracted : 0.0;

  G4String material = fDetector->GetMaterialName();
  G4double thickness_cm = fDetector->GetThickness() / cm;

  // -- run_summary.csv --------------------------------------------------
  {
    WriteRowIfMissingHeader(*(new std::ofstream()),
        "Material,Energy_keV,Thickness_cm,NEvents,NInteracted,NFullPeak,"
        "TotalInteractionEfficiency,FullEnergyPeakEfficiency,PeakToTotalRatio",
        kSummaryFile);
    std::ofstream out(kSummaryFile, std::ios::app);
    out << material << "," << fIncidentEnergy << "," << thickness_cm << ","
        << fNEvents << "," << fNInteracted << "," << fNFullPeak << ","
        << totalInteractionEfficiency << "," << fullEnergyPeakEfficiency << ","
        << peakToTotal << "\n";
  }

  // -- spectra.csv --------------------------------------------------------
  {
    std::ostringstream header;
    header << "Material,Energy_keV,Thickness_cm,NEvents";
    for (G4int i = 0; i < kNBins; ++i) header << ",Bin_" << i;
    WriteRowIfMissingHeader(*(new std::ofstream()), header.str(), kSpectraFile);

    std::ofstream out(kSpectraFile, std::ios::app);
    out << material << "," << fIncidentEnergy << "," << thickness_cm << ","
        << fNEvents;
    for (G4int i = 0; i < kNBins; ++i) out << "," << fHistogram[i];
    out << "\n";
  }
}
