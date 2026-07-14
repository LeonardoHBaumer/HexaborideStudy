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

Boron is modelled with its natural isotopic composition:

    B-10  19.9%   large capture cross section (~3840 barns at 25 meV)
    B-11  80.1%   negligible capture cross section (~0.005 barns)

The isotopes are declared explicitly (see materials/HexaborideMaterials.cc)
because the high-precision neutron physics needs per-isotope cross sections.
Letting the NIST manager build "natural boron" as a single element is not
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
|   |-- plot_capture.py
|   |-- plot_secondary_yield.py
|   |-- plot_escape.py
|   |-- plot_products_to_readout.py
|   |-- plot_gamma_branch.py
|-- NeutronCapture/
    |-- CMakeLists.txt
    |-- NeutronCapture.cc            main()
    |-- include/                     Headers
    |-- src/                         Implementation
    |-- macros/
    |   |-- generate_macros.sh       Writes the six sweep macros
    |   |-- <MAT>_<GEOM>.mac         Auto-generated; do not edit by hand
    |   |-- vis.mac
    |-- output/ntuple/               Merged CSV, one file per run
    |-- build/


--------------------------------------------------------------------------------
MATERIALS
--------------------------------------------------------------------------------

Three alkaline-earth hexaborides, each MB6 (one metal atom, six borons):

    Material   Density (g/cm3)   Molar mass (g/mol)   n(B-10) (cm^-3)
    CaB6       2.44              104.9                1.67e22
    SrB6       3.42              152.5                1.61e22
    BaB6       4.28              202.2                1.52e22

Densities are the values measured for the laboratory samples.

Note the ordering. BaB6 is by far the densest material, yet it has the
LOWEST B-10 number density. The heavy metal atom occupies mass without
contributing capture cross section, diluting the boron. Capture probability
tracks n(B-10), not mass density, so the ranking throughout the results is
consistently CaB6 > SrB6 > BaB6.

To add a material, edit materials/HexaborideMaterials.cc. It is the single
place where materials are defined; every executable reads from it.


--------------------------------------------------------------------------------
GEOMETRIES
--------------------------------------------------------------------------------

Two modes, selected at runtime:

FilmSlab
    Film alone in vacuum. Neutron enters from -Z. Nothing downstream.
    Used for quantities intrinsic to the film: capture, secondary yield,
    energy retained, escape fraction, gamma branch.

FilmOnSi
    Film backed by a 500 um silicon sensor, in direct contact. No aluminium,
    no p++ layer, no contacts: an idealised readout. Used for quantities that
    require a readout: charged products reaching the silicon.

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

Step 1 -- confirm the datasets exist:

    ls $HOME/geant4/install/share/Geant4/data/

You should see G4NDL, G4EMLOW, PhotonEvaporation, RadioactiveDecay and
others. If G4NDL is missing, GEANT4 was installed without the datasets.

Step 2 -- export the variables permanently:

    cat >> ~/.bashrc << 'EOF'

    # Geant4 environment
    source $HOME/geant4/install/bin/geant4.sh
    export G4NEUTRONHPDATA=$GEANT4_DATA_DIR/G4NDL4.7.1
    export G4LEDATA=$GEANT4_DATA_DIR/G4EMLOW8.6.1
    export G4LEVELGAMMADATA=$GEANT4_DATA_DIR/PhotonEvaporation6.1
    export G4RADIOACTIVEDATA=$GEANT4_DATA_DIR/RadioactiveDecay6.1.2
    export G4PARTICLEXSDATA=$GEANT4_DATA_DIR/G4PARTICLEXS4.1
    export G4PIIDATA=$GEANT4_DATA_DIR/G4PII1.3
    export G4REALSURFACEDATA=$GEANT4_DATA_DIR/RealSurface2.2
    export G4SAIDXSDATA=$GEANT4_DATA_DIR/G4SAIDDATA2.0
    export G4ABLADATA=$GEANT4_DATA_DIR/G4ABLA3.3
    export G4INCLDATA=$GEANT4_DATA_DIR/G4INCL1.2
    export G4ENSDFSTATEDATA=$GEANT4_DATA_DIR/G4ENSDFSTATE3.0
    EOF

    source ~/.bashrc

Adjust the install path and the dataset version numbers to match your
installation -- they change between GEANT4 releases.

Step 3 -- verify:

    echo $G4NEUTRONHPDATA

Must print a path ending in G4NDL. An empty line means it failed.

Step 4 -- verify physically, which is what actually matters. Run a short
neutron job and check that capture is of the expected order (see VALIDATION
below). A capture probability near zero means the data is not being found,
regardless of what the environment variables say.


--------------------------------------------------------------------------------
BUILD
--------------------------------------------------------------------------------

    cd ~/HexaborideStudy/NeutronCapture
    mkdir -p build && cd build
    cmake ..
    make -j4

The "Could NOT find XKB" warning during cmake is harmless.

After editing any .cc or .hh, only `make -j4` is needed.


--------------------------------------------------------------------------------
RUN
--------------------------------------------------------------------------------

Interactive, for geometry inspection:

    cd ~/HexaborideStudy/NeutronCapture/build
    ./NeutronCapture

Batch, producing CSV:

    ./NeutronCapture ../macros/CaB6_FilmSlab.mac

To regenerate the sweep macros (e.g. to change event count or thickness
list, both defined at the top of the script):

    bash ../macros/generate_macros.sh

Full sweep, all materials and geometries, roughly 35 minutes:

    for MAT in CaB6 SrB6 BaB6; do
      for GEOM in FilmSlab FilmOnSi; do
        ./NeutronCapture ../macros/${MAT}_${GEOM}.mac > /dev/null 2>&1
      done
    done

Then merge the per-thread files:

    bash ~/HexaborideStudy/analysis/merge_all.sh

The merge step is required after every run. GEANT4 in multithreaded mode
writes one CSV per worker thread; the plotting scripts read the merged file.


--------------------------------------------------------------------------------
MACRO COMMANDS
--------------------------------------------------------------------------------

    /detector/setMaterial   CaB6 | SrB6 | BaB6
    /detector/setThickness  <value> um
    /detector/setGeometry   FilmSlab | FilmOnSi

All three trigger a geometry rebuild, so a full parameter sweep runs inside
a single macro with no recompilation. See src/DetectorMessenger.cc.


--------------------------------------------------------------------------------
OUTPUT COLUMNS
--------------------------------------------------------------------------------

One CSV row per event, 15 columns:

     0  FilmEdep_keV        Energy deposited in the film
     1  SensorEdep_keV      Energy deposited in the Si sensor (FilmOnSi only)
     2  Captured            1 if a capture occurred in the film
     3  AlphaEscaped        1 if an alpha left the film, ANY direction
     4  Li7Escaped          1 if a Li-7 left the film, ANY direction
     5  AlphaFilmEdep_keV   Energy the alpha deposited inside the film
     6  Li7FilmEdep_keV     Energy the Li-7 deposited inside the film
     7  Gamma478            478 keV gammas emitted in the film
     8  AlphaEmitted        Alphas created by the capture
     9  Li7Emitted          Li-7 created by the capture
    10  AlphaToSensor       Alphas that crossed film -> sensor
    11  Li7ToSensor         Li-7 that crossed film -> sensor
    12  AlphaForward        Alphas that left through the +Z face
    13  Li7Forward          Li-7 that left through the +Z face
    14  Gamma478Escaped     478 keV gammas that left the film unscattered


THREE QUANTITIES THAT MUST NOT BE CONFUSED

This is the single most important thing to understand about the output.
For each charged product there are three distinct counts, and using the
wrong one silently produces a plot that looks plausible and means
something other than what its axis label claims:

    Emitted   The product was created by the capture. It may never leave
              the film. This is a nuclear quantity: exactly one alpha and
              one Li-7 per capture, always.

    Escaped   The product left the film in ANY direction, including
              backwards, away from any readout. Roughly twice Forward.

    Forward   The product left through the +Z face, towards where a readout
              sits. Capped at ~0.5 of Emitted by isotropy: half the products
              are born heading the wrong way.

    ToSensor  The product crossed into the silicon. Only defined in FilmOnSi.
              Numerically equal to Forward, which serves as a cross-check
              since the two are computed by independent means.

The invariant Emitted >= Escaped >= Forward ~= ToSensor holds event by
event and is worth asserting whenever the scoring is modified.


--------------------------------------------------------------------------------
ANALYSIS SCRIPTS
--------------------------------------------------------------------------------

All read from output/ntuple/ and share column definitions via hexdata.py.

plot_capture.py
    Capture probability per incident neutron vs thickness. FilmSlab.
    Rises monotonically; saturates only at thicknesses far beyond the
    useful range.

plot_secondary_yield.py
    Particles EMITTED per incident neutron vs thickness. FilmSlab.
    Numerically identical to the capture curve, since each capture emits
    exactly one alpha and one Li-7. Prints emitted-per-capture, which must
    be 1.000: a built-in scoring check.

plot_escape.py
    Forward escape fraction (Forward / Emitted) vs thickness. FilmSlab.
    Starts near the isotropic ceiling of 0.5 for ultrathin films and falls
    as self-absorption sets in. The alpha and the Li-7 separate cleanly,
    each losing half its escape probability at roughly its own range.

plot_products_to_readout.py
    Charged products reaching the silicon per incident neutron. FilmOnSi.
    No energy threshold: this is a kinematic count, not a detection
    efficiency. Shows the capture-vs-escape trade-off explicitly, and this
    is the curve that peaks. Prints a consistency check: the counted total
    must equal capture x escape-per-capture, computed independently.

plot_gamma_branch.py
    478 keV gammas emitted and escaped, per incident neutron. FilmSlab.
    Emission sits flat at the ~0.94 nuclear branching ratio. Escape is
    1.000 at every thickness: the film is transparent to this gamma.


--------------------------------------------------------------------------------
RESULTS
--------------------------------------------------------------------------------

With natural boron, 25 meV neutrons, 200,000 events per point.

Capture probability

    Thickness    CaB6      SrB6      BaB6
    0.1 um       0.068%    0.067%    0.061%
    3 um         1.935%    1.873%    1.751%
    10 um        6.215%    6.017%    5.702%
    50 um        27.68%    26.85%    25.57%
    110 um       50.93%    49.65%    47.54%

Even at 110 um, natural-boron film captures barely half the incident
neutrons. This is the quantitative case for isotopic enrichment.

Charged products reaching the readout: the curve peaks.

    CaB6   0.881% at 3 um
    SrB6   0.812% at 3 um
    BaB6   0.728% at 4 um

The optimum sits at 3-4 um for all three materials. It is set by the alpha
range, not by the capture cross section: thicker film captures more neutrons
but buries their products. At 110 um, 51% of neutrons are captured and 99% of
their products never escape.

Because the optimum is fixed by range rather than cross section, isotopic
enrichment would change HOW MUCH signal is obtained, not WHERE the optimum
lies.

478 keV gamma branch

    Emitted:  0.93 per capture, flat in thickness (nuclear branching ratio)
    Escaped:  1.000 of emitted, at every thickness up to 110 um

The film is transparent to the capture gamma. That energy is lost to the
signal, and in FilmOnSi geometry it reappears as background in the silicon.


--------------------------------------------------------------------------------
VALIDATION
--------------------------------------------------------------------------------

The simulation is checked against an independent analytic model. For a film
of thickness t, the capture probability is

    P = 1 - exp(-Sigma * t),    Sigma = n(B-10) * sigma

with sigma = 3840 barns at 25 meV. For CaB6, Sigma = 64.2 cm^-1:

    Thickness    Simulated    Analytic
    0.1 um       0.068%       0.064%
    10 um        6.215%       6.218%
    50 um        27.68%       27.4%
    110 um       50.93%       50.65%

Agreement holds across three orders of magnitude in thickness.

Further internal checks, all built into the analysis scripts:

  - Emitted per capture = 1.000 for both alpha and Li-7 (nuclear
    stoichiometry).
  - Forward / ToSensor = 0.998, computed by independent means (momentum sign
    vs volume-pointer comparison).
  - Products-to-readout equals capture x escape, computed independently.
  - Gamma emission per capture = 0.93, matching the literature branching
    ratio of ~94%.


--------------------------------------------------------------------------------
COMMON ERRORS
--------------------------------------------------------------------------------

Capture probability comes out near zero
    Neutron HP data is not being found. See ENVIRONMENT SETUP. This fails
    silently; there is no error message.

"There exists more than ONE logical volume in store named: World!"
    Geometry rebuilds were leaving stale volumes in the stores, and lookups
    by name returned an obsolete volume. Construct() now clears the
    physical, logical and solid stores before rebuilding. If this warning
    reappears after a geometry edit, that cleanup was lost.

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


--------------------------------------------------------------------------------
LIMITATIONS
--------------------------------------------------------------------------------

  - Natural boron only. Isotopic enrichment is not swept.
  - The silicon sensor is idealised: no aluminium anode, no p++ layer, no
    contacts. A realistic front stack absorbs part of the alpha before it
    reaches the active volume, and would lower the efficiency reported here.
  - No detector electronics: no noise, no threshold, no charge collection
    model. The products-to-readout curve is a kinematic count. Converting it
    into a detection efficiency requires specifying a threshold, and the
    result depends strongly on that choice.
  - The neutron source is a monoenergetic pencil beam at normal incidence.
    No angular or energy spread.
  - No scintillation: optical photon production in the hexaboride is not
    modelled, and the input parameters for it (emission spectrum, photon
    yield, decay time, refractive index) are not yet measured.


================================================================================
END
================================================================================
