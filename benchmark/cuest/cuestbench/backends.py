import time
import cupy as cp
from .contract import validate_operation
from .workloads import build

class Backend:
    """Semantic operators in PySCF AO order. cuEST uses official adapter."""
    def __init__(self, name): self.name = name

    def prepare(self, mol, operation, dm, method='hf', pcm=False, mo_state=None):
        validate_operation(operation)
        if operation == 'gradient' and mo_state is None:
            raise ValueError('Gradient requires converged MO state; application-only for now')
        self.mf = build(mol, self.name, method, pcm)
        self.dm = cp.asarray(dm)
        self.operation = operation
        if mo_state is not None:
            from gpu4pyscf.lib.cupy_helper import tag_array
            for key in ('mo_coeff','mo_occ','mo_energy'):
                setattr(self.mf, key, cp.asarray(mo_state[key]))
            self.mf.converged = True
            self.dm = tag_array(self.dm, mo_coeff=self.mf.mo_coeff, mo_occ=self.mf.mo_occ)
        if operation == 'xc' and method == 'hf': raise ValueError('XC needs DFT')
        if operation == 'xc' and self.name == 'gpu4pyscf':
            self.mf.grids.build(mol)
        if operation == 'gradient' and self.name == 'gpu4pyscf':
            self.mf.with_df.build()
            if hasattr(self.mf, 'grids'): self.mf.grids.build(mol)
        if operation == 'pcm' and not pcm: raise ValueError('PCM not configured')
        return self

    def run(self):
        mf, op = self.mf, self.operation
        if op == 'gradient':
            grad = mf.Gradients()
            if hasattr(mf, 'xc'): grad.grid_response = True
            return {'gradient':cp.asarray(grad.kernel())}
        if op == 'overlap': return {'overlap':cp.asarray(mf.get_ovlp())}
        if op == 'hcore': return {'hcore':cp.asarray(mf.get_hcore())}
        if op in ('j', 'k', 'jk'):
            j, k = mf.get_jk(dm=self.dm, with_j=op != 'k', with_k=op != 'j')
            return {'j':j, 'k':k} if op == 'jk' else {'j':j} if op == 'j' else {'k':k}
        if op == 'xc':
            # Official cuEST adapter deliberately returns NaN for nelec.
            # The common semantic outputs are XC energy and AO potential.
            _, exc, vxc = mf._numint.nr_rks(mf.mol, mf.grids, mf.xc, self.dm)
            return {'exc':cp.asarray(exc), 'vxc':cp.asarray(vxc)}
        if op == 'pcm':
            energy, potential = mf.with_solvent.kernel(self.dm)
            return {'solvation_energy':cp.asarray(energy), 'potential':cp.asarray(potential)}
        raise ValueError(op)

    def synchronize(self): cp.cuda.runtime.deviceSynchronize()
    def close(self):
        self.mf = None
        self.dm = None

def timed(backend):
    backend.synchronize()
    start = time.perf_counter()
    out = backend.run()
    backend.synchronize()
    return out, time.perf_counter()-start
