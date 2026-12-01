# cuEST benchmark deployment and results

Test date: 2026-12-01. NVIDIA H100 80GB HBM3, CUDA 12, shared host.

## Outcome

- 118 sequential tasks completed with exit code 0.
- 80/80 same-input operator replay comparisons passed atol=1e-7, rtol=1e-6.
- 11/12 application comparisons passed absolute energy tolerance 1e-7 Eh and
  gradient tolerance 1e-6 Eh/Bohr. Overall numerical acceptance is **false**.
- 9,273 actual low-level cuEST API invocations, 94 distinct API entry points
  (including setup/query/destruction), and 146 distinct compute-wrapper/input
  signatures captured. API names/counts are not counts of distinct GPU kernels.
- 9 unit tests passed locally and remotely; `pip check` reported no broken requirements.
- PBE0 water geometry optimization converged in the cuEST workflow.

## Application-derived loads

| Molecule | Atoms | AO dimensions | Auxiliary dimension | Variants |
|---|---:|---:|---:|---|
| Water | 3 | 24 / 43 | 113 | HF; PBE0+PCM; SVP/TZVP |
| Ethanol | 9 | 72 / 129 | 335 | HF; SVP/TZVP |
| Benzene | 12 | 114 / 222 | 558 | PBE0; SVP/TZVP |
| HI | 2 | 31 / 56 | 236 | HF+ECP; SVP/TZVP |
| Vitamin C | 20 | 208 | 1056 | PBE0; SVP |
| Tamoxifen | 57 | 537 | 2626 | PBE0; SVP |

For Tamoxifen, actual low-level J input/output are `[537,537]`; the occupied
orbital input used by cuEST K/XC is `[100,537]` for the converged state, and
`[169,537]` for the fractional-occupation initial guess, in adapter-specific ordering;
K/XC potential output is `[537,537]`, dtype float64. Tensor strides, residency,
parameters, output metadata, shared call IDs and live tensors are in the trace.
Do not transpose these dimensions by assuming PySCF MO ordering: use recorded
layout at each boundary.

## ECP discrepancy retained

HI/def2-TZVP application energy differs by 6.7139996e-7 Eh; its gradient passes.
The identical-density diagnostic `results/ecp_discrepancy.json` localizes this:

| Contribution | Max matrix error | Contraction with saved density |
|---|---:|---:|
| Kinetic | 3.04e-13 | -6.10e-14 |
| Nuclear attraction | 2.99e-13 | 2.92e-13 |
| ECP | 7.4331e-6 | 6.71395e-7 |
| J | 3.57e-12 | 1.24e-11 |
| K | 2.41e-13 | 1.32e-12 |

The common-input HF energy difference reconstructed from hcore/J/K is
6.71404e-7 Eh. This identifies the ECP integral path; it does not determine
whether the underlying cause is the adapter, library algorithm or defaults.
No upstream library was patched and no tolerance was relaxed. Hcore passes its
elementwise relative tolerance while the total energy fails its stricter
absolute tolerance; these are intentionally different checks.

## Artifacts and interpretation

- `results/REPORT.md`: every operator latency and application error.
- `results/verification.json`: machine-readable overall acceptance and failures.
- `results/operator_inventory.json`: deduplicated compute operators and tensor metadata.
- Per-case `trace.json` / `api_calls.json`: observed tensor records and actual API calls.
- Per-case `inputs.npz` / `spec.json`: saved density, MO state, molecule and dimensions.
- `results/effective_settings.json`: precision, screening and grid settings.
- `environment.lock.txt`, environment JSON and source manifest: reproducibility.

Timings include official adapter, Python, allocation and conversion costs;
native one-electron operations may execute on CPU. For example Tamoxifen J/K
median latency was 37.84 ms native versus 67.52 ms cuEST in this run; this is
not a kernel-only speedup claim. Samples vary on this shared node; inspect raw
samples before drawing performance conclusions. No concurrent diagnostic job
was run on GPU 7 during the formal verified suite.

The backend protocol exposes prepare/run/synchronize/close and named outputs.
Independent replay covers overlap, hcore, J, K, J/K, XC, PCM and total gradient.
It uses a representative converged density/MO state, not every intercepted
SCF intermediate. Individual gradient suboperators are traced but not separately
replayed; MP2, Hessian, CPHF, UHF and standalone direct C-API drivers are outside
this version. These molecular inputs are useful application examples, not a
statistically established distribution of everyday cuEST usage.
