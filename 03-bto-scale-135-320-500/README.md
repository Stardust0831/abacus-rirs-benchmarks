# Distributed RI-RS scaling

See [RESULTS.md](RESULTS.md) for measured values and [cuSOLVERMp.csv](cuSOLVERMp.csv) for the unified table. The [135](BTO135/), [320](BTO320/) and [500](BTO500/) atom directories each include a matching ideal and distorted pair. The ideal SCF generates interpolation offsets. The distorted SCF starts independently and evaluates forces. All are nonmagnetic Γ-point HSE runs at 100 Ry, `scf_thr 1e-8`, auxiliary extent 4.2 and 60×974 cosine quadrature.

## Prerequisites

These measurements require the experimental distributed solver branch based on `e7f1d3f`. The cuSOLVERMp implementation at `2d6d723` (build 3870921) and the ScaLAPACK comparison at `d4320c0` (build 3868646) are separate development snapshots. They are not distributed here. The [public draft](https://github.com/deepmodeling/abacus-develop/pull/8650) contains the smaller Γ prototype. It lacks the distributed RI-RS solve, instrumentation and large-cell support needed for these results.

For the distributed build, use the [common CUDA and LibRI setup](../README.md#software), cuSOLVERMp, cuBLASMp, NCCL, `-DENABLE_CUSOLVERMP=ON -DENABLE_CUBLASMP=ON -DENABLE_LIBXC_CUDA=OFF` and targets `abacus_std_gpu` and `rirs_quadrature`. The ELPA test also used `-DENABLE_ELPA=ON` with ELPA 2026.02.001 and NVIDIA acceleration. Use absolute paths for `ABACUS` and `RIRS_LIB`, with both artifacts from the same build. Allocate four V100s and 60 GiB host memory for 135, or eight V100s and 120 GiB for 320 and 500. Use one rank per GPU on one node.

> **Historical archive note**: This early scaling study predates the integrated range-split and linear-scaling draft ([PR #8650](https://github.com/deepmodeling/abacus-develop/pull/8650)). The legacy early-prototype helper scripts (`scripts/paired.py`, `scripts/monitor.py`, `scripts/ks_results.py`, `scripts/scale_results.py`) and deprecated flags (`RIRS_DISTRIBUTED`, `RIRS_SHARED_FIT`, `RIRS_GRID_SOCKET`) have been removed to prevent accidental misconfiguration. For current 135–720 atom Γ-point RI-RS benchmarks, see [10 · Force and stress scaling](../10-force-stress-scaling/README.md), [11 · GPU forces and stress](../11-force-stress-gpu/README.md), [13 · Linear-scaling O(N) RI-RS](../13-linear-scaling-on/README.md), and the [root mode-switch table](../README.md#code-version-mode-switches-and-log-verification-4bb49d14).

## Cold starts (current integrated draft)

To run the distorted BTO-135 / 320 / 500 decks directly on the current integrated draft (`4bb49d14`), stage the chosen directory with [pseudopotentials_orbitals/prepare.py](../pseudopotentials_orbitals/README.md), set the current switches from the [root guide](../README.md#code-version-mode-switches-and-log-verification-4bb49d14) (or [13-linear-scaling-on/inputs/env.sh](../13-linear-scaling-on/inputs/env.sh) for opt-in O(N) mode), and launch `mpirun -np <ranks> "$ABACUS"` directly in the staged directory (one rank per V100).

The archived JSON and CSV summaries in this directory (`RESULTS.md`, `cuSOLVERMp.csv`, `BTO*/`) preserve the original pre-integration solver-scaling measurements (`2d6d723` / `d4320c0`) for historical reference without requiring a new calculation.
