# Warning checks for local RI-RS

[Draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) at [`f40aa2c4`](https://github.com/Stardust0831/abacus-develop/commit/f40aa2c444b5eb4a1539c2aa44e45a44f3d20b7f) reports three conditions that can limit the usefulness of local fitting at real Γ. Rank zero writes each warning to `warning.log` at most once per geometry. The checks leave the fit and the choice of solver unchanged.

## Calibration

The last column counts warnings for coverage, partial occupation and the outer shell, in that order. The [run index](runs.csv) includes the controls and instrumented measurements. The occupation column gives the largest recorded min(f, 1 − f), or the first triggering value for Al-27.

| System | rq / ro (bohr) | Full coverage | Occupation | Shell weight | Warnings |
|---|---:|---:|---:|---:|---:|
| [BaTiO₃-135](runs/final-BTO135/) | 18 / 18 | 81/135 | 3.11e−15 | 11.76% | 0 / 0 / 0 |
| [GaAs-16](runs/final-GaAs16/) | 18 / 18 | 16/16 | 5.09e−10 | No truncation | 1 / 0 / 0 |
| [Water-24](runs/final-water/) | 18 / 18 | 24/24 | 1.45e−15 | No truncation | 1 / 0 / 0 |
| [Al, 2×2×2](runs/final-Al8/) | 18 / 18 | 8/8 | 0.003261 | No truncation | 1 / 0 / 0 |
| [Al, 3×3×3](runs/final-Al27/) | 18 / 18 | 27/27 | 0.093497 | No truncation | 1 / 1 / 0 |
| [Water-24, ridge=1](runs/final-water7Reg1/) | 7 / 7 | 0/24 | Below threshold | 38.97% | 0 / 0 / 1 |
| [Water-24, it=512](runs/final-waterR8i/) | 18 / 8 | 8/24 | Outer limit | 17.03% | 0 / 0 / 1 |

* **Coverage.** At least 70% of quadrature centers can reach every auxiliary block. Dense mode may then save the iterative fitting cost. [BaTiO₃](runs/measure-BTO135/diagnostics.txt) retained 18,171 of 18,225 pairs, yet only 60% of centers covered the whole cell.
* **Occupation.** A normalized occupation f = wg / wk lies strictly between 0.01 and 0.99 in the final hybrid SCF. The k-point weight includes spin degeneracy. The [larger Al cell](runs/final-Al27/warning.log) triggered this warning at 0.0934967.
* **Outer shell.** At least 15% of the squared coefficient norm in truncated domains lies between 0.85 ro and ro, using the closest periodic image. The check uses the first converged fit per spin. The [8 bohr water measurement](runs/measure-waterR8first/diagnostics.txt) exceeded 15% but fell below 20%. The fraction measures boundary weight, with no direct conversion to energy error.

At rq = ro = 7 bohr, both builds stopped at PCG step 6 with [nonpositive curvature](runs/final-water7/warning.log) before the shell check. Setting `ridge=1` let both converge after 11 exchange updates. This setting tests the warning path. The 8 bohr test reached the 35-update limit and is excluded from converged energy comparisons.

## Effects on SCF

A diagnostic build checked the neighbor lists against the original implementation and compared coefficients, fit energies, occupations and total energies byte by byte across calls. All checks passed for [BaTiO₃](runs/audit-BTO135Audit/diagnostics.txt), [water](runs/audit-waterAudit/diagnostics.txt), [short-cutoff water](runs/audit-waterR7stableAudit/diagnostics.txt) and [Al-27](runs/audit-Al27Audit/diagnostics.txt). The BaTiO₃ test used one exchange update and checked 1,993,086 coefficients per rank. The short-cutoff audit used rq = 18, ro = 7 and `ridge=0.1`.

Independent GPU calculations varied in the last digits. In the first six pairs of [comparison.csv](comparison.csv), the SCF step counts and exchange updates agreed. The largest absolute differences were 2.75e−10 eV in total energy, 1.93e−8 eV/Å in force and 1.263e−7 kbar in stress. The remaining four rows compare repeated or alternate-solver water runs separately.

## Reproduction and data

These HSE06 runs used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–8× NVIDIA V100-SXM2-16GB, one MPI rank per GPU and one OpenMP thread per rank. Stage the [inputs](runs/) using the [shared preparation commands](../pseudopotentials_orbitals/README.md#studies-15-and-16). Use AllOrbitals for BaTiO₃ and StandardOrbitals for the other systems. All runs used `linear=atom` and Fermi–Dirac smearing of 0.02 Ry for Al or 0.002 Ry otherwise.

* `base` uses [`77f09463`](https://github.com/Stardust0831/abacus-develop/commit/77f09463d209196fcd77db8c394c963f6ed3fb9f). `final` uses the production checks in [`f40aa2c4`](https://github.com/Stardust0831/abacus-develop/commit/f40aa2c444b5eb4a1539c2aa44e45a44f3d20b7f). `candidate` labels a preliminary build used in supplementary repeats. `waterFixed` uses ScaLAPACK for the conventional SCF steps.
* `measure` and `audit` include diagnostic records in `diagnostics.txt`. The calibration build used an earlier shell threshold. Use the `final` logs for warning counts at 15%.
* Each directory includes `running_scf.log`. The `warning.log` excerpts retain k-point generation and all RI-RS warnings. A file with only the k-point line records zero RI-RS warnings.
