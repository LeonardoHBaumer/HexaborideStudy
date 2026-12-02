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
recoil (the Li-7 is left in its 478 keV excited state: the ~94% branch). In
the other ~6% the Li-7 is born in its ground state and the ions share
2.79 MeV (alpha 1.78 MeV, Li-7 1.01 MeV) with no gamma; the G4NDL 4.7.1 cross
sections give a 6.3% ground-state branch at 1e-5 eV. Both products are
short-range ions: a few micrometres in these
materials. That short range is what makes film thickness the central design
parameter, and it is what this module is built to quantify.

Two isotopic compositions of boron and three lithium-doping levels are
available, for a total of 18 materials:

    Natural boron (19.9% B-10):  CaB6, SrB6, BaB6
                                  + Li 1.0 at%  and  + Li 2.5 at% variants
    100% B-10 enriched:          CaB6_B10, SrB6_B10, BaB6_B10
                                  + Li 1.0 at%  and  + Li 2.5 at% variants

The isotopes are declared explicitly in materials/HexaborideMaterials.cc
because the high-precision neutron physics needs per-isotope cross sections.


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
|   |-- plot_gamma_branch.py         478 keV gamma emission and interaction
|   |-- plot_direct_residual.py      Bookkeeping check (identity residual)
|   |-- plot_pin_efficiency.py       Practical PIN detection efficiency
|   |-- plot_capture_barplot.py      Bar chart: capture at 3 um
|   |-- plot_readout_barplot.py      Bar chart: readout products at 3 um
|   |-- plot_pin_barplot.py          Bar chart: PIN efficiency at 3 um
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

18 materials in total. All share the same crystal structure (MB6, cubic).
The undoped densities in HexaborideMaterials.cc are Materials Project
(calculated, GGA) values: SrB6 3.42 g/cm3 (mp-242) and BaB6 4.28 g/cm3
(mp-954) were checked against the Materials Project pages; CaB6 2.44 g/cm3
(mp-865) was not checked (the page could not be retrieved). Materials Project
states that its calculated densities are typically underestimated because
computed cell volumes are overestimated by ~3% (+-6%). Li-doped densities are
calculated assuming constant unit-cell volume (rho_doped = rho_undoped x
M_doped / M_undoped; the Ba values were corrected on 2026-12-02, see below).

    Material        Density (g/cm3)   n(B-10) (cm^-3)   Notes
    CaB6            2.4400            1.672e22      natural B
    SrB6            3.4200            1.613e22      natural B
    BaB6            4.2800            1.522e22      natural B
    CaB6_B10        2.3287            8.401e22      100% B-10
    SrB6_B10        3.3126            8.104e22      100% B-10
    BaB6_B10        4.1786            7.648e22      100% B-10
    CaB6_Li1        2.4510            1.672e22      natural B, 1.0 at% Li
    CaB6_Li25       2.4690            1.672e22      natural B, 2.5 at% Li
    SrB6_Li1        3.4310            1.613e22      natural B, 1.0 at% Li
    SrB6_Li25       3.4490            1.613e22      natural B, 2.5 at% Li
    BaB6_Li1        4.2904            1.522e22      natural B, 1.0 at% Li
    BaB6_Li25       4.3064            1.522e22      natural B, 2.5 at% Li
    CaB6_B10_Li1    2.3401            8.401e22      100% B-10, 1.0 at% Li
    CaB6_B10_Li25   2.3576            8.401e22      100% B-10, 2.5 at% Li
    SrB6_B10_Li1    3.3236            8.104e22      100% B-10, 1.0 at% Li
    SrB6_B10_Li25   3.3405            8.104e22      100% B-10, 2.5 at% Li
    BaB6_B10_Li1    4.1890            7.648e22      100% B-10, 1.0 at% Li
    BaB6_B10_Li25   4.2050            7.649e22      100% B-10, 2.5 at% Li

DENSITIES OF THE 100% B-10 MATERIALS (corrected 2026-12-02)

The _B10 materials keep the unit-cell volume of the natural-boron compound;
only the mass of the formula unit changes (6 x 10.013 instead of 6 x 10.811
g/mol): rho(B-10) = rho(natural) x M(B-10) / M(natural). This gives
CaB6_B10 2.3287, SrB6_B10 3.3126 and BaB6_B10 4.1786 g/cm3 (Li-doped values in
the table above). Until commit 26320a3 these materials were built with the
natural-boron densities (2.44, 3.42, 4.28), which overestimated n(B-10) by
4.8%, 3.2% and 2.4% and the capture at 3 um by 4.5%, 3.1% and 2.3%. The same
edit fixes a typo in the Li mass of CaB6_B10_Li1, SrB6_B10_Li1 and
BaB6_B10_Li1 (0.478 g/mol instead of the 0.491 g/mol used for natural boron).
All 27 _B10 macros were re-run (684 points, same numbers of events as the
natural-boron sweeps, 19-column CSVs with the corrected gamma counting).

CORRECTION OF THE BaB6 Li-DOPED DENSITIES (2026-12-02): BaB6_Li1 and BaB6_Li25
had been built with 4.272 and 4.288 g/cm3, about 0.4% below the constant-volume
values (4.2904 and 4.3064 g/cm3); the Ca and Sr Li-doped densities already
followed the rule to 0.03% or better. The two materials were corrected and
their 6 macros re-run (152 points). The pooled capture ratio doped/undoped
(FilmSlab, all thicknesses) for BaB6 changed from 0.9980 and 0.9994 to 1.0010
and 1.0023 (+-0.0016), now in line with Ca (1.0018, 1.0035) and Sr (1.0021,
1.0038) and with the analytic expectation (+0.10% and +0.27%).

LITHIUM DOPING MODEL

Lithium is incorporated as natural Li (7.5% Li-6, 92.5% Li-7). At 1.0 at%,
x = 7p/(1-p) = 0.07071 Li atoms per MB6 formula unit. At 2.5 at%, x = 0.17949.

Because x is non-integer, the material is built by mass fraction in Geant4
rather than by atom count. The three elements are:

    AddElement(elCa/Sr/Ba, M_metal / M_total)
    AddElement(elBoron,    M_boron / M_total)
    AddElement(elLi,       M_Li    / M_total)

Li-6 has a capture cross section of ~940 barns at 25 meV and produces the
reaction Li-6(n,t)alpha. This channel is counted as a capture and its alpha
is scored as an alpha; the triton is tracked and its energy deposit in the
film falls into OtherFilmEdep (see LIMITATIONS).

KEY FINDING ON LITHIUM DOPING

At 1.0-2.5 at% natural Li the capture probability changes by <= 0.4%, as an
analytic model with Li-6 (940 b) and the Geant4 densities predicts (+0.10% and
+0.27%). B-10 dilution is NOT the cause of the lower efficiency. The deficit
appears AFTER the capture. At 2.5 at% Li, natural boron, pooled over thickness
(inverse-variance mean of the three cations, each relative to its undoped
film):

    per incident neutron:  capture +0.32 +- 0.09%
                           ideal readout -0.66 +- 0.43%
                           PIN (> 100 keV) -1.11 +- 0.36%
    per capture:           ideal readout -0.98 +- 0.44%
                           PIN -1.43 +- 0.37%

At 1.0 at% the PIN is lower by 1.01% per incident neutron, so no clear dose
dependence appears between 1.0 and 2.5 at% within the errors. The effective
alpha escape range is 1.8-2.2% shorter at 2.5 at% (each value +-1%). About 6x
(PIN) to 8x (readout) more events would be needed for +-0.15%. Li-6 captures
also emit no Li-7 and no 478 keV gamma (0.9972 Li-7 per capture at 2.5 at%;
0.934 gamma per capture instead of 0.937). Compare variants with curves pooled
over thickness: single-thickness values at 3 um carry 2-3% noise in natural
boron. Li doping is not an effective lever for improving neutron detection
efficiency in hexaborides.

To add a new material, edit materials/HexaborideMaterials.cc. It is the
single place where materials are defined.


--------------------------------------------------------------------------------
GEOMETRIES
--------------------------------------------------------------------------------

Three modes, selected at runtime:

FilmSlab
    Film alone in vacuum. Neutron enters from -Z. Nothing downstream.
    Used for: capture, secondary yield, energy retained, escape fraction,
    gamma branch, direct-deposition residual.

FilmOnSi
    Film backed by a 500 um silicon sensor in direct contact. No aluminium,
    no p++ layer, no contacts: an idealised readout.
    Used for: kinematic count of charged products reaching the silicon.

PracticalPIN
    Film followed by a realistic front stack:

        Film            variable thickness (converter)
        Al anode        0.05 um
        p++ Si          0.10 um
        ActiveSi        499.60 um   (scored volume)
        n++ Si          0.20 um
        Al cathode      0.25 um

    The Al anode and p++ Si absorb part of the alpha before it reaches
    the active volume. The scored quantity is the fraction of events
    depositing more than 100 keV in the ActiveSi.

The world volume is sized from the film thickness, and the neutron is
launched from the upstream face of the world, so the source stays correctly
positioned across the whole thickness sweep without manual adjustment.


--------------------------------------------------------------------------------
PHYSICS LIST
--------------------------------------------------------------------------------

src/PhysicsList.cc registers:

    G4EmStandardPhysics           EM processes for e-, e+, gamma
    G4DecayPhysics                General particle decay
    G4RadioactiveDecayPhysics     Decay of produced isotopes
    G4HadronElasticPhysicsHP      Neutron elastic scattering, HP data
    G4HadronPhysicsQGSP_BIC_HP    Neutron capture and inelastic, HP data
    G4IonPhysics                  Transport of alpha and Li-7

The two HP components are mandatory. Without them, GEANT4 falls back on
parameterised cross sections that do not reproduce the B-10 thermal capture
resonance, and the simulation will report capture ~ 0 WITHOUT ANY ERROR.

Production cuts: 1 um for all particles.


--------------------------------------------------------------------------------
ENVIRONMENT SETUP -- READ THIS BEFORE RUNNING ANYTHING
--------------------------------------------------------------------------------

GEANT4 needs external datasets (neutron cross sections, nuclear levels,
radioactive decay tables). The installer places them on disk but does NOT
export the environment variables that tell GEANT4 where to find them.

The failure mode is silent. Neutron HP physics finds no data, the neutrons
do not interact, and the simulation reports capture ~ 0. No error, no
warning, just wrong numbers.

Step 1 -- find the correct geant4.sh script:

    find ~ -name "geant4.sh" 2>/dev/null

If more than one result appears, use the one under install/, not under
build/ or geant4-build/. The build-tree version points to paths that no
longer exist after compilation.

Step 2 -- confirm the datasets exist:

    ls <install_path>/share/Geant4/data/

You should see G4NDL, G4EMLOW, PhotonEvaporation, RadioactiveDecay, etc.

Step 3 -- export the variables permanently:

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

Step 4 -- verify physically (the only check that really matters):

    ./NeutronCapture /tmp/test.mac   # test.mac sets CaB6, FilmSlab, 10 um

The run summary must report capture ~ 6.2%. Any value near zero means the
HP data is not being found.


--------------------------------------------------------------------------------
BUILD
--------------------------------------------------------------------------------

    cd HexaborideStudy/NeutronCapture
    mkdir -p build && cd build
    cmake ..
    make -j4

After editing any .cc or .hh file, only make -j4 is needed.


--------------------------------------------------------------------------------
RUN
--------------------------------------------------------------------------------

Batch, producing CSV:

    cd HexaborideStudy/NeutronCapture/build
    ./NeutronCapture ../macros/CaB6_FilmSlab.mac

To regenerate all sweep macros:

    bash ../macros/generate_macros.sh

Full sweep, all 18 materials and 3 geometries (~4-5 hours total):

    for MAT in CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10 \
               CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 \
               BaB6_Li1 BaB6_Li25 CaB6_B10_Li1 CaB6_B10_Li25 \
               SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25; do
      for GEOM in FilmSlab FilmOnSi; do
        echo "Running ${MAT} ${GEOM}..."
        ./NeutronCapture ../macros/${MAT}_${GEOM}.mac > /dev/null 2>&1
      done
    done

    for MAT in CaB6 SrB6 BaB6 CaB6_B10 SrB6_B10 BaB6_B10 \
               CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 \
               BaB6_Li1 BaB6_Li25 CaB6_B10_Li1 CaB6_B10_Li25 \
               SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25; do
      echo "Running ${MAT} PracticalPIN..."
      ./NeutronCapture ../macros/${MAT}_PracticalPIN.mac > /dev/null 2>&1
    done

    bash HexaborideStudy/analysis/merge_all.sh

The merge step is required after every run. GEANT4 writes one CSV per
worker thread; the plotting scripts read the merged file.


--------------------------------------------------------------------------------
MACRO COMMANDS
--------------------------------------------------------------------------------

    /detector/setMaterial   <name>   (any of the 18 materials listed above)
    /detector/setThickness  <value> um
    /detector/setGeometry   FilmSlab | FilmOnSi | PracticalPIN

All three trigger a geometry rebuild, so a full parameter sweep runs inside
a single macro with no recompilation. See src/DetectorMessenger.cc.


--------------------------------------------------------------------------------
OUTPUT COLUMNS
--------------------------------------------------------------------------------

One CSV row per event, 19 columns:

     0  FilmEdep_keV         Total energy deposited in the film
     1  SensorEdep_keV       Energy deposited in the Si sensor
     2  Captured             1 if a capture occurred in the film
     3  AlphaEscaped         1 if an alpha left the film, ANY direction
     4  Li7Escaped           1 if a Li-7 left the film, ANY direction
     5  AlphaFilmEdep_keV    Energy the alpha deposited inside the film
     6  Li7FilmEdep_keV      Energy the Li-7 deposited inside the film
     7  OtherFilmEdep_keV    Energy from all other particles in the film
     8  Gamma478             478 keV gammas emitted in the film
     9  AlphaEmitted         Alphas created by the capture
    10  Li7Emitted           Li-7 created by the capture
    11  AlphaToSensor        Alphas that crossed film -> sensor
    12  Li7ToSensor          Li-7 that crossed film -> sensor
    13  AlphaForward         Alphas that left through the +Z face
    14  Li7Forward           Li-7 that left through the +Z face
    15  Gamma478Escaped      478 keV gammas that left the film unscattered
                             (applied only to gammas counted in column 8)
    16  AlphaThroughStack    Alphas that crossed the front stack into ActiveSi
                             (PracticalPIN only)
    17  Li7ThroughStack      Li-7 that crossed the front stack into ActiveSi
                             (PracticalPIN only)
    18  Gamma478Interacted   Counted 478 keV gammas that interacted at least once
                             inside the film (any step ending in a process other
                             than Transportation, Rayleigh included)

Column 8 counts the gamma at birth, using its energy at the pre-step point of
its first step, so gammas that interact in that step are included. CSVs
produced before this fix (18 columns) used the post-step energy and lost
those gammas: their Gamma478 and Gamma478Escaped columns are not comparable.

The following identity holds for every run:

    FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep

It holds BY CONSTRUCTION: every energy deposit in the film is added to the
total and to exactly one of the three channels. It checks the bookkeeping
(the residual is zero up to numerical effects), not the
physics, and it is NOT a bound on direct ionisation by the neutron. A
physical bound is the energy deposited in events with no capture: 2.3e-6 of
the total film deposit.


WHAT OtherFilmEdep CONTAINS

Natural boron, no Li; Geant4 11.4.3, G4NDL 4.7.1; diagnostic runs with
2e5 events (CaB6, SrB6, BaB6 at 3 and 110 um):

    * Mostly photoelectrons from ~0.74 photons per capture of 1-4.5 keV that
      Geant4 itself creates in the B-10(n,alpha) final state, in pairs of
      equal energy and opposite direction. They come from the energy-balance
      adjustment of G4ParticleHP (G4ParticleHPFinalState::adjust_final_state),
      not from the nuclear data: G4NDL holds a single photon, 477.602 keV.
      They give 98.5-99.6% of Other at 3 um and 69-78% at 110 um.
      /process/had/particle_hp/do_not_adjust_final_state true (given after
      /run/initialize) removes them and changes neither the capture
      probability, the mean film deposit, the PIN efficiency nor the Li
      channel within statistics. They are numerical, not physical.
    * Compton electrons of the 478 keV gamma (21-29% at 110 um). Together
      with photoabsorption of that gamma and a few recoils of rare isotopes
      they account for every capture with Other > 30 keV in undoped films.
    * With Li: the triton of Li-6(n,t)alpha and its delta rays (56% of Other
      at 3 um and 75% at 110 um in CaB6 with 2.5 at% Li).


THREE QUANTITIES THAT MUST NOT BE CONFUSED

    Emitted   Created by the capture. Exactly one alpha and one Li-7
              per B-10 capture. (Li-6(n,t)alpha emits an alpha and no Li-7,
              so Li7Emitted per capture is slightly below 1 with Li.)

    Escaped   Left the film in ANY direction, including backwards.
              Roughly twice Forward.

    Forward   Left through the +Z face, towards the readout.
              Capped at ~0.5 of Emitted by isotropy.

    ToSensor  Crossed into the silicon. Only defined in FilmOnSi and
              PracticalPIN. Numerically equal to Forward (cross-check).

Invariant: Emitted >= Escaped >= Forward ~= ToSensor


--------------------------------------------------------------------------------
ANALYSIS SCRIPTS
--------------------------------------------------------------------------------

All figure scripts plot natural boron only (the 100% B-10 materials are not
used in the paper and are no longer drawn). plot_gamma_branch.py has three
panels; the others have one. Line style encodes dopant: solid = undoped,
dotted = 1.0 at% Li, dash-dot = 2.5 at% Li. In the *_combined.py figures the
open markers carry no meaning (leftover from the removed enrichment legend).

make_summary.py
    Builds analysis/summary_all.csv (one row per material x geometry x
    thickness) from output/ntuple. Natural-boron materials only; --all adds
    the 100% B-10 materials. Includes gamma478_interacted_frac (column 18 of
    the ntuple) and mean_other_edep_per_capture_keV.

SWEEP SCRIPTS (vs thickness):

plot_capture.py
    Capture probability per neutron. FilmSlab. Monotonically rising.
    Validated against P = 1 - exp(-Sigma*t).

plot_secondary_yield.py
    Particles EMITTED per neutron. FilmSlab. Identical to capture curve
    since each B-10 capture emits exactly one alpha and one Li-7.
    Prints emitted-per-capture (must equal 1.000): built-in scoring check.

plot_escape.py
    Forward escape fraction (Forward/Emitted) vs thickness. FilmSlab.
    Starts near 0.5 (isotropic limit) and falls with thickness.
    Alpha and Li-7 separate cleanly, reflecting their different ranges.

plot_products_to_readout.py
    Charged products reaching the silicon per neutron. FilmOnSi.
    No energy threshold. Shows the capture-vs-escape trade-off; curve
    peaks at ~3 um for all materials.

plot_gamma_branch.py
    478 keV gamma, natural boron, FilmSlab. Three panels: emission per
    capture vs thickness (flat at 0.937); fraction of the emitted gammas that
    interact in the film vs thickness, with the NIST XCOM prediction;
    emission per capture vs Li content. Needs 19-column CSVs.

plot_direct_residual.py
    Bookkeeping check, NOT a physical bound. FilmSlab.
    Residual = FilmEdep - AlphaFilmEdep - Li7FilmEdep - OtherFilmEdep is
    zero by construction; any non-zero value plotted is numerical, not
    physical.

plot_pin_efficiency.py
    ActiveSi detection efficiency (deposit > 100 keV) vs thickness.
    PracticalPIN. PIN/ideal readout is ~0.85 (13-16% lower): ~5% from the
    front stack and the rest from the 100 keV threshold.
    Curve saturates into a plateau above 4-5 um.

BAR CHART SCRIPTS (at fixed 3 um):

plot_capture_barplot.py
    Capture probability for all 18 materials at 3 um. FilmSlab.

plot_readout_barplot.py
    Products reaching ideal Si readout for all 18 materials at 3 um.
    FilmOnSi.

plot_pin_barplot.py
    ActiveSi detection efficiency for all 18 materials at 3 um.
    PracticalPIN, 100 keV threshold.


--------------------------------------------------------------------------------
RESULTS SUMMARY
--------------------------------------------------------------------------------

All results: natural boron unless noted. 200,000 events per point
(500,000 for PracticalPIN).

CAPTURE AT 3 um (FilmSlab):

    CaB6: 1.936%    CaB6_B10: 9.35%
    SrB6: 1.873%    SrB6_B10: 9.05%
    BaB6: 1.751%    BaB6_B10: 8.55%

The _B10 values use the corrected densities (see DENSITIES OF THE 100% B-10
MATERIALS); the statistical error of each is +-0.07%.

Li doping changes capture by <= 0.4% (CaB6_Li1: 1.919%, CaB6_Li25: 1.923%),
within the +-1.6% noise of a single 3 um point; see KEY FINDING ON LITHIUM
DOPING.

PRODUCTS REACHING IDEAL READOUT AT 3 um (FilmOnSi):

    CaB6: 0.881%    CaB6_B10: 3.962%
    SrB6: 0.812%    SrB6_B10: 3.727%
    BaB6: 0.712%    BaB6_B10: 3.427%

All curves peak at 3-4 um. The optimum is set by the alpha range (~4 um),
not by the capture cross section. Enrichment changes the yield, not the
optimal thickness.

PRACTICAL PIN EFFICIENCY AT 3 um (PracticalPIN, >100 keV):

    CaB6: 0.705%    CaB6_B10: 3.349%
    SrB6: 0.657%    SrB6_B10: 3.100%
    BaB6: 0.602%    BaB6_B10: 2.881%

PIN/ideal readout is ~0.85 (13-16% lower): the front stack transmits ~0.95 of
the products and ~0.875 of those survive the 100 keV threshold.

478 KEV GAMMA BRANCH (natural boron, CSVs with the 2026-12 counting fix):

    Emission:    0.937 per capture, flat in thickness (CaB6 0.9372, SrB6
                 0.9371, BaB6 0.9369); 0.936 at 1.0 at% Li and 0.934 at
                 2.5 at% Li (Li-6 captures emit no 478 keV gamma)
    Interaction: fraction of the emitted gammas that interact inside the
                 film: 0.09%, 0.09%, 0.16% at 10 um and 0.58%, 0.87%, 1.16%
                 at 110 um (Ca, Sr, Ba)

The simulated interaction agrees with the NIST XCOM total attenuation
(coherent scattering included) within 2% in the attenuation coefficient
(scale factors 0.980, 1.005, 1.015). The film is practically transparent to
the capture gamma, but not exactly: 99.4%, 99.1% and 98.8% of the emitted
gammas leave a 110 um film without interacting.

Triggers with no ion crossing the front stack in PracticalPIN (threshold
100 keV, captures only) are 1.4-1.6% of all triggers at 3 um and 7.6-9.0% at
10 um; they all carry a 478 keV gamma. A 300 keV threshold removes 93-97% of
them at a cost of 20-22% of the ion-triggered efficiency.

DIRECT IONISATION BY THE NEUTRON:

    The energy deposited in events with no capture is 2.3e-6 of the total
    film deposit: direct ionisation by the neutron is negligible. (The
    identity residual under OUTPUT COLUMNS does not measure this.)


--------------------------------------------------------------------------------
VALIDATION
--------------------------------------------------------------------------------

Analytic model: P = 1 - exp(-Sigma * t), Sigma = n(B-10) * sigma_B10
with sigma_B10 = 3840 barns at 25 meV.

For CaB6 natural boron (Sigma = 64.2 cm^-1):

    Thickness    Simulated    Analytic
    0.1 um       0.068%       0.064%
    10 um        6.215%       6.218%
    50 um        27.68%       27.4%
    110 um       50.93%       50.65%

Agreement across three orders of magnitude in thickness.

A fit of sigma_eff to the natural-boron undoped sweeps (CaB6, SrB6, BaB6;
90 points) gives 3869 +- 3 b (chi2/ndf = 80.6/89); 3840 b gives chi2 = 177.
The three undoped 100% B-10 materials alone (corrected densities) give
3869.3 +- 1.8 b (chi2/ndf = 77.8/89), and the six together 3869.2 +- 1.5 b
(chi2/ndf = 157.9/179); with 3840 b the six give chi2 = 516. Fits with
binomial errors. The 3840 b value is quoted, e.g., in Table 1 of Guardiola
et al., JINST 6 (2011) T09001, who take it from a textbook; a primary
evaluation (ENDF/B or Mughabghab) still has to be cited.

Internal consistency checks (all built into analysis scripts):

  - Emitted per capture = 1.000 for alpha and Li-7 in undoped films
    (nuclear stoichiometry)
  - Forward / ToSensor = 0.998 (computed by independent means)
  - Products-to-readout = capture x escape-per-capture (computed independently)
  - Gamma emission per capture = 0.937 (flat; matches the 93.7% Li-7*
    branch of the G4NDL data)
  - FilmEdep = AlphaFilmEdep + Li7FilmEdep + OtherFilmEdep (by construction;
    a bookkeeping check only)


--------------------------------------------------------------------------------
COMMON ERRORS
--------------------------------------------------------------------------------

Capture probability near zero
    Neutron HP data not found. See ENVIRONMENT SETUP. Fails silently.
    Always run the physical verification test before any production run.

"There exists more than ONE logical volume in store named: World!"
    Stale volumes from geometry rebuilds. Construct() clears all stores
    before rebuilding. If this reappears after a geometry edit, that
    cleanup was lost.

find ~ -name "geant4.sh" returns more than one result
    Use the script under install/, not under geant4-build/ or build/.
    The build-tree script points to relative paths that no longer exist.

Gamma 478 keV emission per capture is ~0.80 instead of ~0.94
    Energy window too narrow. The Li-7 recoil emits the gamma in flight,
    producing Doppler spread. Window must be at least +-15 keV.

OtherFilmEdep is always zero
    Missing CreateNtupleDColumn call in RunAction.cc shifts column indices.
    Verify AlphaFilmEdep_keV appears as column 5 in the CSV header.

SensorEdep always zero in PracticalPIN
    AddSensorEdep call missing from SteppingAction.cc. Verify the block
    "if (sensorVol && preVol == sensorVol && edep > 0.)" exists.

Escape probability exceeds 100%
    A per-event flag is being incremented more than once per event.
    Check the Emitted >= Escaped >= Forward invariant.


--------------------------------------------------------------------------------
LIMITATIONS
--------------------------------------------------------------------------------

  - Triton channel only partly scored. Li-6(n,t)alpha captures are counted
    as captures and their alpha is scored as an alpha, but there are no
    triton columns: its film deposit is in OtherFilmEdep and it is not
    counted when it crosses into the sensor. At 2.5 at% Li the Li-6 captures
    are 0.29% of the total in CaB6 (0.273 +- 0.007% predicted).

  - No external gamma. Only the gamma produced by the capture itself is
    simulated; gamma rejection (n/gamma discrimination) is not evaluated.

  - The final-state adjustment of G4ParticleHP is active (default). It adds
    pairs of 1-4.5 keV photons that have no physical meaning (see
    WHAT OtherFilmEdep CONTAINS).

  - Natural source beam. Monoenergetic pencil beam at normal incidence.
    No angular or energy spread.

  - No detector electronics. No noise, no charge collection model. PIN
    efficiency applies a fixed 100 keV threshold but does not model noise
    or charge trapping.

  - No scintillation. Optical photon production is not modelled. Input
    parameters (emission spectrum, photon yield, decay time, refractive
    index) are not yet measured.

  - Intermediate enrichment requires new material entries in
    HexaborideMaterials.cc.


================================================================================
END
================================================================================
