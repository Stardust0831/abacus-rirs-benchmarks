# GPU forces and stress at Γ

For distorted BaTiO₃ (BTO), reusing Fourier wave packets for force and strain, evaluating equal-radius Becke weights and derivatives on CUDA, and reusing orbital tables reduced the final force and stress time by **1.34–1.62×**. The speedups for the entire MPI run were smaller, **1.07–1.08×**. The baseline is `fbd1441` and the GPU revision is `767e132` in the ABACUS RI-RS draft.

## HSE06 timings

| Atoms | V100s | Final stage (s) | Speedup | MPI wall (s) | Speedup | Peak per GPU (MiB) |
|---:|---:|---:|---:|---:|---:|---:|
| 40 | 4 | 53.50 → 33.10 | 1.62× | 277.41 → 260.21 | 1.07× | 1,904 |
| 135 | 4 | 245.94 → 176.02 | 1.40× | 1,286.00 → 1,194.36 | 1.08× | 5,142 |
| 320 | 8 | 674.74 → 504.41 | 1.34× | 3,387.11 → 3,152.25 | 1.07× | 10,668 |

[Timings and individual GPU peaks](timings.csv) compare one full self-consistent run of each version. Speedup is baseline time divided by GPU revision time. The ABACUS `cal_force` timer covers the shared force and stress calculation. The MPI wall clock includes electronic iterations and final derivatives.

The 135- and 320-atom pairs ran sequentially on the same physical GPUs, baseline first. The sampled peak changed by **0 MiB on every GPU** at a requested 20 ms interval. Earlier runs on separate allocations gave 1.39× and 1.32× for the final stage, with respective maxima of 4,612 → 5,142 and 10,288 → 10,668 MiB. The 40-atom pair used separate allocations with matching peaks by visible GPU index at 250 ms. Short transients may fall between samples.

All runs used one [Open-SAI](https://www.open-sai.com/?lang=en-US) node with 16 GiB V100s, one MPI rank per GPU, seven OpenMP threads per rank and one BLAS thread. Settings were LCAO, Γ only, 100 Ry, cuSOLVERMp, `scf_thr=1e-8`, HSE06 with 25% exchange and ω = 0.11 bohr⁻¹, `RIRS_ALPHA=6`, `RIRS_GAMMA=0.45` and `RIRS_QUAD=60x1202:0:1e-12:pruned:becke2:equal:tail=3.8`.

## Where the remaining time goes

In the matched 320-atom runs, the SCF timer minus electronic exchange increased from 639.89 to 650.60 s. A [separate instrumented profile](inner_scf.csv) measures exclusive wall times on rank 0. Grid integration took 230.35 s (35.21%), diagonalization 195.51 s (29.89%) and density matrix construction 87.42 s (13.37%) on the GPU revision. CPU time accumulates over threads. GPU activity and synchronization can overlap, so their durations cannot be added to wall time.

## Numerical checks

[Component maxima](accuracy.csv) cover Si₈, MgO₈, BTO-5 and BTO-40 with HSE06 and PBE0. Each comparison spans 366 force and 72 stress components across eight cases.

- **Fixed electronic state.** Both implementations used the same density, grid, orbitals and lattice after a single SCF, with independent quadrature caches. All eight RI-RS derivative comparisons were below 1e−8 in their respective units after applying the 0.25 exchange fraction. Maximum differences were 6.227e−11 eV/Å and 1.097e−9 kbar.
- **Independent SCF.** Eight force comparisons and five total-stress comparisons met that threshold. Si₈/PBE0 and both MgO₈ runs exceeded it for stress, up to 1.865e−8 kbar. These checks measure agreement between implementations. Separate five-point total-energy stencils still showed absolute residuals, including 0.00179 eV/Å for Ti x and 0.153 kbar for xx stress in BTO-5/HSE06.
## Raw inputs and outputs

Sanitized ABACUS input decks (`INPUT`, `KPT`, `STRU`) and full `running_scf.log` outputs for the GPU-derivative (`767e132`) HSE06 supercell runs:

| Case | Raw directory |
|---|---|
| BTO-40 HSE06 GPU derivatives (4×V100) | [runs/bto40-hse06-gpu](runs/bto40-hse06-gpu) |
| BTO-135 HSE06 GPU derivatives (4×V100) | [runs/bto135-hse06-gpu](runs/bto135-hse06-gpu) |
| BTO-320 HSE06 GPU derivatives (8×V100) | [runs/bto320-hse06-gpu](runs/bto320-hse06-gpu) |
