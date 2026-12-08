#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
R=~/HexaborideStudy_diag/NeutronCapture/build/run/adjtest; mkdir -p $R/ref $R/noadj; cd $R; rm -f run.log
BIN=~/HexaborideStudy_diag/NeutronCapture/build/NeutronCapture
mk() { # mode geom mat thickness events
  MODE=$1; GEOM=$2; MAT=$3; T=$4; N=$5
  F=$R/$MODE/m_${MAT}_${GEOM}_${T}.mac
  { printf '/run/initialize\n'
    [ $MODE = noadj ] && printf '/process/had/particle_hp/do_not_adjust_final_state true\n'
    printf '/run/verbose 0\n/event/verbose 0\n/tracking/verbose 0\n/detector/setMaterial %s\n/detector/setGeometry %s\n/detector/setThickness %s um\n/run/beamOn %s\n' $MAT $GEOM $T $N; } > $F
  echo START $MODE $GEOM $MAT $T $(date +%T) >> $R/run.log
  (cd $R/$MODE && $BIN $F > ${F%.mac}.out 2>&1); echo END rc=$? $(date +%T) >> $R/run.log
}
for MODE in ref noadj; do
  for MAT in CaB6 SrB6 BaB6 CaB6_Li25; do mk $MODE PracticalPIN $MAT 3 2000000; done
  for MAT in CaB6 BaB6; do mk $MODE PracticalPIN $MAT 10 2000000; done
  for MAT in CaB6 CaB6_Li25; do mk $MODE FilmOnSi $MAT 3 1000000; done
  for MAT in CaB6_Li1 CaB6_Li25; do mk $MODE FilmSlab $MAT 30 400000; done
done
echo ALLDONE >> $R/run.log
