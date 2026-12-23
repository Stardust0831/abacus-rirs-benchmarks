# Stress and charged polarons in BaTiO₃

Use the [shared files and environment](../pseudopotentials_orbitals/README.md) and [software notes](../README.md#software). The [report](REPORT.md) identifies the historical builds and the accepted charge branches. The nine triplets here use atomic starts. In particular, the two charged RI-RS inputs are the actual starting jobs, not the restart inputs that produced the published forces. No density or exchange matrices are supplied.

## Neutral strain series

Run each of [center](strain/center/), [xxp](strain/xxp/), [xxm](strain/xxm/), [xyp](strain/xyp/) and [xym](strain/xym/) in a fresh directory. The example below transfers the original grid offsets from the undeformed ideal cell. Use four MPI ranks, seven OpenMP threads each and one GPU per rank. Set the executable and matching quadrature library as in the root guide.

```bash
cd "$ROOT"
case_name=xxp
pair="$WORK/strain-$case_name"
python3 "$PREP" --zip "$ORBS" 01-bto40-grid-accuracy/ideal "$pair/ideal"
python3 "$PREP" --zip "$ORBS" "02-bto40-stress-polaron/strain/$case_name" "$pair/strained"
export OMP_NUM_THREADS=7 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_ADAPT=1 RIRS_ALPHA=6
export RIRS_QUAD=60x974:0:1e-12 RIRS_COMPACT=1 RIRS_SHARED_FIT=1
python3 03-bto-scale-135-320-500/scripts/paired.py "$pair/ideal" "$pair/strained" \
  mpirun -np 4 "$ABACUS"
```

For the independent LibRI reference use [strain/native](strain/native/) as supplied, including its original 100 Ry cutoff and 90-update limit. Stage it separately, unset `ABACUS_POLARON`, `RIRS_RAW` and `RIRS_ADAPT` and run `mpirun -np 16 "$ABACUS"` from that directory. Check the printed density plane-wave count before comparing stresses.

## Charged calculations

Stage [BTO40-native](polaron/BTO40-native/) for the native seed, [BTO40](polaron/BTO40/) for the 321-electron fit and [BTO135](polaron/BTO135/) for 1081 electrons. Each starts from a distorted structure with the same oxygen breathing displacement, a +1 Ti1 seed, `nspin 2`, `nelec_delta 1` and no fixed spin populations. The historical narrow-smearing fits required experimental operator mixing. The public Γ draft can serve as a cold-start test of the available path. Matching the accepted states requires regenerating the appropriate checkpoints with the corresponding development build.

```bash
cd "$ROOT"
python3 "$PREP" --zip "$ORBS" 02-bto40-stress-polaron/polaron/BTO40-native "$WORK/native40"
python3 "$PREP" --zip "$ORBS" 02-bto40-stress-polaron/polaron/BTO40 "$WORK/charged40"
python3 "$PREP" --zip "$ORBS" 02-bto40-stress-polaron/polaron/BTO135 "$WORK/charged135"
```

Run native with the RI-RS switches unset. For charged RI-RS use the quadrature and fit settings above and a fresh ideal directory per calculation. Pair BTO40 with the ideal input from suite 01. For BTO135, stage [the ideal 135-atom input](../03-bto-scale-135-320-500/BTO135/ideal/) with `ks_solver` changed to `scalapack_gvx` in the staged copy. Supply the charged directory as the second argument of `paired.py`. For the mixed stages enable `RIRS_MIX_OPERATOR=1` on a build implementing it. Retain a charge file and both spin operators from the **same** step. Only when such a triplet is available, add `init_chg file`, `init_exx file` and `read_file_dir` pointing to that directory in the next staged INPUT. Follow the step limits and operator choices in the report. Check the local and total moments, occupied bands and first-step residual on a physical operator before interpreting a force comparison.
