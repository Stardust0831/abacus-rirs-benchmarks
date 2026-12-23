# Variational RI-RS benchmarks for ABACUS

This repository collects 29 input decks and measured results for a variational real-space resolution of the identity (RI-RS) prototype for screened hybrid functionals in ABACUS. The examples cover BaTiO₃ (BTO) and silicon. See [RFC #8649](https://github.com/deepmodeling/abacus-develop/issues/8649) and [draft #8650](https://github.com/deepmodeling/abacus-develop/pull/8650) for the method and implementation.

Start with the [shared input files and preparation commands](pseudopotentials_orbitals/README.md). Each case contains `INPUT`, `STRU` and `KPT`. Silicon can be staged directly. For BTO the preparation tool reads three orbitals from the official USTC archive because their redistribution terms could not be verified. All cases can start without saved densities or exchange matrices. The [software requirements](#software) distinguish the public Γ prototype from later experiments.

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

The [scaling data](03-bto-scale-135-320-500/RESULTS.md) cover complete distorted-cell HSE calculations with forces. Slurm elapsed time includes an ideal-cell run. The comparable diagonalization timer is the reporting rank's `hamiltSolvePsiK` time per call. Its speedup uses $`t_{\rm ScaLAPACK} / t_{\rm cuSOLVERMp}`$. The last column compares entire allocations across different builds.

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

The data were collected with development builds of ABACUS v3.11.0-beta15. The [public draft snapshot](https://github.com/Stardust0831/abacus-develop/tree/3f68fc0ab29856daa6e9a6cc468d58de70e8a16f) supports the real Γ-point prototype, including forces and stress. Historical timings and charged-state selection depend on the builds and initialization described in each guide. The distributed scaling and general-k implementations are unpublished. Their input decks, processed data and analysis instructions are available here. No experimental solver source or binaries are bundled.

For the public build use CUDA with cuBLAS and cuSOLVER, MPI, ScaLAPACK, Libxc, LibRI with GPU support, LibComm and the corresponding DDLA dependency. From the ABACUS source root, configure dependency paths for the local installation and build for V100 (SM 70).

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DUSE_CUDA=ON \
  -DCMAKE_CUDA_ARCHITECTURES=70 -DENABLE_LIBRI=ON -DENABLE_LIBRI_GPU=ON \
  -DENABLE_LIBXC=ON -DENABLE_ELPA=OFF
cmake --build build --target abacus_std_gpu
nvcc -arch=sm_70 -O3 -shared -Xcompiler -fPIC \
  source/source_lcao/module_ri/streaming/fine.cu -lcublas -o build/fine.so
```

Set `ABACUS` and `RIRS_LIB` to the absolute paths of the GPU executable and the matching library. Use the per-suite launch instructions. The interpolation density is six points per atomic orbital, independent of the HSE exchange fraction.

```math
N_{\mathrm{grid}} = 6\,N_{\mathrm{AO}}
```

The calculations used the 16V100 partition of the [Open-SAI](https://www.open-sai.com/?lang=en-US) cluster.
