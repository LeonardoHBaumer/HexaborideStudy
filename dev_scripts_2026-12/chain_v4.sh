#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate hexanalysis
A=$HOME/HexaborideStudy/analysis; S=$HOME/.claude-science-scratch; L=$S/chain_v4.log
echo START $(date +%T) > $L
cd $A
python make_summary.py $HOME/HexaborideStudy/NeutronCapture/output/ntuple $A/summary_all.csv >> $L 2>&1
echo "summary done $(date +%T)" >> $L
python $S/raw_stats_v4.py >> $L 2>&1
echo "raw stats done $(date +%T)" >> $L
python $S/pin_threshold_sweep_v4.py >> $L 2>&1
echo ALLDONE $(date +%T) >> $L
