# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : OUTILS DE PEINTURE (numpy + OpenImageIO, avec le Python de Blender).

Deux façons de peindre, mélangeables :
  - Peinture : directement sur les texels de l'atlas, avec leur position 3D (bruits, dégradés, usure des arêtes, ombre des creux) ;
  - Toile : un dessin plat (formes nettes : polygones, traits, ellipses) avec 4 couches (couleur, métal, rugosité, relief), ensuite
    projeté sur le couteau : toile_lame (une par face, vue comme à l'écran) et toile_manche (le manche déroulé, sans couture).
Unités : le stud (1 stud = 157 px à l'écran en 1080p, couteau au repos). Couleurs : (r, g, b) 0..255, mélangées en OKLab.
Le relief est une hauteur en studs ; la carte de normales (OpenGL, Y+) en est la pente.
"""
import os, sys, math
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ICI, "_cache")
RES0 = 2048
LAME = ("Teinte_Lame", "Poli_Biseau", "Poli_ContreTranchant", "Clair_Fil")
K = 2.3 / (2755 - 860)


# ------------------------------------------------------------------ images
def lire(f, canaux=3):
    a = oiio.ImageBuf(f).get_pixels(oiio.FLOAT)
    if a.shape[2] < canaux:
        a = np.repeat(a[:, :, :1], canaux, 2) if canaux == 3 else np.concatenate([a[:, :, :3], np.ones_like(a[:, :, :1])], 2)
    return a[:, :, :canaux].astype(np.float32)


def ecrire(a, f):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)); b.set_pixels(oiio.ROI(), np.ascontiguousarray(a))
    if not b.write(f):
        raise RuntimeError(b.geterror())


# ------------------------------------------------------------------ couleurs
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]], np.float32)
_M1I, _M2I = np.linalg.inv(_M1).astype(np.float32), np.linalg.inv(_M2).astype(np.float32)


def s2l(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def lab(c):
    return (np.cbrt(np.maximum(s2l(c) @ _M1.T, 0)) @ _M2.T).astype(np.float32)


def srgb(o):
    return np.clip(l2s((np.asarray(o, np.float32) @ _M2I.T) ** 3 @ _M1I.T), 0, 1)


def L8(*c):
    c = c[0] if len(c) == 1 else c
    return lab(np.asarray(c, np.float32) / 255.0)


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def rampe(t, stops):
    p = np.array([s[0] for s in stops], np.float32); c = np.stack([L8(s[1]) for s in stops])
    return np.stack([np.interp(t, p, c[:, k]) for k in range(3)], -1).astype(np.float32)


# ------------------------------------------------------------------ bruits (points N x 3, une unité = une case)
_T = {}


def _table(g):
    if g not in _T:
        _T[g] = np.random.default_rng(1000 + g).random(64 ** 3).astype(np.float32)
    return _T[g]


def bruit(p, g=0):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(np.float32); f = f * f * f * (f * (f * 6 - 15) + 10); t = _table(g); r = 0
    ix, iy, iz = [(i[:, k] & 63, (i[:, k] + 1) & 63) for k in range(3)]
    for a in (0, 1):
        wx = f[:, 0] if a else 1 - f[:, 0]
        for b in (0, 1):
            wy = f[:, 1] if b else 1 - f[:, 1]
            for c in (0, 1):
                r = r + wx * wy * (f[:, 2] if c else 1 - f[:, 2]) * t[(ix[a] << 12) | (iy[b] << 6) | iz[c]]
    return r


def fbm(p, oct=4, g=0, gain=0.5):
    r, a, s = 0, 1.0, 0
    for k in range(oct):
        r = r + a * bruit(p * (2.03 ** k) + 17.3 * k, g + 31 * k); s += a; a *= gain
    return np.clip((r / s - 0.5) * 1.55 + 0.5, 0, 1)


def tordre(p, force, g=0, oct=2):
    """déplace les points par un bruit (mêmes unités que p)"""
    return p + force * (np.stack([fbm(p + 5.2, oct, g + 1), fbm(p + 11.7, oct, g + 2), fbm(p + 23.1, oct, g + 3)], 1) * 2 - 1)


def plat(x, y):
    return np.stack([x, y, np.full_like(x, 0.37)], 1)


# ------------------------------------------------------------------ TOILE : dessin plat, 4 couches
class Toile:
    """X vers la droite, Y vers le haut, en studs ; « dens » px par stud. periode = la toile se referme en Y (manche)."""

    def __init__(s, x0, x1, y0, y1, dens=1300, periode=None):
        s.x0, s.y0, s.dens, s.periode = x0, y0, dens, periode
        s.W, s.H = int(math.ceil((x1 - x0) * dens)), int(math.ceil((y1 - y0) * dens))
        s.X = (np.arange(s.W, dtype=np.float32) + 0.5) / dens + x0; s.Y = (np.arange(s.H, dtype=np.float32) + 0.5) / dens + y0
        s.col = np.zeros((s.H, s.W, 3), np.float32); s.met = np.zeros((s.H, s.W), np.float32); s.rug = np.full((s.H, s.W), 0.5, np.float32)
        s.h = np.zeros((s.H, s.W), np.float32); s.a = np.zeros((s.H, s.W), np.float32)
        s.px = 1.0 / dens

    def fond(s, c, met=0.0, rug=0.5):
        s.col[:] = L8(c); s.met[:] = met; s.rug[:] = rug; s.a[:] = 1
        return s

    def grille(s):
        return np.meshgrid(s.X, s.Y)

    def zone(s, x0, y0, x1, y1, m=0.0):
        i0, i1 = int((x0 - m - s.x0) * s.dens) - 1, int((x1 + m - s.x0) * s.dens) + 2
        j0, j1 = int((y0 - m - s.y0) * s.dens) - 1, int((y1 + m - s.y0) * s.dens) + 2
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, s.W), min(j1, s.H)
        if i0 >= i1 or j0 >= j1:
            return None
        return (slice(j0, j1), slice(i0, i1)), s.X[None, i0:i1], s.Y[j0:j1, None]

    def pose(s, sl, a, coul=None, met=None, rug=None, h=None, dh=None):
        """mélange avec l'opacité a ; coul = (r,g,b) ou tableau OKLab ; h = hauteur visée ; dh = hauteur ajoutée"""
        a = np.clip(a, 0, 1)
        if coul is not None:
            c = coul if isinstance(coul, np.ndarray) else L8(coul)
            s.col[sl] += (c - s.col[sl]) * a[..., None]
        for k, v in (("met", met), ("rug", rug), ("h", h)):
            if v is not None:
                t = getattr(s, k); t[sl] += (v - t[sl]) * a
        if dh is not None:
            s.h[sl] += dh * a
        s.a[sl] = np.maximum(s.a[sl], a)

    def _rep(s, pts):
        """manche : la forme est répétée de l'autre côté de la couture"""
        pts = np.asarray(pts, np.float32)
        return [pts] if s.periode is None else [pts + (0, k * s.periode) for k in (-1, 0, 1)]

    def poly(s, pts, coul=None, met=None, rug=None, h=None, dh=None, flou=1.2, op=1.0, marge=0.0, arrondi=0.0, contour=None, fn=None):
        """polygone plein. arrondi = coins ronds ; contour = (largeur, couleur, met, rug) posé autour ; fn(X, Y, sd, sl) -> dict de couches"""
        for P in s._rep(pts):
            e = max(marge, flou * s.px, (contour[0] if contour else 0)) + arrondi + 2 * s.px
            z = s.zone(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max(), e)
            if z is None:
                continue
            sl, X, Y = z; sd = sd_poly(P, X, Y) - arrondi; f = flou * s.px
            if contour:
                s.pose(sl, doux(contour[0] - sd, -f, f) * op, contour[1], contour[2] if len(contour) > 2 else None, contour[3] if len(contour) > 3 else None, None, None)
            a = doux(-sd, -f, f) * op
            if fn:
                s.pose(sl, a, **fn(np.broadcast_to(X, sd.shape), np.broadcast_to(Y, sd.shape), sd))
            else:
                s.pose(sl, a, coul, met, rug, h, dh)
        return s

    def trait(s, pts, larg, coul=None, met=None, rug=None, h=None, dh=None, flou=1.0, op=1.0, bombe=False, fn=None, ferme=False):
        """ligne brisée d'épaisseur « larg » (nombre, ou une largeur par point) ; bouts ronds ; bombe = relief arrondi"""
        pts = np.asarray(pts, np.float32)
        if ferme:
            pts = np.concatenate([pts, pts[:1]])
        w = np.broadcast_to(np.asarray(larg, np.float32), (len(pts),)) / 2
        for P in s._rep(pts):
            z = s.zone(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max(), w.max() + 3 * s.px)
            if z is None:
                continue
            sl, X, Y = z; sd = sd_trait(P, w, X, Y); a = doux(-sd, -flou * s.px, flou * s.px) * op
            if fn:
                s.pose(sl, a, **fn(np.broadcast_to(X, sd.shape), np.broadcast_to(Y, sd.shape), sd))
                continue
            d = dh
            if bombe and dh is not None:
                d = dh * np.sqrt(np.clip(1 - (1 + np.minimum(sd, 0) / w.max()) ** 2, 0, 1))
            s.pose(sl, a, coul, met, rug, h, d)
        return s

    def rond(s, c, r, coul=None, met=None, rug=None, h=None, dh=None, flou=1.0, op=1.0, ell=1.0, rot=0.0, fn=None, bombe=False):
        """disque ou ellipse (ell = petit axe / grand axe)"""
        for P in s._rep([c]):
            z = s.zone(P[0, 0] - r, P[0, 1] - r, P[0, 0] + r, P[0, 1] + r, 3 * s.px)
            if z is None:
                continue
            sl, X, Y = z; dx, dy = X - P[0, 0], Y - P[0, 1]; ca, sa = math.cos(rot), math.sin(rot)
            u, v = dx * ca + dy * sa, (-dx * sa + dy * ca) / ell; q = np.hypot(u, v); sd = (q - r) * (ell if ell < 1 else 1)
            a = doux(-sd, -flou * s.px, flou * s.px) * op
            if fn:
                s.pose(sl, a, **fn(np.broadcast_to(X, sd.shape), np.broadcast_to(Y, sd.shape), sd)); continue
            d = dh * np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1)) if bombe and dh is not None else dh
            s.pose(sl, a, coul, met, rug, h, d)
        return s

    def ombre(s, pts, dx, dy, flou, op, coul=(0, 0, 0)):
        """ombre douce sous une forme (collage, autocollant, fleur)"""
        for P in s._rep(np.asarray(pts, np.float32) + (dx, dy)):
            z = s.zone(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max(), flou * 2)
            if z:
                sl, X, Y = z; s.pose(sl, doux(-sd_poly(P, X, Y), -flou, flou) * op, coul)

    def lire(s, x, y):
        """valeurs aux points (x, y) (bilinéaire) -> dict"""
        u = (x - s.x0) * s.dens - 0.5; v = y - s.y0
        if s.periode:
            v = np.mod(v, s.periode)
        v = v * s.dens - 0.5; H = int(round(s.periode * s.dens)) if s.periode else s.H
        i = np.floor(u).astype(np.int32); j = np.floor(v).astype(np.int32); fu, fv = (u - i).astype(np.float32), (v - j).astype(np.float32)
        i0, i1 = np.clip(i, 0, s.W - 1), np.clip(i + 1, 0, s.W - 1)
        j0, j1 = (np.mod(j, H), np.mod(j + 1, H)) if s.periode else (np.clip(j, 0, s.H - 1), np.clip(j + 1, 0, s.H - 1))
        r = {}
        for k in ("col", "met", "rug", "h", "a"):
            t = getattr(s, k); a, b = (fu[:, None], fv[:, None]) if k == "col" else (fu, fv)
            r[k] = (t[j0, i0] * (1 - a) + t[j0, i1] * a) * (1 - b) + (t[j1, i0] * (1 - a) + t[j1, i1] * a) * b
        return r


def sd_poly(P, X, Y):
    """distance signée à un polygone (négatif = dedans)"""
    n = len(P); d = None; dedans = np.zeros(np.broadcast_shapes(X.shape, Y.shape), bool)
    for i in range(n):
        ax, ay = P[i]; bx, by = P[(i + 1) % n]; ex, ey = bx - ax, by - ay; wx, wy = X - ax, Y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-18), 0, 1); q = (wx - ex * t) ** 2 + (wy - ey * t) ** 2
        d = q if d is None else np.minimum(d, q)
        if ay != by:
            dedans ^= ((ay > Y) != (by > Y)) & (wx < ex * (Y - ay) / (by - ay))
    d = np.sqrt(d)
    return np.where(dedans, -d, d)


def sd_trait(P, w, X, Y):
    d = None
    for i in range(max(1, len(P) - 1)):
        ax, ay = P[i]; bx, by = P[min(i + 1, len(P) - 1)]; ex, ey = bx - ax, by - ay; wx, wy = X - ax, Y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-18), 0, 1)
        q = np.sqrt((wx - ex * t) ** 2 + (wy - ey * t) ** 2) - (w[i] * (1 - t) + w[min(i + 1, len(P) - 1)] * t)
        d = q if d is None else np.minimum(d, q)
    return d


# ------------------------------------------------------------------ courbes
def bez(*p, n=14):
    """Bézier de degré 2 ou 3 -> points"""
    p = [np.asarray(q, np.float32) for q in p]; t = np.linspace(0, 1, n)[:, None]
    while len(p) > 1:
        p = [a * (1 - t) + b * t for a, b in zip(p, p[1:])]
    return p[0]


def chemin(*morceaux):
    return np.concatenate([np.atleast_2d(np.asarray(m, np.float32)) for m in morceaux])


def lisse(pts, n=8, ferme=False):
    """courbe douce (Catmull-Rom) qui passe par les points"""
    p = np.asarray(pts, np.float32); N = len(p); r = []
    q = (lambda i: p[i % N]) if ferme else (lambda i: p[min(max(i, 0), N - 1)])
    for i in range(N if ferme else N - 1):
        a, b, c, d = q(i - 1), q(i), q(i + 1), q(i + 2)
        for t in np.arange(n) / n:
            r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not ferme:
        r.append(p[-1])
    return np.array(r, np.float32)


def pose2(pts, c, ech=1.0, rot=0.0, miroir=False):
    """place un dessin (coordonnées -1..1) : échelle, rotation (radians), centre"""
    p = np.asarray(pts, np.float32) * ech
    if miroir:
        p = p * (-1, 1)
    ca, sa = math.cos(rot), math.sin(rot)
    return np.stack([p[:, 0] * ca - p[:, 1] * sa + c[0], p[:, 0] * sa + p[:, 1] * ca + c[1]], 1)


def reechantillonne(P, pas):
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(2, int(d[-1] / pas) + 1); t = np.linspace(0, d[-1], n)
    return np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1).astype(np.float32)


# ------------------------------------------------------------------ PEINTURE : les texels du couteau
FORMES_LAME = None


def contour_lame():
    """silhouette de la lame (y, haut) en studs, côté vu en jeu : le même relevé que couteau.py"""
    dos = [(1225, 1285), (1403, 1285)]
    for cx in (1422, 1501, 1580, 1659, 1738, 1817, 1896, 1975, 2054):
        dos.append((cx - 19, 1285))
        for i in range(7):
            a = math.pi * i / 6; dos.append((cx - 19 * math.cos(a), 1285 + 28 + 19 * math.sin(a)))
        dos.append((cx + 19, 1287))
    dos += [(2090, 1288), (2181, 1293)]
    ventre = [(2680, 1450), (2600, 1485), (2500, 1520), (2400, 1545), (2300, 1558)]
    px = dos + [(2755, 1405)] + ventre + [(1445, 1560), (1428, 1546), (1225, 1546)]
    return np.array([(-(x - 860) * K, (y - 1418) * K) for x, y in px], np.float32)


FIL = np.array([(-(x - 860) * K, (y - 1418) * K) for x, y in [(1445, 1560), (2300, 1558), (2400, 1545), (2500, 1520), (2600, 1485), (2680, 1450), (2755, 1405)]], np.float32)
TROU = (np.array((-(2260 - 860) * K, (1386 - 1418) * K), np.float32), 130 * K / 2, 72 * K / 2, math.radians(-4))    # centre, demi-longueur, demi-hauteur, angle
Y_GARDE, Y_POINTE = -0.443, -2.3
R_MANCHE = 0.137; PERIODE = 2 * math.pi * R_MANCHE


class Peinture:
    def __init__(s, pas=1):
        """pas = 1 : atlas 2048 ; 2 : un texel sur deux (essais rapides en 1024)"""
        z = np.load(os.path.join(CACHE, "texels_%d.npz" % RES0)); s.pas = pas; s.RES = RES0 // pas
        c = slice(pas // 2, None, pas); pie = z["piece"][c, c]; s.masque = pie >= 0; s.piece = pie[s.masque]
        s.noms = [str(n) for n in z["noms"]]; s.base = np.array([n.split(".")[0] for n in s.noms])[s.piece]
        for k in ("pos", "nor", "ech", "ao", "arete", "biseau"):
            setattr(s, k, z[k][c, c][s.masque].astype(np.float32))
        s.ech *= pas; s.N = len(s.piece); s.p = s.pos
        s.lame = np.isin(s.base, LAME); s.face = s.lame & (np.abs(s.nor[:, 0]) > 0.35); s.cote = np.where(s.pos[:, 0] < 0, -1, 1)
        s.haut = -s.pos[:, 2]                                   # haut de l'écran en jeu
        s.t = Y_GARDE - s.pos[:, 1]                             # distance à la garde le long de la lame (0 -> 1,857)
        s.theta = np.arctan2(-s.pos[:, 2], -s.pos[:, 0])        # autour du manche ; 0 = face à l'oeil, + = haut de l'écran
        s.col = np.zeros((s.N, 3), np.float32); s.met = np.zeros(s.N, np.float32); s.rug = np.full(s.N, 0.5, np.float32); s.h = np.zeros(s.N, np.float32)
        # distances utiles sur la lame : au fil, au bord, au trou
        i = np.nonzero(s.lame)[0]; Y, Z = s.pos[i, 1], s.haut[i]
        s.d_fil = np.full(s.N, 9.0, np.float32); s.d_fil[i] = sd_trait(FIL, np.zeros(len(FIL)), Y, Z)
        s.d_bord = np.full(s.N, 9.0, np.float32); s.d_bord[i] = np.abs(sd_poly(contour_lame(), Y, Z))
        (cy, cz), a, b, ang = TROU; u = (Y - cy) * math.cos(ang) - (Z - cz) * math.sin(ang); v = (Y - cy) * math.sin(ang) + (Z - cz) * math.cos(ang)
        s.d_trou = np.full(s.N, 9.0, np.float32); s.d_trou[i] = np.hypot(np.maximum(np.abs(u) - (a - b), 0), v) - b

    def est(s, *noms):
        return np.isin(s.base, noms)

    def bruit(s, ech, oct=4, g=0, etire=(1, 1, 1), torsion=0.0):
        p = s.pos / ech * np.array(etire, np.float32)
        return fbm(tordre(p, torsion, g + 60) if torsion else p, oct, g)

    def pose(s, m, coul=None, met=None, rug=None, h=None, dh=None):
        """m = masque (bool) ou opacité 0..1"""
        a = m.astype(np.float32) if m.dtype == bool else np.clip(m, 0, 1)
        i = np.nonzero(a > 0.001)[0]; w = a[i]; g = lambda v: v[i] if isinstance(v, np.ndarray) and v.shape[:1] == (s.N,) else v
        if coul is not None:
            c = coul if isinstance(coul, np.ndarray) else L8(coul); s.col[i] += (g(c) - s.col[i]) * w[:, None]
        for k, v in (("met", met), ("rug", rug), ("h", h)):
            if v is not None:
                t = getattr(s, k); t[i] += (g(v) - t[i]) * w
        if dh is not None:
            s.h[i] += g(dh) * w
        return s

    def _depose(s, i, r, op=None):
        a = r["a"] if op is None else r["a"] * op[i]
        s.col[i] += (r["col"] - s.col[i]) * a[:, None]
        for k in ("met", "rug"):
            t = getattr(s, k); t[i] += (r[k] - t[i]) * a
        s.h[i] += (r["h"] - s.h[i]) * a

    def toile_lame(s, droite, gauche, op=None, masque=None):
        """droite = face vue en jeu (X négatif, pointe à gauche), gauche = l'autre (pointe à droite). La tranche prend la couleur du bord."""
        for sg, T in ((-1, droite), (1, gauche)):
            i = np.nonzero((s.lame if masque is None else masque) & (s.cote == sg))[0]
            s._depose(i, T.lire(-sg * s.pos[i, 1], s.haut[i]), op)

    def toile_manche(s, T, masque, op=None):
        """manche déroulé : X = y du modèle (vers le pommeau), Y = angle x rayon"""
        i = np.nonzero(masque)[0]; s._depose(i, T.lire(s.pos[i, 1], s.theta[i] * R_MANCHE), op)

    def toile_plan(s, T, masque, x, y, op=None):
        i = np.nonzero(masque)[0]; s._depose(i, T.lire(x[i], y[i]), op)

    # --- matières communes
    def acier(s, m, clair=(206, 211, 219), rug=0.33, brosse=1.0, g=5):
        """acier poli : très fines stries le long de la lame"""
        st = fbm(s.pos * np.array((90, 2.2, 160), np.float32), 2, g) - 0.5; c = L8(clair)[None] * np.ones((s.N, 1), np.float32)
        c[:, 0] += st * 0.10 * brosse
        return s.pose(m, c, 1.0, np.clip(rug + st * 0.10 * brosse, 0.30, 0.6), 0.0, None)

    def fil_poli(s, larg=0.032, clair=(222, 226, 232), trait=None, flou=0.0025, g=5):
        """le FIL : acier poli à nu sur « larg » studs, là où on a affûté à travers le décor ; trait = (largeur, couleur, met, rug) à la limite"""
        d = s.d_fil + (s.bruit(0.05, 2, g) - 0.5) * 0.004
        if trait:
            s.pose(s.lame * (1 - doux(d, larg + trait[0] - flou, larg + trait[0] + flou)), trait[1], trait[2], trait[3])
        m = s.lame * (1 - doux(d, larg - flou, larg + flou))
        s.acier(np.maximum(m, (s.base == "Clair_Fil") * 1.0), clair, 0.32, 0.7)
        return s

    def creux(s, coul, force=0.6, m=None, rug=None, a=0.95, b=0.35):
        w = (1 - doux(s.ao, b, a)) * force
        return s.pose(w if m is None else w * m, coul, None, rug)

    def aretes(s, coul, force=0.8, m=None, met=None, rug=None, seuil=(0.55, 0.30), bruite=0.5, g=9, ech=0.03):
        """usure des arêtes vives (hors lame, dont l'épaisseur trompe la mesure)"""
        v = s.arete + bruite * (s.bruit(ech, 3, g) - 0.5); w = (1 - doux(v, seuil[1], seuil[0])) * force * ~s.lame
        return s.pose(w if m is None else w * m, coul, met, rug)

    def relief_grain(s, ech, haut, m=None, oct=3, g=3, etire=(1, 1, 1)):
        d = (s.bruit(ech, oct, g, etire) - 0.5) * haut; s.h += d if m is None else d * m
        return s

    def mat(s, lo, hi, m=None, seuil=0.5):
        """peinture mate : la rugosité de tout ce qui n'est pas du métal passe de 0,30..0,62 à lo..hi (sous 0,5, le soleil de Roblox blanchit la lame) ; le métal nu garde la sienne"""
        r = lo + (hi - lo) * np.clip((s.rug - 0.30) / 0.32, 0, 1); k = 1 - doux(s.met, seuil, seuil + 0.15); k = k if m is None else k * m; s.rug = (s.rug * (1 - k) + r * k).astype(np.float32); return s

    # --- sortie : 4 cartes, marges remplies
    def cartes(s, normale_force=1.0, rug_mini=0.32):
        R = s.RES; m = s.masque; vide = lambda c: np.zeros((R, R, c), np.float32)
        col, met, rug, h, e = vide(3), vide(1), vide(1), vide(1), vide(1)
        met_, rug_ = np.clip(s.met, 0, 1), np.clip(s.rug, 0.05, 1)
        rug_ = np.where(met_ > 0.4, np.maximum(rug_, rug_mini), np.maximum(rug_, 0.30))      # piège Roblox : métal trop lisse = ciel blanc
        c = srgb(s.col); l = c.max(1)
        sombre = met_ > 0.85                                                                   # piège Roblox : métal sombre = noir pur
        c = np.where((sombre & (l < 85 / 255))[:, None], c * (85 / 255 / np.maximum(l, 0.02))[:, None], c)
        col[m] = c; met[m, 0] = met_; rug[m, 0] = rug_; h[m, 0] = s.h; e[m, 0] = s.ech
        col, h2 = etaler(col, m), etaler(h, m, 2)[..., 0]; met, rug = etaler(met, m)[..., 0], etaler(rug, m)[..., 0]
        e = np.maximum(etaler(e, m, 2)[..., 0], 1e-6)
        dx = (np.roll(h2, -1, 1) - np.roll(h2, 1, 1)) / 2 / e; dy = (np.roll(h2, -1, 0) - np.roll(h2, 1, 0)) / 2 / e
        # bord d'un îlot : pente nulle vers l'extérieur
        n = np.stack([-dx * normale_force, -dy * normale_force, np.ones_like(dx)], 2); n[..., :2] = np.clip(n[..., :2], -2.0, 2.0); n[~etale_masque(m, 1)] = (0, 0, 1)
        n /= np.linalg.norm(n, axis=2, keepdims=True); n = etaler(n * m[..., None], m)
        n = np.where(np.abs(n).sum(2, keepdims=True) > 0, n, (0, 0, 1)); n /= np.linalg.norm(n, axis=2, keepdims=True)
        return dict(Couleur=col, Metal=met, Rugosite=rug, Normale=n * 0.5 + 0.5)

    def ecrire(s, dossier, nom, taille=None, **kw):
        """ligne 0 du tableau = bas de l'image (V = 0) : on retourne pour écrire le PNG"""
        C = s.cartes(**kw); t = taille or s.RES
        for k, a in C.items():
            a = a if a.ndim == 3 else np.repeat(a[..., None], 3, 2)
            if t != s.RES:
                a = reduire(s2l(a) if k == "Couleur" else a, s.RES // t); a = l2s(a) if k == "Couleur" else a
                if k == "Normale":
                    v = a * 2 - 1; a = v / np.linalg.norm(v, axis=2, keepdims=True) * 0.5 + 0.5
            ecrire(a[::-1], os.path.join(dossier, "%s_%s.png" % (nom, k)))
        return C

    def moyennes(s):
        """couleur moyenne affichée de chaque pièce (teinte d'attente), en sRGB 0..255"""
        c = s2l(srgb(s.col)); r = {}
        for i, n in enumerate(s.noms):
            m = s.piece == i; w = s.ech[m] ** 2                 # un texel compte pour la surface qu'il couvre
            if m.any():
                r[n] = [int(round(v * 255)) for v in l2s((c[m] * w[:, None]).sum(0) / w.sum())]
        return r


def reduire(a, k):
    H, W, C = a.shape
    return a.reshape(H // k, k, W // k, k, C).mean((1, 3))


def etale_masque(m, n):
    m = m.copy()
    for _ in range(n):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def etaler(a, m, n=None):
    """remplit autour des îlots avec la couleur du bord ; n = nombre de pixels (défaut : tout l'atlas, par étages)"""
    a = a * m[..., None]; w = m.astype(np.float32)
    for _ in range(n or 6):
        S, W = np.zeros_like(a), np.zeros_like(w)
        for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            S += np.roll(a, d, x) * np.roll(w, d, x)[..., None]; W += np.roll(w, d, x)
        v = (w == 0) & (W > 0); a[v] = (S[v] / W[v][:, None]); w[v] = 1
    if n is None and (w == 0).any() and a.shape[0] > 8:
        k = 2; H = a.shape[0]
        b = reduire(a * w[..., None], k); q = reduire(w[..., None], k)[..., 0]; b = np.where(q[..., None] > 0, b / np.maximum(q, 1e-6)[..., None], 0)
        b = etaler(b, q > 0); v = w == 0; a[v] = np.repeat(np.repeat(b, k, 0), k, 1)[v]
    return a


def lames(dens=1300):
    """deux toiles de lame (droite = vue en jeu, gauche) et de quoi y placer un dessin : f(toile, t, haut) -> (x, y)"""
    D = Toile(-2.33, -0.40, -0.19, 0.20, dens); G = Toile(0.40, 2.33, -0.19, 0.20, dens)
    D.place = lambda t, h: (Y_GARDE - t, h); G.place = lambda t, h: (-Y_GARDE + t, h)
    D.sens, G.sens = -1, 1                                      # sens de la pointe sur la toile
    return D, G


def manche(dens=1300):
    return Toile(-0.50, 0.82, 0, PERIODE, dens, PERIODE)
