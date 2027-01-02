import numpy as np
class _V:
    def __init__(s, co, i): s.co, s.index = co, i
class _F:
    def __init__(s, v): s.verts = list(v)
class _L(list):
    def index_update(s): pass
class _BM:
    def __init__(s):
        s.verts, s.faces = _L(), _L(); s.vu = set()
        def nv(co):
            v = _V(tuple(co), len(s.verts)); list.append(s.verts, v); return v
        def nf(vs):
            k = frozenset(v.index for v in vs)
            if k in s.vu: raise ValueError("double")
            s.vu.add(k); f = _F(vs); list.append(s.faces, f); return f
        s.verts.new, s.faces.new = nv, nf
    def free(s): pass
def new(): return _BM()
class ops:
    @staticmethod
    def recalc_face_normals(bm, faces):
        F = list(faces); E = {}
        for i, f in enumerate(F):
            v = [x.index for x in f.verts]
            for a, b in zip(v, v[1:] + v[:1]): E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
        vu, flip = [False] * len(F), [False] * len(F)
        for s in range(len(F)):
            if vu[s]: continue
            vu[s] = True; pile, comp = [s], [s]
            while pile:
                i = pile.pop(); v = [x.index for x in F[i].verts]
                for a, b in zip(v, v[1:] + v[:1]):
                    for j, d in E[(min(a, b), max(a, b))]:
                        if not vu[j]:
                            vu[j] = True; flip[j] = flip[i] ^ (d == (a < b)); pile.append(j); comp.append(j)
            vol = 0
            for i in comp:
                p = [np.array(x.co) for x in F[i].verts]
                if flip[i]: p = p[::-1]
                vol += p[0] @ np.cross(p[1], p[2])
            if vol < 0:
                for i in comp: flip[i] = not flip[i]
        for i, f in enumerate(F):
            if flip[i]: f.verts.reverse()
