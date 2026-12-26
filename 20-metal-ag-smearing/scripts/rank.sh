#!/bin/bash
set -e
r=${MPI_LOCALRANKID:-${PMI_RANK:?missing_rank}}
IFS=, read -ra visible <<< "${CUDA_VISIBLE_DEVICES:?no_gpu_allocation}"
export CUDA_VISIBLE_DEVICES=${visible[r % ${#visible[@]}]}
printf '%s %s %s %s %s\n' "$$" "$r" "$CUDA_VISIBLE_DEVICES" "$OMP_NUM_THREADS" "$(taskset -cp $$ | cut -d: -f2)" > "rank.$r"
exec "$@"
