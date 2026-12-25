# Distributed multi-k RI-RS and momentum-transfer groups

On eight V100s, a 135-atom BaTiO₃ (BTO) HSE06 calculation on a 2×2×2 mesh converged with forces and stress in **6 h 29 min 55 s**. A separate 3×3×3 calculation completed five outer exchange updates before cancellation. Later tests measured how assigning momentum transfers (q) to independent GPU groups changes run time.

## Supercell feasibility

[Supercell results](supercells.csv) cover development builds of the distributed Bloch implementation on [Open-SAI](https://www.open-sai.com/?lang=en-US). Each used one MPI rank per 16 GiB V100, four OpenMP threads per rank and a full Γ-centered mesh. The build labels identify the archived executables. They predate the deterministic `a218f32` regression set and the grouping experiments below.

| BTO-135 | 2×2×2 (`scale2`) | 3×3×3 (`fused`) |
|---|---:|---:|
| Completed EXX rounds | 10 | 5 |
| Median EXX after round 1 (s) | 1,876.54 | 6,059.50 |
| Sampled job memory (GiB) | 39.99 | 54.10 |
| Range of individual GPU peaks (MiB) | 5,572–5,748 | 6,568–6,930 |
| Force / stress components | 405 / 9 | unavailable |
| Final total energy (eV) | −96,725.05507531 | unavailable |

Both used `RIRS_ALPHA=6` and `60x974:0:1e-12:pruned:m4:ssf` quadrature. The converged time is the ABACUS clock (23,395 s). MPI took 23,398.73 s and the allocation lasted 23,404 s. On the denser mesh, time reversal leaves one real transfer and 13 complex pairs. The signed change E₅ − E₄ was −3.9704e−6 eV. The median uses rounds 2–5. Round 6 stopped after 12 of 14 representatives. This run provides no converged time, force or stress.

Native LibRI exhausted host memory on the corresponding inputs. Elapsed times to termination were 85 s for BTO-40 at 2×2×2 (4 GPUs, 60 GiB host limit), and 117 and 109 s for BTO-135 at 2×2×2 and 3×3×3 (8 GPUs, 120 GiB). These runs yielded no speedup comparison.

## Grouping and sample reuse

Groups process disjoint q representatives. A single-GPU group fits with cuSOLVER. Wider groups distribute the fit with cuSOLVERMp and cuBLASMp. Up to four q representatives in a group can share orbital samples and density contractions, then accumulate their adjoints together. Each transfer retains its own phases and fit.

[Wall times, exchange, derivatives and memory](q_groups.csv) compare the all-rank baseline `a218f32` with one-q-at-a-time groups and with reuse enabled. Times cover MPI launch through exit including forces and stress. Speedup divides the first time by the last. Group sizes are written as groups × GPUs per group.

| BTO | Mesh | Groups | All ranks (s) | Grouped (s) | Reuse enabled (s) | Speedup |
|---|---|---:|---:|---:|---:|---:|
| 5 | 3×3×3 | 4×1 | 958.90 | 655.98 | 585.67 | 1.64× |
| 5 | 3×3×3 | 8×1 | 802.02 | 473.69 | 453.76 | 1.77× |
| 40 | 2×2×2 | 4×1 | 8,167.75 | 4,180.21 | 3,221.49 | 2.54× |
| 40 | 2×2×2 | 8×1 | 7,195.58 | 2,257.79 | 2,310.85 | 3.11× |
| 135, one EXX update | 2×2×2 | 2×4 | 8,474.69 | 6,508.13 | 3,564.92 | 2.38× |

- **BTO-5 and BTO-40** converged in 9 and 11 exchange updates. With the split kernel, `383127a` grouped transfers and `b4b1208` enabled reuse. BTO-40 on four GPUs saved 80,928 repeated grid-block evaluations. Eight GPUs left one q per group and zero shared blocks. Grouping alone was slightly faster there (3.19×).
- **BTO-135** used the unsplit kernel, one electronic exchange update and full derivatives. `b4b1208` processed translated sites per q. `57b8330` shared translated samples. At 2×4 this reduced wall time by a further 1.83×. The six full-SCF trials with the split kernel reached the four-hour limit. The 2.38× ratio applies only to the one-update comparison.

These HSE06 pairs used 100 Ry, LCAO, 25% exchange, ω = 0.11 bohr⁻¹, symmetry off, cuSOLVERMp diagonalization, `scf_thr=1e-8`, `RIRS_ALPHA=6`, and `RIRS_QUAD="60x974:0:1e-12:becke2:equal:tail=3.8"`. On the current integrated draft ([PR #8650](https://github.com/deepmodeling/abacus-develop/pull/8650), `experiment/outer-ri-inner-rirs-20261222 @ 4bb49d14`), enter this path with `ABACUS_POLARON=bilateral`, `RIRS_RAW=II`, `RIRS_ADAPT=1`, `RIRS_LIB=/path/to/build/fine.so`, `RIRS_GAMMA=0.45`, and `RIRS_Q_GROUP_SIZE=auto|all|<divisor>` (cross-q sample reuse is enabled by default; set `RIRS_Q_REUSE=0` to disable), and verify `RIRS_BLOCH`, `RIRS_Q`, and `RIRS_BATCH` in stdout. Per-GPU peaks were sampled every 500 ms. Each table entry is a single run.

## Numerical limits

[Independent SCF comparisons](independent_scf.csv) use the deterministic `a218f32` implementation against `a4b0302` with four ranks, one thread per rank and `scf_thr=1e-10`. Across Si₈ and BTO-5, HSE06 and PBE0, and three meshes, energy and force passed **12/12** at 1e−8 eV and 1e−8 eV/Å. Stress passed **9/12** at 1e−8 kbar. Si₈/HSE06 at 3×3×3 and both BTO-5 cases at 2×1×1 exceeded this limit, up to 5.094e−8 kbar.

[Paired differences](paired_accuracy.csv) separately compare each grouping variant with `a218f32` at the same settings. The four additional two-GPU 2×2×2 pairs used `scf_thr=1e-10`, `kpar=2` and cuSOLVER diagonalization. BTO-5 stress differences reached 2.096e−8 kbar for HSE06 and 3.764e−8 kbar for PBE0. Five-point total-energy derivatives also retained residuals above 1e−8. Agreement between implementations alone does not establish derivative accuracy.
## Raw inputs and outputs

Sanitized ABACUS input decks (`INPUT`, `KPT`, `STRU`) and full `running_scf.log` outputs for the headline multi-k supercell and `q`-group runs (excluding large binary restarts/wavefunctions):

| Case | Raw directory |
|---|---|
| BTO-135 HSE06 2×2×2 (8×V100, converged with forces & stress) | [runs/bto135-hse06-2x2x2](runs/bto135-hse06-2x2x2) |
| BTO-135 HSE06 3×3×3 (8×V100, 5-round checkpoint) | [runs/bto135-hse06-3x3x3](runs/bto135-hse06-3x3x3) |
| BTO-5 HSE06 3×3×3 (`q`-group reuse, 8×V100) | [runs/bto5-hse06-3x3x3-qgroup-8gpu](runs/bto5-hse06-3x3x3-qgroup-8gpu) |
| BTO-40 HSE06 2×2×2 (`q`-group reuse, 4×V100) | [runs/bto40-hse06-2x2x2-qgroup-4gpu](runs/bto40-hse06-2x2x2-qgroup-4gpu) |
| BTO-40 HSE06 2×2×2 (`q`-group reuse, 8×V100) | [runs/bto40-hse06-2x2x2-qgroup-8gpu](runs/bto40-hse06-2x2x2-qgroup-8gpu) |
| BTO-135 HSE06 2×2×2 (`q`-group 2×4, 1 EXX update + derivatives) | [runs/bto135-hse06-2x2x2-qgroup-2x4](runs/bto135-hse06-2x2x2-qgroup-2x4) |
