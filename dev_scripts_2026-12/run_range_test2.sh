#!/bin/bash
# Ion transport test: normally incident alpha / Li-7 into a hexaboride film on ideal Si (FilmOnSi), vacuum, same physics list as the capture sweeps.
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy/NeutronCapture
R=$B/build/range_test2; mkdir -p $R; cd $R
LOG=$R/range.log; echo "START $(date +%T)" > $LOG
N=20000
for MAT in CaB6 SrB6 BaB6; do
 for SP in alpha Li7; do
  if [ $SP = alpha ]; then GUN="/gun/particle alpha
/gun/energy 1.4721 MeV"; TS="0.25 0.5 0.75 1 1.5 2 2.5 3 3.25 3.5 3.75 4 4.25 4.5 5";
  else GUN="/gun/particle ion
/gun/ion 3 7 3 0
/gun/energy 0.8398 MeV"; TS="0.2 0.4 0.6 0.8 1 1.2 1.4 1.6 1.8 2 2.2 2.4 2.7 3";
  fi
  mkdir -p $R/$SP; cd $R/$SP
  F=${MAT}_${SP}.mac
  { printf '/run/initialize\n/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry FilmOnSi\n%s\n' $MAT "$GUN"
    for T in $TS; do printf '/detector/setThickness %s um\n/run/beamOn %s\n' $T $N; done; } > $F
  echo "BEGIN $MAT $SP $(date +%T)" >> $LOG
  $B/build/NeutronCapture $F > ${MAT}_${SP}.out 2>&1; echo "END rc=$? $(date +%T)" >> $LOG
 done
done
echo ALLDONE >> $LOG
