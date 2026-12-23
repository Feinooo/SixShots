# -*- coding: utf-8 -*-
"""
Gravures du Sheriff « CURSED TREASURE » (exécuté par build_pirate.py dans SON espace de noms) : dessinées ici, au trait, en numpy.
Une TOILE = trois calques en mm : or_ (incrustation d'or 0..1), h (relief, en mm : + = en saillie, - = creusé), noir (creux noircis 0..1).
Aucune image extérieure, aucun texte, aucun symbole existant : tout est calculé (rose des vents, crâne stylisé, vagues, carte, torsades).
"""
import numpy as np


def _doux(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def crom(pts, n=8, ferme=False):
    """courbe douce (Catmull-Rom) passant par des points 2D (+ valeurs éventuelles)."""
    P = np.asarray(pts, dtype=np.float64)
    N = len(P)
    out = []
    for i in range(N if ferme else N - 1):
        p0, p1 = (P[(i - 1) % N] if ferme else P[max(i - 1, 0)]), P[i]
        p2, p3 = P[(i + 1) % N], (P[(i + 2) % N] if ferme else P[min(i + 2, N - 1)])
        t = (np.arange(n) / n)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not ferme:
        out.append(P[-1:])
    return np.concatenate(out)


class Toile:
    def __init__(self, u0, u1, v0, v1, res):
        self.u0, self.u1, self.v0, self.v1, self.res = u0, u1, v0, v1, res
        self.nu, self.nv = int(round((u1 - u0) * res)), int(round((v1 - v0) * res))
        self.or_ = np.zeros((self.nv, self.nu), np.float32)
        self.h = np.zeros_like(self.or_)
        self.noir = np.zeros_like(self.or_)
        self.U = (u0 + (np.arange(self.nu, dtype=np.float32) + 0.5) / res)[None, :]
        self.V = (v0 + (np.arange(self.nv, dtype=np.float32) + 0.5) / res)[:, None]

    def loin(self):
        return np.full((self.nv, self.nu), 9.0, np.float32)

    def _fen(self, a, b, c, d):
        i0 = max(0, int((a - self.u0) * self.res))
        i1 = min(self.nu, int((b - self.u0) * self.res) + 2)
        j0 = max(0, int((c - self.v0) * self.res))
        j1 = min(self.nv, int((d - self.v0) * self.res) + 2)
        return (slice(j0, j1), slice(i0, i1)) if i1 > i0 and j1 > j0 else None

    def sd_traits(self, traits, D=None):
        """distance signée aux traits [(points, largeurs)] (négative dedans)."""
        D = self.loin() if D is None else D
        for pts, larg in traits:
            P = np.asarray(pts, dtype=np.float64)[:, :2]
            w = np.broadcast_to(np.asarray(larg, dtype=np.float64), (len(P),)) / 2
            for a, b, ra, rb in zip(P, P[1:], w, w[1:]):
                m = max(ra, rb) + 0.8
                f = self._fen(min(a[0], b[0]) - m, max(a[0], b[0]) + m, min(a[1], b[1]) - m, max(a[1], b[1]) + m)
                if f is None:
                    continue
                e = b - a
                U, V = self.U[:, f[1]] - a[0], self.V[f[0], :] - a[1]
                t = np.clip((U * e[0] + V * e[1]) / max(1e-9, e @ e), 0, 1)
                D[f] = np.minimum(D[f], np.sqrt((U - e[0] * t) ** 2 + (V - e[1] * t) ** 2) - (ra + (rb - ra) * t))
        return D

    def sd_poly(self, pts, D=None):
        """distance signée à un polygone fermé (négative dedans)."""
        D = self.loin() if D is None else D
        P = np.asarray(pts, dtype=np.float64)[:, :2]
        m = 1.2
        f = self._fen(P[:, 0].min() - m, P[:, 0].max() + m, P[:, 1].min() - m, P[:, 1].max() + m)
        if f is None:
            return D
        U, V = np.broadcast_arrays(self.U[:, f[1]], self.V[f[0], :])
        d, s = np.full(U.shape, 1e9), np.ones(U.shape)
        for i in range(len(P)):
            a, b = P[i], P[i - 1]
            e = b - a
            wu, wv = U - a[0], V - a[1]
            t = np.clip((wu * e[0] + wv * e[1]) / max(1e-12, e @ e), 0, 1)
            d = np.minimum(d, (wu - e[0] * t) ** 2 + (wv - e[1] * t) ** 2)
            c1, c2, c3 = V >= a[1], V < b[1], e[0] * wv > e[1] * wu
            s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        D[f] = np.minimum(D[f], (s * np.sqrt(d)).astype(np.float32))
        return D

    def poser(self, D, or_=None, relief=0.0, bord=0.18, noir=0.0, halo=0.0):
        """applique une forme : or, relief arrondi sur « bord » mm, noir dedans, halo = filet d'ombre juste autour."""
        aa = 0.6 / self.res
        dedans = 1.0 - _doux(D, -aa, aa)
        if or_ is not None:
            self.or_ = self.or_ * (1 - dedans) + or_ * dedans
        if relief:
            self.h += relief * (1.0 - _doux(D, -bord, 0.02))
        if noir:
            self.noir = np.maximum(self.noir * (1 - dedans * (or_ is not None and or_ > 0)), noir * dedans)
        elif or_:
            self.noir = self.noir * (1 - dedans)
        if halo:
            self.noir = np.maximum(self.noir, halo * (1.0 - _doux(D, 0.0, 0.32)) * (D > 0))
        return self

    def image(self, nom, H=1.0):
        """image Blender (données brutes) : R = or, G = relief / (2 H) + 0,5, B = noir."""
        im = bpy.data.images.get(nom)
        if im is not None:
            bpy.data.images.remove(im)
        im = bpy.data.images.new(nom, self.nu, self.nv, alpha=False, float_buffer=True)
        im.colorspace_settings.name = "Non-Color"
        a = np.ones((self.nv, self.nu, 4), np.float32)
        a[..., 0], a[..., 1], a[..., 2] = np.clip(self.or_, 0, 1), np.clip(self.h / (2 * H) + 0.5, 0, 1), np.clip(self.noir, 0, 1)
        im.pixels.foreach_set(a.ravel())
        im.update()
        im.pack()
        self.nom, self.H = nom, H
        return im


# ------------------------------------------------------------------ MOTIFS : listes de traits (points, largeurs)
VAGUE = [(0.0, 0.0), (0.20, 0.07), (0.38, 0.30), (0.50, 0.62), (0.66, 0.88), (0.86, 0.90), (0.99, 0.70), (0.95, 0.47), (0.80, 0.40), (0.69, 0.52), (0.74, 0.67), (0.84, 0.64)]
VAGUE_L = [0.35, 0.60, 0.90, 1.05, 1.0, 0.90, 0.80, 0.70, 0.62, 0.55, 0.50, 0.55]
ECUME = [(0.40, 0.02), (0.52, 0.16), (0.60, 0.33)]


def vague(u0, v0, P, H, larg, sens=1.0, haut=1.0, ecume=True):
    """une vague gravée qui déferle : dos en S, crête enroulée, un trait d'écume dessous."""
    f = lambda L, W: (crom([(u0 + sens * a * P, v0 + haut * b * H, w * larg) for (a, b), w in zip(L, W)], 6))
    out = []
    for L, W in ((VAGUE, VAGUE_L),) + (((ECUME, (0.35, 0.6, 0.3)),) if ecume else ()):
        c = f(L, W)
        out.append((c[:, :2], c[:, 2]))
    return out


def spirale(c, r0, r1, a0, tours, larg0, larg1, n=26):
    t = np.linspace(0, 1, n)
    r, a = r0 + (r1 - r0) * t ** 0.85, a0 + 2 * np.pi * tours * t
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1), larg0 + (larg1 - larg0) * t


def rinceau(base, larg, crosses, bout=0.35):
    """fil incrusté : une tige qui serpente (base) et des crosses enroulées de part et d'autre.
    crosses = [(position 0..1 sur la tige, côté ±1, longueur de l'élan, rayon de l'enroulement)]"""
    B_ = crom(base, 14)[:, :2]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(B_, axis=0), axis=1))])
    s /= s[-1]
    out = [(B_, larg * (1.0 - (1.0 - bout) * s ** 1.5))]
    points = []
    for p, cote, elan, r in crosses:
        i = int(np.clip(np.searchsorted(s, p), 1, len(B_) - 2))
        T = B_[i + 1] - B_[i - 1]
        T = T / np.linalg.norm(T)
        N = np.array([-T[1], T[0]]) * cote
        o = B_[i]
        c = o + T * elan + N * r * 1.55                      # centre de l'enroulement
        a0 = np.arctan2(-N[1], -N[0])
        t = np.linspace(0, 1, 26)
        rr = r * (1.0 - 0.80 * t ** 0.9)
        a = a0 + cote * 2 * np.pi * 1.25 * t
        sp = np.stack([c[0] + rr * np.cos(a), c[1] + rr * np.sin(a)], 1)
        tige = crom([o, o + T * elan * 0.55 + N * r * 0.12, sp[0], sp[2]], 6)[:-6]
        pts = np.concatenate([tige, sp])
        out.append((pts, np.linspace(larg * 0.95, larg * 0.55, len(pts))))
        points.append((c, larg * 0.75))
    return out, points


def rose_vents(T, c, R, larg=0.0, or_demi=True, relief=0.10, a0=0.0, R2=0.60, creux=0.0):
    """rose des vents à 8 branches facettées : une demi-branche d'or, l'autre noircie, comme sur les cartes anciennes."""
    c = np.asarray(c, float)
    pol = lambda r, a: c + r * np.array([np.sin(np.radians(a + a0)), np.cos(np.radians(a + a0))])
    for tour in (1, 0):
        for k in range(4):
            a = 90 * k + 45 * tour
            r, rb = (R * R2, R * 0.20) if tour else (R, R * 0.235)
            for cote in (1, -1):
                D = T.sd_poly([c, pol(r, a), pol(rb, a + 45 * cote)])
                plein = (cote > 0) if or_demi else True
                T.poser(D, or_=1.0 if plein else 0.0, relief=relief * (1.0 if plein else 0.35), bord=R * 0.10, noir=0.0 if plein else 0.85)
            T.poser(T.sd_traits([([pol(rb, a - 45), pol(r, a), pol(rb, a + 45)], larg or R * 0.05)]), or_=1.0, relief=relief * 0.4)
    return T


def crane(X, Y):
    """crâne stylisé (tête haute de ~2, centré) : (relief 0..1, masque des creux 0..1, distance au bord)."""
    def ell(cx, cy, a, b, rot=0.0):
        c, s = np.cos(rot), np.sin(rot)
        x, y = (X - cx) * c + (Y - cy) * s, -(X - cx) * s + (Y - cy) * c
        k = np.sqrt((x / a) ** 2 + (y / b) ** 2) + 1e-6
        k1 = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2) + 1e-6
        return k * (k - 1) / k1

    def smin_(a, b, k):
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b * (1 - h) + a * h - k * h * (1 - h)
    AX = np.abs(X)

    def ellm(cx, cy, a, b, rot=0.0):
        c, s = np.cos(rot), np.sin(rot)
        x, y = (AX - cx) * c + (Y - cy) * s, -(AX - cx) * s + (Y - cy) * c
        k = np.sqrt((x / a) ** 2 + (y / b) ** 2) + 1e-6
        k1 = np.sqrt((x / a ** 2) ** 2 + (y / b ** 2) ** 2) + 1e-6
        return k * (k - 1) / k1
    tete = ell(0, 0.30, 0.76, 0.68)
    pom = ellm(0.50, -0.16, 0.22, 0.17, 0.35)
    qx, qy = AX - (0.30 - 0.10 * np.clip(-(Y + 0.55), -1, 1)), np.abs(Y + 0.56) - 0.26
    mach = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 0.09
    d = smin_(smin_(tete, pom, 0.14), mach, 0.16)
    dome = 1.0 - (1.0 - np.clip(-d / 0.52, 0, 1)) ** 2.2
    # relief propre : arcades sourcilières froncées, pommettes, tempe creusée
    arc = np.exp(-((Y - (0.20 + 0.30 * (AX - 0.12))) / 0.075) ** 2) * _doux(AX, 0.62, 0.45) * _doux(AX, 0.02, 0.14)
    h = dome + 0.30 * arc + 0.18 * np.exp(-(ellm(0.50, -0.16, 0.16, 0.10, 0.35) / 0.10).clip(0, 9) ** 2) - 0.14 * np.exp(-((AX - 0.70) / 0.10) ** 2 - ((Y - 0.12) / 0.2) ** 2)
    # orbites inclinées (l'air sévère), nez en coeur renversé, dents
    orb = ellm(0.315, 0.02, 0.215, 0.185, 0.42)
    orb = np.maximum(orb, Y - (0.115 + 0.34 * (AX - 0.12)))
    nez = np.maximum(ellm(0.055, -0.29, 0.085, 0.135, -0.38), -0.45 - Y)
    trou = np.minimum(orb, nez * 1.1)
    creux = 1.0 - _doux(trou, -0.035, 0.03)
    dents = np.zeros_like(X)
    zone = _doux(Y, -0.40, -0.46) * _doux(-d, 0.02, 0.06)
    for x0 in (0.0, 0.135, 0.26):
        dents = np.maximum(dents, np.exp(-((AX - x0 * (1 - 0.10 * np.clip(-(Y + 0.6) * 2, 0, 1))) / 0.021) ** 2) * zone)
    dents = np.maximum(dents, np.exp(-((Y + 0.615 + 0.05 * AX) / 0.026) ** 2) * _doux(AX, 0.40, 0.33) * _doux(-d, 0.0, 0.03))
    fel = np.minimum.reduce([np.abs((X - x0) - a * (Y - y0)) + 9.0 * ((Y < y0) | (Y > y1)) for x0, y0, y1, a in ((0.20, 0.50, 0.68, 0.55), (0.30, 0.68, 0.80, -0.7), (0.215, 0.80, 0.97, 0.45))])
    fel = np.exp(-(fel / 0.020) ** 2)
    h = h - 0.85 * creux * dome - 0.34 * dents - 0.20 * fel
    noir = np.maximum(np.maximum(creux, 0.75 * dents), 0.7 * fel)
    return np.where(d < 0, h, 0.0), np.where(d < 0.02, noir, 0.0), d


def piece_or(nom, motif, graine=1, n=512):
    """face d'une pièce ancienne, rayon 1 (la toile va de -1 à 1) : listel, grènetis, motif, frappe un peu décentrée et usée."""
    T = Toile(-1.0, 1.0, -1.0, 1.0, n / 2)
    rg = np.random.default_rng(graine)
    X, Y = np.broadcast_arrays(T.U, T.V)
    dx, dy = rg.uniform(-0.03, 0.03, 2)
    r, a = np.hypot(X, Y), np.arctan2(X, Y)
    r2 = np.hypot(X - dx, Y - dy)
    ang = np.arctan2(X, Y)
    bord = 0.955 + 0.012 * np.sin(5 * ang + graine) + 0.010 * np.sin(11 * ang)
    h = 0.50 * np.exp(-((r2 - bord) / 0.030) ** 4)                          # listel fin, un peu décentré
    gr = 46
    aa = (a / (2 * np.pi) * gr) % 1.0 - 0.5
    h += 0.30 * np.clip(1.0 - (np.hypot(aa * 2 * np.pi * 0.875 / gr, r2 - 0.875) / 0.040) ** 2, 0, 1)
    noir = 0.62 * _doux(r2, 0.93, 0.80) + 0.0 * h                                  # champ noirci : le motif ressort
    if motif == "crane":
        k = 1.22
        hc, nc, d = crane((X - dx) * k, (Y - dy) * k + 0.03)
        h += 0.95 * hc
        noir = np.where(d < 0, nc, np.maximum(noir, 0.80 * np.exp(-((d - 0.03) / 0.05) ** 2)))
    else:
        for tour in (1, 0):
            for q in range(4):
                b = np.radians(90 * q + 45 * tour)
                L, w = (0.56, 0.34) if tour else (0.84, 0.46)
                u = (X - dx) * np.sin(b) + (Y - dy) * np.cos(b)
                v = np.abs((X - dx) * np.cos(b) - (Y - dy) * np.sin(b))
                lim = np.minimum(u * w / 0.4 * 0.42, (L - u) * 0.30 * (1.25 if tour else 1.0))   # demi-largeur de la branche
                e = np.clip((lim - v), 0, None)
                h = np.where((u > 0) & (e > 0), np.maximum(h, 0.22 + (0.55 if tour else 0.80) * np.clip(1 - v / np.maximum(lim, 1e-4), 0, 1) ** 0.8 * (0.55 + 0.45 * np.clip((L - u) / L, 0, 1))), h)
                noir = np.maximum(noir, 0.50 * np.exp(-((v - lim) / 0.022) ** 2) * (u > 0.08) * (u < L) * (v >= lim))
        noir = np.where(h > 0.35, 0.0, noir)
    # usure : plats lissés, petits coups
    for _ in range(9):
        q, ar = rg.uniform(0.2, 1.0), rg.uniform(0, 2 * np.pi)
        cx, cy, s = q * np.cos(ar), q * np.sin(ar), rg.uniform(0.03, 0.09)
        h -= 0.16 * np.exp(-(((X - cx) ** 2 + (Y - cy) ** 2) / s ** 2))
    T.h, T.noir = h.astype(np.float32), noir.astype(np.float32)
    T.or_[:] = 1.0
    T.image(nom, 1.0)
    return T
