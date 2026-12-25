# Linear-scaling O(N) local-domain variational RI-RS

This study covers local-domain variational RI-RS at Γ on distorted BaTiO₃. The [current mode table](../README.md#code-version-mode-switches-and-log-verification) describes the integrated `exx_rirs` input. Measurements below identify the code used for each series.

## Shared density and coefficients on eight V100s

The [five-size data](shared-node/scaling_summary.csv) were collected on **one Open-SAI node** at [`aa80e103`](https://github.com/Stardust0831/abacus-develop/commit/aa80e103e527f7e447268f9f71a202bc714646ef), before integration into the draft. Each run used eight MPI ranks, eight 16 GiB V100s, one OpenBLAS thread per rank and a 120 GiB job memory limit. These timings belong to that development build. The integrated code checks the true PCG residual before accepting a fit, so a historical run that reached its iteration cap need not complete with the same cap today.

| Atoms | Initial charge | OMP / rank | Full EXX cycles | EXX median (s) | Sampled cgroup peak (GiB) | Peak GPU (MiB/card) | Ionic step (s) | Outcome |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| [135](shared-node/bto135/) | Atomic | 7 | 10 | 43.89 | 37.53 | 3,502 | 826.31 | SCF, forces and stress |
| [320](shared-node/bto320/) | Atomic | 4 | 11 | 281.95 | 42.59 | 6,722 | 4,556.22 | SCF, forces and stress |
| [500](shared-node/bto500/) | Atomic | 4 | 10 | 352.94 | 56.25 | 8,426 | 5,544.06 | SCF, forces and stress |
| [720](shared-node/bto720/) | Atomic | 4 | 4 | 710.75 | 70.27 | 8,710 | — | Capacity only, stopped after four cycles |
| [1,000](shared-node/bto1000/) | Charge file | 7 | 6 | 1,668.30 | 109.40 | 11,944 | — | Capacity only, four-hour time limit |

For 135–500 atoms, the median covers complete warm-start EXX updates from cycle 5 to the last cycle, each requiring zero PCG iterations. The 720- and 1,000-atom rows use full updates 3 and 4, with forces and stress disabled. Neither larger case reached a final SCF result. At 1,000 atoms those updates took 1,810.42 and 1,526.19 s with three and one PCG iterations. The seventh update was incomplete. The charge restart file is outside this data set. Physical affinity was verified for the four-thread runs only. The different starting states, thread counts and convergence stages limit direct scaling comparisons.

**Memory interpretation.** The required density support saturated for all five periodic cells. At 1,000 atoms, 18,600² doubles occupy 2.58 GiB per copy, or 20.62 GiB for eight copies. Sharing one copy saves about 18.04 GiB for D alone. This is a storage estimate. The table reports the largest observed job cgroup usage, which counts shared pages once. Summing per-process RSS can count them repeatedly. No reduction in the logical size of D is assumed.

The calculation used HSE06, 100 Ry, 10 bohr DZP orbitals, `symmetry -1`, `scf_thr 1e-8`, cuSOLVERMp and real Γ. The historical settings were `RIRS_ALPHA=6`, `RIRS_QUAD=60x974:0:1e-12:pruned:becke2:equal:tail=3.8` and `RIRS_LINEAR=atom:rq=18:ro=18:it=128:tol=1e-5:ftol=1e-6:tail=3.8`. These legacy variables describe the archived build. Use `linear` without `gamma` in the current input.

Each size directory contains the original `INPUT`, `STRU` and `KPT`, along with cycle times, cgroup samples, device samples and observed block counts. In `cycles.csv`, a blank `exchange_s` marks a derivative-only fit or a partial update. Take the median of the selected complete rank-zero exchange times, the maximum of `memory.csv`'s `current` bytes divided by 2³⁰, and the maximum of `resources.csv`'s `gpu_max_MiB`. Exchange includes its grid and fit stages. The completed cases also include force vectors and the three rows of the stress tensor as printed by ABACUS.

## Earlier dense and local comparisons

The earlier comparisons use HSE06 (`exx_erfc_alpha = 0.25`, `exx_erfc_omega = 0.11` bohr⁻¹), 100 Ry, 10 bohr DZP LCAO orbitals, `symmetry = -1`, `scf_thr = 1e-8`, `ks_solver = cusolvermp`, `RIRS_ALPHA = 6`, `RIRS_GAMMA = 0.45`, and `RIRS_QUAD = 60x974:0:1e-12:pruned:becke2:equal:tail=3.8`. These are the launch settings for the archived experiments.

### End-to-end scaling and accuracy (135–720 atoms)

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

## Analytic stress verification & full force + stress scaling (135–500 atoms)

[Stress scaling summary](stress_scaling_summary.csv) and [9-component stress tensor comparison](stress_tensor_comparison.csv) benchmark `cal_force = 1` + `cal_stress = 1` on 8× V100-16GB GPUs (`build-mp` at commit `80cd0ce8`, `RIRS_LINEAR=atom:rq=18:ro=18:it=128:tol=1e-5:ftol=1e-6:tail=3.8`) against the identical global dense RI-RS baseline (`cal_force = 1`, `cal_stress = 1`):

| System | Mode (`init_chg`) | Prepare (s) | Steady EXX (s) | RI-RS Force+Stress (s) | ABACUS Force+Stress (s) | Wall (s) | Host RSS (GiB) | Peak GPU (MiB) | ΔE (mHa/at) | Max \|ΔF\| / RMS (meV/Å) | Max \|Δσ\| / RMS / Off-diag (kbar) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BTO-135 (3×3×3) | Dense (`atomic`) | 17.14 | 34.18 | 92.29 | 98.86 | 692.4 | 42.26 | 3,702 | ref | ref | ref |
| BTO-135 (3×3×3) | Linear (`atomic`) | 14.17 | 38.85 | 71.44 | 77.72 | 758.3 | 43.06 | 3,534 | 0.05403 | 0.651 / 0.152 | 0.361 / 0.208 / 0.0063 |
| BTO-135 (3×3×3) | Dense (`file`) | 16.81 | 32.70 | 90.70 | 96.87 | 642.2 | 42.24 | 3,702 | ref | ref | ref |
| BTO-135 (3×3×3) | Linear (`file`) | 13.97 | 38.39 | **71.15** | **77.34** | 739.9 | 43.09 | 3,534 | 0.05403 | 0.651 / 0.152 | **0.361 / 0.208 / 0.0063** |
| BTO-320 (4×4×4) | Dense (`file`) | 24.31 | 164.63 | 415.06 | 430.17 | 2,889.3 | 65.45 | 10,208 | ref | ref | ref |
| BTO-320 (4×4×4) | Linear (`file`) | **15.70** | 188.57 | **270.32** | **285.95** | 3,105.5 | **50.74** | **6,768** | 0.05397 | 0.558 / 0.137 | **0.367 / 0.211 / 0.0055** |
| BTO-500 (4×5×5) | Dense (`file`) | 37.61 | 382.27 | 953.08 | 980.51 | 6,134.6 | 118.07 | 15,088 | ref | ref | ref |
| BTO-500 (4×5×5) | Linear (`file`) | **17.83** | 408.18 | **494.51** | **522.99** | **6,017.9** | **73.49** | **8,434** | 0.05386 | 0.614 / 0.131 | **0.361 / 0.208 / 0.0030** |

Key stress findings:

- **Size-consistent 9-component stress accuracy**: Across BTO-40 / 135 / 320 / 500, the full 9-component stress difference vs. global dense RI-RS stays constant at **0.346–0.367 kbar** max (**0.208–0.211 kbar** 9-component RMS), with off-diagonal shear errors **≤ 0.0063 kbar** (0.0030 kbar at 500 atoms). On the anisotropic 4×5×5 BTO-500 cell (`σ_xx = −13.65 kbar`, `σ_yy ≈ σ_zz = −14.30 kbar`), the 0.64 kbar axial anisotropy is reproduced within 0.002 kbar.
- **Near-zero marginal stress overhead & end-to-end 500-atom crossover**: Enabling `cal_stress = 1` adds only **+3.6 s (+0.7%)** to `RIRS_LINEAR` at 500 atoms (`490.9 → 494.5 s`), vs. **+75.7 s (+8.6%)** for global dense (`877.4 → 953.1 s`), widening the `RIRS_IO,force` (force+stress) speedup to **1.27× → 1.54× → 1.93×** (ABACUS `getForceStress` **1.25× → 1.50× → 1.87×**). At 500 atoms, `RIRS_LINEAR` overtakes global dense in total walltime (**6,017.9 s vs. 6,134.6 s**, **1.02×**) while reducing host peak sum-RSS from **118.07 GiB to 73.49 GiB (1.61×)** and peak per-GPU VRAM from **15,088 MiB to 8,434 MiB (1.79×)**.
- **Charge-density restart (`init_chg = file`) evaluation**: Reloading `ABACUS-CHARGE-DENSITY.restart` on BTO-135 matches cold-start energy to `≤ 8.7e−11 eV`, forces to `≤ 1e−6 meV/Å`, and all 9 stress components to `≤ 1.1e−9 kbar`. It saves ~5 initial PBE KS solves (`50.1 s` / 7.2% on dense, `18.4 s` / 2.4% on linear); outer EXX loops (9–10) still run from scratch because ABACUS does not persist the EXX Fock operator.
- **BTO-40 5-point strain finite-difference & Fourier check** ([bto40_strain_fd.csv](bto40_strain_fd.csv), `h = 0.0002`, `scf_thr = 1e-10`, `tol = ftol = 1e-9`):
  - `RIRS_LINEAR` `xx` 5-pt FD: analytic `−60.4760 kbar` vs. 5-pt FD `−60.5554 kbar` (`+0.0794 kbar`; 3-pt FD `−60.5823 kbar`, `+0.1064 kbar`); symmetric shear `xy` 5-pt FD: analytic `+0.1616 kbar` vs. 5-pt FD `+0.1559 kbar` (`+0.0058 kbar`).
  - Global dense RI-RS exhibits the same `+0.0983 kbar` `xx` offset (`−60.8259` vs. `−60.9242 kbar`), and pure LibXC HSE-GGA (`gga_x_wpbeh + gga_c_pbe`, zero EXX/RI-RS) exhibits `+0.6536 kbar` (vs. `−0.0020 kbar` for native ABACUS PBE), isolating the shared `+0.10 kbar` offset to upstream ABACUS LibXC `gga_x_wpbeh` GGA stress. Differencing `(Linear − Dense)` cancels this baseline to **0.0080 kbar** (`5.2e−5` relative to the `−154.4 kbar` EXX stress).
  - `linear_fourier.h` translated vs. direct (`RIRS_FOURIER_DIRECT = 1`) cross-check agrees to **3.5e−7 kbar** across all 9 stress components.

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
  - Force + stress (`cal_force = 1`, `cal_stress = 1`): [inputs/bto40_stress](inputs/bto40_stress/) · [inputs/bto135_stress](inputs/bto135_stress/) · [inputs/bto320_stress](inputs/bto320_stress/) · [inputs/bto500_stress](inputs/bto500_stress/)
- Sanitized ABACUS `running_scf.log` and `RIRS_IO` / `RIRS_LINEAR_FIT` timing extracts:
  - [outputs/bto135](outputs/bto135/) ([running_scf.log](outputs/bto135/running_scf.log), [rirs_timing.txt](outputs/bto135/rirs_timing.txt))
  - [outputs/bto320](outputs/bto320/) ([running_scf.log](outputs/bto320/running_scf.log), [rirs_timing.txt](outputs/bto320/rirs_timing.txt))
  - [outputs/bto500](outputs/bto500/) ([running_scf.log](outputs/bto500/running_scf.log), [rirs_timing.txt](outputs/bto500/rirs_timing.txt))
  - [outputs/bto720](outputs/bto720/) ([running_scf.log](outputs/bto720/running_scf.log), [rirs_timing.txt](outputs/bto720/rirs_timing.txt))
  - Force + stress paired linear & dense outputs: [outputs/bto40_stress](outputs/bto40_stress/) · [outputs/bto135_stress](outputs/bto135_stress/) · [outputs/bto320_stress](outputs/bto320_stress/) · [outputs/bto500_stress](outputs/bto500_stress/)
