# Distorted BaTiO₃ after removing subcell folding

**Three of five dense runs finished SCF, forces and stress.** Both unfinished runs hit eight hours. No run reported an out-of-memory failure. BTO-500 stopped during exchange update 5, so the memory needed to finish remains unknown.

## Dense direct quadrature

[Five-run summary](summary.csv) and [completed exchange updates](exx_cycles.csv). Wall time covers launch through return. For interrupted runs the last full sample gives a lower bound. Host memory is peak summed proportional set size (PSS) across a complete set of ranks. GPU memory is the maximum observed on any one device. EXX time is the median for rank zero from update 2 onward.

| Atoms / V100s | Result | Wall (s) | Updates | EXX (s) | Host PSS (GiB) | GPU (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [135 / 8](runs/135x8/scf.txt) | Complete | 2,195.94 | 9 | 165.98 | 40.67 | 5,133 |
| [135 / 16](runs/135x16/scf.txt) | Complete | 1,496.28 | 9 | 109.83 | 69.96 | 5,107 |
| [320 / 8](runs/320x8/scf.txt) | SCF converged, timed out in derivatives | ≥28,821.90 | 11 | 2,443.60 | 69.60 | 9,611 |
| [320 / 16](runs/320x16/scf.txt) | Complete | 18,509.56 | 11 | 1,359.93 | 113.72 | 9,451 |
| [500 / 16](runs/500x16/scf.txt) | Timed out during SCF | ≥28,816.06 | 4 | 5,814.91 | 153.59 | 11,735 |

At 16 GPUs, the median update increased by 5,814.91 / 109.83 = 52.94× from 135 to 500 atoms. Cubic growth predicts (500 / 135)³ = 50.81×. The two endpoints give an effective exponent of 3.03, consistent with $O(N^3)$ for dense exchange. This observation concerns completed updates. At 135 atoms doubling the GPU count sped up the whole calculation by 2,195.94 / 1,496.28 = 1.47×.

Host limits were 120 GiB on eight GPUs and 240 GiB on sixteen. At 500 atoms the observed memory peaked at 156.74 GiB for the whole allocation and 151.57 GiB by MaxRSS. Samples were typically 0.5 s apart and may miss short peaks. Host and GPU peaks can occur at different times.

## Comparison with local fitting

[Study 13](../13-linear-scaling-on/README.md) supplies the eight-GPU `linear` runs at `aa80e103`. The inputs share byte-identical `STRU` and `KPT` files, SG15 potentials, 10 bohr DZP orbitals, atomic starts, HSE06, 100 Ry, Γ, a density threshold of 10⁻⁸, forces and stress. The [paired table](comparison.csv) uses update 5 onward for both methods, once the archived local fit required zero PCG iterations. A dash marks missing timing data.

| Atoms | Dense / local GPUs | Wall dense / local (s) | EXX dense / local (s) | MaxRSS dense / local (GiB) |
| --- | --- | ---: | ---: | ---: |
| 135 | 8 / 8 | 2,195.94 / 826.31 | 165.74 / 43.89 | 39.96 / 37.48 |
| 320 | 8 / 8 | timeout / 4,556.22 | 2,427.61 / 281.95 | 68.39 / 42.56 |
| 135 | 16 / 8 | 1,496.28 / 826.31 | 110.77 / 43.89 | 67.72 / 37.48 |
| 320 | 16 / 8 | 18,509.56 / 4,556.22 | 1,361.04 / 281.95 | 113.46 / 42.56 |
| 500 | 16 / 8 | timeout / 5,544.06 | — / 352.94 | 151.57 / 54.68 |

At 135 atoms and eight GPUs, dense took 2.66× as long overall. At 500 atoms one median dense update already took longer than the entire local calculation. The archived local runs used `cusolvermp`, 7/4/4 threads per rank and an earlier PCG stopping policy. The dense runs used `cusolver` and one thread per rank. The local GPU peaks count application processes, while dense counts whole devices. These single runs cannot separate the effects of solver, revision and algorithm or establish linear end-to-end scaling.

The [1,797 paired components](components.csv) cover the three complete dense runs. Dense minus local energy was −1.47044 meV/atom at 135 and −1.46665 at 320. Maximum absolute force differences were 0.53554 and 0.55557 meV/Å. The largest stress differences were 0.36248 and 0.36330 kbar. No final values are inferred for the timeouts.

## Run settings

Open-SAI runs used ABACUS `f40aa2c4`, one MPI rank per V100 and direct quadrature without `TranslationGrid` folding. The [decks](runs/) use compact, unsplit exchange, α = 6 and a pruned 60×974 grid with tail 3.8. Stage the [BaTiO₃ files](../README.md#additional-inputs) beside each deck. Timings include instrumentation overhead. The force timer includes exchange derivatives. [Study 10](../10-force-stress-scaling/README.md) used earlier grids and folding and records the native LibRI memory failures. This series predates the [shear correction](../21-shear-stress-upper-triangle/README.md).
