# Pseudopotentials and numerical atomic orbitals

[files.csv](files.csv) lists the shared files, byte lengths, SHA-256 digests and exact ZIP members where applicable. The BTO5 runs in study 04 need a different Ti and O basis from the larger cells, even though the filenames match. Use [prepare.py](prepare.py) with Python 3.10 or later to select the files from the case path. It stages only the required species and never overwrites a run directory.

Run the following at the repository root. Silicon has no external download. For BaTiO₃, download the [USTC AllOrbitals V2.0 archive](https://abacus.ustc.edu.cn/_upload/tpl/0c/d8/3288/template3288/download/Libs/SG15-Version1p0__AllOrbitals-Version2p0.zip) once. The example keeps the ZIP and calculations outside the checkout. Reuse the environment variables in the individual guides.

```bash
export ROOT="$PWD"
export PREP="$ROOT/pseudopotentials_orbitals/prepare.py"
export WORK="$ROOT/../rirs-runs"
mkdir -p "$WORK"
export ORBS="$WORK/SG15-Version1p0__AllOrbitals-Version2p0.zip"
curl --http1.1 -fL --retry 4 -C - -o "$ORBS" \
  https://abacus.ustc.edu.cn/_upload/tpl/0c/d8/3288/template3288/download/Libs/SG15-Version1p0__AllOrbitals-Version2p0.zip
python3 "$PREP" --zip "$ORBS"
```

With no case arguments the tool reads all 29 input triplets in studies 01–04, checks the species and position counts, reports the valence electron count including `nelec_delta`, and verifies the required files. This is a static consistency check. The solver and GPU libraries are only needed for a calculation. For a single case, add the input directory and a fresh destination.

```bash
python3 "$PREP" --zip "$ORBS" 01-bto40-grid-accuracy/distorted "$WORK/example-bto"
python3 "$PREP" 04-kpoints-si-bto5/Si-k2/center "$WORK/example-si"
```

## Studies 05–14

For Si and MgO, stage the archived cases without a ZIP. For BaTiO₃, pass the AllOrbitals archive. Study 13's 1,000-atom charge restart is outside this archive. The examples below stage the inputs for the historical builds documented in each study.

```bash
python3 "$PREP" 05-nao-force-waterfall/inputs/mgo "$WORK/mgo"
python3 "$PREP" 07-mpi-grids/inputs/si2 "$WORK/si2"
python3 "$PREP" --zip "$ORBS" 11-force-stress-gpu/runs/bto40-hse06-gpu "$WORK/bto40-gpu"
```

## Studies 15 and 16

Use [StandardOrbitals V2.0](https://abacus.ustc.edu.cn/_upload/tpl/0c/d8/3288/template3288/download/Libs/SG15-Version1p0__StandardOrbitals-Version2p0.zip) for the 17 elements in the [diverse audit](../15-diverse-systems-audit/README.md) and their [follow-up runs](../16-rirs-audit-fixes/README.md). Both BaTiO₃ cells in study 16 use the 10 bohr DZP files from AllOrbitals above. The examples use the same `PREP`, `WORK` and `ORBS` variables as studies 01–04.

```bash
export STANDARD="$WORK/SG15-Version1p0__StandardOrbitals-Version2p0.zip"
curl --http1.1 -fL --retry 4 -C - -o "$STANDARD" \
  https://abacus.ustc.edu.cn/_upload/tpl/0c/d8/3288/template3288/download/Libs/SG15-Version1p0__StandardOrbitals-Version2p0.zip
python3 "$PREP" --zip "$STANDARD" 15-diverse-systems-audit/runs/NaCl-dense "$WORK/nacl"
python3 "$PREP" --zip "$STANDARD" 16-rirs-audit-fixes/runs/GaAs16-bands_dense/cache "$WORK/gaas16"
python3 "$PREP" --zip "$ORBS" 16-rirs-audit-fixes/runs/BTO135-linear/cheb "$WORK/bto135"
python3 "$PREP" --zip "$STANDARD" 20-metal-ag-smearing/runs/4_gaussian_rs "$WORK/ag"
```

Run ABACUS from the new directory. The archived logs stay in the checkout. For the GaAs-16 example, set `RIRS_VIRTUAL_BANDS="6 10"` and `RIRS_VIRTUAL_RESIDUAL="48 6 10"` in the environment.

The [Ag measurements](../20-metal-ag-smearing/README.md) use the 19-electron Ag potential and the 7 bohr DZP orbital from StandardOrbitals. The archive member matches the measured orbital byte for byte. Staging sets the two search paths in the copied INPUT to `./` so the solver finds the files beside it.

## Provenance and redistribution

- **SG15 v1.0**. The 21 scalar-relativistic ONCV PBE UPF files are unchanged, including their original notices. Martin Schlipf and François Gygi, copyright 2015 The Regents of the University of California, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the [ABACUS distribution page](https://abacus.ustc.edu.cn/pseudo/list.htm), [Schlipf and Gygi, CPC 196, 36 (2015)](https://doi.org/10.1016/j.cpc.2015.05.011) and [Hamann, PRB 88, 085117 (2013)](https://doi.org/10.1103/PhysRevB.88.085117).
- **USTC SG15 V1.0, StandardOrbitals V2.0**. The tool reads the 17 audit orbitals from the user's archive. All match the measured inputs byte for byte.
- **ABACUS test orbitals**. The Si 6 and 8 bohr, Mg and O 8 bohr and two 10 bohr orbitals under [bto5](bto5/) are verbatim files from the ABACUS developers' [tests/PP_ORB](https://github.com/Stardust0831/abacus-develop/tree/3f68fc0ab29856daa6e9a6cc468d58de70e8a16f/tests/PP_ORB) at `3f68fc0`. The project distributes them under its [GNU LGPL v3](LGPL-3.0.txt), incorporating the [GNU GPL v3](GPL-3.0.txt).
- **USTC SG15 V1.0, AllOrbitals V2.0**. The Ba, Ti and O 10 bohr DZP files for the larger cells match the USTC archive byte for byte. BTO5 also uses this Ba file. The distribution page states a license for the pseudopotentials. We could not verify a redistribution grant for these three orbitals in the ZIP or on the page, so the tool reads them directly from the user's copy of the original archive. See [Lin, Ren and He, PRB 103, 235131 (2021)](https://doi.org/10.1103/PhysRevB.103.235131) for the basis optimization.

The two Ti files and the two O files are numerically distinct. The ZIP contains the versions used by the larger cells. Keep the input directories at their supplied locations until staging so that the BTO5 selection is unambiguous.
