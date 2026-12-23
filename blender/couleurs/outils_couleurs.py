# -*- coding: utf-8 -*-
"""
SIX SHOTS — outils des couleurs à 10 Robux (docs/couleurs/CONTRAT_PALETTES.md).

Idée : on ne tourne pas la teinte de la carte. extraire.py et masques.py donnent, pour CHAQUE texel de l'atlas, le matériau d'origine
(émail, laiton, cuir...), la pièce, la position 3D, l'occlusion et les arêtes. On repeint donc MATIÈRE PAR MATIÈRE :
    Mat((200, 60, 40)).nuages(...).veines(...).grain(1).creux(...).aretes(...)
  - .grain() remet le relief peint de la carte d'origine (usure, brossé, veinage, joints) ;
  - les motifs (nuages, veines, craquelé, bandes, taches...) sont calculés en 3D sur l'arme : aucune couture entre les îlots UV ;
  - .creux() / .aretes() : ombre des recoins et usure des arêtes du vrai modèle.
numpy + OpenImageIO, avec le Python de Blender 5.3 :  python.exe -I blender/couleurs/<Base>/palette_<Base>.py
"""
import os, sys, json, math
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sources import SOURCES, UNIS, ORDRE
CACHE = os.path.join(ICI, "_cache")
RES = 1024


# ------------------------------------------------------------------ images
def lire(f, canaux=3):
    b = oiio.ImageBuf(f)
    a = b.get_pixels(oiio.FLOAT)
    if a.ndim == 2:
        a = a[..., None]
    a = a[:, :, :canaux] if a.shape[2] >= canaux else np.repeat(a[:, :, :1], canaux, 2)
    return a.astype(np.float32)


def ecrire(a, f):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), np.ascontiguousarray(a))
    if not b.write(f):
        raise RuntimeError(b.geterror())


# ------------------------------------------------------------------ couleurs (sRGB 0..1 <-> linéaire <-> OKLab)
def s2l(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]], np.float32)
_M1I, _M2I = np.linalg.inv(_M1).astype(np.float32), np.linalg.inv(_M2).astype(np.float32)


def lab(c):
    """sRGB 0..1 -> OKLab"""
    return np.cbrt(np.maximum(s2l(c) @ _M1.T, 0)) @ _M2.T


def srgb(o):
    return np.clip(l2s((np.asarray(o, np.float32) @ _M2I.T) ** 3 @ _M1I.T), 0, 1)


def L8(c):
    """(r,g,b) 0..255 -> OKLab"""
    return lab(np.asarray(c, np.float32) / 255.0)


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def rampe(t, stops):
    """stops = [(position, (r,g,b)), ...] interpolés en OKLab"""
    p = np.array([s[0] for s in stops], np.float32)
    c = np.stack([L8(s[1]) for s in stops])
    return np.stack([np.interp(t, p, c[:, k]) for k in range(3)], -1).astype(np.float32)


# ------------------------------------------------------------------ bruits 3D (points en mm)
def _hash(x, y, z, g):
    h = (x.astype(np.int64) * 374761393 + y.astype(np.int64) * 668265263 + z.astype(np.int64) * 2147483647 + g * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return h ^ (h >> 15)


def _h01(x, y, z, g):
    return (_hash(x, y, z, g) & 0xFFFFFF).astype(np.float32) / 16777215.0


def bruit(p, g=0):
    """bruit de valeur lissé, 0..1"""
    i = np.floor(p).astype(np.int64)
    f = (p - i).astype(np.float32)
    f = f * f * f * (f * (f * 6 - 15) + 10)
    r = 0
    for dx in (0, 1):
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                wz = f[:, 2] if dz else 1 - f[:, 2]
                r = r + wx * wy * wz * _h01(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, g)
    return r


def fbm(p, oct=4, g=0, gain=0.5):
    r, a, t = 0, 1.0, 0
    for k in range(oct):
        r = r + a * bruit(p * (2.03 ** k) + 17.3 * k, g + 31 * k); t += a; a *= gain
    r = r / t
    return np.clip((r - 0.5) * 1.55 + 0.5, 0, 1)


def tordre(p, force, ech, g=0):
    q = p / ech
    return p + force * np.stack([fbm(q + 5.2, 2, g + 1), fbm(q + 11.7, 2, g + 2), fbm(q + 23.1, 2, g + 3)], 1) * 2 - force


def voronoi(p, g=0, jeu=0.9):
    """F1, F2, identifiant 0..1 de la cellule la plus proche"""
    i = np.floor(p).astype(np.int64)
    f1 = np.full(len(p), 9.0, np.float32); f2 = f1.copy(); ident = np.zeros(len(p), np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + (dx, dy, dz)
                s = np.stack([_h01(c[:, 0], c[:, 1], c[:, 2], g + k) for k in (1, 2, 3)], 1) * jeu + (1 - jeu) / 2
                d = np.sqrt((((c + s) - p) ** 2).sum(1)).astype(np.float32)
                m = d < f1
                f2 = np.where(m, f1, np.minimum(f2, d))
                ident = np.where(m, _h01(c[:, 0], c[:, 1], c[:, 2], g + 7), ident)
                f1 = np.where(m, d, f1)
    return f1, f2, ident


AXES = {"x": 0, "y": 1, "z": 2}


# ------------------------------------------------------------------ matière
class Zone:
    """les texels d'une zone : p (mm), n, d (relief peint : clarté d'origine moins sa médiane), ao, vif (arêtes), orig (OKLab), rgb"""


class Mat:
    def __init__(self, c):
        self.base, self.ops = c, []

    def _op(self, f):
        self.ops.append(f); return self

    def _mel(self, c, w_f, force=1.0):
        c_ = c if callable(c) else (lambda z, _c=L8(c): _c)

        def f(z, o):
            w = np.clip(w_f(z), 0, 1)[:, None] * force
            return o * (1 - w) + c_(z) * w
        return self._op(f)

    # --- couleur de fond
    def degrade(self, stops, axe="y", a=None, b=None, bruite=0.0, ech=30, g=0):
        """dégradé le long d'un axe entre a et b (mm ; défaut : bornes de l'arme) ; y va du chien (0) à la bouche (1)"""
        def f(z, o):
            k = AXES[axe]; v = z.p[:, k]
            lo, hi = (a if a is not None else z.bornes[0][k]), (b if b is not None else z.bornes[1][k])
            t = (v - lo) / (hi - lo)
            if axe == "y" and a is None:
                t = 1 - t
            if bruite:
                t = t + bruite * (fbm(z.p / ech, 3, g) - 0.5) * 2
            return rampe(np.clip(t, 0, 1), stops)
        return self._op(f)

    def bandes(self, stops, axe="y", periode=30, torsion=6, ech=22, g=0, force=1.0, direction=None):
        """strates répétées (malachite, planète gazeuse, damas)"""
        d = np.array(direction, np.float32) if direction else np.eye(3, dtype=np.float32)[AXES[axe]]
        d = d / np.linalg.norm(d)

        def f(z, o):
            t = (z.p @ d + torsion * 2 * (fbm(z.p / ech, 3, g) - 0.5) * 2) / periode
            return o * (1 - force) + rampe(t - np.floor(t), stops) * force
        return self._op(f)

    def nuages(self, c, ech=14, seuil=0.5, flou=0.18, force=1.0, oct=4, g=0, etire=(1, 1, 1), torsion=0):
        def w(z):
            p = z.p * np.array(etire, np.float32)
            if torsion:
                p = tordre(p, torsion, ech * 1.5, g + 50)
            return doux(fbm(p / ech, oct, g), seuil - flou, seuil + flou)
        return self._mel(c, w, force)

    def veines(self, c, ech=24, larg=0.03, force=1.0, g=0, torsion=5, flou=0.6, oct=3, rare=0.0):
        """veines de marbre : là où un bruit passe par 0,5 ; rare > 0 : certaines s'effacent"""
        def w(z):
            p = tordre(z.p, torsion, ech * 0.7, g + 9)
            v = np.abs(fbm(p / ech, oct, g) - 0.5)
            r = 1 - doux(v, larg * (1 - flou), larg * (1 + flou))
            if rare:
                r = r * doux(fbm(z.p / (ech * 1.3), 2, g + 77), rare - 0.12, rare + 0.12)
            return r
        return self._mel(c, w, force)

    def craquele(self, c, ech=9, larg=0.05, force=1.0, g=0, torsion=0.0, flou=0.5, rare=0.0):
        """réseau de fissures fermées (émail craquelé, or des cassures réparées)"""
        def w(z):
            p = tordre(z.p, torsion, ech, g + 9) if torsion else z.p
            a, b, _ = voronoi(p / ech, g)
            r = 1 - doux(b - a, larg * (1 - flou), larg * (1 + flou))
            if rare:
                r = r * doux(fbm(z.p / (ech * 2.2), 2, g + 77), rare - 0.1, rare + 0.1)
            return r
        return self._mel(c, w, force)

    def cellules(self, cs, ech=10, g=0, force=1.0, torsion=0.0):
        """chaque cellule prend une couleur de la liste (vitrail, éclats, camouflage anguleux)"""
        T = np.stack([L8(c) for c in cs])

        def f(z, o):
            p = tordre(z.p, torsion, ech, g + 9) if torsion else z.p
            _, _, i = voronoi(p / ech, g)
            return o * (1 - force) + T[np.minimum((i * len(cs)).astype(int), len(cs) - 1)] * force
        return self._op(f)

    def points(self, c, ech=8, rayon=0.2, densite=0.5, g=0, force=1.0, flou=0.35, varie=0.6):
        """pastilles éparses (étoiles, taches, éclats) ; rayon en fraction de ech"""
        def w(z):
            f1, _, i = voronoi(z.p / ech, g, 0.7)
            r = rayon * (1 - varie * ((i * 7.31) % 1.0))
            return (1 - doux(f1, r * (1 - flou), r * (1 + flou))) * (i < densite)
        return self._mel(c, w, force)

    def rayures(self, c, periode=22, part=0.5, direction=(0, 1, 0.6), force=1.0, flou=0.04, torsion=0, ech=30, g=0, phase=0.0):
        d = np.array(direction, np.float32); d = d / np.linalg.norm(d)

        def w(z):
            t = z.p @ d / periode + phase
            if torsion:
                t = t + torsion * (fbm(z.p / ech, 3, g) - 0.5)
            t = np.abs((t - np.floor(t)) - 0.5) * 2
            return 1 - doux(t, part - flou, part + flou)
        return self._mel(c, w, force)

    def spirale(self, c, periode=24, part=0.5, centre=(0, 60), force=1.0, flou=0.05, tours=1):
        """rayures en spirale autour du canon (axe Y), comme un sucre d'orge"""
        def w(z):
            a = np.arctan2(z.p[:, 2] - centre[1], z.p[:, 0] - centre[0]) / (2 * math.pi)
            t = z.p[:, 1] / periode + a * tours
            t = np.abs((t - np.floor(t)) - 0.5) * 2
            return 1 - doux(t, part - flou, part + flou)
        return self._mel(c, w, force)

    def fibres(self, c, ech=8, seuil=0.5, flou=0.20, force=1.0, g=0, long=8.0, torsion=5, y0=28, z0=30):
        """fil du bois ou du pelage : le long du canon devant, le long de la crosse derrière et sur les faces tournées vers le tireur"""
        axe = np.array((0, 0.27, -0.963), np.float32)

        def w(z):
            p = tordre(z.p, torsion, 60, g + 50)
            devant = fbm(p * np.array((1, 1 / long, 1), np.float32) / ech, 3, g)
            u = p @ axe
            derriere = fbm((p - u[:, None] * axe * (1 - 1 / long)) / ech, 3, g + 3)
            m = np.maximum(doux(z.p[:, 1], y0 - 4, y0 + 4) * (1 - doux(z.p[:, 2], z0 - 4, z0 + 4)), doux(np.abs(z.n[:, 1]), 0.55, 0.75))
            return doux(devant * (1 - m) + derriere * m, seuil - flou, seuil + flou)
        return self._mel(c, w, force)

    def relire(self, stops, bas=5, haut=95):
        """la clarté peinte d'origine (dégradé d'un pétale, d'un piquant) relue sur une autre rampe"""
        def f(z, o):
            L = z.orig[:, 0]; a, b = np.percentile(L, (bas, haut))
            return rampe(np.clip((L - a) / max(b - a, 0.02), 0, 1), stops)
        return self._op(f)

    def flammes(self, c, depuis=-235, vers=-60, ech=13, force=1.0, g=0, flou=0.03, decal=0.0, etire=0.30, zmin=-999):
        """langues de flamme peintes qui partent de « depuis » (mm sur Y ; -235 = bouche) et s'effilent jusqu'à « vers »"""
        def w(z):
            t = (z.p[:, 1] - depuis) / (vers - depuis)
            b = fbm(z.p * np.array((1, etire, 1.25), np.float32) / ech, 3, g)
            return doux(b + decal - t * 0.75 - (-0.28 * (1 - t)), 0.24 - flou, 0.24 + flou) * (t < 1.05) * (z.p[:, 2] > zmin)
        return self._mel(c, w, force)

    def irise(self, stops, force=0.6, ech=26, tours=1.0, g=0, dir=(0.3, 0.5, 0.8)):
        """nacre, film holographique, revenu : la couleur suit l'orientation de la surface et un bruit large"""
        d = np.array(dir, np.float32); d = d / np.linalg.norm(d)

        def f(z, o):
            t = (z.n @ d) * 0.5 * tours + fbm(tordre(z.p, 8, ech, g) / ech, 3, g) * 1.2
            return o * (1 - force) + rampe(t - np.floor(t), stops) * force
        return self._op(f)

    def selon(self, w_f, c, force=1.0):
        """couleur posée selon un masque libre w_f(zone) (ex. : l'or du filigrane d'origine)"""
        return self._mel(c, w_f, force)

    # --- relief d'origine, ombre et usure
    def grain(self, gain=1.0, chroma=0.35):
        def f(z, o):
            o = o.copy(); o[:, 0] += z.d * gain
            k = 1 + chroma * np.clip(-z.d * gain, -0.2, 0.2) * 2
            o[:, 1:] *= k[:, None]
            return o
        return self._op(f)

    def creux(self, c=None, force=0.55, a=0.12, b=0.62):
        def f(z, o):
            w = (1 - doux(z.ao, a, b))[:, None] * force
            q = L8(c) if c is not None else o * np.array([0.45, 0.8, 0.8], np.float32)
            return o * (1 - w) + q * w
        return self._op(f)

    def aretes(self, c=None, force=0.6, a=0.30, b=0.75, casse=0.0, ech=5, g=0):
        """c = couleur mise à nu sur les arêtes ; casse > 0 : usure irrégulière"""
        def f(z, o):
            w = doux(z.vif, a, b) * doux(z.ao, 0.25, 0.6)
            if casse:
                w = w * (1 - casse + casse * doux(fbm(z.p / ech, 3, g + 5), 0.40, 0.62))
            q = L8(c) if c is not None else o + np.array([0.10, 0, 0], np.float32)
            return o * (1 - (w * force)[:, None]) + q * (w * force)[:, None]
        return self._op(f)

    def peindre(self, z):
        o = np.repeat(L8(self.base)[None], len(z.p), 0).astype(np.float32)
        for f in self.ops:
            o = np.asarray(f(z, o), np.float32)
        return o


def dore(z):
    """le filigrane d'or peint dans une laque rouge ou verte"""
    a, b = z.orig[:, 1], z.orig[:, 2]
    return doux(b - 0.5 * np.abs(a), 0.045, 0.085) * doux(z.orig[:, 0], 0.50, 0.64)


def givre(z):
    """le givre blanc peint par-dessus"""
    ch = np.hypot(z.orig[:, 1], z.orig[:, 2])
    return doux(z.orig[:, 0] - ch * 1.2, 0.36, 0.72)


def metal(c, vif=None, creux=None, grain=1.0, usure=0.55, ombre=0.5):
    """métal satiné : relief d'origine, recoins assombris, arêtes qui brillent"""
    return Mat(c).grain(grain).creux(creux, ombre).aretes(vif, usure)


# ------------------------------------------------------------------ arme
class Arme:
    def __init__(self, base):
        self.base = base
        S = SOURCES[base]
        z = np.load(os.path.join(CACHE, base + ".npz"), allow_pickle=False)
        a = np.load(os.path.join(CACHE, base + "_ao.npz"))
        self.pieces = [str(x) for x in z["pieces"]]; self.mats = [str(x) for x in z["mats"]]
        self.court = {m: m.split("_", 1)[1] if "_" in m else m for m in self.mats}
        self.poids = z["poids"].astype(np.float32) / 255
        self.piece = z["piece"].astype(np.int32)
        ech = {"WaterGun": 1000 / 9.0, "HollyquillCouteau": 1000 / 9.65}.get(base, 1000.0)
        self.pos = z["pos"] * ech
        self.nor = z["nor"].astype(np.float32) / 127
        self.plein = self.poids.sum(0) > 0.02
        self.vrai = z["couvert"] > 40
        c = lire(S["couleur"])
        self.res0 = c.shape[0]
        self.C = self._red(c, True)
        self.M = self._red(lire(S["metal"], 1), False)[..., 0]
        self.R = self._red(lire(S["rugosite"], 1), False)[..., 0]
        self.lab = lab(self.C)
        self.ao = self._lisse(a["ao"].astype(np.float32) / 255)
        self.vif = 1 - self._lisse(a["arete"].astype(np.float32) / 255)
        p = self.pos[self.vrai]
        self.bornes = (np.percentile(p, 0.2, 0), np.percentile(p, 99.8, 0))
        self.fiches = []
        self.dos = os.path.join(ICI, "Hollyquill" if base == "HollyquillCouteau" else base)

    def _red(self, a, coul):
        k = a.shape[0] // RES
        if k <= 1:
            return a
        if coul:
            a = s2l(a)
        a = a.reshape(RES, k, RES, k, -1).mean((1, 3))
        return l2s(a).astype(np.float32) if coul else a

    def _lisse(self, a):
        """petit flou qui ne traverse pas le bord des îlots"""
        w = self.vrai.astype(np.float32); n = a * w; d = w.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    m = np.roll(w, (dy, dx), (0, 1)) * (0.7 if dx and dy else 1.0)
                    n = n + np.roll(a, (dy, dx), (0, 1)) * m; d = d + m
        return np.where(self.vrai, n / np.maximum(d, 1e-6), a)

    def zone(self, noms):
        noms = [noms] if isinstance(noms, str) else noms
        ids = [i for i, m in enumerate(self.mats) if self.court[m] in noms or m in noms]
        if len(ids) != len(noms):
            raise KeyError("%s : zone inconnue %s (zones : %s)" % (self.base, noms, sorted(self.court.values())))
        return self.poids[ids].sum(0)

    def sur(self, *prefixes):
        """masque des pièces dont le nom commence par..."""
        ids = [i for i, p in enumerate(self.pieces) if any(p.startswith(q) for q in prefixes)]
        return np.isin(self.piece, ids)

    def extrait(self, masque):
        z = Zone(); z.p = self.pos[masque]; z.n = self.nor[masque]; z.orig = self.lab[masque]; z.rgb = self.C[masque]
        z.ao = self.ao[masque]; z.vif = self.vif[masque]; z.metal = self.M[masque]; z.bornes = self.bornes
        z.piece = self.piece[masque]
        return z

    # -------------------------------------------------------------- peinture
    def peindre(self, zones):
        """zones = {"Email": Mat, ("Or", "Laiton"): Mat, ("Or", "@Barillet"): Mat (seulement sur ces pièces)} ; tout doit être couvert.
        Une zone restreinte par @ passe avant la zone entière."""
        lin = np.zeros((RES, RES, 3), np.float32); tot = np.zeros((RES, RES), np.float32)
        pris = {}
        ordre = sorted(zones.items(), key=lambda kv: 0 if isinstance(kv[0], tuple) and any(str(k).startswith("@") for k in kv[0]) else 1)
        for cle, mat in ordre:
            cle = (cle,) if isinstance(cle, str) else cle
            noms = [c for c in cle if not c.startswith("@")]; pcs = [c[1:] for c in cle if c.startswith("@")]
            for n in noms:
                w = self.zone(n).copy()
                libre = pris.setdefault(n, np.ones((RES, RES), bool))
                m = self.sur(*pcs) if pcs else np.ones((RES, RES), bool)
                w = w * (m & libre)
                if pcs:
                    pris[n] = libre & ~m
                sel = w > 0.004
                if not sel.any():
                    continue
                z = self.extrait(sel)
                ref = self.zone(n)[sel] > 0.9
                vu = ref & (z.ao > 0.5)          # le relief se mesure sur les surfaces visibles (cartes où l'ombre est déjà peinte)
                ref = vu if vu.sum() > 60 else ref
                Lz = z.orig[:, 0]
                z.d = np.clip(Lz - np.median(Lz[ref] if ref.any() else Lz), -0.45, 0.45)
                lin[sel] += s2l(srgb(mat.peindre(z))) * w[sel][:, None]; tot[sel] += w[sel]
        oubli = self.vrai & (tot < 0.5)
        if oubli.sum() > 30:
            manq = sorted({self.court[self.mats[i]] for i in np.unique(self.poids[:, oubli].argmax(0))})
            raise RuntimeError("%s : zones non peintes %s" % (self.base, manq))
        out = l2s(lin / np.maximum(tot, 1e-6)[..., None]).astype(np.float32)
        return out, tot > 0.004

    def finir(self, c, ok, M):
        """planchers Roblox (métal sombre = noir pur ; corps jamais noir), puis fond de l'atlas comblé pour les versions réduites"""
        mx = c.max(2)
        plancher = np.where(M > 0.45, 86.0, 44.0) / 255
        k = np.where(mx < plancher, plancher / np.maximum(mx, 0.004), 1.0)
        g = np.clip(k, 1, 40)[..., None]
        c = np.where(mx[..., None] < plancher[..., None], np.clip(c * g * 0.8 + plancher[..., None] * 0.2, 0, 1), c)
        # fond : pyramide (couleur moyenne des texels voisins), sinon les petites versions tirent vers le noir
        w = ok.astype(np.float32); l = s2l(c) * w[..., None]
        niv = [(l, w)]
        while niv[-1][1].shape[0] > 1:
            a, b = niv[-1]; n = a.shape[0] // 2
            niv.append((a.reshape(n, 2, n, 2, 3).sum((1, 3)), b.reshape(n, 2, n, 2).sum((1, 3))))
        a, b = niv[-1]; r = a / np.maximum(b, 1e-6)[..., None]
        for a, b in niv[-2::-1]:
            r = np.repeat(np.repeat(r, 2, 0), 2, 1)
            r = np.where((b > 0)[..., None], a / np.maximum(b, 1e-6)[..., None], r)
        return l2s(r)

    def couleur(self, court, idee, matiere, lueur, zones, pastille, corps, crosse, detail, accent, unis, effets, metal=None, rugosite=None,
                sommets=None, nom_cartes=None, lumieres=None):
        """fabrique une couleur : cartes + fiche. metal / rugosite = {zone: valeur 0..1} (cartes à elle, partagées si nom_cartes)."""
        ident = self.base.replace("Couteau", "") + "_" + court.replace(" ", "")
        couteau = self.base == "HollyquillCouteau"
        M, R = self.M.copy(), self.R.copy()
        cartes = {}
        for d, A, suf in ((metal, M, "Metal"), (rugosite, R, "Rugosite")):
            if d:
                for z, v in d.items():
                    w = self.zone(z if isinstance(z, tuple) else (z,))
                    ref = A[self.zone(z if isinstance(z, tuple) else (z,)) > 0.9]
                    rel = np.clip(A - (np.median(ref) if len(ref) else 0), -0.12, 0.12)
                    A[:] = A * (1 - w) + np.clip(v + rel * (0.6 if suf == "Rugosite" else 0.3), 0, 1) * w
                nom = (nom_cartes or ident) + ("_Couteau" if couteau else "") + "_" + suf + ".png"
                ecrire(A, os.path.join(self.dos, nom)); cartes["metal" if suf == "Metal" else "rugosite"] = nom
        c, ok = self.peindre(zones)
        c = self.finir(c, ok, M)
        f = ident + ("_Couteau" if couteau else "") + "_Couleur.png"
        ecrire(c, os.path.join(self.dos, f)); cartes["couleur"] = f
        dep = "blender/couleurs/%s/" % os.path.basename(self.dos)
        fiche = dict(id=ident, base=self.base, nom="%s %s" % ({"WaterGun": "Water Gun"}.get(self.base, self.base), court), court=court, idee=idee,
                     matiere=matiere, lueur=lueur, pastille=list(pastille), corps=list(corps), crosse=list(crosse), detail=list(detail), accent=list(accent),
                     unis={k: (v if isinstance(v, dict) else dict(couleur=list(v))) for k, v in unis.items()},
                     textures={k: dep + cartes[k] for k in ("couleur", "metal", "rugosite") if k in cartes},
                     effets={k: list(v) for k, v in effets.items()})
        if sommets:
            fiche["sommets"] = sommets
        if lumieres:
            fiche["lumieres"] = {k: list(v) for k, v in lumieres.items()}
        self.fiches.append(fiche)
        print("  %s : %s" % (ident, ", ".join(cartes.values())))
        return fiche

    def livrer(self):
        with open(os.path.join(self.dos, "fiche_%s.json" % self.base), "w", encoding="utf-8") as f:
            json.dump(self.fiches, f, ensure_ascii=False, indent=1)


def fx(principal, clair, sombre, second):
    return dict(principal=principal, clair=clair, sombre=sombre, second=second)


# ------------------------------------------------------------------ texte (police cuite en image : OpenImageIO n'a pas FreeType ici)
_POL = {}


def texte(a, t, x, y, taille=20, c=(1, 1, 1)):
    if not _POL:
        _POL["m"] = json.load(open(os.path.join(ICI, "_outils", "police.json")))
    if taille not in _POL:
        _POL[taille] = lire(os.path.join(ICI, "_outils", "police_%d.png" % taille), 1)[..., 0]
    m, im = _POL["m"][str(taille)], _POL[taille]
    for ch in t:
        i = ord(ch) - 32
        if 0 <= i < 224:
            gx, gy = (i % 16) * m["cw"], (i // 16) * m["ch"]
            g = im[gy:gy + m["ch"], gx:gx + m["cw"]]
            xx = int(round(x)) - 2; h = min(g.shape[0], a.shape[0] - y); w = min(g.shape[1], a.shape[1] - xx)
            if h > 0 and w > 0 and xx >= 0:
                s = a[y:y + h, xx:xx + w]; s[:] = s * (1 - g[:h, :w, None]) + np.array(c, np.float32) * g[:h, :w, None]
            x += m["adv"][i]
    return a


FOND = (0.46, 0.47, 0.485)


def poser(a, f, x, y, w, h, fond=FOND):
    """pose un rendu (alpha) réduit dans la case"""
    b = oiio.ImageBuf(f)
    b = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, b.nchannels), filtername="lanczos3")
    p = b.get_pixels(oiio.FLOAT)
    p = p[..., :3] + np.array(fond, np.float32) * (1 - p[..., 3:]) if p.shape[2] == 4 else p
    a[y:y + h, x:x + w] = np.clip(p, 0, 1)


def rect(a, x, y, w, h, c):
    a[y:y + h, x:x + w] = np.asarray(c, np.float32) / 255
