"""Stage a cold-start ABACUS case with its exact files, or check all cases."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
with (HERE / "files.csv").open() as stream:
    FILES = {row["file"]: row for row in csv.DictReader(stream)}


def data(name, archive):
    row = FILES[name]
    if row["zip_member"]:
        if not archive:
            archive_name = row["zip_member"].split("/", 1)[0] + ".zip"
            raise SystemExit(f"{name} requires --zip {archive_name}. See README.md.")
        with ZipFile(archive) as z:
            content = z.read(row["zip_member"])
    else:
        content = (HERE / name).read_bytes()
    if hashlib.sha256(content).hexdigest() != row["sha256"]:
        raise ValueError(f"Unrecognized file version for {name}")
    return content


def prepare(case, archive, destination=None):
    inputs = {f: (case / f).read_bytes() for f in ("INPUT", "STRU", "KPT")}
    options = dict(row.split(maxsplit=1) for row in inputs["INPUT"].decode().splitlines()[1:] if row.strip())
    if any(options.get(k) == "file" for k in ("init_chg", "init_exx", "init_wfc")):
        raise ValueError("Expected a cold start")
    kpt = inputs["KPT"].decode().split()
    if len(kpt) != 9 or kpt[1] != "0" or kpt[2].lower() not in ("gamma", "mp"):
        raise ValueError(f"Unexpected KPT in {case}")
    lines = [s.strip() for s in inputs["STRU"].decode().splitlines() if s.strip()]
    species = lines[lines.index("ATOMIC_SPECIES") + 1:lines.index("NUMERICAL_ORBITAL")]
    orbitals = lines[lines.index("NUMERICAL_ORBITAL") + 1:lines.index("LATTICE_CONSTANT")]
    pos = lines.index("ATOMIC_POSITIONS") + 2
    electrons = int(options.get("nelec_delta", 0))
    atoms = 0
    for row, orb in zip(species, orbitals, strict=True):
        element, mass, upf = row.split()
        if lines[pos] != element:
            raise ValueError(f"Unexpected atom order in {case}")
        count = int(lines[pos + 2])
        pos += 3
        for line in lines[pos:pos + count]:
            x, y, z = map(float, line.split()[:3])
        pos += count
        atoms += count
        variant = "BTO5-k2" in case.parts and element in ("Ti", "O")
        inputs[orb] = data(("bto5/" if variant else "") + orb, archive)
        inputs[upf] = data(upf, archive)
        valence = re.search(rb'z_valence="\s*([\d.]+)"', inputs[upf])
        electrons += count * int(float(valence[1]))
    if pos != len(lines):
        raise ValueError(f"Inconsistent atom count in {case}")
    if destination:
        # Staged potentials and orbitals live beside the copied deck.
        inputs["INPUT"] = re.sub(rb"(?m)^((?:pseudo_dir|orbital_dir)\s+)\S+", rb"\g<1>./", inputs["INPUT"])
        destination.mkdir(parents=True, exist_ok=False)
        for name, content in inputs.items():
            (destination / name).write_bytes(content)
    print(case.name, atoms, "atoms,", electrons, "electrons, k mesh", "x".join(kpt[3:6]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="USTC AllOrbitals or StandardOrbitals V2.0 archive")
    parser.add_argument("case", nargs="?", type=Path, help="directory with INPUT, STRU and KPT")
    parser.add_argument("destination", nargs="?", type=Path, help="new run directory")
    args = parser.parse_args()
    if args.case and args.destination:
        prepare(args.case.resolve(), args.zip, args.destination)
    elif not args.case and not args.destination:
        cases = sorted(ROOT.glob("0[1-4]-*/**/INPUT"))
        for path in cases:
            prepare(path.parent, args.zip)
        print(len(cases), "cases verified")
    else:
        parser.error("Supply both case and destination, or neither to check all cases.")
