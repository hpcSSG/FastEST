"""Diagnostic Python-boundary trace; never used for replay timing."""
import sys
import time
from .contract import tensor_info

class Trace:
    def __init__(self):
        self.records = []
        self.active = {}
        self.previous = None
        self.originals = {}
        self.api_records = []
        self.stack = []
        self.counter = 0

    def profile(self, frame, event, arg):
        name = frame.f_code.co_name
        if 'cuest_wrapper' not in frame.f_code.co_filename or not name.startswith('cuest_'):
            return
        if event == 'call':
            args = {k: tensor_info(v) for k, v in frame.f_locals.items()
                    if 'handle' not in k and 'pointer' not in k}
            self.counter += 1
            cid = self.counter
            parent = self.stack[-1] if self.stack else None
            self.stack.append(cid)
            self.active[id(frame)] = (time.perf_counter(), args, cid, parent)
        elif event == 'return' and id(frame) in self.active:
            start, args, cid, parent = self.active.pop(id(frame))
            self.stack.remove(cid)
            arrays = {k: tensor_info(v) for k, v in frame.f_locals.items()
                      if hasattr(v, 'shape') and hasattr(v, 'dtype')}
            # Record actual ce.* API names present in the executed wrapper function.
            self.records.append(dict(function=name, call_id=cid, parent_call_id=parent, inputs=args,
                outputs=tensor_info(arg), local_tensors=arrays,
                api_candidates=[s for s in frame.f_code.co_names if s.startswith('cuest')],
                diagnostic_host_seconds=time.perf_counter()-start,
                timing='unsynchronized inclusive diagnostic; not additive'))

    def start(self):
        ce = sys.modules.get('cuest.bindings')
        if ce is not None:
            for name in dir(ce):
                fn = getattr(ce, name)
                if not name.startswith('cuest') or not callable(fn) or isinstance(fn, type): continue
                self.originals[name] = fn
                def wrapped(*args, _fn=fn, _name=name, **kwargs):
                    # API integers can be device addresses: redact large values.
                    def safe(v):
                        if isinstance(v, int) and abs(v) > 2**32:
                            return dict(kind='opaque_pointer_or_large_integer', shape=None)
                        return tensor_info(v)
                    caller = sys._getframe(1)
                    tensors = {k:tensor_info(v) for k,v in caller.f_locals.items()
                               if hasattr(v,'shape') and hasattr(v,'dtype')}
                    rec = dict(api=_name, wrapper_call_id=self.stack[-1] if self.stack else None,
                               wrapper_live_tensors=tensors,
                               args=[safe(v) for v in args],
                               kwargs={k:safe(v) for k,v in kwargs.items()})
                    self.api_records.append(rec)
                    result = _fn(*args, **kwargs)
                    rec['status'] = str(result)
                    return result
                setattr(ce, name, wrapped)
        self.previous = sys.getprofile()
        sys.setprofile(self.profile)

    def stop(self):
        if sys.getprofile() == self.profile:
            sys.setprofile(self.previous)
        ce = sys.modules.get('cuest.bindings')
        if ce is not None:
            for name, fn in self.originals.items(): setattr(ce, name, fn)
        self.originals.clear()
