#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
PYTHON_BIN="${TOKENLAB_PYTHON:-python3}"
RUN_ID="${1:-$(date +%Y%m%d-%H%M%S)}"
mkdir -p results/springboot_preflight
"$PYTHON_BIN" scripts/experiments/springboot_preflight.py > results/springboot_preflight/validated.log
caffeinate -i "$PYTHON_BIN" -u scripts/experiments/springboot_frozen.py --estimate-only
caffeinate -i "$PYTHON_BIN" -u scripts/experiments/springboot_frozen.py --references-only --resume "$RUN_ID"
"$PYTHON_BIN" scripts/experiments/springboot_reference_audit.py "$RUN_ID"
caffeinate -i "$PYTHON_BIN" -u scripts/experiments/springboot_frozen.py --resume "$RUN_ID"
