class _N:
    def __getattr__(s, k): return _N()
    def __call__(s, *a, **k): return _N()
data = context = ops = app = types = _N()
