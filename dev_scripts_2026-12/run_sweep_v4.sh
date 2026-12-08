#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy/NeutronCapture
R=$B/build/sweep_v4; mkdir -p $R; cd $R
LOG=$R/sweep.log; echo "START $(date +%T)" > $LOG
MATS="CaB6 SrB6 BaB6 CaB6_Li1 CaB6_Li25 SrB6_Li1 SrB6_Li25 BaB6_Li1 BaB6_Li25 CaB6_B10 SrB6_B10 BaB6_B10 CaB6_B10_Li1 CaB6_B10_Li25 SrB6_B10_Li1 SrB6_B10_Li25 BaB6_B10_Li1 BaB6_B10_Li25"
for MAT in $MATS; do
  for GEOM in FilmSlab FilmOnSi PracticalPIN; do
    echo "BEGIN ${MAT}_${GEOM} $(date +%T)" >> $LOG
    $B/build/NeutronCapture $B/macros/${MAT}_${GEOM}.mac > ${MAT}_${GEOM}.out 2>&1
    echo "END ${MAT}_${GEOM} rc=$? $(date +%T)" >> $LOG
  done
done
echo ALLDONE $(date +%T) >> $LOG
