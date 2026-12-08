#!/bin/bash
source ~/miniforge3/etc/profile.d/conda.sh; conda activate hexanalysis
export MPLBACKEND=Agg
cd ~/HexaborideStudy/analysis
for s in plot_capture plot_direct_residual plot_escape plot_pin_efficiency plot_products_to_readout plot_secondary_yield plot_capture_barplot plot_readout_barplot plot_pin_barplot plot_pin_efficiency_combined plot_products_to_readout_merged plot_pin_escape plot_gamma_branch; do
  python $s.py > /tmp/$s.log 2>&1; echo "$s rc=$?" >> ~/.claude-science-scratch/plots_done.log
done
echo ALLDONE >> ~/.claude-science-scratch/plots_done.log
