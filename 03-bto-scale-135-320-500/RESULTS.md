# Timings, energies and forces

[All three sizes](cuSOLVERMp.csv) use build 3870921 on one node. Allocation time includes ideal and distorted SCFs, setup, forces and shutdown. The exchange mean excludes the first update. The first 135-atom update includes a same-density dense check. RI-RS force time is included in total force time.

| Atoms | Full run | V100s | Elapsed s | Inner steps / exchanges | First / later exchange s | Total / RI-RS force s |
|---:|---|---:|---:|---:|---:|---:|
| 135 | [3875064](BTO135/3875064/summary.json) | 4 | 1527 | 88 / 9 | 361.104 / 56.521 | 171.08 / 161.403 |
| 320 | [3875065](BTO320/3875065/summary.json) | 8 | 2931 | 96 / 11 | 174.898 / 157.305 | 424.14 / 411.760 |
| 500 | [3871453](BTO500/3871453/summary.json) | 8 | 6441 | 93 / 10 | 417.257 / 396.664 | 1020.69 / 997.327 |

## Diagonalization and end-to-end comparisons

The common timer is `HSolverLCAO hamiltSolvePsiK`, divided by calls on the reporting rank. The speedup is the ScaLAPACK mean divided by the cuSOLVERMp mean. `diag_lcao` is computed from KS_TRACE by taking the slowest rank at each step before averaging. The earlier builds lack that trace. Their `ks.json` files are reconstructed from the common timer with `trace_available=false`.

| Atoms | ScaLAPACK s/call | cuSOLVERMp s/call | Wrapper speedup | cuSOLVERMp mean diag_lcao s | Allocation ratio |
|---:|---|---|---:|---:|---|
| 135 | [193.02 / 88](BTO135/3868652/ks.json) | [61.47 / 88](BTO135/3875064/ks.json) | 3.140× | 0.7211 | 1772 / 1527 = 1.16× |
| 320 | [2171.65 / 96](BTO320/3869206/ks.json) | [198.92 / 96](BTO320/3875065/ks.json) | 10.917× | 2.1054 | 4866 / 2931 = 1.66× |
| 500 | unavailable | [395.32 / 93](BTO500/3871453/ks.json) | unavailable | 4.3269 | unavailable |

End-to-end ratios also reflect build differences and run variability. The final energies were −96723.24409170111, −229274.3475351601 and −358242.4072453068 eV. The [135](BTO135/3875064/forces.csv) and [320](BTO320/3875065/forces.csv) tables compare 405 and 960 components against [3868652](BTO135/3868652/forces.csv) and [3869206](BTO320/3869206/forces.csv). Both maximum differences were 10⁻¹⁰ eV/Å at printed precision. The older 135 table itself uses a previous RI-RS run, 3864120, for its reference column. The [500-atom table](BTO500/3871453/forces.csv) gives 1500 components without a full reference.

The accounting tables preserve the scheduler states and resource fields. JSON library paths have been reduced to basenames and process write increments sorted without process IDs. The zero instrumented write increments exclude regular program output. Concurrent RSS can double-count shared pages. GPU peaks are sampled board-wide readings.

## Short 500-atom comparison

These independent cold starts measure the initial semilocal steps on eight V100s. The repeat mean omits step one. The lengths differ and none supplies a converged hybrid baseline.

| Job | Solver | Steps | First diagonalization s | Repeat mean s | End of measurement |
|---|---|---:|---:|---:|---|
| [3870545](BTO500/cold-start/3870545/ks.json) | cuSOLVERMp | 23 | 7.631 | 3.982 | Allocation failure during first exchange |
| [3870553](BTO500/cold-start/3870553/ks.json) | ELPA GPU | 23 | 9.934 | 8.272 | Cancelled after initial density convergence |
| [3870938](BTO500/cold-start/3870938/ks.json) | ScaLAPACK | 4 | 93.765 | 91.557 | Cancelled before convergence |

The first two used build 3870540. The ScaLAPACK trial and the later complete cuSOLVERMp run used build 3870921 with smaller workspace requirements for transposed products. See [run and parser instructions](README.md).
