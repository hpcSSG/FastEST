# cuEST application and operator benchmarks

Two layers based on [GPU4PySCF's official cuEST example](https://github.com/pyscf/gpu4pyscf/blob/master/examples/46-cuest.py):

- Application layer: HF/PBE0 energy, analytic gradient, PCM, ECP and geometry optimization.
- Operator layer: identical saved density/MO inputs, named outputs and interchangeable
  native GPU4PySCF/cuEST adapters (`prepare`, `run`, `synchronize`, `close`).

## Layout

```text
configs/workloads/      # 12 independent molecule/method/basis configurations
configs/suites/         # smoke and extended workload selections
configs/measurement/   # warmup, repeats, tolerances and timeout
cuestbench/            # backend adapters, workload construction, trace and schema
data/                  # upstream molecular geometries and provenance
run.py                 # individual application/replay command
run_suite.py           # configuration-driven worker orchestration
summarize.py           # timing/error report and operator inventory
verify_results.py      # machine-readable acceptance
reports/               # compact historical reference results, including failures
```

## Environment

Linux, NVIDIA GPU compatible with cuEST, Python 3.12 and CUDA 12 toolkit libraries:

```bash
conda create -n cuest python=3.12 pip -y
conda activate cuest
cd benchmark/cuest
pip install -r environment.lock.txt
python -m unittest discover
```

`remote.sh` discovers installed wheel libraries and adds `$CUDA_PATH/lib64`;
set `CUDA_PATH` if your toolkit is not `/usr/local/cuda-12.8`.
It uses the active Python, or the explicit `CUEST_PYTHON` interpreter.

## Run configurations

```bash
# Inspect without loading GPU libraries
python run_suite.py --config configs/suites/extended.json --list

# One workload, both backends, application capture and operator replay
bash remote.sh run_suite.py --config configs/workloads/tamoxifen-pbe0-svp.json \
  --gpu 0 --out results/tamoxifen

# Full 12-configuration reference matrix: 80 operator comparisons
bash remote.sh run_suite.py --config configs/suites/extended.json \
  --gpu 0 --out results/extended
bash remote.sh summarize.py results/extended
bash remote.sh metadata.py results/extended
bash remote.sh verify_results.py results/extended
```

Choose an empty output directory. Edit one workload JSON to change molecule,
method, basis, PCM, gradient or selected operators. Edit the measurement JSON
to control repeats, warmup, operator tolerances and timeout; suites reference it.
The resolved configuration is copied into each new result directory.

## Artifacts and boundaries

`inputs.npz` saves density and converged MO state. `spec.json` saves molecular
configuration and dimensions. `trace.json` records actual wrapper tensor shapes,
dtype, strides and residency. `api_calls.json` records real low-level API calls,
with call IDs linking wrapper tensors; pointer dimensions remain unresolved.
`operator_inventory.json` deduplicates compute wrapper/input signatures.
Static API candidate names are not execution evidence; use actual API records.

Timing runs are untraced, synchronized before/after calls, with setup/first-call
cost separate from three warmups and ten raw samples. Timings include Python,
allocation, transfer and official adapter overhead. Native one-electron routines
may execute on CPU; normalized CuPy outputs do not imply GPU computation.
CuPy pool current bytes are not peak device/process memory.

Replay preserves MO tags. XC compares common energy/potential outputs: the
official cuEST adapter returns NaN for integrated electron count. Grid scheme
and quadrature options are matched, but opaque grid coordinates are not directly
verified for equality. Effective screening controls differ between backends and
are recorded rather than asserted identical. This is not a standalone C-API driver.

Application acceptance is absolute energy error <=1e-7 Eh and max gradient error
<=1e-6 Eh/Bohr. Operator defaults are atol=1e-7, rtol=1e-6. Suite process success
and final numerical acceptance are separate. The reference run retains one
HI/TZVP ECP energy discrepancy; see [reference report](reports/h100-2026-12-01/README.md).

Coverage: closed-shell molecular HF/PBE0, PCM/ECP and total analytic gradient.
Individual gradient suboperators are traced but not independently replayed.
MP2, Hessian, CPHF and UHF are outside this version. Small cases include dispatch
overhead and are not evidence of large-system speedup. Inputs do not claim a
statistically representative user workload distribution.
