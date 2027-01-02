import numpy as np, math
class Vector:
    def __init__(s, v): s.a = np.array([float(x) for x in v])
    def __iter__(s): return iter(s.a)
    def __len__(s): return len(s.a)
    def __getitem__(s, i): return s.a[i]
    x = property(lambda s: s.a[0]); y = property(lambda s: s.a[1]); z = property(lambda s: s.a[2])
    def __add__(s, o): return Vector(s.a + np.array(list(o)))
    def __sub__(s, o): return Vector(s.a - np.array(list(o)))
    def __mul__(s, k): return Vector(s.a * k)
    __rmul__ = __mul__
    def __truediv__(s, k): return Vector(s.a / k)
    def __neg__(s): return Vector(-s.a)
    length = property(lambda s: float(np.linalg.norm(s.a)))
    def normalized(s): return Vector(s.a / max(s.length, 1e-12))
    def dot(s, o): return float(s.a @ np.array(list(o)))
    def cross(s, o): return Vector(np.cross(s.a, np.array(list(o))))
class Matrix:
    def __init__(s, m): s.m = np.array([[float(x) for x in r] for r in m])
    @staticmethod
    def Identity(n): return Matrix(np.eye(n))
    @staticmethod
    def Translation(p): m = np.eye(4); m[:3, 3] = list(p); return Matrix(m)
    @staticmethod
    def Rotation(a, n, axe):
        if isinstance(axe, str): axe = dict(X=(1, 0, 0), Y=(0, 1, 0), Z=(0, 0, 1))[axe]
        x = np.array(list(axe), float); x /= np.linalg.norm(x)
        K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
        m = np.eye(4); m[:3, :3] = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K; return Matrix(m)
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix(s.m @ o.m)
        v = list(o); return Vector((s.m[:3, :3] @ np.array(v)) + s.m[:3, 3])
    def __iter__(s): return iter(s.m)
    def __getitem__(s, i): return s.m[i]
    def to_3x3(s): return s.m[:3, :3]
    translation = property(lambda s: s.m[:3, 3])
    def inverted(s): return Matrix(np.linalg.inv(s.m))
