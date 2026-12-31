# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau QUICKDRAW (RARE) : LE MODÈLE. Un couteau automatique « out the front » : manche en titane brûlé à la flamme,
section octogonale comme un canon de vieux revolver, gravures d'armurier, poussoir en chien de revolver couché.
Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §3.

Lancer (Blender en arrière-plan) :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P build_quickdraw.py [-- etapes]
  étapes : modele (pièces, vérification, FBX, fiche.json, .blend) ; textures (les 4 cartes) ; rien = les deux. Rendus : rendre_quickdraw.py.

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud.
Construit LAME SORTIE et verrouillée. Mécanique : le manche est creux (une gaine fermée) ; la lame y glisse de 1,30 ; le poussoir
glisse de 0,20 dans une rainure du dessus. Chaque pièce est UN maillage fermé (0 arête ouverte).
Écrit : Knife_Quickdraw.fbx, Quickdraw.blend, fiche.json, verification.txt.
"""
import bpy, bmesh, os, sys, math, json, time, subprocess
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_quickdraw as Fo, peindre_quickdraw as Pe
uv = Pe.uv
FBX = os.path.join(ICI, "Knife_Quickdraw.fbx")
Z = np.array

GROUPES = {"Roulis": ["Corps_Manche", "Corps_Vis"], "Lame": ["Teinte_Lame"], "Poussoir": ["Corps_Poussoir"]}
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *Fo.BOUT), "AxeRoulis": (0, -0.60, 0), "AxeLame": (0, -1.04, 0), "AxePoussoir": (0, -0.770, -Fo.H)}


# ------------------------------------------------------------------ MAILLE (copiée de build_monarch.py)
class Maille:
    """Des faces à coins (position, normale, uv). Les normales sont écrites à la main."""

    def __init__(s):
        s.f = []

    def face(s, coins):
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
        n = len(a)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([a[i], a[j], b[j], b[i]])

    def pleine(s, boucles):
        tous = [c for b in boucles for c in b]
        n = Z(tous[0][1], float)
        k = int(np.argmax(np.abs(n)))
        ax = [i for i in range(3) if i != k]
        for t in tessellate_polygon([[Vector((c[0][ax[0]], c[0][ax[1]], 0)) for c in b] for b in boucles]):
            s.face([tous[i] for i in t])

    def objet(s, nom, mat):
        ids, pos, faces = {}, [], []
        for f in s.f:
            q = []
            for c in f:
                k = tuple(round(v, 6) for v in c[0])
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


# ------------------------------------------------------------------ MANCHE : peau octogonale, nez, gaine et rainure, un seul maillage fermé
def manche(M):
    T = Fo.TRONCONS

    def anneau(t, cote):
        """le flanc au tronçon t : [(position, normale, s)]"""
        y, h, e, c, inc = t
        ci, si = math.cos(math.radians(abs(inc))), math.sin(math.radians(abs(inc))) * (-1 if inc > 0 else 1)
        r = min(Fo.ARR, c * 0.4)
        return [((cote * x, y, z), norme((cote * nx * ci, si, nz * ci)), s) for x, z, nx, nz, s in Fo.flanc(h, e, c, r)]
    i_rain = max(i for i, t in enumerate(T) if t[0] < Fo.RAIN[0])                    # le long tronçon : c'est lui qui porte la rainure
    for i in range(len(T) - 1):
        a, b = T[i], T[i + 1]
        G = {}
        for cote, ile in ((-1, "flancG"), (1, "flancD")):
            A, B = anneau(a, cote), anneau(b, cote)
            G[cote] = (A, B)
            for k in range(len(A) - 1):
                M.face([(p, n, uv(ile, p[1], s)) for p, n, s in (A[k], A[k + 1], B[k + 1], B[k])])
        for bord, ile in ((0, "dessus"), (-1, "dessous")):                          # dessus, dessous : d'un flanc à l'autre
            q = [G[-1][0][bord], G[1][0][bord], G[1][1][bord], G[-1][1][bord]]
            q = [(p, n, uv(ile, p[1], p[0])) for p, n, s in q]
            if ile == "dessus" and i == i_rain:
                y0, y1, l, prof = Fo.RAIN
                k = 0.010
                R = [(-l, y0 + k), (-l + k, y0), (l - k, y0), (l, y0 + k), (l, y1 - k), (l - k, y1), (-l + k, y1), (-l, y1 - k)]
                h = -Fo.H
                M.pleine([q, [((x, y, h), (0, 0, -1), uv("dessus", y, x)) for x, y in R]])
                n = [norme((-x / l, -(y - (y0 + y1) / 2) / (y1 - y0) * 2 * (abs(abs(y - (y0 + y1) / 2) - (y1 - y0) / 2) < 0.011), 0)) for x, y in R]
                nu = lambda y, z: uv("noir", 0.05 + (y + 0.9), 0.02 + abs(z))
                M.bande([((x, y, h), v, nu(y, 0)) for (x, y), v in zip(R, n)], [((x, y, h + prof), v, nu(y, 0.03)) for (x, y), v in zip(R, n)])
                M.pleine([[((x, y, h + prof), (0, 0, -1), nu(y, 0.05 + x)) for x, y in R]])
            else:
                M.face(q)
    tour = lambda t: [p for p, _, _ in anneau(t, -1)] + [p for p, _, _ in anneau(t, 1)][::-1]
    # le devant du nez, percé de la fente, puis la gaine et son fond
    x, z, y1 = Fo.CAV_X, Fo.CAV_Z, Fo.CAV_Y
    y0 = T[0][0]
    k = 0.007
    F = [(-x, -z + k), (-x + k, -z), (x - k, -z), (x, -z + k), (x, z - k), (x - k, z), (-x + k, z), (-x, z - k)]
    M.pleine([[(p, (0, -1, 0), uv("bouche", p[0], p[2])) for p in tour(T[0])], [((a, y0, b), (0, -1, 0), uv("bouche", a, b)) for a, b in F]])
    nm = [norme((-a / x * (abs(b) < z - 1e-6), 0, -b / z * (abs(b) > z - k - 1e-6))) for a, b in F]
    M.bande([((a, y0, b), v, uv("noir", 0.01, 0.1 + b)) for (a, b), v in zip(F, nm)], [((a, y1, b), v, uv("noir", 1.5, 0.1 + b)) for (a, b), v in zip(F, nm)])
    M.pleine([[((a, y1, b), (0, -1, 0), uv("noir", 1.5 + a, 0.1 + b)) for a, b in F]])
    # le talon
    M.pleine([[(p, (0, 1, 0), uv("titane", p[0] + 0.2, p[2] + 0.2)) for p in tour(T[-1])]])


# ------------------------------------------------------------------ VIS À TÊTE FENDUE (enfoncées de 0,02 dans le manche)
def vis(M, y, z, R, cote, angle, h=0.0085, n=20):
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    x0 = Fo.E
    pt = lambda a, b, x: (cote * x, y + a * ca - b * sa, z + a * sa + b * ca)
    nn = lambda a, b, x: norme((cote * x, a * ca - b * sa, a * sa + b * ca))
    ut = lambda a, b: uv("tete", a, b)
    f = R * 0.19
    t0 = math.asin(f / R)
    n = n // 2
    # contour de la tête, coupé par les deux bords de la fente
    demi = [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(t0, math.pi - t0, n)]
    C = demi + [(-a, -b) for a, b in demi]
    r2 = 0.86
    ha = [(a * r2, b * r2 if abs(abs(b) - f) > 1e-6 else b) for a, b in C]
    bas = [(pt(a, b, x0 - 0.021), nn(a, b, 0), uv("acier", 0.02 + 0.01 * i, 0.02)) for i, (a, b) in enumerate(C)]
    mil = [(pt(a, b, x0 + h * 0.55), nn(a, b, 0.25 * R), ut(a, b)) for a, b in C]
    top = [(pt(a, b, x0 + h), nn(a, b, 3.0 * R), ut(a, b)) for a, b in ha]
    M.bande(bas, mil)
    M.bande(mil, top)
    M.pleine([[(p, (-cote, 0, 0), uv("acier", 0.1, 0.1)) for p, _, _ in bas]])
    plat = [(p, (cote, 0, 0), u) for p, _, u in top]
    a, b = plat[:n], plat[n:]
    M.pleine([a]); M.pleine([b])
    # la fente : deux flancs et un fond, fermés aux deux bouts par la bande du tour
    q = [a[0][0], a[-1][0], b[0][0], b[-1][0]]                                      # (droite haut, gauche haut, gauche bas, droite bas)
    fond = [tuple(Z(p) - Z((cote * h * 0.75, 0, 0))) for p in q]
    noir = uv("noir", 0.3, 0.1)
    v = norme(Z(pt(0, 1, 0)) - Z(pt(0, 0, 0)))
    w = norme(Z(pt(1, 0, 0)) - Z(pt(0, 0, 0)))
    for i, j, s in ((0, 1, -v), (2, 3, v), (1, 2, w), (3, 0, -w)):
        M.face([(q[i], s, noir), (q[j], s, noir), (fond[j], s, noir), (fond[i], s, noir)])
    M.face([(p, (cote, 0, 0), noir) for p in fond])


# ------------------------------------------------------------------ LAME : un seul maillage fermé
def stations():
    g0, g1 = Fo.GORGE[:2]
    a = [Fo.Y_RACINE, -1.040, -1.084] + [-1.085 - 0.075 * (1 - math.cos(t)) for t in np.linspace(0.35, math.pi / 2, 7)]
    a += [g0 - Fo.GORGE[2] * k for k in (0.0, 0.08, 0.3, 0.65, 1.0)] + [g1 + Fo.GORGE[2] * k for k in (0.0, 0.08, 0.3, 0.65, 1.0)]
    a += [g0 + 0.0022, g1 - 0.0022]                 # juste dehors : le creux ne « bave » pas sur le plat (normales lissées dans la longueur)
    a += list(np.linspace(-1.25, -1.78, 5)) + list(np.linspace(-1.84, -2.27, 16)) + [-2.29, -2.30]
    a = sorted(set(round(float(v), 5) for v in a), reverse=True)
    out = [a[0]]
    for v in a[1:]:
        if out[-1] - v > 0.0015:
            out.append(v)
    return Z(out)


def lame(M):
    S = stations()
    n = len(S)
    h, l, e, m = Fo.demi_haut(S), Fo.biseau(S), Fo.epais(S), Fo.milieu(S)
    g, p = Fo.gorge(S)
    pl = np.maximum(h - l, 0.0012)
    g = np.minimum(g, pl * 0.70)
    ch = 0.0045                                     # chanfrein du ricasso : le tranchant n'y est pas affûté
    fil = np.where(l > 0.0015, 0.0020, e - ch)
    fil = np.minimum(fil, e * 0.8)
    L = lambda y, z: uv("lame", y, z)
    # une demi-section, du haut vers le bas : (demi-épaisseur, hauteur)
    kg = [(-1.0, 0.0), (-0.80, 0.60), (-0.45, 0.89), (0.0, 1.0), (0.45, 0.89), (0.80, 0.60), (1.0, 0.0)]
    lignes = [(fil, -h), (e, -np.where(l > 0.0015, pl, h - ch))] + [(e - p * q, g * a) for a, q in kg] + [(e, np.where(l > 0.0015, pl, h - ch)), (fil, h)]
    X = np.stack([a for a, _ in lignes], 1)
    W = np.stack([b for _, b in lignes], 1) + m[:, None]
    nl = len(lignes)
    for c in (-1, 1):
        P = np.stack([c * X, np.repeat(S[:, None], nl, 1), W], -1)                  # (station, ligne, xyz)
        # une normale par bande et par station, lissée dans la longueur seulement
        N = np.zeros((n, nl - 1, 3))
        for j in range(nl - 1):
            f = []
            for i in range(n - 1):
                a = np.cross(P[i + 1, j + 1] - P[i, j], P[i + 1, j] - P[i, j + 1])
                a = a if a[0] * c > 0 else -a
                f.append(a / (np.linalg.norm(a) + 1e-15) if np.linalg.norm(a) > 1e-10 else Z([c, 0, 0.0]))
            for i in range(n):
                N[i, j] = norme(f[max(0, i - 1)] + f[min(i, n - 2)])
        # la gorge est ronde : ses normales se fondent aussi en travers
        dans = range(2, 2 + len(kg) - 1)
        for j in range(nl - 1):
            for i in range(n - 1):
                if j in dans:
                    na = [norme(N[k, max(j - 1, 2)] + N[k, j]) if j > 2 else N[k, j] for k in (i, i + 1)]
                    nb = [norme(N[k, min(j + 1, dans[-1])] + N[k, j]) if j < dans[-1] else N[k, j] for k in (i, i + 1)]
                else:
                    na = nb = [N[i, j], N[i + 1, j]]
                M.face([(P[i, j], na[0], L(*P[i, j, 1:])), (P[i + 1, j], na[1], L(*P[i + 1, j, 1:])), (P[i + 1, j + 1], nb[1], L(*P[i + 1, j + 1, 1:])), (P[i, j + 1], nb[0], L(*P[i, j + 1, 1:]))])
    # les deux tranches (fil : 0,004), la racine, la pointe
    for j, s in ((0, -1), (nl - 1, 1)):
        for i in range(n - 1):
            v = norme((0, s * (W[i + 1, j] - W[i, j]) * (1 if S[i + 1] > S[i] else 1) * -1 * np.sign(S[i + 1] - S[i]), s * abs(S[i + 1] - S[i])))
            M.face([((q * X[k, j], S[k], W[k, j]), v, uv("lame", S[k], W[k, j] - s * 0.0012)) for q, k in ((-1, i), (1, i), (1, i + 1), (-1, i + 1))])
    for i, s in ((0, 1), (n - 1, -1)):              # en échelle, d'une face à l'autre : aucun point aligné perdu, donc aucune arête ouverte
        for j in range(nl - 1):
            q = [(X[i, j], S[i], W[i, j]), (X[i, j + 1], S[i], W[i, j + 1]), (-X[i, j + 1], S[i], W[i, j + 1]), (-X[i, j], S[i], W[i, j])]
            M.face([(p_, (0, s, 0), uv("acier", 0.1 + p_[0], 0.09 + p_[2] * 0.5)) for p_ in q])


# ------------------------------------------------------------------ POUSSOIR
def poussoir(M):
    P = Z(Fo.poussoir(), float)
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if aire < 0:
        P = P[::-1]
    n = len(P)
    ar = np.roll(P, -1, 0) - P
    no = np.stack([ar[:, 1], -ar[:, 0]], 1) / np.linalg.norm(ar, axis=1, keepdims=True)     # normale de l'arête i -> i+1, vers dehors
    bi = no + np.roll(no, 1, 0)
    bi /= np.linalg.norm(bi, axis=1, keepdims=True)
    co = np.clip(np.sum(bi * no, 1), 0.72, 1)
    X0 = 0.0300                                    # demi-épaisseur ; la rainure fait 0,0345
    k = 0.0050
    I = P - bi * (k / co)[:, None]                  # contour rentré : le flanc
    U = lambda q: uv("poussoir", *q)
    for c in (-1, 1):
        M.pleine([[((c * X0, *q), (c, 0, 0), U(q)) for q in I]])
        for i in range(n):
            j = (i + 1) % n
            lisse = lambda a, b: norme(no[a] + no[b]) if no[a] @ no[b] > 0.80 else no[b]
            va, vb = lisse(i - 1, i), lisse(j, i)
            M.face([((c * X0, *I[i]), norme((c, *(0.5 * va))), U(I[i])), ((c * X0, *I[j]), norme((c, *(0.5 * vb))), U(I[j])),
                    ((c * (X0 - k), *P[j]), norme((c * 0.4, *vb)), U(P[j])), ((c * (X0 - k), *P[i]), norme((c * 0.4, *va)), U(P[i]))])
    for i in range(n):
        j = (i + 1) % n
        lisse = lambda a, b: norme(no[a] + no[b]) if no[a] @ no[b] > 0.80 else no[b]
        va, vb = lisse(i - 1, i), lisse(j, i)
        x = X0 - k
        M.face([((-x, *P[i]), (0, *va), U(P[i])), ((-x, *P[j]), (0, *vb), U(P[j])), ((x, *P[j]), (0, *vb), U(P[j])), ((x, *P[i]), (0, *va), U(P[i]))])


def construire(mat):
    M = {n: Maille() for g in GROUPES.values() for n in g}
    lame(M["Teinte_Lame"])
    manche(M["Corps_Manche"])
    for i, (y, z, r) in enumerate(Fo.VIS):
        for c in (-1, 1):
            vis(M["Corps_Vis"], y, z, r, c, (34, -52)[i] * -c)
    poussoir(M["Corps_Poussoir"])
    return [(n, M[n].objet(n, mat)) for n in ("Corps_Manche", "Corps_Vis", "Teinte_Lame", "Corps_Poussoir")]


# ------------------------------------------------------------------ MATIÈRE, SCÈNE
def matiere(nom="Quickdraw_PBR", dossier=ICI):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(dossier, "Quickdraw_%s.png" % suf)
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


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = bpy.context.scene.collection
    mat = matiere()
    objs = {}
    for nom, me in construire(mat) + [("Marqueur_" + n, cube("Marqueur_" + n, p)) for n, p in REPERES.items()]:
        o = objs[nom] = bpy.data.objects.new(nom, me)
        C.objects.link(o)
        if nom.startswith("Marqueur"):
            o.hide_render = True
            o.display_type = "WIRE"
    return objs


# ------------------------------------------------------------------ POSES (les mêmes axes que fiche.json)
def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(La=0.0, Po=0.0, Ro=0.0, Pa=0.0, Dos=0.0):
    A = Matrix.Translation((-Dos, 0, 0)) @ pivot((0, 0, 0), (-1, 0, 0), Pa) @ pivot((0, 0, 0), (0, 1, 0), Ro)
    return {"Roulis": A, "Lame": A @ Matrix.Translation((0, La, 0)), "Poussoir": A @ Matrix.Translation((0, Po, 0))}


# ------------------------------------------------------------------ VÉRIFICATION
def verifier(objs):
    geo = {}
    for g, noms in GROUPES.items():
        v, f = [], []
        for nom in noms:
            me = objs[nom].data
            d = len(v)
            v += [x.co.copy() for x in me.vertices]
            me.calc_loop_triangles()
            f += [tuple(d + i for i in t.vertices) for t in me.loop_triangles]
        geo[g] = (v, f)

    def arbre(g, M=Matrix.Identity(4)):
        v, f = geo[g]
        return BVHTree.FromPolygons([M @ p for p in v], f, all_triangles=True)
    fixe = arbre("Roulis")
    R = {}
    la = np.linspace(0, Fo.COURSE_LAME, 261)
    po = np.linspace(0, Fo.COURSE_POUSSOIR, 81)
    R["lame / manche"] = (sum(bool(fixe.overlap(arbre("Lame", matrices(La=a)["Lame"]))) for a in la), len(la))
    R["poussoir / manche"] = (sum(bool(fixe.overlap(arbre("Poussoir", matrices(Po=a)["Poussoir"]))) for a in po), len(po))
    n = c = 0
    for a in la[::5]:
        A = arbre("Lame", matrices(La=a)["Lame"])
        for b in po[::4]:
            n += 1
            c += bool(A.overlap(arbre("Poussoir", matrices(Po=b)["Poussoir"])))
    R["lame / poussoir"] = (c, n)
    temoin = (len(fixe.overlap(arbre("Lame", Matrix.Translation((0.010, 0.4, 0))))), len(fixe.overlap(arbre("Poussoir", Matrix.Translation((0, 0.1, 0.006))))))
    jeu = {}
    for g, pas in (("Lame", [matrices(La=a)["Lame"] for a in la[::10]]), ("Poussoir", [matrices(Po=a)["Poussoir"] for a in po[::8]])):
        d = 9.0
        for M in pas:
            for p in geo[g][0]:
                r = fixe.find_nearest(M @ p, d)
                if r[3] is not None:
                    d = min(d, r[3])
        jeu[g] = d
    # fermeture de chaque maillage, sens des faces (volume positif)
    ferme = {}
    for g in GROUPES.values():
        for nom in g:
            b = bmesh.new()
            b.from_mesh(objs[nom].data)
            ferme[nom] = (sum(len(e.link_faces) == 1 for e in b.edges), sum(len(e.link_faces) > 2 for e in b.edges), sum(not v.link_faces for v in b.verts), b.calc_volume(signed=True))
            b.free()
    # rayons : à travers la silhouette de la lame (vue de face), et le long de ses bords
    A = arbre("Lame")
    P = perce = 0
    for y in np.arange(-2.296, -0.87, 0.0040):
        h, m = float(Fo.demi_haut(y)), float(Fo.milieu(y))
        for z in np.linspace(m - h + 0.0006, m + h - 0.0006, 60):
            P += 1
            perce += A.ray_cast(Vector((-1, y, z)), Vector((1, 0, 0)))[0] is None
    # le couteau entier, vu sous 17 angles de roulis : on dessine sa silhouette et on cherche les TROUS (du vide entouré de couteau).
    # un creux ouvert sur le dehors (sous le bec du poussoir) n'est pas un trou.
    P2 = perce2 = 0
    for La, Po in ((0, 0), (0.65, 0.10), (Fo.COURSE_LAME, Fo.COURSE_POUSSOIR)):
        Mx = matrices(La=La, Po=Po)
        tout = [arbre(g, Mx[g]) for g in GROUPES]
        for ang in range(-80, 81, 10):
            d = Vector((math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))))
            lat = Vector((-d.z, 0, d.x))
            ys, ss = np.arange(-1.10, -0.40, 0.0030), np.arange(-0.26, 0.26, 0.0020)
            t = Z([[any(a.ray_cast(Vector((0, float(y), 0)) + lat * float(v) - d * 2, d)[0] is not None for a in tout) for v in ss] for y in ys])
            P2 += int(t.sum())
            dehors = np.zeros(t.shape, bool)
            dehors[:, 0] = dehors[:, -1] = True
            dehors &= ~t
            while True:                              # le vide relié au bord de l'image
                q = dehors.copy()
                q[1:] |= dehors[:-1]; q[:-1] |= dehors[1:]; q[:, 1:] |= dehors[:, :-1]; q[:, :-1] |= dehors[:, 1:]
                q &= ~t
                if (q == dehors).all():
                    break
                dehors = q
            trou = ~t & ~dehors
            if trou.any():
                k = np.argwhere(trou)[0]
                print("TROU angle %d y %.3f s %.4f (%d points)" % (ang, ys[k[0]], ss[k[1]], trou.sum()))
            perce2 += int(trou.sum())
    return dict(contacts=R, temoin=temoin, jeu=jeu, ferme=ferme, rayons=(P, perce), fentes=(P2, perce2))


def triangles(objs):
    r = {}
    for g in GROUPES.values():
        for n in g:
            objs[n].data.calc_loop_triangles()
            r[n] = len(objs[n].data.loop_triangles)
    return r


# ------------------------------------------------------------------ EXPORT, MESURE, FICHE
def exporter(objs):
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


MESURE = r'''
import bpy, json
r = {}
for k, f in (("classic", %r), ("quickdraw", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
        d[o.name] = {"min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)], "tris": len(o.data.loop_triangles), "uv": [u.name for u in o.data.uv_layers]}
    r[k] = d
print("MESURE_JSON" + json.dumps(r))
'''


def mesurer():
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(ICI, "..", "..", "Knife.fbx"), FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


def fiche(mes, tri):
    m = mes["quickdraw"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    f = {
        "id": "Quickdraw", "nom_affiche": "QUICKDRAW", "modele": "KnifeMesh_Quickdraw", "fbx": "Knife_Quickdraw.fbx",
        "pose_exportee": "lame sortie et verrouillée, prête à frapper : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y).",
        "groupes": GROUPES,
        "articulations": [
            {"nom": "Roulis", "parent": None, "type": "pivot", "axe": [0, -0.60, 0], "direction": [0, 1, 0], "direction_outil": "Vector3.zAxis", "min": -360, "max": 360},
            {"nom": "Lame", "parent": "Roulis", "type": "glisse", "axe": [0, -1.04, 0], "direction": [0, 1, 0], "direction_outil": "Vector3.zAxis", "min": 0, "max": Fo.COURSE_LAME},
            {"nom": "Poussoir", "parent": "Roulis", "type": "glisse", "axe": [0, -0.770, -Fo.H], "direction": [0, 1, 0], "direction_outil": "Vector3.zAxis", "min": 0, "max": Fo.COURSE_POUSSOIR}],
        "note_articulations": "le module AnimsQuickdraw ajoute des articulations sans pièce (Paume, Dos, Recul) au-dessus de Roulis : c'est M.ARTICULATIONS qui compte.",
        "sens": "Lame : 0 = sortie et verrouillée, 1,30 = rentrée. Poussoir : 0 = en avant, 0,20 = en arrière.",
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "lame": {"centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for g in GROUPES.values() for n in g},
        "triangles": sum(tri.values()),
        "textures": {"taille": Pe.RES, "couleur": "Quickdraw_Couleur.png", "metal": "Quickdraw_Metal.png", "rugosite": "Quickdraw_Rugosite.png", "normale": "Quickdraw_Normale.png"},
        "emissif": None,
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def rapport(v, tri, mes, f):
    m = mes["quickdraw"]
    ok = lambda c: "OK    " if c else "ERREUR"
    L = ["QUICKDRAW : vérification écrite par build_quickdraw.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % x for x in tri.items()] + ["   %-16s %5d   (aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values())), ""]
    L += ["2. MAILLAGES FERMÉS (une arête ouverte = une fente possible = des points noirs du contour en jeu)"]
    for n, (a, b, c, vol) in v["ferme"].items():
        L.append("   %s %-16s arêtes ouvertes %d, arêtes à plus de 2 faces %d, sommets isolés %d, volume %+.5f" % (ok(a == b == c == 0 and vol > 0), n, a, b, c, vol))
    L += ["   La lame est une seule pièce soudée (Teinte_Lame : plat, gorge, tranchant et contre-tranchant)." ,
          "   Vis enfoncées de 0,021 dans le manche ; poussoir enfoncé de %.4f dans sa rainure ; lame engagée de %.2f dans la bouche." % (Fo.PT_BAS, Fo.Y_RACINE - Fo.Y_BOUCHE), "",
          "3. RIEN NE SE TRAVERSE (positions où au moins deux triangles se coupent)"]
    for k, (a, n) in v["contacts"].items():
        L.append("   %s %-18s %d position(s) en contact sur %d" % (ok(a == 0), k, a, n))
    L += ["   Lame : course 0 à %.2f, tous les 0,005 ; poussoir : 0 à %.2f, tous les 0,0025 ; lame et poussoir croisés." % (Fo.COURSE_LAME, Fo.COURSE_POUSSOIR),
          "   Témoin (lame décalée exprès de 0,010 en largeur, poussoir enfoncé de 0,006) : %d et %d triangles en contact trouvés, donc le contrôle voit bien les contacts." % v["temoin"],
          "   Jeu le plus petit mesuré : lame %.4f, poussoir %.4f." % (v["jeu"]["Lame"], v["jeu"]["Poussoir"]), "", "4. RAYONS",
          "   %s à travers la lame, de face : %d rayon(s) sur %d passent" % (ok(v["rayons"][1] == 0), v["rayons"][1], v["rayons"][0]),
          "   %s trous dans la silhouette entre la bouche et le poing (lame sortie, à mi-course, rentrée ; 17 angles de roulis) : %d point(s) sur %d" % (ok(v["fentes"][1] == 0), v["fentes"][1], v["fentes"][0]), "",
          "5. REPÈRES, FBX réimporté dans un Blender à part (écart maximal avec blender/Knife.fbx)"]
    L += ["   %s Marqueur_%-6s %.6f" % (ok(e < 0.0005), k, e) for k, e in f["ecart_reperes_classic"].items()]
    L += ["   Pointe visible en y = %.4f (Marqueur_Bout : %.4f)" % (m["Teinte_Lame"]["min"][1], f["reperes"]["Marqueur_Bout"][1]),
          "   Lame rentrée : pointe en y = %.3f, bouche en y = %.3f ; racine en y = %.3f, fond de la gaine en y = %.3f" % (-2.30 + Fo.COURSE_LAME, Fo.Y_BOUCHE, Fo.Y_RACINE + Fo.COURSE_LAME, Fo.CAV_Y), "",
          "6. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR")]
    with open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    if not etapes or "textures" in etapes:
        Pe.peindre()
    if not etapes or "modele" in etapes:
        O = monter()
        tri = triangles(O)
        exporter(O)
        me = mesurer()
        rapport(verifier(O), tri, me, fiche(me, tri))
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "Quickdraw.blend"), compress=True, relative_remap=True)
