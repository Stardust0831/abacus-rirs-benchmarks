# Linear-scaling O(N) local-domain variational RI-RS

This study evaluates the opt-in O(N) block-sparse variational RI-RS path (`RIRS_LINEAR`) at the Γ point on distorted BaTiO₃ supercells from 135 to 720 atoms (plus a 1,000-atom single-node host-memory boundary check) on eight 16 GiB V100 GPUs (120 GiB host memory per allocation) using the [Open-SAI](https://www.open-sai.com/?lang=en-US) cluster.

All calculations use HSE06 (`exx_erfc_alpha = 0.25`, `exx_erfc_omega = 0.11` bohr⁻¹), 100 Ry, 10 bohr DZP LCAO orbitals, `symmetry = -1`, `scf_thr = 1e-8`, `ks_solver = cusolvermp`, `RIRS_ALPHA = 6`, `RIRS_GAMMA = 0.45`, and `RIRS_QUAD = 60x974:0:1e-12:pruned:becke2:equal:tail=3.8`. The default global dense path is unchanged when `RIRS_LINEAR` is unset.

## End-to-end scaling and accuracy (135–720 atoms)

[Scaling summary](scaling_summary.csv) compares the global dense Γ RI-RS baseline (`767e132`) with the opt-in linear-scaling path (`RIRS_LINEAR=atom:rq=18:ro=18:it=128:tol=1e-5:ftol=1e-6:tail=3.8`). Steady-state exchange times report the median of warm-started outer loops after initial PCG convergence (0 PCG iterations on converged SCF steps for 135–500 atoms; loops 3–4 for 720 atoms).

| System | Mode | Prepare (s) | Steady EXX: grid / fit / rev / total (s) | Force (s) | Wall (s) | Host RSS (GiB) | Peak GPU (MiB) | ΔE vs dense (mHa/atom) | Max \|ΔF\| / RMS (meV/Å) |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| BTO-135 (3×3×3) | Dense | 16.14 | — / — / — / 32.21 | 80.72 | 633.1 | 41.87 | 3,616 | ref | ref |
| BTO-135 (3×3×3) | Linear (`atom`) | 13.90 | 11.77 / 1.85 / 15.86 / 38.38 | 69.07 | 752.8 | 43.09 | 3,534 | 0.05403 (1.470 meV/at) | 0.651 / 0.152 |
| BTO-320 (4×4×4) | Dense | 21.98 | — / — / — / 155.94 | 375.14 | 2,808.9 | 64.11 | 10,664 | ref | ref |
| BTO-320 (4×4×4) | Linear (`atom`) | 15.95 | 54.22 / 14.93 / 97.26 / 193.09 | 268.01 | 3,175.4 | 50.48 | 6,768 | 0.05397 (1.468 meV/at) | 0.558 / 0.137 |
| BTO-500 (4×5×5) | Dense | 35.25 | — / — / — / 379.13 | 877.41 | 6,049.2 | 115.31 | 15,088 | ref | ref |
| BTO-500 (4×5×5) | Linear (`atom`) | 18.52 | 102.93 / 39.59 / 188.50 / 417.92 | 490.93 | 6,102.9 | 73.45 | 8,434 | 0.05386 (1.466 meV/at) | 0.614 / 0.131 |
| BTO-720 (6×6×4)¹ | Linear (`atom`) | 22.16 | 179.87 / 80.04 / 353.57 / 716.34 | — | 6,159.0 | 101.38 | 9,108 | — | — |
| BTO-1000 (5×5×8)² | Linear (`atom`) | 25.90 | 281.45 / — / — / — | — | 1,804.4 | 124.09 | 9,322 | — | — |

¹ **BTO-720** (`cal_force = 0`, `mixing_ndim = 4`) completed four full outer EXX updates plus the fifth warm-started 0-iteration fit (`80.04 s`) under both the 120 GiB host limit (`101.38 GiB` sum-RSS) and the 16 GiB per-GPU VRAM limit (`9,108 MiB`) before manual cancellation; global dense RI-RS exceeds both limits above 500 atoms (~210 GiB host / ~22 GiB per GPU estimated for 720 atoms).  
² **BTO-1000** (`cal_force = 0`, `mixing_ndim = 4`) converged all 26 initial PBE SCF steps (`92.00 GiB` ABACUS host baseline, `9,322 MiB` PBE GPU peak) and completed the full first O(N) real-space quadrature (`linear_grid = 281.45 s`, GPU VRAM `<= 8,062 MiB`) before hitting the single-node 120 GiB Slurm host memory cgroup ceiling during first-loop EXX fitting (`124.09 GiB` summed RSS).

Key observations across the 135–500 atom converged full-SCF + force pairs:

- **Size-consistent accuracy**: Total energy error vs. exact global dense RI-RS stays constant at **0.05403 → 0.05397 → 0.05386 mHa/atom** (well below 0.1 mHa/atom). Exact differentiation of the variational functional on the disjoint block-diagonal subspace yields analytic forces with maximum component error **0.558–0.651 meV/Å** and RMS **0.131–0.152 meV/Å**.
- **Prepare and force speedups**: `prepare` speeds up by **1.16×** (135), **1.38×** (320), and **1.90×** (500); the `RIRS_IO,force` stage speeds up by **1.17×** (135), **1.40×** (320), and **1.79×** (500; ABACUS `cal_force` timer `509.75 s` vs. `901.21 s`, **1.77×**). Full walltime reaches parity at 500 atoms (`6,102.9 s` vs. `6,049.2 s`).
- **Memory and VRAM scaling**: At 500 atoms, host sum-RSS drops from **115.31 GiB to 73.45 GiB** (1.57× lower) and peak per-GPU VRAM drops from **15,088 MiB to 8,434 MiB** (1.79× lower), unlocking 720-atom supercells on the same 8× V100-16GB node.

An additional BTO-135 comparison in [scaling_summary.csv](scaling_summary.csv) tests `cell` mode (5-atom primitive-cell blocks, `tail = 4.4`): ΔE drops to `0.02268 mHa/atom` (`0.617 meV/atom`) with max force error `0.776 meV/Å` (`0.353 meV/Å` RMS), whereas `atom` mode (`tail = 3.8` or `4.4`) preserves cubic symmetry, cuts active fitting entries by 4.25×, and gives lower force error (`0.651 meV/Å` max, `0.152 meV/Å` RMS).

## Formulation studies (Phase 1 & Phase 2)

- **Route A vs. Route B** ([route_comparison.csv](route_comparison.csv)): On frozen BTO-135 and BTO-320 matrices, one-shot local-domain assembly (Route A: `A_core`, `A_12`–`A_20`) fails with large residuals (1.42–78.86) and energy errors >1,800 mHa/atom despite positive-definite local pivots. Sparse Galerkin Additive Schwarz / block-Jacobi PCG (Route B: `B_AS`) achieves strict O(N) active storage (3.70% at 135 atoms, 1.56% at 320 atoms; exact 2.370× growth) and N-independent convergence: 0.65 mHa/atom at 16 steps, 0.153 mHa/atom at 32 steps, 0.048 mHa/atom at 64 steps, and 0.0265 mHa/atom at 128 steps on both 135 and 320 atoms (`min_Q_pivot = 6.15e-10`, `min_V_pivot = 0.1303`).
- **Support shape and Q-truncation** ([support_and_truncation.csv](support_and_truncation.csv)): Disjoint block-diagonal supports (`atom` and `cell`) converge faster and more cleanly under block-Jacobi preconditioning than overlapping wider masks (`atom_RS4.5`–`RS7.0`). Hard truncation of the Gram matrix at `R_Q <= 15` bohr makes `Q` indefinite (`cell` breaks down at iteration 2), whereas **`R_Q = 18.0` bohr** reproduces untruncated `Q` to 0.6 nHa/atom with zero breakdowns for both `atom` and `cell`.

## Build and unit-test matrix

[Build matrix](build_matrix.csv) records verification of commit `80cd0ce8` (merged on `14b854a1`) across three ABACUS configurations on [Open-SAI](https://www.open-sai.com/?lang=en-US):

- CPU-only (`USE_CUDA=OFF`): **40/40** RI/RI-RS CTests passed.
- CUDA without cuBLASMp/cuSOLVERMp: **46/46** RI/RI-RS CTests passed.
- CUDA with cuBLASMp/cuSOLVERMp: **46/46** RI/RI-RS CTests passed.

## Inputs and raw outputs

- Runtime environment and launch parameters: [inputs/env.sh](inputs/env.sh)
- Sanitized ABACUS input decks (`INPUT`, `KPT`, `STRU`; point `pseudo_dir`/`orbital_dir` to `../../../pseudopotentials_orbitals` after staging orbitals with [pseudopotentials_orbitals/prepare.py](../pseudopotentials_orbitals/prepare.py)):
  - [inputs/bto135](inputs/bto135/) · [inputs/bto320](inputs/bto320/) · [inputs/bto500](inputs/bto500/) · [inputs/bto720](inputs/bto720/)
- Sanitized ABACUS `running_scf.log` and `RIRS_IO` / `RIRS_LINEAR_FIT` timing extracts:
  - [outputs/bto135](outputs/bto135/) ([running_scf.log](outputs/bto135/running_scf.log), [rirs_timing.txt](outputs/bto135/rirs_timing.txt))
  - [outputs/bto320](outputs/bto320/) ([running_scf.log](outputs/bto320/running_scf.log), [rirs_timing.txt](outputs/bto320/rirs_timing.txt))
  - [outputs/bto500](outputs/bto500/) ([running_scf.log](outputs/bto500/running_scf.log), [rirs_timing.txt](outputs/bto500/rirs_timing.txt))
  - [outputs/bto720](outputs/bto720/) ([running_scf.log](outputs/bto720/running_scf.log), [rirs_timing.txt](outputs/bto720/rirs_timing.txt))
