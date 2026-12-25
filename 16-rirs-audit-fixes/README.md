# RI-RS virtual bands, multi-k exchange and local PCG

Three changes in [Draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) through [`e51fc1eb`](https://github.com/Stardust0831/abacus-develop/commit/e51fc1eb1e34bce6611050d943b5dae08c7a748a) address findings from [study 15](../15-diverse-systems-audit/README.md). The comparisons below use [`327b4bee`](https://github.com/Stardust0831/abacus-develop/commit/327b4beef82bed025ffa8003e33895959e7d6eac) as the original RI-RS implementation. Study 15 also compares that version with native LibRI at `22aecb9c`.

The [53 runs](summary.csv) used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–4× NVIDIA V100-SXM2-16GB for the audit systems and BaTiO₃-5, and eight of the same GPUs for BaTiO₃-135. Each GPU had one MPI rank with one OpenMP thread and one BLAS thread.

## Γ virtual bands

[`62ac8806`](https://github.com/Stardust0831/abacus-develop/commit/62ac88068e8aee96297b035023565804a1234c0c) limits projection and state checks to the physical bands. The [GaAs-16 repeat](runs/GaAs16-bands_dense/cache/) used the subsequent [`ff7b33cd`](https://github.com/Stardust0831/abacus-develop/commit/ff7b33cde3c13a8f0084d43cdc76293ebfbf25ee) build. Single-GPU cuSOLVER allocated 304 columns for 84 bands, including 72 occupied bands. The [original 84-band run](../15-diverse-systems-audit/runs/GaAs16-bands_dense/) completed SCF but produced no projected spectrum.

| Method | Requested / used | 84-band gap (eV) | [304-band control](../15-diverse-systems-audit/runs/GaAs16-full_dense/) (eV) | Difference (eV) |
|---|---:|---:|---:|---:|
| B | 6 / 8 | 1.19166893378179 | 1.19166893378198 | −1.87e−13 |
| B | 10 / 11 | 1.19166893342607 | 1.19166893342626 | −1.95e−13 |
| B+ | 6 / 8 | 1.19165060255951 | 1.19165060255970 | −1.92e−13 |
| B+ | 10 / 11 | 1.19165060220377 | 1.19165060220396 | −1.92e−13 |

The windows expand to include nearly degenerate bands. Each gap uses that run's VBM. [Projection records](runs/GaAs16-bands_dense/cache/virtual_stdout.txt) show 38 levels, unchanged total and exchange energies and `RIRS_VIRTUAL_STATE,0,0,0`. The [fixed-occupation 2×2×2 check](runs/GaAs-fixed_dense/cache/) also completed B with zero state changes.

## Multi-k Coulomb metric

At `ff7b33cd`, each q group can reuse packed whitening factors of V(q) for a fixed geometry. Host storage is limited to 64 MiB per rank per scalar type. The first pass ran `base` followed by `cache` on the same GPUs. Speedup is baseline wall time divided by cached wall time. The repeat reversed the order and printed force and stress components with 17 digits.

| System | Baseline (s) | Cached (s) | Speedup | Repeat speedup | Repeat ΔE (eV) | Replayed hits |
|---|---:|---:|---:|---:|---:|---:|
| [GaAs](runs/GaAs-dense/) | 88.53 | 66.02 | 1.341× | 1.275× | +4.32e−12 | 80 |
| [MoS₂](runs/MoS2-dense/) | 152.48 | 103.66 | 1.471× | 1.346× | −1.18e−11 | 60 |
| [ZnO](runs/ZnO-dense/) | 79.90 | 69.99 | 1.142× | 1.015× | +3.64e−12 | 80 |
| [Polyacetylene](runs/chain-dense/) | 60.02 | 56.36 | 1.065× | 1.073× | +7.39e−13 | 24 |
| [h-BN](runs/hBN-dense/) | 44.38 | 42.98 | 1.033× | 1.049× | +1.31e−12 | 50 |
| [BaTiO₃-5](runs/BTO5-dense/), additional test | 518.30 | 497.51 | 1.042× | 1.035× | −9.09e−13 | — |

[In-process replay](replay.csv) on the five audit systems recorded 29 factor builds and 294 hits. Recomputing every hit gave a maximum absolute factor difference of zero. Independent SCFs exceeded the 1e−12 eV absolute target. The largest difference was 1.18e−11 eV for MoS₂, where two baseline runs differed by 4.82e−11 eV. A [separate polyacetylene run](runs/chainStress-dense/) enabled stress and gave a maximum component difference of 8.42e−12 kbar.

## Local Γ HSE06

All five original block-Jacobi cold starts exhausted 256 iterations. The [residual samples](curves.csv) every 16 iterations show the true relative residual, the recursive estimate, their drift and estimated Ritz bounds. The plotted curves are for the original solver only.

![Cold-start PCG residuals at 327b4bee for five cells and the 1e−7 target](curves.svg)

At `e51fc1eb`, a fit still above tolerance after 32 steps restarts with a fixed degree-17 Chebyshev preconditioner. Each subsequent step needs 16 extra operator applications. For water, 152 steps cost 152 + 16 × (152 − 32) = 2,072 applications, excluding residual checks. The iteration counts alone cannot establish a speedup.

| System | Original residual at 256 | New steps | New residual | Dense / local outer updates | ΔE (meV/atom) | Max ΔF (meV/Å) | Max Δσ (kbar) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Water-24](runs/water-linear/) | 4.78e−5 | 152 | 8.24e−8 | 10 / 11 | +0.2118 | 0.6464 | 0.06084 |
| [MoS₂-27](runs/MoS27-linear/) | 3.22e−6 | 81 | 7.68e−8 | 11 / 9 | +1.9872 | 0.5664 | 0.07251 |
| [GaAs-16](runs/GaAs16-linear/) | 3.33e−6 | 123 | 8.43e−8 | 10 / 10 | +0.4977 | 0.1092 | 0.10527 |
| [SiV-15](runs/SiV220-linear/) | 1.10e−5 | 111 | 9.38e−8 | 164 / 162 | +0.8806 | 1.8709 | 0.14817 |
| [BaTiO₃-135](runs/BTO135-linear/) | 1.27e−5 | 142 | 9.94e−8 | 11 / 11 | +1.4614 | 0.4878 | 0.36403 |

Steps and residuals refer to the first solve. The last three columns compare converged local and dense RI-RS results, with signed local minus dense energies and maximum absolute component differences. SiV-15 reached the outer limits of 35 and 100 in both modes. Only the 220-update limit yielded converged results. All three SiV comparisons share the same original cold-start reference.

## Reproduction and data

Use the [shared preparation commands](../pseudopotentials_orbitals/README.md#studies-15-and-16) for `runs/<key>/<variant>/`. Each directory has `INPUT`, `STRU`, `KPT` and `running_scf.log`. Eigenvalue files and virtual-band records are included when available. Set the nonempty projection variables in [summary.csv](summary.csv) and use `card_count` MPI ranks. The strict local setting was `linear=atom:rq=18:ro=18:it=256:tol=1e-7:ftol=1e-8:tail=3.8`.

* [comparison.csv](comparison.csv) links the original, updated and reference runs. Paths are relative to this directory. `metric` and `metric17` identify the two timing passes. `baseline_repeat` compares their baselines. [components.csv](components.csv) uses the same `task` and `key` and reports the reference in `before`.
* `base` and `cache` identify the original and cached builds. `fullbase` and `fullcache` add high-precision output. `replay` also recomputes cached factors. Timing and resource samples include any active instrumentation.
* [pcg.csv](pcg.csv) records the original cold-start diagnostics (`diag`) and all measured solves with the new preconditioner (`cheb`). [coupling.csv](coupling.csv) covers all 276 atom pairs in water. The original solver also exhausted its limit in the separate `coupling` run. Extra diagnostic output came from measurement builds.
