#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate hexanalysis
A=$HOME/HexaborideStudy/analysis; S=$HOME/.claude-science-scratch; L=$S/summaries_v3.log
echo START $(date +%T) > $L
cd $A
python make_summary.py $HOME/HexaborideStudy/NeutronCapture/output/ntuple $A/summary_all.csv >> $L 2>&1
echo "nat done $(date +%T)" >> $L
python make_summary.py $HOME/HexaborideStudy/NeutronCapture/output/ntuple $S/summary_all_with_B10.csv --all >> $L 2>&1
echo "all done $(date +%T)" >> $L
python $S/raw_stats_v2.py >> $L 2>&1
echo ALLDONE $(date +%T) >> $L
