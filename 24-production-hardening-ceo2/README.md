# SCF convergence, virtual-band exits and CeO₂ stress

At `042b2f2c`, three single-loop Broyden calculations converged, an exhausted exchange loop reported failure, and unsupported multi-rank virtual fits exited with status 1. On distorted CeO₂, separate energy derivatives reproduce most of the 10.7 kbar difference between RI-RS and LibRI zz stresses. A native upstream build independently reproduces the LibRI shear asymmetry.

## Single-loop Broyden

Extrapolation can give the density matrix D negative eigenvalues. In the failing fits both D and the regularized Gram matrix had negative eigenvalues. [Independent Cholesky checks](eigenvalues.csv) reproduce the failure codes. For real dense Γ with `exx_separate_loop 0` the updated fit projects D to positive semidefinite form when the negative spectrum exceeds the rounding threshold. The projection clips negative eigenvalues for the fit and preserves the mixing history.

| HSE06 system | Original factorization code | Total / hybrid iterations | Last density residual | Energy (eV/cell) |
| --- | ---: | ---: | ---: | ---: |
| [O₂](runs/o2/) | 35 | 42 / 18 | 5.0619 × 10⁻¹⁰ | −864.8662285832 |
| [Si vacancy](runs/si-vacancy/) | 109 | 69 / 44 | 5.94218 × 10⁻¹⁰ | −744.1381085670 |
| [Si₈](runs/si8/) | 105 | 42 / 25 | 7.23765 × 10⁻¹⁰ | −850.4102380361 |

The [reference comparisons](broyden.csv) retain unusable controls with `usable=0`. Against converged plain mixing and separate loops requiring one final inner iteration, the maximum differences were 2.19 × 10⁻¹¹ eV, 2.09 × 10⁻⁷ eV/Å and 4.32 × 10⁻⁶ kbar. The Si vacancy required higher iteration caps. `siv_outer_energy` uses a different mixing parameter and a 10⁻⁸ eV energy criterion. It stopped earlier with larger differences, including 0.0130 kbar in stress. See the [component comparisons](components.csv).

## Two separate failure signals

[Outer-loop checks](ionic_steps.csv) compare the baseline with the revised build. At step 2 of [14 Si₈ cell steps](runs/si8-shear/scf.txt), the last inner solve still needed seven iterations after 80 EXX updates. The energy change was 2.1653 × 10⁻⁶ eV against 10⁻⁶ eV. The revised log reports `SCF IS NOT CONVERGED`. The other 13 steps passed. A [two-update cap](runs/si8-cap/scf.txt) also failed, while the [eleventh and final allowed update](runs/si8-last/scf.txt) met the threshold. Relaxation can continue with exit code zero. Inspect each electronic step.

[Virtual-band exit tests](virtual_bands.csv) use the [same input](runs/virtual/INPUT) with `RIRS_VIRTUAL_BANDS="4 8"`. The CSV gives the option suffixes after `RIRS_VIRTUAL_`. Multi-rank FIT (eight ranks) and ALPHA (four) failed before projection with exit code 1. B on eight ranks, B and B+ on four, and A and B on one returned 0 with 24, 48 and 48 spectrum lines. The original eight-rank FIT request returned 0 with no spectra.

## CeO₂ energy derivatives

The [RI-RS](runs/ce-rirs-fine/) and [LibRI](runs/ce-libri-fine/) decks use the same distorted three-atom cell, 100 Ry, Γ, fixed occupations, radial multiplier 4.2 and PCA threshold 10⁻⁵. The Ce basis includes two radial f functions. [Validation counts](ce_validation.csv) cover 109 original-grid and 61 fine-grid points per method. Of 67 wide-step points, 19 reuse fine-grid calculations. That gives 2 × (109 + 61 + 48) = **436 independent points**. [Point energies](ce_points.csv) also include 19 upstream HSE06 and 43 PBE controls.

| zz (kbar) | Analytic | Five-point h | Five-point h/2 | Analytic minus half-step |
| --- | ---: | ---: | ---: | ---: |
| RI-RS | −3171.376307 | −3171.702052 | −3171.703329 | +0.327022 |
| LibRI | −3160.711578 | −3161.139260 | −3161.020677 | +0.309099 |
| RI-RS minus LibRI | −10.664729 | −10.562792 | −10.682652 | +0.017922 |
| [Upstream LibRI](runs/ce-native/) | −3160.711490 | −3161.139250 | −3161.020687 | +0.309198 |

The table uses the wide step on the 80³ grid. [Both methods](ce_delta.csv) retain a common residual. [PBE](runs/ce-pbe/) gives −0.00144 kbar at the half-step. Its functional and density differ. A separate [fixed-D exchange test](fixed_D_derivatives.csv) checks four forces and five stress components against exchange-only energies. Maximum errors across both steps were below 1.39 × 10⁻⁷ eV/Å and 2.48 × 10⁻⁵ kbar. This check cannot rank the two fits against the complete-basis limit.

### Native shear

In the wide-step LibRI run, xy and yx were −8.020499 and −11.460077 kbar. Their half-step energy derivatives differed by less than 0.00002 kbar. In the original grid [stress decomposition](stress_terms_kbar.csv), upstream CPU LibRI gave xy − yx = 3.432982 and yz − zy = 3.575305 kbar. Removing EXX leaves at most 10⁻¹⁰ kbar of asymmetry. The corresponding RI-RS tensor was symmetric. Independent upstream symmetric xy gave −9.740231 analytically and −7.913136 kbar numerically.

### Reading the energy points

[Derivative rows](ce_derivatives.csv) identify RI-RS as `cer` and LibRI as `cel`. `hse` and `pbe` denote upstream controls. `F1x` moves Ce along x. `Sij` adds strain times coordinate i to coordinate j at fixed fractional positions. `Hij` splits that strain equally across ij and ji and compares with the mean analytic shear. The fixed-D raw tensor uses the transposed index before assembly.

Use the [five-point rule](../ACCURACY_VALIDATION.md#three-independent-reference-checks) with `E_±1` at ±h/2, `E_±2` at ±h and `E_±4` at ±2h. Energies are in eV and force columns in eV/Å. The volume is 40.1204033622 Å³. To match ABACUS stress units exactly, use (4.35974394 × 10⁻¹⁸ / 2) × 10²² / 13.605698 as the pressure conversion factor. `fd` uses 45×48×48 and `fine` uses 80³, both with 0.002 Å displacements and 0.0006 strain. `wide` uses 0.008 Å and 0.0024 on 80³.

Open-SAI tests used one OpenMP and BLAS thread per rank. Independent CPU controls used upstream `0dc492bf` with `genelpa`. The [selected decks](runs/) expect the [named potential and orbital files](basis.csv) in the run directory. The site Ce files are identified by digest and are outside this archive. Log excerpts preserve the SCF markers and stress tensors. The derivative tables support offline checks without the diagnostic executable.
