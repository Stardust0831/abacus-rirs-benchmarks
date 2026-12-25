# RI-RS and native LibRI across 18 structures

[Draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) at [`327b4bee`](https://github.com/Stardust0831/abacus-develop/commit/327b4beef82bed025ffa8003e33895959e7d6eac) was compared with native LibRI at the `develop` merge base [`22aecb9c`](https://github.com/deepmodeling/abacus-develop/commit/22aecb9c9e9f5c2eaa0e0559a1d552b1232a0c02). Of 25 dense pairs, 22 converged on both sides. **None passed every screening criterion.** Five independent RI-RS derivative checks agreed with finite differences of the corresponding RI-RS energies to within 0.75 meV/Å or 0.11 kbar.

All [102 runs](runs.csv) used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–4× NVIDIA V100-SXM2-16GB, one MPI rank per GPU and one OpenMP thread per rank. Both builds used ABACUS v3.11.0-beta15, CUDA 12.9.1, GPU LibRI, CUDA Libxc, cuBLASMp and cuSOLVERMp.

## Dense exchange

Select `mode=dense` in [summary.csv](summary.csv) for the primary pairs. The comparison uses independent SCFs with the same structure and basis. Speedup is native wall time divided by RI-RS wall time, measured once per case. RI-RS was faster in one of the 22 converged pairs.

| Functional | Pairs | RI-RS converged | LibRI converged | Both converged | Median speedup | Pass / warn / fail |
|---|---:|---:|---:|---:|---:|---:|
| HSE06 | 17 | 15 | 14 | 14 | 0.55× | 0 / 4 / 13 |
| PBE0 | 6 | 6 | 6 | 6 | 0.82× | 0 / 1 / 5 |
| HF | 2 | 2 | 2 | 2 | 0.48× | 0 / 0 / 2 |
| **All** | **25** | **23** | **22** | **22** | **0.58×** | **0 / 5 / 20** |

Differences are RI-RS minus LibRI. [Component values](components.csv) use one-based indices for the 3N force components, nine stress components and available atomic moments. The green limits are 1 meV/atom in total energy, 10 meV/Å in force, 1 kbar in stress and 0.05 μB in total and atomic moments. The yellow limits are 10, 50, 5 and 0.2 in the same units. Use absolute differences and the largest component for each quantity.

Two pairs were green, three yellow and 17 red. A gap difference above 100 meV, a missing spin moment or an unsuccessful virtual projection moves a green pair to a warning. Yellow pairs also receive warnings. Red pairs and three incomplete pairs count as failures. These thresholds measure agreement between methods. The reference itself can be unreliable, as the Si stress check below illustrates. The LiH HF reference also returned an anomalous exchange energy of about −46,103 eV despite its convergence marker.

## Independent derivative checks

[Five-point checks](fd_checks.csv) use the four displaced energies at −2h, −h, +h and +2h. The table gives the analytic component minus the five-point result. Each calculation uses its own total energies. Forces include the net-force correction printed by ABACUS.

| Case | Component | Step | Analytic | Five-point | Difference | Unit |
|---|---|---:|---:|---:|---:|---|
| [NaCl HSE06](runs/NaCl-dense/) | Atom 2, x | 0.004 Å | −71.01551 | −70.81006 | −0.20545 | meV/Å |
| [MoS₂ HSE06](runs/MoS2-dense/) | Atom 2, z | 0.004 Å | −154.4647 | −153.7239 | −0.7408 | meV/Å |
| [Water-24 HSE06](runs/water-dense/) | Atom 9, x | 0.004 Å | 169.12082 | 169.41896 | −0.29813 | meV/Å |
| NaCl HSE06 | σxy | 0.001 | −5.44529 | −5.33667 | −0.10862 | kbar |
| [Si PBE0, RI-RS](runs/Si-dense/) | σxx | 0.001 | 98.00923 | 98.00981 | −0.00059 | kbar |
| [Si PBE0, LibRI](runs/Si-libri/) | σxx | 0.001 | −1643.10447 | 99.19801 | −1742.30247 | kbar |

With energies in eV, D₅ = [E(−2h) − 8E(−h) + 8E(h) − E(2h)] / (12h). The force in meV/Å is −1000 D₅. With cell volume Ω in Å³ the stress in kbar is −1602.176634 D₅ / Ω. The strain changes x by εy for xy or εx for xx at fixed fractional coordinates.

## Local fits, spectra and run status

* The first [local PCG solves](pcg.csv) exhausted 256 iterations at `tol=1e-7` on water-24, MoS₂-27, GaAs-16 and SiV-15. [Study 16](../16-rirs-audit-fixes/README.md) repeats these checks and adds BaTiO₃-135.
* On [GaAs-16 at Γ](runs/GaAs16-bands_dense/), SCF completed with 72 occupied and 84 physical bands. The virtual projection stopped after its initial marker. The [304-band control](runs/GaAs16-full_dense/) returned both B and B+. [bands.csv](bands.csv) includes the raw and projected gaps and the multi-k results.
* Across all runs, 82 finished with status `OK`, seven reached the outer EXX limit, six reached the PCG limit and two failed SCF convergence. Three unsupported inputs were rejected as expected. Both isolated-water runs with `lcao_dr=0.02` crashed. The audit treats an exhausted outer loop with more than one final inner step as `EXX_LIMIT`, even with a printed SCF convergence marker. Use incomplete runs for diagnosis only.

## Reproduction and data

Choose a key in [runs.csv](runs.csv) and stage [its directory](runs/) with the [shared basis files](../pseudopotentials_orbitals/README.md#studies-15-and-16). Each directory contains `INPUT`, `STRU`, `KPT`, `running_scf.log` and, where produced, `eig_occ.txt` and the projection records in `virtual_stdout.txt`. The basis paths point to the staged directory. Set the nonempty `RIRS_VIRTUAL_*` values from the row before running `abacus_std_gpu`. Mesh codes such as `331` mean 3×3×1.

The dense HSE06 Γ inputs use compact storage. Other dense inputs use `gamma=0.45`, with Massidda correction for PBE0 and HF. See [radial.csv](radial.csv) for radial-grid changes relative to dense RI-RS. [hotspots.csv](hotspots.csv) includes wall times and available internal timers. Traced runs include instrumentation overhead. Host and per-GPU peaks are samples at roughly 0.5 s intervals.

Several structures use cell and coordinate data from the [Wilhelm RI-RS benchmark set](https://github.com/JWilhelm/CP2K_RI_RS_benchmark_set/tree/cf3a348b14cd6fff70c15f2951f82481750fa9fc/tests). Low-dimensional systems use periodic cells with vacuum. The 24-atom water cell contains eight molecules selected from the 64-molecule snapshot in a 6.2069 Å box without re-equilibration. `H2O` denotes the isolated molecule, `chain` denotes trans-polyacetylene and `SiV` denotes a 15-atom silicon vacancy cell.
