"""Compare unsymmetrized forces and summarize distributed production logs."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
import json
import math
from pathlib import Path
import re
from statistics import fmean


def convergence(job, stdout):
    times = [float(x) for x in re.findall(r"POLARON spins=1 seconds=([\d.]+)", stdout)]
    outer = re.findall(r"deltaE \(eV\) from outer loop:\s+(\S+)", stdout)
    if not outer or len(outer) != len(times):
        raise ValueError((job, len(outer), len(times)))
    last = stdout.split("deltaE (eV) from outer loop:")[-2]
    cycles = re.findall(r"^\s*GV(\d+)\s+\S+\s+\S+\s+(\S+)", last, re.M)
    if not cycles or cycles[-1][0] != "1" or not float(cycles[-1][1]) < 1e-8:
        raise ValueError((job, cycles[-1:]))
    return times, outer, float(cycles[-1][1])


def forces(text, count):
    block = text.split("#TOTAL-FORCE (eV/Angstrom)#")[-1]
    values = {}
    for line in block.splitlines()[4:]:
        row = line.split()
        if len(row) != 4 or not re.fullmatch(r"(Ba|Ti|O)\d+", row[0]):
            break
        for axis, value in zip("xyz", row[1:]):
            values[row[0] + axis] = Decimal(value)
    if len(values) != 3 * count:
        raise ValueError("Incomplete force table")
    return values


def final_energy(log):
    if "#SCF IS CONVERGED#" not in log:
        raise ValueError("SCF has not reported convergence")
    return Decimal(re.findall(r"!FINAL_ETOT_IS\s+(\S+)", log)[-1])


def compare(log, trial, reference, count, path):
    baseline = forces(reference, count)
    if list(trial) != list(baseline):
        raise ValueError("Different force components")
    delta = {k: trial[k] - baseline[k] for k in trial}
    largest = max(delta, key=lambda k: abs(delta[k]))
    with path.open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(("component", "reference_eV_A", "computed_eV_A", "delta_eV_A"))
        for key, diff in delta.items():
            out.writerow((key, baseline[key], trial[key], diff))
    return {"abs_delta_E_eV": float(abs(final_energy(log) - final_energy(reference))),
            "components": len(delta), "largest": largest,
            "max_abs_delta_F_eV_A": float(abs(delta[largest])),
            "rms_delta_F_eV_A": math.sqrt(fmean(d * d for d in delta.values()))}


def resources(root, ranks):
    device = defaultdict(int)
    with (root / "gpu.csv").open() as stream:
        for _, i, uuid, used, total in csv.reader(stream, skipinitialspace=True):
            if int(total) != 16384:
                raise ValueError("Unexpected V100 memory")
            device[int(i), uuid] = max(device[int(i), uuid], int(used))
    sweeps = defaultdict(dict)
    written = defaultdict(list)
    with (root / "rss.csv").open() as stream:
        for stamp, folder, pid, rss, byte_count in csv.reader(stream):
            if folder.endswith("-dist"):
                sweeps[stamp][pid] = int(rss)
                written[pid].append(int(byte_count))
    complete = [sum(row.values()) for row in sweeps.values() if len(row) == ranks]
    if not complete or len(device) != ranks:
        raise ValueError("Missing device or synchronous process samples")
    accounting = root / "sacct.psv"
    records = []
    if accounting.exists():
        with accounting.open() as f:
            records = list(csv.DictReader(f, delimiter="|"))
    return {"concurrent_RSS_KiB": max(complete), "complete_scans": len(complete),
            "allocation_and_steps": records,
            "device_peak_MiB": [device[k] for k in sorted(device)],
            "whole_process_sampled_write_bytes": sorted(max(v) - min(v) for v in written.values())}


def phases(stdout, ranks, steps):
    times = defaultdict(lambda: defaultdict(list))
    writes = defaultdict(lambda: defaultdict(list))
    for match in re.finditer(r"RAWBUILD rank=(\d+) seconds=(\S+) bytes=(-?\d+)", stdout):
        rank, seconds, delta = match.groups()
        times["build"][int(rank)].append(float(seconds))
        writes["build"][int(rank)].append(int(delta))
    for match in re.finditer(r"RIRS_IO,(\w+),(\d+),([\d.e+-]+),(-?\d+)", stdout):
        phase, rank, seconds, delta = match.groups()
        times[phase][int(rank)].append(float(seconds))
        writes[phase][int(rank)].append(int(delta))
    extra = stdout.count("SUPPORT_CHECK,")
    ngrid = steps + extra + 1
    batch_cost = defaultdict(lambda: defaultdict(list))
    calls = defaultdict(lambda: defaultdict(int))
    for match in re.finditer(r"ROW_BATCH,(\d+),([012]),(\d+),(\d+),([\d.e+-]+),([\d.e+-]+),(-?\d+)", stdout):
        rank, reverse, batches, local, seconds, overhead, delta = match.groups()
        phase = ("grid", "reverse_grid", "ionic_grid")[int(reverse)]
        r = int(rank)
        calls[phase][r] += int(batches)
        batch_cost[phase][r].append((int(batches), int(local), float(seconds), float(overhead)))
        writes[phase + "_whole"][r].append(int(delta))
    expected = {"build": 1, "grid": ngrid, "reverse_grid": ngrid, "exchange": steps,
                "ionic_grid": 1, "force": 1}
    missing = {}
    maxima = {}
    for phase, amount in expected.items():
        rows = times[phase]
        if phase in batch_cost:
            raw_counts = [len(rows[i]) for i in range(ranks)]
            if raw_counts != [calls[phase][i] for i in range(ranks)]:
                missing[phase + "_batches"] = raw_counts
            rows = {i: [s + overhead for _, _, s, overhead in batch_cost[phase][i]] for i in range(ranks)}
        observed = [len(rows[i]) for i in range(ranks)]
        if observed != [amount] * ranks:
            missing[phase] = observed
        else:
            maxima[phase] = [max(rows[r][k] for r in range(ranks)) for k in range(amount)]
    samples = defaultdict(list)
    for rank, reverse, elements, mode, file in re.findall(
            r"RIRS_QUADRATURE,(\d+),([01]),(\d+),([\w-]+),([^\s]+)", stdout):
        samples[int(rank)].append([int(reverse), int(elements), mode, Path(file).name])
    fits = defaultdict(list)
    for rank, timings in re.findall(r"BLOCK_FIT,(\d+),([\d.,e+-]+)", stdout):
        fits[int(rank)].append([float(x) for x in timings.split(",")])
    plans = {}
    for label in ("ROW_PLAN", "POINT_TILE", "POINT_MEMORY", "IONIC_TILE", "IONIC_DIRECT",
                  "TRANSLATION_SHAPE", "PERIODIC_GRID",
                  "V_CHOLESKY", "BLOCK_GRID"):
        plans[label] = [list(map(int, match.split(",")))
                        for match in re.findall(rf"{label},([0-9,]+)", stdout)]
    plans["FOURIER_MODES"] = [[float(v) for v in match.split(",")]
                              for match in re.findall(r"FOURIER_MODES,([\d.,e+-]+)", stdout)]
    plans["RI_POTRS"] = [[float(v) for v in match.split(",")]
                         for match in re.findall(r"RI_POTRS,([\d.,e+-]+)", stdout)]
    paths = [len(samples[r]) for r in range(ranks)]
    if paths != [calls["grid"][r] + calls["reverse_grid"][r] + max(1, calls["ionic_grid"][r])
                 for r in range(ranks)]:
        missing["quadrature"] = paths
    calls_fit = [len(fits[r]) for r in range(ranks)]
    if calls_fit != [ngrid] * ranks:
        missing["fit"] = calls_fit
    fit_breakdown = {}
    if "fit" not in missing:
        for i, name in enumerate(("gram", "fit", "back", "becke", "ao", "y", "reverse")):
            fit_breakdown[name] = [max(fits[r][k][i] for r in range(ranks)) for k in range(ngrid)]
    return {"max_rank_seconds": maxima, "write_bytes_per_call": writes,
            "max_fit_seconds": fit_breakdown,
            "plans": plans,
            "batches_rows_seconds_overhead": batch_cost, "quadrature_paths": samples,
            "fit_timings": fits,
            "incomplete_counts": missing, "zero_writes": not missing and
            all(value == 0 for group in writes.values() for row in group.values() for value in row)}


def report(root, ranks, count, reference):
    case, = root.glob("*-BaTiO3-*-dist")
    stdout = (case / "stdout").read_text()
    log = (case / "OUT.ABACUS/running_scf.log").read_text()
    normalized = re.sub(r"^(\s*)(?:CM|EL)(?=\d+\s)", r"\1GV", stdout, flags=re.M)
    seconds, outer, residual = convergence(root, normalized)
    cycles = [int(x) for x in re.findall(r"^\s*GV(\d+)\s", normalized, re.M)]
    inner = [x for x, following in zip(cycles, cycles[1:] + [1]) if following == 1]
    trial = forces(log, count)
    if not all(math.isfinite(value) for value in trial.values()):
        raise ValueError("Nonfinite force component")
    summary = {"energy_eV": float(final_energy(log)), "steps": len(seconds),
               "last_density_residual": residual, "inner_cycles": inner,
               "force_components": len(trial),
               "max_abs_force_eV_A": float(max(map(abs, trial.values()))),
               "inner_iterations": len(cycles),
               "update_seconds": seconds, "steady_mean_s": fmean(seconds[1:]) if len(seconds)>1 else None,
               "grid_build_s": re.findall(r"GRID_BUILD,(\S+)", stdout),
               "support_comparison": re.findall(r"SUPPORT_CHECK,(\S+)", stdout),
               "outer_deltaE_eV": list(map(float, outer)),
               **resources(root, ranks), **phases(stdout, ranks, len(seconds))}
    if sum(inner) != len(cycles):
        raise ValueError("Incomplete inner loop accounting")
    if reference:
        ref, = reference.glob(f"*-BaTiO3-{count}-dist")
        if (case / "STRU").read_bytes() != (ref / "STRU").read_bytes():
            raise ValueError("Different input geometries")
        for file in ("INPUT", "KPT"):
            def common(path):
                return [s.split() for s in path.read_text().splitlines()
                        if s.strip() and not s.lstrip().startswith("ks_solver ")]
            if common(case / file) != common(ref / file):
                raise ValueError(f"Different {file}")
        baseline = (ref / "OUT.ABACUS/running_scf.log").read_text()
        summary.update(compare(log, trial, baseline, count, root / "forces.csv"))
    else:
        with (root / "forces.csv").open("w", newline="") as f:
            out = csv.writer(f)
            out.writerow(("component", "computed_eV_A"))
            out.writerows(trial.items())
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("nat", type=int)
    parser.add_argument("ranks", type=int)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(args.run, args.ranks, args.nat, args.reference), indent=2, allow_nan=False))
