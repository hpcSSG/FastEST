# Benchmarks

[`cuest/`](cuest/) contains a two-layer electronic-structure benchmark:
application-derived workloads and same-input GPU4PySCF/cuEST operator replay.
Each workload has its own JSON configuration; suites select configurations and
a separate measurement profile controls warmup, repeats, tolerances and timeout.

See [cuEST instructions](cuest/README.md), [configurations](cuest/configs/), and
[the H100 reference report](cuest/reports/h100-2026-12-01/README.md).
