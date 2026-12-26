#!/usr/bin/env bash
set -euo pipefail
scripts=$(cd "$(dirname "$0")" && pwd)
source "$scripts/env.sh"
: "${1:?supply case names from tables/runs.csv}"
: "${ABACUS_BIN:?absolute path to abacus_std_gpu}" "${PP_DIR:?set PP_DIR}" "${ORB_DIR:?set ORB_DIR}"
[[ $ABACUS_BIN == /* && -x $ABACUS_BIN && ! -e tables/runs.csv ]] || {
    echo "Use a fresh calculation directory and an absolute executable path." >&2
    exit 1
}
mkdir -p assets
for f in "$PP_DIR/Ag_ONCV_PBE-1.0.upf" "$ORB_DIR/Ag_gga_7au_100Ry_4s2p2d1f.orb"
do
    dest="assets/${f##*/}"
    if [[ -e $dest ]]; then
        cmp "$f" "$dest"
    else
        cp "$f" "$dest"
    fi
done
python3 "$scripts/cases.py" "$@"
status=0
for run in "$@"
do
    if [[ -e runs/$run/start.json || -d runs/$run/OUT.Ag ]]; then
        echo "Skipping existing run $run"
        continue
    fi
    echo "Running $run"
    (cd "runs/$run" && python3 "$scripts/measure.py") || status=1
done
exit "$status"
