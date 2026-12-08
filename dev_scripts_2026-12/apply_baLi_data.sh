#!/bin/bash
# Replace the natural BaB6_Li1/Li25 CSVs of the ORIGINAL repo with the corrected-density sweep. Nothing is deleted: old files go to the backup dir.
O=$HOME/HexaborideStudy/NeutronCapture
S=$O/build/sweep_baLi
BK=$HOME/HexaborideStudy_backup_pre_parche_2026-12-01
LOG=$BK/apply_baLi.log
mkdir -p $BK/ntuple_BaLi $BK/build_threads_BaLi
echo "START $(date +%T)" > $LOG
prefixes=$(ls $S | grep '_nt_NeutronCapture_t0\.csv$' | sed 's/_nt_NeutronCapture_t0\.csv$//' | sort -u)
n=0; moved_m=0; moved_t=0
for p in $prefixes; do
  if [ -f $O/output/ntuple/$p.csv ]; then mv -n $O/output/ntuple/$p.csv $BK/ntuple_BaLi/ && moved_m=$((moved_m+1)); fi
  for f in $O/build/${p}_nt_NeutronCapture_t*.csv; do [ -f "$f" ] && mv -n "$f" $BK/build_threads_BaLi/ && moved_t=$((moved_t+1)); done
  cp $S/${p}_nt_NeutronCapture_t*.csv $O/build/
  tf=$(ls $O/build/${p}_nt_NeutronCapture_t*.csv)
  first=$(echo "$tf" | head -1)
  merged=$O/output/ntuple/$p.csv
  grep '^#' "$first" > "$merged"
  for f in $tf; do grep -v '^#' "$f" >> "$merged"; done
  n=$((n+1))
done
echo "MERGED $n prefixes; old merged moved=$moved_m old thread files moved=$moved_t $(date +%T)" >> $LOG
echo ALLDONE >> $LOG
