# Process grids and integer limits

A single Γ fit uses one MPI rank per GPU. BLACS takes the closest factor pair with the smaller factor first, in row-major order. This supports every count from 1 through 16, including primes. The measurements below cover **1, 2, 3, 4, 6, 8, 12 and 16** on one V100 node. Layout tests additionally include 5 and 7 ranks. This study does not establish multi-node scaling.

## Two measurement series

Both use [distorted Si₂](inputs/si2) with 26 AOs, 156 samples, 156 auxiliary functions and one exchange update. These are short consistency checks. A single timing includes initialization, SCF and derivatives. It is unsuitable for estimating sustained speedup.

| Revision and configuration | Ranks | Max Δ exchange (Ry) | Max Δ matrix entry (Ry) | Max Δ force (eV/Å) | Max Δ stress (kbar) |
|---|---|---:|---:|---:|---:|
| `36debc9`, Mp build vs `7ba589b` on one GPU | 1, 2, 3, 4, 6, 8, 12, 16 | 2.23e−15 | 8.33e−7 | 2.30e−9 | 1.08e−6 |
| `3e5e8f6`, ordinary CUDA vs `7ba589b` at matching rank count | 1, 2 | 2.23e−15 | 3.95e−7 | 1.50e−9 | 3.49e−7 |

[Grid runs](grids/summary.csv), [errors](grids/errors.csv) and [ownership](grids/owners.csv) label the first revision `sync` and the old executable `baseline`. In each run the owned sample rows sum to 156 and the local metric elements sum to 24,336. At 8, 12 and 16 ranks respectively 2, 3 and 7 ranks own zero metric elements. They still enter collective operations. The one-rank calculation uses local dense operations.

[Compatibility runs](compatibility/summary.csv), [errors](compatibility/errors.csv) and [ownership](compatibility/owners.csv) supersede the initial assessment of ordinary CUDA. Both the original and corrected executables support multiple ranks without Mp. The corrected build (`local`) preserves distributed integration and uses a single BLACS tile on rank zero. With two ranks each integrates 78 rows. Their metric sizes are 24,336 and 0. With both Mp libraries (`mp`) these sizes are 14,352 and 9,984. Ordinary CUDA needs space for dense operands and workspace on GPU zero. The separate Mp retest at this revision used two ranks.

`Eexx_Ry` and `Hexx_Ry` refer to raw exchange energy and operator elements, `F_eVA` to all six printed force components, `stress_kbar` to all nine total stresses and `raw_RyBohr3` to the RI-RS stress. Error columns give absolute differences or maxima by component. GPU peaks sample total device use every 100 ms and may miss short peaks.

## Integrated draft

[Integration checks](integration.csv) used [`d29b539`](https://github.com/Stardust0831/abacus-develop/commit/d29b539b7a99cf02f5e05edc301791e98e842daf) with both [Si₂](inputs/si2) and [MgO](inputs/mgo). Compare ordinary CUDA at one and two ranks and the Mp build at one, two and four ranks against the one-rank ordinary CUDA run for each cell. All differences are absolute. The MgO run used the distorted eight-atom geometry, `60x974:0:1e-12:becke2:equal:tail`, CPU XC, cold-start density and the default FFT mesh for 100/400 Ry cutoffs. Both inputs request one exchange update. For the full SCF reference study use [suite 08](../08-quadrature-tail/README.md).

| Cell | One-rank exchange (Ry) | Max Δ exchange (Ry) | Max Δ matrix (Ry) | Max Δ force (eV/Å) | Max Δ stress (kbar) |
|---|---:|---:|---:|---:|---:|
| Si₂ | −2.300256499333709 | 1.33e−15 | 4.29e−7 | 1.50e−9 | 6.04e−7 |
| MgO | −22.77951804846596 | 3.03e−12 | 1.52e−5 | 4.44e−8 | 2.74e−6 |

## Reproduction

Use the [build and asset guide](../README.md#additional-inputs), a matching `fine.so` and one GPU per process. The recorded builds used ABACUS v3.11.0-beta15 with CUDA 12.9.1 and SM 70. Set the two Mp CMake options together. In a staged case directory run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_ADAPT=1 RIRS_ALPHA=6
export RIRS_QUAD=30x302:0:1e-12 RIRS_COMPACT=1 RIRS_KS_RELEASE=1 RIRS_PROFILE=1
mpirun -np "$N" "$ABACUS"
```

Read the exchange matrix and energy from `hrs1_exx.csr`, the last total forces and stresses from `running_scf.log` and the grid ownership from `RIRS_GAMMA` and `BLOCK_GRID` in standard output. Use distinct directories per run.

## Size limits

`rirs_matrix_extent` and `rirs_process_grid` exercise wide products, offsets, split collectives and block tails. For example 65,537² = 4,295,098,369 doubles, or 34,360,786,952 bytes. The test checks the arithmetic without allocating that array. Individual LP64 ScaLAPACK axes still fit a signed 32-bit integer. Complex reductions allow at most floor(INT_MAX / 2) complex elements per call. Redistribution also bounds panel area before narrowing. Physical memory and library workspace limits still apply. Run `rirs_fit_check` with the same launcher and library for whitening, solves, adjoints and redistribution.
