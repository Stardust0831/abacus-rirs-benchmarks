# Four-center checks of HSE06 exchange

The default LibRI radial range accounted for most of the 23–59 meV/atom difference between RI-RS and native LibRI in four condensed systems from [study 15](../15-diverse-systems-audit/README.md). With screening thresholds set to zero, increasing `exx_ccp_rmesh_times` from 1.5 to 4.2 lowered the converged HSE06 energy by 17.47–53.02 meV/atom. The isolated water molecule changed by 0.10 meV/atom. Extending the range from 4.2 to 5.5 changed all five energies by less than 0.00064 meV/atom.

The [151 converged runs](summary.csv) compare native LibRI and plane waves (PW) at [`22aecb9c`](https://github.com/deepmodeling/abacus-develop/commit/22aecb9c9e9f5c2eaa0e0559a1d552b1232a0c02), RI-RS at [`e51fc1eb`](https://github.com/Stardust0831/abacus-develop/commit/e51fc1eb1e34bce6611050d943b5dae08c7a748a) and independent Γ references. The calculations used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–4× NVIDIA V100-SXM2-16GB. Twelve additional projections use fixed PBE orbitals.

## Where the difference comes from

L is native LibRI. U sets its screening thresholds to zero. X also increases the radial multiplier to 4.2, extending both the convolution tables and the periodic image range. G fits the same products globally with RI-V. R is the RI-RS configuration from the audit. All five use a PCA threshold of 1e−4.

| System | Total R − L | Screening U − L | Range X − U | Global fit G − X | RI-RS R − G | SCF feedback |
|---|---:|---:|---:|---:|---:|---:|
| [Water-24](runs/water-hse-R/) | −24.5504 | 0.0000 | −25.8019 | +1.0680 | +0.0011 | +0.1824 |
| [CO₂-12](runs/CO2-hse-R/) | −46.2285 | 0.0000 | −50.7021 | +4.2376 | +0.0122 | +0.2239 |
| [GaAs, 2×2×2](runs/GaAs-hse-R/) | −23.0572 | 0.0000 | −16.3535 | −5.3304 | +0.4671 | −1.8404 |
| [MoS₂, 3×3×1](runs/MoS2-hse-R/) | −58.7295 | +0.0419 | −52.8314 | −5.5996 | +0.0711 | −0.4114 |
| [Isolated H₂O](runs/H2O-hse-R/) | −0.8769 | 0.0000 | −0.1029 | −0.7618 | −0.0005 | −0.0118 |

All entries are in meV/atom. The four exchange terms use the first nonzero exchange energy on the initial PBE orbitals, including the 25% hybrid fraction. Their sum plus the SCF feedback gives the converged total energy difference. This attribution depends on the order of changes. [attribution.csv](attribution.csv) gives the unrounded values. The global fit error relative to exact exchange is already included in the comparison.

## Independent references

* At Γ, an FFT-Poisson evaluator computed four-center exchange directly in the same numerical atomic orbitals (NAOs). Relative to the finer grid, the converged energy errors for water-24 and CO₂-12 were +24.716 and +46.501 meV/atom for L and **+0.165 and +0.273** for R. Compare the water logs for [L](runs/water-hse-L/running_scf.log), [R](runs/water-hse-R/running_scf.log) and the [96³ reference](runs/water-hse-exact96/running_scf.log).
* For GaAs and MoS₂ the references cover only the first exchange evaluation on PBE orbitals. R differed from the fine-grid result by **+0.560 and +0.532 meV/atom**. [four_center.csv](four_center.csv) integrates products of occupied Bloch orbitals on two FFT grids per system with the finite zero mode. [global_ri.csv](global_ri.csv) gives the corresponding screened-metric projections at 12 and 16 bohr⁻¹. Both tables include CO₂ as a cross-check.
* [Reference tables](TABLES.md) compare HSE06 minus PBE at fixed basis and k mesh. Against PW at 200 Ry, the largest stress shift errors for water-24 and CO₂-12 fell from 13.80 and 17.10 kbar with L to 1.30 and 2.21 kbar with R. The water force shift error increased from 0.0272 to 0.0480 eV/Å. Differences between PW and LCAO include the response of each basis to hybrid exchange.

## Reproduction and data

Stage [the run directory](runs/) named by `key` in [summary.csv](summary.csv) with the [shared SG15 files](../pseudopotentials_orbitals/README.md#studies-15-and-16). Use one MPI rank per GPU and one OpenMP thread per rank. The `source` column identifies the parent input in study 15. The HSE06 calculations use 0.11 bohr⁻¹ screening. The PBE0 controls use different singularity treatments for PW and LCAO and are excluded from the attribution.

For `variant=fft`, the separate Γ reference build used fixed occupations and `NAO_FFT_N` equal to `side`. The global RI-V runs also set `NAO_FFT_RIV=1`. These reference options require the evaluator used for the [earlier band-gap benchmark](../14-bandgap-virtual-bands/README.md). The archive contains its results and input decks. The fixed-orbital tables identify their parent PBE runs in `source`.
