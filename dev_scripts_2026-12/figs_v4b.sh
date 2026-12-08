#!/bin/bash
cd ~/HexaborideStudy/analysis
source ~/miniforge3/etc/profile.d/conda.sh && conda activate hexanalysis
date +%H:%M:%S > /tmp/figs.log
python make_summary.py >> /tmp/figs.log 2>&1
for f in plot_*.py; do echo "== $f" >> /tmp/figs.log; python $f >> /tmp/figs.log 2>&1; done
echo ALLDONE >> /tmp/figs.log; date +%H:%M:%S >> /tmp/figs.log
