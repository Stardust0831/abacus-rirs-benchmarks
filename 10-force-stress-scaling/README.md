# Forces and stress in distorted BaTiO₃ supercells

All five RI-RS runs converged and returned all three force components per atom and all nine stress components. The largest cell, BTO-320, took **3,317.75 s on eight V100s**, including **648.50 s for forces and stress**. The three native LibRI runs exhausted their 60 GiB host memory allocations before the first electronic iteration.

## Results

Each row is one run, except for the skipped BTO-320 native calculation. Times are in seconds. The **RI-RS derivative** column is part of **Forces + stress**. A dash marks an unavailable quantity. [Full results](quick_benchmark.csv) include energies in eV per cell, electronic steps, exchange updates, final charge residuals and exit codes.

| Cell | Functional | Method / grid | Outcome | Wall | Steady EXX | Forces + stress | RI-RS derivative |
|---|---|---|---|---:|---:|---:|---:|
| BTO-40 | HSE06 | LibRI | OOM | 79.61 | – | – | – |
| BTO-40 | HSE06 | RI-RS p1202 | Converged | 282.41 | 10.34 | 53.84 | 50.70 |
| BTO-40 | PBE0 | LibRI | OOM | 69.11 | – | – | – |
| BTO-40 | PBE0 | RI-RS u974 | Converged | 364.31 | 12.53 | 68.68 | 65.66 |
| BTO-135 | HSE06 | LibRI | OOM | 89.78 | – | – | – |
| BTO-135 | HSE06 | RI-RS p1202 | Converged | 1,280.00 | 52.38 | 244.64 | 232.66 |
| BTO-135 | HSE06 | RI-RS u974 | Converged | 1,450.41 | 63.19 | 318.58 | 306.81 |
| BTO-320 | HSE06 | RI-RS p1202 | Converged | 3,317.75 | 173.03 | 648.50 | 632.97 |
| BTO-320 | HSE06 | LibRI | Skipped | – | – | – | – |

BTO-320 required a successful BTO-135 native run with clear memory headroom before attempting native LibRI on eight GPUs. BTO-135 ran out of memory (OOM), so the larger native run was skipped. **No pair converged on both backends.** These measurements therefore give no cross-backend speedup or energy, force or stress difference. Native wall times measure time to failure. Earlier LibRI results in other suites used different protocols.

[components.csv](components.csv) contains the converged total forces (eV/Å) and stresses (kbar). The row label identifies the atom for a force or the first tensor index for a stress. The x, y and z columns give the Cartesian components. Across five cells this gives 2,010 force components and 45 stress entries.

## BTO-320 timing profile

| Timer | Calls | Total (s) | Scope |
|---|---:|---:|---|
| Launcher wall time | 1 | 3,317.75 | MPI launch through exit |
| ABACUS `atomic_world` | 1 | 3,313.50 | Application timer |
| `scf_loop` | 1 | 2,615.03 | Electronic iterations and exchange updates |
| RI-RS `exchange` | 11 | 1,990.39 | All updates, including the first at 260.09 s |
| `hamiltSolvePsiK` | 96 | 214.46 | Kohn–Sham eigensolves |
| `cal_force` | 1 | 648.50 | Full force and stress evaluation |
| RI-RS `force` | 1 | 632.97 | Joint derivative within `cal_force` |
| RI-RS `ionic_grid` | 1 | 440.28 | Ionic grid work within the joint derivative |

The timers overlap. For example, adding 632.97 s to 648.50 s would count the derivative twice. In [quick_benchmark.csv](quick_benchmark.csv), `force_stress_s` is the complete `ESolver_KS_LCAO::cal_force` timer and `rirs_derivative_s` is the slowest rank's RI-RS derivative time.

[timing.csv](timing.csv) gives the maximum elapsed time across ranks for each exchange update and for the final derivative. Each grid subphase also takes its own maximum, which can come from another rank. To reproduce `steady_exx_s`, average `phase_s` over the EXX rows after update 1. For BTO-320 the ten remaining updates averaged 173.03 s.

## Memory

| Cell | Functional / method | Slurm MaxRSS (GiB) | Peak rank RSS (GiB) | Peak simultaneous RSS (GiB) | Peak GPU (MiB) |
|---|---|---:|---:|---:|---:|
| BTO-40 | HSE06 LibRI | 43.78 | 17.31 | 64.59 | 498 |
| BTO-40 | HSE06 p1202 | 19.10 | 5.64 | 22.20 | 1,800 |
| BTO-40 | PBE0 LibRI | 34.59 | 17.14 | 65.16 | 498 |
| BTO-40 | PBE0 u974 | 23.12 | 6.51 | 25.91 | 1,800 |
| BTO-135 | HSE06 LibRI | 44.56 | 17.36 | 65.23 | 498 |
| BTO-135 | HSE06 p1202 | 21.59 | 6.12 | 24.36 | 5,142 |
| BTO-135 | HSE06 u974 | 21.90 | 6.55 | 25.86 | 4,612 |
| BTO-320 | HSE06 p1202 | 58.03 | 8.45 | 66.01 | 10,308 |

[resources.csv](resources.csv) retains the batch-step MaxRSS from Slurm `sacct` in KiB, independent rank peaks, rank RSS values at the largest simultaneous sum and per-GPU peaks. Lists are sorted independently. Divide KiB by 1,048,576 for GiB.

- The sampler recorded each MPI process's `VmRSS` and each allocated card's `nvidia-smi memory.used` at 250 ms intervals from before launch through exit. Peaks are sampled lower bounds. Peak GPU is the largest single-card reading.
- The simultaneous peak is the largest sum from one sweep with all ranks present. Shared pages can appear in more than one process's RSS, so the sum can exceed the allocation. Slurm's batch MaxRSS has its own accounting interval. Neither quantity alone establishes an OOM.
- Slurm reported `OUT_OF_MEMORY` and exit code `0:125` for all three native runs. Both HSE06 runs recorded SIGKILL. The final BTO-135 log entry concerned Hamiltonian overlap storage. PBE0 recorded two OOM kills and a SIGBUS during a LibComm tensor receive. These observations locate the failures in SCF initialization without identifying the allocation that triggered them.

## Measurement protocol

The calculations used [Open-SAI](https://www.open-sai.com/?lang=en-US) V100s. Each run used one node, one MPI rank per GPU, seven OpenMP threads per rank and one OpenBLAS thread. BTO-40 and BTO-135 used four GPUs and 60 GiB of host memory. BTO-320 used eight GPUs and 120 GiB. Both backends used the same ABACUS v3.11.0-beta15 CUDA+Mp executable at `a4b0302` with LibRI, cuBLASMp and cuSOLVERMp. RI-RS loaded its matching quadrature library.

The distorted structures and Γ-only k points match the archived inputs for [BTO-40](../01-bto40-grid-accuracy/distorted/), [BTO-135](../03-bto-scale-135-320-500/BTO135/distorted/) and [BTO-320](../03-bto-scale-135-320-500/BTO320/distorted/). Each pair used identical [pseudopotentials and 10 bohr orbitals](../README.md#additional-inputs), atomic starting charge and SCF settings. Use the linked structures and k points with the following settings.

- All runs used LCAO, `ks_solver cusolvermp`, GPU KS and EXX, `symmetry -1`, `ecutwfc 100` Ry, `scf_thr 1e-8`, `scf_nmax 100`, `exx_real_number 1`, `exx_ccp_rmesh_times 4.2`, **`cal_force 1` and `cal_stress 1`**. Step counts accumulate across inner SCF loops.
- HSE06 used `exx_erfc_alpha 0.25` and `exx_erfc_omega 0.11`. Both PBE0 runs used `exx_fock_alpha 0.25` and `exx_singularity_correction massidda`.
- Native LibRI ran with `ABACUS_POLARON` and all `RIRS_*` switches unset. RI-RS used `ABACUS_POLARON=bilateral`, `RIRS_RAW=II`, `RIRS_ADAPT=1`, `RIRS_ALPHA=6`, `RIRS_COMPACT=1`, `RIRS_KS_RELEASE=1` and `RIRS_PROFILE=1`. The calculations reused Cartesian offsets from the corresponding ideal cells, with six interpolation points per orbital.
- RI-RS used `RIRS_GAMMA=0.45` bohr⁻¹. The pruned p1202 grid used `RIRS_QUAD=60x1202:0:1e-12:pruned:becke2:equal:tail=3.8`. The uniform u974 grid used `RIRS_QUAD=60x974:0:1e-12:becke2:equal:tail=3.8`.

## Earlier small-cell checks

The following results come from earlier research builds. This scaling study did not rerun the small cells.

| Cell and component | HSE06 force difference (meV/Å) | PBE0 force residual (meV/Å) | PBE0 xx stress residual (kbar) |
|---|---:|---:|---:|
| Si₈, Si5 x | −0.59676 | −0.001441 | +0.000341 |
| MgO₈, O1 x | −0.12805 | +0.001117 | −0.002500 |
| BaTiO₃, Ti1 x (5 atoms) | +0.69799 | +0.317631 | −0.000277 |

HSE06 subtracts the [same-NAO four-center FFT-Poisson reference without RI](../05-nao-force-waterfall/README.md) from the [equal-radius long-table RI-RS result](../08-quadrature-tail/forces.csv). These signed differences cover only the selected total force components.

[Study 09](../09-gamma-split/README.md) used an earlier range-split build. Its PBE0 residuals are analytic RI-RS values minus [five-point derivatives](../09-gamma-split/five_point.csv) with a 0.001 Å displacement and 0.0002 strain. The five-atom cell used an 80³ charge mesh. At 144³ only the force residual was measured (−0.123115 meV/Å). Native PBE0 failed to converge for this cell with either mixing choice. Its Si₈ and MgO₈ xx stresses were anomalous at about −3,357 and −33,607 kbar, respectively, compared with +95 and +139 kbar for RI-RS.
## Raw inputs and outputs

Sanitized ABACUS input decks (`INPUT`, `KPT`, `STRU`) and full `running_scf.log` outputs for all five converged RI-RS supercell runs (excluding large binary restarts/wavefunctions):

| Case | Raw directory |
|---|---|
| BTO-40 HSE06 (`p1202`, 4×V100) | [runs/bto40-hse06-p1202](runs/bto40-hse06-p1202) |
| BTO-40 PBE0 (`u974`, 4×V100) | [runs/bto40-pbe0-u974](runs/bto40-pbe0-u974) |
| BTO-135 HSE06 (`p1202`, 4×V100) | [runs/bto135-hse06-p1202](runs/bto135-hse06-p1202) |
| BTO-135 HSE06 (`u974`, 4×V100) | [runs/bto135-hse06-u974](runs/bto135-hse06-u974) |
| BTO-320 HSE06 (`p1202`, 8×V100) | [runs/bto320-hse06-p1202](runs/bto320-hse06-p1202) |
