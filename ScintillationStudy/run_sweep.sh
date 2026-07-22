#!/bin/bash
# run_sweep.sh
#
# Runs every macro in macros/ against the ScintillationStudy executable.
# Output is discarded per run (same convention as NeutronCapture) --
# results land in run_summary.csv and spectra.csv, appended one row per
# run, in the directory this script is launched from.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXE="$SCRIPT_DIR/build/ScintillationStudy"

if [ ! -x "$EXE" ]; then
  echo "Executable not found at $EXE -- build it first." >&2
  exit 1
fi

COUNT=0
TOTAL=$(ls "$SCRIPT_DIR"/macros/*.mac | wc -l)

for MACRO in "$SCRIPT_DIR"/macros/*.mac; do
  COUNT=$((COUNT + 1))
  NAME=$(basename "$MACRO")
  echo "[$COUNT/$TOTAL] Running $NAME..."
  "$EXE" "$MACRO" > /dev/null 2>&1
done

echo "Sweep complete. $COUNT macros run."
