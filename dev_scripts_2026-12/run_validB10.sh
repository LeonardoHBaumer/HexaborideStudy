#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
B=$HOME/HexaborideStudy/NeutronCapture
LOG=$B/build/validB10.log; echo "START $(date +%T)" > $LOG
python3 ~/.claude-science-scratch/patch_b10elem.py >> $LOG 2>&1 || { echo PATCHFAIL >> $LOG; exit 1; }
cd $B/build && make -j4 >> $LOG.make 2>&1 || { echo BUILDFAIL >> $LOG; exit 1; }
echo "BUILT $(date +%T)" >> $LOG
bash $B/macros/generate_validation_B10elem.sh >> $LOG
R=$B/build/sweep_validB10; mkdir -p $R; cd $R
$B/build/NeutronCapture $B/macros/B10_elem_FilmOnSi.mac > run.out 2>&1
echo "RUNDONE rc=$? $(date +%T)" >> $LOG
