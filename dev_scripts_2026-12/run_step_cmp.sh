#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy/NeutronCapture
R=$B/build/step_cmp; mkdir -p $R; cd $R
LOG=$R/cmp.log; echo "START $(date +%T)" > $LOG
FINE="/process/eLoss/StepFunction 0.01 0.05 um
/process/eLoss/StepFunctionIons 0.01 0.05 um
/process/eLoss/StepFunctionLightIons 0.01 0.05 um"
for SET in default fine; do
 if [ $SET = fine ]; then PRE="$FINE"; else PRE=""; fi
 for MAT in CaB6 SrB6 BaB6; do
  for GEOM in FilmOnSi PracticalPIN FilmSlab; do
   if [ $GEOM = FilmOnSi ]; then TS="1 3 6 20"; N=1000000; elif [ $GEOM = FilmSlab ]; then TS="1 3 6 20"; N=1000000; else TS="3 6"; N=2000000; fi
   D=$R/${SET}_${MAT}_${GEOM}; mkdir -p $D; cd $D
   { printf '%s\n/run/initialize\n/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry %s\n' "$PRE" $MAT $GEOM
     for T in $TS; do printf '/detector/setThickness %s um\n/run/beamOn %s\n' $T $N; done; } > run.mac
   echo "BEGIN $SET $MAT $GEOM $(date +%T)" >> $LOG
   $B/build/NeutronCapture run.mac > run.out 2>&1; echo "END rc=$? $(date +%T)" >> $LOG
  done
 done
done
echo ALLDONE >> $LOG
