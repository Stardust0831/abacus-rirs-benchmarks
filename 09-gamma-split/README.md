# Range-split RI-RS and untruncated PBE0 / HF

Setting `RIRS_GAMMA` (in bohr⁻¹, strictly greater than ω) splits the three-center Coulomb kernel into a short-range `erfc(γ r)/r` real-space potential table and a smooth finite-sphere reciprocal complement

```math
v_{\mathrm{LR}}(G) = \frac{4\pi}{G^2}\left(e^{-G^2/(4\gamma^2)} - e^{-G^2/(4\omega^2)}\right)
```

evaluated with default cutoff $`G_{\max} = 10\gamma`$ (`RIRS_SPLIT_GMAX` overrides it). The real-space support uses `:tail` scaled by $`1/\gamma`$ (default $`4.4/\gamma`$, or `:tail=3.8` for $`3.8/\gamma`$). Periodic translation families and displaced integration sites reuse folded primitive-cell Fourier panels for energies, forces and stress. For untruncated PBE0 and HF ($`\omega = 0`$), set `RIRS_GAMMA > 0` with `exx_singularity_correction massidda`; the Born–von Karman $`G = 0`$ mode and its analytic strain derivative are computed by Poisson summation. Calculations ran on the 16V100 partition of the [Open-SAI](https://www.open-sai.com/?lang=en-US) cluster.

## Exact-identity checks vs 48 bohr `:tail`

On the `u974` (`60x974:0:1e-12:becke2:equal`) and `p1202` (`60x1202:0:1e-12:pruned:becke2:equal`) grids, splitting at $`\gamma = 0.45\ \mathrm{bohr}^{-1}`$ matches the 48 bohr `:tail` baseline to micro-meV/Å forces and sub-micro-kbar stresses while cutting BTO real-space auxiliary support from 48 bohr to 18.46 bohr (`:tail=3.8`).

| System and stage | Recipe | |ΔE| (eV) | max |ΔF| (meV/Å) | max |Δσ| (kbar) |
|---|---|---:|---:|---:|
| BaTiO₃ (5 atoms), frozen HSE06 | `0.45` | 1.29e−10 | 2.31e−6 | 3.08e−7 |
| MgO (8 atoms), frozen HSE06 | `0.45` | 5.20e−9 | 8.18e−7 | 9.60e−7 |
| Si₈, frozen HSE06 | `0.45` | 4.29e−10 | 4.41e−8 | 5.96e−8 |
| BaTiO₃ (5 atoms), SCF HSE06 | `0.45` | 1.23e−10 | 2.35e−6 | 2.71e−7 |
| MgO (8 atoms), SCF HSE06 | `0.45` | 6.17e−9 | 2.16e−6 | 1.14e−6 |
| Si₈, SCF HSE06 | `0.45` | 4.31e−10 | 5.48e−8 | 5.73e−8 |
| BTO-40 `p1202`, SCF HSE06 (`sites`) | `0.45+t3.8` | 5.53e−10 | 1.62e−6 | 6.87e−7 |
| BTO-40 `u974`, SCF HSE06 (`sites`) | `0.45+t3.8` | 7.93e−10 | 9.19e−7 | 4.34e−7 |
| BTO-135 `p1202`, SCF HSE06 (`sites`) | `0.45+t3.8` | 4.19e−9 | 6.93e−7 | 3.63e−7 |
| BTO-135 `u974`, SCF HSE06 (`sites`) | `0.45+t3.8` | 3.94e−9 | 1.93e−7 | 4.56e−7 |

Sweeping $`\gamma \in \{0.35, 0.45, 0.55\}`$ keeps frozen HSE06 and PBE0 energies within $`2.3\times 10^{-10}`$ eV and forces within $`2.5\times 10^{-6}`$ meV/Å. See [comparisons.csv](comparisons.csv).

## BTO-40 and BTO-135 timings (4×V100)

Steady EXX is the mean per update after the first update across the slowest rank. `sites` reuses periodic Fourier panels at displaced integration sites (`ec1b416`); `bench` is the pre-reuse folded build (`2f2b5da`).

| Cell and grid | Old prototype EXX (s) | 48 bohr `:tail` EXX / wall (s) | `bench` EXX / wall (s) | `sites` EXX / wall (s) | Peak GPU (MiB, 48 bohr → `sites`) |
|---|---:|---:|---:|---:|---:|
| BTO-40 `p1202` | 20.57 | 32.20 / 570.9 | 14.28 / 357.0 | **13.50 / 350.1** | 1714 → 2240 |
| BTO-40 `u974` | 24.73 | 40.50 / 708.3 | 20.83 / 449.3 | **15.37 / 383.9** | 2240 → 2266 |
| BTO-135 `p1202` | 49.10 | 67.73 / 1470.8 | 79.37 / 1578.6 | **53.80 / 1318.3** | 5142 → 5664 |
| BTO-135 `u974` | 69.50 | 82.00 / 1684.3 | 99.46 / 1894.0 | **66.46 / 1498.4** | 5142 → 5746 |

## Untruncated PBE0 and HF five-point checks

Five-point central differences use $`h_x = 0.001\ \text{Å}`$ and $`h_{xx} = 0.0002`$ (analytic minus five-point). See [five_point.csv](five_point.csv) and [results.csv](results.csv).

| Stage | Cell | Recipe | Force residual (meV/Å) | Stress residual (kbar) |
|---|---|---|---:|---:|
| `freeze-pbe0` | Si₈ / MgO₈ / BTO₅ | `0.45` | +0.000007 / +0.000011 / −0.000029 | +0.000005 / −0.000027 / +0.000004 |
| `freeze-hf` | Si₈ / MgO₈ / BTO₅ | `0.45` | +0.000028 / +0.000046 / −0.000117 | +0.000022 / −0.000109 / +0.000015 |
| `pbe0` SCF | Si₈ / MgO₈ / BTO₅ (80³) | `0.45` | −0.001441 / +0.001117 / +0.317631 | +0.000341 / −0.002500 / −0.000277 |
| `dense-pbe0` | BTO₅ (144³) | `0.45` | −0.123115 | — |
| `pbe0` SCF | BTO-40 | `0.45+t3.8` | +0.003712 | −0.001935 |
| `hf` SCF | Si₈ / MgO₈ / BTO₅ (80³) | `0.45` | −0.001068 / −0.001275 / −0.131423 | −0.000075 / −0.000205 / +0.000239 |
| `hf` SCF | BTO-40 | `0.45+t3.8` | +0.035376 | −0.001357 |

Under identical inputs, native LibRI PBE0 diverged on five-atom BaTiO₃ in both default and damped mixing (`drho ≈ 0.04–0.05`) and produced unphysical stresses on Si₈ (−3357 kbar) and MgO₈ (−33607 kbar), whereas RI-RS PBE0 converged cleanly on all cells (including 2×1×1 k-meshes on Si₈ and BTO₅) with five-point-verified stresses. One extra dense-grid HF displacement point (`dense-hf` BTO₅ `dx2` at 144³) hit the wall-time limit; all other 239 cases completed.
## Raw inputs and outputs

Sanitized representative ABACUS input decks (`INPUT`, `KPT`, `STRU`) and full `running_scf.log` outputs (preserving SCF convergence, `!FINAL_ETOT_IS`, forces, stress, and timers; excluding large binary restarts/wavefunctions):

| Case | Raw directory |
|---|---|
| Si₈ PBE0 (Γ, γ = 0.45) | [runs/si8-pbe0](runs/si8-pbe0) |
| MgO₈ PBE0 (Γ, γ = 0.45) | [runs/mgo8-pbe0](runs/mgo8-pbe0) |
| BaTiO₃ 5-atom PBE0 (Γ, γ = 0.45) | [runs/bto5-pbe0](runs/bto5-pbe0) |
| BaTiO₃ 40-atom PBE0 (Γ, γ = 0.45, `:tail=3.8`) | [runs/bto40-pbe0](runs/bto40-pbe0) |
| BaTiO₃ 40-atom HF (Γ, γ = 0.45, `:tail=3.8`) | [runs/bto40-hf](runs/bto40-hf) |
| Si₈ PBE0 (2×1×1 k-mesh, γ = 0.45) | [runs/si8-pbe0-2x1x1](runs/si8-pbe0-2x1x1) |
| BaTiO₃ 5-atom PBE0 (2×1×1 k-mesh, γ = 0.45) | [runs/bto5-pbe0-2x1x1](runs/bto5-pbe0-2x1x1) |
