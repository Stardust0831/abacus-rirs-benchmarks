# Same-NAO four-center references for 29 exchange calculations

**28 of 29 first exchange energies lie within 1 meV/atom of direct four-center integration.** Each row uses the occupied PBE subspace for that cell, mesh, spin and pseudopotential. The [exchange matrix](exchange.csv) isolates the exchange approximation in a finite numerical atomic orbital (NAO) basis. The [self-consistent totals](total_energies.csv) answer a separate question about orbital relaxation.

| First exchange on PBE orbitals | Pairs | Mean absolute error | Median absolute error | Maximum absolute error |
| --- | ---: | ---: | ---: | ---: |
| SG15, 18 structures | 25 | 0.3043 | 0.2647 | 1.2377 |
| APNS cross-check, Dojo-NC-SR | 4 | 0.2550 | 0.2596 | 0.3611 |
| All pairs, equal weight | 29 | 0.2975 | 0.2647 | 1.2377 |

Values are in meV/atom. The 25 SG15 rows include 17 HSE06, six PBE0 and two HF calculations. HSE06 and PBE0 reach at most 0.5596 and 0.2871 respectively on this set. **LiH HF** gives +1.2377 for RI-RS and +1.2398 for global RI-V. The shared finite auxiliary basis accounts for most of that error. Native LibRI later reached an anomalous branch for LiH HF. Only its initial exchange enters the error comparison.

## Reading the matrix

- `Exact4c` integrates occupied orbital products by FFT and Poisson summation. The 25% hybrid or 100% HF factor is included. Errors from the NAO basis, FFT grid, k sampling and potential remain.
- `Global_RIV` projects into a global Coulomb metric with a PCA threshold of 10⁻⁴. Add `Global_minus_Exact4c` and `RIRS_minus_Global` to recover `RIRS_minus_Exact4c`. For GaAs at 2×2×2 the second term alone is +0.4671 meV/atom. At Γ the occupation changes and the term is −0.3912.
- `L` is default LibRI. `X` uses radial multiplier 4.2 for HSE06 and 5 with Massidda correction for PBE0 and HF. `r15` is the 1.5 control. The [earlier radial scan](../17-four-center-referee/README.md) varies screening separately. `k` gives the three mesh dimensions. Primitive and supercell rows have equal weight, with a separate [folding check](folding.csv).
- [Two-grid checks](grid_convergence.csv) cover all 29 initial exchange values and eight Γ four-center SCFs. The largest changes were 0.00530 and 0.00042 meV/atom, respectively, rounded up. The [seven independent cross-checks](crosscheck.csv) compare the C++ and Python first-exchange evaluators.

## Self-consistency and derivatives

The eight closed-shell Γ references cover SG15 water-24 and CO₂-12 with HSE06 and PBE0, isolated H₂O with HSE06, PBE0 and HF, and Dojo H₂O with HSE06. Four-center total energies use fixed occupations. `*_shift` subtracts PBE in the same basis. The LCAO totals, shifts and errors in [total_energies.csv](total_energies.csv) are in meV/atom. Blank fields denote unavailable or excluded comparisons.

[Five-point checks](four_center_fd_force_stress.csv) use independently converged four-center HSE06 energies at each displacement. The table reports analytic RI-RS minus four-center five-point values. The first five rows use kbar, the last uses meV/Å.

| Cell and component | Four-center | RI-RS | Difference |
| --- | ---: | ---: | ---: |
| Water-24 xx | −94.44460 | −94.37645 | +0.06816 |
| Water-24 yy | −96.33584 | −96.27925 | +0.05659 |
| Water-24 zz | −94.02460 | −93.94418 | +0.08043 |
| Water-24 xy | 4.88149 | 4.88444 | +0.00295 |
| CO₂-12 xx | −287.39964 | −287.35818 | +0.04146 |
| Water-24 atom 9, x | 169.40613 | 169.12082 | −0.28530 |

Use the [stencil energies](fd_stencils.csv) and the [five-point convention](../ACCURACY_VALIDATION.md#three-independent-reference-checks). Apply strain h = 0.001 at fixed fractional coordinates. For xy use y + hx without a factor of two. Displace the first H by h = 0.004 Å for the force. Water xy gives 4.88148843 and 4.88148825 kbar on 84³ and 96³ grids. The [corrected RI-RS tensor](runs/water-R/scf.txt) is symmetric and agrees with its own five-point value of 4.884554 kbar. [Study 21](../21-shear-stress-upper-triangle/README.md) explains the earlier discrepancy. The three additional force rows in the CSV reuse [study 05](../05-nao-force-waterfall/references.csv).

## Plane waves and Dojo

[Plane-wave shifts](pw_200ry.csv) compare hybrid or HF minus PBE at 160 and 200 Ry, with Gygi for unscreened PW exchange and Massidda in LCAO. The basis changes, so these shifts alone cannot isolate the fit. Direct double-cutoff comparisons cover 24 SG15 and four Dojo pairs. The MoS₂-27 Γ hybrid exceeded device capacity. Its [primitive-cell estimate](mos27_folded_pw.csv) stays separate from the missing direct result.

The [Dojo source manifest](dojo.csv) maps upstream paths to deck filenames in the public [ABACUS Dojo-NC-SR set](https://github.com/abacusmodeling/ABACUS-orbitals/tree/3b634f1618f5c56baa97084a41ae17e801d46ab9/Dojo-NC-SR). This identifies the specific APNS cross-check. Each calculation uses the matching scalar-relativistic PBE potential and V2.0 DZP orbitals. Compare errors within each potential family. [PW stress checks](dojo_pw_stress_fd.csv) found analytic minus numerical xx errors of −683.478, −6730.720 and −9.255 kbar for Dojo HSE06 Al, ZnO and H₂O. Exclude these analytic stresses as accuracy references. Dojo Si PBE0 gave −0.0069 kbar.

## Inputs and convergence

Open-SAI measurements used RI-RS `2c0cbad1` and native, PBE and PW controls at `f11c1ffd`, with selected reference results from [study 17](../17-four-center-referee/README.md). [Runs](runs/) contains each `id-R` deck and selected controls. Stage the named [SG15 files](../pseudopotentials_orbitals/README.md#studies-15-and-16) or Dojo files beside `STRU`. The `water-xy-+1-fft96` example needs the separate four-center evaluator with support for sheared cells. A standard ABACUS executable cannot reproduce that reference from the input alone.

Check [scf.csv](scf.csv) alongside each `scf.txt` excerpt. Its energies are in eV/cell. The log energy columns are Ry then eV. An inner convergence message can coexist with an exhausted outer loop. `DH2O-R` and `DAl-R` supply the initial exchange only. Their 35-step limits were reached. [Plain mixing](runs/DH2O-Rplain/INPUT) converged Dojo H₂O in the coupled loop and [a longer outer loop](runs/DAl-R220/INPUT) converged Dojo Al after 156 updates.
