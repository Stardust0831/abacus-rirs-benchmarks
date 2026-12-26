#!/usr/bin/env bash
# Load the compiler, MPI, BLAS, CUDA and Libxc environment before using this file.
export OMP_NUM_THREADS=${NTHREAD:-4} MKL_NUM_THREADS=${NTHREAD:-4}
export NRANK=${NRANK:-4} PYTHONDONTWRITEBYTECODE=1
export I_MPI_FABRICS=shm I_MPI_PIN_DOMAIN=omp
unset RIRS_VIRTUAL_BANDS RIRS_VIRTUAL_FIT RIRS_VIRTUAL_RESIDUAL
ulimit -s unlimited
ulimit -c 0
