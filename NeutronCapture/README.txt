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
available, for a total of 18 materials (plus one reference film, B10_elem,
used only to validate the set-up, see VALIDATION):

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
    |   |-- generate_macros.sh       Writes all sweep macros (one distinct
    |   |                            /random/setSeeds before every beamOn)
    |   |-- generate_validation_B10elem.sh   Writes B10_elem_FilmOnSi.mac
    |   |-- <MAT>_<GEOM>.mac         Auto-generated; do not edit by hand
    |   |-- vis.mac
    |-- output/ntuple/               Merged CSV, one file per run
    |-- build/


--------------------------------------------------------------------------------
MATERIALS
--------------------------------------------------------------------------------

18 materials in total. All share the same crystal structure (MB6, cubic).
The undoped densities are X-ray densities from the lattice parameters of the
group's own undoped powders (Hirales et al., Inorg. Chem. 65 (2026) 11641;
a = 4.154, 4.203, 4.268 A for CaB6, SrB6, BaB6): rho = M x 1.66054 / a^3 with
M(B) = 10.811 g/mol, i.e. 2.4311, 3.4104 and 4.3186 g/cm3 (decided at the
meeting of 2026-12-03/04; before that the code used the Materials Project values
2.44, 3.42 and 4.28, which are calculated GGA densities). For comparison, the
powder-XRD lattice parameters of Chen et al., J. Alloys Compd. 366 (2004) L6
(4.1514, 4.1953, 4.2618 A) give 2.436, 3.429 and 4.338 g/cm3; the choice
therefore carries an uncertainty of 0.3-1.3% in the density.

Density rules (all decided with the PI):
 - 100% B-10 compounds keep the unit-cell volume of the natural-boron compound
   and only change the mass of the formula unit:
   rho(B-10) = rho(natural) x M(B-10) / M(natural), M(B-10) = 10.013 g/mol.
   This rule is supported only partly by the literature on isotope effects on
   lattice constants (no data exist for hexaborides; see the project notes).
 - Li-doped compounds (rule B, 2026-12-04): the density is that of the undoped
   compound with the same boron isotopic composition, i.e. the cell is assumed
   to expand just enough to absorb the mass of the Li. Hirales et al. (2026)
   report no density of any sample; their lattice parameters (Fig. 4) imply a
   density change between +0.07 and -0.6% at the measured Li levels if the Li
   adds mass, and between -0.4 and -2.4% if the Li replaces the metal. The Li
   site is unresolved (their 7Li NMR shows two ionic sites, assigned
   qualitatively to interstitial and substitutional positions). Rule B sits at
   the upper end of that range. Li mass 0.491 and 1.245 g/mol per MB6 for 1.0
   and 2.5 at%.

    Material        Density (g/cm3)   n(B-10) (cm^-3)   Notes
    CaB6             2.4311         1.666e+22      natural B
    SrB6             3.4104         1.608e+22      natural B
    BaB6             4.3186         1.536e+22      natural B
    CaB6_B10         2.3202         8.370e+22      100% B-10
    SrB6_B10         3.3033         8.081e+22      100% B-10
    BaB6_B10         4.2163         7.718e+22      100% B-10
    CaB6_Li1         2.4311         1.658e+22      natural B, 1.0 at% Li
    CaB6_Li25        2.4311         1.646e+22      natural B, 2.5 at% Li
    SrB6_Li1         3.4104         1.603e+22      natural B, 1.0 at% Li
    SrB6_Li25        3.4104         1.595e+22      natural B, 2.5 at% Li
    BaB6_Li1         4.3186         1.532e+22      natural B, 1.0 at% Li
    BaB6_Li25        4.3186         1.526e+22      natural B, 2.5 at% Li
    CaB6_B10_Li1     2.3202         8.330e+22      100% B-10, 1.0 at% Li
    CaB6_B10_Li25    2.3202         8.268e+22      100% B-10, 2.5 at% Li
    SrB6_B10_Li1     3.3033         8.054e+22      100% B-10, 1.0 at% Li
    SrB6_B10_Li25    3.3033         8.014e+22      100% B-10, 2.5 at% Li
    BaB6_B10_Li1     4.2163         7.698e+22      100% B-10, 1.0 at% Li
    BaB6_B10_Li25    4.2163         7.669e+22      100% B-10, 2.5 at% Li
    B10_elem        2.4600            1.479e23          validation film only: elemental B, 100% B-10
                                                        (density as in Table 3 of Guardiola et al. 2011)

HISTORY OF THE DENSITIES: until 2026-12-03 the code used 2.44 / 3.42 / 4.28 g/cm3
(natural boron). The sweep of 2026-12-04 (morning) used the Hirales densities and,
for the Li-doped materials, a constant unit-cell volume (rho x M_doped /
M_undoped: +0.2 to +1.2 %). The 12 Li-doped materials were re-run the same
day with rule B (912 points, same seeds, 2 h); the data of the constant-cell run
are kept outside the repository (~/HexaborideStudy_backup_pre_parche_2026-12-01/
ntuple_v4_celdaconstante) and its summary is the project artifact summary_all_v4.csv.
The effect of the rule on the capture is -0.2 to -1.1 % (pooled), as expected from
the density difference, and is <= 0.4 % on the readout and PIN observables.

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

KEY FINDING ON LITHIUM DOPING (the 12 Li materials re-run on 2026-12-04 with rule
B; fine ion steps, independent seeds)

Li level: 1.0 and 2.5 at% mean 1 and 2.5 Li atoms per 100 TOTAL atoms (PI
decision), i.e. x = 0.0707 and 0.1795 Li per MB6. The "at.%" of Fig. 4 of Hirales
et al. (2026), 1.03-2.71, is 100 x x per formula unit (inferred from their sample
names CaB6:Li0.0228 etc.), so the same label means 7 times less Li there: our
levels are 2.6-7.9 times the maximum measured. Any paper must define at.% and give
the conversion.

At these levels the capture changes by -0.2 to -0.7% (analytic expectation, with
Li-6 at 940 b, -0.23 / -0.58% for natural boron: the loss of B-10 atoms per cm3
at fixed density, 0.5-1.2%, partly offset by the Li-6 captures, +0.11 / +0.27%).
Changes versus the undoped material, pooled over thickness (inverse-variance mean
per cation, then over the three cations; statistical, independent errors; the
analytic model, Bragg additivity of elemental stopping powers, in parentheses;
file dopaje_Li_agregado_v5.csv):

    natural boron, 2.5 at%:  capture -0.66 +- 0.16% (-0.58)   ideal readout -1.30 +- 0.55% (-1.12)
                             PIN total (>300 keV) -0.48 +- 0.51% (-1.18)   PIN ion-triggered -1.39 +- 0.51% (-1.18)
    natural boron, 1.0 at%:  capture -0.37 +- 0.16% (-0.23)   ideal readout -1.01 +- 0.55% (-0.44)
                             PIN total -0.53 +- 0.51% (-0.47)   PIN ion-triggered -0.88 +- 0.51% (-0.47)
    100% B-10,    2.5 at%:   capture -0.59 +- 0.06% (-0.72)   ideal readout -0.96 +- 0.26% (-1.05)
                             PIN total -0.93 +- 0.24% (-1.06)   PIN ion-triggered -1.12 +- 0.24% (-1.06)
    100% B-10,    1.0 at%:   capture -0.24 +- 0.06% (-0.29)   ideal readout -0.41 +- 0.26% (-0.42)
                             PIN total -0.53 +- 0.24% (-0.42)   PIN ion-triggered -0.61 +- 0.24% (-0.42)

The model agrees with the simulation within about 2 sigma in every case (the
largest deviation is the B-10 capture at 2.5 at%: -0.59 +- 0.06 against -0.72).
With natural boron the noise (0.5%) does not resolve effects of 1%; with B-10
(0.25%) the effect is seen. The readout falls by about 1% at 2.5 at% under both
density rules tried (constant cell volume: shorter ranges; fixed density: fewer B-10
atoms per cm3), so the sign and size of the readout change do not depend on the
rule, but the capture does: +0.17 +- 0.16% (natural) and +0.09 +- 0.06% (B-10) with
the constant cell (rule A, earlier run) against -0.66 and -0.59% with rule B. The
result follows from the assumed density; it is not an independent test of Li
incorporation, and a Li that replaced the metal instead of adding mass would give
a different density (model: -3.5 / -8.9% at 1.0 / 2.5 at%, readout +2 / +5%; not
simulated). The doping variants are therefore a sensitivity study, not a
prediction for a specific crystal. Li-6 captures emit no Li-7 and no 478 keV gamma:
the gamma emission per capture falls by 0.0015 (1.0 at%) and 0.0030 (2.5 at%) in
natural boron (mean of the three cations), against 0.0010 and 0.0026 expected from
the Li-6 capture fraction (0.11% and 0.27%, sigma = 940 b). Li doping is not an
effective lever for improving neutron detection efficiency in hexaborides.

Note on CATIMA: when the Li-doped compositions were given to CATIMA as one
compound with a fractional stoichiometry (pycatima 1.982), its stopping power
came out 20% above the Bragg sum of its own elemental values, while the
undoped compounds matched that sum exactly. For this reason the doped
ranges were obtained by Bragg additivity of elemental stopping powers.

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
    depositing more than the threshold in the ActiveSi (reference 300 keV;
    the 100 keV counts are also stored).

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

ION TRANSPORT SETTINGS AND RANDOM SEEDS (changed 2026-12-03)

Step functions. The Geant4 default step limit of ions is 0.2 x range (at most
0.1 mm), which is of the order of the whole range of a 0.8-1.5 MeV Li-7 or
alpha in these films (1.7-5 um) and gave a range that depended on the step size.
With normal incidence into silicon, the mean projected range of the 0.84 MeV
Li-7 was 1.87 um with the default steps, 2.38 um with (0.01 x range, <= 0.05
um), and 2.41 um with two finer settings; published SRIM value 2.46 um
(Guardiola et al. 2011, Table 2). For the 1.47 MeV alpha: 5.19 um (default,
with a distorted distribution), 5.22 um (fine), SRIM 5.15 um. The production
runs therefore use, set in src/PhysicsList.cc through G4EmParameters after the
construction of G4EmStandardPhysics (whose constructor would otherwise reset
them):

    SetStepFunction(0.01, 0.05 um)            e+-
    SetStepFunctionIons(0.01, 0.05 um)        general ions
    SetStepFunctionLightIons(0.01, 0.05 um)   alpha and light ions

The run output lists them ("Step function for light ions (0.01, 5e-05 mm)").
Effect of the old default steps on the observables (same macros, 1e6 events):
capture unchanged (< 0.01%); ideal readout in hexaborides 7-15% lower; PIN
3-6% lower; zero-threshold efficiency of an elemental B-10 film 14% lower;
300 keV efficiency 1-3% lower. All results before 2026-12-03 were obtained
with the default steps and are obsolete.

Random seeds. Until 2026-12-02 no seed was set, so every macro started from the
same random sequence and the sweeps of different materials were correlated
(correlation of the capture residuals up to 0.98 between CaB6 and SrB6,
1.00 between 1.0 and 2.5 at% Li). generate_macros.sh now writes a distinct
/random/setSeeds before every beamOn (1368 different pairs). After the
re-run the correlation between materials of the capture residuals is 0.008 on
average (sd 0.18 over 153 pairs, 0.19 expected for independent data). In
multithreaded runs the same seeds reproduce the result to within the thread
scheduling (6309 and 6310 captures in 1e5 events), different seeds do not.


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

Full sweep, all 18 materials and 3 geometries (1368 points; 2.6 h on 4 threads
with the fine ion steps):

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

All figure scripts draw two panels: natural boron (19.9% B-10, left) and 100% B-10
(right) (plot_gamma_branch.py: natural boron only, three panels). Line style
encodes dopant: solid = undoped, dotted = 1.0 at% Li, dash-dot = 2.5 at% Li.
The PIN scripts use the threshold PIN_THRESHOLD_KEV = 300 keV defined in
hexdata.py (the 100 keV columns stay in summary_all.csv for comparison).

make_summary.py
    Builds analysis/summary_all.csv (one row per material x geometry x
    thickness) from output/ntuple. All 18 materials by default (--natural
    keeps only natural boron). Includes gamma478_interacted_frac (column 18 of
    the ntuple), mean_other_edep_per_capture_keV, pin_eff_gt100keV and
    pin_eff_gt300keV (with errors).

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
    No energy threshold. Shows the capture-vs-escape trade-off; broad maximum
    at 3-6 um for all materials (statistical noise of 1-2% hides the exact
    position).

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
    ActiveSi detection efficiency (deposit > 300 keV) vs thickness.
    PracticalPIN. PIN/ideal readout is ~0.57-0.59 on the plateau 4-10 um
    (~8% of the products are lost in the front stack and ~25% of the rest fall
    below the 300 keV threshold). Curve saturates into a plateau above 3-4 um
    (natural boron) and has a maximum at 2.5-3 um (B-10).

BAR CHART SCRIPTS (at fixed 3 um):

plot_capture_barplot.py
    Capture probability for all 18 materials at 3 um. FilmSlab.

plot_readout_barplot.py
    Products reaching ideal Si readout for all 18 materials at 3 um.
    FilmOnSi.

plot_pin_barplot.py
    ActiveSi detection efficiency for all 18 materials at 3 um.
    PracticalPIN, 300 keV threshold.


--------------------------------------------------------------------------------
RESULTS SUMMARY

All results come from the sweep of 2026-12-04 (the 12 Li-doped materials were re-run later that day with density rule B; the six undoped materials are unchanged) (densities of Hirales 2026, fine
ion steps, independent seeds; 200,000 events per point, 500,000 for
PracticalPIN; errors are binomial). Natural boron / 100% B-10. Earlier numbers
are obsolete. Tables: tabla_3um_18_materiales_v5.csv, maximos_y_mesetas_v4.csv (undoped materials only; unchanged by the Li re-run).

CAPTURE AT 3 um (FilmSlab), %:

    CaB6: 1.908 +- 0.031   CaB6_B10: 9.346 +- 0.065
    SrB6: 1.879 +- 0.030   SrB6_B10: 8.914 +- 0.064
    BaB6: 1.719 +- 0.029   BaB6_B10: 8.561 +- 0.063

At 110 um: 50.90 / 49.54 / 48.07 (+-0.11) and 97.16 / 96.71 / 96.28 (+-0.04).
A single 3 um point has 1.6% noise in natural boron; compare the doped
variants with curves pooled over thickness (see KEY FINDING ON LITHIUM DOPING).

PRODUCTS REACHING IDEAL READOUT AT 3 um (FilmOnSi), %:

    CaB6: 0.922 +- 0.021   CaB6_B10: 4.531 +- 0.048
    SrB6: 0.942 +- 0.022   SrB6_B10: 4.222 +- 0.046
    BaB6: 0.794 +- 0.020   BaB6_B10: 3.750 +- 0.043

Plateau 4-10 um (weighted mean): natural 0.955 / 0.882 / 0.781 (+-0.008),
B-10 4.162 / 3.806 / 3.433 (+-0.017). Maximum of the sweep (best point):
natural 1.014 +- 0.023 (CaB6), 0.942 +- 0.022 (SrB6), 0.826 +- 0.020 (BaB6);
B-10 4.630, 4.254, 3.750 (+-0.043-0.048). The maximum is flat within the noise
(thickness at the best point 7.0, 3.0, 3.5 um in natural boron; within one sigma
3.5-7, 3-3.5, 3.5-5 um): report the plateau, not the thickness of the maximum.
The optimum is set by the ion ranges (alpha 3.6-4.1 um effective), not by the
capture cross section.

PRACTICAL PIN EFFICIENCY (PracticalPIN, deposit > 300 keV, all triggers), %:

    at 3 um:  CaB6 0.551   SrB6 0.524   BaB6 0.486   (+-0.010)
              CaB6_B10 2.607   SrB6_B10 2.439   BaB6_B10 2.221   (+-0.022)
    plateau 4-10 um (weighted mean):
              natural 0.542 / 0.502 / 0.461 (+-0.003)
              B-10    2.361 / 2.173 / 1.980 (+-0.007)
    same plateau with a 100 keV threshold: natural 0.743 / 0.696 / 0.636,
    B-10 3.261 / 3.031 / 2.767.

PIN(300 keV)/ideal readout on the plateau: 0.567 / 0.570 / 0.590 (natural),
0.567 / 0.571 / 0.577 (B-10).

478 KEV GAMMA BRANCH (FilmSlab, 2026-12-04 sweep):

    Emission:    0.9378 / 0.9376 / 0.9373 per capture in natural boron
                 (Ca / Sr / Ba, +-0.0003) and 0.9370 / 0.9367 / 0.9370 in B-10,
                 flat in thickness; falls by 0.0015 (1.0 at% Li) and 0.0030
                 (2.5 at% Li) because Li-6 captures emit none
    Interaction: fraction of the emitted gammas that interact inside the
                 film at 110 um: 0.61%, 0.86%, 1.18% (Ca, Sr, Ba)

The simulated interaction agrees with the NIST XCOM total attenuation
(coherent scattering included) with scale factors of 0.97 +- 0.02, 1.01 +- 0.02
and 0.98 +- 0.02 (Ca, Sr, Ba; thicknesses >= 1 um, counting errors, sigma = 3867.12
b). The film is practically transparent to the capture gamma, but not exactly:
99.4%, 99.2% and 98.9% of the emitted gammas leave a 110 um film without
interacting (natural boron).

THRESHOLD DEPENDENCE OF THE PIN EFFICIENCY (thresholds 20-600 keV applied to
SensorEdep_keV of the existing CSVs, plateau 4-10 um; umbral_PIN_resumen_v5.csv):
the efficiency of the events with an ion crossing the stack falls from 0.712 /
0.663 / 0.605% at 100 keV to 0.538 / 0.500 / 0.458% at 300 keV in natural boron
(-24.4 / -24.6 / -24.4%; B-10: -24.6 / -25.0 / -25.0%); the analytic model with
the Al/Si stack gives -24.8 / -24.7 / -24.7% (natural) and -25.1 / -25.0 /
-24.9% (B-10). Including all triggers the fall is 26.7-28.4% (18 materials). Triggers with no
ion crossing the stack (100 keV) are 4.2 / 4.8 / 4.9% of all triggers in natural
boron (4.3-5.1% in B-10); a 300 keV threshold removes 89 / 90 / 87% of them
(91-92% in B-10); their energy spectrum ends at the Compton edge of the 478 keV
gamma (311 keV). All captures among them carry a 478 keV gamma. A separate part
of the no-ion triggers (5.7 / 7.6 / 6.4% of them in natural boron, 0.9-1.2% in
B-10) are events without a capture in the film; their origin (neutron
interactions in the Si or Al?) was not identified. Script:
analysis/pin_threshold_sweep.py (reads the merged CSVs of the 18 materials and
writes umbral_barrido_PIN_v5.csv and espectro_sensor_PIN_v5.csv to
~/.claude-science-scratch/).

DIRECT IONISATION BY THE NEUTRON:

    The energy deposited in events with no capture is 2.4e-6 of the total
    film deposit over all 18 materials (7.0e-6 in the natural-boron
    materials alone; the largest single no-capture event deposits 3.3 MeV and
    was not investigated): direct ionisation by the neutron is negligible.
    (The identity residual under OUTPUT COLUMNS does not measure this.)

--------------------------------------------------------------------------------
VALIDATION
--------------------------------------------------------------------------------

1) Capture probability. Analytic model: P = 1 - exp(-Sigma * t), Sigma =
n(B-10) * sigma. The reference cross section is the evaluated standard of
Carlson et al., Nucl. Data Sheets 148 (2018) 143, Tables XIII-XIV:
sigma(B-10(n,alpha)) = 3844.121 b +- 0.82% at 0.0253 eV (ENDF/B-VIII.0 data
file: 3844.15 b), scaled by 1/v to the beam energy of 25 meV:
3844.121 x sqrt(25.3/25) = 3867.12 b. (The textbook value 3840 b, Knoll p. 507
and Guardiola et al. 2011, Table 1, is a secondary source.) Fitting sigma_eff to
the six undoped materials (180 points) gives 3867.5 +- 1.5 b (chi2/ndf =
191.0/179), 3873.5 +- 2.9 b (three natural, 96.8/89) and 3865.1 +- 1.8 b (three
B-10, 88.3/89); with the fixed 3867.12 b the six give chi2 = 191.0 and with 3840
b chi2 = 509.2. The observed/predicted capture (3867.12 b) is 0.998-1.007 at
1-10 um, 1.000-1.007 at 12-30 um and 0.9998-1.0024 at >= 40 um. The cross
section actually used by the simulation can be read from the data file: G4NDL
4.7.1 obtains its neutron cross sections and final states from JEFF-3.3
(README.old3 of the data set; Plompen et al., Eur. Phys. J. A 56 (2020) 181;
conversion described in Mendoza et al., IEEE Trans. Nucl. Sci. 61 (2014) 2357).
The B-10(n,alpha) cross section (Inelastic/F27/5_10_Boron.z, MT 107) is 3842.6 b
at 25.3 meV and 3865.5 b at 25 meV (log-log interpolation; 3866.0 b by linear
interpolation). The fitted 3867.5 +- 1.5 b is 2.0 b (1.3 sigma) above that
value and 0.4 b above the scaled ENDF/B-VIII.0 standard.

2) Ion transport. The ideal-readout efficiency was compared with the standard
straight-track model (Guardiola et al. 2011, Eqs. 2.1-2.6, attributed there to
McGregor et al., NIM A 500 (2003) 272, Eqs. 18a and 19), summed over alpha and
Li-7 and over both branches (93.7/6.3%), with ion ranges from CATIMA (pycatima
1.982, CSDA) and Bragg additivity of the elemental stopping powers (per-gram
stopping of B-10 scaled by M(natural)/M(B-10)); only the B-10 reaction products
are modelled. The model is a stand-in with an uncertainty of about 3-5% in
the ranges (CATIMA is not a refereed code; against the SRIM ranges published by
Guardiola et al. it differs by 1.4-2.8% for alpha and 4.8-10% for Li-7). The
mean simulated/analytic ratio over 1-10 um is 0.976 +- 0.006, 1.017 +- 0.007
and 0.973 +- 0.007 for CaB6, SrB6 and BaB6 (natural boron) and 0.982, 1.003 and
0.975 (+-0.003) for the B-10 materials. These ratios belong to the model
rebuilt on 2026-12-04 and are not comparable with those of earlier versions
of this file. The effective escape ranges fitted to the simulation (alpha
4.097, 3.823, 3.616 um; Li-7 2.072, 1.972, 1.817 um for Ca, Sr, Ba; fit with a 2%
systematic floor; rangos_efectivos_v4.csv) are 0.95-0.97 (alpha) and 0.96-1.01
(Li-7) of the CATIMA branch-weighted CSDA ranges. For the PIN (own extension of
the model with the Al/Si stack and the threshold; not published as such) the
ratio simulation/model for the ion-triggered efficiency at 300 keV over 4-10 um
is 0.987 / 1.030 / 1.038 (natural, +-0.006-0.007) and 0.996 / 1.028 / 1.023
(B-10, +-0.003).

3) Elemental B-10 film on ideal Si (B10_elem, 2.46 g/cm3; 1e6 events per
thickness, 0.25-10 um), compared with the model with the same thresholds and
with published Geant4 results at a 300 keV threshold:

    Threshold     Geant4 11.4.3, fine steps   Default steps   Analytic model
    300 keV       4.08 +- 0.02% (2.0 um)      3.99%           4.06% (2.25 um)
    100 keV       5.23 +- 0.02% (2.5 um)      4.95%           5.14% (2.5 um)
    none (ion     6.26 +- 0.03% (2.75 um)     5.35%           6.03% (2.75 um)
    reaches Si)

The simulation/model ratio at 300 keV is 0.99-1.02 at all thicknesses; at 100
keV 1.00-1.05 up to 6 um, 1.08 at 8 um and 1.12 at 10 um; with no threshold
1.01-1.05. Published
at 300 keV: 4.04% at 2 um (10B 2.34 g/cm3, 4H-SiC, Geant4 QGSP-BERT-HP; Alanazi
et al., JINST 21 (2026) P01011) and ~3.9% at 2.5 um (Zhang et al., IEEE Sens.
J. 21 (2021) 20145, as quoted by Li et al., Sensors 26 (2026) 6901). Guardiola
et al. (2011) report, at zero low-level discriminator, maxima of 5% with
MCNPX 2.6.0 and 3.3% with Geant4 9.2 for 10B films; this simulation gives more
than both (5.35% with the default steps, 6.26% with the fine steps). Their analytic curve (Fig. 4, ~4.1% at 0.7
mg/cm2) coincides with their Eq. 2.5 taken literally, which contains one
range only (alpha only); adding the Li-7 branch gives the 6.3% found here. The
reasons for their MCNPX and Geant4 values were not investigated.

4) Statistical independence. With the 2026-12-04 seeds (offset 5000, all
distinct) the residuals of the capture sweeps of different materials are
uncorrelated: mean pairwise correlation 0.003, sd 0.180 (0.183 expected for
independent data).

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

Ion ranges or readout efficiencies 7-15% lower than expected
    The Geant4 default step function for ions is too coarse for ranges of a
    few um. Check that the run output lists "Step function for light ions
    (0.01, 5e-05 mm)" and the same for general ions (see ION TRANSPORT
    SETTINGS AND RANDOM SEEDS).

Sweeps of different materials show identical fluctuations
    A /random/setSeeds line is missing before the beamOn (regenerate the
    macros with generate_macros.sh).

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

  - Ion ranges in the hexaborides are not validated against SRIM or
    measurements: no SRIM values for CaB6, SrB6 or BaB6 are published, and the
    only independent reference used here (CATIMA, CSDA) differs from the
    published SRIM values for B and Si by 1.4-10%. Results depending on the
    ranges carry an uncertainty of about 3-5% (readout) from this source.

  - The analytic models used for cross-checks are the standard straight-track
    model plus own extensions (threshold, front stack); they have the same
    limitation and are not independent of the range data.

  - The Li-doping variants assume that Li adds mass at constant lattice
    volume. The ~1% decrease of the readout follows from that assumption.
    The simulated levels (1.0 and 2.5 at% = 1 Li per 100 atoms, x = 0.0707 and
    0.1795 per MB6) are 3-7 times higher than the measured ones (Hirales 2026);
    whether the measured x is Li per formula unit is not confirmed.

  - The ion step function was tuned on projected ranges in silicon (0.84 MeV
    Li-7 and 1.47 MeV alpha) and checked on elemental B-10 films; it was
    not varied further in the hexaborides.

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
    efficiency applies a fixed threshold (300 keV in the analysis, 100 keV in
    the columns kept for comparison) but does not model noise
    or charge trapping.

  - No scintillation. Optical photon production is not modelled. Input
    parameters (emission spectrum, photon yield, decay time, refractive
    index) are not yet measured.

  - Intermediate enrichment requires new material entries in
    HexaborideMaterials.cc.


================================================================================
END
================================================================================
