# Analytic stress and localized Ti³⁺ states

The data come from the adaptive Γ-point development series recorded at revision `5a18459` of the ABACUS v3.11.0-beta15 prototype. Different builds served the three tests. [Run instructions](README.md) describe their inputs and limitations.

## Homogeneous deformation

Build 3866848 was used for jobs 3866884–3866888 in the order center, xx+, xx−, xy+, xy−. Fractional coordinates remain fixed. The normal strain changes x to (1+h)x and the shear changes x to x+hy. Use |h| = 0.0001, volume 3442.951 bohr³ and energies in eV. Positive stress denotes compression. The following expression gives kbar.

```math
\sigma_{ij}^{\rm FD} =
10812.0309575774\,\frac{E(-h)-E(+h)}{2h\,\Omega}
```

The orbital and density cutoffs of 100.012 and 400.048 Ry keep all five cells on the same 100³ FFT grid with 465301 density plane waves. The 4464 atom-attached interpolation offsets and 658213 reciprocal half-space indices remain fixed. Becke weights and active quadrature counts change with the cell. All five runs converged on the first inner step of hybrid update 10. The analytic derivative includes the moving integration nodes and partition weights, periodic image displacements, the global fit and metric response, plus the native nonexchange and Pulay terms.

| Component | RI-RS kbar | Difference quotient kbar | RI-RS − FD kbar | Native kbar |
|---|---:|---:|---:|---:|
| xx | −60.824426 | −60.910052 | +0.085626 | −60.162858 |
| xy | +0.156951 | +0.145770 | +0.011181 | +0.160728 |

The native center, job 3867015, converged after 73 updates on 16 V100s. The reference uses the native upper triangle. The maximum absolute difference over all six components is 0.661568 kbar. The raw native tensor has maximum asymmetry 0.000001373 kbar. The reported RI-RS tensor is symmetric. See [SCF energies and offset digests](strain_scf.csv), [stress comparison](stress.csv), [raw tensors](stress_raw.csv) and [exchange and remaining terms](stress_terms.csv).

## One added electron

Six oxygen neighbors move outward by 0.09 Å about the corresponding ideal Ti site. Ti1 remains off center. The Hartree zero-mode convention supplies a uniform background. No finite-size electrostatic correction was added. Smearing width is 0.0005 Ry. All reported local moments are Mulliken up-minus-down populations.

| Run | Electrons | Occupied ↑ / ↓ | Net μB | Ti1 μB | Next largest absolute Ti μB | Final energy eV |
|---|---:|---:|---:|---:|---:|---:|
| 3868535 LibRI | 321 | 161 / 160 | +1 | +0.820785 | 0.161483 | −28650.96182278708 |
| 3868692 RI-RS | 321 | 161 / 160 | +1 | +0.833002 | 0.164999 | −28651.07309817952 |
| 3872937 RI-RS | 1081 | 540 / 541 | −1 | −0.789301 | 0.060275 | −96711.15134333985 |

**BTO40.** The 80-update native cold start 3867194 supplied a seed. Native 3867969 started from the corresponding snapshot with single-loop mixing, charge and magnetic coefficients 0.4 and history 24. It hit the 100-step limit. Job 3868535 read the final charge and both spin operators, restored separate-loop updates and converged in four physical updates after six frozen steps. The last residual was 9.71676×10⁻⁹. The independent 80-update RI-RS starting input is from 3867195, an interrupted run.

Job 3868692 used build 3868165 and the **converged native** triplet from 3868535 to select the same orbital branch. The auxiliary extent changed from 1.5 to 4.2. The fit used operator mixing, with explicit physical confirmation. The last update, 25, gave a first-step residual of 7.21676×10⁻⁹ on a physical operator. The local solution is initialization dependent. The force comparison spans 120 components in unchanged atom and axis order. Maximum absolute error is 0.00370849 eV/Å at O1z and RMS is 0.000891343 eV/Å. The largest local moment difference is 0.0122171 μB at Ti1.

**BTO135.** The four-GPU cold start 3869082 used build 3869020, with operator mixing after the first update. The semilocal stage reversed the initial spin sign. Update 12 supplied a matched snapshot, with the two operators written before the inner solve and the charge saved after that solve. The job stopped after 18 updates. Job 3872937 continued from step 12 with a limit of 10 updates, `RIRS_MIX_OPERATOR` unset and separate-loop `exx_mixing_beta 1`. Four frozen initialization steps preceded the first fresh physical update. It converged in one inner step at 8.52666×10⁻⁹. All 405 force components were retained, with the largest at O11y (−1.072510757 eV/Å). There is no native charged BTO135 force reference.

The tables contain only the three accepted endpoints. See [summary](charged_summary.csv), [spin-resolved bands](charged_bands.csv), [site moments](charged_moments.csv) and [Cartesian forces](charged_forces.csv). The Ti³⁺ label describes localization around the seeded site. Mulliken moments include contributions from other sites and depend on the basis.
