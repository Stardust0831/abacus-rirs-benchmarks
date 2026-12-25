# Band gap and post-SCF virtual-band exchange projection for RI-RS

This study benchmarks occupied and unoccupied (virtual) Kohn–Sham spectra of variational real-space resolution of the identity (RI-RS) against RI-free exact four-center FFT-Poisson exchange (`Scale 0`), same-auxiliary-basis global RI-V (`Scale 1`), and native LibRI, and evaluates the opt-in post-SCF virtual-band exchange projection (`RIRS_VIRTUAL_BANDS` / `RIRS_VIRTUAL_RESIDUAL`). All calculations ran on the [Open-SAI](https://www.open-sai.com/?lang=en-US) cluster (16 GiB Tesla V100-SXM2 GPUs) using ABACUS `v3.11.0-beta15` (CUDA 12.9.1, LibRI-gpu, LibXC CUDA, `OMP_NUM_THREADS=1`).

All compared methods on a given cell share identical NAO orbitals, ONCV pseudopotentials, charge FFT grids (`144³` for Si₈, `108³` for MgO₈ / BTO₅ / BTO₄₀, `72³` for Si₂), cutoffs (`ecutwfc = 100 Ry`, `ecutrho = 400 Ry`), `scf_thr = 1e-9`, `symmetry = -1`, `ks_solver = scalapack_gvx`, `smearing_method = fixed`, `exx_separate_loop = 1`, and `out_band = 1 8`. The post-SCF virtual-band calculations correspond to [PR #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) (`experiment/outer-ri-inner-rirs-20261222 @ 4bb49d14`) using `ABACUS_POLARON=bilateral`, `RIRS_RAW=II`, `RIRS_ADAPT=1`, `RIRS_ALPHA=6`, `RIRS_GAMMA=0.45`, `RIRS_COMPACT=1`, `RIRS_QUAD="60x974:0:1e-12:becke2:equal:tail=3.8"`, `RIRS_LIB=/path/to/build/fine.so`, `RIRS_VIRTUAL_BANDS="16"` (or `"200"` for full virtual space), and for Γ HSE06 `B+`, `RIRS_VIRTUAL_RESIDUAL="56 8 16"` (verify `RIRS_VIRTUAL_BEGIN`, `RIRS_VIRTUAL_STATE,0,0,0`, and `RIRS_VIRTUAL_END` in stdout).

## 1. HSE06 Γ-point accuracy vs. RI-free exact 4-center (`Scale 0`)

Because variational RI-RS fits the occupied pair-product space `span{ψ_i ψ_j}`, occupied eigenvalues and total/exchange energies match exact four-center exchange to sub-meV accuracy (`0.053–0.170 meV` max occupied error on Si₈, MgO₈, and BTO₅), whereas virtual orbitals on very small Γ-point cells experience an upward shift because occupied-virtual pair densities `ψ_i ψ_a` partially lie in the orthogonal complement of the small occupied pair space.

Enabling the opt-in post-SCF projection onto the unoccupied subspace resolves this shift without modifying the converged SCF density, wavefunctions, occupied spectrum, energy, forces, or stress:

- **`B`** (`RIRS_VIRTUAL_BANDS`): projects exact RI-V exchange onto the virtual subspace, matching same-PCA global RI-V (`Scale 1`) to `0.013–0.027 meV` across the lowest 8 virtual bands.
- **`B+`** (`RIRS_VIRTUAL_RESIDUAL="56 8 16"`): adds the low-frequency (`|G| ≤ 8 bohr⁻¹` on a `56³` FFT mesh, lowest 16 virtual bands) Coulomb norm of the pair-density residual outside the auxiliary basis for real screened Γ-point runs.

All errors below are relative to converged RI-free exact four-center `Scale 0` (`NAO_FFT_N = 108`, verified against `144³` on Si₈ to `< 1.13e-5 meV` for all occupied and lowest 8 empty bands). Units are eV for `E_gap` and meV for errors and splittings; `Δ = method − Scale 0`. Full data live in [scale0_bandgap_summary.csv](scale0_bandgap_summary.csv), [virtual_bands_key_results.csv](virtual_bands_key_results.csv), and [bto5_splitting.csv](bto5_splitting.csv).

| System | Method | Converged | E_gap (eV) | ΔVBM (meV) | ΔCBM (meV) | ΔE_gap (meV) | Lowest-8 empty abs max / RMS (meV) | Lowest-8 empty VBM-aligned max / RMS (meV) | Max empty degen. split (meV) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Si-8** | `Scale 0` (exact 4-center) | yes | 2.146101 | 0.000 | 0.000 | 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | — |
| Si-8 | `Scale 1` (global RI-V, `pca=1e-4`) | yes | 2.146105 | +0.010 | +0.014 | +0.004 | 0.028 / 0.019 | 0.018 / 0.010 | — |
| Si-8 | Native LibRI (default `p4, r1.5`) | yes | 2.135297 | +13.884 | +3.080 | −10.804 | 5.444 / 3.838 | 10.804 / 10.211 | — |
| Si-8 | Native LibRI (tight `ns, p6, r4.2`) | yes | 2.142079 | +5.456 | +1.434 | −4.022 | 4.210 / 2.397 | 4.123 / 3.569 | — |
| Si-8 | RI-RS SCF raw (`p4, α=6`) | yes | 2.194592 | −0.035 | +48.456 | +48.491 | 51.873 / 49.668 | 51.909 / 49.703 | — |
| Si-8 | **RI-RS + post-SCF `B` (full window)** | yes | 2.146155 | −0.035 | +0.018 | +0.053 | **0.028 / 0.021** | **0.063 / 0.056** | — |
| Si-8 | **RI-RS + post-SCF `B+` (`56³, G≤8`)** | yes | 2.146138 | −0.035 | **+0.0020** | **+0.037** | **0.012 / 0.005** | **0.047 / 0.036** | — |
| **MgO-8** | `Scale 0` (exact 4-center) | yes | 8.411964 | 0.000 | 0.000 | 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | — |
| MgO-8 | `Scale 1` (global RI-V, `pca=1e-4`) | yes | 8.411958 | +0.159 | +0.153 | −0.006 | 1.269 / 0.800 | 1.110 / 0.683 | — |
| MgO-8 | Native LibRI (default `p4, r1.5` & `p4`) | **diverged** | 0.003–0.104 | — | — | — | — | — | — |
| MgO-8 | Native LibRI (tight `ns, p6, r4.2`) | yes | 8.380289 | +22.060 | −9.616 | −31.675 | 16.021 / 11.845 | 31.675 / 24.232 | — |
| MgO-8 | RI-RS SCF raw (`p4, α=6`) | yes | 8.489927 | +0.169 | +78.131 | +77.962 | 260.123 / 174.055 | 259.954 / 173.902 | — |
| MgO-8 | **RI-RS + post-SCF `B` (full window)** | yes | 8.411930 | +0.169 | +0.134 | −0.035 | **1.242 / 0.783** | **1.073 / 0.661** | — |
| MgO-8 | **RI-RS + post-SCF `B+` (`56³, G≤8`)** | yes | 8.411809 | +0.169 | **+0.0134** | −0.156 | **0.039 / 0.022** | **0.167 / 0.152** | — |
| **BTO-5** | `Scale 0` (exact 4-center) | yes | 6.316775 | 0.000 | 0.000 | 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000000 |
| BTO-5 | `Scale 1` (global RI-V, `pca=1e-4`) | yes | 6.316783 | +0.100 | +0.108 | +0.008 | 0.222 / 0.142 | 0.122 / 0.062 | 0.000000 |
| BTO-5 | Native LibRI (all 7 SCF variants) | **diverged** | 0.01–0.25 | — | — | — | — | — | — |
| BTO-5 | RI-RS SCF raw (`p4, α=6`) | yes | 6.335749 | +0.110 | +19.084 | +18.974 | 101.142 / 56.455 | 101.032 / 56.364 | **5.492619** |
| BTO-5 | **RI-RS + post-SCF `B` (full window)** | yes | 6.316779 | +0.110 | +0.114 | +0.004 | **0.228 / 0.148** | **0.118 / 0.061** | **0.000001** |
| BTO-5 | **RI-RS + post-SCF `B+` (`56³, G≤8`)** | yes | 6.316672 | +0.110 | **+0.0076** | −0.102 | **0.018 / 0.013** | **0.106 / 0.098** | **0.000164** |

Notes:
- Occupied eigenvalues are unchanged by post-SCF projection: across all occupied bands, max absolute error vs. `Scale 0` is `0.053 meV` (Si₈), `0.170 meV` (MgO₈), and `0.110 meV` (BTO₅); exchange energy errors are `+0.260`, `+1.423`, and `+0.671 meV`.
- On MgO₈, `B+` lowers the absolute lowest-8 empty band error from `1.242 meV` (inherent to the auxiliary basis in `Scale 1` as well) to `0.039 meV`; `ΔE_gap = ΔCBM − ΔVBM` shifts from `−0.035` to `−0.156 meV` purely because the untouched VBM retains `+0.169 meV`.
- On BTO₅, the exact doubly degenerate empty pairs (CBM 21–22, 24–25, 26–27) split by up to `5.492619 meV` in raw small-cell RI-RS SCF (`0.000001 meV` for occupied VBM 19–20), dropping to `0.000001 meV` with `B` and `0.000164 meV` with `B+` (no artificial averaging).

## 2. Multi-k automatic convergence (`Si-2`) and matched-convention PBE0 (`massidda`)

Because the RI-RS occupied pair space grows with the Born–von Karman supercell / k-point count, the raw RI-RS virtual-band shift automatically decays on larger meshes and supercells. Since the `Scale 0` reference solver only implements screened HSE06 (`ω > 0`), multi-k `Si-2` and untruncated `PBE0` (`exx_singularity_correction = massidda` for both RI-RS and native LibRI) are compared against tight unscreened native LibRI (`exx_v/c/dm_threshold = 0`, `pca = 1e-6`, `rmesh = 4.2` for HSE06 multi-k and `5.0` for PBE0; frozen-density single-step for PBE0 BTO₅ because native LibRI SCF diverges). Note that mixing ABACUS PBE0's default `spencer` spherical cutoff with `massidda` introduces a spurious `−169.343 meV` gap offset on Si₈.

| System & Functional | Method | E_gap (eV) | ΔVBM (meV) | ΔCBM (meV) | ΔE_gap (meV) | ΔΓ-direct (meV) | Lowest-8 empty VBM-aligned max / RMS (meV) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Si-2 `2×2×2` (HSE06)** | RI-RS SCF raw | 1.735909 | −3.856 | +4.285 | +8.140 | +9.826 | 48.639 / 28.732 |
| Si-2 `2×2×2` (HSE06) | RI-RS + post-SCF `B` (16 bands) | 1.731978 | −3.856 | +0.354 | +4.209 | +0.190 | 5.362 / 2.880 |
| **Si-2 `3×3×3` (HSE06)** | RI-RS SCF raw | 1.416924 | −2.215 | −0.675 | +1.540 | −0.654 | 6.721 / 2.772 |
| Si-2 `3×3×3` (HSE06) | RI-RS + post-SCF `B` (16 bands) | 1.416765 | −2.215 | −0.834 | +1.381 | −1.188 | 4.975 / 1.332 |
| **Si-8 Γ (PBE0 `massidda`)** | RI-RS SCF raw | 2.422799 | −5.712 | +46.524 | +52.236 | +52.236 | 55.742 / 52.969 |
| Si-8 Γ (PBE0 `massidda`) | RI-RS + post-SCF `B` (full) | 2.374626 | −5.712 | −1.649 | +4.064 | +4.064 | 4.160 / 3.619 |
| **MgO-8 Γ (PBE0 `massidda`)** | RI-RS SCF raw | 7.398578 | −14.900 | +82.918 | +97.818 | +97.818 | 250.441 / 176.739 |
| MgO-8 Γ (PBE0 `massidda`) | RI-RS + post-SCF `B` (full) | 7.324578 | −14.900 | +8.918 | +23.818 | +23.818 | 23.818 / 17.760 |
| **BTO-5 Γ (PBE0 `massidda`, frozen ref)** | RI-RS SCF raw | 4.805669 | −2.841 | +17.851 | +20.692 | +20.692 | 101.535 / 56.146 |
| BTO-5 Γ (PBE0 `massidda`, frozen ref) | RI-RS + post-SCF `B` (full) | 4.787390 | −2.841 | −0.428 | +2.413 | +2.413 | 6.928 / 3.359 |

Remaining differences vs. tight native LibRI on multi-k and PBE0 include native LibRI's own two-center RI-LVL error (compare `ΔVBM = −5.5 meV` on Si₈ and `−22.1 meV` on MgO₈ in HSE06 against `Scale 0`).

## 3. State invariance and BTO-40 supercell cost

- **In-process state invariance** ([invariance.csv](invariance.csv)): Across all 30 post-SCF runs, `ΔE_tot = 0.0 Ry` and `ΔE_exx = 0.0 Ry` before vs. after projection. Across all 10 full-audit runs (covering every primary system), maximum changes in occupied eigenvalues, occupation weights, and projected orbital coefficients are identically `0.0 / 0.0 / 0.0`.
- **Independent off vs. on toggle check** ([off_on.csv](off_on.csv), MgO₈ HSE06 with `cal_force = 1`, `cal_stress = 1`): toggling `RIRS_VIRTUAL_BANDS` off vs. on yields max differences of `6.37e-12 eV` (`E_tot`), `0.0 eV` (`E_exx`), `2.70e-13 eV` (occupied eigenvalues), `5.84e-11` (density matrix), **`3.00e-10 eV/Å`** across 24 force components, and **`7.70e-9 kbar`** across 9 stress components.
- **Supercell cost (`BTO-40`, HSE06 Γ, 1× V100-16GB)**: standalone post-SCF `B` over 16 virtual bands (`nbands = 176`, `nocc = 160`) takes **`34.70 s`** (less than one SCF EXX update, averaging `42.92 s`) with a peak GPU memory of **`2,214 MiB`** during post-processing (below the `2,824 MiB` SCF peak), shifting the raw RI-RS CBM by only **`−0.337 meV`** (confirming automatic convergence on larger cells).

## 4. Build and unit-test matrix

Verified on Open-SAI (ABACUS `v3.11.0-beta15`, CUDA 12.9.1) across three configurations via `ctest --test-dir build/source/source_lcao/module_ri --output-on-failure --no-tests=error`:

- CPU-only (`USE_CUDA=OFF`): **41/41** RI/RI-RS CTests passed
- CUDA without cuBLASMp/cuSOLVERMp: **47/47** RI/RI-RS CTests passed
- CUDA with cuBLASMp/cuSOLVERMp: **47/47** RI/RI-RS CTests passed

## 5. Summary CSVs and raw inputs/outputs

Summary tables in this directory:
- [scale0_bandgap_summary.csv](scale0_bandgap_summary.csv) — full 131-run reference table (`Scale 0`, `Scale 1`, native LibRI, and raw RI-RS across HSE06 frozen/SCF, PBE0 `massidda`/`spencer`, and multi-k Si₂)
- [virtual_bands_key_results.csv](virtual_bands_key_results.csv) — post-SCF `A` / `B` / `B+` accuracy metrics across windows and reference baselines
- [bto5_splitting.csv](bto5_splitting.csv) — per-doublet degeneracy splitting on BTO₅
- [invariance.csv](invariance.csv) — in-process pre/post state invariance audit
- [off_on.csv](off_on.csv) — independent off/on toggle comparison on MgO₈ (energies, eigenvalues, density matrix, forces, stress)

Representative sanitized inputs and outputs under [`runs/`](runs/) (stage pseudopotentials and orbitals as noted in the [repository root guide](../README.md#additional-inputs); omit `init_wfc` / `read_file_dir` for cold-start SCF):

| Case | Description | Directory | Files |
|---|---|---|---|
| `si8_hse` | Si₈ HSE06 Γ (`B` / `B+` / `A`, full audit) | [runs/si8_hse](runs/si8_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `mgo8_hse` | MgO₈ HSE06 Γ (`B` / `B+` / `A`, full audit) | [runs/mgo8_hse](runs/mgo8_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `bto5_hse` | BTO₅ HSE06 Γ (`B` / `B+` / `A`, full audit) | [runs/bto5_hse](runs/bto5_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `si2_k2_hse` | Si₂ `2×2×2` HSE06 (`B` / `A`, 16 bands) | [runs/si2_k2_hse](runs/si2_k2_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `si2_k3_hse` | Si₂ `3×3×3` HSE06 (`B` / `A`, 16 bands) | [runs/si2_k3_hse](runs/si2_k3_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `bto40_hse` | BTO₄₀ HSE06 Γ (standalone `B`, 16 bands, `34.70 s`) | [runs/bto40_hse](runs/bto40_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt`, `virtual_stdout.txt` |
| `scale0_si8_hse` | Si₈ HSE06 Γ RI-free exact 4-center (`Scale 0`) | [runs/scale0_si8_hse](runs/scale0_si8_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt` |
| `scale0_mgo8_hse` | MgO₈ HSE06 Γ RI-free exact 4-center (`Scale 0`) | [runs/scale0_mgo8_hse](runs/scale0_mgo8_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt` |
| `scale0_bto5_hse` | BTO₅ HSE06 Γ RI-free exact 4-center (`Scale 0`) | [runs/scale0_bto5_hse](runs/scale0_bto5_hse/) | `INPUT`, `KPT`, `STRU`, `running_scf.log`, `eig_occ.txt` |
