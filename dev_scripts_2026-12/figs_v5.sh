#!/bin/bash
cd ~/HexaborideStudy/analysis
source ~/miniforge3/etc/profile.d/conda.sh && conda activate hexanalysis
date +%H:%M:%S > /tmp/figs5.log
for f in plot_*.py; do echo "== $f" >> /tmp/figs5.log; python $f >> /tmp/figs5.log 2>&1; done
echo ALLDONE >> /tmp/figs5.log; date +%H:%M:%S >> /tmp/figs5.log
