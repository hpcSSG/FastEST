"""Fixed molecular geometries, Angstrom; no artificial water padding."""
from pathlib import Path

CASES = {
 'water': dict(atom='O 0 0 .1174; H -.757 0 -.4696; H .757 0 -.4696'),
 'ethanol': dict(atom='C -0.748 0.015 0.024; C 0.748 -0.015 -0.024; O 1.407 1.199 0.010; H -1.129 -0.525 0.899; H -1.129 -0.480 -0.876; H -1.116 1.043 0.024; H 1.129 -0.555 0.850; H 1.129 -0.525 -0.924; H 2.352 1.045 0.010'),
 'benzene': dict(atom='C 1.397 0 0; C .6985 1.20984 0; C -.6985 1.20984 0; C -1.397 0 0; C -.6985 -1.20984 0; C .6985 -1.20984 0; H 2.481 0 0; H 1.2405 2.14861 0; H -1.2405 2.14861 0; H -2.481 0 0; H -1.2405 -2.14861 0; H 1.2405 -2.14861 0'),
 'hi': dict(atom='H 0 0 0; I 2 0 0', ecp='def2-svp'),
}
for key, filename in [('vitamin_c','Vitamin_C.xyz'),('tamoxifen','Tamoxifen.xyz')]:
    CASES[key] = dict(atom=str(Path(__file__).resolve().parent.parent/'data'/filename))

def molecule(case, basis):
    from pyscf import gto
    spec = dict(CASES[case])
    if 'ecp' in spec: spec['ecp'] = basis
    return gto.M(**spec, basis=basis, unit='Angstrom', verbose=3)

def build(mol, backend, method='hf', pcm=False):
    from pyscf.dft.gen_grid import stratmann
    mf = mol.RHF() if method == 'hf' else mol.RKS(xc='PBE0')
    mf = mf.density_fit(auxbasis='def2-universal-jkfit').to_gpu()
    mf.conv_tol = 1e-10
    mf.max_cycle = 100
    if method != 'hf':
        mf.grids.atom_grid = (50, 194)
        mf.grids.becke_scheme = stratmann
        mf.grids.radii_adjust = None
    if pcm:
        mf = mf.PCM()
        mf.with_solvent.surface_discretization_method = 'ISWIG'
    if backend == 'cuest':
        from gpu4pyscf.lib.cuest_wrapper import apply_cuest_wrapper
        mf = apply_cuest_wrapper(mf)
    elif backend != 'gpu4pyscf':
        raise ValueError('Unknown backend ' + backend)
    return mf
