# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BIG CATCH (EPIC ; identifiants « BigCatch ») : LE MODÈLE.
Un karambit qui est un leurre de pêche de collection : un poisson verni mord l'anneau, sa queue serre la lame. Commande : DIRECTION_ARTISTIQUE.md §2.

Lancer :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P build_bigcatch.py [-- etapes]
  étapes : modele (pièces, vérification, FBX, fiche.json, .blend) ; textures (les 4 cartes) ; rien = les deux.
  Les rendus : rendre_bigcatch.py.
EN DIRECT (Blender ouvert du user) : exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__", "__file__": p})
  -> monte l'arme pièce par pièce dans SA collection « SIX_BigCatch » ; rien d'autre n'est touché, rien n'est enregistré.

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud.
Mécanique : tout le couteau tourne d'un bloc autour de l'anneau (Tour), qui glisse vers l'oeil (Avance).
Règles de maille (vues en jeu) : la lame est UN SEUL maillage fermé et soudé ; deux pièces qui se touchent s'enfoncent de 0,02 au moins.
Écrit : Knife_BigCatch.fbx, BigCatch.blend, fiche.json, verification.txt.
"""
import bpy, os, sys, math, json, time, subprocess
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
try:
    ICI = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ICI = r"C:\Users\User\Documents\SixShots\blender\couteaux\bigcatch"
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import importlib
import formes_bigcatch as Fo, peindre_bigcatch as Pe
if not bpy.app.background:
    importlib.reload(Fo); importlib.reload(Pe)
uv = Pe.uv
EN_DIRECT = not bpy.app.background
COLLECTION = "SIX_BigCatch"
FBX = os.path.join(ICI, "Knife_BigCatch.fbx")
DOCS = os.path.normpath(os.path.join(ICI, "..", "..", "..", "docs", "couteaux"))
Z = np.array

GROUPES = {"Tour": ["Teinte_Lame", "Corps_Poisson", "Corps_Anneau", "Corps_Queue", "Corps_Nageoire", "Corps_Bavette", "Corps_Virole", "Corps_Oeil"]}
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *Fo.BOUT), "AxeTour": (0, *Fo.C_ANNEAU), "AxeAvance": (0, *Fo.C_ANNEAU)}


# ------------------------------------------------------------------ MAILLE : des faces à coins (position, normale, uv)
class Maille:
    """Les normales sont écrites à la main ; les points de même place sont soudés, donc un maillage fermé reste fermé."""

    def __init__(s):
        s.f = []

    def face(s, coins):
        """coins = [(p, n, uv)...] ; le sens est remis d'après les normales ; deux coins confondus n'en font qu'un"""
        coins = [c for i, c in enumerate(coins) if np.linalg.norm(Z(c[0], float) - Z(coins[i - 1][0], float)) > 2e-6]
        if len(coins) < 3:
            return
        p = [Z(c[0], float) for c in coins]
        g = np.zeros(3)
        for i in range(1, len(p) - 1):
            g += np.cross(p[i] - p[0], p[i + 1] - p[0])
        if np.linalg.norm(g) < 1e-12:
            return
        if g @ sum(Z(c[1], float) for c in coins) < 0:
            coins = coins[::-1]
        s.f.append([(tuple(map(float, c[0])), tuple(map(float, c[1])), tuple(map(float, c[2]))) for c in coins])

    def bande(s, a, b, ferme=True):
        """relie deux anneaux [(p, n, uv)...] de même longueur"""
        n = len(a)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([a[i], a[j], b[j], b[i]])

    def grille(s, G):
        for a, b in zip(G[:-1], G[1:]):
            s.bande(a, b, False)

    def pleine(s, boucle):
        """polygone presque plat"""
        n = np.abs(sum(Z(c[1], float) for c in boucle))
        k = int(np.argmax(n))
        ax = [i for i in range(3) if i != k]
        for t in tessellate_polygon([[Vector((c[0][ax[0]], c[0][ax[1]], 0)) for c in boucle]]):
            s.face([boucle[i] for i in t])

    def objet(s, nom, mat):
        ids, pos, faces = {}, [], []
        for f in s.f:
            q = []
            for c in f:
                k = tuple(round(v, 6) + 0.0 for v in c[0])
                if k not in ids:
                    ids[k] = len(pos)
                    pos.append(c[0])
                q.append(ids[k])
            faces.append(q)
        garde = [i for i, q in enumerate(faces) if len(set(q)) == len(q)]
        me = bpy.data.meshes.new(nom)
        me.from_pydata(pos, [], [faces[i] for i in garde])
        coins = [c for i in garde for c in s.f[i]]
        assert len(me.loops) == len(coins), nom
        u = me.uv_layers.new(name="UVMap")
        u.data.foreach_set("uv", Z([c[2] for c in coins], np.float32).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        nr = Z([c[1] for c in coins], float)
        nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        me.normals_split_custom_set([tuple(v) for v in nr])
        me.materials.append(mat)
        me.update()
        return me


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ LE POISSON
def poisson(M):
    S = np.concatenate([[0, 0.010, 0.024, 0.042, 0.064, 0.086, Fo.S_BOUCHE], np.linspace(0.13, Fo.S_FIN, 25)])
    TH = np.concatenate([np.linspace(0, math.pi / 2, 9), [math.pi / 2 - 0.045]])
    TH = np.sort(TH)
    h = 1e-4

    def pos(s, th, m):
        """angle hors de 0..pi = l'autre flanc"""
        x = 1.0
        if th < 0:
            th, x = -th, -1.0
        elif th > math.pi:
            th, x = 2 * math.pi - th, -1.0
        y, z, e = Fo.peau(s, th, m)
        return Z([x * e, y, z])

    def nor(s, th, m, bord):
        a, b = max(0.0, s - h), min(1.0, s + h)
        ds = pos(b, th, m) - pos(a, th, m)
        if bord:                                    # au bord des lèvres : la pente vient de l'intérieur de la mâchoire
            dt = (pos(s, th, m) - pos(s, th - m * 0.05, m)) * m
        else:
            dt = pos(s, th + h, m) - pos(s, th - h, m)
        n = norme(np.cross(dt, ds))
        return n if n[0] >= -1e-9 else -n
    P, N = {}, {}
    for m in (1, -1):
        for i, s in enumerate(S):
            for j, t in enumerate(TH):
                th = t if m > 0 else math.pi - t
                P[m, i, j] = pos(s, th, m)
                P[m, i, j][0] = max(P[m, i, j][0], 0.0) if j else 0.0
                N[m, i, j] = nor(s, th, m, j == len(TH) - 1) if j else norme((0, *(Fo.peau(s, th, m)[:2] - Fo.axe(s)[0])))
    J = len(TH) - 1
    for i, s in enumerate(S):
        if s >= Fo.S_BOUCHE - 1e-9:                 # bouche fermée : les deux moitiés n'en font qu'une
            q = 0.5 * (P[1, i, J] + P[-1, i, J])
            n = norme(N[1, i, J] + N[-1, i, J])
            for m in (1, -1):
                P[m, i, J], N[m, i, J] = q, n
    for c, ile in ((-1, "corpsA"), (1, "corpsB")):
        f = Z([c, 1, 1.0])
        for m in (1, -1):
            G = [[(P[m, i, j] * f, N[m, i, j] * f, uv(ile, s * Fo.L_CORPS, float(Fo.q_de(TH[j] if m > 0 else math.pi - TH[j])) * Fo.H_PEAU)) for j in range(J + 1)]
                 for i, s in enumerate(S)]
            M.grille(G)
    for m in (1, -1):
        _, t = Fo.axe(0.0)
        e = Z([-t[1], t[0]])
        # bout du museau, puis intérieur de la bouche
        tour = [(P[m, 0, j] * Z([-1, 1, 1.0]), j) for j in range(J + 1)] + [(P[m, 0, j], j) for j in range(J, 0, -1)]
        M.pleine([(p, norme((N[m, 0, j] * (np.sign(p[0]) or 1.0, 1, 1)) * 0.55 + Z([0, -t[0], -t[1]])), uv("corpsA", 0.002, float(Fo.q_de(TH[j] if m > 0 else math.pi - TH[j])) * Fo.H_PEAU))
                  for p, j in tour])
        for i in range(list(np.round(S, 6)).index(round(Fo.S_BOUCHE, 6))):
            n = (0, -e[0] * m, -e[1] * m)
            a, b = P[m, i, J], P[m, i + 1, J]
            M.face([((-a[0], a[1], a[2]), n, uv("bouche", 0.02, 0.02 + S[i])), ((a[0], a[1], a[2]), n, uv("bouche", 0.14, 0.02 + S[i])),
                    ((b[0], b[1], b[2]), n, uv("bouche", 0.14, 0.02 + S[i + 1])), ((-b[0], b[1], b[2]), n, uv("bouche", 0.02, 0.02 + S[i + 1]))])
    k = len(S) - 1
    _, t = Fo.axe(Fo.S_FIN)
    bout = [P[1, k, j] * Z([-1, 1, 1.0]) for j in range(J + 1)] + [P[-1, k, j] * Z([-1, 1, 1.0]) for j in range(J - 1, 0, -1)] \
        + [P[-1, k, j] for j in range(0, J)] + [P[1, k, j] for j in range(J, 0, -1)]
    M.pleine([(p, (0, t[0], t[1]), uv("bouche", 0.05, 0.05)) for p in bout])


def peau_normale(s, th):
    h = 1e-3
    q = lambda a, b: (lambda p: Z([p[2], p[0], p[1]]))(Fo.peau(a, b))
    n = norme(np.cross(q(s, th + h) - q(s, th - h), q(s + h, th) - q(s - h, th)))
    return q(s, th), (n if n[0] > 0 else -n)


# ------------------------------------------------------------------ L'ANNEAU
def anneau(M, na=42, nk=12):
    Yc, Zc = Fo.C_ANNEAU

    def pt(a, k):
        re = float(Fo.anneau_ext(a))
        rc, hw = (Fo.R_INT + re) / 2, (re - Fo.R_INT) / 2
        c, s_ = math.cos(k), math.sin(k)
        r = rc + hw * np.sign(c) * abs(c) ** 0.62
        return Z([Fo.X_ANNEAU * np.sign(s_) * abs(s_) ** 0.62, Yc + r * math.cos(a), Zc + r * math.sin(a)])
    A = np.linspace(0, 2 * math.pi, na + 1) + Fo.A_TIGE
    K = np.linspace(0, 2 * math.pi, nk + 1)
    h = 1e-3
    G = []
    for i, a in enumerate(A):
        L = []
        for j, k in enumerate(K):
            aa, kk = (A[0] if i == na else a), (K[0] if j == nk else k)
            n = norme(np.cross(pt(aa + h, kk) - pt(aa - h, kk), pt(aa, kk + h) - pt(aa, kk - h)))
            c = Z([0, Yc + 0.1875 * math.cos(aa), Zc + 0.1875 * math.sin(aa)])
            n = n if n @ (pt(aa, kk) - c) > 0 else -n
            L.append((pt(aa, kk), n, uv("anneau", 1.18 * i / na, 0.36 * j / nk)))
        G.append(L)
    M.grille(G)


# ------------------------------------------------------------------ LA LAME : un seul maillage fermé
def stations_lame():
    a, b, c = Fo.T_ARD
    return np.unique(np.concatenate([np.linspace(0, a - 0.02, 24), [a - 0.006, a, b, b + 0.012, b + 0.030, b + 0.052, c, c + 0.02], np.linspace(c + 0.045, 0.985, 7)]))


def lame(M):
    T = stations_lame()
    n = len(T)
    O, I, d, w = Fo.lame_ligne(T)
    B = Fo.lame_bandes(T)
    L = lambda p: uv("lame", p[1], p[2])
    tip = Z([0.0, *Fo.POINTE])

    def ligne(k, e, c):
        q = O + d * B[k][:, None] if k != "dos" else O
        return [Z([c * B[e][i], *q[i]]) for i in range(n)]

    def nplan(p, q, r, cote):
        g = norme(np.cross(q - p, r - p))
        return g if g[0] * cote > 0 else -g
    bords = {}
    for c in (-1, 1):
        R = [ligne("dos", "e_dos", c), ligne("ch", "e_ch", c), ligne("ar", "e_ar", c), ligne("bi", "e_bi", c), ligne("fil", "e_fil", c)]
        bords[c] = R
        for U, V in zip(R[:-1], R[1:]):
            q = [nplan(U[i], U[i + 1] if i + 1 < n else U[i - 1], V[i], c) for i in range(n)]
            N = [norme(q[max(0, i - 1)] + q[i]) for i in range(n)]      # lisse dans la longueur, net en travers
            for i in range(n - 1):
                M.face([(U[i], N[i], L(U[i])), (U[i + 1], N[i + 1], L(U[i + 1])), (V[i + 1], N[i + 1], L(V[i + 1])), (V[i], N[i], L(V[i]))])
            M.face([(U[-1], N[-1], L(U[-1])), (tip, N[-1], L(tip)), (V[-1], N[-1], L(V[-1]))])
    for r, s in ((0, -1), (4, 1)):                  # les tranches : le dos, et le fil (0,004 d'épaisseur)
        P = Z([p[1:] for p in bords[1][r]] + [tip[1:]])
        g = np.gradient(P, axis=0)
        nn = [norme((0, -a[1], a[0])) for a in g]
        nn = [v if v[1:] @ d[min(i, n - 1)] * s > 0 else -v for i, v in enumerate(nn)]
        for i in range(n - 1):
            a, b, a2, b2 = bords[-1][r][i], bords[1][r][i], bords[-1][r][i + 1], bords[1][r][i + 1]
            M.face([(a, nn[i], L(a)), (b, nn[i], L(b)), (b2, nn[i + 1], L(b2)), (a2, nn[i + 1], L(a2))])
        M.face([(bords[-1][r][-1], nn[n - 1], L(bords[-1][r][-1])), (bords[1][r][-1], nn[n - 1], L(bords[1][r][-1])), (tip, nn[n - 1], L(tip))])
    t0 = norme((0, *(O[0] - O[1])))
    M.pleine([(p, t0, L(p)) for p in [bords[-1][r][0] for r in range(5)] + [bords[1][r][0] for r in range(4, -1, -1)]])


# ------------------------------------------------------------------ ÉVENTAILS (queue et nageoires), fermés
def eventail(M, E, ile):
    U, V = E.U, E.V
    u, v = np.meshgrid(U, V, indexing="ij")
    P, ep = E.pt(u, v), E.ep(u, v)
    t = lambda i, j: uv(ile, U[i] * Pe.EV[ile][0], V[j] * Pe.EV[ile][1])
    # contour, dans l'ordre
    n, m = E.nu, E.nv
    C = [(i, m) for i in range(n)] + [(n, j) for j in range(m, 0, -1)] + [(i, 0) for i in range(n, 0, -1)] + [(0, j) for j in range(m)]
    Q = Z([P[k] for k in C])
    e = np.roll(Q, -1, 0) - Q
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    aire = 0.5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])
    f = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if aire > 0 else -1)
    f = f + np.roll(f, 1, 0)
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    dehors = {k: f[i] for i, k in enumerate(C)}
    faces = {}
    for c in (-1, 1):
        W = np.dstack([c * ep, P])
        du, dv = np.gradient(W, axis=0), np.gradient(W, axis=1)
        N = np.cross(du, dv)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        N[N[..., 0] * c < 0] *= -1
        for k, g in dehors.items():
            N[k] = norme(N[k] + 0.55 * Z([0, *g]))
        faces[c] = W
        M.grille([[(W[i, j], N[i, j], t(i, j)) for j in range(m + 1)] for i in range(n + 1)])
    mil = [(Z([0.0, *(P[k] + dehors[k] * min(0.008, 0.4 * ep[k]))]), (0, *dehors[k]), t(*k)) for k in C]
    for c in (-1, 1):
        M.bande([(faces[c][k], norme((0.6 * c, *dehors[k])), t(*k)) for k in C], mil)


# ------------------------------------------------------------------ LA BAVETTE
def bavette(M, nu=10, nv=13):
    U, V = np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1) ** 0.85
    u, v = np.meshgrid(U, V, indexing="ij")
    W = Fo.bavette(u, v)
    N = np.cross(np.gradient(W, axis=0), np.gradient(W, axis=1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    N[N @ Z([0, 0.7, -0.7]) < 0] *= -1             # côté anneau
    n, m = nu, nv
    C = [(i, m) for i in range(n)] + [(n, j) for j in range(m, 0, -1)] + [(i, 0) for i in range(n, 0, -1)] + [(0, j) for j in range(m)]
    mil = W[n // 2, m // 2]
    t = lambda i, j: uv("bavette", 0.10 + 0.098 * u[i, j], 0.32 * v[i, j])
    S = {}
    for c in (1, -1):
        S[c] = W + N * Fo.EP_BAV * c
        M.grille([[(S[c][i, j], N[i, j] * c, t(i, j)) for j in range(m + 1)] for i in range(n + 1)])
    Q = Z([W[k] for k in C])
    e = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    de = [norme(np.cross(a, N[k])) for a, k in zip(e, C)]
    de = [q if q @ (Q[i] - mil) > 0 else -q for i, q in enumerate(de)]
    bord = [(Q[i] + de[i] * 0.006, de[i], t(*k)) for i, k in enumerate(C)]
    for c in (1, -1):
        M.bande([(S[c][k], norme(de[i] + 0.7 * c * N[k]), t(*k)) for i, k in enumerate(C)], bord)
    return W, N, u, v


# ------------------------------------------------------------------ TÊTES RONDES (vis, rivets) et OEIL
def rond(M, p, n, profil, ut, nseg=16, dep=0.0, axe_=None):
    """solide de révolution fermé posé en p, normale n. profil = [(rayon, hauteur)...] du centre vers le dessous ; ut(a, b) = uv du dessus"""
    n = norme(n)
    a = norme(axe_ - n * (n @ axe_)) if axe_ is not None else norme(np.cross(n, (0, 0.3, 1.0)))
    b = np.cross(n, a)
    pr = Z(profil, float)
    g = np.gradient(pr, axis=0)
    nr = np.stack([-g[:, 1], g[:, 0]], 1)           # normale du profil (rayon, hauteur)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    G = []
    for (r, h), (nx, ny) in zip(pr, nr):
        L = []
        for k in range(nseg):
            t = dep + 2 * math.pi * k / nseg
            q = a * math.cos(t) + b * math.sin(t)
            L.append((p + q * r + n * h, norme(q * nx + n * ny) if r > 1e-6 else n, ut(r * math.cos(t), r * math.sin(t))))
        G.append(L)
    for x, y in zip(G[:-1], G[1:]):
        M.bande(x, y)
    M.pleine([(c[0], -n, c[2]) for c in G[-1]])


def oeil(M):
    s, b = Fo.flanc(*Fo.OEIL)
    p, n = peau_normale(s, Fo.angle_de(b))
    R = Fo.R_OEIL
    prof = [(0, 0.0330), (0.30 * R, 0.0318), (0.56 * R, 0.0275), (0.78 * R, 0.0200), (0.93 * R, 0.0110), (1.00 * R, 0.0035),
            (1.04 * R, 0.0075), (1.13 * R, 0.0085), (1.22 * R, 0.0030), (1.25 * R, -0.0280)]
    _, t = Fo.axe(s)
    for c in (-1, 1):
        f = Z([c, 1, 1.0])
        rond(M, p * f, n * f, prof, lambda x, y, c=c: uv("oeil", x, -c * y), 20, axe_=Z([0, t[0], t[1]]))


def tete(M, p, n, R, h, axe_):
    k = 0.045 / R
    rond(M, p, n, [(0, h), (0.5 * R, 0.94 * h), (0.85 * R, 0.68 * h), (R, 0.25 * h), (R, -0.022)], lambda x, y: uv("tete", x * k, y * k), 12, axe_=axe_)


def virole(M, ns=26):
    """le cerclage de laiton de la queue : deux joncs, une gorge ; il s'enfonce de 0,022 dans le corps"""
    s0, dm = Fo.VIROLE
    prof = [(-1.00, -0.022), (-1.00, 0.006), (-0.82, 0.0125), (-0.55, 0.0125), (-0.42, 0.0070), (0.42, 0.0070), (0.55, 0.0125), (0.82, 0.0125), (1.00, 0.006), (1.00, -0.022)]
    G = []
    for (d, h) in prof:
        s = s0 + d * dm / Fo.L_CORPS
        p, t = Fo.axe(s)
        e = Z([-t[1], t[0]])
        L = []
        for k in range(ns):
            th = 2 * math.pi * k / ns
            c, q = math.cos(th), math.sin(th)
            w = float(Fo.L_VENTRE(s) if c > 0 else Fo.L_DOS(s)) + h
            x = float(Fo.EPAIS(s)) + h
            v = p + e * w * np.sign(c) * abs(c) ** Fo.EXPO
            n = norme((q / x, *(e * c / w)))
            L.append((Z([x * np.sign(q) * abs(q) ** Fo.EXPO, *v]), n, uv("virole", 0.62 * k / ns, 0.045 + 0.036 * d)))
        L.append((L[0][0], L[0][1], uv("virole", 0.62, 0.045 + 0.036 * d)))
        G.append(L)
    ax = Fo.axe(s0)[1]
    for i, (a, b) in enumerate(zip(G, G[1:] + G[:1])):
        da, ha = prof[i]
        db, hb = prof[(i + 1) % len(prof)]
        # la normale suit la pente du profil
        pente = Z([-(hb - ha), (db - da) * dm]) if i < len(prof) - 1 else Z([0, -1.0])
        pente = pente / np.linalg.norm(pente)
        f = lambda L: [(p, norme(Z(n) * pente[1] + Z([0, *ax]) * pente[0]), t) for p, n, t in L]
        M.bande(f(a), f(b), False)


def piton(M, na=16, nk=7):
    """un petit anneau de laiton vissé dans le ventre, avec sa coupelle : rigide, vide"""
    p, e = Fo.piton()
    g, r, h = Fo.PITON["grand"], Fo.PITON["petit"], Fo.PITON["sortie"]
    c = Z([0, *(p + e * h)])
    E1, E2, X = Z([0, *e]), Z([0, -e[1], e[0]]), Z([1.0, 0, 0])
    G = []
    for i in range(na + 1):
        a = 2 * math.pi * (i % na) / na
        q = E1 * math.cos(a) + E2 * math.sin(a)
        G.append([(c + q * (g + r * math.cos(k)) + X * r * math.sin(k), q * math.cos(k) + X * math.sin(k), uv("tete", 0.030 * math.cos(k), 0.030 + 0.004 * math.sin(k)))
                  for k in (2 * math.pi * (j % nk) / nk for j in range(nk + 1))])
    M.grille(G)
    rond(M, Z([0, *(p - e * 0.004)]), Z([0, *e]), [(0, 0.012), (0.012, 0.011), (0.022, 0.009), (0.030, 0.003), (0.030, -0.026)], lambda x, y: uv("tete", 0.030 + x * 0.1, 0.030 + y * 0.1), 14,
         axe_=Z([1.0, 0, 0]))


def construire(mat):
    """[(nom, maillage)] dans l'ordre du montage"""
    M = {n: Maille() for n in GROUPES["Tour"]}
    lame(M["Teinte_Lame"])
    poisson(M["Corps_Poisson"])
    anneau(M["Corps_Anneau"])
    eventail(M["Corps_Queue"], Fo.QUEUE, "queue")
    N = M["Corps_Nageoire"]
    eventail(N, Fo.VENTRALE, "ventrale")
    eventail(N, Fo.DORSALE, "dorsale")
    W, Nb, bu, bv = bavette(M["Corps_Bavette"])
    V = M["Corps_Virole"]
    virole(V)
    for i in (3, 7):                                # deux rivets de laiton sur la bavette, au ras de la mâchoire
        j = 6
        tete(V, W[i, j] + Nb[i, j] * Fo.EP_BAV, Nb[i, j], 0.017, 0.010, Z([0, -0.7, -0.7]))
    s0 = Fo.VIROLE[0]
    p, n = peau_normale(s0, math.pi / 2)
    _, t = Fo.axe(s0)
    for c in (-1, 1):                               # une vis de chaque côté de la virole : elle tient la soie de la lame
        f = Z([c, 1, 1.0])
        tete(V, (p + n * 0.007) * f, n * f, 0.0205, 0.012, Z([0, 0.35 * c, 1.0]))
    piton(V)
    oeil(M["Corps_Oeil"])
    ordre = ["Teinte_Lame", "Corps_Anneau", "Corps_Poisson", "Corps_Queue", "Corps_Virole", "Corps_Nageoire", "Corps_Bavette", "Corps_Oeil"]
    return [(n, M[n].objet(n, mat)) for n in ordre]


# ------------------------------------------------------------------ MATIÈRE
def matiere(nom="BigCatch_PBR"):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(ICI, "BigCatch_%s.png" % suf)
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def lin(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ SCÈNE
def collection():
    s = bpy.context.scene
    c = bpy.data.collections.get(COLLECTION) or bpy.data.collections.new(COLLECTION)
    if c.name not in s.collection.children:
        s.collection.children.link(c)
    for o in list(c.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(me, bpy.types.Mesh) and me.users == 0:
            bpy.data.meshes.remove(me)
    return c


def montrer(pause=0.35):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


def monter():
    if not EN_DIRECT:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    C = collection()
    mat = matiere("SIX_BigCatch_PBR" if EN_DIRECT else "BigCatch_PBR")
    objs = {}
    for nom, me in construire(mat):
        o = bpy.data.objects.new(nom, me)
        C.objects.link(o)
        objs[nom] = o
        montrer()
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, cube("Marqueur_" + nom, p))
        C.objects.link(o)
        o.hide_render = True
        o.display_type = "WIRE"
        objs[o.name] = o
        if EN_DIRECT:
            o.hide_set(True)
    return objs


# ------------------------------------------------------------------ POSES (les mêmes axes que fiche.json)
def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(T=0.0, Av=0.0):
    return {"Tour": Matrix.Translation((-Av, 0, 0)) @ pivot((0, *Fo.C_ANNEAU), (-1, 0, 0), T)}


# ------------------------------------------------------------------ VÉRIFICATION
def tris(o):
    me = o.data
    me.calc_loop_triangles()
    v = Z([x.co for x in me.vertices])
    return v, Z([t.vertices[:] for t in me.loop_triangles])


def triangles(objs):
    return {n: len(tris(objs[n])[1]) for n in GROUPES["Tour"]}


def aretes_ouvertes(o):
    n = {}
    for p in o.data.polygons:
        for k in p.edge_keys:
            n[k] = n.get(k, 0) + 1
    return sum(1 for v in n.values() if v == 1), sum(1 for v in n.values() if v > 2)


def echantillons(v, f, pas=0.012):
    """points répartis sur la surface"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)])
    out = [v]
    for k in range(2, 14):
        z = np.ceil(L / pas).clip(1, 13) == k
        if z.any():
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
            i, j = i[i + j <= k] / k, j[i + j <= k] / k
            out.append((a[z][:, None] + (b - a)[z][:, None] * i[None, :, None] + (c - a)[z][:, None] * j[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)


def verifier(objs):
    t0 = time.time()
    R = {}
    R["ouvertes"] = {n: aretes_ouvertes(objs[n]) for n in GROUPES["Tour"]}
    geo = {n: tris(objs[n]) for n in GROUPES["Tour"]}
    arb = {n: BVHTree.FromPolygons([Vector(p) for p in v], [tuple(map(int, t)) for t in f], all_triangles=True) for n, (v, f) in geo.items()}

    # --- 1. rayons : aucun ne traverse la lame (perpendiculaires au plat, puis depuis l'oeil du joueur)
    Ts = stations_lame()                            # les points pris sur les vraies facettes (entre deux stations, tout est droit)
    Os, _, ds, _ = Fo.lame_ligne(Ts)
    Fs = Os + ds * Fo.lame_bandes(Ts)["fil"][:, None]
    T = np.linspace(0.001, Ts[-1] - 0.001, 700)
    O, F_ = (np.stack([np.interp(T, Ts, q[:, k]) for k in (0, 1)], 1) for q in (Os, Fs))
    lg = np.linalg.norm(F_ - O, axis=1)
    d = (F_ - O) / lg[:, None]
    seul = arb["Teinte_Lame"]
    v, f = [], []
    for n, (a, b) in geo.items():
        f += [tuple(map(int, t + len(v))) for t in b]
        v += [Vector(p) for p in a]
    tout = BVHTree.FromPolygons(v, f, all_triangles=True)
    sys.path.insert(0, DOCS)
    import silhouettes as Si
    J = Si.J
    base = np.stack([-J.RX, J.RZ, J.RY], 1)         # colonnes : x, y, z du modèle dans le repère de la caméra
    oeil_ = Z(base.T @ (-J.MAIN))                   # l'oeil du joueur, dans le repère du modèle (base orthonormée)
    n = manque = manque2 = 0
    for i in range(len(T)):
        for k in np.arange(0.0010, lg[i] - 0.0010, 0.0016):
            p = Z([0.0, *(O[i] + d[i] * k)])
            n += 1
            manque += seul.ray_cast(Vector((-1, p[1], p[2])), Vector((1, 0, 0)))[0] is None or seul.ray_cast(Vector((1, p[1], p[2])), Vector((-1, 0, 0)))[0] is None
            manque2 += seul.ray_cast(Vector(oeil_), Vector(p - oeil_).normalized())[0] is None
    R["rayons"] = (n, manque, manque2)

    # --- 2. trous plus petits que l'oeil d'une aiguille, dans la vue du jeu, tout le couteau (3 rayons par pixel d'écran)
    P = Si.vers_camera(Z([p[:] for p in v]))
    q, _ = Si.projeter(P)
    x0, y0, x1, y1 = q[:, 0].min() - 2, q[:, 1].min() - 2, q[:, 0].max() + 2, q[:, 1].max() + 2
    X, Y = np.meshgrid(np.arange(x0, x1, 1 / 3), np.arange(y0, y1, 1 / 3))
    fo = 540 / J.TAN
    D = np.stack([(X - 960) / fo, -(Y - 540) / fo, -np.ones_like(X)], -1) @ base
    plein = Z([[tout.ray_cast(Vector(oeil_), Vector(D[i, j]).normalized())[0] is not None for j in range(X.shape[1])] for i in range(X.shape[0])])
    vide = ~plein
    lab = np.zeros(vide.shape, int)
    trous = []
    k = 0
    for i, j in zip(*np.nonzero(vide)):
        if lab[i, j]:
            continue
        k += 1
        pile, t, bord = [(i, j)], 0, False
        ou = (x0 + j / 3, y0 + i / 3)
        lab[i, j] = k
        while pile:
            a, b = pile.pop()
            t += 1
            for a2, b2 in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1), (a + 1, b + 1), (a - 1, b - 1), (a - 1, b + 1), (a + 1, b - 1)):
                if not (0 <= a2 < vide.shape[0] and 0 <= b2 < vide.shape[1]):
                    bord = True
                elif vide[a2, b2] and not lab[a2, b2]:
                    lab[a2, b2] = k
                    pile.append((a2, b2))
        if not bord:
            trous.append((round(t / 9, 1), round(ou[0]), round(ou[1])))
    R["trous"] = (int(plein.sum()), sorted(trous, reverse=True))

    # --- 3. enfoncement des pièces qui se touchent
    def dedans(n, p):
        """p est-il dans la pièce n ? (nombre de traversées impair dans deux directions)"""
        r = []
        for dv in (Vector((1, 0.013, 0.007)).normalized(), Vector((0.011, -0.6, 0.8)).normalized()):
            o, c = Vector(p), 0
            while c < 60:
                h = arb[n].ray_cast(o, dv)
                if h[0] is None:
                    break
                c += 1
                o = h[0] + dv * 1e-5
            r.append(c % 2)
        return r == [1, 1]
    paires = [("Corps_Anneau", "Corps_Poisson"), ("Corps_Queue", "Corps_Poisson"), ("Teinte_Lame", "Corps_Queue"), ("Corps_Virole", "Corps_Poisson"),
              ("Corps_Nageoire", "Corps_Poisson"), ("Corps_Bavette", "Corps_Poisson"), ("Corps_Oeil", "Corps_Poisson")]
    R["enfonce"] = {}
    for a, b in paires:
        E = echantillons(*geo[a], 0.02)
        E = E[np.random.default_rng(1).permutation(len(E))[:1500]]
        z = [arb[b].find_nearest(Vector(p))[3] for p in E if dedans(b, p)]
        R["enfonce"][a + " dans " + b] = (len(z), max(z) if z else 0.0)

    # --- 4. la course des articulations : le vrai modèle contre le bras du jeu, à tous les degrés
    E = np.concatenate([echantillons(*geo[n]) for n in geo])

    def tourne(p, deg):
        a = math.radians(-deg)
        c, s = math.cos(a), math.sin(a)
        y, z = p[:, 1] - Fo.C_ANNEAU[0], p[:, 2] - Fo.C_ANNEAU[1]
        return np.stack([p[:, 0], Fo.C_ANNEAU[0] + y * c - z * s, Fo.C_ANNEAU[1] + y * s + z * c], 1)
    # la même rotation que la fiche ?
    m = matrices(37.0)["Tour"]
    R["ecart_rotation"] = float(max(np.abs(Z(m @ Vector(p)) - q).max() for p, q in zip(E[:50], tourne(E[:50], 37.0))))
    R["tour"] = {}
    for av in (0.85, 0.80, 0.75, 0.70):
        r = [Si.dans_bras(Si.vers_camera(tourne(E, a) - Z([av, 0, 0]))).sum() for a in range(0, 360)]
        R["tour"][av] = (int(max(r)), int(np.argmax(r)))
    # --- 5. les gestes écrits dans la DA (gestes_pieces.py), rejoués avec le vrai modèle : poing, réticule, bas de l'écran
    import gestes_pieces as Gp
    garde = Gp.S.big_catch
    Gp.S.big_catch = lambda a: a
    R["gestes"] = {}
    H = E[::3]
    for nom, (duree, c) in Gp.GESTES.items():
        if not nom.startswith("BIG CATCH"):
            continue
        dans, mini, bas = 0.0, 9e9, 0.0
        for x in np.arange(0, duree + 1e-6, 1 / 60):
            Q, dm = Gp.etat(nom, c, x, lambda a: tourne(H, -a))
            C = Si.vers_camera(Q)
            if Gp.val(c.get("Av"), x) > 0.80:
                dans = max(dans, float(Si.dans_bras(C).mean()))
            q, _ = Si.projeter(C + dm)
            mini = min(mini, float(np.hypot(q[:, 0] - 960, q[:, 1] - 540).min()))
        R["gestes"][nom] = (dans, mini)
    Gp.S.big_catch = garde
    q, _ = Si.projeter(Si.vers_camera(E))
    R["ecran"] = [round(float(k)) for k in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())]
    print("  vérification : %.0f s" % (time.time() - t0))
    return R


# ------------------------------------------------------------------ EXPORT
def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


MESURE = r'''
import bpy, json
r = {}
for k, f in (("classic", %r), ("bigcatch", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
        n = {}
        for q in o.data.polygons:
            for e in q.edge_keys: n[e] = n.get(e, 0) + 1
        d[o.name] = {"min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)], "tris": len(o.data.loop_triangles), "uv": [u.name for u in o.data.uv_layers],
                     "ouvertes": sum(1 for v in n.values() if v == 1)}
    r[k] = d
print("MESURE_JSON" + json.dumps(r))
'''


def mesurer():
    """réimporte le Classic et ce couteau dans un Blender à part"""
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(ICI, "..", "..", "Knife.fbx"), FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


def fiche(mes, tri):
    m = mes["bigcatch"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    C = list(Fo.C_ANNEAU)
    f = {
        "id": "BigCatch", "nom_affiche": "BIG CATCH", "modele": "KnifeMesh_BigCatch", "fbx": "Knife_BigCatch.fbx",
        "pose_exportee": "prêt à frapper : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y).",
        "groupes": GROUPES,
        "articulations": [
            {"nom": "Avance", "parent": None, "type": "glisse", "axe": [0, *C], "direction": [-1, 0, 0], "direction_outil": "Vector3.xAxis", "min": 0, "max": 0.85},
            {"nom": "Tour", "parent": "Avance", "type": "pivot", "axe": [0, *C], "direction": [-1, 0, 0], "direction_outil": "Vector3.xAxis", "min": -1080, "max": 1080, "libre": True}],
        "sens": "angle + = sens inverse des aiguilles d'une montre à l'écran ; Tour est libre (aucune butée), 0 = prêt à frapper",
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "anneau": {"centre": [0, *C], "rayon_exterieur": Fo.R_EXT, "rayon_interieur": Fo.R_INT, "epaisseur": 2 * Fo.X_ANNEAU},
        "pointe_visible": [0, *Fo.POINTE],
        "lame": {"piece": "Teinte_Lame", "note": "un seul maillage fermé : plat, biseau, contre-tranchant et ardillon. Aucune pièce Poli_.",
                 "centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for n in GROUPES["Tour"]},
        "triangles": sum(tri.values()),
        "textures": {"taille": Pe.RES, "couleur": "BigCatch_Couleur.png", "metal": "BigCatch_Metal.png", "rugosite": "BigCatch_Rugosite.png", "normale": "BigCatch_Normale.png",
                     "emissif": None},
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def rapport(R, tri, mes, f):
    m = mes["bigcatch"]
    L = ["BIG CATCH (BigCatch) : vérification écrite par build_bigcatch.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % (k, v) for k, v in tri.items()]
    L += ["   %-16s %5d   (DA : 7 000 à 9 000 ; contrat : 5 000 à 12 000, aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values())), "",
          "2. MAILLAGES FERMÉS (arêtes ouvertes / arêtes à plus de deux faces), mesuré à la construction puis dans le FBX réimporté"]
    L += ["   %-16s %d / %d      FBX : %d" % (k, a, b, m[k]["ouvertes"]) for k, (a, b) in R["ouvertes"].items()]
    L += ["   ARÊTES OUVERTES SUR LA LAME = %d (un seul maillage soudé : plat, biseau, contre-tranchant, ardillon)" % m["Teinte_Lame"]["ouvertes"], "",
          "3. RAYONS : la lame arrête tout",
          "   %d points de la lame. Perpendiculaire au plat, des deux côtés : %d rayon traverse. Depuis l'oeil du joueur : %d rayon traverse." % R["rayons"],
          "   Vue du jeu, tout le couteau, 9 rayons par pixel d'écran (%d touchent) : jours fermés (surface en pixels, place à l'écran) : %s (attendu : le trou de l'anneau et celui du piton)" % R["trous"], "",
          "4. PIÈCES QUI SE TOUCHENT : profondeur d'enfoncement (0,02 au moins demandé)"]
    L += ["   %-36s %.3f stud  (%d points dedans)" % (k, z, n) for k, (n, z) in R["enfonce"].items()]
    L += ["", "5. LA COURSE DES PIÈCES MOBILES (tout tourne d'un bloc : seul le bras peut être traversé), vrai modèle contre le bras du jeu",
          "   Même rotation que la fiche : écart %.6f" % R["ecart_rotation"]]
    L += ["   Avance %.2f, Tour 0 à 359 degré par degré : %d point du couteau dans le bras au pire (à %d°)" % (a, n, k) for a, (n, k) in R["tour"].items()]
    L += ["   Au repos (Avance 0), le manche est dans le poing : c'est voulu.",
          "   Gestes de la DA rejoués avec ce modèle (part dans le bras quand Avance > 0,80 ; distance la plus courte au réticule, 40 px au moins) :"]
    L += ["     %-24s %4.1f %%   %4.0f px" % (k, 100 * a, b) for k, (a, b) in R["gestes"].items()]
    L += ["   Au repos, à l'écran (1920 x 1080) : x %d à %d, y %d à %d" % tuple(R["ecran"]), "",
          "6. REPÈRES, FBX réimporté dans un Blender à part (écart maximal avec blender/Knife.fbx)"]
    L += ["   Marqueur_%-6s %.6f" % (k, v) for k, v in f["ecart_reperes_classic"].items()]
    L += ["   Axe du tour : %s   Pointe visible : y = %.4f" % (f["reperes"]["Marqueur_AxeTour"], m["Teinte_Lame"]["min"][1]), "",
          "7. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR : " + str({k: d["uv"] for k, d in m.items()}))]
    with open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L))


# ------------------------------------------------------------------ PROGRAMME
if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv and not EN_DIRECT else set()
    if EN_DIRECT:
        O = monter()
        print("BIG CATCH (en direct) : %d triangles" % sum(triangles(O).values()))
    else:
        if not etapes or "textures" in etapes:
            Pe.peindre()
        if not etapes or "modele" in etapes:
            O = monter()
            tri = triangles(O)
            print(tri, sum(tri.values()))
            exporter(O)
            R_ = verifier(O)
            me = mesurer()
            rapport(R_, tri, me, fiche(me, tri))
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "BigCatch.blend"), compress=True, relative_remap=True)
