#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
case "${1:-check}" in
check) python verify_results.py ;;
benchmarks)
 cd benchmarks
 python run.py "${WORKERS:-2}"
 python metrics.py
 python stats.py
 python verify.py ;;
models)
 cd models
 mkdir -p results
 if [[ ${FETCH:-0} == 1 ]]; then bash download.sh; fi
 sha256sum -c ../sources.sha256
 python prepare.py
 python features.py
 python physiology.py
 python search.py "${WORKERS:-2}"
 python experiment.py base "${WORKERS:-2}"
 python transfer.py "${WORKERS:-2}"
 python hybrid.py
 python evaluate.py
 python branches.py
 python wave.py
 python wave_transfer.py
 python verify.py ;;
validation)
 cd validation
 mkdir -p results weights raw frozen
 if [[ ${FETCH:-0} == 1 ]]; then bash fetch.sh; fi
 if [[ ! -e data ]]; then ln -s ../models/data data; fi
 python link_results.py
 python train.py
 python validate.py
 python local.py
 python profile_cpu.py
 python analysis.py ;;
*) echo "Expected check, benchmarks, models or validation" >&2; exit 2 ;;
esac
