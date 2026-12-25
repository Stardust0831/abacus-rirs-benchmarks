# BTO40 quadrature and translation tests

The ideal 2×2×2 BaTiO₃ supercell, the distorted cell and its rigid translation are in [ideal](ideal/), [distorted](distorted/) and [translated](translated/). Each has 320 valence electrons. The cell length is 15.10 bohr. The translated geometry adds 0.023 Å along Cartesian x to every site of the distorted cell. The original inputs use one Γ point, LCAO, 100 Ry, HSE (0.25, 0.11), real exchange, disabled symmetry, density threshold 10⁻⁸, and `scalapack_gvx`.

> **Historical archive note**: This early prototype study predates the integrated range-split draft ([PR #8650](https://github.com/deepmodeling/abacus-develop/pull/8650)). The legacy `paired.py` socket driver has been retired from this repository; to run current Γ-point RI-RS directly on these inputs, follow the [root mode-switch and log-verification table](../README.md#code-version-mode-switches-and-log-verification-4bb49d14).

## Run a pair (historical reference)

Start with the [shared preparation instructions](../pseudopotentials_orbitals/README.md). Use four MPI ranks with one V100 each on a single Linux node. Set `ABACUS` to the absolute path of the matching GPU executable and `RIRS_LIB` to the paired CUDA library. See the [build notes](../README.md#software). The public draft can run this class of Γ-point test directly without any socket driver; the archived CSVs below span earlier development builds (`e7f1d3f`).

```bash
cd "$ROOT"
suite=01-bto40-grid-accuracy
pair="$WORK/grid-974"
python3 "$PREP" --zip "$ORBS" "$suite/distorted" "$pair/distorted"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_ADAPT=1 RIRS_ALPHA=6
export RIRS_GAMMA=0.45 RIRS_QUAD="60x974:0:1e-12:pruned:becke2:equal:tail=3.8"
export RIRS_EXTENT=4.2 RIRS_FINE=1 RIRS_COMPACT=1 RIRS_KS_RELEASE=1
cd "$pair/distorted" && mpirun -np 4 "$ABACUS"
```

Use fresh directories for each row. Substitute `translated` as the second input for the shift control. For native LibRI, remove `exx_ccp_rmesh_times 4.2` from each staged INPUT to restore the default 1.5, unset `ABACUS_POLARON`, `RIRS_RAW` and `RIRS_ADAPT`, then run `mpirun -np 4 "$ABACUS"` separately in each directory.

## Reading the scan

[grid.csv](grid.csv) uses final SCF energies. The error is the RI-RS distorted-minus-ideal energy minus the corresponding LibRI difference of 759.20646985 meV/cell. [forces.csv](forces.csv) contains all 120 unsymmetrized Cartesian components per grid, each compared with job 3840100. The reference energy pair is 3837789. Exchange means include the first call, while the repeat columns omit it. The LibRI time comes from `Exx_LRI cal_exx_elec` and the experimental time from `POLARON spins=1 seconds`, including density and Hamiltonian assembly. These timers have different boundaries.

| Becke grid | Energy job | Force job | Run conditions |
|---|---:|---:|---|
| 60×434 | 3863462 | 3863462 | All AO columns |
| 80×590 | 3863667 | 3863667 | Compact support with an extra dense evaluation on each first call |
| 60×974 | 3863849 | 3863849 | Build 3863798, compact support |
| 60×1202 | 3864210 | 3864210 | Build 3864201, compact support, shared fit and a dense first-call check |
| 256×3470 | 3853790 | 3854616 | Earlier adaptive energy and derivative builds, full grid |

The production series is documented by development revision `e7f1d3f`. The earlier adaptive energy and derivative revisions are `881bc4c` and `7bcb649`. Each used six interpolation points per AO and the 4.2 auxiliary extent. In the production scan set `RIRS_QUAD` to the row's radial and angular orders followed by `:0:1e-12` (cosine map and weight threshold). For the full grid use `256x3470:0:0` and unset `RIRS_COMPACT`. For 60×434 also unset `RIRS_COMPACT`. For 60×1202 set `RIRS_SHARED_FIT=1`. Only builds with the extra diagnostic support `RIRS_COMPARE_SUPPORT=1` for the two dense checks. Changes in implementation and first-call work affect performance across rows.

## Egg-box control

[translation.csv](translation.csv) records each method's shift, evaluated at 256×3470 for RI-RS. Jobs 3854616 and 3855505 give −4.844854 meV/cell. LibRI jobs 3840100 and 3856422 give −4.817591 meV/cell. Subtracting the two shifts leaves −0.027263 meV/cell in total energy and −0.018305 meV/cell in exchange. The corresponding force residual has maximum 0.000113039 and RMS 0.000024424 eV/Å. See [raw RI-RS shifts](adaptive_translation.csv) and [component-wise subtraction](adaptive_translation_residual.csv). The residual isolates the additional sensitivity relative to the native discretization. The uncorrected forces change by as much as 0.013153 eV/Å.
