# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BLACKTHORN (EPIC) : LE MODÈLE. Grand Bowie en acier noirci, dos denté, manche de micarta boulonné.
Commande : docs/skins_v3/DIRECTION_ARTISTIQUE.md §0, §2. Formes : formes_blackthorn.py (relevé au pixel). Méthode : celle du SWITCHBACK.

  bash blender/bundles/lancer_blender.sh <ici>/build_blackthorn.py [-- etapes]
  étapes : modele (pièces, atlas, FBX, fiche.json, verification.txt) ; cuire (ombres et arêtes -> _cache/) ; rien = les deux.
  La peinture : python -I -B peindre_blackthorn.py. Les rendus : rendre_blackthorn.py. Sans Blender : sans_blender.py puis apercu.py.

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud.
Les formes et la peinture sont écrites dans le repère de la photo (tranchant en bas) ; l'export fait un demi-tour autour de la ligne prise -> pointe
(formes_blackthorn.finale). Les repères Marqueur_ ne bougent pas.
Chaque pièce est faite de volumes FERMÉS ; la lame (plat, biseau, contre-tranchant, dents, talon) est UN SEUL maillage soudé.
On modèle la moitié tournée vers l'oeil (x < 0) ; l'autre est son miroir et relit les mêmes textures.
"""
import bpy, os, sys, math, time, collections
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_blackthorn as F
Z = np.array
FBX = os.path.join(ICI, "Knife_Blackthorn.fbx")
CACHE = os.path.join(ICI, "_cache")
RES = 2048
PIECES = ["Teinte_Lame", "Corps_Garde", "Corps_Manche", "Corps_Boulons", "Corps_Pommeau"]      # (ordre lu par la peinture)
GROUPES = {"Pivot": PIECES}                          # aucune pièce mobile : tout le couteau tourne dans la main
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *F.BOUT), "AxePivot": (0, 0, 0)}
# matières (numéro lu par la peinture)
LAME, NOIR, MICARTA, SOIE, BOULON = range(5)


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ MAILLE : faces avec normales écrites à la main, et leur dessin dans l'atlas
PL = {}                                             # dessin -> [min u, min v, max u, max v, densité]
_vol = [0]


class Maille:
    def __init__(s):
        s.f = []                                    # (points, normales, uv locaux, dessin, matière, copie)

    def face(s, pts, nrm, uvs, pl, mat, dens=1.0, copie=False):
        q = [(Z(p, float), Z(n, float), (float(u[0]), float(u[1]))) for p, n, u in zip(pts, nrm, uvs)]
        q = [c for i, c in enumerate(q) if np.abs(c[0] - q[i - 1][0]).max() > 2e-6]
        if len(q) < 3:
            return
        g = sum((np.cross(q[i][0] - q[0][0], q[i + 1][0] - q[0][0]) for i in range(1, len(q) - 1)), np.zeros(3))
        if np.linalg.norm(g) < 1e-13:
            return
        if g @ sum(c[1] for c in q) < 0:
            q = q[::-1]
        if not copie:
            a = PL.setdefault(pl, [9e9, 9e9, -9e9, -9e9, dens])
            for c in q:
                a[0], a[1], a[2], a[3] = min(a[0], c[2][0]), min(a[1], c[2][1]), max(a[2], c[2][0]), max(a[3], c[2][1])
        s.f.append(([tuple(c[0]) for c in q], [tuple(norme(c[1])) for c in q], [c[2] for c in q], pl, mat, copie))

    def bande(s, A, B, NA, NB, UA, UB, pl, mat, ferme=True, dens=1.0, copie=False):
        n = len(A)
        for i in range(n if ferme else n - 1):
            j, k = (i + 1) % n, i + 1                # (les uv d'une bande déroulée ont un point de plus)
            ua, ub = UA[k % len(UA)], UB[k % len(UB)]
            s.face([A[i], A[j], B[j], B[i]], [NA[i], NA[j], NB[j], NB[i]], [UA[i], ua, ub, UB[i]], pl, mat, dens, copie)

    def facettes(s, A, B, n, UA, UB, pl, mat, dens=1.0, copie=False):
        """bande fermée à facettes nettes ; n(i) = la normale de la facette i"""
        for i in range(len(A)):
            j, k = (i + 1) % len(A), i + 1
            s.face([A[i], A[j], B[j], B[i]], [n(i)] * 4, [UA[i], UA[k % len(UA)], UB[k % len(UB)], UB[i]], pl, mat, dens, copie)

    def pleine(s, boucles, n, uvs, pl, mat, dens=1.0, copie=False):
        """face plane (dans le plan y, z) à trous"""
        P, U = [p for b in boucles for p in b], [u for b in uvs for u in b]
        for t in tessellate_polygon([[Vector((p[1], p[2], 0)) for p in b] for b in boucles]):
            s.face([P[i] for i in t], [n] * 3, [U[i] for i in t], pl, mat, dens, copie)

    def miroir(s, debut=0):
        for (P, N, U, pl, m, c) in s.f[debut:]:
            s.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], [(-n[0], n[1], n[2]) for n in N][::-1], U[::-1], pl, m, True))


def cache(n):
    return [(0.001 * (i % 2), 0.001 * (i // 2 % 2)) for i in range(n)]


def longueurs(P):
    return np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(P, -1, 0) - P).T))])


cercle = lambda c, r, n, dep=0.0: Z([(c[0] + r * math.cos(dep + 2 * math.pi * i / n), c[1] + r * math.sin(dep + 2 * math.pi * i / n)) for i in range(n)])
TILT = (32, 58)                                     # un chanfrein : facette presque plate, à peine arrondie (elle accroche un trait de lumière)


def incline(m, a):
    """normale entre le dessus (-1, 0, 0) et le côté m, a degrés"""
    a = math.radians(a)
    return Z([-math.cos(a), *(Z(m) * math.sin(a))])


def _doux(C, k, seuil=0.80):
    a, b = C[k] - C[k - 1], C[(k + 1) % len(C)] - C[k]
    return (a @ b) / (np.hypot(*a) * np.hypot(*b) + 1e-12) > seuil


def ou(C, p):
    """le point du contour posé exactement en p"""
    d = np.hypot(*(C - Z(p)).T)
    i = int(np.argmin(d))
    assert d[i] < 1e-6, (p, d[i])
    return i


# ------------------------------------------------------------------ LA LAME
HE, HC, HD = 0.0060, 0.0085, 0.0120                  # demi-épaisseur au bord : biseau, contre-tranchant, pic des dents


def lame(M):
    C, zone = F.contour_lame()
    n = len(C)
    T, bis, con = F.epaisseur, F.arete_biseau, F.arete_contre
    fin = F.BISEAU[-1]
    meule = F.fonction(F.MEULE[1:3])

    def h_bis(y, z, net=True):
        a, b = bis(y), F.fil(np.minimum(y, F.FIL[-1][0]))
        t = (z - a) / np.maximum(b - a, 2e-3)
        t = np.clip(t, 0, 1) if net else t
        return T(y) * (1 - t) + np.minimum(HE, 0.6 * T(y)) * t

    def h_con(y, z, net=True):
        a = np.where(np.asarray(y) < F.JOINT[0], bis(y), con(y))
        b = F.haut_clip(y)
        t = (a - z) / np.maximum(a - b, 2.5e-3)
        t = np.clip(t, 0, 1) if net else t
        return T(y) * (1 - t) + np.minimum(HC, 0.6 * T(y)) * t

    def h_meule(y, z, net=True):
        t = (meule(y) - z) / 0.050
        t = np.clip(t, 0, 1) if net else t
        return T(y) * (1 - t) + HD * t

    def h_gorge(s):
        return lambda y, z, net=True: T(y) - F.P_GORGE * (1 - (np.clip(s * (z - F.gorge(y)) / F.L_GORGE, 0, 1) if net else s * (z - F.gorge(y)) / F.L_GORGE))
    HAUT = {"plat": lambda y, z, net=True: T(y), "bis": h_bis, "contre": h_con, "meule": h_meule, "gorge_h": h_gorge(-1), "gorge_b": h_gorge(1)}

    # --- l'anneau intérieur : chanfrein de largeur variable
    _, mn = F.decaler(C, 0.0)
    larg = np.select([zone == 0, zone == 1, zone == 2, zone == 3, zone == 4, zone == 5], [0.0105, 0.0055, 0.0030, 0.0055, 0.0055, 0.0030])
    local = np.array([min(abs(float(F.fil(y)) - float(F.haut_clip(y))), 1) if y < -1.9 else 1 for y in C[:, 0]])
    larg = np.minimum(larg, 0.16 * local)
    dc = np.minimum.reduce([F.distance(C, L_, False) for L_ in (F.CONTRE[1], F.CONTRE[0], F.BISEAU[:3])])
    larg = np.where(zone == 4, np.minimum(larg, np.maximum(0.34 * dc, 0.0010)), larg)      # le contre-tranchant finit en coin : l'anneau reste de son côté
    i_pic, i_m0, i_m1 = ou(C, F.CONTRE[1][-1]), ou(C, F.MEULE[0]), ou(C, F.MEULE[-1])
    larg[0], larg[i_pic] = 0.0006, 0.0016
    I, _ = F.decaler(C, -larg)
    pts, aretes = [tuple(p) for p in I], [(i, (i + 1) % n) for i in range(n)]

    def ligne(P, debut=None, fin_=None):
        ids = [] if debut is None else [debut]
        for p in P:
            pts.append(tuple(p)); ids.append(len(pts) - 1)
        if fin_ is not None:
            ids.append(fin_)
        aretes.extend(zip(ids, ids[1:]))
        return ids
    yb = np.concatenate([np.linspace(-2.262, F.JOINT[0], 5), np.linspace(F.JOINT[0], -1.70, 13)[1:], np.linspace(-1.70, fin[0], 15)[1:]])
    lb = ligne(np.stack([yb, bis(yb)], 1), 0)
    i_j = lb[5]
    yc = np.concatenate([np.linspace(F.JOINT[0], F.CONTRE[0][-1][0], 9)[1:], [-1.765, -1.735, -1.712, -1.698]])
    lc = ligne(np.stack([yc, con(yc)], 1), i_j, i_pic)
    i_p, i_p2 = ou(C, F.PLONGEE[-1]), ou(C, F.PLONGEE2[-1])
    lp = ligne(Z(F.PLONGEE)[1:-1], lb[-1], i_p)
    lp2 = ligne(Z(F.PLONGEE2)[1:-1], lb[-1], i_p2)
    ym = np.linspace(F.MEULE[1][0], F.MEULE[2][0], 10)
    lm = ligne(np.stack([ym, meule(ym)], 1), i_m0, i_m1)
    yg = np.concatenate([[F.GORGE[0][0] + 0.030], np.linspace(F.GORGE[0][0] + 0.09, F.GORGE_FIN - 0.015, 9)])
    g0, g1 = ligne([(F.GORGE[0][0], float(F.gorge(F.GORGE[0][0])))])[0], ligne([(F.GORGE_FIN, float(F.gorge(F.GORGE_FIN)))])[0]
    lgh, lgm, lgb = [ligne(np.stack([yg, F.gorge(yg) + s * F.L_GORGE], 1), g0, g1) for s in (-1, 0, 1)]
    vs, _, fs, orig, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], aretes, [], 1, 1e-7)
    V = Z([tuple(v) for v in vs])
    ajoutes = [tuple(V[i]) for i, o in enumerate(orig) if len(o) != 1]
    assert len(V) == len(pts) and not ajoutes, "sommets ajoutés ou confondus : %s" % ajoutes
    ren = {o[0]: i for i, o in enumerate(orig)}
    for o, i in ren.items():                         # Blender rend des nombres arrondis (32 bits) : on remet les nôtres, sinon deux sommets jumeaux ne se soudent pas
        V[i] = pts[o]
    L = lambda ids: Z([pts[i] for i in ids])
    k0 = lambda a, b: I[[i % n for i in range(a, b + 1)]]
    POLY = {"plongee": np.concatenate([L(lp), L(lp2)[::-1]]), "bis": np.concatenate([L(lb), L(lp)[1:], k0(0, i_p)[::-1]]),
            "contre": np.concatenate([L(lb[:6]), L(lc)[1:], k0(i_pic, n)]), "meule": np.concatenate([L(lm), k0(i_m1, i_m0)]),
            "gorge_h": np.concatenate([L(lgh), L(lgm)[::-1]]), "gorge_b": np.concatenate([L(lgm), L(lgb)[::-1]])}

    def region(c):
        return next((r for r, P in POLY.items() if F.dedans(c, P)[0]), "plat")

    def normale(p, r):
        h, e = HAUT[r], 1.2e-3
        y, z = p
        dy = float(h(y + e, z, False) - h(y - e, z, False)) / (2 * e)
        dz = float(h(y, z + e, False) - h(y, z - e, False)) / (2 * e)
        return norme([-1, -np.clip(dy, -1.2, 1.2), -np.clip(dz, -1.6, 1.6)])
    regs, H = [], {}
    for t in fs:
        r = region(V[list(t)].mean(0))
        regs.append(r)
        if r != "plongee":
            for i in t:                              # un sommet sur une arête vaut T des deux côtés ; sur l'anneau, la valeur de sa région
                H[i] = max(H.get(i, 0), float(HAUT[r](*V[i])))
    print("  lame :", len(V), "sommets dessus,", len(fs), "triangles,", dict(collections.Counter(regs)))
    for o in lp[1:-1] + [i_p]:                       # le premier bord de la plongée est au fond du biseau, le second en haut
        H[ren[o]] = float(h_bis(*pts[o]))
    for o in range(i_p + 1, i_p2):
        H[ren[o]] = 0.5 * F.X_LAME
    for o in lp2[1:]:
        H[ren[o]] = F.X_LAME
    P3 = lambda i: (-H[i], *V[i])
    for t, r in zip(fs, regs):
        p = [P3(i) for i in t]
        if r == "plongee":
            nr = [norme([-1, -max(float(F.X_LAME - h_bis(-0.925, V[i][1])), 0.002) / 0.0125, 0.0]) for i in t]
        else:
            nr = [normale(V[i], r) for i in t]
        M.face(p, nr, [tuple(V[i]) for i in t], "lame", LAME)
    # --- le chanfrein, puis la demi-tranche
    hi = Z([H[ren[i]] for i in range(n)])
    hc = np.select([zone == 0, zone == 1, zone == 2, zone == 3, zone == 4, zone == 5],
                   [np.full(n, 0.0020), hi - 0.0055, hi - 0.0020, hi - 0.0055, np.maximum(hi - 0.0045, 0.0030), hi - 0.0030])
    hc = np.maximum(np.minimum(hc, hi * 0.80), 0.0016)
    Ls = longueurs(C)
    i_t = int(np.nonzero(zone == 2)[0][0])           # les tranches se déroulent en deux bandes : tranchant, dos
    gs = []
    for i in range(n):
        j = (i + 1) % n
        a, b, b2, a2 = Z((-hi[i], *I[i])), Z((-hi[j], *I[j])), Z((-hc[j], *C[j])), Z((-hc[i], *C[i]))
        g = np.cross(b2 - a, a2 - b)
        g = norme(g) if np.linalg.norm(g) > 1e-12 else Z([-1.0, 0, 0])
        gs.append(g if g[0] < 0 else -g)
    incl = Z([math.atan2(math.hypot(g[1], g[2]), -g[0]) for g in gs])
    poids = np.hypot(*(np.roll(C, -1, 0) - C).T)
    for _ in range(3):                               # pente du chanfrein lissée dans la longueur : le reflet du fil coule d'un trait
        incl = Z([np.average([incl[i - 1], incl[i], incl[(i + 1) % n]], weights=[poids[i - 1] * _doux(C, i), 2 * poids[i], poids[(i + 1) % n] * _doux(C, (i + 1) % n)]) for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        a, b, a2, b2 = (-hi[i], *I[i]), (-hi[j], *I[j]), (-hc[i], *C[i]), (-hc[j], *C[j])
        g = gs[i]

        def nc(k):
            w = 0.5 * (incl[k - 1] + incl[k])
            return norme([-math.cos(w), *(mn[k] * math.sin(w))]) if _doux(C, k) else g
        M.face([a, b, b2, a2], [nc(i), nc(j), nc(j), nc(i)], [tuple(I[i]), tuple(I[j]), tuple(C[j]), tuple(C[i])], "lame", LAME)
        e = C[j] - C[i]
        q = norme([0, e[1], -e[0]])
        q = q if q[1:] @ (mn[i] + mn[j]) > 0 else -q
        ni, nj = [(Z([0, *mn[k]]) if _doux(C, k) else q) for k in (i, j)]
        pl = "tranche_fil" if i < i_t else "tranche_dos"
        M.face([a2, b2, (hc[j], *C[j]), (hc[i], *C[i])], [ni, nj, nj, ni], [(Ls[i], -hc[i]), (Ls[i + 1], -hc[j]), (Ls[i + 1], hc[j]), (Ls[i], hc[i])], pl, LAME, 0.62)
    demi = [f for f in M.f if f[3] == "lame"]        # l'autre face
    for (P, N, U, pl, m, c) in demi:
        M.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], [(-q[0], q[1], q[2]) for q in N][::-1], U[::-1], pl, m, True))


# ------------------------------------------------------------------ UNE PIÈCE DÉCOUPÉE : contour, épaisseur, bord taillé en plusieurs pans
def plaque(M, C, h, pans, nom, mat, dens=1.0, dens_chant=0.6, doux_=False):
    """h(y, z) : demi-épaisseur ; pans : [(retrait, descente, pente en degrés)] du dessus vers la tranche ; doux_ : bord arrondi (normales continues)"""
    C = Z(C, float)
    n = len(C)
    _, m = F.decaler(C, 0.0)
    R = [F.decaler(C, -r)[0] for r, _, _ in pans]
    X = [np.broadcast_to(np.asarray(h(*C.T), float), (n,)) - d for _, d, _ in pans]
    cote = []
    for i in range(n):
        e = C[(i + 1) % n] - C[i]
        q = Z([e[1], -e[0]]) / (np.hypot(*e) + 1e-12)
        cote.append(q if q @ (m[i] + m[(i + 1) % n]) > 0 else -q)
    dir_ = lambda k, i: m[k] if _doux(C, k, 0.80) else cote[i]
    P = lambda k: [(-X[k][i], *R[k][i]) for i in range(n)]
    d0 = len(M.f)
    for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in R[0]]]):
        M.face([P(0)[i] for i in t], [incline(m[i], pans[0][2]) if doux_ else (-1, 0, 0) for i in t], [tuple(R[0][i]) for i in t], nom, mat, dens)
    for k in range(len(pans) - 1):
        A, B = P(k), P(k + 1)
        for i in range(n):
            j = (i + 1) % n
            a, b = (pans[k][2], pans[k + 1][2]) if doux_ else ((pans[k + 1][2] - 5,) * 2)
            M.face([A[i], A[j], B[j], B[i]], [incline(dir_(i, i), a), incline(dir_(j, i), a), incline(dir_(j, i), b), incline(dir_(i, i), b)],
                   [tuple(R[k][i]), tuple(R[k][j]), tuple(R[k + 1][j]), tuple(R[k + 1][i])], nom, mat, dens)
    M.miroir(d0)
    L, x = longueurs(C), X[-1]
    for i in range(n):
        j = (i + 1) % n
        M.face([(-x[i], *C[i]), (-x[j], *C[j]), (x[j], *C[j]), (x[i], *C[i])], [(0, *dir_(i, i)), (0, *dir_(j, i)), (0, *dir_(j, i)), (0, *dir_(i, i))],
               [(L[i], -x[i]), (L[i + 1], -x[j]), (L[i + 1], x[j]), (L[i], x[i])], nom + "_chant", mat, dens_chant)


def garde(M):
    c = F.CH_GARDE
    plaque(M, F.GARDE, lambda y, z: F.x_garde(z), [(1.45 * c, 0, 0), (0.45 * c, 0.0065, 38), (0, 1.35 * c, 72)], "garde", NOIR)


def soie(M):
    y = np.concatenate([np.linspace(-0.66, -0.30, 15), np.linspace(-0.30, 0.33, 15)[1:]])
    C = np.concatenate([np.stack([y, F.haut_m(y)], 1), np.stack([y, F.bas_m(y)], 1)[::-1]])
    plaque(M, C, lambda y, z: F.X_SOIE + 0 * y, [(0.0036, 0, 0), (0, 0.0036, 48)], "soie", SOIE, 0.5, 0.7)


# ------------------------------------------------------------------ LES PLAQUETTES DE MICARTA
US = [0, .006, .016, .030, .048, .078, .108, .121, .133, .147, .172, .205, .245, .290, .340, .395, .455, .525, .600, .680, .760, .840, .920, 1]
VS = [0, .018, .055, .12, .21, .32, .44, .56, .68, .79, .88, .945, .982, 1]


def plaquettes(M):
    u, v = np.meshgrid(US, VS, indexing="ij")

    def surface(u, v):
        y, z, d = F.micarta_plan(u, v)
        return np.stack([-F.micarta_hauteur(y, z, v, d, 2.2), y, z], -1)      # le bord franc du creux est dans la carte de relief
    P = surface(u, v)
    e = 0.006
    du = surface(np.minimum(u + e, 1), v) - surface(np.maximum(u - e, 0), v)
    dv = surface(u, np.minimum(v + e, 1)) - surface(u, np.maximum(v - e, 0))
    N = np.cross(du, dv)
    N *= np.where(N[..., :1] > 0, -1, 1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    y, z = P[..., 1], P[..., 2]
    N[:, 0], N[:, -1] = [(-0.15, 0, -1)] * len(US), [(-0.15, 0, 1)] * len(US)
    # déroulé : la longueur vraie en travers, comptée depuis le milieu
    s = np.concatenate([np.zeros((len(US), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    s = s - s[:, 6:8].mean(1, keepdims=True) + 0.02
    d0 = len(M.f)
    for i in range(len(US) - 1):
        for j in range(len(VS) - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            M.face([P[k] for k in q], [N[k] for k in q], [(y[k], s[k]) for k in q], "micarta", MICARTA)
    # le bout du nez (il plonge dans la garde), le fond, et l'autre bout (dans le pommeau)
    X = -F.X_IN
    for i, sens in ((0, -1), (len(US) - 1, 1)):
        for j in range(len(VS) - 1):
            a, b = P[i, j], P[i, j + 1]
            M.face([a, b, (X, b[1], b[2]), (X, a[1], a[2])], [(0, sens, 0)] * 4, cache(4), "cache_micarta", MICARTA, 0.2)
    bord = [(0, j) for j in range(len(VS))] + [(i, len(VS) - 1) for i in range(1, len(US))] + [(len(US) - 1, j) for j in range(len(VS) - 2, -1, -1)] + [(i, 0) for i in range(len(US) - 2, 0, -1)]
    M.pleine([[(X, P[k][1], P[k][2]) for k in bord]], (1, 0, 0), [cache(len(bord))], "cache_micarta", MICARTA, 0.2)
    M.miroir(d0)


# ------------------------------------------------------------------ BOULONS : tête bombée à fente
def boulon(M, c, tourne):
    n, r = 26, F.R_BOULON
    v = (c[1] - F.micarta_bords(c[0])[0]) / (F.micarta_bords(c[0])[1] - F.micarta_bords(c[0])[0])
    x = float(F.micarta_hauteur(c[0], c[1], v, 1.0))
    cen = Z(c)
    K = [(r, x + 0.0010, 78), (0.88 * r, x + 0.0062, 46), (0.66 * r, x + 0.0098, 16)]
    a = math.radians(tourne)
    tour = lambda P: Z([(p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)) for p in P])
    base = cercle((0, 0), 1, n)
    nom = "boulon"
    p = lambda P, x: [(-x, *(cen + q)) for q in P]
    uv = lambda P: [tuple(q) for q in P]
    d0 = len(M.f)
    L = longueurs(base * r)
    M.pleine([p(base * r, x - 0.016)], (1, 0, 0), [cache(n)], "cache_boulon", BOULON, 0.2, tourne != 25)
    c_ = tourne != 25                               # le second boulon relit le dessin du premier
    M.bande(p(base * r, x - 0.016), p(base * r, K[0][1]), [(0, *q) for q in base], [(0, *q) for q in base], [(l, 0) for l in L], [(l, 0.017) for l in L], "boulon_flanc", BOULON, copie=c_)
    R = lambda P: uv(Z([(q[0] * math.cos(-a) - q[1] * math.sin(-a), q[0] * math.sin(-a) + q[1] * math.cos(-a)) for q in P]))
    for (r0, x0, t0), (r1, x1, t1) in zip(K, K[1:]):
        M.bande(p(base * r0, x0), p(base * r1, x1), [incline(q, t0) for q in base], [incline(q, t1) for q in base], R(base * r0), R(base * r1), nom, BOULON, dens=1.5, copie=c_)
    fl, fe, pr = 0.0170, 0.0045, 0.0066
    f = tour([(-fl, -fe), (fl, -fe), (fl, fe), (-fl, fe)])
    xt = K[-1][1]
    for t in tessellate_polygon([[Vector((*q, 0)) for q in base * K[-1][0]], [Vector((*q, 0)) for q in f]]):
        Q = np.concatenate([base * K[-1][0], f])
        M.face([(-xt, *(cen + Q[i])) for i in t], [incline(Q[i] / (np.hypot(*Q[i]) + 1e-9), 16 * np.hypot(*Q[i]) / K[-1][0]) for i in t], R([Q[i] for i in t]), nom, BOULON, 1.5, c_)
    for i in range(4):
        j = (i + 1) % 4
        mil = -(f[i] + f[j])
        M.face([(-xt, *(cen + f[i])), (-xt, *(cen + f[j])), (-(xt - pr), *(cen + f[j])), (-(xt - pr), *(cen + f[i]))], [(0, *norme(mil))] * 4, R([f[i], f[j], f[j] * 0.97, f[i] * 0.97]), nom, BOULON, 1.5, c_)
    M.pleine([p(f, xt - pr)], (-1, 0, 0), [R(f)], nom, BOULON, 1.5, c_)
    M.miroir(d0)


# ------------------------------------------------------------------ LE POMMEAU : bec arrondi, téton fileté
def pommeau(M):
    plaque(M, F.POMMEAU, F.x_pommeau, [(0.0290, 0, 4), (0.0175, 0.0035, 26), (0.0070, 0.0130, 54), (0, 0.0300, 82)], "pommeau", NOIR, doux_=True)
    t = F.TETON
    re, rf, ye, yf = t["ecrou"][1], t["filet"][1], t["ecrou"][0], t["filet"][0]
    n = 18
    b = cercle((0, 0), 1, n)
    A = lambda y, r: [(r * q[0], y, t["z"] + r * q[1]) for q in b]
    no = lambda a: [(q[0] * math.cos(math.radians(a)), math.sin(math.radians(a)), q[1] * math.cos(math.radians(a))) for q in b]
    L = longueurs(b * re)
    U = lambda s: [(l, s) for l in L]
    M.pleine([A(t["y0"] - 0.020, re)], (0, -1, 0), [cache(n)], "cache_teton", NOIR, 0.2) if False else None
    for i in range(1, n - 1):                        # (face cachée dans le pommeau)
        M.face([A(t["y0"] - 0.020, re)[k] for k in (0, i, i + 1)], [(0, -1, 0)] * 3, cache(3), "cache_teton", NOIR, 0.2)
    pas = [(t["y0"] - 0.020, re, 0, 0), (ye - 0.005, re, 0, 45), (ye, re - 0.005, 45, 90), (ye, rf, 90, 0), (yf - 0.004, rf, 0, 45), (yf, rf - 0.004, 45, 90)]
    s = 0.0
    for (y0, r0, _, _), (y1, r1, _, _) in zip(pas, pas[1:]):
        g = math.degrees(math.atan2(r0 - r1, y1 - y0))
        d = math.hypot(r0 - r1, y1 - y0)
        M.bande(A(y0, r0), A(y1, r1), no(g), no(g), U(s), U(s + d), "teton", NOIR, dens=0.9)
        s += d
    for i in range(1, n - 1):
        q = A(yf, rf - 0.004)
        M.face([q[k] for k in (0, i, i + 1)], [(0, 1, 0)] * 3, [((b[k] * (rf - 0.004))[0] + 0.05, (b[k] * (rf - 0.004))[1] + s + 0.03) for k in (0, i, i + 1)], "teton", NOIR, 0.9)


# ------------------------------------------------------------------ ATLAS
PLACE, GEO = {}, {}


def ranger():
    """étagères : chaque dessin à sa densité x l'échelle commune, la plus grande qui tienne"""
    marge = 7
    noms = sorted(PL, key=lambda k: -(PL[k][3] - PL[k][1]) * PL[k][4])

    def essai(e):
        x = y = marge
        h = 0
        r = {}
        for k in noms:
            a = PL[k]
            d = e * a[4]
            w, t = (a[2] - a[0]) * d, (a[3] - a[1]) * d
            if w + 2 * marge > RES:
                return None
            if x + w + marge > RES:
                x, y, h = marge, y + h + 2 * marge, 0
            r[k] = (x - a[0] * d, y - a[1] * d, d)
            x += w + 2 * marge
            h = max(h, t)
        return r if y + h + marge <= RES else None
    a, b = 200.0, 3000.0
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if essai(m) else (a, m)
    PLACE.update(essai(a))
    print("  atlas : %.0f px par stud, %d dessins" % (a, len(noms)))


def assembler(M):
    """-> tableaux (sommets soudés, faces, normales, uv, matière, dessin, copie)"""
    ids, pos, faces, N, U, mat, pl, cop = {}, [], [], [], [], [], [], []
    for (P, n, u, p, m, c) in M.f:
        k0, k1, d = PLACE[p]
        q = []
        for v in P:
            k = tuple(round(x, 6) for x in v)
            if k not in ids:
                ids[k] = len(pos)
                pos.append(v)
            q.append(ids[k])
        # triangles : un quadrilatère se coupe par sa plus courte diagonale
        if len(q) == 4:
            court = np.linalg.norm(Z(P[0]) - P[2]) <= np.linalg.norm(Z(P[1]) - P[3])
            T = ((0, 1, 2), (0, 2, 3)) if court else ((0, 1, 3), (1, 2, 3))
        else:
            T = [(0, i, i + 1) for i in range(1, len(q) - 1)]
        for t in T:
            if len({q[i] for i in t}) < 3:
                continue
            faces.append([q[i] for i in t])
            N += [n[i] for i in t]
            U += [((u[i][0] * d + k0) / RES, (u[i][1] * d + k1) / RES) for i in t]
            mat.append(m); pl.append(p); cop.append(c)
    return dict(pos=pos, faces=faces, N=N, U=U, mat=mat, pl=pl, copie=cop)


def maillage(nom, g, mats, garde=None):
    me = bpy.data.meshes.new(nom)
    ii = [i for i in range(len(g["faces"])) if garde is None or garde[i]]
    dep = np.concatenate([[0], np.cumsum([len(f) for f in g["faces"]])])
    me.from_pydata([tuple(p) for p in F.finale(g["pos"])], [], [g["faces"][i] for i in ii])
    l = np.concatenate([np.arange(dep[i], dep[i + 1]) for i in ii])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", Z(g["U"], np.float32)[l].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(v) for v in F.finale(g["N"])[l]])
    for m in mats:
        me.materials.append(m)
    me.update()
    return me


def construire():
    M = {n: Maille() for n in PIECES}
    lame(M["Teinte_Lame"])
    garde(M["Corps_Garde"])
    plaquettes(M["Corps_Manche"])
    soie(M["Corps_Manche"])
    for c, t in zip(F.BOULONS, (25, -38)):
        boulon(M["Corps_Boulons"], c, t)
    pommeau(M["Corps_Pommeau"])
    ranger()
    for n in PIECES:
        GEO[n] = assembler(M[n])


# ------------------------------------------------------------------ MATIÈRE ET SCÈNE
def matiere(nom="Blackthorn_PBR", prefixe="Blackthorn", dossier=ICI, base="Blackthorn"):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(dossier, "%s_%s.png" % (prefixe, suf))
        if not os.path.exists(f):
            f = os.path.join(ICI, "%s_%s.png" % (base, suf))
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=False)
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construire()
    S = bpy.context.scene
    mat = bpy.data.materials.new("Blackthorn_PBR")
    objs = {}
    for n in PIECES:
        o = bpy.data.objects.new(n, maillage(n, GEO[n], [mat]))
        S.collection.objects.link(o)
        objs[n] = o
    for n, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + n, cube("Marqueur_" + n, p))
        S.collection.objects.link(o)
        o.hide_render = True
        objs[o.name] = o
    return objs


def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


LIGNE = (0.0, *(float(v) for v in F._d))             # prise -> pointe


def matrices(Av=0.0, Ba=0.0, Ro=0.0, Pi=0.0):
    """les mêmes axes que fiche.json. Av : vers l'oeil ; Ba : autour de la ligne prise -> pointe ; Ro : autour de la verticale ; Pi : dans le plan de la lame"""
    R = Matrix.Translation((-Av, 0, 0)) @ pivot((0, 0, 0), LIGNE, Ba) @ pivot((0, 0, 0), (0, 0, -1), Ro) @ pivot((0, 0, 0), (-1, 0, 0), Pi)
    return {"Pivot": R}


def triangles(objs):
    r = {}
    for n in PIECES:
        objs[n].data.calc_loop_triangles()
        r[n] = len(objs[n].data.loop_triangles)
    return r


def exporter(objs):
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    t0 = time.time()
    os.makedirs(CACHE, exist_ok=True)
    O = monter()
    tri = triangles(O)
    print(tri, sum(tri.values()), "%.1f s" % (time.time() - t0), flush=True)
    if not etapes or "modele" in etapes:
        exporter(O)
    np.savez_compressed(os.path.join(CACHE, "mailles.npz"), **{n + "_" + k: v for n in PIECES for k, v in (
        ("pos", F.finale(Z(GEO[n]["pos"])[Z(GEO[n]["faces"])].reshape(-1, 3)).reshape(-1, 3, 3)), ("nor", F.finale(GEO[n]["N"]).reshape(-1, 3, 3)), ("uv", Z(GEO[n]["U"]).reshape(-1, 3, 2)))})
    if not etapes or "cuire" in etapes:
        import cuire_blackthorn as Cu
        Cu.cuire(sys.modules["__main__"], O)
        print("cuit, %.1f s" % (time.time() - t0), flush=True)
    if not etapes or "modele" in etapes:
        import verifier_blackthorn as Ve
        Ve.tout(sys.modules["__main__"], O, tri)
        print("vérifié, %.1f s" % (time.time() - t0), flush=True)
