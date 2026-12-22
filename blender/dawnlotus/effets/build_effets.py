# -*- coding: utf-8 -*-
"""
SIX SHOTS : objets d'effets du skin « DAWNLOTUS » (lotus géant en pétales, nénuphar, petit lotus, eau, onde, koï, libellule).
Contrat : docs/dawnlotus/CONTRAT_EFFETS.md. Livre Dawnlotus_Effets.fbx + fiche.json. Couleurs de sommet, aucune texture.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
puis verifier_effets.py (contrôles) et rendre_effets.py (images), qui relisent le FBX livré.

Méthode des pétales géants : chaque rang est dessiné DANS le bouton fermé (surface de révolution r(h), décalée en spirale
pour que chaque pétale passe d'un côté sur son voisin et de l'autre dessous), puis ramené dans le repère du contrat
(charnière à l'origine, monte vers +Z, face intérieure vers -Y). Remonté à l'inclinaison « ferme », le bouton est donc exact.
"""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix

D = r"C:\Users\User\Documents\SixShots\blender\dawnlotus\effets"
FBX = os.path.join(D, "Dawnlotus_Effets.fbx")
FICHE = os.path.join(D, "fiche.json")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
ATTR = "Couleur"

BUDGET = {"Petale_Ext": 260, "Petale_Mil": 240, "Petale_Int": 200, "Coeur_Lotus": 900, "Nenuphar": 220, "Petit_Lotus": 700,
          "Petale_Libre": 60, "Onde": 400, "Eau": 400, "Libellule_Corps": 420, "Libellule_Voile_AvG": 60,
          "Libellule_Voile_AvD": 60, "Libellule_Voile_ArG": 60, "Libellule_Voile_ArD": 60}

# ------------------------------------------------------------------ PALETTE (sRGB 0-255, direction artistique §4)
CREME, ROSE, MAGENTA = (255, 226, 228), (240, 128, 172), (214, 70, 134)
OR_ROSE, OR_MIEL, OR_CHAUD = (232, 172, 124), (226, 182, 96), (255, 200, 84)
JADE, JADE_BORD, PRUNE = (84, 158, 118), (150, 200, 140), (92, 48, 92)
ROSEE, EAU_SOMBRE = (170, 224, 236), (24, 86, 104)


def mel(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def fois(c, k):
    return tuple(max(0.0, min(255.0, v * k)) for v in c)


def degrade(t, *arrets):
    """arrets = (position, couleur) croissants ; interpolation adoucie entre deux arrêts."""
    if t <= arrets[0][0]:
        return arrets[0][1]
    for (p0, c0), (p1, c1) in zip(arrets, arrets[1:]):
        if t <= p1:
            k = (t - p0) / (p1 - p0)
            return mel(c0, c1, k * k * (3 - 2 * k))
    return arrets[-1][1]


def lin(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return pts[-1][1]


class Spline:
    """Courbe cubique naturelle (vectorielle) passant par les points, paramétrée par la longueur : S(t), t dans [0, 1]."""

    def __init__(self, pts, ts=None):
        self.p = [tuple(p) if hasattr(p, "__len__") else (p,) for p in pts]
        if ts is None:
            ts = [0.0]
            for a, b in zip(self.p, self.p[1:]):
                ts.append(ts[-1] + math.dist(a, b))
        self.t = [(x - ts[0]) / (ts[-1] - ts[0]) for x in ts]
        n, t = len(self.p), self.t
        self.m = []
        for d in range(len(self.p[0])):
            y = [p[d] for p in self.p]
            a, b, c, r = [0.0] * n, [1.0] * n, [0.0] * n, [0.0] * n
            for i in range(1, n - 1):
                h0, h1 = t[i] - t[i - 1], t[i + 1] - t[i]
                a[i], b[i], c[i] = h0, 2 * (h0 + h1), h1
                r[i] = 6 * ((y[i + 1] - y[i]) / h1 - (y[i] - y[i - 1]) / h0)
            for i in range(1, n):
                w = a[i] / b[i - 1]
                b[i] -= w * c[i - 1]
                r[i] -= w * r[i - 1]
            m = [0.0] * n
            m[-1] = r[-1] / b[-1]
            for i in range(n - 2, -1, -1):
                m[i] = (r[i] - c[i] * m[i + 1]) / b[i]
            self.m.append(m)

    def __call__(self, t):
        t = max(0.0, min(1.0, t))
        i = 0
        while i < len(self.t) - 2 and t > self.t[i + 1]:
            i += 1
        t0, t1 = self.t[i], self.t[i + 1]
        h = t1 - t0
        a, b = (t1 - t) / h, (t - t0) / h
        r = [a * self.p[i][d] + b * self.p[i + 1][d]
             + ((a ** 3 - a) * self.m[d][i] + (b ** 3 - b) * self.m[d][i + 1]) * h * h / 6 for d in range(len(self.p[0]))]
        return r[0] if len(r) == 1 else r


# ------------------------------------------------------------------ MAILLAGE (triangles, groupes de lissage, couleurs par coin)
class Mail:
    def __init__(self):
        self.v, self.f, self.g, self.c = [], [], [], []
        self.fusion = {}        # groupe -> poids des normales des autres groupes (tranches arrondies)
        self.impose = {}        # (sommet, groupe) -> normale analytique

    def pt(self, p):
        self.v.append(Vector(p))
        return len(self.v) - 1

    def tri(self, a, b, c, g, ca, cb=None, cc=None):
        if len({a, b, c}) < 3:
            return
        self.f.append((a, b, c))
        self.g.append(g)
        self.c.append((ca, cb or ca, cc or ca))

    def quad(self, a, b, c, d, g, ca, cb=None, cc=None, cd=None, diag=None):
        """Quadrilatère a-b-c-d coupé par sa diagonale la plus courte (ou celle demandée : 'ac' / 'bd')."""
        cb, cc, cd = cb or ca, cc or ca, cd or ca
        if diag == "ac" or (diag is None and (self.v[a] - self.v[c]).length <= (self.v[b] - self.v[d]).length + 1e-7):
            self.tri(a, b, c, g, ca, cb, cc)
            self.tri(a, c, d, g, ca, cc, cd)
        else:
            self.tri(a, b, d, g, ca, cb, cd)
            self.tri(b, c, d, g, cb, cc, cd)

    def eventail(self, ids, g, col):
        for i in range(1, len(ids) - 1):
            self.tri(ids[0], ids[i], ids[i + 1], g, col)

    def orienter(self):
        """Chaque coque fermée : faces vers l'extérieur (volume signé positif). Renvoie les défauts trouvés."""
        par = list(range(len(self.v)))

        def rac(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for a, b, c in self.f:
            par[rac(a)] = rac(b)
            par[rac(b)] = rac(c)
        vol = {}
        for a, b, c in self.f:
            r = rac(a)
            o = self.v[r]
            vol[r] = vol.get(r, 0.0) + (self.v[a] - o).dot((self.v[b] - o).cross(self.v[c] - o)) / 6
        for i, (a, b, c) in enumerate(self.f):
            if vol[rac(a)] < 0:
                self.f[i] = (a, c, b)
                ca, cb, cc = self.c[i]
                self.c[i] = (ca, cc, cb)
        dirige = {}
        for f in self.f:
            for i in range(3):
                e = (f[i], f[(i + 1) % 3])
                dirige[e] = dirige.get(e, 0) + 1
        ouverts = sum(1 for (a, b) in dirige if (b, a) not in dirige)
        doubles = sum(1 for n in dirige.values() if n > 1)
        return ouverts, doubles

    def normales(self):
        som = {}
        for f, g in zip(self.f, self.g):
            p = [self.v[i] for i in f]
            n = (p[1] - p[0]).cross(p[2] - p[0])
            if n.length < 1e-14:
                continue
            n.normalize()
            for k in range(3):
                u, w = p[(k + 1) % 3] - p[k], p[(k + 2) % 3] - p[k]
                ang = u.angle(w, 0.0)
                som[(f[k], g)] = som.get((f[k], g), Vector()) + n * ang
        nor = {k: (self.impose[k] if k in self.impose else (n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))))
               for k, n in som.items()}
        par_sommet = {}
        for (v, g), n in nor.items():
            par_sommet.setdefault(v, []).append((g, n))
        out = []
        for f, g in zip(self.f, self.g):
            for v in f:
                n = nor[(v, g)]
                if g in self.fusion:
                    s = n.copy()
                    for g2, n2 in par_sommet[v]:
                        if g2 != g:
                            s += n2 * self.fusion[g]
                    n = s.normalized() if s.length > 1e-9 else n
                out.append(n)
        return out

    def transformer(self, fn):
        self.v = [Vector(fn(p)) for p in self.v]

    def boite(self):
        return (Vector([min(p[i] for p in self.v) for i in range(3)]), Vector([max(p[i] for p in self.v) for i in range(3)]))

    def objet(self, nom):
        ouverts, doubles = self.orienter()
        nor = self.normales()
        me = bpy.data.meshes.new(nom)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        for p in me.polygons:
            p.use_smooth = True
        at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
        plat = []
        for tri in self.c:
            for c in tri:
                plat += [c[0] / 255.0, c[1] / 255.0, c[2] / 255.0, 1.0]
        at.data.foreach_set("color_srgb", plat)
        me.color_attributes.active_color = at
        me.color_attributes.render_color_index = 0
        me.normals_split_custom_set([tuple(n) for n in nor])
        me.materials.append(BLANC)
        o = bpy.data.objects.new(nom, me)
        bpy.context.scene.collection.objects.link(o)
        n = len(me.polygons)
        lim = BUDGET.get(nom)
        print("  %-22s %4d tri%s%s" % (nom, n, " / %d" % lim if lim else "",
                                       "" if not (ouverts or doubles) else "   ARETES ouvertes %d, doublées %d" % (ouverts, doubles)))
        if lim and n > lim:
            raise RuntimeError("%s : %d triangles (max %d)" % (nom, n, lim))
        return o


# ------------------------------------------------------------------ NAPPES (pétales, nageoires, ailes)
def petale(m, F, ts, nf, nb, tau, coul, tranche=True, pref="", pied=False):
    """Pétale fermé. F(t, u) -> (point du milieu, normale vers le DOS). ts = lignes (la dernière = pointe).
    nf / nb = colonnes de la face intérieure / du dos. tau(t, u) = épaisseur. coul(t, u, cote), cote = 'face'|'dos'|'bord'.
    tranche=True : bord d'épaisseur visible ; sinon les deux faces se rejoignent en lame. pied=True : base en pointe."""
    gf, gb, gt = pref + "face", pref + "dos", pref + "tranche"
    us_f = [-1 + 2 * i / nf for i in range(nf + 1)]
    us_b = [-1 + 2 * i / nb for i in range(nb + 1)]
    F_, B_ = [], []
    t_pied = ts[0]
    if pied:
        ts = ts[1:]
    for t in ts[:-1]:
        lf, lb = [], []
        for u in us_f:
            p, n = F(t, u)
            bord = abs(u) > 0.999
            lf.append(m.pt(p if (bord and not tranche) else p - n * tau(t, u) / 2))
        for u in us_b:
            p, n = F(t, u)
            bord = abs(u) > 0.999
            if bord and not tranche:
                lb.append(lf[0] if u < 0 else lf[-1])
            else:
                lb.append(m.pt(p + n * tau(t, u) / 2))
        F_.append(lf)
        B_.append(lb)
    tp = ts[-1]
    pointe = m.pt(F(tp, 0.0)[0])

    def nappe(lignes, us, g, cote, sens):
        for i in range(len(lignes) - 1):
            a, b = lignes[i], lignes[i + 1]
            for j in range(len(us) - 1):
                q = [(a[j], ts[i], us[j]), (a[j + 1], ts[i], us[j + 1]), (b[j + 1], ts[i + 1], us[j + 1]), (b[j], ts[i + 1], us[j])]
                if sens < 0:
                    q.reverse()
                m.quad(*[x[0] for x in q], g, *[coul(x[1], x[2], cote) for x in q])
        a = lignes[-1]
        for j in range(len(us) - 1):
            q = [(a[j], us[j]), (a[j + 1], us[j + 1])]
            if sens < 0:
                q.reverse()
            m.tri(q[0][0], q[1][0], pointe, g, coul(ts[-2], q[0][1], cote), coul(ts[-2], q[1][1], cote), coul(tp, 0.0, cote))
    nappe(F_, us_f, gf, "face", 1)
    nappe(B_, us_b, gb, "dos", -1)
    if pied:
        q = m.pt(F(t_pied, 0.0)[0])
        for lig, us, g, cote in ((F_[0], us_f, gf, "face"), (list(reversed(B_[0])), list(reversed(us_b)), gb, "dos")):
            for j in range(len(us) - 1):
                m.tri(lig[j + 1], lig[j], q, g, coul(ts[0], us[j + 1], cote), coul(ts[0], us[j], cote), coul(t_pied, 0.0, cote))
        return
    if tranche:
        m.fusion[gt] = 0.75
        for cote in (0, -1):
            for i in range(len(F_) - 1):
                a, b, c, d = F_[i][cote], F_[i + 1][cote], B_[i + 1][cote], B_[i][cote]
                u = -1.0 if cote == 0 else 1.0
                c0, c1 = coul(ts[i], u, "bord"), coul(ts[i + 1], u, "bord")
                if cote == 0:
                    m.quad(a, b, c, d, gt, c0, c1, c1, c0)
                else:
                    m.quad(d, c, b, a, gt, c0, c1, c1, c0)
            u = -1.0 if cote == 0 else 1.0
            c0, c1 = coul(ts[-2], u, "bord"), coul(tp, u, "bord")
            if cote == 0:
                m.tri(F_[-1][0], pointe, B_[-1][0], gt, c0, c1, c0)
            else:
                m.tri(B_[-1][-1], pointe, F_[-1][-1], gt, c0, c1, c0)
    # talon (fermé, caché sous le coeur)
    f0, b0 = F_[0], B_[0]
    c0 = coul(ts[0], 0.0, "dos")
    if nf == nb and tranche:
        for j in range(nf):
            m.quad(f0[j], b0[j], b0[j + 1], f0[j + 1], pref + "talon", c0)
    else:
        # bande entre les deux bases (nombre de colonnes différent)
        i = j = 0
        while i < nf or j < nb:
            if j >= nb or (i < nf and (i + 1) / nf <= (j + 1) / nb):
                m.tri(f0[i], b0[j], f0[i + 1], pref + "talon", c0)
                i += 1
            else:
                m.tri(f0[i], b0[j], b0[j + 1], pref + "talon", c0)
                j += 1


def nappe_fermee(m, P, nu, nv, tau, coul, pref=""):
    """Voile fin fermé (nageoire, aile) : grille nu x nv, les deux faces partagent leur bord. 4*nu*nv triangles.
    P(a, b) -> point ; tau(a, b) épaisseur ; coul(a, b, cote, i, j)."""
    e = 1e-3

    def nor(a, b):
        a0, a1, b0, b1 = max(0, a - e), min(1, a + e), max(0, b - e), min(1, b + e)
        n = (P(a1, b) - P(a0, b)).cross(P(a, b1) - P(a, b0))
        return n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
    A, B = [], []
    for i in range(nu + 1):
        la, lb = [], []
        for j in range(nv + 1):
            a, b = i / nu, j / nv
            p = P(a, b)
            if i in (0, nu) or j in (0, nv):
                k = m.pt(p)
                la.append(k)
                lb.append(k)
            else:
                n = nor(a, b) * tau(a, b) / 2
                la.append(m.pt(p + n))
                lb.append(m.pt(p - n))
        A.append(la)
        B.append(lb)
    for i in range(nu):
        for j in range(nv):
            co = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            coins = [x in (0, nu) and y in (0, nv) for x, y in co]      # aux coins, la diagonale part du coin
            dg = None if not any(coins) else ("ac" if coins[0] or coins[2] else "bd")
            m.quad(*[A[x][y] for x, y in co], pref + "A", *[coul(x / nu, y / nv, "A", i, j) for x, y in co], diag=dg)
            co.reverse()                                                # a-b-c-d devient d-c-b-a : diagonales échangées
            dg = {"ac": "bd", "bd": "ac", None: None}[dg]
            m.quad(*[B[x][y] for x, y in co], pref + "B", *[coul(x / nu, y / nv, "B", i, j) for x, y in co], diag=dg)


def tube(m, anneaux, cotes, coul, pref="", bouts=(True, True), pointe=None, talon=None):
    """anneaux = [(centre, rayon_x, rayon_z, tangente)] ; coul(i, k, haut) i = anneau, k = côté. pointe / talon = sommet final."""
    L = []
    for c, rx, rz, tg in anneaux:
        tg = Vector(tg).normalized()
        ex = tg.cross(Vector((0, 0, 1)))
        ex = ex.normalized() if ex.length > 1e-6 else Vector((1, 0, 0))
        ez = ex.cross(tg)
        L.append([m.pt(Vector(c) + ex * (rx * math.sin(2 * math.pi * k / cotes)) + ez * (rz * math.cos(2 * math.pi * k / cotes)))
                  for k in range(cotes)])
    for i in range(len(L) - 1):
        for k in range(cotes):
            j = (k + 1) % cotes
            m.quad(L[i][k], L[i][j], L[i + 1][j], L[i + 1][k], pref + "t",
                   coul(i, k, i), coul(i, j, i), coul(i + 1, j, i), coul(i + 1, k, i))
    n = len(L) - 1
    if pointe is not None:
        p = m.pt(pointe)
        for k in range(cotes):
            m.tri(L[n][k], L[n][(k + 1) % cotes], p, pref + "t", coul(n, k, n), coul(n, (k + 1) % cotes, n), coul(n + 1, k, n))
    else:
        m.eventail(L[n], pref + "bout1", coul(n, 0, n))
    if talon is not None:
        p = m.pt(talon)
        for k in range(cotes):
            m.tri(L[0][(k + 1) % cotes], L[0][k], p, pref + "t", coul(0, (k + 1) % cotes, 0), coul(0, k, 0), coul(-1, k, 0))
    else:
        m.eventail(list(reversed(L[0])), pref + "bout0", coul(0, 0, 0))
    return L


# ------------------------------------------------------------------ 1. LES TROIS RANGS DU LOTUS GÉANT
# courbe = profil (rayon, hauteur) du rang dans le BOUTON FERMÉ (repère du monde du lotus) ; largeur = demi-largeur (fraction du
# maximum) le long du pétale ; spirale = décalage du bord (un bord passe dessus, l'autre dessous).
RANGS = {
    "ext": dict(nom="Petale_Ext", nombre=8, decalage=0.0, largeur=0.55, spirale=0.026, ep=(0.026, 0.012), bandes=9, nf=6, nb=6,
                courbe=[(.300, 0), (.352, .12), (.375, .29), (.366, .49), (.322, .68), (.246, .840), (.150, .942), (.060, 1.008), (.000, 1.068)],
                demi=[(0, .44), (.10, .61), (.25, .86), (.42, .99), (.50, 1.0), (.60, .97), (.72, .84), (.82, .61), (.90, .36), (.955, .16), (1, 0)]),
    "mil": dict(nom="Petale_Mil", nombre=8, decalage=22.5, largeur=0.45, spirale=0.022, ep=(0.024, 0.011), bandes=10, nf=6, nb=4,
                courbe=[(.225, 0), (.290, .12), (.320, .29), (.311, .47), (.262, .64), (.180, .77), (.100, .850), (.055, .905), (.040, .960)],
                demi=[(0, .44), (.10, .61), (.25, .86), (.42, .99), (.52, 1.0), (.62, .96), (.74, .80), (.84, .55), (.91, .33), (.96, .15), (1, 0)]),
    "int": dict(nom="Petale_Int", nombre=6, decalage=0.0, largeur=0.34, spirale=0.012, ep=(0.020, 0.009), bandes=10, nf=4, nb=4,
                courbe=[(.165, 0), (.203, .10), (.222, .23), (.224, .35), (.212, .46), (.200, .53), (.198, .59)],
                demi=[(0, .50), (.12, .66), (.28, .88), (.45, 1.0), (.58, .97), (.72, .79), (.83, .54), (.91, .32), (.96, .15), (1, 0)]),
}
# inclinaisons conseillées (degrés depuis la verticale, + = vers l'extérieur) et relèvement des charnières (fraction de la
# hauteur du pétale extérieur). L'inclinaison « ferme » est calculée plus bas : c'est celle du dessin.
OUVERTURES = {
    "ext": dict(mi=28.0, ouvert=72.0),
    "mil": dict(mi=16.0, ouvert=53.0),
    "int": dict(mi=3.5, ouvert=38.0),
}
RELEVE = dict(ferme=0.0, mi=0.02, ouvert=0.08)
COEUR_Z = dict(ferme=0.0, mi=0.02, ouvert=0.085)
COEUR_ECH = 0.50


def couleur_geant(rang):
    dec = {"ext": 0.0, "mil": 0.03, "int": -0.04}[rang]

    def f(t, u, cote):
        au = abs(u)
        nerv = max(0.0, math.cos(au * (3 if cote == "face" and rang != "int" else 2) * math.pi)) * (1 - .35 * au)
        if cote == "face":       # intérieur : lumineux, crème qui remonte haut
            k = t + dec + 0.05 * au ** 2 + 0.045 * nerv
            c = degrade(k, (0.02, (255, 212, 184)), (0.14, (255, 224, 222)), (0.36, (253, 204, 216)), (0.62, (243, 142, 180)), (0.82, (230, 98, 152)), (1.0, MAGENTA))
            c = fois(c, 1.0 - 0.08 * nerv * (1 - t))
        elif cote == "dos":      # extérieur : plus soutenu, talon verdi
            k = t + dec + 0.10 * au ** 2 + 0.07 * nerv
            c = degrade(k, (0.0, (206, 212, 150)), (0.11, (250, 214, 208)), (0.34, (248, 176, 200)), (0.62, (236, 120, 166)), (0.84, (220, 80, 142)), (1.0, (196, 54, 122)))
            c = fois(c, 1.0 - 0.10 * nerv * (1 - 0.6 * t))
        else:                    # tranche : liseré clair qui détache chaque pétale
            c = degrade(t, (0.0, (252, 214, 200)), (0.45, (255, 206, 220)), (0.85, (250, 160, 196)), (1.0, MAGENTA))
        return c
    return f


def construire_rang(cle):
    R = RANGS[cle]
    brut = Spline(R["courbe"])
    r0, h0 = R["courbe"][0]
    rt, ht = R["courbe"][-1]
    if cle == "ext":            # normalise : corde du pétale extérieur = 1,0 (c'est l'unité de tout le lotus)
        R["k"] = 1.0 / math.hypot(rt - r0, ht - h0)
    k = R["k"] = RANGS["ext"]["k"]
    C = lambda t: Vector((brut(t)[0] * k, brut(t)[1] * k))
    rayon, corde = r0 * k, math.hypot(rt - r0, ht - h0) * k
    incl = math.atan2(rt - r0, ht - h0)
    demi = Spline([p[1] for p in R["demi"]], [p[0] for p in R["demi"]])
    S = lambda t: max(0.0, demi(t)) * R["largeur"] / 2 * corde
    co, si = math.cos(incl), math.sin(incl)
    rmax = max(C(i / 60)[0] for i in range(61))

    plein = [1.0]

    def F(t, u):
        c = C(t)
        d = C(min(1, t + 1e-3)) - C(max(0, t - 1e-3))
        d.normalize()
        n = Vector((d.y, -d.x))                                   # normale vers l'extérieur du bouton (rayon, hauteur)
        r = max(c.x, 1e-4)
        x_ = plein[0] * S(t) / r
        beta = math.asin(0.95 * x_ / (1 + x_ ** 6) ** (1 / 6)) * u        # plafonné en douceur près de la pointe
        off = R["spirale"] * u * min(1.0, r / rmax) * min(1.0, 0.35 + 2.2 * t)      # spirale
        off -= 0.007 * math.exp(-(u / 0.22) ** 2) * math.sin(math.pi * min(1, t * 1.05))   # gouttière de la nervure centrale
        off += 0.006 * math.sin(7.0 * t + 1.3) * abs(u) ** 3 * t   # bord à peine ondulé
        rho, haut = r + n.x * off, c.y + n.y * off
        dr, x = rho * math.cos(beta) - rayon, rho * math.sin(beta)
        pt = Vector((x, dr * co - haut * si, dr * si + haut * co)) / corde
        nr, nh = n.x * math.cos(beta), n.y
        no = Vector((n.x * math.sin(beta), nr * co - nh * si, nr * si + nh * co)).normalized()
        return pt, no
    e0, e1 = R["ep"]
    tau = lambda t, u: (e1 + (e0 - e1) * (1 - abs(u) ** 1.6) * (1 - 0.55 * t)) * (1.0 if t < 0.8 else max(0.35, (1.0 - t) / 0.2))
    for _ in range(12):                                          # largeur demandée par le contrat, au bord près
        reel = 2 * max(F(i / 200, 1)[0].x for i in range(200))
        plein[0] *= R["largeur"] / reel
    # lignes placées là où le bord et la nervure tournent le plus (silhouette ronde avec peu de triangles)
    n, cum, prec = 400, [0.0], None
    P0, P1 = [F(i / n, 0)[0] for i in range(n + 1)], [F(i / n, 1)[0] for i in range(n + 1)]
    for i in range(1, n + 1):
        d = 0.55 * ((P1[i] - P1[i - 1]).length + (P0[i] - P0[i - 1]).length) / 2
        if 1 < i < n - 4:
            for P, w in ((P1, .8), (P0, .5)):
                a, b = P[i] - P[i - 1], P[i - 1] - P[i - 2]
                d += w * min(.2, a.angle(b, 0.0))
        cum.append(cum[-1] + d)
    lignes, k_, avant = [], 0, int(.95 * n)                      # la dernière bande est réservée à la pointe, fine
    for j in range(R["bandes"]):
        while k_ < avant and cum[k_] < cum[avant] * j / (R["bandes"] - 1) - 1e-9:
            k_ += 1
        lignes.append(k_ / n)
    lignes[0] = 0.0
    lignes.append(1.0)
    print("   lignes", cle, lignes)
    m = Mail()
    petale(m, F, lignes, R["nf"], R["nb"], tau, couleur_geant(cle), tranche=True)
    zmax = max(p.z for p in m.v)
    m.transformer(lambda p: (p.x, p.y, p.z / zmax))              # hauteur 1,0 pile (écart < 1 %)
    m.objet(R["nom"])
    o = OUVERTURES[cle]
    return {"objet": R["nom"], "nombre": R["nombre"], "rayon_charnieres": round(rayon, 4), "echelle": round(corde, 4),
            "decalage_azimut_deg": R["decalage"],
            "inclinaison_deg": {"ferme": round(math.degrees(incl), 2), "mi": o["mi"], "ouvert": o["ouvert"]}}


# ------------------------------------------------------------------ 2. COEUR, NÉNUPHAR, PETIT LOTUS, PÉTALE LIBRE
def coeur_lotus():
    m = Mail()
    N = 16
    # pied évasé (il ferme le centre de la fleur ouverte), col, pomme, bord, dessus
    prof = [(.350, 0.0), (.180, .060), (.170, .140), (.240, .290), (.268, .360), (.248, .398), (.148, .418)]
    cols = [(255, 214, 190), (236, 188, 116), (200, 144, 74), (228, 178, 92), (255, 218, 128), (244, 206, 110), (236, 200, 100)]
    L = [[m.pt((r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), z)) for k in range(N)] for r, z in prof]
    for i in range(len(L) - 1):
        for k in range(N):
            j = (k + 1) % N
            m.quad(L[i][k], L[i][j], L[i + 1][j], L[i + 1][k], "corps", cols[i], cols[i], cols[i + 1], cols[i + 1])
    s = m.pt((0, 0, .424))
    for k in range(N):
        m.tri(L[-1][k], L[-1][(k + 1) % N], s, "corps", cols[-1], cols[-1], (228, 204, 104))
    m.eventail(list(reversed(L[0])), "fond", cols[0])
    # graines : 1 + 6 ; anneau sombre de l'alvéole (bord net), graine claire bombée dedans
    SOMBRE, BORD = (96, 50, 50), (182, 124, 66)
    for g in range(7):
        a, r = (0, 0) if g == 0 else (2 * math.pi * g / 6 + 0.2, .160)
        cx, cy = r * math.cos(a), r * math.sin(a)
        pente = 0 if g == 0 else .15
        ra = .056
        hz = lambda x, y: (.4245 if g == 0 else .4185) - pente * (math.hypot(x, y) - r)
        an = [2 * math.pi * q / 6 for q in range(6)]
        A = [m.pt((cx + ra * math.cos(b), cy + ra * math.sin(b), hz(cx + ra * math.cos(b), cy + ra * math.sin(b)) + .003)) for b in an]
        B = [m.pt((cx + ra * .66 * math.cos(b), cy + ra * .66 * math.sin(b), hz(cx + ra * .66 * math.cos(b), cy + ra * .66 * math.sin(b)) + .007)) for b in an]
        t = m.pt((cx, cy, hz(cx, cy) + .036))
        for q in range(6):
            w = (q + 1) % 6
            m.quad(A[q], A[w], B[w], B[q], "alveole", BORD, None, SOMBRE, SOMBRE)
            m.tri(B[q], B[w], t, "graine", (238, 200, 104), None, (255, 244, 186))
        m.eventail(list(reversed(A)), "fond", BORD)
    # étamines : deux couronnes, filet clair et anthère d'or
    def etamine(a, base, coude, bout, ep, teinte):
        ur, ut = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        pts = [ur * base[0] + Vector((0, 0, base[1])), ur * coude[0] + Vector((0, 0, coude[1])),
               ur * bout[0] + Vector((0, 0, bout[1]))]
        d = (pts[2] - pts[1]).normalized()
        anth = pts[1] + (pts[2] - pts[1]) * 0.66
        rings = []
        for p, e in ((pts[0], ep * .50), (pts[1], ep * .36), (anth, ep)):
            q = d.cross(ut).normalized()
            rings.append([m.pt(p + (ut * math.cos(b) + q * math.sin(b)) * e) for b in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)])
        t = m.pt(pts[2])
        cs = [(240, 190, 120), (255, 238, 196), teinte]
        for i in range(2):
            for k in range(3):
                j = (k + 1) % 3
                m.quad(rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k], "eta", cs[i], cs[i], cs[i + 1], cs[i + 1])
        for k in range(3):
            m.tri(rings[2][k], rings[2][(k + 1) % 3], t, "eta", teinte, teinte, (255, 226, 130))
        m.tri(rings[0][2], rings[0][1], rings[0][0], "fond", cs[0])
    for k in range(20):
        a = 2 * math.pi * (k + 0.10 * math.sin(k * 2.4)) / 20
        h = .022 * math.sin(k * 1.9)
        etamine(a, (.165, .075), (.352, .215), (.5 if k % 5 == 0 else .480 + .015 * math.sin(k * 3.1), .390 + h), .022, OR_CHAUD)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5 + 0.12 * math.sin(k * 1.7)) / 12
        h = .020 * math.sin(k * 2.3)
        etamine(a, (.168, .11), (.312, .310), (.392 + .012 * math.sin(k * 2.9), .500 + h), .022, (252, 184, 70))
    rm = max(math.hypot(p.x, p.y) for p in m.v)
    m.transformer(lambda p: (p.x * .5 / rm, p.y * .5 / rm, p.z))
    m.objet("Coeur_Lotus")


def nenuphar():
    m = Mail()
    N, fente = 26, math.radians(11)
    # fente ouverte vers -Y (l'avant)
    a0 = -math.pi / 2 + fente
    ang = [a0 + (2 * math.pi - 2 * fente) * k / N for k in range(N + 1)]
    zc = lambda r, a: .012 + .016 * r + .045 * max(0, (r - .72) / .28) ** 1.7 * (1 + .45 * math.sin(3 * a + .6) + .25 * math.sin(5 * a))
    rb = lambda a: 1.0 - .018 * (1 + math.sin(4 * a + 1.1)) / 2 - .010 * (1 + math.sin(9 * a)) / 2
    rayons = (.40, .78, 1.0)
    c_h, c_b = m.pt((0, 0, .013)), m.pt((0, 0, 0))
    H, B = [], []
    for i, r in enumerate(rayons):
        ligne = []
        for k, a in enumerate(ang):
            rr = r * (rb(a) if i == 2 else 1.0) * .5
            if k in (0, N):                       # lèvres de la fente adoucies au bord
                rr *= (1, 1, .955)[i]
            bosse = .0035 if (k % 2 == 1 and i < 2) else 0.0      # nervures à peine en relief
            ligne.append(m.pt((rr * math.cos(a), rr * math.sin(a), zc(r, a) + bosse)))
        H.append(ligne)
    B.append([m.pt((.78 * .5 * math.cos(a), .78 * .5 * math.sin(a), max(.004, zc(.78, a) - .016))) for a in ang])

    def col(i, k):
        nerv = k % 2 == 1
        if i < 0:
            return (190, 216, 140)
        base = [(70, 146, 110), JADE, (142, 194, 134)][i]
        return [(150, 200, 138), (118, 182, 126), (196, 214, 150)][i] if nerv else base
    for k in range(N):
        m.tri(c_h, H[0][k], H[0][k + 1], "dessus", col(-1, 0), col(0, k), col(0, k + 1))
        for i in range(2):
            m.quad(H[i][k], H[i + 1][k], H[i + 1][k + 1], H[i][k + 1], "dessus", col(i, k), col(i + 1, k), col(i + 1, k + 1), col(i, k + 1))
        c1, c2 = (120, 70, 96), (214, 120, 150)              # dessous prune rosé, visible au bord relevé
        m.tri(c_b, B[0][k + 1], B[0][k], "dessous", c1)
        m.quad(B[0][k], B[0][k + 1], H[2][k + 1], H[2][k], "dessous", c1, c1, c2, c2)
    for k, s in ((0, 1), (N, -1)):
        poly = [c_b, B[0][k], H[2][k], H[1][k], H[0][k], c_h]
        if s < 0:
            poly.reverse()
        # éventail depuis B (convexe vu de la fente)
        p = poly if s > 0 else [poly[-1]] + poly[:-1]
        for a, b, c in ((0, 1, 5), (1, 4, 5), (1, 3, 4), (1, 2, 3)):
            q = [c_b, B[0][k], H[2][k], H[1][k], H[0][k], c_h]
            t = (q[a], q[b], q[c]) if s > 0 else (q[a], q[c], q[b])
            m.tri(*t, "lisiere", (160, 190, 130))
    lo, hi = m.boite()
    m.transformer(lambda p: (p.x / (hi.x - lo.x), p.y / (hi.y - lo.y), p.z - lo.z))
    m.objet("Nenuphar")


def ligne_elevation(r0, z0, e0, e1, L, tip=0.0, n=60):
    """Ligne moyenne d'un petit pétale : l'élévation passe de e0 à e1 (degrés), la pointe se recourbe de tip."""
    pts, r, z = [(r0, z0)], r0, z0
    for i in range(n):
        t = (i + .5) / n
        e = math.radians(e0 + (e1 - e0) * t ** 1.1 - tip * max(0, (t - .78) / .22) ** 1.5)
        r += math.cos(e) * L / n
        z += math.sin(e) * L / n
        pts.append((r, z))
    return pts


def petit_lotus():
    m = Mail()

    def rang(nb, dec, r0, z0, e0, e1, L, w, creux, lignes, clair, vr, pref):
        for k in range(nb):
            a = 2 * math.pi * (k + dec) / nb
            v = math.sin(k * 2.7 + vr)
            C = ligne_elevation(r0, z0, e0 + 4 * v, e1 + 6 * v, L * (1 + .035 * math.sin(k * 1.9 + vr)), tip=34)
            ur, ut = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            demi = Spline([.30, .76, 1.0, .95, .62, .30, 0], [0, .20, .46, .64, .84, .94, 1])

            def F(t, u, C=C, ur=ur, ut=ut):
                x = min(t * 60, 59.999)
                i = int(x)
                f = x - i
                r = C[i][0] + (C[i + 1][0] - C[i][0]) * f
                z = C[i][1] + (C[i + 1][1] - C[i][1]) * f
                i2 = min(i, 58)
                tg = Vector((C[i2 + 1][0] - C[i2][0], C[i2 + 1][1] - C[i2][1])).normalized()
                s = max(0, demi(t)) * w / 2
                dedans = ur * -tg.y + Vector((0, 0, tg.x))        # vers le coeur / le ciel
                rel = creux * s * u * u + .010 * u
                p = ur * r + Vector((0, 0, z)) + ut * (s * u) + dedans * rel
                n = -(dedans - ut * (2 * creux * u)).normalized()
                return p, n

            def coul(t, u, cote):
                nerv = 1.0 if abs(u) < .1 else 0.0
                kk = t + clair + .08 * u * u + .06 * nerv
                if cote == "face":
                    c = degrade(kk, (0, (255, 206, 178)), (.20, (255, 222, 222)), (.46, (252, 194, 210)), (.72, ROSE), (1.0, MAGENTA))
                else:
                    c = degrade(kk, (0, (222, 196, 160)), (.22, (248, 188, 206)), (.58, (236, 120, 166)), (1.0, (200, 58, 126)))
                return c
            petale(m, F, lignes, 3, 3, lambda t, u: .016 * (1 - .6 * t), coul, tranche=False, pref="%s%d_" % (pref, k), pied=True)
    rang(8, 0.0, .030, .020, 4, 42, .50, .300, .55, (0, .20, .45, .68, .87, 1), 0.0, 0.0, "e")
    rang(6, 0.25, .030, .030, 34, 68, .40, .260, .60, (0, .30, .62, .85, 1), 0.03, 1.3, "i")
    # coeur d'or
    N = 8
    prof = [(.060, .02), (.098, .135), (.080, .158)]
    cc = [(200, 140, 70), (255, 214, 120), (236, 200, 100)]
    L = [[m.pt((r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), z)) for k in range(N)] for r, z in prof]
    for i in range(2):
        for k in range(N):
            j = (k + 1) % N
            m.quad(L[i][k], L[i][j], L[i + 1][j], L[i + 1][k], "coeur", cc[i], cc[i], cc[i + 1], cc[i + 1])
    s = m.pt((0, 0, .166))
    for k in range(N):
        m.tri(L[2][k], L[2][(k + 1) % N], s, "coeur", cc[2], cc[2], (206, 190, 92))
    m.eventail(list(reversed(L[0])), "fond", cc[0])
    for k in range(9):                                          # étamines : fuseaux à 3 côtés
        a = 2 * math.pi * k / 9 + .1 * math.sin(k * 2.1)
        ur, ut = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        h = .012 * math.sin(k * 2.6)
        p0, p1, p2 = ur * .070 + Vector((0, 0, .08)), ur * .145 + Vector((0, 0, .165 + h)), ur * .172 + Vector((0, 0, .205 + h))
        q = (p2 - p0).normalized().cross(ut)
        A = [m.pt(p1 + (ut * math.cos(b) + q * math.sin(b)) * .016) for b in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
        i0, i2 = m.pt(p0), m.pt(p2)
        for w in range(3):
            j = (w + 1) % 3
            m.tri(A[w], A[j], i2, "eta", OR_CHAUD, OR_CHAUD, (255, 230, 140))
            m.tri(A[j], A[w], i0, "eta", OR_CHAUD, OR_CHAUD, (255, 226, 170))
    lo, hi = m.boite()
    m.transformer(lambda p: (p.x / (hi.x - lo.x), p.y / (hi.y - lo.y), (p.z - lo.z) / (hi.x - lo.x)))
    m.objet("Petit_Lotus")


def petale_libre():
    """Un pétale tombé : long de 1,0 suivant Y (pointe vers -Y), posé à plat (face vers +Z), vrillé."""
    m = Mail()
    demi = Spline([.22, .72, 1.0, .97, .66, .30, 0], [0, .2, .46, .64, .85, .95, 1])

    def F(t, u):
        s = max(0, demi(t)) * .215
        vr = math.radians(-26 + 62 * t)                          # vrille
        y = .5 - t
        z = .13 * math.sin(math.pi * t) - .16 * t * t + .10 * t ** 4
        x = .055 * math.sin(math.pi * (t * 1.3 - .15))
        n0, l0 = Vector((-math.sin(vr), 0, math.cos(vr))), Vector((math.cos(vr), 0, math.sin(vr)))
        p = Vector((x, y, z)) + l0 * (s * u) + n0 * (.50 * s * u * u)
        return p, -(n0 - l0 * (1.0 * u)).normalized()

    def coul(t, u, cote):
        nerv = 1.0 if abs(u) < .1 else 0.0
        k = t + .10 * u * u + .06 * nerv
        if cote == "face":
            return degrade(k, (0, (255, 214, 196)), (.2, CREME), (.45, (250, 180, 204)), (.72, ROSE), (1, MAGENTA))
        return degrade(k, (0, (246, 196, 196)), (.3, (244, 150, 186)), (.65, (230, 104, 156)), (1, (198, 58, 124)))
    petale(m, F, (0, .13, .34, .56, .76, .91, 1), 3, 3, lambda t, u: .024 * (1 - .5 * t), coul, tranche=False, pied=True)
    lo, hi = m.boite()
    c, k = (lo + hi) / 2, 1.0 / (hi.y - lo.y)
    m.transformer(lambda p: (p - c) * k)
    m.objet("Petale_Libre")


# ------------------------------------------------------------------ 3. EAU ET ONDE
def onde():
    m = Mail()
    N = 64
    sec = [(1.0, 0.0), (.9825, .010), (.965, 0.0)]
    L = [[m.pt((r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), z)) for r, z in sec] for k in range(N)]
    ce, cr, ci = (240, 176, 160), (255, 236, 196), (246, 200, 150)
    for k in range(N):
        a, b = L[k], L[(k + 1) % N]
        m.quad(a[0], b[0], b[1], a[1], "haut", ce, ce, cr, cr)
        m.quad(a[1], b[1], b[2], a[2], "haut", cr, cr, ci, ci)
        m.quad(a[2], b[2], b[0], a[0], "bas", ci, ci, ce, ce)
    m.objet("Onde")


def eau():
    m = Mail()
    N = 44
    bord = lambda a: .955 + .020 * math.sin(3 * a + .4) + .014 * math.sin(5 * a + 2.0) + .011 * math.sin(8 * a + 1.1)
    bmax = max(bord(2 * math.pi * k / N) for k in range(N))
    rs = (.32, .68, .925, 1.0)

    def col(i, a):
        # reflets d'aube : deux nappes rose-or qui glissent sur l'eau sombre, puis la berge
        v = math.sin(2 * a + (i + 1) * 1.15 + .5)
        base = [(26, 92, 110), (28, 100, 116), (58, 118, 132), (238, 172, 146)][i]
        reflet = [(40, 110, 124), (84, 134, 144), (182, 152, 156), (255, 208, 156)][i]
        return mel(base, reflet, max(0.0, v) ** 1.5)
    z = lambda r: .02 * (1 - r ** 2.4)
    c = m.pt((0, 0, .02))
    L = []
    for i, r in enumerate(rs):
        L.append([m.pt((r * bord(a) / bmax * math.cos(a), r * bord(a) / bmax * math.sin(a), z(r) if i < 3 else 0.0))
                  for a in [2 * math.pi * k / N for k in range(N)]])
    an = [2 * math.pi * k / N for k in range(N)]
    for k in range(N):
        j = (k + 1) % N
        m.tri(c, L[0][k], L[0][j], "eau", EAU_SOMBRE, col(0, an[k]), col(0, an[j]))
        for i in range(3):
            m.quad(L[i][k], L[i + 1][k], L[i + 1][j], L[i][j], "eau", col(i, an[k]), col(i + 1, an[k]), col(i + 1, an[j]), col(i, an[j]))
    m.eventail(list(reversed(L[3])), "fond", EAU_SOMBRE)
    lo, hi = m.boite()
    m.transformer(lambda p: (p.x * 2 / (hi.x - lo.x), p.y * 2 / (hi.y - lo.y), p.z))
    m.objet("Eau")


# ------------------------------------------------------------------ 4. LA CARPE KOÏ
K_Y = [-.500, -.488, -.455, -.405, -.335, -.250, -.130, -.015, .080, .160, .215, .252]
K_A = [.012, .030, .053, .071, .084, .090, .086, .072, .052, .033, .020, .011]       # demi-largeur
K_H = [.010, .026, .047, .067, .087, .098, .100, .086, .064, .044, .035, .033]       # demi-hauteur côté dos
K_B = [.010, .024, .042, .058, .072, .082, .084, .072, .055, .040, .033, .031]       # demi-hauteur côté ventre
K_Z = [-.016, -.015, -.012, -.007, -.002, .000, .000, .000, .002, .004, .006, .007]
_kt = [(y - K_Y[0]) / (K_Y[-1] - K_Y[0]) for y in K_Y]
kA, kH, kB, kZ = (Spline(v, K_Y) for v in (K_A, K_H, K_B, K_Z))
kt = lambda y: (y - K_Y[0]) / (K_Y[-1] - K_Y[0])
JOINTS = {1: -.250, 2: -.015, 3: .160}
DOME = math.radians(32)          # la demi-sphère est suivie jusqu'à 32° (pli maxi 25°), puis fermée à plat, cachée


def k_pt(y, th):
    t = kt(y)
    s, c = math.sin(th), math.cos(th)
    return Vector((kA(t) * s, y, kZ(t) + (kH(t) if c > 0 else kB(t)) * c))


def k_nor(y, th):
    e = 2e-3
    a = k_pt(y, th + e) - k_pt(y, th - e)
    b = k_pt(min(K_Y[-1], y + e), th) - k_pt(max(K_Y[0], y - e), th)
    n = b.cross(a)
    n.normalize()
    r = Vector((math.sin(th), 0, math.cos(th)))
    return n if n.dot(r) > 0 else -n


def k_dome(yj, sens, al, th):
    """Bout en demi-sphère centré sur l'articulation : demi-axes = section du corps, profondeur = demi-largeur."""
    t = kt(yj)
    a, c0, c, s = kA(t), kZ(t), math.cos(th), math.sin(th)
    b = kH(t) if c > 0 else kB(t)
    # le dôme ARRIÈRE d'un tronçon est celui qu'on voit dans le pli ; celui de devant, plus grossier, reste dessous
    # le dôme reste sous le corps qui s'amincit quand la carpe est droite, et remonte à fleur du voisin quand elle se plie
    if sens > 0:
        k = lin(al, [(0, 1.0), (DOME / 2, 1.008), (DOME, 1.02)] if yj < -.2 else [(0, 1.0), (DOME / 2, .982), (DOME, 1.02)])
    else:
        k = 0.945
    ca, sa = math.cos(al) * k, math.sin(al) * k
    d = (a + kH(t)) / 2                      # profondeur moyenne : bon pli de côté (Z) comme de haut en bas (X)
    p = Vector((a * s * ca, yj + sens * d * sa, c0 + b * c * ca))
    n = Vector((s * ca / a, sens * sa / d, c * ca / b)).normalized()
    return p, n


def tache(y, th, yc, tc, ry, rt, p=0.0, q=0.0, inc=0.0):
    dth = (th - tc + math.pi) % (2 * math.pi) - math.pi
    a, b = (y - yc) / ry, dth / rt
    a, b = a * math.cos(inc) - b * math.sin(inc), a * math.sin(inc) + b * math.cos(inc)
    an = math.atan2(b, a)
    return 1 + .14 * math.sin(3 * an + p) + .07 * math.sin(5 * an + q) - math.hypot(a, b)


def union(*f):
    """Réunion adoucie de taches (pas d'angle rentrant ni d'éclat blanc entre deux taches voisines)."""
    return math.log(sum(math.exp(9 * v) for v in f)) / 9


# aucune tache ne traverse une articulation : le pli reste d'une seule couleur, sans raccord visible
def f_rouge(y, th):
    return union(tache(y, th, -.408, .04, .046, .85, 1.0, .4), tache(y, th, -.140, .28, .084, 1.35, .3, 1.2, .25),
                 tache(y, th, .088, -.28, .050, 1.25, 2.1, .2, -.25))


def f_rose(y, th):
    return union(tache(y, th, .052, -1.20, .040, .85, .5, 1.0), tache(y, th, -.300, -1.42, .034, .52, 1.6, .3),
                 tache(y, th, -.072, 1.50, .040, .62, 2.0, 1.4), tache(y, th, .203, .1, .024, 1.5, .2, .9))


K_BLANC_H, K_BLANC_C, K_BLANC_V = (250, 244, 240), (246, 230, 230), (230, 194, 204)


def k_col(cl, y, th):
    c = math.cos(th)
    if cl == 1:
        return mel((226, 60, 40), (246, 104, 62), max(0, 1 - 1.3 * max(0, f_rouge(y, th))) * .75 + .25 * (c < 0))
    if cl == 2:
        return mel((242, 120, 150), (250, 164, 180), .5 - .5 * c)
    b = mel(K_BLANC_C, K_BLANC_H, c) if c > 0 else mel(K_BLANC_C, K_BLANC_V, -c)
    return mel(b, (240, 172, 184), .50 * math.exp(-((y + .335) / .018) ** 2) * (1 - .75 * max(0, c)))     # ouïe rosée


def k_troncon(m, y0, y1, ys, N, nez=False, dome0=True, dome1=True, queue=False):
    """Corps d'un tronçon : grille (s, angle) découpée le long du contour des taches (bords nets), puis posée sur la surface."""
    lignes = []                                                  # ('d0', al) dôme avant, ('c', y) corps, ('d1', al) dôme arrière
    if dome0:
        lignes += [("d0", DOME)]
    lignes += [("c", y) for y in ys]
    if dome1:
        lignes += [("d1", DOME / 2), ("d1", DOME)]
    sig = []
    for typ, x in lignes:
        sig.append(y0 - x if typ == "d0" else y1 + x if typ == "d1" else x)
    P, ident, F = [], {}, []

    def ide(s, th):
        cle = (round(s, 6), round(th % (2 * math.pi), 6) % round(2 * math.pi, 6))
        if cle not in ident:
            ident[cle] = len(P)
            P.append((s, th))
        return ident[cle]
    ph = 0.0
    for i in range(len(sig) - 1):
        for k in range(N):
            t0, t1 = 2 * math.pi * k / N + ph, 2 * math.pi * (k + 1) / N + ph
            a, b, c, d = (sig[i], t0), (sig[i], t1), (sig[i + 1], t1), (sig[i + 1], t0)
            if (i + k) % 2:
                F += [([a, b, c], 0), ([a, c, d], 0)]
            else:
                F += [([a, b, d], 0), ([b, c, d], 0)]
    yc = lambda s: min(max(s, y0), y1)

    def couper(F, f, classe, seuil=.15):
        val, coupe = {}, {}
        for tri, cl in F:
            for s, th in tri:
                val.setdefault(ide(s, th), f(yc(s), th))
        # un sommet tout près du contour est posé dessus (pas d'éclat de triangle)
        for tri, cl in F:
            for i in range(3):
                p, q = tri[i], tri[(i + 1) % 3]
                a, b = ide(*p), ide(*q)
                va, vb = val[a], val[b]
                if va * vb < 0:
                    r = va / (va - vb)
                    if r < seuil:
                        coupe[a] = 1
                    elif r > 1 - seuil:
                        coupe[b] = 1
        for a in coupe:
            val[a] = 0.0

        def milieu(p, q):
            if ide(*p) > ide(*q):
                p, q = q, p
            lo, hi = 0.0, 1.0
            fp = f(yc(p[0]), p[1])
            g = lambda r: f(yc(p[0] + (q[0] - p[0]) * r), p[1] + (q[1] - p[1]) * r)
            for _ in range(24):
                r = (lo + hi) / 2
                if (g(r) > 0) == (fp > 0):
                    lo = r
                else:
                    hi = r
            r = min(max((lo + hi) / 2, .12), .88)
            return (p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r)
        out = []
        for tri, cl in F:
            v = [val[ide(*p)] for p in tri]
            if cl or not (min(v) < 0 < max(v)):
                s = sum(v)
                if cl == 0 and (max(v) > 0 or (max(v) == 0 == min(v) and f(sum(yc(p[0]) for p in tri) / 3, sum(p[1] for p in tri) / 3) > 0)):
                    cl = classe
                if not (min(v) < 0 < max(v)):
                    out.append((tri, cl))
                    continue
            z = [i for i in range(3) if v[i] == 0]
            if z:
                i = z[0]
                a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
                mi = milieu(b, c)
                vb = v[(i + 1) % 3]
                out += [([a, b, mi], cl or (classe if vb > 0 else 0)), ([a, mi, c], cl or (classe if vb < 0 else 0))]
            else:
                i = next(i for i in range(3) if v[i] * v[(i + 1) % 3] < 0 and v[i] * v[(i + 2) % 3] < 0)
                a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
                ab, ac = milieu(a, b), milieu(a, c)
                sa, sb = cl or (classe if v[i] > 0 else 0), cl or (classe if v[i] < 0 else 0)
                out += [([a, ab, ac], sa), ([ab, b, c], sb), ([ab, c, ac], sb)]
        return out
    F = couper(F, f_rouge, 1)
    F = couper(F, f_rose, 2)
    # pose sur la surface
    pos = {}

    def som(s, th):
        i = ide(s, th)
        if i not in pos:
            if s < y0 - 1e-7:
                p, n = k_dome(y0, -1, y0 - s, th)
            elif s > y1 + 1e-7:
                p, n = k_dome(y1, 1, s - y1, th)
            else:
                p, n = k_pt(s, th), k_nor(s, th)
            pos[i] = m.pt(p)
            m.impose[(pos[i], "corps")] = n
        return pos[i]
    bouts = {}
    for tri, cl in F:
        ids = [som(*p) for p in tri]
        m.tri(*ids, "corps", *[k_col(cl, yc(p[0]), p[1]) for p in tri])
        for i in range(3):
            p, q = tri[i], tri[(i + 1) % 3]
            for bout in (0, -1):
                if abs(p[0] - sig[bout]) < 1e-7 and abs(q[0] - sig[bout]) < 1e-7:
                    bouts.setdefault(bout, []).append((som(*p), som(*q), k_col(cl, yc(p[0]), p[1]), k_col(cl, yc(q[0]), q[1])))
    for bout, ar in bouts.items():
        if bout == 0 and nez:
            c = m.pt((0, K_Y[0], K_Z[0]))
            m.impose[(c, "corps")] = Vector((0, -1, 0))
            for a, b, ca, cb in ar:
                m.tri(b, a, c, "corps", cb, ca, (250, 206, 206))
            continue
        y, sens = (y0, -1) if bout == 0 else (y1, 1)
        if bout == -1 and queue:
            c = m.pt((0, y1 + .004, kZ(1.0)))
        else:
            t = kt(y)
            c = m.pt((0, y + sens * kA(t) * math.sin(DOME) * 1.05, kZ(t)))
        for a, b, ca, cb in ar:
            m.tri(b, a, c, "bout%d" % bout, cb, ca, ca)


def rayons_nageoire(c_racine, c_milieu, c_bout, force=.10):
    """Couleur d'une nageoire en voile : racine -> bout, un rayon sur deux plus soutenu."""
    def f(a, b, cote, i, j, nv=4):
        c = degrade(a, (0, c_racine), (.45, c_milieu), (1, c_bout))
        ray = round(b * nv) % 2
        return fois(c, 1 - force * ray * (1 - .3 * a))
    return f


K_VOILE = ((255, 226, 226), (252, 196, 208), (240, 140, 172))


def koi():
    N = 12
    # --- tête
    m = Mail()
    k_troncon(m, -.488, JOINTS[1], [-.488, -.455, -.405, -.335, JOINTS[1]], N, nez=True, dome0=False)
    for s in (1, -1):                                            # yeux : anneau d'or, pupille prune bombée
        y, th = -.432, s * 1.12
        p, n = k_pt(y, th), k_nor(y, th)
        u = n.cross(Vector((0, 1, 0))).normalized()
        w = n.cross(u)
        an = [(math.cos(2 * math.pi * k / 7), math.sin(2 * math.pi * k / 7)) for k in range(7)]
        A = [m.pt(p - n * .004 + (u * c + w * d) * .0142) for c, d in an]
        B = [m.pt(p + n * .0050 + (u * c + w * d) * .0108) for c, d in an]
        t = m.pt(p + n * .0092)
        for k in range(7):
            j = (k + 1) % 7
            m.quad(A[k], A[j], B[j], B[k], "oeil", (206, 140, 84), None, (238, 184, 104), (238, 184, 104))
            m.tri(B[k], B[j], t, "oeil", (44, 22, 46), None, (84, 46, 84))
        m.eventail(list(reversed(A)), "fond", (232, 176, 96))
    for s in (1, -1):                                            # barbillons
        b = k_pt(-.480, s * 2.05)
        q = [b + Vector((0, .006, .003)), b + Vector((s * .004, -.004, .002)), b + Vector((-s * .003, -.002, -.003))]
        q = [m.pt(x) for x in q]
        t = m.pt(b + Vector((s * .020, .016, -.030)))
        for k in range(3):
            m.tri(q[k], q[(k + 1) % 3], t, "barb", (252, 214, 200), None, (240, 150, 150))
        m.tri(q[2], q[1], q[0], "fond", (252, 214, 200))
    m.objet("Koi_Tete")

    # --- corps + dorsale en voile
    m = Mail()
    k_troncon(m, JOINTS[1], JOINTS[2], [JOINTS[1], -.200, -.145, -.085, JOINTS[2]], N)

    def dorsale(a, b):                                           # b : le long du dos, a : vers le haut
        y = -.196 + .172 * b
        z = k_pt(y, 0).z - .010
        h = .100 * lin(b, [(0, .52), (.2, 1.0), (.4, .86), (.6, .64), (.8, .46), (1, .30)])
        return Vector((.014 * a * a * math.sin(3.2 * b + .4), y + a * (.050 + .070 * b), z + a * h))
    cd = rayons_nageoire((255, 214, 204), (250, 176, 190), (236, 120, 158), .12)
    nappe_fermee(m, dorsale, 2, 5, lambda a, b: .010 * (1 - .7 * a), lambda a, b, c, i, j: cd(a, b, c, i, j, 5), "dor")
    m.objet("Koi_Corps")

    # --- hanche + ventrales et anale
    m = Mail()
    k_troncon(m, JOINTS[2], JOINTS[3], [JOINTS[2], .032, .075, .118, JOINTS[3]], N)
    for s in (1, -1):
        def ventrale(a, b, s=s):
            y0 = -.004 + .034 * b
            r = k_pt(y0, s * 2.45)
            an, L = math.radians(30 + 38 * b), lin(b, [(0, .098), (.5, .086), (1, .046)])
            return Vector((r.x * .92 + s * a * L * math.cos(an) * .72, y0 + a * L * math.sin(an), r.z + .006 - a * L * math.cos(an) * .70))
        cv = rayons_nageoire(*K_VOILE)
        nappe_fermee(m, ventrale, 2, 2, lambda a, b: .008 * (1 - .6 * a), lambda a, b, c, i, j: cv(a, b, c, i, j, 2), "ven%d" % s)

    def anale(a, b):
        y0 = .092 + .038 * b
        an, L = math.radians(34 + 34 * b), lin(b, [(0, .100), (.5, .080), (1, .042)])
        return Vector((.010 * a * a * math.sin(3 * b), y0 + a * L * math.sin(an), k_pt(y0, math.pi).z + .008 - a * L * math.cos(an)))
    ca = rayons_nageoire(*K_VOILE)
    nappe_fermee(m, anale, 2, 2, lambda a, b: .008 * (1 - .6 * a), lambda a, b, c, i, j: ca(a, b, c, i, j, 2), "ana")
    m.objet("Koi_Hanche")

    # --- queue en grand voile fourchu
    m = Mail()
    k_troncon(m, JOINTS[3], K_Y[-1], [JOINTS[3], .210, K_Y[-1]], N, dome1=False, queue=True)

    def caudale(a, b):
        v = 1 - 2 * b                                            # +1 lobe du haut, -1 lobe du bas
        ang = math.radians(54) * v
        L = lin(abs(v), [(0, .112), (.34, .150), (.67, .222), (1, .310)]) * (1.0 if v >= 0 else .90)
        cb = .55 * a * a                                         # chaque lobe se recourbe vers l'arrière, comme un voile
        y = .236 + a * L * math.cos(ang * (1 - cb))
        z = .007 + .024 * v * (1 - a) + a * L * math.sin(ang * (1 - cb)) * 1.02
        x = .060 * a * a * v + .016 * a * math.sin(6.0 * b)      # les deux lobes s'écartent : la queue se lit aussi du dessus
        return Vector((x, y, z))
    ymax = max(caudale(1, j / 6).y for j in range(7))
    kq = (.5 - .236) / (ymax - .236)
    cau = lambda a, b: Vector((caudale(a, b).x, .236 + (caudale(a, b).y - .236) * kq, caudale(a, b).z))

    def cq(a, b, c, i, j):
        base = degrade(a, (0, (255, 224, 222)), (.40, (252, 190, 200)), (1, (236, 116, 150)))
        ray = round(b * 6) % 2
        return fois(base, 1 - .11 * ray)
    nappe_fermee(m, cau, 4, 6, lambda a, b: .012 * (1 - .7 * a), cq, "cau")
    m.objet("Koi_Queue")

    # --- pectorales en grand voile
    for s, nom in ((1, "Koi_Voile_G"), (-1, "Koi_Voile_D")):
        m = Mail()

        def pect(a, b, s=s):
            r = k_pt(-.288 + .036 * b, s * 1.98)
            ang = math.radians(12 + 66 * b)                      # éventail : du bord d'attaque vers l'arrière
            L = lin(b, [(0, .276), (.2, .262), (.4, .222), (.6, .172), (.8, .126), (1, .080)])
            ang += math.radians(30) * a * a * (1 - .4 * b)       # le voile traîne derrière la nage
            z = r.z + .004 - .056 * a + .034 * a * a + .012 * math.sin(math.pi * 2 * b) * a
            return Vector((s * (abs(r.x) * .90 + a * L * math.cos(ang)), r.y + a * L * math.sin(ang), z))
        cp = rayons_nageoire((255, 232, 230), (252, 200, 210), (240, 136, 168), .10)
        nappe_fermee(m, pect, 4, 5, lambda a, b: .009 * (1 - .7 * a), lambda a, b, c, i, j: cp(a, b, c, i, j, 5), "pec")
        m.objet(nom)
    return {j: (0.0, y, kZ(kt(y))) for j, y in JOINTS.items()}


# ------------------------------------------------------------------ 5. LA LIBELLULE (posée : ses pattes touchent l'origine)
LIB_CHARN = {"AvG": (.020, -.020, .157), "AvD": (-.020, -.020, .157), "ArG": (.018, .030, .152), "ArD": (-.018, .030, .152)}


def libellule():
    m = Mail()
    TURQ, TURQ_S, TURQ_C = (24, 134, 150), (16, 84, 106), (96, 206, 206)
    # thorax : bossu, bandes d'or
    th = [(-.076, .018, .017, .118), (-.048, .036, .036, .122), (-.005, .044, .045, .124), (.040, .036, .036, .124), (.072, .023, .022, .124)]
    ct = [OR_ROSE, TURQ, (250, 190, 104), TURQ, OR_ROSE]

    def cth(i, k, _):
        i = max(0, min(4, i))
        haut = math.cos(2 * math.pi * k / 8)
        return mel(fois(ct[i], .72), mel(ct[i], (255, 240, 210), .15), .5 + .5 * haut)
    tube(m, [((0, y, z), a, b, (0, 1, 0)) for y, a, b, z in th], 8, cth, "tho")
    # tête et grands yeux
    tube(m, [((0, -.128, .114), .017, .017, (0, 1, 0)), ((0, -.106, .118), .026, .024, (0, 1, 0)), ((0, -.082, .120), .015, .015, (0, 1, 0))],
         6, lambda i, k, _: (246, 200, 130), "tet", pointe=(0, -.070, .12), talon=(0, -.150, .109))
    for s in (1, -1):
        c, d = Vector((s * .0235, -.113, .127)), Vector((s * .75, -.42, .50)).normalized()
        u = d.cross(Vector((0, 0, 1))).normalized()
        w = d.cross(u)
        an = [2 * math.pi * k / 8 for k in range(8)]
        r = .0265
        R0 = [m.pt(c - d * r * .35 + (u * math.cos(a) + w * math.sin(a)) * r * .94) for a in an]
        R1 = [m.pt(c + d * r * .38 + (u * math.cos(a) + w * math.sin(a)) * r * .92) for a in an]
        t = m.pt(c + d * r)
        for k in range(8):
            j = (k + 1) % 8
            m.quad(R0[k], R0[j], R1[j], R1[k], "oeil", (150, 40, 100), None, (226, 84, 146), (226, 84, 146))
            m.tri(R1[k], R1[j], t, "oeil", (226, 84, 146), None, (255, 186, 214))
        m.eventail(list(reversed(R0)), "fond", (150, 40, 100))
    # abdomen : 8 segments turquoise cerclés d'or, fin, léger S, terminé en massue
    axe = Spline([(.060, .124), (.25, .131), (.45, .127), (.65, .112), (.835, .090)])
    ray = Spline([.0225, .0215, .0165, .0150, .0165, .0215, .0225, .0130], [0, .10, .28, .48, .64, .78, .88, 1.0])
    ts = [0.0]                                                   # 7 segments : corps turquoise, puis bague d'or fine et nette
    for i in range(7):
        ts += [(i + .80) / 7, (i + 1) / 7]
    an = []
    for i, t in enumerate(ts):
        y, z = axe(t)
        y1, z1 = axe(min(1, t + .01))
        y0, z0 = axe(max(0, t - .01))
        gros = 1.10 if i % 2 == 1 else 1.0
        an.append(((0, y, z), ray(t) * gros, ray(t) * .95 * gros, (0, y1 - y0, z1 - z0)))

    def cab(i, k, bande):
        haut = .5 + .5 * math.cos(2 * math.pi * k / 6)
        if i >= len(ts) or bande % 2 == 1:                       # bague
            return mel((176, 112, 74), (255, 208, 128), haut)
        return mel(TURQ_S, TURQ_C, haut * (.75 if i % 2 == 0 else 1.0))
    tube(m, an, 6, cab, "abd", pointe=(0, .850, .088))
    # six pattes repliées sous le thorax, bouts à z = 0
    for s in (1, -1):
        for y0, y1, x1 in ((-.045, -.080, .060), (-.012, -.012, .078), (.022, .062, .066)):
            a, b, c = Vector((s * .016, y0, .098)), Vector((s * x1 * .92, (y0 + y1) / 2, .070)), Vector((s * x1, y1, 0))
            def anneau(p, d, e):
                u = d.cross(Vector((0, 1, 0))).normalized()
                w = d.cross(u).normalized()
                return [m.pt(p + (u * math.cos(q) + w * math.sin(q)) * e) for q in (0, 2 * math.pi / 3, 4 * math.pi / 3)]
            A, B, C = anneau(a, b - a, .0062), anneau(b, c - a, .0052), m.pt(c)
            for k in range(3):
                j = (k + 1) % 3
                m.quad(A[k], A[j], B[j], B[k], "pat", (128, 70, 84), None, (206, 140, 96), (206, 140, 96))
                m.tri(B[k], B[j], C, "pat", (206, 140, 96), None, (120, 64, 84))
            m.tri(A[2], A[1], A[0], "fond", (128, 70, 84))
    lo, hi = m.boite()
    print("     libellule y %.3f .. %.3f, z %.3f .. %.3f" % (lo.y, hi.y, lo.z, hi.z))
    m.objet("Libellule_Corps")

    # ailes à plat ; bord d'attaque = -Y
    av = [(0, -.006, .010), (.12, -.018, .032), (.32, -.026, .066), (.55, -.030, .080), (.78, -.027, .072), (.93, -.014, .050), (1.0, .006, .030)]
    ar = [(0, -.006, .016), (.12, -.016, .080), (.32, -.022, .116), (.55, -.024, .106), (.78, -.020, .080), (.93, -.008, .053), (1.0, .012, .034)]
    for nom, (hx, hy, hz) in LIB_CHARN.items():
        s = 1 if nom.endswith("G") else -1
        prof, L, fl = (av, .560, -.10) if nom.startswith("Av") else (ar, .525, .12)
        lead = Spline([p[1] for p in prof], [p[0] for p in prof])
        trail = Spline([p[2] for p in prof], [p[0] for p in prof])
        m = Mail()

        def aile(a, b, s=s, hx=hx, hy=hy, hz=hz, L=L, fl=fl, lead=lead, trail=trail):
            a2 = a ** .92
            y = lead(a2) + (trail(a2) - lead(a2)) * (0, .24, 1)[round(b * 2)] if b in (0, .5, 1) else lead(a2) + (trail(a2) - lead(a2)) * b
            pli = -.0035 * math.sin(math.pi * b) * math.sin(math.pi * min(1, a + .08))
            return Vector((hx + s * a2 * L, hy + y + fl * a2 * L, hz + pli))
        nu = 7

        def cw(a, b, cote, i, j):
            if j == 0 and i == 5:
                return (222, 84, 146)                           # ptérostigma magenta
            bord = (214, 138, 92) if b == 0 else ((250, 206, 222) if b == 1 else (214, 240, 246))
            c = mel(bord, (246, 196, 214), .55 * max(0, a - .55) / .45)
            c = fois(c, 1 - .09 * (round(a * nu) % 2)) if b > 0 else c
            return mel((236, 180, 130), c, min(1, a * 5))
        nappe_fermee(m, aile, nu, 2, lambda a, b: .0045, cw, "ai")
        m.objet("Libellule_Voile_" + nom)


# ------------------------------------------------------------------ REPÈRES, FICHE, EXPORT
def repere(nom, pos):
    c = .005
    s = [(-c, -c, -c), (c, -c, -c), (c, c, -c), (-c, c, -c), (-c, -c, c), (c, -c, c), (c, c, c), (-c, c, c)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    tri = [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    me = bpy.data.meshes.new("Marqueur_" + nom)
    me.from_pydata([tuple(Vector(p) + Vector(pos)) for p in s], [], tri)
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [1.0, 0.0, 1.0, 1.0] * (3 * len(tri)))
    me.materials.append(BLANC)
    o = bpy.data.objects.new("Marqueur_" + nom, me)
    bpy.context.scene.collection.objects.link(o)


def fiche(rangs, joints):
    objs = {}
    for o in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        co = [v.co for v in o.data.vertices]
        objs[o.name] = {"min": [round(min(c[i] for c in co), 4) for i in range(3)], "max": [round(max(c[i] for c in co), 4) for i in range(3)],
                        "triangles": len(o.data.polygons)}
    tot = {"Koi (tout)": sum(v["triangles"] for k, v in objs.items() if k.startswith("Koi_") and "Voile" not in k),
           "Koi_Voile (les 2)": sum(v["triangles"] for k, v in objs.items() if k.startswith("Koi_Voile"))}
    if tot["Koi (tout)"] > 1100 or tot["Koi_Voile (les 2)"] > 160:
        raise RuntimeError("koï hors budget : %s" % tot)
    coeur = {"objet": "Coeur_Lotus", "echelle": COEUR_ECH, "z": COEUR_Z}
    d = {
        "repere": "Blender : +Z haut, -Y avant, metres. Objets superposes a l'origine, pivot = origine (sauf la carpe : milieu a l'origine).",
        "objets": objs, "totaux": tot,
        "lotus": {
            "unite": "tout est en fraction de la HAUTEUR DU PETALE EXTERIEUR (petale de 7 studs : multiplier par 7)",
            "pose_d_un_petale": "pour l'azimut A (deg) : echelle(rang), puis rotation de l'inclinaison autour de l'axe X local (la pointe "
                                "part vers +Y local = vers l'exterieur si l'angle est positif, vers le centre s'il est negatif), puis rotation "
                                "autour de Z pour que +Y local pointe vers l'exterieur a l'azimut A, puis translation de rayon_charnieres vers "
                                "l'exterieur et de releve_charnieres vers le haut. A = decalage_azimut_deg + 360 * i / nombre.",
            "releve_charnieres": RELEVE, "rangs": rangs, "coeur": coeur},
        "koi": {"articulations": {"Marqueur_Koi_%d" % j: [round(x, 4) for x in p] for j, p in joints.items()},
                "charniere_voile_G": [round(x, 4) for x in k_pt(-.268, 1.98)], "charniere_voile_D": [round(x, 4) for x in k_pt(-.268, -1.98)],
                "pli_maxi_deg": 25},
        "libellule": {"pivot": "l'origine est le point de contact des pattes ; tete vers -Y",
                      "charnieres": {"Marqueur_Libellule_" + k: list(v) for k, v in LIB_CHARN.items()}},
        "petale_libre": "long de 1,0 suivant Y, pointe vers -Y, face interieure vers +Z",
    }
    with open(FICHE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def main():
    global BLANC
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.unit_settings.scale_length = 1.0
    BLANC = bpy.data.materials.new("Dawnlotus_Blanc")
    BLANC.use_nodes = True
    b = next(n for n in BLANC.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = 0.5
    print("DAWNLOTUS : objets d'effets")
    rangs = {k: construire_rang(k) for k in ("ext", "mil", "int")}
    coeur_lotus()
    nenuphar()
    petit_lotus()
    petale_libre()
    onde()
    eau()
    joints = koi()
    libellule()
    repere("Origine", (0, 0, 0))
    repere("Haut", (0, 0, 1))
    repere("Avant", (0, -1, 0))
    for j, p in joints.items():
        repere("Koi_%d" % j, p)
    for k, p in LIB_CHARN.items():
        repere("Libellule_" + k, p)
    fiche(rangs, joints)
    # témoins : quelques coins par objet (position, couleur, normale), comparés après réimport par verifier_effets.py
    tem = {}
    for o in bpy.context.scene.objects:
        me = o.data
        at, n = me.color_attributes[ATTR], len(me.loops)
        tem[o.name] = [[i, [round(x, 5) for x in me.vertices[me.loops[i].vertex_index].co], [round(c * 255) for c in at.data[i].color_srgb[:3]],
                        [round(x, 4) for x in me.corner_normals[i].vector]] for i in sorted({int(k * (n - 1) / 23) for k in range(24)})]
    with open(os.path.join(D, "temoins.json"), "w", encoding="utf-8") as f:
        json.dump(tem, f)
    # export avec la fonction commune du dépôt (mêmes réglages que tous les autres FBX ; couleurs SRGB = défaut de l'exporteur)
    pr = bpy.ops.export_scene.fbx.get_rna_type().properties["colors_type"].default
    assert pr == "SRGB", "l'exporteur n'écrit plus les couleurs en sRGB par défaut : " + pr
    B = {"__name__": "commun_basique"}
    exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
    B["exporter_fbx"]({o.name: o for o in bpy.context.scene.objects}, FBX)


main()
