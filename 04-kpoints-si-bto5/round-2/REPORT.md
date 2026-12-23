# Second study of production Si grids

Each job ran the optimized version p4 (d5104b7, build 3875494), native LibRI and the fixed k11 baseline (484f57e, build 3874250) consecutively on the same eight V100s with identical binding. The earlier k08 measurements in the data are for context only. The production grids, basis, fit density and screening thresholds are unchanged. The Bloch fine grid uses two compositions of the Becke switching polynomial in place of three. The implementation reuses final exchange intermediates for forces and batches auxiliary samples.

| Becke grid | Mesh | Job | k11 max error | p4 max error | p4 own FD error | k11 / p4 / LibRI exchange s |
|---|---|---:|---:|---:|---:|---:|
| 60×974 | 2³ | 3875575 | 0.00712105 | 0.00210096 | 0.00000939 | 0.5445 / 0.3623 / 0.1463 |
| 60×974 | 4³ | 3875512 | 0.00829387 | 0.00231085 | 0.00005955 | 34.6311 / 5.9330 / 0.9275 |
| 60×1202 | 2³ | 3875594 | 0.00470420 | 0.00146898 | 0.00002052 | 0.5413 / 0.4144 / 0.1475 |
| 60×1202 | 4³ | 3875531 | 0.00544772 | 0.00159664 | 0.00007462 | 26.2045 / 6.3169 / 0.8400 |

Force errors in eV/Å use all six components versus LibRI. The Si2x finite difference uses the same version's energies at −0.001 and +0.001 Å relative to the center. Subtract the plus energy from the minus energy and divide by 0.002 Å. The 4³ p4 displacement pairs ran separately in jobs 3875603 and 3875605. The maximum discrepancy was 0.00007462 eV/Å.

| Job | LibRI / k11 / p4 wall s | LibRI / k11 / p4 peak MiB per GPU |
|---:|---:|---:|
| 3875575 | 39.46 / 44.80 / 42.44 | 578 / 2774 / 1968 |
| 3875512 | 72.21 / 394.32 / 131.18 | 2370 / 4818 / 3046 |
| 3875594 | 43.76 / 45.64 / 45.08 | 578 / 3098 / 2136 |
| 3875531 | 68.71 / 333.68 / 134.45 | 2370 / 5502 / 3414 |

The optimized implementation reduced both time and memory relative to k11. LibRI remained faster and used less GPU memory in each pair. Exchange means include the first call, using per-call rank maxima for RI-RS and the native `cal_exx_elec` average for LibRI. SCF times are `ESolver_KS scf_loop`. Wall times include startup, forces and shutdown. Peaks are board-wide samples at 200 ms intervals.

See [forces](forces.csv), [timing](timing.csv), [selected run fields](runs.json) and [comparisons](comparisons.json). In `pairs`, `archive` is k08 versus native, `fixed` is k11 versus native, `new` is p4 versus native and `paired` compares p4 with k11. Ratios use **target divided by reference**. The 40 records include displaced and intermediate profiling runs. Compare only matching job IDs for performance. See the [reproduction guide](../README.md).
