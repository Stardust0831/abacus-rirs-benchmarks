"""Recompute study 15 and supplemental water finite differences from SCF logs."""
import csv
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent / '15-diverse-systems-audit'


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def energy(directory):
    log = (directory / 'running_scf.log').read_text()
    return float(re.findall(r'!FINAL_ETOT_IS\s+(\S+)', log)[-1])


def volume(directory):
    lines = (directory / 'STRU').read_text().splitlines()
    a0 = float(lines[lines.index('LATTICE_CONSTANT') + 1]) * 0.529177210903
    start = lines.index('LATTICE_VECTORS') + 1
    a, b, c = [list(map(float, line.split())) for line in lines[start:start + 3]]
    det = sum(a[i] * (b[i-2]*c[i-1] - b[i-1]*c[i-2]) for i in range(3))
    return abs(det) * a0**3


def check(key, component, center, displaced, step, analytic, expected, delta):
    e1, e2, e3, e4 = map(energy, displaced)
    scale = 1000 if component.startswith('atom') else 1602.176634 / volume(center)
    fd = -scale * (e1 - 8*(e2 - e3) - e4) / (12*step)
    print(key, component, f'analytic {analytic:.8f}  FD {fd:.8f}  residual {analytic-fd:+.8f}')
    if max(abs(fd - float(expected)), abs(analytic - fd - float(delta))) > 1e-6:
        raise ValueError(f'{key} {component} differs from the archived result')


components = {(r['key'], r['quantity'], int(r['index_1based'])): float(r['value'])
              for r in rows(AUDIT / 'components.csv')}
for r in rows(AUDIT / 'fd_checks.csv'):
    key, comp = r['key'], r['component']
    if r['probe'] == 'F':
        atom, axis = comp[4:].split('_')
        index = 3 * (int(atom) - 1) + 'xyz'.index(axis) + 1
        ana = components[key, 'F_eV_A', index] * 1000
    else:
        ana = components[key, 'stress_kbar', 1 if comp == 'xx' else 2]
    check(key, comp, AUDIT / 'runs' / key,
          [AUDIT / 'runs' / k for k in r['displaced_keys'].split()],
          float(r['h']), ana, r['fd5'], r['analytic_minus_fd5'])

water = HERE / 'water-xy'
center = water / 'center'
log = (center / 'running_scf.log').read_text()
xy = float(log.rsplit('#TOTAL-STRESS (kbar)#', 1)[1].splitlines()[4].split()[1])
row = next(r for r in rows(HERE / 'water-fd.csv') if r['component'] == 'xy')
check('water-24 supplementary', 'xy', center,
      [water / p for p in ('minus2', 'minus1', 'plus1', 'plus2')],
      float(row['h']), xy, row['dense_fd5'], row['dense_delta'])
