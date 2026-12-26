"""Generate the Ag comparison matrix without ever replacing a submitted run."""
from pathlib import Path
from itertools import product
import random
import sys

BOHR = 0.529177210903
A = 4.085
PRIM = ((0,.5,.5),(.5,0,.5),(.5,.5,0))
UNIT = ((1,0,0),(0,1,0),(0,0,1))
GRID = '60x974:0:1e-12:becke2:equal:tail=3.8'


def structure(large):
    rng = random.Random(286)
    rows = []
    if large:
        for trans in product(range(2),repeat=3):
            for site in ((0,0,0),) + PRIM:
                rows.append([((i+x)*A + rng.uniform(-0.025,0.025))/(2*A) % 1
                             for i,x in zip(trans,site)])
    else:
        rows = [(0,0,0)]
    lines = ['ATOMIC_SPECIES','Ag 107.8682 Ag_ONCV_PBE-1.0.upf','',
             'NUMERICAL_ORBITAL','Ag_gga_7au_100Ry_4s2p2d1f.orb','',
             'LATTICE_CONSTANT',str((2 if large else 1)*A/BOHR),'','LATTICE_VECTORS']
    lines += [' '.join(map(str,x)) for x in (UNIT if large else PRIM)]
    lines += ['','ATOMIC_POSITIONS','Direct','Ag','0',str(len(rows))]
    lines += [' '.join(f'{v:.16f}' for v in x)+' 1 1 1' for x in rows]
    return '\n'.join(lines)+'\n'


def generate(case):
    if Path(case).name != case:
        raise ValueError("Supply a case name without a directory")
    n,smearing,method,*options = case.split('_')
    n = int(n)
    large = n == 1
    nbands = 384 if large else 24
    settings = dict(x.split('-') for x in options)
    alpha = settings.get('a','6')
    grid = settings.get('grid','60x974') + GRID[6:]
    pca = settings.get('pca','1e-6')
    separate = int(settings.get('sep','1'))
    it = settings.get('it','256')
    sigma = settings.get('sig','0.015')
    radius = method.removeprefix('rl')
    rirs = 'off'
    if method != 'ref':
        spec = 'compact=1' if large else 'q_group_size=auto,q_reuse=1'
        if method.startswith('rl'):
            spec = f'linear=atom:rq={radius}:ro={radius}:it={it}:tol=1e-7:ftol=1e-8:tail=3.8'
        rirs = f'alpha={alpha},{spec},grid={grid}'
    inputs = f"""INPUT_PARAMETERS
suffix Ag
calculation scf
basis_type lcao
pseudo_dir ../../assets/
orbital_dir ../../assets/
ntype 1
nspin 1
symmetry 0
gamma_only 0
dft_functional hse
ks_solver scalapack_gvx
device cpu
device_exx cpu
nbands {nbands}
ecutwfc 100
ecutrho 400
scf_thr 1e-8
scf_ene_thr 1e-7
scf_nmax 120
mixing_type broyden
mixing_beta 0.35
mixing_ndim 12
smearing_method {smearing}
smearing_sigma {sigma}
exx_separate_loop {separate}
exx_hybrid_step 60
exx_mixing_beta 1
exx_real_number 1
exx_pca_threshold {pca}
exx_c_threshold 1e-7
exx_v_threshold 1e-7
exx_dm_threshold 1e-8
exx_c_grad_threshold 1e-7
exx_v_grad_threshold 1e-7
exx_c_grad_r_threshold 1e-7
exx_v_grad_r_threshold 1e-7
exx_rirs {rirs}
cal_stress 1
cal_force {int(large)}
out_band 1 14
out_proj_band {int(not large)}
out_dmk 1 14
"""
    folder = Path('runs')/case
    folder.mkdir(parents=True, exist_ok=True)
    for name,text in [('INPUT',inputs),('STRU',structure(large)),
                      ('KPT',f'K_POINTS\n0\nGamma\n{n} {n} {n} 0 0 0\n')]:
        dest = folder/name
        if dest.exists():
            if dest.read_text() != text:
                raise FileExistsError(dest)
        else:
            dest.write_text(text)


if __name__ == '__main__':
    for case in sys.argv[1:]:
        generate(case)
