"""Same-density decomposition of the observed HI/TZVP application discrepancy."""
import json
from pathlib import Path
import numpy as np
import cupy as cp
from pyscf import gto
from cuestbench.backends import Backend
import gpu4pyscf.lib.cuest_wrapper as cw

root = Path('results/verified')
case = root/'hi-hf-def2-tzvp-gpu4pyscf'
spec = json.loads((case/'spec.json').read_text())
saved = np.load(case/'inputs.npz')
mol = gto.loads(spec['mol']); dm = cp.asarray(saved['dm'])
states = {k:saved[k] for k in ('mo_coeff','mo_occ','mo_energy')}
values = {}
for name in ('gpu4pyscf','cuest'):
    b = Backend(name).prepare(mol,'jk',saved['dm'],mo_state=states)
    h = cp.asarray(b.mf.get_hcore()); jk = b.run()
    t = cp.asarray(mol.intor_symmetric('int1e_kin'))
    v = cp.asarray(mol.intor_symmetric('int1e_nuc'))
    ecp = cp.asarray(mol.intor_symmetric('ECPscalar'))
    if name == 'cuest':
        handles = b.mf.handles
        def reorder(x): return cw.cuest_to_pyscf_output_reorder_spherical(mol,x)
        t = reorder(cw.cuest_compute_kineticint(mol,handles.cuest_handle,handles.oeintplan_handle))
        v = reorder(cw.cuest_compute_potentialint(mol,cp.asarray(mol.atom_coords()),
            cp.asarray(-mol.atom_charges(),dtype=cp.float64),handles.cuest_handle,handles.oeintplan_handle))
        ecp = reorder(cw.cuest_compute_ecpint(mol,handles.cuest_handle,
            handles.ecpintplan_handle,b.mf.maximum_workspace_bytes))
    values[name] = dict(h=h,t=t,v=v,ecp=ecp,**jk)
    b.close()
deltas = {}
for key in values['cuest']:
    delta = values['cuest'][key]-values['gpu4pyscf'][key]
    deltas[key] = dict(max_abs=float(cp.max(cp.abs(delta))),
                       density_contraction=float(cp.einsum('ij,ji',delta,dm)))
out = dict(description='cuEST minus native, identical saved native density and MO state',
           terms=deltas,
           hf_energy_difference_from_terms=deltas['h']['density_contraction']+
             .5*deltas['j']['density_contraction']-.25*deltas['k']['density_contraction'])
(root/'ecp_discrepancy.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
