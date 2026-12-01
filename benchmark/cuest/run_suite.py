"""Configuration-driven application capture and operator replay workers."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from cuestbench.config import load_suite

BASE = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--config', type=Path, default=BASE/'configs/suites/smoke.json',
                   help='A suite JSON or an individual workload JSON')
    p.add_argument('--out', type=Path, default=Path('results'))
    p.add_argument('--gpu', default='0')
    p.add_argument('--list', action='store_true', help='List resolved configurations without GPU imports')
    a = p.parse_args()
    suite = load_suite(a.config)
    if a.list:
        print(json.dumps(suite,indent=2)); return
    root = a.out.resolve()
    if root.exists() and any(root.iterdir()): p.error('Choose an empty output directory')
    root.mkdir(parents=True,exist_ok=True)
    (root/'resolved_config.json').write_text(json.dumps(suite,indent=2))
    os.environ['CUDA_VISIBLE_DEVICES'] = a.gpu
    os.environ['OMP_NUM_THREADS'] = '4'
    m = suite['measurement']; jobs = []
    def run(label, argv):
        with (root/(label+'.log')).open('w') as log:
            try:
                r = subprocess.run([sys.executable,str(BASE/'run.py')]+argv,
                    cwd=BASE,stdout=log,stderr=subprocess.STDOUT,timeout=m['timeout_seconds'])
                code = r.returncode
            except subprocess.TimeoutExpired: code = 'timeout'
        jobs.append(dict(label=label,command=argv,returncode=code))
        (root/'suite.json').write_text(json.dumps(jobs,indent=2))
        return code == 0
    run('environment',['environment','--out',str(root/'environment.json')])
    for c in suite['workloads']:
        tag = c['id']; successful = {}
        for backend in suite['backends']:
            argv = ['application','--case',c['case'],'--basis',c['basis'],
                    '--method',c['method'],'--backend',backend,'--out',str(root/(tag+'-'+backend))]
            if c['gradient']: argv += ['--gradient']
            if c['pcm']: argv += ['--pcm']
            successful[backend] = run(tag+'-'+backend,argv)
            if backend == 'cuest' and suite['trace_cuest'] and successful[backend]:
                traced = list(argv); traced[traced.index('--out')+1] = str(root/(tag+'-trace'))
                run(tag+'-trace',traced+['--trace'])
        if not successful['gpu4pyscf']: continue
        for op in c['operators']:
            run(tag+'-'+op,['replay','--input',str(root/(tag+'-gpu4pyscf')),
                '--operator',op,'--out',str(root/(tag+'-'+op+'.json')),
                '--repeat',str(m['repeat']),'--warmup',str(m['warmup']),
                '--atol',str(m['atol']),'--rtol',str(m['rtol'])])
    for c in suite['optimizations']:
        run(c['id'],['application','--case',c['case'],'--basis',c['basis'],
            '--method',c['method'],'--backend',c['backend'],'--optimize',str(c['maxsteps']),
            '--out',str(root/c['id'])])
    if any(j['returncode'] != 0 for j in jobs): return 1
    return 0

if __name__ == '__main__': sys.exit(main())
