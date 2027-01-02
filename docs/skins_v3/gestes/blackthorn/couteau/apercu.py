"""BLACKTHORN : aperçu rapide des gestes, SANS Blender (nuage de points serré + tampon de profondeur, numpy seul) : les mêmes formules que le jeu (simuler.py).
  python.exe -I -B apercu.py <dossier de sortie> <scène> [t0 t1 pas] [cols=6] [haut=270] [cadre=x0,y0,x1,y1] [lua=1]   planche d'une scène de simuler.py
Les images finales viennent de simuler.py (Blender) ; celles-ci servent à régler. Maille : mailles.npz (écrit par points_modele.py), dans BLACK_MAILLES ou à côté."""
import sys, os, math; sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np, OpenImageIO as oiio
import simuler as S
MAILLES = os.environ.get("BLACK_MAILLES", os.path.join(ICI, "mailles.npz")); L = S.unit(np.array([-.35, .8, .5]))
def semer(T, pas, rng=np.random.default_rng(1)):
    """points et normales semés sur des triangles (n, 3, 3), un tous les `pas`"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); A = np.linalg.norm(n, axis=1) / 2; ok = A > 1e-9; a, b, c, n, A = a[ok], b[ok], c[ok], n[ok] / (2 * A[ok])[:, None], A[ok]
    k = np.maximum(1, np.ceil(A / pas ** 2)).astype(int); i = np.repeat(np.arange(len(A)), k); u, v = rng.random(len(i)), rng.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None], n[i]
def boite(L_):
    a, b, w, h = -0.5, 7.0, .48, .465; V = np.array([[x, y, z] for z in (a, b) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]); Q = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return V[np.array([t for q in Q for t in ((q[0], q[2], q[1]), (q[0], q[3], q[2]))])]
class Vue:
    def __init__(self, pas=.014):
        D = np.load(MAILLES); self.P = {n: semer(D[n], pas) for n in D.files}; self.bras = semer(boite(12), .03)
    def image(self, im, h=270, aspect=16 / 9, cadre=(0, 0, 1, 1), fond=(.60, .72, .82), reticule=True):
        """im : ce que rend simuler.Vue.image (ou un dict avec W, ex, brasD)"""
        w = int(h * aspect); X, N, C = [], [], []
        for n, (p, q) in self.P.items():
            M = S.place(im, n); X.append(p @ M[:3, :3].T + M[:3, 3]); N.append(q @ M[:3, :3].T); C.append(np.tile(S.couleur(n), (len(p), 1)))
        for M, (p, q) in ((im["brasD"], self.bras),): X.append(p @ M[:3, :3].T + M[:3, 3]); N.append(q @ M[:3, :3].T); C.append(np.where(p[:, 2:3] < .55, np.array([[.72, .25, .22]]), np.array([[.84, .66, .50]])))   # (le bout du bras en rouge : le poing)
        X, N, C = np.concatenate(X), np.concatenate(N), np.concatenate(C); z = -X[:, 2]; ok = (z > .4) & ((N * X).sum(1) < 0); X, N, C, z = X[ok], N[ok], C[ok], z[ok]; f = h / 2 / math.tan(math.radians(40))
        x, y = (w / 2 + f * X[:, 0] / z).astype(int), (h / 2 - f * X[:, 1] / z).astype(int); A = np.empty((h, w, 3)); A[:] = np.array(fond) * np.linspace(.85, 1.1, h)[:, None, None]; Z = np.full(h * w, 1e9)
        I, Zs, Cs = [], [], []; lum = .45 + .55 * np.clip(N @ L, 0, 1) + .12 * np.clip(-(N * X).sum(1) / np.linalg.norm(X, axis=1), 0, 1); C = np.clip(C * lum[:, None], 0, 1)
        r = 1 if h <= 400 else 2
        for dx in range(r + 1):
            for dy in range(r + 1): a, b = x + dx, y + dy; k = (a >= 0) & (a < w) & (b >= 0) & (b < h); I.append((b * w + a)[k]); Zs.append(z[k] + .004 * (dx + dy)); Cs.append(C[k])
        I, Zs, Cs = np.concatenate(I), np.concatenate(Zs), np.concatenate(Cs); o = np.argsort(-Zs, kind="stable"); A.reshape(-1, 3)[I[o]] = Cs[o]
        if reticule: c, d = h // 2, w // 2; A[c, d - 4:d + 5] = A[c - 4:c + 5, d] = (.95, .1, .1)
        x0, y0, x1, y1 = cadre; return A[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", ".": "p", " ": ""}
def ecrire(A, x, y, s, coul=(1, 0, 0), k=1):
    R = {"a": (0, 0, 6, 1), "b": (5, 0, 1, 6), "c": (5, 5, 1, 6), "d": (0, 10, 6, 1), "e": (0, 5, 1, 6), "f": (0, 0, 1, 6), "g": (0, 5, 6, 1), "p": (2, 9, 2, 2)}
    for c in s:
        for q in SEG.get(c, ""): a, b, l, m = R[q]; A[y + b * k:y + (b + m) * k + k - 1, x + a * k:x + (a + l) * k + k - 1] = coul
        x += (5 if c == "." else 9) * k
def planche(ims, col, chemin):
    h, w = ims[0].shape[:2]; n = math.ceil(len(ims) / col); A = np.zeros((n * (h + 3), col * (w + 3), 3))
    for i, q in enumerate(ims): y, x = divmod(i, col); A[y * (h + 3):y * (h + 3) + h, x * (w + 3):x * (w + 3) + w] = q
    A = np.ascontiguousarray((np.clip(A, 0, 1) * 255).astype(np.uint8)); o = oiio.ImageBuf(oiio.ImageSpec(A.shape[1], A.shape[0], 3, oiio.UINT8)); o.set_pixels(oiio.ROI(), A); o.write(chemin); return A.shape
def lire(c): return oiio.ImageBuf(c).get_pixels(oiio.FLOAT)[:, :, :3]
def reduire(A, k): h, w = A.shape[0] // k * k, A.shape[1] // k * k; return A[:h, :w].reshape(h // k, k, w // k, k, 3).mean((1, 3))
if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); A = [a for a in sys.argv[1:] if "=" not in a]; mod = S.Module(); duree, _, ev = S.scenes(mod)[A[1]]; t0, t1, pas = (float(x) for x in (A[2:5] if len(A) > 4 else (0, duree, .05)))
    v = Vue(); ims = S.jouer(mod, ev, duree)[0]; cad = [float(x) for x in opt.get("cadre", "0,0,1,1").split(",")]; h = int(opt.get("haut", 270)); out = []
    for t in np.arange(t0, t1 + 1e-6, pas): im = ims[min(len(ims) - 1, int(round(t * 60)))]; a = v.image(im, h, cadre=cad); ecrire(a, 4, 4, "%.2f" % im["t"]); out.append(a)
    print(planche(out, int(opt.get("cols", 6)), os.path.join(A[0], A[1] + ".png")))
