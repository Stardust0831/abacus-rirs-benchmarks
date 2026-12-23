# General k points in distorted Si and BaTiO₃

The [first study](round-1/REPORT.md) tests regular Si meshes and a five-atom oxide diagnostic. The [second study](round-2/REPORT.md) revisits Si 2³ and 4³ on two production grids. Both use an experimental Bloch extension of [draft 8650](https://github.com/deepmodeling/abacus-develop/pull/8650) at `3f68fc0`. The extension and the second-round optimization are unpublished. Native LibRI can read the inputs. The public Γ-point RI-RS implementation cannot perform the general-k calculations.

## Inputs and settings

[Si 2³](Si-k2/center/), [3³](Si-k3/center/) and [4³](Si-k4/center/) use a two-atom FCC primitive cell with lattice scale 10.26 bohr. The second Si is displaced +0.080 Å along Cartesian x. The reference rows labelled `ref` use (¼, ¼, ¼) for that atom. The `minus` and `plus` directories at 2³ and 4³ correspond to +0.079 and +0.081 Å. All Si cases use SG15 and 8 bohr TZDP (3s3p2d), PCA threshold 10⁻⁶, density-matrix threshold 10⁻⁸, zero V and V-gradient thresholds, separate loops, real exchange and no symmetry reduction. The actual full meshes have 8, 27 and 64 points.

[BTO5](BTO5-k2/center/) has eight k points. Its ±0.001 Å inputs displace Ti1 along x. Use [the native diagnostic](BTO5-k2/native-diagnostic/) for the anomalous native branch. The oxide uses a single loop, distinct screening settings, and different Ti and O orbitals from the supercells. Its force check concerns the candidate's own energy.

All cases use HSE fraction 0.25 and screening 0.11, cutoff 100 Ry, Broyden 0.4, Gaussian width 0.002 Ry, `scf_thr 1e-8` and `scf_nmax 150`. The code reports ABACUS v3.11.0-beta15. Use the [common build options](../README.md#software) with ELPA off and `scalapack_gvx`. Select the executable and quadrature library from the same revision listed in the relevant report.

## Example pair

From the repository root, initialize the [shared environment](../pseudopotentials_orbitals/README.md). This example uses one node and the second-round production layout, with `ABACUS` and `RIRS_LIB` already set. For BTO5 add `--zip "$ORBS"` to each preparation command and use `BTO5-k2/center` or `BTO5-k2/native-diagnostic` as appropriate.

```bash
cd "$ROOT"
input=04-kpoints-si-bto5/Si-k2/center
python3 "$PREP" "$input" "$WORK/k2-rirs"
python3 "$PREP" "$input" "$WORK/k2-libri"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_ADAPT=1
export RIRS_ALPHA=6 RIRS_IDEAL=1 RIRS_SHARED_FIT=1 RIRS_QUAD=60x974
unset RIRS_GRID_SOCKET
(cd "$WORK/k2-rirs" && mpirun -np 8 --map-by ppr:8:node:pe=4 "$ABACUS" > stdout)
unset ABACUS_POLARON RIRS_RAW RIRS_ADAPT
(cd "$WORK/k2-libri" && mpirun -np 8 --map-by ppr:8:node:pe=4 "$ABACUS" > stdout)
```

For the three-way test add a third fresh directory and repeat the RI-RS command with the fixed first-round binary and its library. Keep the allocation and GPU assignments the same. Each displacement needs an independent SCF. Read `!FINAL_ETOT_IS` and `TOTAL-FORCE (eV/Angstrom)` from `OUT.k237/running_scf.log`. Check the actual coordinates and weights in KPT.info and the RI-RS Bloch or native exchange markers in stdout. Use the reports for rank counts and quadrature orders. General-k stress, SOC, irregular integration weights and rotation-reduced meshes were outside these tests.
