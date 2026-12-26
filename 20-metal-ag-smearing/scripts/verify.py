"""Audit the supplied measurement set or a fresh offline recalculation."""
import csv
import math
import sys
from collections import Counter
from pathlib import Path
import tempfile
import subprocess
from analyze import analyze
from density import main as density


def compare_csv(reference, actual):
    with reference.open() as a, actual.open() as b:
        for i, (left, right) in enumerate(zip(csv.reader(a), csv.reader(b), strict=True), 1):
            for j, (x, y) in enumerate(zip(left, right, strict=True), 1):
                if x == y:
                    continue
                try:
                    if math.isclose(float(x), float(y), rel_tol=1e-10, abs_tol=1e-12):
                        continue
                except ValueError:
                    pass
                raise ValueError(f"{reference}:{i} column {j}: {x} vs {y}")


def audit(folder):
    def rows(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    cases = {r['run']:r for r in rows('runs')}
    assert len(cases)==24 and sum(r['valid']=='True' for r in cases.values())==10
    assert len(rows('comparisons'))==5
    d = rows('bands')
    assert len(d)==24*(216+4*64)
    assert len(rows('Ag4d'))==10
    assert all(abs(float(r['electrons'])-19)<1e-6 for r in rows('smearing'))
    assert all(r['valid_for_comparison']=='False' for r in rows('gamma_status'))
    assert len(rows('gamma_status'))==14
    counts = Counter(x['run'] for x in rows('gamma_forces_raw'))
    assert len(counts)>=4 and all(v==32 for v in counts.values())
    assert all(x['converged']=='False' for x in rows('gamma_stress_raw'))
    for n,expect in ((10,896),(18,1024),(24,1024)):
        pairs = sum(int(r['neighbors']) for r in rows('gamma_neighborhoods') if int(r['r_bohr'])==n)
        assert pairs==expect
    for subset in rows('comparisons'):
        test,ref = subset['test'],subset['reference']
        a,b = cases[ref],cases[test]
        for name,column in (('F_eV','dF_meV_atom'),('EXX_eV','dEXX_meV_atom'),('EF_eV','dEF_meV')):
            assert abs((float(b[name])-float(a[name]))*1000-float(subset[column]))<1e-7
        delta_p = sum(float(subset['dS_kbar_'+ax+ax]) for ax in 'xyz')/3
        assert abs(float(subset['dP_kbar'])-delta_p)<1e-8
        for axis in 'xyz':
            for other in 'xyz':
                col = axis+other
                tensor = {r['run']:float(r['S_kbar_'+col]) for r in rows('stress')}
                assert abs(tensor[test]-tensor[ref]-float(subset['dS_kbar_'+col]))<1e-8
        if 'gaussian' in test:
            data = [r for r in d if r['test']==test and float(r['ref_f'])>1e-6]
            assert len(data)==(631 if test.startswith('4_') else 2061)
            errors = [((float(r['test_eV'])-float(b['EF_eV']))-(float(r['ref_eV'])-float(a['EF_eV'])))*1e3 for r in data]
            worst = max(map(abs,errors))
            rms = math.sqrt(sum(y*y for y in errors)/len(errors))
            check = next(r for r in rows('band_stats') if r['test']==test and r['group']=='occupied')
            assert abs(worst-float(check['aligned_max_abs_meV']))<1e-7
            assert abs(rms-float(check['aligned_RMS_meV']))<1e-7
            print(test,len(data),'max/RMS meV',round(worst,6),round(rms,6))
    script = Path('scripts/cases.py').resolve()
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([sys.executable,'-B',script,*cases],cwd=temp,check=True)
        for name,case in cases.items():
            p = Path('runs')/name
            for f in ['INPUT','KPT','STRU']:
                assert (Path(temp)/p/f).read_bytes()==(p/f).read_bytes()
            assert (p/'finish.json').exists()
            for f in ('running_scf.log','warning.log'):
                assert (p/'OUT.Ag'/f).is_file()
        out = Path(temp)/'tables'
        analyze(out)
        density(out,folder/'density_blocks.csv')
        files = sorted(p.name for p in folder.glob('*.csv'))
        assert len(files)==15 and files==sorted(p.name for p in out.glob('*.csv'))
        for f in files:
            compare_csv(folder/f,out/f)
    print('PASS',len(cases),'attempts,',len(d),'band samples,',len(counts),'force outputs, 72 inputs, 15 tables')


if __name__=='__main__':
    if not __debug__:
        sys.exit("Run without -O to enable consistency checks")
    audit(Path(sys.argv[1] if len(sys.argv)>1 else 'tables'))
