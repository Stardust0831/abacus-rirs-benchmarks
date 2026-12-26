"""Recompute energy, stress, convergence and spectral tables from runs/."""
import sys
from pathlib import Path
import numpy as np
from read_ag import AXES, Run, save

def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def axes(arr, prefix):
    return {prefix+axis:v for axis,v in zip(AXES,arr)}


def tensor(arr,prefix):
    return {prefix+i+j:arr[r,c] for r,i in enumerate(AXES) for c,j in enumerate(AXES)}


def d_region(a):
    eligible = (a.f[a.idx]>1e-6) & (a.e-a.ef>-15.)
    return eligible & (a.d>=0.5)


def d_properties(a):
    mask = d_region(a)
    en = (a.e-a.ef)[mask]
    wt = (a.f[a.idx]*a.d)[mask]
    centroid = np.average(en,weights=wt)
    return dict(run=a.name,n=mask.sum(),states_per_k=mask.sum()/a.n**3,
                projected_electrons=wt.sum()*2/a.n**3,center_rel_ef_eV=centroid,
                min_eV=min(en),max_eV=max(en),width_eV=np.ptp(en),
                rms_width_eV=np.sqrt(np.average((en-centroid)**2,weights=wt)))


def spectral(a,b,key,tables):
    assert np.array_equal(a.k,b.k) and np.array_equal(a.idx,b.idx)
    assert np.array_equal(a.rev,b.rev)
    diff = 1000*(b.e-a.e)
    aligned = diff - 1000*(b.ef-a.ef)
    f = a.f[a.idx]
    fb = b.f[b.idx]
    occ = f>1e-6
    pad = a.e-a.ef
    low = (pad>0)&(pad<=3)
    below = (pad>=-3)&(pad<=0)
    dm = d_region(a)
    dx = dm!=d_region(b)
    for i,k in enumerate(a.k):
        ik = a.idx[i]
        for j in range(a.e.shape[1]):
            tables['bands'].append(dict(**key,k=i+1,ibz=ik+1,**axes(k/a.n,'k'),reversal=int(a.rev[i]),
                    multiplicity=a.mult[ik],weight_full=1/a.n**3,band=j+1,ref_eV=a.e[i,j],test_eV=b.e[i,j],
                    ref_relative_eV=pad[i,j],raw_meV=diff[i,j],aligned_meV=aligned[i,j],
                    ref_w_ibz=a.w[ik,j],test_w_ibz=b.w[ik,j],ref_f=f[i,j],test_f=fb[i,j],
                    ref_f_recalc=a.f_theory[ik,j],test_f_recalc=b.f_theory[ik,j],
                    ref_d=a.d[i,j],test_d=b.d[i,j],ref_d_selected=int(dm[i,j]),d_class_change=int(dx[i,j]),
                    ref_occ=int(occ[i,j]),below3=int(below[i,j]),above3=int(low[i,j])))
    groups = {'occupied':occ,'any_printed_positive':f>0,'below3':below,'above3':low,
              'window3':low|below,'all_below_ef':pad<=0,'d_like':dm,'all':np.ones_like(occ)}
    for label,mask in groups.items():
        loc = np.where(mask)
        row = dict(**key,group=label,n_full=mask.sum(),n_ibz=len(set(zip(a.idx[loc[0]],loc[1]))),
                   weight=mask.sum()/a.n**3,electron_sum=2*f[mask].sum()/a.n**3,d_class_changes=dx[mask].sum())
        if mask.any():
            for prefix,values in [('raw',diff),('aligned',aligned)]:
                r = int(np.argmax(np.abs(values[mask])))
                i,j = loc[0][r],loc[1][r]
                row.update({prefix+'_max_abs_meV':abs(values[i,j]),prefix+'_RMS_meV':rms(values[mask]),
                            prefix+'_signed_worst_meV':values[i,j],prefix+'_k':i+1,prefix+'_ibz':a.idx[i]+1,
                            prefix+'_band':j+1,**axes(a.k[i]/a.n,prefix+'_k'),
                            prefix+'_n_gt2meV':int((abs(values[mask])>2).sum())})
                if label=='occupied':
                    row[prefix+'_occ_weighted_RMS_meV'] = np.sqrt(np.average(values[mask]**2,weights=f[mask]))
        tables['band_stats'].append(row)


def compare(a,b,tables):
    assert a.n==b.n and a.sigma==b.sigma and a.smear==b.smear
    for name in ['STRU','KPT']:
        assert (a.folder/name).read_bytes()==(b.folder/name).read_bytes()
    for k in ('scf_thr','scf_ene_thr','exx_pca_threshold','exx_dm_threshold','nbands','exx_erfc_alpha','exx_erfc_omega',
              'ecutwfc','ecutrho','symmetry','smearing_method','exx_hybrid_step','exx_separate_loop'):
        assert a.inp[k]==b.inp[k],k
    key = dict(test=b.name,reference=a.name)
    diff = b.S-a.S
    result = dict(**key,dF_meV_atom=1e3*(b.E-a.E)/a.nat,dEXX_meV_atom=1e3*(b.X-a.X)/a.nat,
                  d_minusTS_meV_atom=1e3*(b.ts-a.ts)/a.nat,d_sigma0_meV_atom=1e3*(b.zero-a.zero)/a.nat,
                  dEF_meV=1e3*(b.ef-a.ef),dP_kbar=diff.trace()/3,max_stress_kbar=np.max(abs(diff)),
                  rms_stress_kbar=rms(diff),**tensor(diff,'dS_kbar_'))
    if a.nat==1:
        spectral(a,b,key,tables)
    else:
        v = 1e3*(b.F-a.F)
        norms = np.linalg.norm(v,axis=1)
        result.update(force_max_vec_meVA=max(norms),force_rms_vec_meVA=rms(norms),worst_atom=1+np.argmax(norms),
                      force_max_component_meVA=abs(v).max(),force_rms_component_meVA=rms(v))
        for i in range(a.nat):
            tables['forces'].append(dict(**key,atom=i+1,**axes(1000*a.F[i],'ref_meVA_'),**axes(1000*b.F[i],'test_meVA_'),
                                         **axes(v[i],'diff_meVA_'),norm_meVA=norms[i]))
    tables['comparisons'].append(result)


def analyze(folder):
    runs = {d.name:Run(d) for d in sorted(Path('runs').glob('*')) if (d/'start.json').exists()}
    names = ('runs','cycles','stress','smearing','Ag4d','forces','bands','band_stats','comparisons',
             'gamma_status','gamma_forces_raw','gamma_stress_raw')
    tables = {k:[] for k in names}
    for name,x in runs.items():
        tables['runs'].append(x.summary)
        tables['cycles'].extend(x.cycles)
        if x.nat==32:
            status = dict(run=name,converged=x.ok,reason=x.reason)
            tables['gamma_status'].append(dict(**status,radius_bohr=x.mode[2:] if x.mode.startswith('rl') else None,
                                                pcg_limit=x.inp.get('exx_rirs','').partition('it=')[2].partition(':')[0],
                                                valid_for_comparison=x.ok,has_forces=x.F is not None,has_stress=x.S is not None))
            if x.F is not None:
                for i,f in enumerate(x.F):
                    tables['gamma_forces_raw'].append(dict(**status,atom=i+1,**axes(f*1000,'meVA_')))
            if x.S is not None:
                tables['gamma_stress_raw'].append(dict(**status,**tensor(x.S,'kbar_'),P_kbar=x.pressure))
        if not x.ok:
            print(name,'incomplete or failed')
            continue
        tables['stress'].append(dict(run=x.name,P_kbar=x.pressure,**tensor(x.S,'S_kbar_')))
        if x.has_eig:
            tables['smearing'].append(x.negative())
        if x.nat==1:
            tables['Ag4d'].append(d_properties(x))
        candidates = ['ref']
        if x.mode.startswith('rl'):
            candidates += ['rs']
            if x.mode!='rl18':
                candidates += ['rl18']
        for mode in candidates:
            if mode==x.mode:
                continue
            refname = '_'.join([str(x.n),x.smear,mode]+[s for s in x.opts if s.startswith(('sig-','pca-','sep-'))])
            ref = runs.get(refname)
            if not ref or not ref.ok:
                candidates_alt = [r for r in runs.values() if r.ok and r.name.startswith(refname+'_')
                                  and r.summary['separate']==x.summary['separate'] and r.sigma==x.sigma
                                  and r.inp['exx_pca_threshold']==x.inp['exx_pca_threshold']]
                ref = candidates_alt[0] if len(candidates_alt)==1 else None
            if ref and ref.ok:
                compare(ref,x,tables)
    for name,rows in tables.items():
        save(folder,name,rows)
    print('Valid',sum(r.ok for r in runs.values()),'/',len(runs),'comparisons',len(tables['comparisons']))


if __name__=='__main__':
    analyze(Path(sys.argv[1] if len(sys.argv)>1 else 'recomputed'))
