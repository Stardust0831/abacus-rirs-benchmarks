"""Measure only ranks reported by this run. GPU samples are NVIDIA compute-process memory."""
from pathlib import Path
from time import monotonic, sleep, time
import csv, subprocess, json, os, sys

cmd = ['mpirun','-np',os.environ['NRANK'],'bash',str(Path(__file__).with_name('rank.sh')),os.environ['ABACUS_BIN']]
query = ['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits']
metadata = {key:os.environ[key] for key in ('NRANK','OMP_NUM_THREADS')}
Path('start.json').write_text(json.dumps(metadata,indent=2)+'\n')
t0 = monotonic()
with open('stdout.log','w') as out, open('usage.csv','w') as f:
    p = subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT)
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(('t_s','ranks','rss_sum_KiB','rss_max_rank_KiB','gpu_pids','gpu_sum_MiB','gpu_max_rank_MiB'))
    with open('monitor.err','w') as err:
        while p.poll() is None:
            t = monotonic()
            rss = {}
            for rank in Path('.').glob('rank.*'):
                try:
                    pid = rank.read_text().split()[0]
                    status = Path('/proc',pid,'status').read_text()
                    rss[pid] = int(status.split('VmRSS:')[1].split()[0])
                except (OSError,ValueError,IndexError):
                    continue
            gpu = {}
            try:
                result = subprocess.run(query,stdout=subprocess.PIPE,stderr=err,text=True,timeout=4,check=True)
                for line in result.stdout.splitlines():
                    pid,mem = line.split(',')[:2]
                    if pid.strip() in rss and mem.strip().isdigit():
                        gpu[pid.strip()] = int(mem)
            except (ValueError,subprocess.SubprocessError,OSError) as e:
                print(str(e),file=err)
            writer.writerow((round(t-t0,4),len(rss),sum(rss.values()) if rss else None,max(rss.values(),default=None),
                             len(gpu),sum(gpu.values()) if gpu else None,max(gpu.values(),default=None)))
            f.flush()
            try:
                p.wait(timeout=max(0.01,0.5-(monotonic()-t)))
            except subprocess.TimeoutExpired:
                continue
    metadata.update(wall_s=monotonic()-t0,returncode=p.returncode)
Path('finish.json').write_text(json.dumps(metadata,indent=2)+'\n')
sys.exit(p.returncode)
