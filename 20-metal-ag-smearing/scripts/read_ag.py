"""Validate ABACUS scalar and spectral outputs. Standard library plus NumPy."""
import csv
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

RY = 13.605698
BOHR = 0.529177210903
AXES = 'xyz'


def save(folder, stem, rows):
    rows = list(rows)
    if not rows:
        return
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/(stem+'.csv')).open('w') as out:
        writer = csv.DictWriter(out, fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def last(text, regex):
    matches = re.findall(regex, text, re.M)
    return float(matches[-1]) if matches else None


def read_text(path):
    return path.read_text(errors='replace') if path.is_file() else ''


def parse_map(path, n, nk):
    # The second block is the ABACUS full mesh -> IBZ table, not integer enumeration by guess.
    pieces = path.read_text().split('K-POINTS REDUCTION ACCORDING TO SYMMETRY')
    if len(pieces) == 1:
        assert n == 1
        return np.zeros((1,3),int),np.array([0]),np.array([False])
    table = [x.split() for x in pieces[1].splitlines() if len(x.split())==8 and x.split()[0].isdigit()]
    assert len(table)==n**3
    idx = np.array([int(r[4])-1 for r in table])
    assert set(idx) == set(range(nk))
    k = np.rint(np.array([r[1:4] for r in table],float)*n).astype(int)
    ki = np.rint(np.array([r[5:8] for r in table],float)*n).astype(int)
    assert np.unique(k%n,axis=0).shape == (n**3,3)
    reversed_k = np.any((k-ki)%n,axis=1)
    assert np.all((k[reversed_k]+ki[reversed_k])%n==0)
    for i in range(nk):
        assert len(np.unique(ki[idx==i]%n,axis=0))==1
        assert np.count_nonzero(idx==i)==1+int(np.any(reversed_k[idx==i]))
    return k,idx,reversed_k


def occupation(e, ef, sigma, method):
    x = (ef-e)/(sigma*RY)
    if method=='fd':
        return np.where(x < -200,0,np.where(x>200,1,1/(1+np.exp(-np.clip(x,-200,200)))))
    v = np.vectorize(math.erfc)(-x)/2
    if method=='mp':
        v += x*np.exp(-np.minimum(x*x,200))/(2*math.sqrt(math.pi))
    return v


def force_rows(text):
    if '#TOTAL-FORCE' not in text:
        return
    lines = text.rsplit('#TOTAL-FORCE',1)[1].splitlines()[:45]
    rows = [x.split() for x in lines if re.match(r'^\s*Ag\s*\d+\s+',x)]
    if rows:
        return np.array([x[-3:] for x in rows],float)


class Run:
    def __init__(self,folder):
        self.folder = folder
        self.name = folder.name
        self.out = folder/'OUT.Ag'
        self.n,self.smear,self.mode,*self.opts = self.name.split('_')
        self.n = int(self.n)
        self.nat = 32 if self.n == 1 else 1
        self.meta = json.loads((folder/'start.json').read_text())
        done = json.loads(read_text(folder/'finish.json') or '{}')
        std = read_text(folder/'stdout.log')
        log = read_text(self.out/'running_scf.log')
        info = read_text(self.out/'INPUT.info') or read_text(folder/'INPUT')
        self.inp = {r.split()[0]:' '.join(r.split()[1:]) for ln in info.splitlines()
                    if (r:=ln.partition('#')[0].strip())}
        self.sigma = float(self.inp['smearing_sigma'])
        updates = [float(x) for x in re.findall(r'and rerun SCF\s+(\S+) \(s\)',std)]
        deltas = [float(x) for x in re.findall(r'deltaE \(eV\) from outer loop:\s+(\S+)',std)]
        separate = self.inp.get('exx_separate_loop','1').lower() in ('1','true')
        marker = 'Updating EXX' if separate else 'Entering 2nd SCF'
        cycles = [re.findall(r'^\s*GV(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)',block,re.M)
                  for block in std.split(marker)]
        self.cycles = []
        for i,steps in enumerate(cycles):
            self.cycles.append(dict(run=self.name,outer=i,inner=len(steps),exx_s=updates[i-1] if 0<i<=len(updates) else None,
                                    deltaE_eV=deltas[i-1] if 0<i<=len(deltas) else None,
                                    final_drho=float(steps[-1][3]) if steps else None,
                                    sum_scf_s=sum(float(s[-1]) for s in steps) if steps else None))
        usage = list(csv.DictReader(read_text(folder/'usage.csv').splitlines()))
        def peak(key):
            return max((int(r[key]) for r in usage if r.get(key)),default=None)
        self.E = last(log,r'!FINAL_ETOT_IS\s+(\S+)')
        self.X = last(log,r'^\s*E_exx\s+\S+\s+(\S+)')
        self.ef = last(log,r'^\s*E_Fermi\s+\S+\s+(\S+)')
        self.ts = last(log,r'^\s*E_entropy\(-TS\)\s+\S+\s+(\S+)')
        self.zero = last(log,r'^\s*E_KS\(sigma->0\)\s+\S+\s+(\S+)')
        self.S = None
        self.F = force_rows(log)
        if '#TOTAL-STRESS (kbar)#' in log:
            self.S = np.array([x.split() for x in log.rsplit('#TOTAL-STRESS (kbar)#',1)[1].splitlines()[4:7]],float)
            assert self.S.shape==(3,3) and np.isfinite(self.S).all()
            self.pressure = self.S.trace()/3
            assert abs(last(log,r'#TOTAL-PRESSURE#.*:\s+(\S+) kbar')-self.pressure) < 1e-6
        passed = bool(deltas and len(deltas)==len(updates)
                      and (deltas[-1] < float(self.inp['scf_ene_thr']) or len(cycles[-1])==1))
        if not separate:
            passed = bool(len(cycles)==2 and cycles[-1] and float(cycles[-1][-1][3]) < float(self.inp['scf_thr'])
                          and abs(float(cycles[-1][-1][2])) < float(self.inp['scf_ene_thr']))
        self.ok = bool(done.get('returncode')==0 and '#SCF IS CONVERGED#' in log and self.E is not None
                       and self.S is not None and passed
                       and (self.nat==1 or (self.F is not None and self.F.shape==(32,3))))
        self.summary = dict(run=self.name,natoms=self.nat,
                            returncode=done.get('returncode'),valid=self.ok,mpi=self.meta['NRANK'],threads=self.meta['OMP_NUM_THREADS'],
                            separate=separate,inner_total=sum(map(len,cycles)),outer=len(updates) if separate else None,
                            deltaE_eV=deltas[-1] if deltas else None,
                            exx_timer_s=last(log,r'^\s*Exx_LRI_Interface\s+cal_exx_elec\s+(\S+)'),
                            exx_steps=last(log,r'^\s*Exx_LRI_Interface\s+cal_exx_elec\s+\S+\s+(\d+)'),
                            exx_sum_s=sum(updates) if updates else None,wall_s=done.get('wall_s'),
                            last_sample_s=float(usage[-1]['t_s']) if usage else None,
                            rss_sum_KiB=peak('rss_sum_KiB'),rss_rank_KiB=peak('rss_max_rank_KiB'),
                            gpu_sum_MiB=peak('gpu_sum_MiB'),gpu_rank_MiB=peak('gpu_max_rank_MiB'),
                            gpu_ranks=peak('gpu_pids'),sigma_Ry=self.sigma)
        self.reason = 'converged'
        if not self.ok:
            pcg = re.search(r'RI-RS local PCG [^\n]+',std)
            if pcg:
                self.reason = pcg.group(0).strip()
            elif 'oom_kill' in std or 'Out Of Memory' in std:
                self.reason = 'Slurm OOM'
            elif 'SCF IS NOT CONVERGED' in std:
                self.reason = 'SCF not converged'
            elif separate and len(deltas)==int(self.inp.get('exx_hybrid_step',-1)) and not passed:
                self.reason = 'EXX capped above tolerance'
            else:
                self.reason = 'incomplete or failed'
        self.summary['reason'] = self.reason
        self.has_eig = (self.out/'eig_occ.txt').is_file()
        if self.ok:
            assert all(x is not None and math.isfinite(x) for x in (self.E,self.X,self.ef,self.ts,self.zero))
            assert abs(last(log,r'^\s*E_KohnSham\s+\S+\s+(\S+)')-self.E)<1e-6
            self.summary.update(F_eV=self.E,EXX_eV=self.X,minusTS_eV=self.ts,sigma0_eV=self.zero,EF_eV=self.ef,P_kbar=self.pressure,
                                max_S_minus_ST_kbar=np.max(abs(self.S-self.S.T)))
        if self.ok and self.has_eig:
            self.read_bands()

    def read_bands(self):
        parts = (self.out/'eig_occ.txt').read_text().split(' spin=1 k-point=')[1:]
        self.nk = len(parts)
        values = np.array([[list(map(float,row.split())) for row in block.splitlines()[1:] if row.strip()] for block in parts])
        assert values.shape==(self.nk,int(self.inp['nbands']),3)
        assert np.all(values[:,:,0]==np.arange(1,values.shape[1]+1))
        assert np.min(np.diff(values[:,:,1],axis=1))>-1e-8
        self.k,self.idx,self.rev = parse_map(self.out/'KPT.info',self.n,self.nk)
        self.mult = np.bincount(self.idx)
        self.ei = values[:,:,1]
        self.w = values[:,:,2]
        self.f = self.w/(2*self.mult[:,None]/self.n**3)
        self.f_theory = occupation(self.ei,self.ef,self.sigma,self.smear)
        assert abs(self.w.sum()-19*self.nat)<1e-6
        assert np.max(np.abs(self.f-self.f_theory))<1e-7
        self.e = self.ei[self.idx]
        self.summary.update(ibz=self.nk,full=self.n**3,nbands=values.shape[1],
                            min_highest_minus_ef_eV=np.min(self.e[:,-1]-self.ef))
        if self.nat==1:
            xml = ET.parse(self.out/'pbands1.xml')
            by_l = np.zeros((4,*self.ei.shape))
            for orbital in xml.findall('orbital'):
                by_l[int(orbital.attrib['l'])] += np.fromstring(orbital.findtext('data'),sep=' ').reshape(self.ei.shape)
            self.d = by_l[2][self.idx]
            self.summary.update(max_proj_sum_error=np.max(abs(by_l.sum(axis=0)-1.0)))
            assert self.summary['max_proj_sum_error']<1e-4
            assert self.summary['min_highest_minus_ef_eV']>3

    def negative(self):
        minloc = np.unravel_index(np.argmin(self.w),self.w.shape)
        count = lambda x: int(np.sum((x<0)*self.mult[:,None]))
        return dict(run=self.name,method=self.smear,sigma_Ry=self.sigma,electrons=self.w.sum(),min_w=self.w.min(),
                    ik_min_w=minloc[0]+1,band_min_w=minloc[1]+1,min_f=self.f.min(),max_f=self.f.max(),
                    neg_ibz=(self.w<0).sum(),neg_full=count(self.f),neg_full_f_lt_minus1e_8=count(self.f+1e-8),
                    neg_w_sum=self.w[self.w<0].sum(),recalc_neg_full=count(self.f_theory),
                    recalc_min_f=self.f_theory.min(),max_fit_error=np.max(abs(self.f-self.f_theory)))
