#!/bin/bash
# Replace natural-boron CSVs of the ORIGINAL repo with the patched sweep, merge threads, rebuild.
set -u
O=$HOME/HexaborideStudy/NeutronCapture
S=$HOME/HexaborideStudy_gammafix/NeutronCapture/build/sweep
BK=$HOME/HexaborideStudy_backup_pre_parche_2026-12-01
LOG=$BK/apply.log
mkdir -p $BK/ntuple $BK/build_threads
echo "START $(date +%T)" > $LOG
prefixes=$(ls $S | grep '_nt_NeutronCapture_t0\.csv$' | sed 's/_nt_NeutronCapture_t0\.csv$//' | sort -u)
n=0; moved_m=0; moved_t=0
for p in $prefixes; do
  # 1) move OLD merged file and OLD thread files to backup (nothing is deleted)
  if [ -f $O/output/ntuple/$p.csv ]; then mv -n $O/output/ntuple/$p.csv $BK/ntuple/ && moved_m=$((moved_m+1)); fi
  for f in $O/build/${p}_nt_NeutronCapture_t*.csv; do [ -f "$f" ] && mv -n "$f" $BK/build_threads/ && moved_t=$((moved_t+1)); done
  # 2) copy NEW thread files into the original build dir
  cp $S/${p}_nt_NeutronCapture_t*.csv $O/build/
  # 3) merge exactly as analysis/merge_all.sh does
  tf=$(ls $O/build/${p}_nt_NeutronCapture_t*.csv)
  first=$(echo "$tf" | head -1)
  merged=$O/output/ntuple/$p.csv
  grep '^#' "$first" > "$merged"
  for f in $tf; do grep -v '^#' "$f" >> "$merged"; done
  n=$((n+1))
  [ $((n % 50)) -eq 0 ] && echo "merged $n $(date +%T)" >> $LOG
done
echo "MERGED $n prefixes; old merged moved=$moved_m old thread files moved=$moved_t $(date +%T)" >> $LOG
source ~/miniforge3/etc/profile.d/conda.sh; conda activate geant4
cd $O/build && make -j4 > $BK/make.log 2>&1
echo "MAKE rc=$? $(date +%T)" >> $LOG
echo ALLDONE >> $LOG
