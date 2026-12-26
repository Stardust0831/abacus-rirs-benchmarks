# Water-24 shear stress and the upper triangle

For this liquid-water snapshot, mirroring the upper triangle of the exchange stress reduced the dense HSE06 xy residual from **−1.590667 to −0.000110 kbar**. The residual is analytic stress minus the five-point derivative of the same method's total energy. [Study 22](../22-exact-4center-reference-matrix/README.md) checks the corrected result against independent four-center energies.

## Where the difference enters

At `f40aa2c4` the LCAO orbital terms used the upper triangle and its mirror. `exchange_stress` in `sampling.h` averaged the two raw exchange entries first. They differ at fixed density matrix D. For dense xy, the other terms sum to −32.89516647 kbar. Adding the exchange average of 36.18904675 gives 3.29388028 kbar. Adding the upper entry of 37.77960298 gives 4.88443651 kbar. The former loses (37.779603 − 34.598491) / 2 = 1.590556 kbar.

[Fixed-D decomposition](fd_breakdown.csv) in kbar, including the HSE06 fraction of 0.25. The last two rows split Y and count once in the total.

| Term | Raw xy | Raw yx | Five-point, y displaced along x |
| --- | ---: | ---: | ---: |
| Interpolation X including Gram response | −0.000003 | −0.0000002 | +0.000002 |
| Three-center integral Y | +46.811565 | +43.230670 | +43.230642 |
| Coulomb metric V | −9.031959 | −8.632180 | −8.632177 |
| X + Y + V | +37.779603 | +34.598491 | +34.598468 |
| Y, Becke weights | −68.516168 | −66.066552 | −66.066508 |
| Y, orbitals and auxiliary potential | +115.327734 | +109.297222 | +109.297150 |

With lattice vectors stored as rows, `cell_entry=xy` changes y to y + εx. The raw tensor stores gradient first, so this fixed-D derivative tests **yx**. The transposed perturbation gives 37.779578 kbar and tests **xy**. At fixed D the orientation of nonspherical orbitals relative to bonds matters. Rotation terms cancel in the self-consistent total. All orbital contributions must follow the same assembly convention.

## Self-consistent checks

All entries are in kbar. The first three columns use h = 0.001. An instrumented build changed only the assembly in `sampling.h`. Rows ending in `-upper` reuse the original displaced energies with a recalculated center. The half-step spread remains visible in the total energy.

| Water-24 xy | Five-point | Original residual | Upper residual | Upper residual at h = 0.0005 |
| --- | ---: | ---: | ---: | ---: |
| PBE | 2.131243 | +0.000148 | n/a | n/a |
| LibRI, radial multiplier 4.2 | 4.922949 | +0.002107 | n/a | n/a |
| Dense, compact | 4.884547 | −1.590667 | −0.000110 | +0.011363 |
| Dense, γ = 0.45 | 4.884547 | −1.590667 | −0.000110 | +0.011363 |
| Dense, finer grid | 4.884732 | −1.591155 | −0.000878 | +0.010595 |
| Local, `linear=atom` | 4.885880 | −1.590336 | −0.000782 | +0.005718 |

[Three shear components](shear.csv) pair the earlier frozen-reference dense stencils with the [corrected center](runs/water-dense/upper_scf.txt) from `2c0cbad1`. The xz residual changed from +0.346228 to −0.008141 kbar and yz from +0.118150 to −0.013805 kbar. The xy stencil agrees with the repeat above within 10⁻⁹ kbar. For native LibRI at 4.2, xy and yx were 4.925056 and 1.777729 kbar while the two numerical values were 4.922949 and 4.922839. [Study 24](../24-production-hardening-ceo2/README.md) checks native asymmetry in CeO₂.

## Rechecking the numbers

The [center deck](runs/water-dense/) uses the [SG15 files](../pseudopotentials_orbitals/README.md#studies-15-and-16) in the run directory. The 6.2069 Å cube contains eight molecules. These Open-SAI tests used real Γ, four V100s, 100 Ry, FFT 75³ and a density threshold of 10⁻⁹. The fine variant used α = 8, 80×1202, tail 4.8 and a threshold of 10⁻¹⁰. The three-atom control takes the first O and first two H at fixed fractional coordinates with an initial xy shear of 0.08.

For each of 67 rows in [fd_breakdown.csv](fd_breakdown.csv), use the four off-center energies in eV and the reference volume in Å³ to recover stress in kbar.

```math
\sigma_5 = \frac{1602.176634}{12 h V}\left[E_{+2}-E_{-2}+8(E_{-1}-E_{+1})\right]
```

`total` uses independent SCFs at fixed interpolation offsets and reference lattice. `EXX_fixed_D` uses a saved center matrix and selectively reevaluated terms. The fixed-D evaluator and frozen offsets are outside the archive. The CSV retains the energies needed to check the derivatives offline. The shared assembly also serves Bloch exchange, but this test covers real Γ only.
