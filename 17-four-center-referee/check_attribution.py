"""Recalculate the five HSE06 error budgets without changing the archive."""
import csv
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXACT = {'water': 'exact96', 'CO2': 'exact108', 'H2O': 'exact180'}


def rows(name):
    with (ROOT / name).open() as stream:
        return list(csv.DictReader(stream))


runs = {r['key']: r for r in rows('summary.csv') if r['accepted'] == '1'}
four = {r['name']: float(r['Exx_eV']) for r in rows('four_center.csv')}
global_ri = {r['name']: float(r['Exx_eV']) for r in rows('global_ri.csv')
             if float(r['gmax']) == 16}


def check(row):
    name = row['name']

    def run(tag):
        return runs[f'{name}-hse-{tag}']

    def exchange(tag):
        return float(run(tag)['Exx_first_eV'])

    scale = 1000 / int(run('L')['nat'])
    ref = exchange(EXACT[name]) if name in EXACT else four[name]
    fit = exchange('riv4') if name in EXACT else global_ri[name]
    observed = scale * (float(run('R')['E_eV']) - float(run('L')['E_eV']))
    terms = dict(screen=scale * (exchange('U') - exchange('L')),
                 radius=scale * (exchange('U4r42') - exchange('U')),
                 global_minus_local=scale * (fit - exchange('U4r42')),
                 rs_minus_global=scale * (exchange('R') - fit),
                 scf_feedback=observed - scale * (exchange('R') - exchange('L')))
    if abs(sum(terms.values()) - observed) > 1e-8:
        raise ValueError(f'{name} energy budget does not close')
    terms.update(obs=observed, exact_first_eV=ref, global_first_eV=fit,
                 global_minus_exact=scale * (fit - ref),
                 L_minus_exact=scale * (exchange('L') - ref),
                 R_minus_exact=scale * (exchange('R') - ref),
                 U42_minus_exact=scale * (exchange('U4r42') - ref))
    for key, value in terms.items():
        if not isclose(value, float(row[key]), rel_tol=1e-10, abs_tol=1e-9):
            raise ValueError(f'{name} {key} differs from attribution.csv')
    print(f"{name}: SCF R-L {observed:+.6f}, first exchange R-exact {terms['R_minus_exact']:+.6f} meV/atom")
    if name in EXACT:
        err = scale * (float(run('R')['E_eV']) - float(run(EXACT[name])['E_eV']))
        print(f"  SCF R-exact {err:+.6f} meV/atom")


for record in rows('attribution.csv'):
    check(record)
