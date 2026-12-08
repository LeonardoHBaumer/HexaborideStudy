#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy/NeutronCapture
R=$B/build/sweep_baLi; mkdir -p $R; cd $R
LOG=$R/sweep.log; echo "START $(date +%T)" > $LOG
for MAT in BaB6_Li1 BaB6_Li25; do
  for GEOM in FilmSlab FilmOnSi PracticalPIN; do
    echo "BEGIN ${MAT}_${GEOM} $(date +%T)" >> $LOG
    $B/build/NeutronCapture $B/macros/${MAT}_${GEOM}.mac > ${MAT}_${GEOM}.out 2>&1
    echo "END ${MAT}_${GEOM} rc=$? $(date +%T)" >> $LOG
  done
done
echo ALLDONE $(date +%T) >> $LOG
