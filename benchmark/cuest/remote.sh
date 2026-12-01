#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
python_bin=${CUEST_PYTHON:-python}
export CUDA_PATH=${CUDA_PATH:-/usr/local/cuda-12.8}
wheel_libs=$("$python_bin" -c 'import site,glob; print(":".join(p for s in site.getsitepackages() for pattern in (s+"/nvidia/*/lib",s+"/cutensor/lib") for p in glob.glob(pattern)))')
export LD_LIBRARY_PATH="$wheel_libs:$CUDA_PATH/lib64:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
exec "$python_bin" "$@"
