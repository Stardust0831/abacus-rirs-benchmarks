# Stress and charged polarons in BaTiO₃

Use the [shared files and environment](../pseudopotentials_orbitals/README.md) and [software notes](../README.md#software). The [report](REPORT.md) identifies the historical builds and the accepted charge branches. The nine triplets here use atomic starts. In particular, the two charged RI-RS inputs are the actual starting jobs, not the restart inputs that produced the published forces. No density or exchange matrices are supplied.

> **Historical archive note**: This early study predates the integrated range-split draft ([PR #8650](https://github.com/deepmodeling/abacus-develop/pull/8650)). The legacy `paired.py` socket driver and `RIRS_SHARED_FIT` switch have been retired; for current Γ-point stress/polaron runs, use the [root mode-switch table](../README.md#code-version-mode-switches-and-log-verification-4bb49d14).

## Neutral strain series

Run each of [center](strain/center/), [xxp](strain/xxp/), [xxm](strain/xxm/), [xyp](strain/xyp/) and [xym](strain/xym/) in a fresh directory with four MPI ranks (one GPU per rank). Set `ABACUS` and `RIRS_LIB` as in the root guide.

```bash
cd "$ROOT"
case_name=xxp
dir="$WORK/strain-$case_name"
python3 "$PREP" --zip "$ORBS" "02-bto40-stress-polaron/strain/$case_name" "$dir"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_ADAPT=1 RIRS_ALPHA=6
export RIRS_GAMMA=0.45 RIRS_QUAD="60x974:0:1e-12:pruned:becke2:equal:tail=3.8"
export RIRS_EXTENT=4.2 RIRS_FINE=1 RIRS_COMPACT=1 RIRS_KS_RELEASE=1
cd "$dir" && mpirun -np 4 "$ABACUS"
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

Run native with the RI-RS switches unset. For charged RI-RS on the current integrated draft, launch `mpirun -np <ranks> "$ABACUS"` directly in the staged charged directory with the base RI-RS switches above (no `paired.py` socket driver is required). For the mixed stages enable `RIRS_MIX_OPERATOR=1` on a build implementing it. Retain a charge file and both spin operators from the **same** step. Only when such a triplet is available, add `init_chg file`, `init_exx file` and `read_file_dir` pointing to that directory in the next staged INPUT. Follow the step limits and operator choices in the report. Check the local and total moments, occupied bands and first-step residual on a physical operator before interpreting a force comparison.
