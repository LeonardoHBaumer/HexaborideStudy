#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy_iontest/NeutronCapture
R=$B/build/rt_var; mkdir -p $R; cd $R
LOG=$R/var.log; echo "START $(date +%T)" > $LOG
N=20000
run() { # tag pre-init-commands gun thicknesses mat
  TAG=$1; PRE=$2; GUN=$3; TS=$4; MAT=$5
  mkdir -p $R/$TAG; cd $R/$TAG
  { printf '%s\n/run/initialize\n/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry FilmOnSi\n%s\n' "$PRE" $MAT "$GUN"
    for T in $TS; do printf '/detector/setThickness %s um\n/run/beamOn %s\n' $T $N; done; } > run.mac
  echo "BEGIN $TAG $(date +%T)" >> $LOG
  $B/build/NeutronCapture run.mac > run.out 2>&1; echo "END rc=$? $(date +%T)" >> $LOG
}
A147="/gun/particle alpha
/gun/energy 1.4721 MeV"
L084="/gun/particle ion
/gun/ion 3 7 3 0
/gun/energy 0.8398 MeV"
TSA="4 4.5 5 5.25 5.5 5.75 6 6.5"
TSL="1.5 1.75 2 2.25 2.5 3"
run Si_a_default "" "$A147" "$TSA" G4_Si
run Si_a_nofluct "/process/eLoss/fluct false" "$A147" "$TSA" G4_Si
run Si_a_fine "/process/eLoss/StepFunction 0.01 0.05 um
/process/eLoss/StepFunctionIons 0.01 0.05 um
/process/eLoss/StepFunctionLightIons 0.01 0.05 um" "$A147" "$TSA" G4_Si
run Si_l_default "" "$L084" "$TSL" G4_Si
run Si_l_nofluct "/process/eLoss/fluct false" "$L084" "$TSL" G4_Si
run Si_l_fine "/process/eLoss/StepFunction 0.01 0.05 um
/process/eLoss/StepFunctionIons 0.01 0.05 um
/process/eLoss/StepFunctionLightIons 0.01 0.05 um" "$L084" "$TSL" G4_Si
echo ALLDONE >> $LOG
