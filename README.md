# Variational RI-RS benchmarks for ABACUS

Measurements for [RFC #8649](https://github.com/deepmodeling/abacus-develop/issues/8649) and [draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) cover variational real-space resolution of the identity (RI-RS) in ABACUS. All calculations ran on the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US). Each study identifies the build and settings behind its measurements.

## Executive Summary

| Question | Measured result | Scope and limits |
| --- | --- | --- |
| How accurate is exchange? | [28 of 29 pairs](22-exact-4center-reference-matrix/exchange.csv) were within 1 meV/atom of same-NAO four-center exchange. Median / mean absolute errors were **0.265 / 0.304** for 25 SG15 pairs and **0.260 / 0.255** for four APNS Dojo pairs, in meV/atom. | First exchange on PBE orbitals. LiH HF reached +1.238 meV/atom. [Eight Γ cases](22-exact-4center-reference-matrix/total_energies.csv) also have self-consistent four-center totals. |
| Do forces and stresses follow the energy? | After [upper-triangle assembly](21-shear-stress-upper-triangle/README.md), water-24 xy changed from −1.59067 to **−0.00011 kbar** against its own five-point derivative. The corrected `linear` residual was −0.00078 kbar. Against [four-center SCF derivatives](22-exact-4center-reference-matrix/four_center_fd_force_stress.csv), xy differed by +0.00295 kbar and the first H x force by −0.2853 meV/Å. | The five tested water and CO₂ stresses differed by at most 0.08043 kbar. [CeO₂](24-production-hardening-ceo2/README.md) shows why each fit needs its own energy check. |
| Does dense exchange fit in memory? | [Native LibRI](10-force-stress-scaling/quick_benchmark.csv) ran out of memory on BTO-40 and BTO-135. [Unfolded dense](23-bto-dense-unfolded-scaling/summary.csv) finished BTO-320 on 16 V100s. BTO-500 reached 153.59 GiB host PSS and 11,735 MiB per GPU without an observed OOM. | At 135, 320 and 500 atoms, 16-GPU updates took 110, 1,360 and 5,815 s, consistent with $O(N^3)$. BTO-500 timed out during update 5. |
| How far does local fitting go? | [Eight-GPU `linear`](13-linear-scaling-on/README.md) finished BTO-135, 320 and 500 with derivatives in 826, 4,556 and 5,544 s. At 1,000 atoms it reached 109.40 GiB of 120 GiB. | BTO-720 and 1,000 completed four and six updates only. Local domains target $O(N)$ work. [Check warnings](19-linear-self-check-probes/README.md) for small cells, fractional occupations and tight cutoffs. |
| What works beyond Γ? | [BTO-135 at 2×2×2](12-multik-distributed-qgroup/README.md) finished with forces and stress in 6 h 29 min 55 s. For [fcc Ag](20-metal-ag-smearing/README.md) at 6³ with Gaussian smearing, aligned occupied levels differed from LibRI by 0.222 meV RMS and 3.896 meV maximum. | The BTO 3³ run stopped after five updates. None of the 14 Ag-32 Γ attempts gave a converged dense versus `linear` comparison. The 10 bohr Gaussian local fit encountered nonpositive curvature. |
| Can I use the empty bands? | [Post-SCF projection](14-bandgap-virtual-bands/README.md) reduced conduction-band minimum errors to 0.002–0.013 meV on three Γ cells. [Spin and multi-GPU checks](18-virtual-bands-generalized/README.md) cover B and B+. | The projection rejected metallic Al. Augmented fitting requires one MPI rank. [Failure tests](24-production-hardening-ceo2/virtual_bands.csv) distinguish rejected requests from complete spectra. |

[Accuracy, derivative tables and reproducibility index](ACCURACY_VALIDATION.md) · [Mode switches](#code-version-mode-switches-and-log-verification) · [Build](#software) · [Input preparation](#additional-inputs)

## Archived studies

### A. Accuracy & Exact 4-Center Reference

- [15 · Diverse systems](15-diverse-systems-audit/README.md) compares 25 dense pairs across 18 structures against native LibRI and records failed screens.
- [17 · Four-center attribution](17-four-center-referee/README.md) separates radial range, screening and fitting errors in HSE06.
- [22 · Reference matrix](22-exact-4center-reference-matrix/README.md) extends the comparison to SG15 and Dojo, global RI-V, 200 Ry plane waves and self-consistent numerical derivatives.
- [20 · Metallic fcc Ag](20-metal-ag-smearing/README.md) compares Gaussian, Fermi–Dirac and Methfessel–Paxton occupations and retains failed local fits.

### B. Analytic Forces, Stress & Finite-Difference Checks

<a name="stress-and-charged-polarons"></a>

- [02 · BTO-40 stress and polarons](02-bto40-stress-polaron/README.md) checks neutral strains and [charged spin branches](02-bto40-stress-polaron/REPORT.md).
- [05 · Same-NAO forces](05-nao-force-waterfall/README.md) reconstructs frozen and self-consistent forces from 24 displaced energies.
- [08 · Screened quadrature](08-quadrature-tail/README.md) tests equal-radius partitions and auxiliary support against both references.
- [10 · Force and stress scaling](10-force-stress-scaling/README.md) records completed derivatives and three native memory failures.
- [11 · GPU derivatives](11-force-stress-gpu/README.md) separates fixed-state agreement from independent SCF timing.
- [21 · Shear stress](21-shear-stress-upper-triangle/README.md) traces the water discrepancy to exchange assembly and retests dense and local fits.
- [24 · CeO₂ derivatives](24-production-hardening-ceo2/README.md#native-shear) compares zz energy curves and reproduces native shear asymmetry.

### C. Large-Supercell Scaling: Dense vs O(N) Linear

<a name="bto40-grid-accuracy"></a>
<a name="distributed-solver-scaling"></a>

- [01 · BTO-40 grid accuracy](01-bto40-grid-accuracy/README.md) compares distortion energies, forces and exchange times.
- [03 · Distributed solvers](03-bto-scale-135-320-500/RESULTS.md) measures diagonalization on 135–500 atoms.
- [06 · Block sparsity](06-block-sparsity/README.md) examines retention, memory and positive definiteness.
- [07 · MPI grids](07-mpi-grids/README.md) checks ownership, empty tiles and distributed solver libraries.
- [13 · Local domains](13-linear-scaling-on/README.md) separates full derivative runs through 500 atoms from capacity tests through 1,000.
- [23 · Dense without subcell folding](23-bto-dense-unfolded-scaling/README.md) matches structures and k points to study 13 and reports solver, thread and GPU differences.

### D. Range Split, Multi-k & Virtual Bands

<a name="general-k-points-in-distorted-si"></a>

- [04 · Si and BTO-5](04-kpoints-si-bto5/README.md) includes the [initial Si mesh scan](04-kpoints-si-bto5/round-1/REPORT.md) and [optimized repeat](04-kpoints-si-bto5/round-2/REPORT.md).
- [09 · Range split](09-gamma-split/README.md) checks HSE06, PBE0 and HF forces and stress.
- [12 · Distributed Bloch exchange](12-multik-distributed-qgroup/README.md) compares momentum-transfer groups and multi-k performance.
- [14 · Band gaps](14-bandgap-virtual-bands/README.md) benchmarks projected virtual levels against direct four-center references.
- [18 · Generalized virtual bands](18-virtual-bands-generalized/README.md) tests spin, smearing, degeneracy and multiple GPUs.

### E. Audit Hardening & Diagnostic Probes

- [16 · Audit fixes](16-rirs-audit-fixes/README.md) checks projection windows, multi-k speedups and cold-start PCG convergence.
- [19 · Local fitting warnings](19-linear-self-check-probes/README.md) calibrates domain coverage, fractional occupation and outer-shell weight.
- [24 · Convergence and exit status](24-production-hardening-ceo2/README.md) tests single-loop Broyden, outer-loop caps and unsupported multi-rank fits.

<a name="code-version-mode-switches-and-log-verification-4bb49d14"></a>

## Code version, mode switches, and log verification

[Draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) at [`f40aa2c4`](https://github.com/Stardust0831/abacus-develop/commit/f40aa2c444b5eb4a1539c2aa44e45a44f3d20b7f) builds RI-RS into `abacus_std_gpu`. The separate `fine.so` plugin, `RIRS_LIB` and earlier SCF switches such as `ABACUS_POLARON`, `RIRS_ALPHA`, `RIRS_QUAD`, `RIRS_GAMMA` and `RIRS_LINEAR` have been removed. Select the exchange method in `INPUT`. Omitting `exx_rirs` or setting `exx_rirs off` keeps native LibRI.

For a real Γ HSE06 calculation with an LCAO basis, use a complete mesh and disable symmetry reduction. This example uses six interpolation points per orbital.

```text
symmetry -1
exx_real_number 1
exx_rirs alpha=6,compact=1,ks_release=1,grid=60x974:0:1e-12:becke2:equal:tail=3.8
```

Direct quadrature now runs without assuming a repeating subcell. The `TranslationGrid` folding shortcut has been removed. The old `anchored` grid modifier and `fourier_direct` option are rejected. MPI ranks distribute Γ integration centers and exchange bounded row panels. The physical Bloch mesh, momentum transfers and lattice translations of the Hamiltonian remain in use.

Use a single comma-separated value without spaces. For unsplit HSE06 the only required option is `alpha`, a positive integer. The examples use a specific quadrature grid. Check its convergence for your system. Both `compact` and `ks_release` default to `0`.

| Mode | Settings | Check in `running_scf.log` | Related studies |
|---|---|---|---|
| Dense Γ HSE06 | Use the example above for distributed direct quadrature. | `RI-RS Gamma`, `gamma 0` | [10](10-force-stress-scaling/README.md), [11](11-force-stress-gpu/README.md) |
| Range split at Γ | Append `,gamma=0.45` to the example. The split must exceed the physical screening parameter. For PBE0 or HF also set `exx_singularity_correction massidda` on its own line. | `RI-RS Gamma`, `gamma 0.45` | [09](09-gamma-split/README.md) |
| Multi-k Bloch | Use a complete rectangular mesh and `exx_real_number 0`. Keep `alpha` and `grid`. The defaults are `q_group_size=auto,q_reuse=1`. A fixed group size must divide the MPI rank count. | `RI-RS Bloch` | [12](12-multik-distributed-qgroup/README.md) |
| Local Γ HSE06 | Append `,linear=atom:rq=18:ro=18:it=256:tol=1e-7:ftol=1e-8:tail=3.8` to the unsplit example. This uses block-sparse D/H with node-shared D and fitted coefficients. Local fitting requires real Γ and excludes `gamma`. | `RI-RS local` | [13](13-linear-scaling-on/README.md) |

Local fitting also accepts `linear=cell` or `linear=cluster` for spatial grouping. Append `:mix=1` to the local setting for distributed symmetric operator mixing with `exx_separate_loop 1` and `exx_mixing_beta 1`. The default is `:mix=0`.

**Post-SCF virtual bands** ([study 14](14-bandgap-virtual-bands/README.md)) retain separate, optional environment settings. For a converged, closed-shell dense Γ HSE06 run on one MPI rank, set `exx_separate_loop 1` and `out_band 1 8` in `INPUT`. Set `RIRS_VIRTUAL_BANDS="2 4"` for the RI-V projection (B). Add `RIRS_VIRTUAL_FIT="0.01 2"` and `RIRS_VIRTUAL_ALPHA=6` for an augmented fit (A), or `RIRS_VIRTUAL_RESIDUAL="24 4 4"` for the residual correction (B+). These are small test windows. Converge the virtual space and residual grid independently. Check stdout for `RIRS_VIRTUAL_BEGIN`, the projected bands, `RIRS_VIRTUAL_STATE,0,0,0` and `RIRS_VIRTUAL_END`.

[Study 18](18-virtual-bands-generalized/README.md) gives B and B+ examples with collinear spin, small Fermi–Dirac smearing and multiple GPUs. For local Γ fitting, [study 19](19-linear-self-check-probes/README.md) shows the coverage, partial-occupation and outer-shell warnings in `warning.log`.

## Software

The data span ABACUS v3.11.0-beta15 and beta16 development builds. See the [RI-RS module guide](https://github.com/Stardust0831/abacus-develop/blob/f40aa2c444b5eb4a1539c2aa44e45a44f3d20b7f/source/source_lcao/module_ri/ri_rs/README.md) for runtime options at `f40aa2c4`. Earlier suite guides record their original launch settings. Diagnostic probes and binaries are omitted.

For the public build use CUDA with cuBLAS and cuSOLVER, MPI, ScaLAPACK, Libxc, LibRI with GPU support, LibComm and the corresponding DDLA dependency. From the ABACUS source root, configure dependency paths for the local installation and build for V100 (SM 70).

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DUSE_CUDA=ON \
  -DCMAKE_CUDA_ARCHITECTURES=70 -DENABLE_LIBRI=ON -DENABLE_LIBRI_GPU=ON \
  -DENABLE_LIBXC=ON -DENABLE_ELPA=OFF
cmake --build build --target abacus_std_gpu
```

Run the resulting `abacus_std_gpu` executable with the selected `INPUT`. Set `OPENBLAS_NUM_THREADS=1` and match `OMP_NUM_THREADS` to the cores per MPI rank. The example uses `alpha=6`, independent of the HSE exchange fraction.

```math
N_{\mathrm{grid}} = 6\,N_{\mathrm{AO}}
```

For distributed dense operations add `-DENABLE_CUBLASMP=ON -DENABLE_CUSOLVERMP=ON` at configure time and provide the corresponding libraries. With both options off, the local solver uses one GPU even when multiple ranks integrate. For the small cells that use GPU XC, configure `ENABLE_LIBXC_CUDA=ON` with a CUDA-enabled Libxc.

## Additional inputs

For studies 15–20, [stage an archived run](pseudopotentials_orbitals/README.md#studies-15-and-16) with the StandardOrbitals archive or, for BaTiO₃, AllOrbitals.

Stage a fresh directory with `INPUT`, `STRU` and `KPT` from the chosen case. The filenames in `STRU` specify all required species. Suites 05 and 07 use relative paths. Suite 06 reuses the distorted cells in 01 and 03. Suite 08 shares the small-cell geometries in 05 and the large-cell geometries in 01 and 03.

* For Si₂, Si₈ and the eight-atom MgO cell, [prepare.py](pseudopotentials_orbitals/prepare.py) stages the included ABACUS test orbitals. Use the repository's 8 bohr Mg and O orbitals for MgO. The USTC archive contains different files with the same names.
* For BaTiO₃ in these additional studies, take the three UPFs from [pseudopotentials_orbitals](pseudopotentials_orbitals/) and the three 10 bohr DZP orbitals from the [USTC archive](pseudopotentials_orbitals/README.md). Use the ordinary Ba, Ti and O entries in [files.csv](pseudopotentials_orbitals/files.csv), including for the five-atom cell here. The `bto5/` variants belong to suite 04.

Studies 21–24 provide selected input decks and text excerpts. Place the files named by `STRU` beside the input in a fresh run directory. Use the [Dojo manifest](22-exact-4center-reference-matrix/dojo.csv) for the four Dojo cases and the [basis identifiers](24-production-hardening-ceo2/basis.csv) for study 24. Special four-center evaluators, saved density matrices and site-specific Ce files are outside the archive. Studies 01–08 predate the integrated range split and local fitting. Consult each study before using historical switches.
