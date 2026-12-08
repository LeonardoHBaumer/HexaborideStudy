#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy_iontest/NeutronCapture
R=$B/build/rt_conv; mkdir -p $R; cd $R
LOG=$R/conv.log; echo "START $(date +%T)" > $LOG
N=20000
run() { TAG=$1; PRE=$2; GUN=$3; TS=$4; MAT=$5
  mkdir -p $R/$TAG; cd $R/$TAG
  { printf '%s\n/run/initialize\n/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry FilmOnSi\n%s\n' "$PRE" $MAT "$GUN"
    for T in $TS; do printf '/detector/setThickness %s um\n/run/beamOn %s\n' $T $N; done; } > run.mac
  echo "BEGIN $TAG $(date +%T)" >> $LOG; $B/build/NeutronCapture run.mac > run.out 2>&1; echo "END rc=$? $(date +%T)" >> $LOG; }
A147="/gun/particle alpha
/gun/energy 1.4721 MeV"
L084="/gun/particle ion
/gun/ion 3 7 3 0
/gun/energy 0.8398 MeV"
mk() { echo "/process/eLoss/StepFunction $1 $2 um
/process/eLoss/StepFunctionIons $1 $2 um
/process/eLoss/StepFunctionLightIons $1 $2 um"; }
TSA="4.5 4.75 5 5.1 5.2 5.3 5.4 5.5 5.6 5.75 6"
TSL="1.75 2 2.1 2.2 2.3 2.4 2.5 2.6 2.75 3"
for CFG in "0.05 0.2" "0.01 0.05" "0.005 0.01" "0.002 0.005"; do
  set -- $CFG; TAG=$(echo "s$1_m$2" | tr . p); PRE=$(mk $1 $2)
  run Si_a_$TAG "$PRE" "$A147" "$TSA" G4_Si
  run Si_l_$TAG "$PRE" "$L084" "$TSL" G4_Si
done
echo ALLDONE >> $LOG
