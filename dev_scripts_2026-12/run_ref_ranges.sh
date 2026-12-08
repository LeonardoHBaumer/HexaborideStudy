#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy_iontest/NeutronCapture
R=$B/build/rt_ref; mkdir -p $R; cd $R
LOG=$R/ref.log; echo "START $(date +%T)" > $LOG
N=20000
run() { # mat tag gunlines thicknesses
  MAT=$1; TAG=$2; GUN=$3; TS=$4
  mkdir -p $R/${MAT}_${TAG}; cd $R/${MAT}_${TAG}
  { printf '/run/initialize\n/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry FilmOnSi\n%s\n' $MAT "$GUN"
    for T in $TS; do printf '/detector/setThickness %s um\n/run/beamOn %s\n' $T $N; done; } > run.mac
  echo "BEGIN $MAT $TAG $(date +%T)" >> $LOG
  $B/build/NeutronCapture run.mac > run.out 2>&1; echo "END rc=$? $(date +%T)" >> $LOG
}
A147="/gun/particle alpha
/gun/energy 1.4721 MeV"; A178="/gun/particle alpha
/gun/energy 1.7766 MeV"
L084="/gun/particle ion
/gun/ion 3 7 3 0
/gun/energy 0.8398 MeV"; L101="/gun/particle ion
/gun/ion 3 7 3 0
/gun/energy 1.015 MeV"
run G4_Si a147 "$A147" "4 4.25 4.5 4.75 5 5.25 5.5 5.75 6 6.5"
run G4_Si a178 "$A178" "5 5.25 5.5 5.75 6 6.25 6.5 6.75 7 7.5 8"
run G4_Si l084 "$L084" "1.5 1.75 2 2.25 2.5 2.75 3 3.5"
run G4_Si l101 "$L101" "1.75 2 2.25 2.5 2.75 3 3.25 3.5 4"
run G4_B  a147 "$A147" "2.5 2.75 3 3.25 3.5 3.75 4 4.25 4.5 5"
run G4_B  l084 "$L084" "0.75 1 1.25 1.5 1.75 2 2.25 2.5 3"
echo ALLDONE >> $LOG
