# -*- coding: utf-8 -*-
"""
SWITCHBACK : APERÇU SANS BLENDER (numpy), pour juger la peinture et les formes sans attendre son tour. Lit _cache/mailles.npz et _cache/scene.npz.
  python.exe -I -B apercu.py <sortie.png> vue[:ciel[:peau]] ...     vues : jeu, gros, profil, verso, talon, lame, hero, ferme, ouvre, icone ; ciels : soleil, ombre, gridlock, studio
Lumière : ciel calculé (le même que les rendus), flouté selon la rugosité, plus un soleil GGX. Assez juste pour décider ; les rendus finals sont faits par Blender.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import lire, ecrire, prendre
import formes_switchback as F
GROUPE = {"Corps_MancheB": "Roulis", "Corps_VisB": "Roulis", "Teinte_Lame": "Lame", "Corps_Goujon": "Lame", "Corps_MancheA": "MancheA", "Corps_VisA": "MancheA"}


def lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


# ------------------------------------------------------------------ ciel (même recette que rendre_switchback.py)
H, W = 48, 96


def ciel(nom):
    el, az = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2, (np.arange(W) + 0.5) / W * 2 * math.pi
    A, E = np.meshgrid(az, el)
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], 2)
    rng = np.random.default_rng(4)
    m = lambda a, b, t: a + (b - a) * t[..., None]
    s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    L = lambda *c: lin(np.array(c) / 255)
    n = np.zeros((H, W))
    for o in range(4):
        for _ in range(7):
            n += 0.55 ** o * np.sin(d @ (rng.normal(size=3) * (2.2 * 1.9 ** o)) + rng.random() * 6.28)
    n = n / np.abs(n).max()
    z = d[..., 2]
    if nom == "soleil":
        c = m(L(214, 230, 246), L(110, 164, 230), s(z, 0.0, 0.8))
        c = m(c, L(252, 252, 252) * 1.15, s(n, -0.35, 0.30) * s(z, 0.05, 0.3) * 0.9)
        bat = 0.10 + 0.10 * np.sin(A * 3 + 1) + 0.05 * np.sign(np.sin(A * 11))
        c = m(c, L(188, 160, 128), (z < bat) * 1.0)
        c = m(c, m(L(206, 184, 150), L(120, 108, 92), s(-z, 0.0, 0.8)), s(-z, -0.02, 0.02)) * 0.80
    elif nom == "gridlock":
        c = m(L(150, 226, 240), L(20, 214, 226), s(z, 0.0, 0.8))
        c = m(c, L(246, 250, 250) * 1.25, s(n, -0.45, 0.15) * s(z, 0.02, 0.25))
        c = m(c, L(206, 222, 246) * 1.15, s(-z, -0.02, 0.02)) * 1.15
    elif nom == "ombre":
        c = m(L(86, 92, 104), L(58, 62, 72), s(z, 0.0, 0.8))
        c = m(c, L(74, 70, 66), s(-z, -0.02, 0.05))
        c = m(c, L(214, 226, 240) * 1.3, s(np.cos(A - 3.9), 0.86, 0.93) * s(z, 0.0, 0.04) * (1 - s(z, 0.42, 0.50)))
        c = m(c, L(150, 168, 196), s(n, 0.2, 0.6) * s(z, 0.45, 0.6) * 0.6) * 2.1
    else:
        c = m(L(70, 74, 84), L(120, 126, 138), s(z, -0.4, 0.9))
        for a, e, la, le, f in ((0.35, 0.75, 0.55, 0.30, 3.4), (2.9, 0.55, 0.35, 0.40, 2.2), (5.0, 0.35, 0.18, 0.7, 2.6), (1.6, 0.15, 0.8, 0.10, 1.5)):
            da = np.abs((A - a + math.pi) % (2 * math.pi) - math.pi)
            c = c + f * (s(la - da, -0.06, 0.06) * s(le - np.abs(E - e), -0.06, 0.06))[..., None]
        c = c * 1.1
    rot = {"soleil": 0.6, "gridlock": 0.6}.get(nom, 0.0)
    c = np.roll(c, int(round(rot / (2 * math.pi) * W)), 1)
    return c.astype(np.float32), d.astype(np.float32), np.cos(E).astype(np.float32)


_C = {}


def flous(nom):
    """ciel vu par une surface mate, et par trois rugosités"""
    if nom not in _C:
        c, d, w = ciel(nom)
        D, c2, w2 = d.reshape(-1, 3), c.reshape(-1, 3), w.reshape(-1, 1)
        g = D @ D.T
        r = []
        for k in (None, 0.33, 0.42, 0.55):
            q = np.clip(g, 0, None) if k is None else np.exp((g - 1) * 2 / (1.3 * k ** 2) ** 2 * 0.5)
            q = q * w2.T
            r.append(((q @ c2) / q.sum(1, keepdims=True)).reshape(H, W, 3))
        _C[nom] = r
    return _C[nom]


def lire_ciel(c, v):
    az = np.arctan2(v[:, 1], v[:, 0]) % (2 * math.pi)
    el = np.arcsin(np.clip(v[:, 2], -1, 1))
    x, y = az / (2 * math.pi) * W, (el + math.pi / 2) / math.pi * H
    c = np.concatenate([c[:, -1:], c, c[:, :1]], 1)
    return prendre(c, x + 1, y)


# ------------------------------------------------------------------ rasterisation
def rendre(T, N, UV, qui, w, h, proj):
    """T (n, 3, 3) monde -> tampon : indice du triangle, barycentriques"""
    S = proj(T.reshape(-1, 3)).reshape(-1, 3, 3)
    Zb, I, Ba = np.full((h, w), 1e9, np.float32), np.full((h, w), -1, np.int32), np.zeros((h, w, 3), np.float32)
    for i, (a, b, c) in enumerate(S):
        x0, x1 = max(int(min(a[0], b[0], c[0]) - 0.5), 0), min(int(max(a[0], b[0], c[0]) + 1.5), w)
        y0, y1 = max(int(min(a[1], b[1], c[1]) - 0.5), 0), min(int(max(a[1], b[1], c[1]) + 1.5), h)
        if x1 <= x0 or y1 <= y0:
            continue
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        X, Y = np.arange(x0, x1) + 0.5, (np.arange(y0, y1) + 0.5)[:, None]
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
        u = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
        t = 1 - u - v
        k = (u >= 0) & (v >= 0) & (t >= 0)
        if not k.any():
            continue
        z = t * a[2] + v * b[2] + u * c[2]
        s = (slice(y0, y1), slice(x0, x1))
        k &= z < Zb[s]
        Zb[s][k] = z[k]
        I[s][k] = i
        Ba[s][k] = np.stack([t[k], v[k], u[k]], -1)
    return I, Ba


def couper(T, y0=0.25):
    """retire ce qui passe derrière la caméra (le bras va jusqu'au joueur)"""
    R = []
    for t in T:
        P = []
        for a, b in zip(t, np.roll(t, -1, 0)):
            if a[1] >= y0:
                P.append(a)
            if (a[1] >= y0) != (b[1] >= y0):
                P.append(a + (b - a) * (y0 - a[1]) / (b[1] - a[1]))
        R += [(P[0], P[j], P[j + 1]) for j in range(1, len(P) - 1)]
    return np.array(R)


def cartes(peau):
    b = os.path.join(ICI, "Switchback_%s.png")
    k = os.path.join(ICI, "couleurs", "K_Switchback_" + peau + "_%s.png")
    r = []
    for n in ("Couleur", "Metal", "Rugosite", "Normale"):
        f = k % n if peau and os.path.exists(k % n) else b % n
        r.append(lire(f)[..., :3])
    return r


def mip(im, k):
    for _ in range(k):
        im = 0.25 * (im[::2, ::2] + im[1::2, ::2] + im[::2, 1::2] + im[1::2, 1::2])
    return im


def rot(axe, deg, c):
    a, x = math.radians(deg), np.asarray(axe, float)
    K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, np.asarray(c) - R @ np.asarray(c, float)
    return M


def tr(*v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


YX = (F.PA[0] + F.PB[0]) / 2


def matrices(L=0, A=0, Av=0, Ro=0, Dos=0, Pa=0):
    R = tr(-Dos, 0, 0) @ rot((-1, 0, 0), Pa, (0, 0, 0)) @ tr(0, -Av, 0) @ rot((0, 1, 0), Ro, (0, YX, 0))
    la = R @ rot((-1, 0, 0), L, (0, *F.PB_F))
    return {"Roulis": R, "Lame": la, "MancheA": la @ rot((-1, 0, 0), A, (0, *F.PA_F))}


SOLEIL = np.array([0.0, 0.0, 1.0])
_a, _b, _c = math.radians(50), math.radians(-20), math.radians(35)
_R = np.array([[math.cos(_c), -math.sin(_c), 0], [math.sin(_c), math.cos(_c), 0], [0, 0, 1]]) @ np.array([[math.cos(_b), 0, math.sin(_b)], [0, 1, 0], [-math.sin(_b), 0, math.cos(_b)]]) \
    @ np.array([[1, 0, 0], [0, math.cos(_a), -math.sin(_a)], [0, math.sin(_a), math.cos(_a)]])
SOLEIL = _R @ SOLEIL


def image(vue, nom="soleil", peau="", ss=2):
    D = np.load(os.path.join(ICI, "_cache", "mailles.npz"))
    jeu = vue in ("jeu", "gros", "ouvre", "jferme", "classic")
    pose = {"ouvre": dict(L=90, A=90, Av=0.35, Dos=0.5), "jferme": dict(L=180, A=180, Av=0.30, Dos=0.5), "ferme": dict(L=180, A=180), "mi": dict(L=90, A=90)}.get(vue, {})
    G = matrices(**pose)
    Sc = np.load(os.path.join(ICI, "_cache", "scene.npz")) if jeu else None
    Fm = Sc["F"] if jeu else np.eye(4)
    T, N, UV, qui = [], [], [], []
    for n, g in GROUPE.items():
        M = Fm @ G[g]
        p, q = D[n + "_pos"], D[n + "_nor"]
        T.append(p @ M[:3, :3].T + M[:3, 3]); N.append(q @ M[:3, :3].T); UV.append(D[n + "_uv"]); qui.append(np.zeros(len(p), int))
    if jeu:
        p = couper(Sc["bras"])
        nn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
        T.append(p); N.append(np.repeat(nn[:, None], 3, 1)); UV.append(np.zeros((len(p), 3, 2))); qui.append(np.ones(len(p), int))
    T, N, UV, qui = map(np.concatenate, (T, N, UV, qui))
    if jeu:
        g, h_, d, b = {"jeu": (740, 590, 1260, 890), "gros": (790, 640, 1250, 880)}.get(vue, (560, 420, 1420, 1080))
        e = (2 if vue == "gros" else 1) * ss
        f = 540 / math.tan(math.radians(40))
        w, h = (d - g) * e, (b - h_) * e
        # caméra de Blender : regarde +y, z en haut
        proj = lambda P: np.stack([(960 + f * P[:, 0] / P[:, 1] - g) * e, (540 - f * P[:, 2] / P[:, 1] - h_) * e, -1 / P[:, 1]], 1)
        oeil = np.zeros(3)
        if vue == "gros":
            pass
    else:
        d, c, larg, roul, (w, h) = {"profil": ((-1, 0, 0), (0, -0.935, 0.0), 2.95, 0, (1500, 400)), "verso": ((1, 0, 0), (0, -0.935, 0.0), 2.95, 0, (1500, 400)),
                                    "ferme": ((-1, 0, 0), (0, -0.32, 0.0), 2.95, 0, (1500, 400)), "mi": ((-1, 0, 0), (0, -0.98, 0.5), 3.35, 0, (1500, 800)),
                                    "talon": ((-1.0, -0.30, -0.40), (0, -0.93, 0.0), 0.95, -8, (1200, 675)), "lame": ((-1.0, 0.25, -0.45), (0, -1.75, -0.05), 1.15, -6, (1200, 675)),
                                    "bout": ((-1.0, 0.45, -0.35), (0, 0.12, 0.02), 1.0, -6, (1200, 675)), "dos": ((-0.55, -0.25, 0.85), (0, -0.55, 0.0), 2.3, 184, (1400, 600)),
                                    "hero": ((-1.0, -0.45, -0.50), (0, -0.95, 0.0), 3.0, -14, (1400, 760)), "icone": ((-1.0, -0.42, -0.42), (0, -0.95, 0), 2.6, -32, (1000, 1000))}[vue]
        d, c = np.array(d, float) / np.linalg.norm(d), np.array(c, float)
        X = np.cross((0, 0, -1), d)
        X /= np.linalg.norm(X)
        Yc = np.cross(d, X)
        a = math.radians(roul)
        X, Yc = X * math.cos(a) + Yc * math.sin(a), Yc * math.cos(a) - X * math.sin(a)
        oeil = c + d * 9
        w, h = w * ss, h * ss
        k = w / larg
        proj = lambda P: np.stack([w / 2 + ((P - c) @ X) * k * 9 / (9 - (P - c) @ d), h / 2 - ((P - c) @ Yc) * k * 9 / (9 - (P - c) @ d), -((P - c) @ d)], 1)
    I, Ba = rendre(T, N, UV, qui, w, h, proj)
    m = I >= 0
    i, ba = I[m], Ba[m][..., None]
    n = (N[i] * ba).sum(1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    p = (T[i] * ba).sum(1)
    uv = (UV[i] * ba).sum(1)
    br = qui[i] == 1
    C, Me, Ru, No = cartes(peau)
    # densité : combien de texels par pixel -> niveau de mip
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    px = (156 * (w / 520 / ss if vue == "jeu" else 1) * ss * (2 if vue == "gros" else 1)) if jeu else k
    niv = max(0, min(4, int(round(math.log2(max(1400 / px, 1))))))
    g = lambda im, c=slice(None): prendre(mip(im, niv), uv[:, 0] * 2048 / 2 ** niv, (1 - uv[:, 1]) * 2048 / 2 ** niv)[:, c]
    co, me, ru, no = lin(g(C)), g(Me, slice(0, 1)), g(Ru, slice(0, 1)), g(No) * 2 - 1
    # base tangente par triangle
    d1, d2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    det = np.where(np.abs(det) < 1e-12, 1e9, det)
    tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]
    bt = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]
    nz = lambda v: v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
    t_, b_ = nz(tg[i]), nz(bt[i])
    n2 = nz(t_ * no[:, :1] + b_ * no[:, 1:2] + n * np.maximum(no[:, 2:], 0.05))
    n2[br] = n[br]
    co[br], me[br], ru[br] = lin(np.array((204, 142, 105)) / 255), 0, 0.8
    v = nz(oeil - p)
    n2 = np.where(((n2 * v).sum(1) < 0)[:, None], nz(n2 + v * 0.3), n2)
    nv = np.clip((n2 * v).sum(1, keepdims=True), 1e-3, 1)
    r = 2 * nv * n2 - v
    fl = flous(nom)
    diff = lire_ciel(fl[0], n2)
    s0, s1, s2 = (lire_ciel(q, r) for q in fl[1:])
    spec = np.where(ru < 0.42, s0 + (s1 - s0) * np.clip((ru - 0.33) / 0.09, 0, 1), s1 + (s2 - s1) * np.clip((ru - 0.42) / 0.13, 0, 1))
    f0 = 0.04 * (1 - me) + co * me
    ef = f0 + (np.maximum(1 - ru, f0) - f0) * (1 - nv) ** 5
    out = co * (1 - me) * diff + spec * ef * (1 - 0.25 * ru)
    if nom in ("soleil", "gridlock", "studio"):
        I_ = {"soleil": 2.6, "gridlock": 4.2, "studio": 0.6}[nom]
        l = SOLEIL if jeu else nz(np.array([[-0.75, -0.35, -0.9]]))[0]
        nl = np.clip(n2 @ l, 0, 1)[:, None]
        hh = nz(v + l)
        nh, vh = np.clip((n2 * hh).sum(1, keepdims=True), 0, 1), np.clip((v * hh).sum(1, keepdims=True), 0, 1)
        a2 = ru ** 4
        Dg = a2 / (math.pi * (nh ** 2 * (a2 - 1) + 1) ** 2)
        kk = (ru + 1) ** 2 / 8
        Gg = 1 / ((nv * (1 - kk) + kk) * (nl * (1 - kk) + kk) * 4)
        fr = f0 + (1 - f0) * (1 - vh) ** 5
        out += (co * (1 - me) / math.pi + Dg * Gg * fr) * nl * I_ * np.array((1, .96, .89))
    A = np.zeros((h, w, 3), np.float32)
    fond = {"soleil": (0.76, 0.69, 0.56), "ombre": (0.25, 0.27, 0.31), "gridlock": (0.80, 0.88, 0.98), "studio": (0.27, 0.29, 0.34)}[nom]
    A[:] = fond
    A[m] = srgb(out)
    if jeu:                                          # contour noir du jeu
        kn, tt = np.zeros((h, w), bool), m.copy()
        kn[m] = ~br
        def gonfle(q, r_):
            o = q.copy()
            z = int(math.ceil(r_))
            for a in range(-z, z + 1):
                for b in range(-z, z + 1):
                    if a * a + b * b <= r_ * r_:
                        o |= np.roll(q, (a, b), (0, 1))
            return o
        ee = e if vue != "gros" else e
        tr_ = gonfle(tt, 1.6 * ee) & ~tt | (gonfle(kn, 0.9 * ee) & gonfle(tt & ~kn, 0.9 * ee))
        A[tr_] = 0
    A = mip(A, int(math.log2(ss)))
    return A


if __name__ == "__main__":
    t0 = time.time()
    L = []
    for a in sys.argv[2:]:
        q = a.split(":") + ["", ""]
        L.append(image(q[0], q[1] or "soleil", q[2]))
    # empilées : même largeur
    W_ = max(a.shape[1] for a in L)
    rang, lignes, x = [], [], 0
    for a in L:
        if x + a.shape[1] > max(W_, 1100) and rang:
            lignes.append(rang); rang, x = [], 0
        rang.append(a); x += a.shape[1]
    lignes.append(rang)
    WW = max(sum(a.shape[1] for a in r) for r in lignes)
    R = []
    for r in lignes:
        hh = max(a.shape[0] for a in r)
        b = np.zeros((hh, WW, 3), np.float32)
        x = 0
        for a in r:
            b[:a.shape[0], x:x + a.shape[1]] = a; x += a.shape[1]
        R.append(b)
    ecrire(np.concatenate(R), sys.argv[1])
    print("%.1f s" % (time.time() - t0))
