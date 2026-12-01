"""Inspect effective adapter settings after suite completion (not a timed run)."""
import argparse
import hashlib
import json
from pathlib import Path
from pyscf import gto
from cuestbench.workloads import build

p = argparse.ArgumentParser(); p.add_argument('root'); a = p.parse_args()
root = Path(a.root)
records = []
for path in sorted(root.glob('*-gpu4pyscf/spec.json')):
    s = json.loads(path.read_text())
    for name in ['gpu4pyscf','cuest']:
        mf = build(gto.loads(s['mol']), name, s['method'], s['pcm'])
        keys = ['conv_tol','direct_scf_tol','threshold_pq','density_fitting_cutoff',
                'maximum_workspace_bytes','math_mode','turn_on_cuest_jk',
                'turn_on_cuest_hcore','turn_on_cuest_xc','turn_on_cuest_pcm']
        settings = {k:getattr(mf,k) for k in keys if hasattr(mf,k)}
        if hasattr(mf,'grids'):
            grid = mf.grids
            settings['grid'] = dict(atom_grid=grid.atom_grid,
                becke_scheme=getattr(grid.becke_scheme,'__name__',str(grid.becke_scheme)),
                radii_adjust=str(grid.radii_adjust),
                prune=getattr(grid.prune,'__name__',str(grid.prune)),
                coordinate_equality='not directly verified; cuEST exposes opaque grid handle')
        records.append(dict(case=path.parent.name, backend=name, settings=settings))
        del mf
(root/'effective_settings.json').write_text(json.dumps(records,indent=2,default=str))
base = Path(__file__).resolve().parent
manifest = {str(p.relative_to(base)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in base.rglob('*') if p.is_file() and
            not any(v in p.parts for v in ('results','__pycache__','.git')) and p.suffix in ('.py','.sh','.xyz','.txt')}
(root/'source_manifest.json').write_text(json.dumps(manifest,indent=2))
