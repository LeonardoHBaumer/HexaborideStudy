#!/bin/bash
# Merge per-thread CSV files from NeutronCapture runs.
# Groups files by material/geometry/thickness, merges the thread files
# of each group into a single CSV, and moves the result to output/ntuple/.
#
# Usage: bash merge_all.sh

SCRIPT_DIR=$(dirname "$(readlink -f "$0")")
BUILD_DIR="$SCRIPT_DIR/../NeutronCapture/build"
OUT_DIR="$SCRIPT_DIR/../NeutronCapture/output/ntuple"

mkdir -p "$OUT_DIR"

cd "$BUILD_DIR" || { echo "Error: build dir not found"; exit 1; }

# Find unique run prefixes, e.g. NeutronCapture_CaB6_FilmSlab_10p0um
prefixes=$(ls NeutronCapture_*_nt_NeutronCapture_t*.csv 2>/dev/null \
           | sed 's/_nt_NeutronCapture_t[0-9]*\.csv$//' \
           | sort -u)

if [ -z "$prefixes" ]; then
  echo "Error: no CSV files found in $BUILD_DIR"
  echo "Run the simulation first."
  exit 1
fi

count=0
for prefix in $prefixes; do
  threadfiles=$(ls ${prefix}_nt_NeutronCapture_t*.csv 2>/dev/null)
  [ -z "$threadfiles" ] && continue

  merged="$OUT_DIR/${prefix}.csv"
  first=$(echo "$threadfiles" | head -1)

  # Header: all lines starting with '#'
  grep '^#' "$first" > "$merged"

  # Data: all non-'#' lines from every thread file
  for f in $threadfiles; do
    grep -v '^#' "$f" >> "$merged"
  done

  nrows=$(grep -vc '^#' "$merged")
  echo "  ${prefix}: $nrows events"
  count=$((count + 1))
done

echo ""
echo "Merged $count runs into $OUT_DIR"
