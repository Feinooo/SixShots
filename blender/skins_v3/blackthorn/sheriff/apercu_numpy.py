# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : APERÇU SANS BLENDER (la file d'attente est longue). Python seul :
  python.exe -I -B apercu_numpy.py sortie.png [vue ...] [uni | noir | cartes] [couleur=Redwood] [l=1000] [g=0 d=0]
Lit _cache/geo.npz (et les cartes peintes), trace les triangles et les éclaire avec un ciel de studio (métal, rugosité, normales). Sert à juger formes et peinture, jamais à livrer.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_blackthorn as F
V = np.array
VUES = {"profil": ((1, 0.02, 0.05), None, None), "droite": ((-1, 0.02, 0.05), None, None), "hero": ((0.86, -0.42, 0.30), None, None), "jeu": ((0.41, 0.86, 0.31), None, None), "trois": ((0.62, 0.62, 0.46), None, None),
        "dos": ((0.34, 1.0, 0.42), (0, -8, 48), 150), "gros": ((0.62, 0.62, 0.46), (4, 0, 48), 150), "bout": ((0.86, -0.42, 0.30), (0, -190, 58), 130), "dessus": ((0.12, 0.25, 1.0), None, None), "dessous": ((0.75, -0.25, -0.62), (0, -130, 40), 190),
        "crosse": ((0.92, 0.36, 0.14), (0, 42, -40), 190), "barillet": ((0.90, 0.30, 0.30), (0, -18, 46), 110), "lame": ((0.97, 0.12, 0.22), (0, -140, 58), 210), "ads": ((0, 1, 0.0), (0, 0, 70), 70), "garde": ((0.55, -0.35, 0.75), (0, -54, 82), 50), "coin": ((-0.5, 1.0, 0.42), (-10, 30, 34), 40), "coin2": ((0.34, 1.0, 0.42), (-10, 30, 34), 40), "devant": ((0.25, -1, 0.1), (0, -200, 50), 90)}
lin = lambda c: np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
srgb = lambda c: np.where(c > 0.0031308, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - 0.055, c * 12.92)
UNI = {"garde": (62, 64, 66, .45, .48), "lame": (74, 76, 80, .8, .42), "tube": (104, 107, 111, .9, .40), "micarta": (120, 132, 112, 0, .68), "boulon": (92, 95, 98, .85, .40), "laiton": (186, 152, 92, 1, .40), "etui": (184, 150, 88, 1, .40),
       "plomb": (150, 100, 70, 1, .45), "ame": (26, 27, 29, .2, .7), "cache": (50, 52, 54, .3, .6), "barillet": (84, 86, 90, .85, .40), "cannelure": (66, 68, 72, .8, .44), "chien": (90, 92, 96, .85, .40),
       "detente": (120, 123, 127, .9, .40), "hausse": (52, 54, 56, .4, .6), "soie": (140, 143, 146, .9, .40), "acier": (140, 143, 147, .9, .40)}


def lire(f):
    i = oiio.ImageInput.open(f)
    a = i.read_image("float")
    i.close()
    return np.asarray(a, np.float32)


def ecrire(f, a):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    o = oiio.ImageOutput.create(f)
    o.open(f, oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], "uint8"))
    o.write_image(a)
    o.close()


# ------------------------------------------------------------------ CIEL DE STUDIO, flouté pour chaque rugosité
H, L = 32, 64
_c = {}


def ciel():
    if _c:
        return _c
    el, az = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2, (np.arange(L) + 0.5) / L * 2 * math.pi
    A, E = np.meshgrid(az, el)
    D = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    c = (0.16 + 0.34 * np.clip(D[:, 2:] * 0.5 + 0.5, 0, 1) ** 1.3) * V([[0.95, 0.99, 1.06]])
    for d, k, f in (((0.55, 0.35, 0.85), 26, 2.6), ((-0.7, 0.6, 0.5), 18, 1.3), ((0.8, -0.65, 0.25), 30, 1.9), ((0.35, 0.95, 0.10), 40, 1.1), ((-0.5, -0.8, 0.5), 14, 1.0)):
        d = V(d) / np.linalg.norm(d)
        c = c + (f * np.exp(k * (D @ d - 1)))[:, None]
    w = np.cos(E).ravel()
    cos = np.clip(D @ D.T, -1, 1)
    _c["D"] = D
    for r in (0.15, 0.3, 0.4, 0.5, 0.65, 1.0):
        a2 = r ** 4
        h = (1 + cos) / 2
        K = np.where(cos > 0, a2 / (h * (a2 - 1) + 1) ** 2, 0) * np.clip(cos, 0, 1) * w
        _c[r] = (K @ c / K.sum(1, keepdims=True)).reshape(H, L, 3)
    K = np.clip(cos, 0, 1) * w
    _c["dif"] = (K @ c / K.sum(1, keepdims=True)).reshape(H, L, 3)
    return _c


def lit(T, D):
    u = (np.arctan2(D[:, 1], D[:, 0]) / (2 * math.pi) % 1) * L - 0.5
    v = np.clip((np.arcsin(np.clip(D[:, 2], -1, 1)) + math.pi / 2) / math.pi * H - 0.5, 0, H - 1.001)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = (u - i)[:, None], (v - j)[:, None]
    return (T[j, i % L] * (1 - a) + T[j, (i + 1) % L] * a) * (1 - b) + (T[j + 1, i % L] * (1 - a) + T[j + 1, (i + 1) % L] * a) * b


def eclairer(C, M, R, N, W, ao):
    """C linéaire ; W = direction vers l'oeil"""
    T = ciel()
    nv = np.clip(np.sum(N * W, 1), 0.02, 1)
    Rf = 2 * nv[:, None] * N - W
    niv = [0.15, 0.3, 0.4, 0.5, 0.65, 1.0]
    sp = np.zeros_like(C)
    for a, b in zip(niv[:-1], niv[1:]):
        k = (R >= a) & (R < b) if a > 0.15 else R < b
        if k.any():
            t = np.clip((R[k] - a) / (b - a), 0, 1)[:, None]
            sp[k] = lit(T[a], Rf[k]) * (1 - t) + lit(T[b], Rf[k]) * t
    F0 = 0.04 * (1 - M[:, None]) + C * M[:, None]
    r0, r1, r2, r3 = 1 - R, -0.0275 * R + 0.0425, -0.572 * R + 1.04, 0.022 * R - 0.04
    a004 = np.minimum(r0 * r0, 2 ** (-9.28 * nv)) * r0 + r1
    A, B = -1.04 * a004 + r2, 1.04 * a004 + r3
    so = np.clip((nv + ao) ** 2 - 1 + ao, 0, 1)[:, None] if ao is not None else 1
    aa = ao[:, None] if ao is not None else 1
    return C * (1 - M[:, None]) * lit(T["dif"], N) * aa + sp * (F0 * A[:, None] + B[:, None]) * so


# ------------------------------------------------------------------ TRACÉ
def charger(libre=False):
    z = np.load(os.path.join(ICI, "_cache", "libre.npz" if libre else "geo.npz"))
    return {k: z[k] for k in z.files}


def tourner(G, g, d=0):
    """baïonnette à g degrés (règle de la fiche) ; d = barillet tourné"""
    P, N = G["pos"].copy(), G["nor"].copy()
    if g:
        k = G["piece"] == list(G["pieces"]).index("Baionnette")
        c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
        q, m = P[k].copy(), N[k].copy()
        y, z = P[k][..., 1] - F.PIV[0], P[k][..., 2] - F.PIV[1]
        q[..., 1], q[..., 2] = F.PIV[0] + c * y + s * z, F.PIV[1] - s * y + c * z
        m[..., 1], m[..., 2] = c * N[k][..., 1] + s * N[k][..., 2], -s * N[k][..., 1] + c * N[k][..., 2]
        P[k], N[k] = q, m
    return P, N


def tracer(G, P, N, d, larg=1000, haut=None, cible=None, champ=None, ss=2):
    """orthographique ; renvoie (indice de triangle, barycentriques, profondeur) à larg*ss"""
    d = V(d, float) / np.linalg.norm(d)
    r = np.cross((0, 0, 1.0), d)
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    Q = P.reshape(-1, 3)
    X, Y = Q @ r, Q @ u
    if cible is None:
        cx, cy = (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2
        champ = (X.max() - X.min()) * 1.05
        haut = haut or int(larg * (Y.max() - Y.min()) * 1.08 / champ)
    else:
        cx, cy = V(cible) @ r, V(cible) @ u
        haut = haut or int(larg * 0.66)
    w, h = larg * ss, haut * ss
    k = w / champ
    S = np.stack([(X - cx) * k + w / 2, h / 2 - (Y - cy) * k, Q @ d], 1).reshape(-1, 3, 3)
    Z = np.full((h, w), -1e9, np.float32)
    I = np.full((h, w), -1, np.int32)
    B = np.zeros((h, w, 2), np.float32)
    ar = (S[:, 1, 0] - S[:, 0, 0]) * (S[:, 2, 1] - S[:, 0, 1]) - (S[:, 2, 0] - S[:, 0, 0]) * (S[:, 1, 1] - S[:, 0, 1])
    mn, mx = np.floor(S[:, :, :2].min(1)).astype(int), np.ceil(S[:, :, :2].max(1)).astype(int) + 1
    K = np.nonzero((ar < -1e-6) & (mx[:, 0] > 0) & (mx[:, 1] > 0) & (mn[:, 0] < w) & (mn[:, 1] < h))[0]
    x0, y0, x1, y1 = np.maximum(mn[K, 0], 0), np.maximum(mn[K, 1], 0), np.minimum(mx[K, 0], w), np.minimum(mx[K, 1], h)
    nx, n = x1 - x0, (x1 - x0) * (y1 - y0)
    cum = np.cumsum(n)
    deb = 0
    zi, ii, bi = Z.ravel(), I.ravel(), B.reshape(-1, 2)
    while deb < len(K):                                             # par paquets, tout en tableaux
        fin = max(deb + 1, int(np.searchsorted(cum, (cum[deb - 1] if deb else 0) + 3000000)))
        q = np.repeat(np.arange(deb, fin), n[deb:fin])
        o = np.arange(len(q)) - np.repeat(np.cumsum(n[deb:fin]) - n[deb:fin], n[deb:fin])
        px, py = x0[q] + o % nx[q], y0[q] + o // nx[q]
        t = K[q]
        ax, ay = S[t, 0, 0], S[t, 0, 1]
        X_, Y_ = px + 0.5 - ax, py + 0.5 - ay
        b1 = (X_ * (S[t, 2, 1] - ay) - (S[t, 2, 0] - ax) * Y_) / ar[t]
        b2 = ((S[t, 1, 0] - ax) * Y_ - X_ * (S[t, 1, 1] - ay)) / ar[t]
        m = (b1 >= -1e-5) & (b2 >= -1e-5) & (b1 + b2 <= 1.00001)
        t, b1, b2, px, py = t[m], b1[m], b2[m], px[m], py[m]
        z = (S[t, 0, 2] + b1 * (S[t, 1, 2] - S[t, 0, 2]) + b2 * (S[t, 2, 2] - S[t, 0, 2])).astype(np.float32)
        l = py * w + px
        m = z > zi[l]
        t, b1, b2, z, l = t[m], b1[m], b2[m], z[m], l[m]
        e = np.argsort(z, kind="stable")
        zi[l[e]], ii[l[e]], bi[l[e]] = z[e], t[e], np.stack([b1[e], b2[e]], 1)
        deb = fin
    return I, B, Z, d


def rendre(G, vue="profil", mode="uni", cartes=None, larg=1000, g=0, d=0, fond=(0.50, 0.53, 0.57), ss=2, haut=None, direction=None, cible=None, champ=None):
    dv, ci, ch = VUES.get(vue, (direction, cible, champ))
    P, N = tourner(G, g, d)
    I, B, Z, W = tracer(G, P, N, dv, larg, haut, ci, ch, ss)
    k = I >= 0
    im = np.tile(V(fond, np.float32), I.shape + (1,))
    t, b = I[k], B[k]
    b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)[..., None]
    if mode == "noir":
        im[:] = 1
        im[k] = 0.02
    else:
        n = (N[t] * b).sum(1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        ao = None
        if mode == "uni":
            U = V([UNI[z] for z in G["zones"]], np.float32)[G["zone"][t]]
            C, M, R = lin(U[:, :3] / 255), U[:, 3], U[:, 4]
            gr = np.rint(G["loc"][t][:, 0, 0]).astype(int)
            for s, c in (((13, 14), (30, 32, 34)), ((22,), (136, 139, 143)), ((21,), (214, 216, 218)), ((23,), (112, 115, 119)), ((31,), (150, 153, 157))):
                C[np.isin(gr, s)] = lin(V(c) / 255)
        elif mode == "peint":                                       # la peinture, calculée directement au pixel de l'image (sans atlas)
            import peindre_blackthorn as Pe
            pos = (G["pos"][t] * b).sum(1)
            T_ = dict(pos=pos.astype(np.float32), nor=((G["nor"][t] * b).sum(1)).astype(np.float32), loc=(G["loc"][t] * b).sum(1).astype(np.float32))
            T_["nor"] /= np.linalg.norm(T_["nor"], axis=1, keepdims=True) + 1e-9
            T_["loc"][:, 0] = G["loc"][t][:, 0, 0]
            T_["dens"] = np.full(len(t), larg * ss / (ch or np.ptp(P.reshape(-1, 3)[:, 1]) * 1.05), np.float32)
            T_["ao"], T_["ar"] = np.ones(len(t), np.float32), np.zeros(len(t), np.float32)
            C, M, R = np.zeros((len(t), 3), np.float32), np.zeros(len(t), np.float32), np.zeros(len(t), np.float32)
            zo, pi = G["zone"][t], G["piece"][t]
            for q in np.unique(zo * 100 + pi):
                m = (zo * 100 + pi) == q
                c = Pe.ZONES[str(G["zones"][q // 100])]({a_: v_[m] for a_, v_ in T_.items()}, cartes, str(G["pieces"][q % 100]))
                C[m], M[m], R[m] = c.c, c.m, np.clip(c.r, 0.32, 1)
            C = lin(np.clip(C, 0, 1))
        else:
            uv = (G["uv"][t] * b).sum(1)
            r = cartes["Couleur"].shape[0]
            x, y = np.clip(uv[:, 0] * r - 0.5, 0, r - 1.01), np.clip((1 - uv[:, 1]) * r - 0.5, 0, r - 1.01)
            i, j = x.astype(int), y.astype(int)
            fx, fy = (x - i)[:, None], (y - j)[:, None]
            e = lambda A: (A[j, i] * (1 - fx) + A[j, i + 1] * fx) * (1 - fy) + (A[j + 1, i] * (1 - fx) + A[j + 1, i + 1] * fx) * fy
            C, M, R = lin(e(cartes["Couleur"][..., :3])), e(cartes["Metal"][..., :1])[:, 0], e(cartes["Rugosite"][..., :1])[:, 0]
            if "ao" in cartes:
                ao = e(cartes["ao"][..., None])[:, 0]
            if "Normale" in cartes:
                m = e(cartes["Normale"][..., :3]) * 2 - 1
                e1, e2 = P[t][:, 1] - P[t][:, 0], P[t][:, 2] - P[t][:, 0]
                q1, q2 = G["uv"][t][:, 1] - G["uv"][t][:, 0], G["uv"][t][:, 2] - G["uv"][t][:, 0]
                de = q1[:, 0] * q2[:, 1] - q1[:, 1] * q2[:, 0]
                T = (e1 * q2[:, 1:] - e2 * q1[:, 1:]) * np.sign(de)[:, None]
                T -= n * np.sum(T * n, 1, keepdims=True)
                T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
                Bi = np.cross(n, T) * np.sign(de)[:, None]
                n = T * m[:, :1] + Bi * m[:, 1:2] + n * m[:, 2:]
                n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        W_ = np.tile(W, (len(n), 1))
        c = eclairer(C.astype(np.float32), M, R, n, W_, ao)
        # ombre de contact à l'écran : profondeur plus haute autour
        im[k] = srgb(np.clip(c * 1.05, 0, 1))
        if ao is None:
            s = np.zeros_like(Z)
            for r_ in (3, 7, 14):
                for a in range(8):
                    dx, dy = int(round(r_ * ss * math.cos(a * math.pi / 4))), int(round(r_ * ss * math.sin(a * math.pi / 4)))
                    h_ = np.roll(Z, (dy, dx), (0, 1)) - Z
                    s += np.clip(h_ - 0.4, 0, 6) / 6 * (h_ < 40)
            im[k] *= (1 - 0.55 * np.clip(s[k] / 12, 0, 1))[:, None]
    h, w = im.shape[0] // ss * ss, im.shape[1] // ss * ss
    return im[:h, :w].reshape(h // ss, ss, w // ss, ss, 3).mean((1, 3))


def cartes_de(couleur="Base", ao=True):
    r = {}
    for s in ("Couleur", "Metal", "Rugosite", "Normale"):
        f = os.path.join(ICI, "couleurs", "Blackthorn_%s_%s.png" % (couleur, s))
        r[s] = lire(f if couleur != "Base" and os.path.exists(f) else os.path.join(ICI, "Blackthorn_%s.png" % s))
    f = os.path.join(ICI, "_cache", "ombre.npy")
    if ao and os.path.exists(f):
        r["ao"] = np.load(f)[::-1].astype(np.float32) / 255
    return r


def coller(L):
    """colonne d'images de même largeur"""
    w = max(a.shape[1] for a in L)
    return np.concatenate([np.pad(a, ((0, 6), (0, w - a.shape[1]), (0, 0)), constant_values=1) for a in L])


if __name__ == "__main__":
    a = sys.argv[1:]
    op = dict(x.split("=") for x in a if "=" in x)
    a = [x for x in a if "=" not in x]
    mode = next((m for m in ("uni", "noir", "cartes", "peint") if m in a), "uni")
    G = charger("libre" in a or mode == "peint")
    ca = cartes_de(op.get("couleur", "Base")) if mode == "cartes" else None
    if mode == "peint":
        import palettes
        ca = palettes.palette(op.get("couleur", "Base"))
    t = time.time()
    ecrire(a[0], coller([rendre(G, v, mode, ca, int(op.get("l", 1000)), float(op.get("g", 0)), float(op.get("d", 0)), ss=int(op.get("ss", 2))) for v in a[1:] if v in VUES]))
    print("fini, %.0f s" % (time.time() - t))
