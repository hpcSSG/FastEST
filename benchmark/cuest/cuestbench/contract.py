import math

OPERATIONS = ('overlap', 'hcore', 'j', 'k', 'jk', 'xc', 'gradient', 'pcm')

def validate_operation(name):
    if name not in OPERATIONS:
        raise ValueError('Unsupported operation: ' + name)

def tensor_info(x):
    if isinstance(x, dict): return {k:tensor_info(v) for k,v in x.items()}
    if hasattr(x, 'shape') and hasattr(x, 'dtype'):
        return dict(kind='tensor', shape=list(x.shape), dtype=str(x.dtype),
                    strides=list(x.strides), nbytes=int(x.nbytes),
                    residency='device' if hasattr(x, '__cuda_array_interface__') else 'host')
    if isinstance(x, (list, tuple)):
        return [tensor_info(v) for v in x]
    if isinstance(x, (str, int, float, bool)) or x is None:
        if isinstance(x, float) and not math.isfinite(x):
            return dict(kind='scalar', value=None, nonfinite=str(x))
        return dict(kind='scalar', value=x)
    return dict(kind='opaque', type=type(x).__name__, shape=None)

def compare(a, b, atol=1e-7, rtol=1e-6):
    if len(a) != len(b):
        return dict(passed=False, reason='shape mismatch')
    finite = all(math.isfinite(float(x)) for x in list(a) + list(b))
    errors = [abs(float(x)-float(y)) for x, y in zip(a, b)]
    return dict(passed=finite and all(e <= atol + rtol*abs(float(x))
                for x, e in zip(a, errors)), max_abs=max(errors, default=0) if finite else None,
                atol=atol, rtol=rtol)

def compare_outputs(info_a, info_b, a, b, atol=1e-7, rtol=1e-6):
    def signature(x):
        if isinstance(x, list): return [signature(v) for v in x]
        if 'kind' not in x and 'shape' not in x:
            return {k:signature(v) for k,v in x.items()}
        return (x.get('shape'), x.get('dtype'))
    if signature(info_a) != signature(info_b):
        return dict(passed=False, reason='output structure/shape/dtype mismatch')
    return compare(a, b, atol, rtol)

def compare_application(a, b, energy_atol=1e-7, gradient_atol=1e-6):
    if a.get('status') != 'ok' or b.get('status') != 'ok':
        return dict(passed=False, reason='application not successful')
    ga, gb = a.get('gradient'), b.get('gradient')
    if not ga or not gb or len(ga) != len(gb) or any(len(x)!=3 for x in ga+gb):
        return dict(passed=False, reason='missing/mismatched gradients')
    e = compare([a['energy']], [b['energy']], energy_atol, 0)
    g = compare([v for row in ga for v in row], [v for row in gb for v in row], gradient_atol, 0)
    return dict(passed=e['passed'] and g['passed'], energy=e, gradient=g)
