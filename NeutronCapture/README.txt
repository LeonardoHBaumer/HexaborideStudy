================================================================================
NeutronCapture
Thermal-neutron capture in hexaboride converter films
Part of the HexaborideStudy project
================================================================================
 
OVERVIEW
--------
NeutronCapture is a GEANT4 application that simulates thermal neutrons
(25 meV) incident on a thin hexaboride film. It scores the neutron capture
reaction, the charged products it releases, and how much of that signal
reaches an adjacent silicon sensor.
 
The physical reaction of interest is
 
    B-10 + n  ->  Li-7 + alpha  (+ 478 keV gamma in ~94% of cases)
 
with Q = 2.31 MeV, shared as 1.47 MeV to the alpha and 0.84 MeV to the Li-7
recoil. Both products are short-range ions: a few micrometres in these
materials. That short range is what makes film thickness the central design
parameter, and it is what this module is built to quantify.
 
Two isotopic compositions of boron are available:
 
    Natural boron:   B-10 19.9%, B-11 80.1%
    Enriched boron:  B-10 100%   (suffix _B10 in material name)
 
The isotopes are declared explicitly in materials/HexaborideMaterials.cc
because the high-precision neutron physics needs per-isotope cross sections.
Letting the NIST manager build natural boron as a single element is not
sufficient.
 
 
--------------------------------------------------------------------------------
FOLDER STRUCTURE
--------------------------------------------------------------------------------
 
HexaborideStudy/
|-- materials/
|   |-- HexaborideMaterials.cc/.hh   Material definitions, shared by every
|                                    executable in the project
|-- analysis/
|   |-- hexdata.py                   Shared column definitions and loaders
|   |-- merge_all.sh                 Merges per-thread CSV output
|   |-- plot_capture.py              Capture vs thickness
|   |-- plot_secondary_yield.py      Secondary particle yield
|   |-- plot_escape.py               Charged-particle escape fraction
|   |-- plot_products_to_readout.py  Products reaching the Si readout
|   |-- plot_gamma_branch.py         478 keV gamma emission and escape
|   |-- plot_direct_residual.py      Direct-deposition residual (H1 bound)
|   |-- plot_pin_efficiency.py       Practical PIN detection efficiency
|-- NeutronCapture/
    |-- CMakeLists.txt
    |-- NeutronCapture.cc            main()
    |-- include/                     Headers
    |-- src/                         Implementation
    |-- macros/
    |   |-- generate_macros.sh       Writes all sweep macros
    |   |-- <MAT>_<GEOM>.mac         Auto-generated; do not edit by hand
    |   |-- vis.mac
    |-- output/ntuple/               Merged CSV, one file per run
    |-- build/
 
 
--------------------------------------------------------------------------------
MATERIALS
--------------------------------------------------------------------------------
 
Six materials in total: three alkaline-earth hexaborides with natural boron,
and three with 100% B-10 enrichment. All share the same measured densities.
 
    Material     Density (g/cm3)   Molar mass (g/mol)   n(B-10) (cm^-3)
    CaB6         2.44              104.9                1.67e22
    SrB6         3.42              152.5                1.61e22
    BaB6         4.28              202.2                1.52e22
    CaB6_B10     2.44              104.9                8.39e22  (x5)
    SrB6_B10     3.42              152.5                8.06e22  (x5)
    BaB6_B10     4.28              202.2                7.62e22  (x5)
 
Densities are the values measured for the laboratory samples.
 
Note the ordering. BaB6 is by far the densest material, yet it has the
LOWEST B-10 number density. The heavy metal atom occupies mass without
contributing capture cross section, diluting the boron. Capture probability
tracks n(B-10), not mass density, so the ranking throughout the results is
consistently CaB6 > SrB6 > BaB6, for both natural and enriched variants.
 
To add a material or isotopic composition, edit materials/HexaborideMaterials.cc.
It is the single place where materials are defined; every executable reads from it.
 
 
--------------------------------------------------------------------------------
GEOMETRIES
--------------------------------------------------------------------------------
 
Three modes, selected at runtime:
 
FilmSlab
    Film alone in vacuum. Neutron enters from -Z. Nothing downstream.
    Used for quantities intrinsic to the film: capture, secondary yield,
    energy retained, escape fraction, gamma branch, direct-deposition residual.
 
FilmOnSi
    Film backed by a 500 um silicon sensor, in direct contact. No aluminium,
    no p++ layer, no contacts: an idealised readout. Used for the kinematic
    count of charged products reaching the silicon.
 
PracticalPIN
    Film followed by a realistic front stack and active silicon:
 
        Film            variable thickness
        Al anode        0.05 um
        p++ Si          0.10 um
        ActiveSi        499.60 um  (scored volume)
        n++ Si          0.20 um
        Al cathode      0.25 um
 
    The Al anode and p++ Si absorb part of the alpha before it reaches
    the active volume, reducing the detection efficiency relative to
    FilmOnSi. The scored quantity is the fraction of events depositing
    more than 100 keV in the ActiveSi.
 
The world volume is sized from the film thickness, and the neutron is
launched from the upstream face of the world, so the source stays correctly
positioned across the whole thickness sweep without manual adjustment.
 
 
--------------------------------------------------------------------------------
PHYSICS LIST
--------------------------------------------------------------------------------
 
src/PhysicsList.cc registers, in order:
 
    G4EmStandardPhysics           EM processes for e-, e+, gamma
    G4DecayPhysics                General particle decay
    G4RadioactiveDecayPhysics     Decay of produced isotopes
    G4HadronElasticPhysicsHP      Neutron elastic scattering, HP data
    G4HadronPhysicsQGSP_BIC_HP    Neutron capture and inelastic, HP data
    G4IonPhysics                  Transport of alpha and Li-7
 
The two HP components are mandatory. "HP" means high-precision: they read
per-isotope cross sections from the G4NDL database. Without them, GEANT4
falls back on parameterised cross sections that do not reproduce the B-10
thermal capture resonance, and the simulation will report a capture
probability near zero WITHOUT RAISING ANY ERROR.
 
Production cuts are set to 1 um for all particles, appropriate for
micrometre-scale film geometries.
 
 
--------------------------------------------------------------------------------
ENVIRONMENT SETUP -- READ THIS BEFORE RUNNING ANYTHING
--------------------------------------------------------------------------------
 
GEANT4 needs external datasets (neutron cross sections, nuclear levels,
radioactive decay tables). The installer places them on disk but does NOT
export the environment variables that tell GEANT4 where to find them. In
GEANT4 11.3 the geant4.sh script defines only GEANT4_DATA_DIR and leaves the
individual variables commented out.
 
The failure mode is silent. Electromagnetic physics still works, using
compiled-in defaults. Neutron HP physics does not: it finds no data, the
neutrons do not interact, and the simulation reports capture ~ 0. No error,
no warning, just wrong numbers.
 
Step 1 -- find the geant4.sh script for your installation:
 
    find ~ -name "geant4.sh" 2>/dev/null
 
If more than one result appears, pick the one under an install/ directory,
not under a build/ or geant4-build/ directory. The build-tree version points
to paths that no longer exist after compilation and will produce errors.
 
Step 2 -- confirm the datasets exist:
 
    ls <install_path>/share/Geant4/data/
 
You should see G4NDL, G4EMLOW, PhotonEvaporation, RadioactiveDecay and
others. If G4NDL is missing, GEANT4 was installed without the datasets.
 
Step 3 -- export the variables permanently. Replace <install_path> with the
path found in Step 1 (everything before /bin/geant4.sh):
 
    cat >> ~/.bashrc << 'EOF'
 
    # Geant4 environment
    source <install_path>/bin/geant4.sh
    export G4NEUTRONHPDATA=$(ls -d $GEANT4_DATA_DIR/G4NDL*)
    export G4LEDATA=$(ls -d $GEANT4_DATA_DIR/G4EMLOW*)
    export G4LEVELGAMMADATA=$(ls -d $GEANT4_DATA_DIR/PhotonEvaporation*)
    export G4RADIOACTIVEDATA=$(ls -d $GEANT4_DATA_DIR/RadioactiveDecay*)
    export G4PARTICLEXSDATA=$(ls -d $GEANT4_DATA_DIR/G4PARTICLEXS*)
    export G4PIIDATA=$(ls -d $GEANT4_DATA_DIR/G4PII*)
    export G4REALSURFACEDATA=$(ls -d $GEANT4_DATA_DIR/RealSurface*)
    export G4SAIDXSDATA=$(ls -d $GEANT4_DATA_DIR/G4SAIDDATA*)
    export G4ABLADATA=$(ls -d $GEANT4_DATA_DIR/G4ABLA*)
    export G4INCLDATA=$(ls -d $GEANT4_DATA_DIR/G4INCL*)
    export G4ENSDFSTATEDATA=$(ls -d $GEANT4_DATA_DIR/G4ENSDFSTATE*)
    EOF
 
    source ~/.bashrc
 
The wildcards (G4NDL*, G4EMLOW*, etc.) make the variables version-independent:
they work across GEANT4 releases without editing the version numbers.
 
Step 4 -- verify:
 
    echo $G4NEUTRONHPDATA
 
Must print a path ending in G4NDL followed by a version number.
An empty line means it failed.
 
Step 5 -- verify physically, which is what actually matters:
 
    cat > /tmp/test.mac << 'EOF'
    /run/initialize
    /detector/setMaterial  CaB6
    /detector/setGeometry  FilmSlab
    /detector/setThickness 10 um
    /run/beamOn 200000
    EOF
    ./NeutronCapture /tmp/test.mac 2>&1 | tail -12
 
The run summary must report capture probability near 6.2%. A value near
zero means the HP data is not being found, regardless of what the
environment variables say.
 
 
--------------------------------------------------------------------------------
BUILD
--------------------------------------------------------------------------------
 
    cd HexaborideStudy/NeutronCapture
    mkdir -p build && cd build
    cmake ..
    make -j4
 
The "Could NOT find XKB" warning during cmake is harmless.
 
After editing any .cc or .hh file, only make -j4 is needed.
 
 
--------------------------------------------------------------------------------
RUN
--------------------------------------------------------------------------------
 
Interactive, for geometry inspection:
 
    cd HexaborideStudy/NeutronCapture/build
    ./NeutronCapture
 
Batch, producing CSV:
 
    ./NeutronCapture ../macros/CaB6_FilmSlab.mac
 
To regenerate all sweep macros (change event count or thickness list at
the top of the script, then run):
 
    bash ../macros/generate_macros.sh
 
Full sweep, all materials and geometries:
 
    for MAT in CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10; do
      for GEOM in FilmSlab FilmOnSi; do
        echo "Running ${MAT} ${GEOM}..."
        ./NeutronCapture ../macros/${MAT}_${GEOM}.mac > /dev/null 2>&1
      done
    done
 
    for MAT in CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10; do
      echo "Running ${MAT} PracticalPIN..."
      ./NeutronCapture ../macros/${MAT}_PracticalPIN.mac > /dev/null 2>&1
    done
 
Then merge the per-thread files:
 
    bash HexaborideStudy/analysis/merge_all.sh
 
The merge step is required after every run. GEANT4 in multithreaded mode
writes one CSV per worker thread; the plotting scripts read the merged file.
 
 
--------------------------------------------------------------------------------
MACRO COMMANDS
--------------------------------------------------------------------------------
 
    /detector/setMaterial   CaB6 | SrB6 | BaB6 | CaB6_B10 | SrB6_B10 | BaB6_B10
    /detector/setThickness  <value> um
    /detector/setGeometry   FilmSlab | FilmOnSi | PracticalPIN
 
All three trigger a geometry rebuild, so a full parameter sweep runs inside
a single macro with no recompilation. See src/DetectorMessenger.cc.
 
 
--------------------------------------------------------------------------------
OUTPUT COLUMNS
--------------------------------------------------------------------------------
 
One CSV row per event, 16 columns:
 
     0  FilmEdep_keV        Energy deposited in the film (all particles)
     1  SensorEdep_keV      Energy deposited in the Si sensor
     2  Captured            1 if a capture occurred in the film
     3  AlphaEscaped        1 if an alpha left the film, ANY direction
     4  Li7Escaped          1 if a Li-7 left the film, ANY direction
     5  AlphaFilmEdep_keV   Energy the alpha deposited inside the film
     6  Li7FilmEdep_keV     Energy the Li-7 deposited inside the film
     7  OtherFilmEdep_keV   Energy from all other particles in the film
     8  Gamma478            478 keV gammas emitted in the film
     9  AlphaEmitted        Alphas created by the capture
    10  Li7Emitted          Li-7 created by the capture
    11  AlphaToSensor       Alphas that crossed film -> sensor
    12  Li7ToSensor         Li-7 that crossed film -> sensor
    13  AlphaForward        Alphas that left through the +Z face
    14  Li7Forward          Li-7 that left through the +Z face
    15  Gamma478Escaped     478 keV gammas that left the film unscattered
 
The following identity must hold for every run (built-in consistency check):
 
    FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep
 
Residual after subtracting all three channels is floating-point noise
(~10^-5 keV/neutron), bounding the direct-ionisation hypothesis from above.
 
 
THREE QUANTITIES THAT MUST NOT BE CONFUSED
 
For each charged product there are three distinct counts. Using the wrong
one silently produces a plot that looks plausible and means something other
than what its axis label claims:
 
    Emitted   The product was created by the capture. It may never leave
              the film. Exactly one alpha and one Li-7 per capture, always.
 
    Escaped   The product left the film in ANY direction, including
              backwards, away from any readout. Roughly twice Forward.
 
    Forward   The product left through the +Z face, towards where a readout
              sits. Capped at ~0.5 of Emitted by isotropy: half the products
              are born heading the wrong way. Valid in FilmSlab (no sensor).
 
    ToSensor  The product crossed into the silicon. Only defined in FilmOnSi
              and PracticalPIN. Numerically equal to Forward, which serves
              as a cross-check since the two are computed by independent means.
 
The invariant Emitted >= Escaped >= Forward ~= ToSensor holds event by
event and is worth asserting whenever the scoring is modified.
 
 
--------------------------------------------------------------------------------
ANALYSIS SCRIPTS
--------------------------------------------------------------------------------
 
All read from output/ntuple/ and share column definitions via hexdata.py.
Each script accepts both natural-boron and B10-enriched materials through
the MATERIALS and MATERIALS_B10 lists defined in hexdata.py.
 
plot_capture.py
    Capture probability per incident neutron vs thickness. FilmSlab.
    Rises monotonically. Validated against P = 1 - exp(-Sigma*t).
 
plot_secondary_yield.py
    Particles EMITTED per incident neutron vs thickness. FilmSlab.
    Numerically identical to the capture curve: one alpha and one Li-7
    per capture. The emitted-per-capture ratio (must equal 1.000) is a
    built-in scoring check.
 
plot_escape.py
    Forward escape fraction (Forward / Emitted) vs thickness. FilmSlab.
    Starts near the isotropic ceiling of 0.5 for ultrathin films and falls
    as self-absorption sets in. Alpha and Li-7 separate cleanly, each
    losing half its escape at roughly its own range. Prints an implicit
    range estimate valid for t >> R: R ~ 2*t*escape.
 
plot_products_to_readout.py
    Charged products reaching the silicon per incident neutron. FilmOnSi.
    No energy threshold. The curve peaks where the competing trends of
    rising capture and falling escape balance. Prints a consistency check:
    total must equal capture x escape-per-capture, computed independently.
 
plot_gamma_branch.py
    478 keV gammas emitted and escaped, per incident neutron. FilmSlab.
    Emission flat at the ~0.94 nuclear branching ratio. Escape is 1.000
    at every thickness: the film is transparent to this gamma. The 478 keV
    window is +- 15 keV (not tighter) because the Li-7 recoil emits the
    gamma in flight, producing a Doppler spread of several keV.
 
plot_direct_residual.py
    Tight upper bound on direct neutron ionisation. FilmSlab.
    Residual = FilmEdep - AlphaFilmEdep - Li7FilmEdep - OtherFilmEdep.
    After subtracting all identified channels the residual is ~10^-5
    keV/neutron, six orders of magnitude below the nuclear signal.
 
plot_pin_efficiency.py
    ActiveSi detection efficiency (fraction of events with deposit > 100 keV)
    vs converter thickness. PracticalPIN geometry.
    The Al anode and p++ Si reduce the efficiency relative to FilmOnSi.
    The curve rises steeply below 3 um and saturates into a plateau above
    4-5 um.
 
 
--------------------------------------------------------------------------------
RESULTS
--------------------------------------------------------------------------------
 
NATURAL BORON (19.9% B-10), 200,000 events per point.
 
Capture probability (FilmSlab):
 
    Thickness    CaB6      SrB6      BaB6
    0.1 um       0.068%    0.067%    0.061%
    3 um         1.935%    1.873%    1.751%
    10 um        6.215%    6.017%    5.702%
    50 um        27.68%    26.85%    25.57%
    110 um       50.93%    49.65%    47.54%
 
Even at 110 um, natural-boron film captures barely half the incident neutrons.
 
Charged products reaching the readout (FilmOnSi):
 
    CaB6   0.881% at 3 um
    SrB6   0.812% at 3 um
    BaB6   0.728% at 4 um
 
Practical PIN efficiency at 100 keV (PracticalPIN):
 
    CaB6   ~0.75% in the 4-5 um plateau
    SrB6   ~0.69% in the 4-5 um plateau
    BaB6   ~0.62% in the 4-5 um plateau
 
The front stack (Al anode + p++ Si) reduces the efficiency by roughly 10-15%
relative to the idealised FilmOnSi geometry.
 
478 keV gamma branch (FilmSlab):
 
    Emitted:  0.93 per capture, flat in thickness (nuclear branching ratio)
    Escaped:  1.000 of emitted, at every thickness up to 110 um
 
The film is transparent to the capture gamma.
 
ENRICHED BORON (100% B-10) results are available after running the _B10
sweep. Capture probability is approximately five times higher than natural
boron at every thickness. The optimal film thickness remains 3-4 um because
it is set by the alpha range, not by the capture cross section.
 
 
--------------------------------------------------------------------------------
VALIDATION
--------------------------------------------------------------------------------
 
The simulation is checked against an independent analytic model. For a film
of thickness t, the capture probability is
 
    P = 1 - exp(-Sigma * t),    Sigma = n(B-10) * sigma
 
with sigma = 3840 barns at 25 meV. For CaB6 with natural boron,
Sigma = 64.2 cm^-1:
 
    Thickness    Simulated    Analytic
    0.1 um       0.068%       0.064%
    10 um        6.215%       6.218%
    50 um        27.68%       27.4%
    110 um       50.93%       50.65%
 
Agreement holds across three orders of magnitude in thickness.
 
For CaB6 with 100% B-10, Sigma = 322.6 cm^-1. At 10 um:
    Simulated: 28.8%    Analytic: 27.6%
 
Further internal checks, all built into the analysis scripts:
 
  - Emitted per capture = 1.000 for both alpha and Li-7.
  - Forward / ToSensor = 0.998, computed by independent means.
  - Products-to-readout equals capture x escape, computed independently.
  - Gamma emission per capture = 0.93 (+- 1%), matching the ~94% branching
    ratio after correcting for the Doppler spread of the Li-7 recoil.
  - FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep to floating-
    point precision.
 
 
--------------------------------------------------------------------------------
COMMON ERRORS
--------------------------------------------------------------------------------
 
Capture probability comes out near zero
    Neutron HP data is not being found. See ENVIRONMENT SETUP. This fails
    silently; there is no error message. Run the physical verification test
    in Step 5 of ENVIRONMENT SETUP before any production run.
 
"There exists more than ONE logical volume in store named: World!"
    Geometry rebuilds were leaving stale volumes in the stores, and lookups
    by name returned an obsolete volume. Construct() now clears the
    physical, logical and solid stores before rebuilding. If this warning
    reappears after a geometry edit, that cleanup was lost.
 
find ~ -name "geant4.sh" returns more than one result
    One of the results is likely under a build tree (geant4-build/
    InstallTreeFiles/) and points to relative paths that no longer exist.
    Always use the script under the install/ directory, not the build tree.
 
Escape probability exceeds 100%
    A per-event flag is being incremented more than once per event, or a
    per-capture quantity is being normalised by the wrong denominator.
    Check the Emitted >= Escaped >= Forward invariant.
 
Analysis manager fails to open the output file
    Thickness values with a decimal point produce filenames GEANT4 reads as
    having a file extension. RunAction.cc replaces '.' with 'p'
    (0.5 um -> 0p5um). Preserve that if the naming scheme is changed.
 
Tracking verbose output is unparseable
    In multithreaded mode the threads interleave their output. Prefix the
    macro with /run/numberOfThreads 1 when debugging with /tracking/verbose.
 
Gamma 478 keV emission per capture is ~0.80 instead of ~0.94
    The energy window for the gamma is too narrow. The Li-7 recoil emits
    the gamma in flight, producing a Doppler spread. The window must be
    at least +- 15 keV. A window of +- 5 keV misses ~14% of the gammas.
 
OtherFilmEdep is zero despite gammas and electrons depositing in the film
    A missing CreateNtupleDColumn call in RunAction.cc shifts all subsequent
    column indices by one. Verify that AlphaFilmEdep_keV appears as column
    5 in the CSV header before Li7FilmEdep_keV as column 6.
 
SensorEdep is always zero in PracticalPIN geometry
    The AddSensorEdep call in SteppingAction.cc was accidentally removed
    during an edit. Verify the block "if (sensorVol && preVol == sensorVol
    && edep > 0.)" exists and calls fEventAction->AddSensorEdep(edep).
 
 
--------------------------------------------------------------------------------
LIMITATIONS
--------------------------------------------------------------------------------
 
  - The neutron source is a monoenergetic pencil beam at normal incidence.
    No angular or energy spread.
  - No detector electronics: no noise, no charge collection model. The
    products-to-readout curve is a kinematic count. The PIN efficiency
    applies a fixed 100 keV threshold but does not model noise or charge
    trapping.
  - No scintillation: optical photon production in the hexaboride is not
    modelled, and the input parameters (emission spectrum, photon yield,
    decay time, refractive index) are not yet measured.
  - Isotopic enrichment is treated as a binary choice (natural vs 100% B-10).
    Intermediate enrichment levels require adding new materials to
    HexaborideMaterials.cc.
 
 
================================================================================
END
================================================================================
