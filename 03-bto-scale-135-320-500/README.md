# Distributed RI-RS scaling

See [RESULTS.md](RESULTS.md) for measured values and [cuSOLVERMp.csv](cuSOLVERMp.csv) for the unified table. The [135](BTO135/), [320](BTO320/) and [500](BTO500/) atom directories each include a matching ideal and distorted pair. The ideal SCF generates interpolation offsets. The distorted SCF starts independently and evaluates forces. All are nonmagnetic Γ-point HSE runs at 100 Ry, `scf_thr 1e-8`, auxiliary extent 4.2 and 60×974 cosine quadrature.

## Prerequisites

These measurements require the experimental distributed solver branch based on `e7f1d3f`. The cuSOLVERMp implementation at `2d6d723` (build 3870921) and the ScaLAPACK comparison at `d4320c0` (build 3868646) are separate development snapshots. They are not distributed here. The [public draft](https://github.com/deepmodeling/abacus-develop/pull/8650) contains the smaller Γ prototype. It lacks the distributed RI-RS solve, instrumentation and large-cell support needed for these results.

For the distributed build, use the [common CUDA and LibRI setup](../README.md#software), cuSOLVERMp, cuBLASMp, NCCL, `-DENABLE_CUSOLVERMP=ON -DENABLE_CUBLASMP=ON -DENABLE_LIBXC_CUDA=OFF` and targets `abacus_std_gpu` and `rirs_quadrature`. The ELPA test also used `-DENABLE_ELPA=ON` with ELPA 2026.02.001 and NVIDIA acceleration. Use absolute paths for `ABACUS` and `RIRS_LIB`, with both artifacts from the same build. Allocate four V100s and 60 GiB host memory for 135, or eight V100s and 120 GiB for 320 and 500. Use one rank per GPU on one node.

## Cold starts and collection

Follow the [asset guide](../pseudopotentials_orbitals/README.md) first. Inside a fresh Linux allocation with the variables defined there and `SLURM_JOB_ID` set, the following Bash example stages and runs 320 atoms. Select a new work directory on every run. Use `n=135` or `n=500` for the other sizes. The run directory must contain only one distorted calculation.

```bash
set -e
n=320
ranks=8
if [ "$n" = 135 ]; then ranks=4; fi
suite="$ROOT/03-bto-scale-135-320-500"
scripts="$suite/scripts"
job="$SLURM_JOB_ID"
run="$WORK/$job"
ideal="$run/$job-BaTiO3-$n"
dist="$ideal-dist"
python3 "$PREP" --zip "$ORBS" "$suite/BTO$n/ideal" "$ideal"
python3 "$PREP" --zip "$ORBS" "$suite/BTO$n/distorted" "$dist"
cd "$run"
export OMP_NUM_THREADS=7 OPENBLAS_NUM_THREADS=1
export ABACUS_POLARON=bilateral RIRS_RAW=II RIRS_FINE=1 RIRS_ADAPT=1 RIRS_ALPHA=6
export RIRS_COMPACT=1 RIRS_DISTRIBUTED=1 RIRS_QUAD=60x974:0:1e-12
export RIRS_KS_TRACE=1 RIRS_KS_RELEASE=1 RIRS_PROFILE=1
unset RIRS_COMPARE_SUPPORT RIRS_SHARED_FIT
if [ "$n" = 135 ]; then export RIRS_COMPARE_SUPPORT=1; fi
nvidia-smi --query-gpu=index,uuid,pci.bus_id,memory.total --format=csv,noheader > "run-$job.log"
nvidia-smi --query-gpu=timestamp,index,uuid,memory.used,memory.total \
  --format=csv,noheader,nounits -lms 200 > gpu.csv &
gpu=$!
python3 -u "$scripts/monitor.py" > rss.csv &
rss=$!
trap 'kill "$gpu" "$rss" 2>/dev/null || true' EXIT
python3 -u "$scripts/paired.py" "$ideal" "$dist" mpirun -np "$ranks" "$ABACUS" >> "run-$job.log"
```

Use the site's one-to-one rank-to-device mapping. The [paired driver](scripts/paired.py) sends ideal offsets via a Linux abstract socket. It leaves both runs' `stdout` in their own folders. For a ScaLAPACK control, change only `ks_solver` to `scalapack_gvx` in both staged INPUT files before launching the matching binary. For the short tests use the archived `INPUT.used` files under [cold-start](BTO500/cold-start/) with the shared distorted STRU and KPT, also selecting the same solver for the ideal stage. Compare only the first semilocal cycle. A rerun can finish at a different point.

## Parsing fresh output

After the allocation ends, collect Slurm accounting and run the following where `job`, `run`, `scripts`, `n` and `ranks` refer to the completed job.

```bash
sacct -j "$job" -P -o JobID,Partition,QOS,State,Start,End,ElapsedRaw,MaxRSS,AllocTRES,ExitCode > "$run/sacct.psv"
python3 "$scripts/ks_results.py" "$run" > "$run/ks.json"
python3 "$scripts/scale_results.py" "$run" "$n" "$ranks" > "$run/summary.json"
```

[ks_results.py](scripts/ks_results.py) reads `run-*.log` (device index, UUID and PCI bus ID), distorted `stdout` with KS_TRACE, `gpu.csv` and `rss.csv`. As in the original collection, GPU timestamps are interpreted as UTC+8. Adapt the timezone for other sites. Without traces it reads the distorted INPUT and `OUT.ABACUS/running_scf.log` and returns the aggregate wrapper timer. [monitor.py](scripts/monitor.py) samples RSS and bytes written for `abacus_std_gpu` processes in direct children of the run directory. The parser expects 16 GiB V100s.

[scale_results.py](scripts/scale_results.py) requires the full distorted stdout and converged SCF log, both monitors and optionally the accounting file. It writes `forces.csv` into the run directory. Add `--reference OTHER_RUN` to compare with a same-size run with matching INPUT except the solver, STRU, KPT and complete force log. Differences use the printed decimal force columns. The provided summaries also include fields from the publication-time cross-checks. The raw logs, restart data and sampling streams are excluded from this repository. Use the archived JSON and CSV for analysis without a new calculation.
