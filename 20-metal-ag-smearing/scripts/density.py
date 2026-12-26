"""Rebuild shell and support statistics from archived norms or fresh DM(k)."""
import csv
import sys
import itertools
from pathlib import Path
import numpy as np
from read_ag import BOHR, Run, save
from cases import A, PRIM, structure


def dmk(path, size):
    text = path.read_text().split('\n\n')[-1]
    if len(text)<200:
        text = path.read_text().strip().split('\n\n')[-1]
    a = np.fromstring(text.translate(str.maketrans({'(':' ',')':' ', ',':' '})),sep=' ')
    m = a.view(complex).reshape(size,size)
    assert abs(m-m.conj().T).max()<1e-8
    return m/2


def folded(x):
    n = x.n
    p = np.array([dmk(x.out/f'dmk{i+1}_nao.txt',27) for i in range(x.nk)])
    weights = p[x.idx]/x.mult[x.idx,None,None]
    weights[x.rev] = weights[x.rev].conj()
    mesh = np.empty((n,n,n,27,27),complex)
    mesh[tuple((x.k%n).T)] = weights
    blocks = np.fft.fftn(mesh,axes=(0,1,2))
    assert np.max(abs(blocks.imag))<2e-7
    return *geometry(n),np.linalg.norm(blocks.real.reshape((-1,27,27)),axis=(1,2))


def geometry(n):
    cells = np.array(list(itertools.product(range(n),repeat=3)))
    images = np.array(list(itertools.product(range(-1,2),repeat=3)))
    v = (cells[:,None,:]+n*images) @ np.array(PRIM)
    d = np.linalg.norm(v,axis=2).min(axis=1)*A/BOHR
    return cells,d


def gamma_geometry():
    lines = structure(True).strip().splitlines()
    pos = np.array([x.split()[:3] for x in lines[-32:]],float)
    delta = pos[:,None,:]-pos[None,:,:]
    r = (delta-np.rint(delta))*(2*A/BOHR)
    return np.linalg.norm(r,axis=2)


def gamma(x):
    assert (x.folder/'STRU').read_text()==structure(True)
    p = dmk(x.out/'dmk1_nao.txt',864)
    blocks = p.reshape(32,27,32,27).transpose(0,2,1,3).reshape(-1,27,27)
    ij = np.array(list(itertools.product(range(1,33),repeat=2)))
    return ij,gamma_geometry().ravel(),np.linalg.norm(blocks,axis=(1,2))


def main(out, archived=None):
    norms_by_cell = {}
    if archived:
        with archived.open() as stream:
            for row in csv.DictReader(stream):
                key = row['run'],tuple(map(int,row['cell_ijk_or_atoms_ij'].split()))
                norms_by_cell[key] = float(row['frobenius'])
    rows,groups,radii = [],[],[]
    dist = gamma_geometry()
    support = []
    for r in (8,10,12,18,24):
        for i,ds in enumerate(dist):
            support.append(dict(atom=i+1,r_bohr=r,neighbors=int((ds<=r+1e-9).sum()),max_min_image_bohr=ds.max(),
                                atoms_covered=' '.join(str(j+1) for j in np.flatnonzero(ds<=r+1e-9))))
    save(out,'gamma_neighborhoods',support)
    for folder in sorted(Path('runs').glob('*')):
        if not (folder/'finish.json').is_file():
            continue
        x = Run(folder)
        if not x.ok:
            continue
        if x.nat==1:
            if x.smear!='gaussian':
                continue
            if archived:
                loc,distance = geometry(x.n)
                norms = np.array([norms_by_cell[x.name,tuple(cell)] for cell in loc])
            else:
                loc,distance,norms = folded(x)
        else:
            loc,distance,norms = gamma(x)
        on = np.mean(norms[distance<1e-7])
        for loc_i,d,val in zip(loc,distance,norms):
            rows.append(dict(run=x.name,cell_ijk_or_atoms_ij=' '.join(map(str,loc_i)),d_bohr=d,
                             frobenius=val,relative_onsite=val/on))
        shell = np.rint((distance*BOHR/A)**2 * 2).astype(int)
        for label in sorted(set(shell)):
            idx = shell==label
            t = norms[idx]
            groups.append(dict(run=x.name,shell_n=label,count=len(t),min_bohr=min(distance[idx]),max_bohr=max(distance[idx]),
                               mean_bohr=np.mean(distance[idx]),mean_norm=t.mean(),mean_rel=t.mean()/on,max_rel=t.max()/on,
                               sq_fraction=np.sum(t*t)/np.sum(norms**2)))
        for r in (8,10,12,18,24):
            mask = distance<=r+1e-9
            counts = mask.reshape(x.nat,-1).sum(axis=1)
            radii.append(dict(run=x.name,r_bohr=r,max_distance_bohr=max(distance),
                              ordered_pairs_kept=int(sum(mask)),pairs_total=len(mask),
                              kept_per_center_min=min(counts),kept_per_center_max=max(counts),
                              omitted_sq_fraction=np.sum(norms[~mask]**2)/np.sum(norms**2),
                              max_omitted_rel=max(norms[~mask]/on,default=None)))
    save(out,'density_blocks',rows)
    save(out,'density_shells',groups)
    save(out,'radius_support',radii)


if __name__=='__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else None)
