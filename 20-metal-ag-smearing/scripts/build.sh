#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
: "${ABACUS_SRC:?set ABACUS_SRC to the extracted ABACUS source}"
: "${LIBRI_DIR:?set LIBRI_DIR}" "${LIBCOMM_DIR:?set LIBCOMM_DIR}"
: "${CEREAL_SRC:?set CEREAL_SRC}" "${LIBXC_ROOT:?set LIBXC_ROOT}"
cmake -S "$CEREAL_SRC" -B cereal-build -DJUST_INSTALL_CEREAL=ON -DCMAKE_INSTALL_PREFIX="$PWD/deps"
cmake --install cereal-build
cmake -S "$ABACUS_SRC" -B build -DCMAKE_BUILD_TYPE=Release -DCOMMIT_INFO=OFF \
  -DCMAKE_PREFIX_PATH="$PWD/deps;$LIBXC_ROOT" \
  -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ \
  -DUSE_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=70 -DENABLE_ELPA=OFF \
  -DENABLE_LIBXC=ON -DENABLE_LIBRI=ON -DENABLE_LIBRI_GPU=OFF \
  -DLIBRI_DIR="$LIBRI_DIR" -DLIBCOMM_DIR="$LIBCOMM_DIR" \
  -DENABLE_NATIVE_OPTIMIZATION=OFF -DENABLE_MPI=ON -DENABLE_OPENMP=ON \
  -DBUILD_TESTING=OFF -DENABLE_LCAO=ON
time cmake --build build --target abacus_std_gpu -j"${BUILD_JOBS:-4}"
build/abacus_std_gpu --version
