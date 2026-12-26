# Accuracy validation for variational RI-RS in ABACUS

## Executive summary and capability boundaries

**Dense HSE06 is best supported for the tested near-integer occupations.** In the same numerical atomic orbitals (NAOs), converged RI-RS energies differ from direct four-center exchange by +0.111710 to +0.272867 meV/atom on three Γ cells. On GaAs and MoS₂ the four-center check covers only the first exchange evaluation on fixed PBE orbitals.

In study 15, both methods converged for 22 of 25 dense pairs across 18 structures. None met every screening criterion. Several native references have large derivative errors. The comparisons below identify the reference, the observable and the electronic state separately.

| Boundary | Implication |
| --- | --- |
| Stress | Water-24 xy differs from the five-point derivative by −1.590674 kbar. Check shear independently before variable-cell work. |
| Spin and symmetry | The audited RI-RS build rejected [`nspin=4`](15-diverse-systems-audit/runs/H2O-spin4/INPUT) and [`symmetry=1`](15-diverse-systems-audit/runs/H2O-sym/INPUT). Collinear spin has separate tests. |
| Metals | Ag has a 3.896 meV occupied outlier at 6³. The virtual projection rejects fractional occupations in Al. Ag results are raw SCF spectra. |
| Local fit | Use real Γ and check coverage, boundary weight and PCG convergence. No Ag-32 pair converged. At 10 bohr the Gaussian fit had nonpositive curvature. |

## Physical systems and parameter provenance

Use the archived revision for historical runs. The [version and build guide](README.md) explains changes to the plugin, folding and input switches. The [basis manifest](pseudopotentials_orbitals/files.csv) and [staging guide](pseudopotentials_orbitals/README.md) identify the exact files and archive variants.

The numbered studies use SG15 ONCV PBE potentials. BTO denotes BaTiO₃ with 10 bohr DZP orbitals. Study 04 has distinct Ti and O files with the same names. Si8 denotes the 8 bohr Si TZDP basis here, MgO8 the 8 bohr Mg and O files from ABACUS tests. Standard means the element-specific StandardOrbitals V2.0 files listed in STRU. PW uses the same potentials without NAOs.

Cutoffs and smearing widths are in Ry. FD here means Fermi–Dirac, G Gaussian, MP Methfessel–Paxton. A dash means the deck omits that setting. P marks a converged, production-like workload for the specified observable. M marks a method check, diagnostic or limit test. Both require independent convergence tests for a new system.

| Study | Use | Systems | NAO | ecutwfc | k mesh | Smearing | symmetry |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | M | BTO-40 | BTO | 100 | Γ | — | −1 |
| 02 | M | BTO-40, 135 | BTO | 100 / 100.012 | Γ | — / σ 0.0005 | −1 |
| 03 | P | BTO-135, 320, 500 | BTO | 100 | Γ | — | −1 |
| 04 | M | Si₂, BTO-5 | Si8, BTO (04) | 100 | 2³, 3³, 4³ | G 0.002 | −1 |
| 05 | M | Si₈, MgO₈, BTO-5 | Si8, MgO8, BTO | 100 | Γ | fixed | −1 |
| 06 | M | BTO (01, 03) | BTO | 100 | Γ | — | −1 |
| 07 | M | Si₂ / MgO₈ | Si 6 bohr / MgO8 | 45 / 100 | Γ | G 0.002 / fixed | −1 |
| 08 | M | 05 + BTO-40, 135 | Si8, MgO8, BTO | 100 | Γ | fixed / — | −1 |
| 09 | M | Si₈, MgO₈, BTO-5, 40, 135 | Si8, MgO8, BTO | 100 | Γ, 2×1×1 | fixed / — | −1 |
| 10 | P | BTO-40, 135, 320 | BTO | 100 | Γ | — | −1 |
| 11 | P/M | BTO-40, 135, 320 | BTO | 100 | Γ | — | −1 |
| 12 | P/M | BTO-5, 40, 135 | BTO | 100 | 2³, 3³ | — | −1 |
| 13 | P/M | BTO-40–1000 | BTO | 100 | Γ | — | −1 |
| 14 | M | Si₂, Si₈, MgO₈, BTO-5, 40 | Si8, MgO8, BTO | 100 | Γ, 2³, 3³ | fixed | −1 |
| 15 | M | 18 structures below | Standard | 100 | Γ, 2³, 3³, 3×3×1, 4×1×1 | FD 0.002 / 0.02, fixed | −1 / 1† |
| 16 | M | GaAs, MoS₂, ZnO, h-BN, SiV, chain, water, BTO | Standard, BTO | 100 | Γ, 2³, 3³, 3×3×1, 4×1×1 | FD 0.002, fixed | −1 |
| 17 | M | Water-24, CO₂, GaAs, MoS₂, H₂O | Standard / PW | 100 / 100, 130, 160, 200 | Γ, 2³, 3×3×1 | FD 0.002, fixed | −1 |
| 18 | M | O₂, SiV-15, GaAs-16, Al | Standard | 100 | Γ, 3³ | FD 0.002 / 0.02, fixed | −1 |
| 19 | M | BTO-135, GaAs-16, Al, water | BTO, Standard | 100 | Γ | FD 0.002 / 0.02 | −1 |
| 20 | M | Ag₁, Ag₃₂ | Standard 7 bohr | 100 | 4³, 6³, Γ | G, FD, MP 0.015 / MP 0.07 | 0 |

† Rejection probe only. Meshes and widths are the union over each suite. Legacy studies 01–08 predate the integrated driver. Studies 15 and 20 used 327b4bee for RI-RS. Study 17 used e51fc1eb against 22aecb9c. Studies 18 and 19 include 77f09463 and f40aa2c4 respectively. The 3³ BTO-135 and 720/1000-atom capacity runs ended early.

## Three independent reference checks

1. **Same-NAO four-center exchange.** FFT–Poisson integration evaluates orbital products directly. Scale 0 removes the auxiliary fit while retaining the orbital basis and finite grid. Global RI-V (Scale 1) isolates the auxiliary basis. Γ total energies require independent SCFs. Fixed-orbital exchange probes the operator only.
2. **Extended-range LibRI and plane waves.** L uses the native defaults, U removes screening, X and Y also set `exx_ccp_rmesh_times` to 4.2 and 5.5 at PCA 1e−4. The independent 200 Ry PW comparison subtracts PBE from HSE06 within each basis first. Absolute LCAO and PW energies include different basis errors.
3. **Five-point finite differences.** For four independently converged displacements, D₅ = [E(−2h) − 8E(−h) + 8E(h) − E(2h)] / (12h). Use −1000 D₅ for force in meV/Å and −1602.176634 D₅/V for stress in kbar with V in Å³. Each method differentiates its own energy. Report analytic minus numerical.

## Four-center and PW results

Study 17 uses 151 converged runs and 12 fixed-orbital projections. R denotes RI-RS and G global RI-V. The first table reports HSE06 exchange on initial PBE orbitals including the 25% fraction. All errors are signed meV/atom relative to four-center exchange. [TABLES.md](17-four-center-referee/TABLES.md) · [global_ri.csv](17-four-center-referee/global_ri.csv) · [check_attribution.py](17-four-center-referee/check_attribution.py)

| System | Exact Exx (eV/cell) | L | X | G | R |
| --- | ---: | ---: | ---: | ---: | ---: |
| Water-24 | −198.65776116 | +24.8968 | −0.9051 | +0.1629 | +0.1640 |
| CO₂-12 | −207.74254040 | +46.7171 | −3.9851 | +0.2525 | +0.2647 |
| GaAs | −49.23100578 | +21.7764 | +5.4229 | +0.0925 | +0.5596 |
| MoS₂ | −65.47943753 | +58.8504 | +6.0609 | +0.4613 | +0.5324 |
| H₂O | −23.51725398 | +0.9763 | +0.8734 | +0.1116 | +0.1112 |

Self-consistent total-energy errors in meV/atom use the finer Γ mesh. The first difference checks the FFT resolution.

| System | FFT sides | Coarse − fine | L | X | G | R |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Water-24 | 84 / 96 | +0.000017 | +24.715844 | -0.961950 | +0.164524 | +0.165415 |
| CO₂-12 | 84 / 108 | +0.000025 | +46.501338 | -4.191919 | +0.260217 | +0.272867 |
| H₂O | 144 / 180 | +0.000023 | +0.988645 | +0.885873 | +0.112168 | +0.111710 |

Increasing the radial range from 1.5 to 4.2 shifts four condensed systems by 17.47–53.02 meV/atom after screening is disabled. The 4.2 to 5.5 changes are below 0.00064 meV/atom. The last four columns give the largest component errors in the HSE06 − PBE shift against PW at 200 Ry. Water stress improves while its force error grows.

| System | X − U (meV/atom) | Y − X (meV/atom) | L force (eV/Å) | R force (eV/Å) | L stress (kbar) | R stress (kbar) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Water-24 | -25.677794 | -0.000634 | 0.02716 | 0.04804 | 13.80372 | 1.29536 |
| CO₂-12 | -50.693257 | -0.000172 | 0.05399 | 0.05199 | 17.09598 | 2.20968 |
| GaAs | -17.465264 | -0.000077 | 0.00015 | 0.00015 | 14.51127 | 9.07769 |
| MoS₂ | -53.023863 | -0.000008 | 0.00288 | 0.00273 | 5.19421 | 0.49763 |
| H₂O | -0.102772 | -0.000030 | 0.04834 | 0.05019 | 0.02457 | 0.02575 |

## 18 structures and 25 dense pairs

Study 15 compared RI-RS at 327b4bee with native LibRI at 22aecb9c. Energy is RI-RS minus LibRI in meV/atom. Force and stress are maximum absolute Cartesian component differences in meV/Å and kbar. Blank observables are unavailable. An exhausted outer loop invalidates the comparison. The anomalous LiH HF reference reported about −46,103 eV of exchange and is excluded from accuracy claims. [summary.csv](15-diverse-systems-audit/summary.csv) · [components.csv](15-diverse-systems-audit/components.csv) · [runs.csv](15-diverse-systems-audit/runs.csv)

| System | XC | k | Spin | ΔE | max ΔF | max Δσ | SCF |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| NaCl | HSE06 | 2×2×2 | 1 | −12.5355 | 0.2087 | 3.6385 | converged |
| ZnO | HSE06 | 2×2×2 | 1 | −26.8880 | 1.2269 | 15.2986 | converged |
| Si | PBE0 | 2×2×2 | 1 | −10.4551 | 6.7207 | 1744.9221 | converged |
| MoS₂ | HSE06 | 3×3×1 | 1 | −58.7295 | 1.7608 | 5.6918 | converged |
| h-BN | PBE0 | 3×3×1 | 1 | −4.5824 | 0.0043 | 437.7891 | converged |
| Polyacetylene | HSE06 | 4×1×1 | 1 | −6.7244 | 2.9246 | — | converged |
| NiO | HSE06 | 2×2×2 | 2 | −42.6486 | 0.0200 | 40.4793 | converged |
| Fe | HSE06 | 3×3×3 | 2 | −9.6913 | 0.0000 | 4.3522 | converged |
| O₂ | HSE06 | Γ | 2 | −0.0271 | 5.1021 | — | converged |
| GaAs | HSE06 | 2×2×2 | 1 | −23.0572 | 0.0004 | 5.4337 | converged |
| GaAs Γ | HSE06 | Γ | 1 | — | — | — | both capped |
| GaAs-16 | HSE06 | Γ | 1 | −23.0572 | 0.0023 | 5.4335 | converged |
| MoS₂-27 | HSE06 | Γ | 1 | −58.7290 | 1.8180 | 5.6921 | converged |
| SiV-15 | HSE06 | Γ | 2 | — | — | — | both capped |
| Water-24 | HSE06 | Γ | 1 | −24.5504 | 31.3713 | 13.6282 | converged |
| CO₂-12 | HSE06 | Γ | 1 | −46.2285 | 1.9959 | 19.3055 | converged |
| Al | HSE06 | 3×3×3 | 1 | −34.4512 | 0.0000 | 9.5276 | converged |
| Water-24 | PBE0 | Γ | 1 | +0.1290 | 17.5991 | 2854.8522 | converged |
| CO₂-12 | PBE0 | Γ | 1 | +1.2286 | 7.6471 | 5988.1680 | converged |
| Al | PBE0 | 3×3×3 | 1 | −13.7234 | 0.0000 | 3735.7316 | converged |
| LiH | HSE06 | 2×2×2 | 1 | — | — | — | ref. capped |
| LiH | HF | 2×2×2 | 1 | — | — | — | suspect ref. |
| H₂O | HSE06 | Γ | 1 | −0.8769 | 1.8584 | — | converged |
| H₂O | HF | Γ | 1 | −2.7394 | 55.1658 | — | converged |
| H₂O | PBE0 | Γ | 1 | −0.6497 | 13.8790 | — | converged |

The 22 converged pairs include 14/17 HSE06, 6/6 PBE0 and 2/2 HF. The combined screen gave 0 passes, 5 warnings and 20 failures. A difference against native LibRI is a method comparison. The Si PBE0 stress below shows why that difference alone cannot establish the source of error.

## Independent five-point derivatives

Study 15 supplies the first six rows. The last is a separate dense HSE06 check at e51fc1eb on the same 24-atom water snapshot. Force steps are in Å, strain steps dimensionless. The water box contains eight molecules from a larger snapshot without re-equilibration. [check_fd.py](validation/check_fd.py) · [water-fd.csv](validation/water-fd.csv)

| Case | Component | h | Analytic | Five-point | Residual | Unit |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| NaCl-dense | atom2_x | 0.004 | −71.015505 | −70.810056 | −0.205450 | meV/Å |
| NaCl-dense | xy | 0.001 | −5.445293 | −5.336675 | −0.108618 | kbar |
| MoS2-dense | atom2_z | 0.004 | −154.464702 | −153.723910 | −0.740792 | meV/Å |
| water-dense | atom9_x | 0.004 | 169.120825 | 169.418956 | −0.298131 | meV/Å |
| Si-libri | xx | 0.001 | −1643.104467 | 99.198005 | −1742.302472 | kbar |
| Si-dense | xx | 0.001 | 98.009225 | 98.009813 | −0.000588 | kbar |
| Water-24 | xy | 0.001 | 3.293880 | 4.884554 | −1.590674 | kbar |

For water xy, holding the interpolation reference fixed still gives −1.590667 kbar. This leaves a common shear discrepancy. The displaced calculations use independent SCFs. [−2h](validation/water-xy/minus2/running_scf.log) · [−h](validation/water-xy/minus1/running_scf.log) · [0](validation/water-xy/center/running_scf.log) · [+h](validation/water-xy/plus1/running_scf.log) · [+2h](validation/water-xy/plus2/running_scf.log) · [STRU](validation/water-xy/center/STRU)

## Metallic fcc Ag and signed occupations

HSE06 at 4.085 Å, 19 electrons per atom, 24 bands, 100/400 Ry, α = 6. Compare the same mesh and width against LibRI at PCA 1e−6, C/V 1e−7, DM 1e−8 and radial multiplier 1.5. F includes electronic entropy. ΔP is the trace difference divided by three. The stress maximum covers all nine entries. [comparisons.csv](20-metal-ag-smearing/tables/comparisons.csv) · [stress.csv](20-metal-ag-smearing/tables/stress.csv) · [smearing.csv](20-metal-ag-smearing/tables/smearing.csv)

| Mesh | Smearing | σ (Ry) | ΔF (meV/atom) | ΔEXX (meV/atom) | ΔEF (meV) | ΔP (kbar) | max Δσ (kbar) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4³ | GAUSSIAN | 0.015 | −28.587632 | −28.004291 | −0.064462 | −11.320526 | 11.330411 |
| 6³ | GAUSSIAN | 0.015 | −0.683806 | −0.114769 | −0.723707 | +0.080187 | 0.085569 |
| 4³ | FD | 0.015 | −28.581066 | −27.993874 | −0.275397 | −11.328166 | 11.338140 |
| 4³ | MP | 0.015 | −28.587632 | −28.004291 | −0.064462 | −11.320526 | 11.330013 |
| 4³ | MP | 0.070 | −28.647881 | −27.987973 | −0.063731 | −11.369724 | 11.379624 |

Match sorted eigenvalues at each k. Use the LibRI single-spin occupation f > 1e−6 and subtract each run’s own Fermi energy. In the Gaussian runs the 4³ maximum / RMS is 5.488 / 3.649 meV over 631 occupied samples. At 6³ it is 3.896 / 0.222 over 2,061. Only Γ band 5 exceeds 2 meV. The ±3 eV window has 109 samples with a 1.105 meV maximum. Over all 24 bands the raw maximum reaches 1.429 eV. [bands.csv](20-metal-ag-smearing/tables/bands.csv) · [band_stats.csv](20-metal-ag-smearing/tables/band_stats.csv)

For MP at 0.015 and 0.07 Ry the RI-RS minima f were −3.8808e−13 and −0.0164443. A total of 7 samples fell below −1e−8 in the wide run. Both runs converged. On Ag-32 the dense outer loop stopped at 3.50069e−5 eV against 1e−7. At 18 and 24 bohr all 1,024 ordered pairs survived and PCG missed tolerance at 256 steps. At 10 bohr 896 pairs survived and PCG stopped at step 9. All 14 attempts are diagnostic. [gamma_status.csv](20-metal-ag-smearing/tables/gamma_status.csv) · [stdout.log](20-metal-ag-smearing/runs/1_gaussian_rl10/stdout.log)

## Virtual bands, spin and GPU layout

B projects exchange into a virtual subspace after SCF. B+ adds a residual correction. Study 14 compares Γ levels with same-NAO four-center HSE06. All errors below are in meV. The last column is the maximum absolute error among the lowest eight empty levels.

| Cell | SCF ΔVBM | SCF ΔCBM | B+ ΔCBM | B+ Δgap | B+ max 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Si₈ | −0.035 | +48.456 | +0.0020 | +0.037 | 0.012 |
| MgO₈ | +0.169 | +78.131 | +0.0134 | −0.156 | 0.039 |
| BTO-5 | +0.110 | +19.084 | +0.0076 | −0.102 | 0.018 |

Triplet O₂ gap errors relative to spin-specific native LibRI in meV. For SiV-15 both spins returned six virtual levels on four GPUs after 164 outer updates. Its independent reference gap is unavailable. [virtual_stdout.txt](18-virtual-bands-generalized/runs/O2-wide/virtual_stdout.txt) · [virtual_error.txt](18-virtual-bands-generalized/runs/Al-virtual/virtual_error.txt)

| Spin | Occupied | SCF | B+ 6 | B+ 10 | B+ 19 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ↑ | 7 | +866.641 | +42.691 | +12.362 | −2.205 |
| ↓ | 5 | +445.930 | +1.047 | +0.671 | +0.141 |

GaAs-16 has 304 NAOs and 84 physical bands. Study 16 recovered the 304-band control gaps to within 1.95e−13 eV. Study 18 compared four GPUs with one. Windows expanded from 6/10 to 8/11 near degeneracies. Entries are maximum absolute differences in eV.

| Occupations | Same-state level | Independent gap | Independent level | Repeat gap |
| --- | ---: | ---: | ---: | ---: |
| Fixed | 2.2e−14 | 7.22e−13 | 5.142e−12 | 7.65e−13 |
| FD 0.002 Ry | 2.8e−14 | 8.66e−13 | 5.527e−12 | 6.93e−13 |

## Direct quadrature after removing subcell folding

The supplemental [direct comparison](validation/direct.csv) compares 4bb49d14 with direct center distribution on 16 V100s. Dense results use cb51a306. The local CsPbI₃ and BTO comparisons use 4cc365f and a72842d respectively. Grid times are medians of the slowest rank in matched updates. Wall times cover one run each. Energy and force differences are absolute. Stress was disabled.

| Cell | Mode / loop | Grid old → new (s) | Wall old → new (s) | ΔE (eV) | Max ΔF (eV/Å) |
| --- | --- | ---: | ---: | ---: | ---: |
| BTO-135 | dense / 1 | 7.48 → 63.45 | 522.25 → 1697.18 | 0E-10 | 5.12469206E-10 |
| BTO-40 | dense / 1 | 8.34 → 2.67 | 399.30 → 252.66 | 0E-10 | 4.36904054E-10 |
| CsPbI₃-90 | dense / 0 | 772.10 → 83.58 | — → 3897.40 | — | — |
| CsPbI₃-90 | dense / 1 | 753.82 → 86.66 | — → 2636.95 | — | — |
| BTO-135 | linear / 1 | 7.91 → 7.77 | 461.92 → 515.44 | 1E-10 | 7.7134501E-11 |
| CsPbI₃-90 | linear / 0 | 3.05 → 3.05 | 655.26 → 563.60 | 1E-10 | 5.3327199E-11 |

Direct dense quadrature improved distorted BTO-40 but cost 3.25× the original wall time on ordered BTO-135. The two original CsPbI₃-90 dense runs ended before forces. Their grid comparisons cover four forward and three reverse updates. Final accuracy and end-to-end speedup remain unknown. The supplemental CsPbI₃ inputs used fully relativistic ONCV PBE Cs/Pb 1.0 and I 1.1 with spin–orbit off, 10/7/7 bohr orbitals, 100 Ry, Γ, FD 0.02 Ry and symmetry −1.

## Local fitting and scaling

Study 13 compares the earlier local implementation with its own dense control, using the charge-file starts. Differences are local minus dense. Force and stress give maximum / RMS component errors. Wall times include forces and stress.

| BTO atoms | ΔE (meV/atom) | Force (meV/Å) | Stress (kbar) | Wall dense → local (s) | Host RSS (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 135 | 1.4702 | 0.6506 / 0.1517 | 0.3614 / 0.2078 | 642.2 → 739.9 | 42.24 → 43.09 |
| 320 | 1.4685 | 0.5581 / 0.1369 | 0.3672 / 0.2107 | 2889.3 → 3105.5 | 65.45 → 50.74 |
| 500 | 1.4655 | 0.6141 / 0.1311 | 0.3614 / 0.2079 | 6134.6 → 6017.9 | 118.07 → 73.49 |

Study 16’s Chebyshev restart brought the first PCG residual below 1e−7 for water-24, MoS₂-27, GaAs-16, SiV-15 and BTO-135 after 152, 81, 123, 111 and 142 steps. Local energy shifts were +0.2118 to +1.9872 meV/atom. The additional operator applications matter for timing. Study 19 warns at 70% full-center coverage, occupations strictly between 0.01 and 0.99 or 15% outer-shell weight. These are diagnostics. The measured series does not establish a universal linear regime.

## Earlier controls and numerical regressions

| Study | Control | Result |
| --- | --- | --- |
| 01 | BTO-40, 60×974 vs LibRI | +1.255 meV/cell distortion, max force 0.002819 eV/Å |
| 02 | BTO-40 central differences, h = 0.0001 | xx / xy 0.08563 / 0.01118 kbar |
| 03 | 135 and 320 atoms, two eigensolvers | Force agreement to 1e−10 eV/Å |
| 04 | Si₂ 2³ / 3³ / 4³, fine grids | Max force 0.000895 / 0.001748 / 0.001904 eV/Å |
| 05, 08 | Selected Si₈, MgO₈ and BTO-5 forces | Equal radii + tail vs Scale 0, max 0.40467 meV/Å frozen and 0.69799 meV/Å self-consistent |
| 06 | Atom-block screening | A sparse pattern can lose positive definiteness |
| 07 | MPI grid vs one GPU | ≤ 4.4e−8 eV/Å, ≤ 2.7e−6 kbar |
| 09 | γ = 0.45 vs 48 bohr tail | ≤ 6.2e−9 eV, ≤ 2.4e−6 meV/Å, ≤ 1.1e−6 kbar |
| 10, 11 | Eight fixed-state Γ derivative pairs | ≤ 6.2e−11 eV/Å, ≤ 1.1e−9 kbar |
| 12 | 12 multi-k SCF pairs | 9/12 stress within 1e−8 kbar, max 5.1e−8 kbar |

## Reproducibility index

Counts are local to each numbered directory. One deck means INPUT, STRU and KPT in the same folder. The links open one representative set and its recorded output where available. Studies 06 and 08 reuse earlier decks. A CSV can contain reduced quantities rather than the complete SCF trajectory. The five supplemental water decks are separate.

The shared preparer stages cold starts only. It does not run ABACUS. “Environment” sets historical variables. Offline checks recompute specific observables. Only study 20 includes its own complete build and run scripts. Legacy plugins, special reference evaluators, restart states and diagnostic builds may be needed to repeat historical calculations.

Of 454 archived decks, 453 staged successfully in fresh directories. The [BTO-1000](13-linear-scaling-on/shared-node/bto1000/INPUT) restart needs an unarchived charge file. The 411 SCF logs include failed and partial calculations. There are 165 CSV files. These counts exclude the separate water and direct checks.

| Study README | Scripts | Decks / logs / CSV | Representative input | Output | Tables |
| --- | --- | --- | --- | --- | --- |
| [01-bto40-grid-accuracy](01-bto40-grid-accuracy/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 3 / 0 / 5 | [INPUT](01-bto40-grid-accuracy/distorted/INPUT) · [STRU](01-bto40-grid-accuracy/distorted/STRU) · [KPT](01-bto40-grid-accuracy/distorted/KPT) | No log | [grid.csv](01-bto40-grid-accuracy/grid.csv) · [forces.csv](01-bto40-grid-accuracy/forces.csv) |
| [02-bto40-stress-polaron](02-bto40-stress-polaron/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 9 / 0 / 8 | [INPUT](02-bto40-stress-polaron/strain/center/INPUT) · [STRU](02-bto40-stress-polaron/strain/center/STRU) · [KPT](02-bto40-stress-polaron/strain/center/KPT) | No log | [stress_raw.csv](02-bto40-stress-polaron/stress_raw.csv) · [charged_summary.csv](02-bto40-stress-polaron/charged_summary.csv) |
| [03-bto-scale-135-320-500](03-bto-scale-135-320-500/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 6 / 0 / 6 | [INPUT](03-bto-scale-135-320-500/BTO135/distorted/INPUT) · [STRU](03-bto-scale-135-320-500/BTO135/distorted/STRU) · [KPT](03-bto-scale-135-320-500/BTO135/distorted/KPT) | No log | [cuSOLVERMp.csv](03-bto-scale-135-320-500/cuSOLVERMp.csv) |
| [04-kpoints-si-bto5](04-kpoints-si-bto5/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 11 / 0 / 6 | [INPUT](04-kpoints-si-bto5/Si-k2/center/INPUT) · [STRU](04-kpoints-si-bto5/Si-k2/center/STRU) · [KPT](04-kpoints-si-bto5/Si-k2/center/KPT) | No log | [fd.csv](04-kpoints-si-bto5/round-1/fd.csv) · [forces.csv](04-kpoints-si-bto5/round-2/forces.csv) |
| [05-nao-force-waterfall](05-nao-force-waterfall/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 3 / 0 / 3 | [INPUT](05-nao-force-waterfall/inputs/mgo/INPUT) · [STRU](05-nao-force-waterfall/inputs/mgo/STRU) · [KPT](05-nao-force-waterfall/inputs/mgo/KPT) | No log | [displacements.csv](05-nao-force-waterfall/displacements.csv) · [references.csv](05-nao-force-waterfall/references.csv) |
| [06-block-sparsity](06-block-sparsity/README.md) | Shared [01](01-bto40-grid-accuracy/README.md) | 0 / 0 / 4 | [INPUT](01-bto40-grid-accuracy/distorted/INPUT) · [STRU](01-bto40-grid-accuracy/distorted/STRU) · [KPT](01-bto40-grid-accuracy/distorted/KPT) | No log | [acceptance.csv](06-block-sparsity/acceptance.csv) · [screening.csv](06-block-sparsity/screening.csv) |
| [07-mpi-grids](07-mpi-grids/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 2 / 0 / 7 | [INPUT](07-mpi-grids/inputs/si2/INPUT) · [STRU](07-mpi-grids/inputs/si2/STRU) · [KPT](07-mpi-grids/inputs/si2/KPT) | No log | [errors.csv](07-mpi-grids/grids/errors.csv) · [integration.csv](07-mpi-grids/integration.csv) |
| [08-quadrature-tail](08-quadrature-tail/README.md) | Shared [05](05-nao-force-waterfall/README.md) | 0 / 0 / 8 | [INPUT](05-nao-force-waterfall/inputs/mgo/INPUT) · [STRU](05-nao-force-waterfall/inputs/mgo/STRU) · [KPT](05-nao-force-waterfall/inputs/mgo/KPT) | No log | [forces.csv](08-quadrature-tail/forces.csv) · [mgo_frozen_fd.csv](08-quadrature-tail/mgo_frozen_fd.csv) |
| [09-gamma-split](09-gamma-split/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 7 / 7 / 4 | [INPUT](09-gamma-split/runs/bto5-pbe0-2x1x1/INPUT) · [STRU](09-gamma-split/runs/bto5-pbe0-2x1x1/STRU) · [KPT](09-gamma-split/runs/bto5-pbe0-2x1x1/KPT) | [running_scf.log](09-gamma-split/runs/bto5-pbe0-2x1x1/running_scf.log) | [five_point.csv](09-gamma-split/five_point.csv) · [comparisons.csv](09-gamma-split/comparisons.csv) |
| [10-force-stress-scaling](10-force-stress-scaling/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 5 / 5 / 4 | [INPUT](10-force-stress-scaling/runs/bto40-hse06-p1202/INPUT) · [STRU](10-force-stress-scaling/runs/bto40-hse06-p1202/STRU) · [KPT](10-force-stress-scaling/runs/bto40-hse06-p1202/KPT) | [running_scf.log](10-force-stress-scaling/runs/bto40-hse06-p1202/running_scf.log) | [quick_benchmark.csv](10-force-stress-scaling/quick_benchmark.csv) · [components.csv](10-force-stress-scaling/components.csv) |
| [11-force-stress-gpu](11-force-stress-gpu/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 3 / 3 / 3 | [INPUT](11-force-stress-gpu/runs/bto40-hse06-gpu/INPUT) · [STRU](11-force-stress-gpu/runs/bto40-hse06-gpu/STRU) · [KPT](11-force-stress-gpu/runs/bto40-hse06-gpu/KPT) | [running_scf.log](11-force-stress-gpu/runs/bto40-hse06-gpu/running_scf.log) | [accuracy.csv](11-force-stress-gpu/accuracy.csv) · [timings.csv](11-force-stress-gpu/timings.csv) |
| [12-multik-distributed-qgroup](12-multik-distributed-qgroup/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 6 / 6 / 4 | [INPUT](12-multik-distributed-qgroup/runs/bto135-hse06-2x2x2/INPUT) · [STRU](12-multik-distributed-qgroup/runs/bto135-hse06-2x2x2/STRU) · [KPT](12-multik-distributed-qgroup/runs/bto135-hse06-2x2x2/KPT) | [running_scf.log](12-multik-distributed-qgroup/runs/bto135-hse06-2x2x2/running_scf.log) | [paired_accuracy.csv](12-multik-distributed-qgroup/paired_accuracy.csv) · [q_groups.csv](12-multik-distributed-qgroup/q_groups.csv) |
| [13-linear-scaling-on](13-linear-scaling-on/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) · [env.sh](13-linear-scaling-on/inputs/env.sh) (environment) | 13 / 4 / 34 | [INPUT](13-linear-scaling-on/inputs/bto135/INPUT) · [STRU](13-linear-scaling-on/inputs/bto135/STRU) · [KPT](13-linear-scaling-on/inputs/bto135/KPT) | [running_scf.log](13-linear-scaling-on/outputs/bto135/running_scf.log) | [stress_scaling_summary.csv](13-linear-scaling-on/stress_scaling_summary.csv) · [bto40_strain_fd.csv](13-linear-scaling-on/bto40_strain_fd.csv) |
| [14-bandgap-virtual-bands](14-bandgap-virtual-bands/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 9 / 9 / 5 | [INPUT](14-bandgap-virtual-bands/runs/si8_hse/INPUT) · [STRU](14-bandgap-virtual-bands/runs/si8_hse/STRU) · [KPT](14-bandgap-virtual-bands/runs/si8_hse/KPT) | [running_scf.log](14-bandgap-virtual-bands/runs/si8_hse/running_scf.log) | [scale0_bandgap_summary.csv](14-bandgap-virtual-bands/scale0_bandgap_summary.csv) · [virtual_bands_key_results.csv](14-bandgap-virtual-bands/virtual_bands_key_results.csv) |
| [15-diverse-systems-audit](15-diverse-systems-audit/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) · [check_fd.py](validation/check_fd.py) | 102 / 102 / 8 | [INPUT](15-diverse-systems-audit/runs/water-dense/INPUT) · [STRU](15-diverse-systems-audit/runs/water-dense/STRU) · [KPT](15-diverse-systems-audit/runs/water-dense/KPT) | [running_scf.log](15-diverse-systems-audit/runs/water-dense/running_scf.log) | [summary.csv](15-diverse-systems-audit/summary.csv) · [fd_checks.csv](15-diverse-systems-audit/fd_checks.csv) |
| [16-rirs-audit-fixes](16-rirs-audit-fixes/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 53 / 53 / 7 | [INPUT](16-rirs-audit-fixes/runs/water-linear/cheb/INPUT) · [STRU](16-rirs-audit-fixes/runs/water-linear/cheb/STRU) · [KPT](16-rirs-audit-fixes/runs/water-linear/cheb/KPT) | [running_scf.log](16-rirs-audit-fixes/runs/water-linear/cheb/running_scf.log) | [comparison.csv](16-rirs-audit-fixes/comparison.csv) · [pcg.csv](16-rirs-audit-fixes/pcg.csv) |
| [17-four-center-referee](17-four-center-referee/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) · [check_attribution.py](17-four-center-referee/check_attribution.py) | 151 / 151 / 4 | [INPUT](17-four-center-referee/runs/water-hse-exact96/INPUT) · [STRU](17-four-center-referee/runs/water-hse-exact96/STRU) · [KPT](17-four-center-referee/runs/water-hse-exact96/KPT) | [running_scf.log](17-four-center-referee/runs/water-hse-exact96/running_scf.log) | [summary.csv](17-four-center-referee/summary.csv) · [four_center.csv](17-four-center-referee/four_center.csv) · [attribution.csv](17-four-center-referee/attribution.csv) |
| [18-virtual-bands-generalized](18-virtual-bands-generalized/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 14 / 14 / 4 | [INPUT](18-virtual-bands-generalized/runs/O2-wide/INPUT) · [STRU](18-virtual-bands-generalized/runs/O2-wide/STRU) · [KPT](18-virtual-bands-generalized/runs/O2-wide/KPT) | [running_scf.log](18-virtual-bands-generalized/runs/O2-wide/running_scf.log) | [virtual_bands.csv](18-virtual-bands-generalized/virtual_bands.csv) · [replay.csv](18-virtual-bands-generalized/replay.csv) |
| [19-linear-self-check-probes](19-linear-self-check-probes/README.md) | [prepare.py](pseudopotentials_orbitals/prepare.py) | 33 / 33 / 2 | [INPUT](19-linear-self-check-probes/runs/final-Al27/INPUT) · [STRU](19-linear-self-check-probes/runs/final-Al27/STRU) · [KPT](19-linear-self-check-probes/runs/final-Al27/KPT) | [running_scf.log](19-linear-self-check-probes/runs/final-Al27/running_scf.log) · [warning.log](19-linear-self-check-probes/runs/final-Al27/warning.log) | [runs.csv](19-linear-self-check-probes/runs.csv) · [comparison.csv](19-linear-self-check-probes/comparison.csv) |
| [20-metal-ag-smearing](20-metal-ag-smearing/README.md) | [run.sh](20-metal-ag-smearing/scripts/run.sh) · [verify.py](20-metal-ag-smearing/scripts/verify.py) | 24 / 24 / 39 | [INPUT](20-metal-ag-smearing/runs/6_gaussian_rs/INPUT) · [STRU](20-metal-ag-smearing/runs/6_gaussian_rs/STRU) · [KPT](20-metal-ag-smearing/runs/6_gaussian_rs/KPT) | [running_scf.log](20-metal-ag-smearing/runs/6_gaussian_rs/OUT.Ag/running_scf.log) · [warning.log](20-metal-ag-smearing/runs/6_gaussian_rs/OUT.Ag/warning.log) | [comparisons.csv](20-metal-ag-smearing/tables/comparisons.csv) · [band_stats.csv](20-metal-ag-smearing/tables/band_stats.csv) · [gamma_status.csv](20-metal-ag-smearing/tables/gamma_status.csv) |

For Ag the full path from generation to verification is [build.sh](20-metal-ag-smearing/scripts/build.sh) · [env.sh](20-metal-ag-smearing/scripts/env.sh) · [cases.py](20-metal-ag-smearing/scripts/cases.py) · [run.sh](20-metal-ag-smearing/scripts/run.sh) · [rank.sh](20-metal-ag-smearing/scripts/rank.sh) · [measure.py](20-metal-ag-smearing/scripts/measure.py) · [read_ag.py](20-metal-ag-smearing/scripts/read_ag.py) · [analyze.py](20-metal-ag-smearing/scripts/analyze.py) · [density.py](20-metal-ag-smearing/scripts/density.py) · [verify.py](20-metal-ag-smearing/scripts/verify.py).

Additional Ag controls, including failures. Each directory contains the three input files and the two logs under OUT.Ag.

| Run directory | Parameters | SCF | Warnings |
| --- | --- | --- | --- |
| [4_gaussian_ref](20-metal-ag-smearing/runs/4_gaussian_ref) | [INPUT](20-metal-ag-smearing/runs/4_gaussian_ref/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_gaussian_ref/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_gaussian_ref/OUT.Ag/warning.log) |
| [4_gaussian_rs](20-metal-ag-smearing/runs/4_gaussian_rs) | [INPUT](20-metal-ag-smearing/runs/4_gaussian_rs/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_gaussian_rs/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_gaussian_rs/OUT.Ag/warning.log) |
| [6_gaussian_ref](20-metal-ag-smearing/runs/6_gaussian_ref) | [INPUT](20-metal-ag-smearing/runs/6_gaussian_ref/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/6_gaussian_ref/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/6_gaussian_ref/OUT.Ag/warning.log) |
| [6_gaussian_rs](20-metal-ag-smearing/runs/6_gaussian_rs) | [INPUT](20-metal-ag-smearing/runs/6_gaussian_rs/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/6_gaussian_rs/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/6_gaussian_rs/OUT.Ag/warning.log) |
| [4_fd_ref](20-metal-ag-smearing/runs/4_fd_ref) | [INPUT](20-metal-ag-smearing/runs/4_fd_ref/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_fd_ref/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_fd_ref/OUT.Ag/warning.log) |
| [4_fd_rs](20-metal-ag-smearing/runs/4_fd_rs) | [INPUT](20-metal-ag-smearing/runs/4_fd_rs/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_fd_rs/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_fd_rs/OUT.Ag/warning.log) |
| [4_mp_ref](20-metal-ag-smearing/runs/4_mp_ref) | [INPUT](20-metal-ag-smearing/runs/4_mp_ref/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_mp_ref/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_mp_ref/OUT.Ag/warning.log) |
| [4_mp_rs](20-metal-ag-smearing/runs/4_mp_rs) | [INPUT](20-metal-ag-smearing/runs/4_mp_rs/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_mp_rs/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_mp_rs/OUT.Ag/warning.log) |
| [4_mp_ref_sig-0.07](20-metal-ag-smearing/runs/4_mp_ref_sig-0.07) | [INPUT](20-metal-ag-smearing/runs/4_mp_ref_sig-0.07/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_mp_ref_sig-0.07/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_mp_ref_sig-0.07/OUT.Ag/warning.log) |
| [4_mp_rs_sig-0.07](20-metal-ag-smearing/runs/4_mp_rs_sig-0.07) | [INPUT](20-metal-ag-smearing/runs/4_mp_rs_sig-0.07/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/4_mp_rs_sig-0.07/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/4_mp_rs_sig-0.07/OUT.Ag/warning.log) |
| [1_gaussian_rs](20-metal-ag-smearing/runs/1_gaussian_rs) | [INPUT](20-metal-ag-smearing/runs/1_gaussian_rs/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/1_gaussian_rs/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/1_gaussian_rs/OUT.Ag/warning.log) |
| [1_gaussian_rl10](20-metal-ag-smearing/runs/1_gaussian_rl10) | [INPUT](20-metal-ag-smearing/runs/1_gaussian_rl10/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/1_gaussian_rl10/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/1_gaussian_rl10/OUT.Ag/warning.log) |
| [1_gaussian_rl18](20-metal-ag-smearing/runs/1_gaussian_rl18) | [INPUT](20-metal-ag-smearing/runs/1_gaussian_rl18/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/1_gaussian_rl18/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/1_gaussian_rl18/OUT.Ag/warning.log) |
| [1_gaussian_rl24](20-metal-ag-smearing/runs/1_gaussian_rl24) | [INPUT](20-metal-ag-smearing/runs/1_gaussian_rl24/INPUT) | [running_scf.log](20-metal-ag-smearing/runs/1_gaussian_rl24/OUT.Ag/running_scf.log) | [warning.log](20-metal-ag-smearing/runs/1_gaussian_rl24/OUT.Ag/warning.log) |

From the repository root, the first two checks use only the Python standard library. Ag also requires NumPy. No solver runs are launched.

```bash
python3 validation/check_fd.py
python3 17-four-center-referee/check_attribution.py
(cd 20-metal-ag-smearing && python3 -B scripts/verify.py)
```
