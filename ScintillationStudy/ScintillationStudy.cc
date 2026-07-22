#include "DetectorConstruction.hh"
#include "PhysicsList.hh"
#include "PrimaryGeneratorAction.hh"
#include "RunAction.hh"
#include "EventAction.hh"
#include "SteppingAction.hh"

#include "G4RunManagerFactory.hh"
#include "G4UImanager.hh"
#include "G4UIExecutive.hh"
#include "G4VisExecutive.hh"

int main(int argc, char** argv)
{
  auto* runManager =
      G4RunManagerFactory::CreateRunManager(G4RunManagerType::SerialOnly);

  auto* detector = new DetectorConstruction();
  runManager->SetUserInitialization(detector);
  runManager->SetUserInitialization(new PhysicsList());

  auto* generator = new PrimaryGeneratorAction(detector);
  runManager->SetUserAction(generator);

  auto* runAction = new RunAction(detector, generator);
  runManager->SetUserAction(runAction);

  auto* eventAction = new EventAction(runAction);
  runManager->SetUserAction(eventAction);

  runManager->SetUserAction(new SteppingAction(eventAction));

  G4UImanager* uiManager = G4UImanager::GetUIpointer();

  if (argc > 1) {
    // Batch mode: run the macro given on the command line. No
    // visualization manager is created here -- it is not needed for
    // headless sweep runs, and its Qt-based drivers have been observed
    // to cause instability on some WSL setups when nothing is actually
    // displaying a window.
    G4String command = "/control/execute ";
    G4String macroFile = argv[1];
    uiManager->ApplyCommand(command + macroFile);
  } else {
    // Interactive mode: visualization is only initialized here.
    auto* visManager = new G4VisExecutive();
    visManager->Initialize();
    auto* ui = new G4UIExecutive(argc, argv);
    ui->SessionStart();
    delete ui;
    delete visManager;
  }

  delete runManager;
  return 0;
}
