# Variational RI-RS benchmarks for ABACUS

**[Accuracy validation and reproducibility index](ACCURACY_VALIDATION.md)** · [Metallic Ag and smearing](20-metal-ag-smearing/README.md)

This repository collects inputs and measured results for variational real-space resolution of the identity (RI-RS) in ABACUS. The original four suites contain 29 input decks. Sixteen additional studies cover accuracy, memory, parallel scaling, GPU derivatives, distributed multi-k exchange, linear-scaling O(N) local-domain RI-RS, post-SCF virtual bands, comparisons across 18 structures, three follow-up fixes, four-center reference calculations, local fitting diagnostics and metallic Ag. See [RFC #8649](https://github.com/deepmodeling/abacus-develop/issues/8649) and [draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650). Calculations used the [Open-SAI](https://www.open-sai.com/?lang=en-US) cluster.

Start with the [shared files and preparation commands](pseudopotentials_orbitals/README.md) for suites 01–04. For the later studies, see [additional inputs](#additional-inputs) and [software](#software). The measurements below come from the development builds documented in each study. For historical reproduction, use the revision and settings from that study. Suites 01–08 predate the integrated range split, local fitting and virtual bands.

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

## Archived studies

| Study | What the measurements establish |
|---|---|
| [05 · Same-NAO forces](05-nao-force-waterfall/README.md) | Recalculate two reference levels from 24 displaced energies and isolate the original RI-RS force discrepancy. |
| [06 · Block sparsity](06-block-sparsity/README.md) | Compare atom-block retention and positive definiteness with estimated host and GPU capacity. |
| [07 · MPI grids](07-mpi-grids/README.md) | Check ownership, empty tiles and numerical differences with and without the Mp libraries. |
| [08 · Screened quadrature](08-quadrature-tail/README.md) | Compare equal-radius partitions and auxiliary support against both reference levels, then examine stress and runtime. |
| [09 · Range split](09-gamma-split/README.md) | Split the three-center Coulomb kernel at γ for faster supercell HSE06 and untruncated PBE0 / HF with analytic forces and stress. |
| [10 · Force and stress scaling](10-force-stress-scaling/README.md) | Measure time and memory for distorted BaTiO₃ cells with 40, 135 and 320 atoms. [Results](10-force-stress-scaling/quick_benchmark.csv) include five converged RI-RS runs and three native LibRI memory failures. |
| [11 · GPU forces and stress](11-force-stress-gpu/README.md) | At Γ the shared final stage sped up by 1.62×, 1.40× and 1.34× on BTO-40, 135 and 320. Compare fixed-state derivatives and independent SCF results. |
| [12 · Distributed multi-k exchange](12-multik-distributed-qgroup/README.md) | BTO-135 converged with forces and stress at 2×2×2 in 6 h 29 min 55 s (39.99 GiB host, 5,748 MiB peak per GPU). The cancelled 3×3×3 run completed five EXX rounds. Separate q-group tests cover single-GPU and distributed fits. |
| [13 · Local-domain RI-RS](13-linear-scaling-on/README.md) | At [`aa80e103`](https://github.com/Stardust0831/abacus-develop/commit/aa80e103e527f7e447268f9f71a202bc714646ef), eight V100s completed SCF, forces and stress on 135, 320 and 500 atoms. The 720- and 1,000-atom capacity runs completed four and six EXX updates, respectively. The 1,000-atom run reached a sampled 109.40 GiB of 120 GiB before the time limit. Earlier dense comparisons and five-point stress checks remain archived. |
| [14 · Band gap and virtual bands](14-bandgap-virtual-bands/README.md) | Same-NAO exact 4-center (`Scale 0`) band-gap benchmark on Si₈, MgO₈, and BTO₅ plus opt-in post-SCF virtual-band projection (`B` / `B+`), reducing CBM error to 0.002–0.013 meV, lowest-8 empty error to 0.012–0.039 meV, and BTO₅ degeneracy splitting from 5.4926 to 0.00016 meV with zero SCF perturbation. |
| [15 · Diverse systems audit](15-diverse-systems-audit/README.md) | Compare `327b4bee` with native LibRI at `22aecb9c` in 102 runs. Both methods converged in 22 of 25 dense pairs. Five RI-RS derivative checks agreed with finite differences within 0.75 meV/Å or 0.11 kbar. |
| [16 · RI-RS audit fixes](16-rirs-audit-fixes/README.md) | Through `e51fc1eb`, verify Γ projection with 84 physical bands, 1.03–1.47× multi-k speedups on five audit cases and strict cold-start PCG convergence on five supercells. |
| [17 · Four-center references](17-four-center-referee/README.md) | Trace the 23–59 meV/atom HSE06 difference in four condensed systems to the LibRI radial range. Compare 151 converged runs and 12 fixed-orbital projections. |
| [18 · Generalized virtual bands](18-virtual-bands-generalized/README.md) | Test spin-resolved gaps in triplet O₂ and SiV-15, compare one- and four-GPU projections on GaAs-16 and check rejection of metallic Al. |
| [19 · Local fitting warnings](19-linear-self-check-probes/README.md) | Calibrate three warnings on BaTiO₃, GaAs, Al and water. Check the in-memory state and compare six converged SCF pairs. |
| [20 · Metallic Ag and smearing](20-metal-ag-smearing/README.md) | For fcc Ag on a 6³ Gaussian mesh the maximum aligned occupied error was 3.896 meV and the RMS was 0.222 meV. All 14 attempts on Ag-32 remain diagnostics. |

## BTO40 grid accuracy

[Inputs and component tables](01-bto40-grid-accuracy/README.md) pair ideal and distorted 40-atom cells on four V100s. Distortion energy is the total energy of the distorted cell minus that of the ideal cell. The native LibRI reference is 759.206470 meV per cell. The table gives signed errors and maximum absolute and RMS differences over 120 Cartesian force components. Exchange times are means for the distorted cell including the first update.

| Becke grid | Distortion error (meV/cell) | Max force error (eV/Å) | RMS (eV/Å) | Exchange (s) |
|---|---:|---:|---:|---:|
| LibRI | reference | reference | reference | 3.978 |
| 60×434 | +8.179 | 0.022345 | 0.005184 | 10.295 |
| 80×590 | +4.167 | 0.010397 | 0.002433 | 15.012 |
| 60×974 | +1.255 | 0.002819 | 0.000804 | 14.103 |
| 60×1202 | +0.801 | 0.002692 | 0.000700 | 18.654 |
| 256×3470 | +0.426 | 0.002908 | 0.000705 | 199.756 |

The mean RI-RS exchange time fell from 199.756 s at 256×3470 to 14.103 s at 60×974, a speedup of 199.756 / 14.103 = 14.16×. LibRI and RI-RS have different timing boundaries and iteration counts. A separate 0.023 Å rigid shift in x changed the RI-RS and native energies by −4.844854 and −4.817591 meV per cell. Subtracting the native shift leaves −0.027263 meV per cell and a maximum force residual of 0.00011304 eV/Å.

## Stress and charged polarons

The [neutral strain and charged-cell tests](02-bto40-stress-polaron/README.md) use 60×974 quadrature. At a strain step of 0.0001, the analytic xx and xy stresses were −60.82443 and +0.15695 kbar. Central differences gave −60.91005 and +0.14577 kbar. The corresponding absolute differences were **0.08563 and 0.01118 kbar**.

| Cell and method | Electrons | Occupied ↑ / ↓ | Net moment (μB) | Ti1 moment (μB) | Max force difference vs LibRI (eV/Å) |
|---|---:|---:|---:|---:|---:|
| BTO40 LibRI | 321 | 161 / 160 | +1 | +0.820785 | reference |
| BTO40 RI-RS | 321 | 161 / 160 | +1 | +0.833002 | 0.00370849 |
| BTO135 RI-RS | 1081 | 540 / 541 | −1 | −0.789301 | unavailable |

Both charged cells contain one extra electron with unconstrained collinear spin. The small-cell comparison used a converged native seed. The larger cell reversed its initial spin and continued from a mixed-operator checkpoint. The [polaron report](02-bto40-stress-polaron/REPORT.md) describes the selected Ti³⁺ branches and the limits of cold-start comparisons.

## Distributed solver scaling

The [scaling data](03-bto-scale-135-320-500/RESULTS.md) cover complete distorted-cell HSE calculations with forces. Slurm elapsed time includes an ideal-cell run. The comparable diagonalization timer is the reporting rank's `hamiltSolvePsiK` time per call. The speedup is the ScaLAPACK time divided by the cuSOLVERMp time. The last column compares entire allocations across different builds.

| Atoms | V100s | cuSOLVERMp elapsed (s) | ScaLAPACK / cuSOLVERMp (s/call) | Diagonalization speedup | End-to-end speedup |
|---:|---:|---:|---:|---:|---:|
| 135 | 4 | 1527 | 2.1934 / 0.6985 | 3.14× | 1.16× |
| 320 | 8 | 2931 | 22.6214 / 2.0721 | 10.92× | 1.66× |
| 500 | 8 | 6441 | unavailable / 4.2508 | unavailable | unavailable |

The two complete solver pairs agreed to 10⁻¹⁰ eV/Å in every printed force component. At 500 atoms only cuSOLVERMp completed the hybrid run. Separate cold-start data cover cuSOLVERMp, ELPA GPU and ScaLAPACK.

## General k points in distorted Si

The [first study](04-kpoints-si-bto5/round-1/REPORT.md) used a two-atom cell, 8 bohr TZDP orbitals and a 0.080 Å displacement. On fine grids the maximum force differences against LibRI were 0.000895, 0.001748 and 0.001904 eV/Å at 2³, 3³ and 4³. The [second study](04-kpoints-si-bto5/round-2/REPORT.md) compared the fixed first-round build and an optimized build on eight V100s within each job.

| Mesh | Becke grid | Previous / optimized max error (eV/Å) | LibRI / previous / optimized exchange (s) | LibRI / optimized wall (s) |
|---|---|---:|---:|---:|
| 2³ | 60×974 | 0.007121 / 0.002101 | 0.146 / 0.544 / 0.362 | 39.46 / 42.44 |
| 4³ | 60×974 | 0.008294 / 0.002311 | 0.928 / 34.631 / 5.933 | 72.21 / 131.18 |
| 2³ | 60×1202 | 0.004704 / 0.001469 | 0.148 / 0.541 / 0.414 | 43.76 / 45.08 |
| 4³ | 60×1202 | 0.005448 / 0.001597 | 0.840 / 26.204 / 6.317 | 68.71 / 134.45 |

The optimized method remained slower than native LibRI. [BTO5 inputs](04-kpoints-si-bto5/README.md) are included for diagnosis of an anomalous native solution and an independent force check.

## Software

The data span development builds of ABACUS v3.11.0-beta15. See the [RI-RS module guide](https://github.com/Stardust0831/abacus-develop/blob/f40aa2c444b5eb4a1539c2aa44e45a44f3d20b7f/source/source_lcao/module_ri/ri_rs/README.md) for current runtime options. Earlier suite guides record their original launch settings. Diagnostic probes and binaries are omitted.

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

The calculations used the [Open-SAI cluster](https://www.open-sai.com/?lang=en-US), 1–8× NVIDIA V100-SXM2-16GB.
