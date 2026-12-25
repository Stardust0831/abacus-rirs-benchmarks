# Runtime environment for the opt-in O(N) linear-scaling RI-RS runs (8x V100-16GB)
# Set ABACUS and RIRS_LIB to the built abacus_std_gpu binary and matching fine.so library.
export OMP_NUM_THREADS=7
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
# Launch command:
# mpirun -np 8 --map-by ppr:8:node:pe=4 /path/to/build/abacus_std_gpu
