# Where the force error enters

The same numerical atomic orbitals (NAOs) give two independent reference levels for Γ-point HSE06. **Scale 0** evaluates four-centre exchange by solving Poisson's equation for pair densities with FFTs. It is exact within the chosen NAOs and numerical grids, up to discretization and SCF tolerances. **Scale 1** uses a global Coulomb-metric RI-V fit. **R42** is the earlier RI-RS calculation with six interpolation points per AO, regularization 1e−8, the original 60×974 partition and radial multiplier 4.2. These are ABACUS v3.11.0-beta15 research builds. The archived executables report an unknown Git revision. The reference evaluators were experimental instrumentation.

## Three signed comparisons

All numbers are meV/Å. Each row covers **one Cartesian component**. The sign convention is the method in the column heading minus its reference. The frozen column isolates exchange at a common fixed centre density matrix. The remainder is total minus frozen and includes changes in density and all other terms.

| Component | Total 1 − 0 | Total R42 − 1 | Total R42 − 0 | Frozen R42 − 0 | Remainder |
|---|---:|---:|---:|---:|---:|
| Si₈ Si5 x | +0.01239 | −12.44763 | −12.43524 | −13.02518 | +0.58994 |
| MgO₈ O1 x | −0.28318 | −14.86157 | −15.14475 | −15.25533 | +0.11059 |
| BaTiO₃ Ti1 x | −0.05892 | +1.31957 | +1.26065 | +0.15126 | +1.10939 |

Here MgO₈ denotes the eight-atom cell (4 Mg and 4 O). The Si and MgO discrepancies are already visible at fixed density. In the five-atom BaTiO₃ cell the remainder dominates. See the [partition and screened-tail comparison](../08-quadrature-tail/README.md) for the later measurements.

## Recalculate the table

1. Group [the 24 displaced energies](displacements.csv) by cell and tag. The displacement label gives the one-based atom, direction and signed multiple of h = 0.001 Å. Use total energy for the SCF force and frozen exchange for the fixed-density force. Both columns are in eV. The four samples give the force in eV/Å by

```math
F_5=\frac{-E(-2h)+8E(-h)-8E(h)+E(2h)}{12h}.
```

2. Multiply by 1,000 and compare with [references.csv](references.csv). The two reference forces use five-point differences. R42 uses the analytic force at the centre. The `D_meVA` column is frozen exchange and `SCF_meVA` is total force. The MgO Scale 1 total energies were recovered from converged run logs. The charge mesh and exchange FFT grid are recorded separately.
3. Subtract adjacent levels as in [waterfall.csv](waterfall.csv). For either observable the first two increments sum to R42 minus Scale 0. The fixed-density result alone does not measure the total force error.

[Si](inputs/si), [MgO](inputs/mgo) and [BaTiO₃](inputs/bto) provide the R42 centre structures, Γ meshes and numerical settings with cold starts. The original runs reused a centre density, held fixed across displacements for frozen exchange. To repeat that protocol, first obtain the matching direct-exchange density at the centre and reuse the same matrix for all four displacements. The density files and diagnostic executables are omitted. The tables support numerical reconstruction without a private restart. See the [asset list and run instructions](../README.md#additional-inputs).
