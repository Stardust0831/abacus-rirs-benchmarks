# Runtime environment for the opt-in O(N) linear-scaling RI-RS runs (8x V100-16GB)
# Verified on ABACUS PR #8650 (experiment/outer-ri-inner-rirs-20261222 @ 80cd0ce8 / 4bb49d14).
# Set ABACUS and RIRS_LIB to the built abacus_std_gpu binary and matching fine.so library.
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=1
export RIRS_LIB=/path/to/build/fine.so
export ABACUS_POLARON=bilateral
export RIRS_ALPHA=6
export RIRS_KS_RELEASE=1
export RIRS_COMPACT=1
export RIRS_QUAD="60x974:0:1e-12:pruned:becke2:equal:tail=3.8"
export RIRS_GAMMA=0.45
export RIRS_RAW=II
export RIRS_ADAPT=1
export RIRS_FINE=1
export RIRS_EXTENT=4.2
export RIRS_LINEAR="atom:rq=18:ro=18:it=128:tol=1e-5:ftol=1e-6:tail=3.8"
# Launch command (1 rank per GPU, 4 physical cores per rank = 32 cores/node):
# mpirun -np 8 --map-by ppr:8:node:pe=4 /path/to/build/abacus_std_gpu
# Verify stdout contains: RIRS_LINEAR_FIT,nblocks=...,active=...,resident=...
