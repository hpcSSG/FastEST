"""CLI: application capture and same-input operator replay."""
import argparse
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import statistics
import subprocess
import time
import traceback

def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False, default=str))

def environment():
    import cupy as cp
    import gpu4pyscf.lib.cuest_wrapper as cw
    return dict(packages={n: md.version(n) for n in
        ('gpu4pyscf-cuda12x', 'nvidia-cuest-cu12', 'cupy-cuda12x', 'pyscf', 'cutensor-cu12')},
        wrapper_sha256=hashlib.sha256(Path(cw.__file__).read_bytes()).hexdigest(),
        gpu=subprocess.check_output(['nvidia-smi', '--query-gpu=name,uuid,driver_version', '--format=csv'], text=True),
        cuda_runtime=cp.cuda.runtime.runtimeGetVersion(),
        cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'),
        pip_freeze=subprocess.check_output([os.sys.executable, '-m', 'pip', 'freeze'], text=True))

def application(args):
    import numpy as np
    import cupy as cp
    from cuestbench.workloads import molecule, build
    from cuestbench.trace import Trace
    from cuestbench.contract import tensor_info
    mol = molecule(args.case, args.basis)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    write(out/'application.json', dict(status='running', backend=args.backend))
    mf = build(mol, args.backend, args.method, args.pcm)
    trace = Trace()
    if args.trace: trace.start()
    cp.cuda.runtime.deviceSynchronize()
    start = time.perf_counter()
    try:
        energy = mf.kernel()
        cp.cuda.runtime.deviceSynchronize()
        seconds = time.perf_counter()-start
        if not mf.converged: raise RuntimeError('SCF did not converge')
        dm = mf.make_rdm1()
        out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
        np.savez(out/'inputs.npz', dm=cp.asnumpy(dm),
                 mo_coeff=cp.asnumpy(mf.mo_coeff), mo_occ=cp.asnumpy(mf.mo_occ),
                 mo_energy=cp.asnumpy(mf.mo_energy))
        config = dict(case=args.case, basis=args.basis, method=args.method, pcm=args.pcm)
        from pyscf.df import addons
        auxmol = addons.make_auxmol(mol, 'def2-universal-jkfit')
        write(out/'spec.json', dict(**config, mol=mol.dumps(), nao=mol.nao,
            natm=mol.natm, nbas=mol.nbas, naux=auxmol.nao, aux_nbas=auxmol.nbas,
            max_angular_momentum=int(mol._bas[:,1].max()),
            density=tensor_info(dm), auxbasis='def2-universal-jkfit', conv_tol=1e-10,
            grid=[50,194] if args.method != 'hf' else None))
        result = dict(status='ok', backend=args.backend, energy=float(energy),
            scf_seconds=seconds, iterations=getattr(mf, 'cycles', None), traced=args.trace)
        if args.gradient:
            g = mf.Gradients()
            if args.method != 'hf': g.grid_response = True
            start = time.perf_counter(); grad = g.kernel()
            cp.cuda.runtime.deviceSynchronize()
            result.update(gradient_seconds=time.perf_counter()-start,
                          gradient=cp.asnumpy(cp.asarray(grad)).tolist())
        if args.optimize:
            from pyscf.geomopt.geometric_solver import optimize
            optimized = optimize(mf, maxsteps=args.optimize)
            result['optimized_geometry_bohr'] = optimized.atom_coords().tolist()
        write(out/'application.json', result)
    except Exception:
        write(out/'application.json', dict(status='error', backend=args.backend,
                                          error=traceback.format_exc()))
        raise
    finally:
        trace.stop()
        if args.trace:
            Path(args.out).mkdir(parents=True, exist_ok=True)
            write(Path(args.out)/'trace.json', trace.records)
            write(Path(args.out)/'api_calls.json', trace.api_records)

def replay(args):
    import numpy as np
    import cupy as cp
    from pyscf import gto
    from cuestbench.backends import Backend, timed
    from cuestbench.contract import tensor_info, compare_outputs
    root = Path(args.input)
    spec = json.loads((root/'spec.json').read_text())
    mol = gto.loads(spec['mol'])
    saved = np.load(root/'inputs.npz')
    dm = saved['dm']
    def flat(x):
        if isinstance(x, dict): return np.concatenate([flat(v) for v in x.values()])
        if isinstance(x, (list, tuple)): return np.concatenate([flat(v) for v in x if v is not None])
        return cp.asnumpy(cp.asarray(x)).ravel()
    results, outputs = {}, {}
    for name in ('gpu4pyscf', 'cuest'):
        b = Backend(name)
        try:
            start = time.perf_counter()
            b.prepare(mol, args.operator, dm, spec['method'], spec['pcm'],
                      mo_state={k:saved[k] for k in ('mo_coeff','mo_occ','mo_energy')})
            b.synchronize()
            preparation = time.perf_counter()-start
            out, first = timed(b)
            for _ in range(args.warmup): timed(b)
            samples = []
            for _ in range(args.repeat):
                out, sec = timed(b); samples.append(sec)
            outputs[name] = flat(out)
            results[name] = dict(status='ok', preparation_seconds=preparation,
                first_call_seconds=first, samples_seconds=samples,
                median_seconds=statistics.median(samples),
                min_seconds=min(samples), max_seconds=max(samples), output=tensor_info(out),
                allocator_used_bytes=cp.get_default_memory_pool().used_bytes(),
                memory_method='CuPy pool current bytes; not process/device peak')
        except Exception:
            results[name] = dict(status='error', error=traceback.format_exc())
        finally: b.close()
    if len(outputs) == 2:
        results['validation'] = compare_outputs(results['gpu4pyscf']['output'], results['cuest']['output'],
            outputs['gpu4pyscf'], outputs['cuest'], args.atol, args.rtol)
    write(args.out, dict(operator=args.operator, input=str(root), spec=spec, results=results,
        density_sha256=hashlib.sha256(dm.tobytes()).hexdigest(),
        measurement='synchronized host wall time; adapter overhead included; no trace'))
    if len(outputs) != 2 or not results['validation']['passed']:
        raise RuntimeError('Replay failed or numerical validation failed; see result JSON')

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest='command', required=True)
    env = sub.add_parser('environment'); env.add_argument('--out', required=True)
    app = sub.add_parser('application')
    app.add_argument('--case', choices=['water','ethanol','benzene','hi','vitamin_c','tamoxifen'], default='water')
    app.add_argument('--basis', default='def2-svp')
    app.add_argument('--backend', choices=['cuest','gpu4pyscf'], default='cuest')
    app.add_argument('--method', choices=['hf','pbe0'], default='hf')
    app.add_argument('--pcm', action='store_true'); app.add_argument('--trace', action='store_true')
    app.add_argument('--gradient', action='store_true'); app.add_argument('--optimize', type=int, default=0)
    app.add_argument('--out', required=True)
    rep = sub.add_parser('replay'); rep.add_argument('--input', required=True)
    rep.add_argument('--operator', choices=['overlap','hcore','j','k','jk','xc','pcm','gradient'], required=True)
    rep.add_argument('--out', required=True); rep.add_argument('--warmup', type=int, default=3)
    rep.add_argument('--repeat', type=int, default=10); rep.add_argument('--atol', type=float, default=1e-7)
    rep.add_argument('--rtol', type=float, default=1e-6)
    args = p.parse_args()
    if args.command == 'environment': write(args.out, environment())
    elif args.command == 'application': application(args)
    else:
        if args.repeat < 1 or args.warmup < 0: p.error('repeat >= 1 and warmup >= 0 required')
        replay(args)

if __name__ == '__main__': main()
