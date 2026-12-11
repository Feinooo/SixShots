# MAP « SNOWGLOBE » — Six Shots (6e map, la map de Noël ; va avec le bundle « Hollyquill »)
# Une place de village de Noël enneigée, en plein jour lumineux, même style que GRIDLOCK / TOYBOX / PORT CARGO :
# blocs nets, arêtes vives, couleurs franches, peu de détails mais bien choisis, décor riche au bord et en hauteur.
#
# PLAN (x = est, y = nord ; symétrie par rotation de 180° autour du centre, comme GRIDLOCK ; arène 208 x 208) :
#   - centre « la Place du Sapin » : grand sapin décoré (boules, festons dorés, étoile) dans un bac en bois, au
#     milieu d'une patinoire octogonale plate (décor) ; cadeaux au pied du sapin et bandes de patinoire (couverts
#     de poitrine), 4 boules de Noël géantes ; guirlandes lumineuses du sapin aux toits du marché (en hauteur) ;
#   - le MARCHÉ DE NOËL : 4 rangées de 5 échoppes en moulinet autour de la place (couverts pleins, sorties en biais) ;
#   - nord : l'ATELIER DU PÈRE NOËL (grange rouge, 6 ouvertures, établi, vitrines de jouets) ; devant, le TRAÎNEAU
#     chargé de cadeaux avec le Père Noël dessus ; sud (= rotation) : la POSTE (même bâtiment en vert) et un
#     traîneau chargé d'une hotte ;
#   - nord-ouest / sud-est : la MAISON EN PAIN D'ÉPICES, bonshommes de neige, fort de neige, piles de cadeaux ;
#   - nord-est / sud-ouest : chalets du marché, piles de cadeaux, bonhomme de neige ;
#   - est / ouest : la TERRASSE DE LUGE (bois enneigé, 8 studs, rampe, barrières pleines), kiosque, tours de
#     cadeaux, chalet, tas de bûches ;
#   - enceinte : maisons à pignon (rouge / vert / crème / bois) aux toits enneigés, fenêtres éclairées, couronnes,
#     guirlandes d'ampoules, lampadaires sucre d'orge contre les murs, tours d'angle ; horizon : plaine de neige.
#
# Chaîne (comme GRIDLOCK) : visuel fusionné par famille et par zone (MeshParts), collisions EXACTES en JSON
# (boîtes, coins, cylindres, boules) posées invisibles par l'installeur. Pièges des « filets blancs » repris de
# GRIDLOCK : pieds enterrés (ENTERRE), cadres affleurants + tenons cachés, aucune face coplanaire superposée
# (verifier_coplanaires() doit dire 0).
#
# Unités : 1 unité Blender = 1 stud. Blender (x, y, z) -> Roblox (x, z, -y).
# Tout (construction, verifs.txt, FBX + JSON, rendus) :
#   blender -b --factory-startup -P map_snowglobe.py -- <dossier_sortie> --export --rendus [--vue=oeil_3 ...]
# Vérifs seules (sans Blender, python de Blender) : python -I map_snowglobe.py [--verifs] [--debug plan.png]
# Textures : python -I snowglobe_textures.py ; installeur : python -I snowglobe_installer_gen.py
import json, math, os, sys

try:
    import bpy, bmesh
except ImportError:
    bpy = None

SCENE = "Map_Snowglobe"
COLL = "Snowglobe"
ID = "snowglobe"
DOSSIER = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\Users\User\Documents\SixShots\blender\maps\snowglobe"
TEX = os.path.join(DOSSIER, "textures")
D = 104          # face intérieure de l'enceinte (arène 208 x 208)
ENTERRE = 1.0    # pied enterré des pièces posées au sol (visuel seulement : pas de filet de lumière au pied)
PI = math.pi

# familles : (tuile monde en studs, couleur d'aperçu = teinte SurfaceAppearance proposée, texture de relief)
FAMILLES = {
    "neige": (16, (225, 234, 252), None),
    "rouge": (8, (196, 40, 48), "Snowglobe_rouge_normal.png"),
    "vert":  (8, (38, 128, 78), "Snowglobe_vert_normal.png"),
    "bois":  (8, (190, 128, 78), "Snowglobe_bois_normal.png"),
    "creme": (8, (244, 230, 204), None),
    "sapin": (4, (44, 138, 80), None),
    "glace": (16, (196, 228, 248), None),
    "deco":  (None, (255, 255, 255), None),
}

# ---------------------------------------------------------------------------------------------------------
# ATLAS « deco » (doit rester identique à snowglobe_textures.py)
# ---------------------------------------------------------------------------------------------------------
CASES = {}
for _i, _n in enumerate(["rouge", "rouge_fonce", "vert", "vert_fonce", "or", "or_clair", "blanc", "noir"]):
    CASES[_n] = (_i, 0)
for _i, _n in enumerate(["peau", "joue", "carotte", "brun", "argent", "bleu", "creme", "gris"]):
    CASES[_n] = (_i, 1)
for _i, _n in enumerate(["ampoule_rouge", "ampoule_verte", "ampoule_or", "ampoule_bleue", "lumiere", "rose", "violet", "bleu_glace"]):
    CASES[_n] = (_i, 2)
EMBALLAGES = ["R", "V", "B", "O", "C", "S"]
RUBAN = {"R": "or", "V": "rouge", "B": "vert", "O": "rouge", "C": "blanc", "S": "vert"}
for _i, _w in enumerate(EMBALLAGES):
    CASES["cadeau_%s_dessus" % _w] = (_i, 3)
    CASES["cadeau_%s_cote" % _w] = (_i, 4)
CASES["sucre_orge"] = (6, 3)
CASES["echarpe"] = (7, 3)
CASES["fenetre"] = (6, 4)
CASES["lanterne"] = (7, 4)
for _i, _n in enumerate(["porte_rouge", "porte_verte", "porte_bois", "vitrine", "enseigne_etoile", "enseigne_cadeau", "fenetre_atelier", "bois_fonce"]):
    CASES[_n] = (_i, 5)
for _i, _n in enumerate(["pain_epice", "pain_epice_fenetre", "ecorce", "buche", "bonbon", "vitrine_jouets", "vitrine_sucres", "porte_chocolat"]):
    CASES[_n] = (_i, 6)
CASES["bande"] = (0, 7)
MARGE = 0.06

def uv_case(nom, a, b):
    c, r = CASES[nom]
    return ((c + MARGE + a * (1 - 2 * MARGE)) / 8.0, (7 - r + MARGE + b * (1 - 2 * MARGE)) / 8.0)

def uv_teinte(nom):
    return uv_case(nom, 0.5, 0.5)

# couleur des éclats d'impact pour les teintes de l'atlas (collisions des objets « deco »)
COUL_DECO = {"rouge": (206, 36, 48), "vert": (34, 128, 74), "or": (226, 172, 62), "blanc": (246, 248, 255),
             "noir": (36, 36, 44), "brun": (104, 64, 40), "rouge_fonce": (150, 22, 34),
             "cadeau_R": (206, 36, 48), "cadeau_V": (30, 132, 78), "cadeau_B": (246, 246, 250),
             "cadeau_O": (234, 182, 70), "cadeau_C": (84, 160, 236), "cadeau_S": (230, 120, 128)}

# ---------------------------------------------------------------------------------------------------------
# GÉOMÉTRIE en python pur : un Geo = sommets + faces (+ UV par face, None = UV « monde » de la famille)
# ---------------------------------------------------------------------------------------------------------
class Geo:
    def __init__(self):
        self.v, self.f, self.uv, self.lisse = [], [], [], []

    def add(self, verts, faces, uvs=None, lisse=False):
        o = len(self.v)
        self.v += [(float(p[0]), float(p[1]), float(p[2])) for p in verts]
        for k, f in enumerate(faces):
            self.f.append(tuple(i + o for i in f))
            self.uv.append(None if uvs is None else uvs[k])
            self.lisse.append(lisse)
        return self

    def merge(self, g):
        o = len(self.v)
        self.v += g.v
        self.f += [tuple(i + o for i in f) for f in g.f]
        self.uv += g.uv
        self.lisse += g.lisse
        return self

    def map(self, fn):
        g = Geo()
        g.v = [fn(p) for p in self.v]
        g.f, g.uv, g.lisse = list(self.f), list(self.uv), list(self.lisse)
        return g


def _face_ab(n_axe, signe, p, bb):
    # coordonnées (a, b) dans [0,1] d'un point sur une face de boîte, vue de l'extérieur (a vers la droite, b vers le haut)
    x0, x1, y0, y1, z0, z1 = bb
    w = lambda v, a0, a1: (v - a0) / (a1 - a0) if a1 > a0 else 0.5
    x, y, z = p
    if n_axe == 2:
        return (w(x, x0, x1), w(y, y0, y1))
    if n_axe == 1:
        return ((w(x, x0, x1) if signe < 0 else 1 - w(x, x0, x1)), w(z, z0, z1))
    return ((w(y, y0, y1) if signe > 0 else 1 - w(y, y0, y1)), w(z, z0, z1))


BOITE_F = [((0, 2, 3, 1), 2, -1), ((4, 5, 7, 6), 2, 1), ((0, 1, 5, 4), 1, -1), ((2, 6, 7, 3), 1, 1), ((0, 4, 6, 2), 0, -1), ((1, 3, 7, 5), 0, 1)]

def g_boite(x0, x1, y0, y1, z0, z1, uv=None):
    # uv : None (monde) | ("teinte", nom) | ("panneau", case, teinte_cotes, axe_avant) | ("cadeau", emballage)
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    bb = (x0, x1, y0, y1, z0, z1)
    uvs = None
    if uv is not None:
        uvs = []
        L = max(x1 - x0, y1 - y0, z1 - z0)
        for f, ax, sg in BOITE_F:
            if uv[0] == "teinte":
                uvs.append([uv_teinte(uv[1])] * 4)
            elif uv[0] == "cotes":
                # les 4 côtés reçoivent la case entière, dessus / dessous une teinte
                if ax != 2:
                    uvs.append([uv_case(uv[1], *_face_ab(ax, sg, V[i], bb)) for i in f])
                else:
                    uvs.append([uv_teinte(uv[2])] * 4)
            elif uv[0] == "panneau":
                if ax == uv[3]:
                    uvs.append([uv_case(uv[1], *_face_ab(ax, sg, V[i], bb)) for i in f])
                else:
                    uvs.append([uv_teinte(uv[2])] * 4)
            elif uv[0] == "cadeau":
                cas = "cadeau_%s_%s" % (uv[1], "dessus" if ax == 2 else "cote")
                dims = {2: (x1 - x0, y1 - y0), 1: (x1 - x0, z1 - z0), 0: (y1 - y0, z1 - z0)}[ax]
                res = []
                for i in f:
                    a, b = _face_ab(ax, sg, V[i], bb)
                    a = 0.5 + (a - 0.5) * dims[0] / L
                    b = 0.5 + (b - 0.5) * dims[1] / L
                    res.append(uv_case(cas, a, b))
                uvs.append(res)
    return Geo().add(V, [f for f, _, _ in BOITE_F], uvs)


def g_extrude(profil, plan, d0, d1, uv=None, lisse=False):
    # profil (a, b) dans le plan « xz » (extrudé le long de y) ou « yz » (le long de x), faces latérales + 2 couvercles
    n = len(profil)
    aire = sum(profil[i][0] * profil[(i + 1) % n][1] - profil[(i + 1) % n][0] * profil[i][1] for i in range(n))
    if aire < 0:
        profil = profil[::-1]
    if plan == "xz":
        P = lambda a, b, d: (a, d, b)
    else:
        P = lambda a, b, d: (d, a, b)
    V = [P(a, b, d0) for a, b in profil] + [P(a, b, d1) for a, b in profil]
    # « yz » : repère (a, b, d) direct ; « xz » : indirect -> on retourne ce qu'il faut pour des normales sortantes
    if plan == "xz":
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        for i in range(n):
            j = (i + 1) % n
            F.append((i, n + i, n + j, j))
    else:
        F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            F.append((i, j, n + j, n + i))
    uvs = None if uv is None else [[uv_teinte(uv)] * len(f) for f in F]
    return Geo().add(V, F, uvs, lisse)


def g_tronc(cx, cy, z0, z1, r0, r1, n, rot=None, uv=None, tuile=None, bas=True, haut=True, lisse=False):
    # tronc de cône / prisme à n côtés (r1 = 0 : pointe). uv : None (monde) | ("teinte", nom) | ("cyl",) avec tuile
    rot = PI / n if rot is None else rot
    ang = [rot + 2 * PI * i / n for i in range(n)]
    V = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a), z0) for a in ang]
    pointe = r1 <= 1e-6
    V += [(cx, cy, z1)] if pointe else [(cx + r1 * math.cos(a), cy + r1 * math.sin(a), z1) for a in ang]
    F, U = [], []
    pente = math.hypot(z1 - z0, r0 - r1)
    rm = (r0 + r1) / 2
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, n) if pointe else (i, j, n + j, n + i))
        if uv and uv[0] == "cyl":
            ua, ub = i / n * 2 * PI * rm / tuile, (i + 1) / n * 2 * PI * rm / tuile
            s = pente / tuile
            U.append([(ua, 0), (ub, 0), ((ua + ub) / 2, s)] if pointe else [(ua, 0), (ub, 0), (ub, s), (ua, s)])
        elif uv:
            U.append([uv_teinte(uv[1])] * (3 if pointe else 4))
        else:
            U.append(None)
    if bas:
        F.append(tuple(range(n - 1, -1, -1)))
        U.append([uv_teinte(uv[1])] * n if (uv and uv[0] == "teinte") else ([(0, 0)] * n if uv else None))
    if haut and not pointe:
        F.append(tuple(range(n, 2 * n)))
        U.append([uv_teinte(uv[1])] * n if (uv and uv[0] == "teinte") else ([(0, 0)] * n if uv else None))
    g = Geo()
    g.v = list(V)
    g.f = F
    g.uv = U
    g.lisse = [lisse] * len(F)
    return g


def g_sphere(cx, cy, cz, r, nu=14, nv=8, uv=None, sz=1.0):
    V = [(cx, cy, cz - r * sz)]
    for j in range(1, nv):
        t = -PI / 2 + PI * j / nv
        for i in range(nu):
            a = 2 * PI * i / nu
            V.append((cx + r * math.cos(t) * math.cos(a), cy + r * math.cos(t) * math.sin(a), cz + r * sz * math.sin(t)))
    V.append((cx, cy, cz + r * sz))
    top = len(V) - 1
    F = []
    for i in range(nu):
        F.append((0, 1 + (i + 1) % nu, 1 + i))
    for j in range(nv - 2):
        for i in range(nu):
            a = 1 + j * nu + i
            b = 1 + j * nu + (i + 1) % nu
            F.append((a, b, b + nu, a + nu))
    base = 1 + (nv - 2) * nu
    for i in range(nu):
        F.append((base + i, base + (i + 1) % nu, top))
    uvs = None if uv is None else [[uv_teinte(uv)] * len(f) for f in F]
    return Geo().add(V, F, uvs, lisse=True)


def g_tore(c, R, r, axe="z", nu=16, nv=6, uv=None):
    # tore : cercle de rayon R dans le plan perpendiculaire à axe, section r
    V = []
    for i in range(nu):
        a = 2 * PI * i / nu
        for j in range(nv):
            b = 2 * PI * j / nv
            d = R + r * math.cos(b)
            p, q, h = d * math.cos(a), d * math.sin(a), r * math.sin(b)
            if axe == "z":
                V.append((c[0] + p, c[1] + q, c[2] + h))
            elif axe == "y":
                V.append((c[0] + p, c[1] + h, c[2] + q))
            else:
                V.append((c[0] + h, c[1] + p, c[2] + q))
    F = []
    for i in range(nu):
        for j in range(nv):
            a = i * nv + j
            b = ((i + 1) % nu) * nv + j
            cc = ((i + 1) % nu) * nv + (j + 1) % nv
            d = i * nv + (j + 1) % nv
            F.append((a, b, cc, d) if axe != "y" else (d, cc, b, a))     # « y » : repère indirect -> on retourne
    uvs = None if uv is None else [[uv_teinte(uv)] * 4 for _ in F]
    return Geo().add(V, F, uvs, lisse=True)


def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)

def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))

def _add(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))

def reechantillonner(chemin, pas):
    # points régulièrement espacés le long d'une polyligne (au plus près de « pas »)
    L = [0.0]
    for i in range(1, len(chemin)):
        L.append(L[-1] + math.dist(chemin[i - 1], chemin[i]))
    n = max(1, round(L[-1] / pas))
    out = []
    for k in range(n + 1):
        s = L[-1] * k / n
        i = 1
        while i < len(L) - 1 and L[i] < s:
            i += 1
        t = (s - L[i - 1]) / max(L[i] - L[i - 1], 1e-9)
        out.append(tuple(a + (b - a) * t for a, b in zip(chemin[i - 1], chemin[i])))
    return out


def pas_exact(chemin, ds):
    # points tous les ds exactement le long de la polyligne (le dernier segment peut être plus court)
    L = [0.0]
    for i in range(1, len(chemin)):
        L.append(L[-1] + math.dist(chemin[i - 1], chemin[i]))
    out, s = [], 0.0
    while s < L[-1] - 1e-6:
        i = 1
        while i < len(L) - 1 and L[i] < s:
            i += 1
        t = (s - L[i - 1]) / max(L[i] - L[i - 1], 1e-9)
        out.append(tuple(a + (b - a) * t for a, b in zip(chemin[i - 1], chemin[i])))
        s += ds
    out.append(tuple(chemin[-1]))
    return out, L[-1]


def g_tube(chemin, r, n=8, uv=None, raye=None, bouts=True, periode=2.6, sous=4):
    # tube le long d'une polyligne (repères à transport parallèle). uv = teinte | raye = case rayée : le motif se
    # répète tous les « periode » studs (sous segments par période, aucun segment ne chevauche deux périodes)
    if raye:
        P, _L = pas_exact(chemin, periode / sous)
    else:
        P = chemin
    T = []
    for i in range(len(P)):
        a = P[max(i - 1, 0)]
        b = P[min(i + 1, len(P) - 1)]
        T.append(_norm(_sub(b, a)))
    ref = (0, 0, 1) if abs(T[0][2]) < 0.9 else (1, 0, 0)
    N0 = _norm(_cross(T[0], ref))
    Ns = [N0]
    for i in range(1, len(P)):
        b = _cross(T[i - 1], T[i])
        nn = Ns[-1]
        if math.sqrt(sum(c * c for c in b)) > 1e-6:
            # projeter l'ancienne normale sur le plan perpendiculaire à la nouvelle tangente
            d = sum(x * y for x, y in zip(nn, T[i]))
            nn = _norm(_sub(nn, tuple(d * c for c in T[i])))
        Ns.append(nn)
    V = []
    for i, p in enumerate(P):
        nn = Ns[i]
        bb = _cross(T[i], nn)
        for k in range(n):
            a = 2 * PI * k / n
            V.append(_add(_add(p, nn, r * math.cos(a)), bb, r * math.sin(a)))
    F, U = [], []
    for i in range(len(P) - 1):
        for k in range(n):
            a = i * n + k
            b = i * n + (k + 1) % n
            F.append((a, b, b + n, a + n))
            if raye:
                v0 = (i % sous) / sous
                v1 = v0 + math.dist(P[i], P[i + 1]) / periode
                U.append([uv_case(raye, k / n, v0), uv_case(raye, (k + 1) / n, v0), uv_case(raye, (k + 1) / n, v1), uv_case(raye, k / n, v1)])
            else:
                U.append([uv_teinte(uv)] * 4 if uv else None)
    if bouts:
        F.append(tuple(range(n - 1, -1, -1)))
        F.append(tuple(range((len(P) - 1) * n, len(P) * n)))
        t = uv_teinte(raye and "blanc" or uv) if (uv or raye) else None
        U += [[t] * n if t else None, [t] * n if t else None]
    g = Geo()
    g.v, g.f, g.uv, g.lisse = V, F, U, [True] * len(F)
    return g


def g_octaedre(c, r, uv):
    x, y, z = c
    V = [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r * 1.3), (x, y, z - r * 1.3)]
    F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return Geo().add(V, F, [[uv_teinte(uv)] * 3 for _ in F])


def g_etoile(c, R, r, ep, plan="xz", uv="or_clair"):
    # étoile à 5 branches « bombée » (10 points de contour + 2 sommets devant / derrière)
    cx, cy, cz = c
    pts = []
    for i in range(10):
        a = PI / 2 + i * PI / 5
        rr = R if i % 2 == 0 else r
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    if plan == "xz":
        P = lambda a, b, d: (cx + a, cy + d, cz + b)
    else:
        P = lambda a, b, d: (cx + d, cy + a, cz + b)
    V = [P(a, b, 0) for a, b in pts] + [P(0, 0, ep), P(0, 0, -ep)]
    F = []
    for i in range(10):
        j = (i + 1) % 10
        if plan == "xz":
            F.append((j, i, 10))
            F.append((i, j, 11))
        else:
            F.append((i, j, 10))
            F.append((j, i, 11))
    return Geo().add(V, F, [[uv_teinte(uv)] * 3 for _ in F])


def g_prisme(x0, x1, y0, y1, z0, z1, axe):
    # prisme triangulaire (toit plein) : rectangle en z0, faîtage en z1 le long de axe
    if axe == "x":
        return g_extrude([(y0, z0), (y1, z0), ((y0 + y1) / 2, z1)], "yz", x0, x1)
    return g_extrude([(x0, z0), (x1, z0), ((x0 + x1) / 2, z1)], "xz", y0, y1)


def g_pyramide(x0, x1, y0, y1, z0, z1):
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (xm, ym, z1)]
    F = [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    return Geo().add(V, F)


def profil_maison(a0, a1, z0, ze, zr):
    am = (a0 + a1) / 2
    return [(a0, z0), (a1, z0), (a1, ze), (am, zr), (a0, ze)]


def g_maison(x0, x1, y0, y1, z0, ze, zr, axe):
    # volume « maison » d'un seul tenant : murs jusqu'à ze + pignon jusqu'au faîtage zr (faîtage le long de axe)
    if axe == "y":
        return g_extrude(profil_maison(x0, x1, z0, ze, zr), "xz", y0, y1)
    return g_extrude(profil_maison(y0, y1, z0, ze, zr), "yz", x0, x1)


def g_chevron(x0, x1, y0, y1, ze, zr, t, axe):
    # couche de neige sur un toit à 2 pans, AFFLEURANTE (même emprise que les murs, épaisseur verticale t)
    if axe == "y":
        a0, a1 = x0, x1
    else:
        a0, a1 = y0, y1
    am = (a0 + a1) / 2
    prof = [(a0, ze), (am, zr), (a1, ze), (a1, ze + t), (am, zr + t), (a0, ze + t)]
    if axe == "y":
        return g_extrude(prof, "xz", y0, y1)
    return g_extrude(prof, "yz", x0, x1)


def g_rampe(x0, x1, y0, y1, zb, zh, haut, enterre=0.0):
    # coin (rampe) ; enterre > 0 : le pan incliné continue sous le sol (pied enterré)
    L = (x1 - x0) if haut in ("+x", "-x") else (y1 - y0)
    k = (zh - zb) / L
    e = enterre / k if enterre else 0.0
    z_b = zb - enterre
    if haut in ("+x", "-x"):
        if haut == "+x":
            prof = [(x0 - e, z_b), (x1, z_b), (x1, zh)]
        else:
            prof = [(x0, z_b), (x1 + e, z_b), (x0, zh)]
        return g_extrude(prof, "xz", y0, y1)
    if haut == "+y":
        prof = [(y0 - e, z_b), (y1, z_b), (y1, zh)]
    else:
        prof = [(y0, z_b), (y1 + e, z_b), (y0, zh)]
    return g_extrude(prof, "yz", x0, x1)


def rot_z(p, ang, c=(0.0, 0.0)):
    x, y = p[0] - c[0], p[1] - c[1]
    ca, sa = math.cos(ang), math.sin(ang)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) + tuple(p[2:])

# ---------------------------------------------------------------------------------------------------------
# TRANSFORMATIONS DE CONCEPTION (quarts de tour + translation) et CONTEXTE d'ajout des pièces
# ---------------------------------------------------------------------------------------------------------
class T2:
    def __init__(self, k=0, tx=0.0, ty=0.0):
        self.k, self.tx, self.ty = k % 4, tx, ty

    def p(self, x, y):
        for _ in range(self.k):
            x, y = -y, x
        return (x + self.tx, y + self.ty)

    def p3(self, q):
        x, y = self.p(q[0], q[1])
        return (x, y, q[2])

    def rect(self, x0, x1, y0, y1):
        a, b = self.p(x0, y0), self.p(x1, y1)
        return (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]))

    def haut(self, h):
        x, y = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[h]
        for _ in range(self.k):
            x, y = -y, x
        return {(1, 0): "+x", (-1, 0): "-x", (0, 1): "+y", (0, -1): "-y"}[(x, y)]

    def axe(self, a):
        return a if self.k % 2 == 0 else ("y" if a == "x" else "x")

    def ang(self):
        return self.k * PI / 2


PIECES = []      # pièces visuelles
COLS = []        # collisions (repère Blender) avant symétrie
ZONE_ROT = {"Nord": "Sud", "NE": "SO", "NO": "SE", "Est": "Ouest", "EncN": "EncS", "EncE": "EncO",
            "CoinNE": "CoinSO", "CoinNO": "CoinSE", "Horizon": "Horizon", "Centre": "Centre"}
ECHANGE_FAM = {"rouge": "vert", "vert": "rouge"}


class Piece:
    def __init__(self, fam, zone, kind, data, sym, fam_rot=None, lisse=False):
        self.fam, self.zone, self.kind, self.data, self.sym = fam, zone, kind, data, sym
        self.fam_rot = fam_rot
        self.lisse = lisse
        self.idx = len(PIECES)


class Ctx:
    # sym : la pièce reçoit sa copie tournée de 180° ; echange : rouge <-> vert sur la copie tournée
    def __init__(self, zone, t=None, sym=True, echange=False):
        self.zone, self.t, self.sym, self.echange = zone, (t or T2()), sym, echange

    def _fr(self, fam):
        return fam

    def _coupe(self, c):
        if c[0] == "box":
            x0, x1, y0, y1 = self.t.rect(*c[1:5])
            return ("box", x0, x1, y0, y1, c[5], c[6])
        _, cx, cy, z0, z1, r, n, rot = c
        x, y = self.t.p(cx, cy)
        return ("ngon", x, y, z0, z1, r, n, rot + self.t.ang())

    def boite(self, fam, x0, x1, y0, y1, z0, z1, trous=(), creux=(), col=True, enterre=None, uv=None, coul=None, visuel=False):
        X0, X1, Y0, Y1 = self.t.rect(x0, x1, y0, y1)
        tr = [self._coupe(("box",) + tuple(c) if c[0] != "box" else c) for c in trous]
        cr = [self._coupe(c if c[0] in ("box", "ngon") else ("box",) + tuple(c)) for c in creux]
        if uv is not None and self.t.k:
            # les UV « panneau » / « cadeau » sont calculés dans le repère monde : l'axe avant tourne avec la pièce
            if uv[0] == "panneau":
                uv = ("panneau", uv[1], uv[2], uv[3] if self.t.k % 2 == 0 else (1 - uv[3] if uv[3] < 2 else 2))
        if enterre is None:
            enterre = (z0 == 0)
        p = Piece(self._fr(fam), self.zone, "box", {"b": (X0, X1, Y0, Y1, z0, z1), "trous": tr, "creux": cr,
                  "enterre": enterre, "uv": uv}, self.sym, self._fr(ECHANGE_FAM.get(fam, fam)) if self.echange else None)
        PIECES.append(p)
        if col and not visuel:
            for b in decouper(X0, X1, Y0, Y1, z0, z1, [c[1:] for c in tr if c[0] == "box"]):
                COLS.append({"t": "box", "b": b, "yaw": 0.0, "fam": coul or fam, "sym": self.sym, "ech": self.echange})
        return p

    def geo(self, fam, g, cols=(), creux=(), coul=None, lisse=False, teinte_creux=None):
        gg = g.map(self.t.p3)
        p = Piece(self._fr(fam), self.zone, "geo", {"g": gg, "creux": [self._coupe(c) for c in creux], "tc": teinte_creux}, self.sym,
                  self._fr(ECHANGE_FAM.get(fam, fam)) if self.echange else None, lisse)
        PIECES.append(p)
        for c in cols:
            self.col(*c, coul=coul or fam)
        return p

    def col(self, t, *a, coul="neige"):
        # collisions en repère local -> monde
        if t == "box":
            x0, x1, y0, y1, z0, z1 = a
            X0, X1, Y0, Y1 = self.t.rect(x0, x1, y0, y1)
            COLS.append({"t": "box", "b": (X0, X1, Y0, Y1, z0, z1), "yaw": 0.0, "fam": coul, "sym": self.sym, "ech": self.echange})
        elif t == "obox":
            cx, cy, cz, sx, sy, sz, yaw = a
            x, y = self.t.p(cx, cy)
            yaw = yaw + self.t.k * 90.0
            COLS.append({"t": "obox", "c": (x, y, cz), "s": (sx, sy, sz), "yaw": yaw, "fam": coul, "sym": self.sym, "ech": self.echange})
        elif t == "rampe":
            x0, x1, y0, y1, zb, zh, h = a
            X0, X1, Y0, Y1 = self.t.rect(x0, x1, y0, y1)
            COLS.append({"t": "rampe", "b": (X0, X1, Y0, Y1, zb, zh), "haut": self.t.haut(h), "fam": coul, "sym": self.sym, "ech": self.echange})
        elif t == "cyl":
            cx, cy, z0, z1, r = a
            x, y = self.t.p(cx, cy)
            COLS.append({"t": "cyl", "c": (x, y), "z": (z0, z1), "r": r, "fam": coul, "sym": self.sym, "ech": self.echange})
        elif t == "boule":
            cx, cy, cz, r = a
            x, y = self.t.p(cx, cy)
            COLS.append({"t": "boule", "c": (x, y, cz), "r": r, "fam": coul, "sym": self.sym, "ech": self.echange})


def decouper(x0, x1, y0, y1, z0, z1, trous):
    # un bloc troué -> rectangles pleins (même algorithme que GRIDLOCK)
    if not trous:
        return [(x0, x1, y0, y1, z0, z1)]
    bornes = lambda i, lo, hi: sorted({lo, hi, *[min(max(t[i], lo), hi) for t in trous], *[min(max(t[i + 1], lo), hi) for t in trous]})
    xs, ys, zs = bornes(0, x0, x1), bornes(2, y0, y1), bornes(4, z0, z1)
    cellules = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for k in range(len(zs) - 1):
                cx, cy, cz = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, (zs[k] + zs[k + 1]) / 2
                if not any(t[0] < cx < t[1] and t[2] < cy < t[3] and t[4] < cz < t[5] for t in trous):
                    cellules.append([xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]])
    for axe in (4, 0, 2):
        change = True
        while change:
            change = False
            for a in cellules:
                for b in cellules:
                    if a is b:
                        continue
                    autres = [i for i in (0, 2, 4) if i != axe]
                    if all(a[i] == b[i] and a[i + 1] == b[i + 1] for i in autres) and a[axe + 1] == b[axe]:
                        a[axe + 1] = b[axe + 1]
                        cellules.remove(b)
                        change = True
                        break
                if change:
                    break
    return [tuple(c) for c in cellules]

# =========================================================================================================
# ÉLÉMENTS DU DÉCOR
# =========================================================================================================
AMPOULES = ["ampoule_rouge", "ampoule_or", "ampoule_verte", "ampoule_bleue"]


def guirlande_ampoules(ctx, points, pas=1.6, r=0.26, decal=0):
    # ampoules (octaèdres) régulièrement le long d'une polyligne (déjà en repère local du contexte)
    g = Geo()
    for i, p in enumerate(reechantillonner(points, pas)):
        g.merge(g_octaedre(p, r, AMPOULES[(i + decal) % 4]))
    ctx.geo("deco", g)


def couronne(ctx, c, R=1.1, axe="y", sens=-1):
    # couronne de porte : tore vert + noeud rouge (repère local) ; sens = côté vers lequel elle regarde (-1 : vers -axe)
    g = g_tore(c, R, 0.34, axe=axe, nu=14, nv=6, uv="vert_fonce")
    x, y, z = c
    if axe == "y":
        g.merge(g_boite(x - 0.3, x + 0.3, y - 0.25, y + 0.25, z - R - 0.3, z - R + 0.3, uv=("teinte", "rouge")))
        for s in (-1, 1):
            g.merge(g_boite(x + s * 0.25 - 0.25, x + s * 0.25 + 0.25, y - 0.2, y + 0.2, z - R - 0.9, z - R - 0.2, uv=("teinte", "rouge")))
    else:
        g.merge(g_boite(x - 0.25, x + 0.25, y - 0.3, y + 0.3, z - R - 0.3, z - R + 0.3, uv=("teinte", "rouge")))
    for i in range(6):                                    # baies rouges sur la couronne
        a = PI / 2 + i * 2 * PI / 6 + 0.3
        if axe == "y":
            q = (x + R * math.cos(a), y + 0.3 * sens, z + R * math.sin(a))
        else:
            q = (x + 0.3 * sens, y + R * math.cos(a), z + R * math.sin(a))
        g.merge(g_octaedre(q, 0.2, "ampoule_rouge"))
    ctx.geo("deco", g)


def fenetre_creuse(fy, x0, x1, z0, z1, case, prof=0.45, inset=0.3):
    # renvoie (creux, panneau) pour une fenêtre / porte posée dans une façade plane y = fy, regardant vers -y
    creux = ("box", x0, x1, fy - 1, fy + prof, z0, z1)
    panneau = (x0 - 0.05, x1 + 0.05, fy + inset, fy + prof + 0.5, z0 - 0.05, z1 + 0.05)
    return creux, panneau


def maison_rangee(zone, t, a0, a1, fam, he, pente, porte, style=0):
    # maison de l'enceinte, définie « au nord » (façade en y = D, regardant vers -y), t = rotation vers son côté.
    # Pignon tourné vers l'arène, toit à 2 pans enneigé AFFLEURANT, fenêtres éclairées en retrait, porte + couronne,
    # guirlande de sapin + ampoules sous la neige du pignon.
    ctx = Ctx(zone, t, sym=True, echange=True)
    w = a1 - a0
    am = (a0 + a1) / 2
    zr = he + w / 2 * math.tan(math.radians(pente))
    P = 12.0
    creux, panneaux = [], []
    # porte (4 x 7) décalée ; fenêtres du rez-de-chaussée 3 x 4 ; étage 3 x 4 ; lucarne du pignon 2.4 x 3
    xp = am - w / 4 if style % 2 == 0 else am + w / 4
    if w <= 20:
        xp = am
    cr, pa = fenetre_creuse(D, xp - 2, xp + 2, 0, 7, porte, prof=0.5, inset=0.35)
    creux.append(cr); panneaux.append((pa, porte))
    fen = []
    if w > 20:
        xf = am + w / 4 if style % 2 == 0 else am - w / 4
        fen.append((xf - 1.5, xf + 1.5, 2.5, 6.5))
    if he >= 15:
        for s in (-1, 1):
            xf = am + s * w / 4
            fen.append((xf - 1.5, xf + 1.5, 9.5, 13.5))
    fen.append((am - 1.2, am + 1.2, he + (zr - he) * 0.25, he + (zr - he) * 0.25 + 3))
    for (f0, f1, g0, g1) in fen:
        cr, pa = fenetre_creuse(D, f0, f1, g0, g1, "fenetre")
        creux.append(cr); panneaux.append((pa, "fenetre"))
    ctx.geo(fam, g_maison(a0, a1, D, D + P, -ENTERRE, he, zr, "y"), creux=creux)
    for pa, case in panneaux:
        ctx.boite("deco", *pa, col=False, enterre=False, uv=("panneau", case, "blanc", 1))
    # neige du toit (affleurante) + guirlande sous la neige
    ctx.geo("neige", g_chevron(a0, a1, D, D + P, he, zr, 1.2, "y"))
    gp = [(a0 + 0.9, D - 0.32, he - 0.45), (am, D - 0.32, zr - 0.9), (a1 - 0.9, D - 0.32, he - 0.45)]
    ctx.geo("deco", g_tube(reechantillonner(gp, 2.0), 0.3, 6, uv="vert_fonce"))
    guirlande_ampoules(ctx, [(a0 + 1.1, D - 0.62, he - 0.85), (am, D - 0.62, zr - 1.3), (a1 - 1.1, D - 0.62, he - 0.85)], 1.7)
    couronne(ctx, (xp, D - 0.15, 5.4), 0.9)
    # collision : le corps seulement (toits hors d'atteinte, derrière les murs invisibles du serveur)
    ctx.col("box", a0, a1, D, D + P, 0, he, coul=fam)
    return zr


def tour_coin(zone, t):
    # tour d'angle (hors de l'arène) : crème, toit pyramidal enneigé + boule dorée ; pas de collision (inaccessible)
    ctx = Ctx(zone, t, sym=True)
    ctx.geo("creme", g_boite(D, D + 14, D, D + 14, -ENTERRE, 22))
    ctx.geo("neige", g_pyramide(D, D + 14, D, D + 14, 22, 33))
    ctx.geo("deco", g_sphere(D + 7, D + 7, 33.6, 0.9, 10, 6, uv="or"))


def sucre_orge(zone, t, sym=True):
    # lampadaire sucre d'orge contre un mur (mur dans le plan y = 0 du repère local, le crochet part vers -y) :
    # poteau + crosse d'un seul tube (rayures continues en hélice), lanterne dorée suspendue au bout de la crosse
    ctx = Ctx(zone, t, sym=sym)
    yp = -0.9
    chemin = [(0, yp, -ENTERRE), (0, yp, 11.0)]
    for i in range(1, 13):
        a = PI * i / 12
        chemin.append((0, yp - 1.5 + 1.5 * math.cos(a), 11.0 + 1.5 * math.sin(a)))
    chemin.append((0, yp - 3.0, 10.55))
    g = g_tube(chemin, 0.42, 10, raye="sucre_orge", bouts=True, periode=2.7, sous=3)
    yl = yp - 3.0
    g.merge(g_boite(-0.55, 0.55, yl - 0.55, yl + 0.55, 8.3, 9.9, uv=("cotes", "lanterne", "or")))
    g.merge(g_boite(-0.7, 0.7, yl - 0.7, yl + 0.7, 9.9, 10.15, uv=("teinte", "or")))
    g.merge(g_boite(-0.62, 0.62, yl - 0.62, yl + 0.62, 8.05, 8.3, uv=("teinte", "or")))
    pyr = g_pyramide(-0.7, 0.7, yl - 0.7, yl + 0.7, 10.15, 10.7)
    pyr.uv = [[uv_teinte("or")] * len(f) for f in pyr.f]
    g.merge(pyr)
    ctx.geo("deco", g)
    ctx.col("box", -0.5, 0.5, yp - 0.5, 0, 0, 11.0, coul="blanc")
    ctx.col("box", -0.7, 0.7, yl - 0.7, yl + 0.7, 8.05, 12.6, coul="or")


def cadeau(ctx, cx, cy, z0, sx, sy, sz, w, yaw=0.0, noeud=False, col=True):
    # paquet cadeau (papier + ruban dans l'atlas) ; noeud = boucles en relief sur le dessus
    g = g_boite(-sx / 2, sx / 2, -sy / 2, sy / 2, z0 - (ENTERRE if z0 == 0 else 0.3), z0 + sz, uv=("cadeau", w))
    # la face basse est cachée : on garde l'aspect du papier calé sur la partie visible
    if noeud:
        s = max(0.7, min(1.4, min(sx, sy) / 4))
        rb = RUBAN[w]
        g.merge(g_boite(-0.35 * s, 0.35 * s, -0.35 * s, 0.35 * s, z0 + sz - 0.1, z0 + sz + 0.45 * s, uv=("teinte", rb)))
        for sg in (-1, 1):
            boucle = g_tore((sg * 0.75 * s, 0, z0 + sz + 0.55 * s), 0.55 * s, 0.17 * s, axe="y", nu=12, nv=5, uv=rb)
            g.merge(boucle)
    a = math.radians(yaw)
    g = g.map(lambda p: (cx + p[0] * math.cos(a) - p[1] * math.sin(a), cy + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]))
    ctx.geo("deco", g)
    if col:
        ctx.col("obox", cx, cy, z0 + sz / 2, sx, sy, sz, yaw, coul="cadeau_" + w)


def bonhomme(zone, x, y, z0=0.0, k=0, s=1.0, sym=True, echarpe="rouge"):
    # bonhomme de neige (3 boules), regarde vers -y dans son repère, k quarts de tour
    ctx = Ctx(zone, T2(k, x, y), sym=sym)
    r1, r2, r3 = 2.6 * s, 1.9 * s, 1.4 * s
    z1 = z0 + r1 - 0.3 * s
    z2 = z1 + r1 + r2 - 1.25 * s
    z3 = z2 + r2 + r3 - 0.7 * s
    g = Geo()
    zb = z0 - (ENTERRE if z0 == 0 else 0.3)
    g.merge(g_sphere(0, 0, z1, r1, 18, 10))
    g.merge(g_sphere(0, 0, z2, r2, 16, 9))
    g.merge(g_sphere(0, 0, z3, r3, 14, 8))
    g.merge(g_tronc(0, 0, zb, z0 + 0.4, r1 * 0.72, r1 * 0.82, 14))       # pied (enterré, pas de jour au sol)
    ctx.geo("neige", g, lisse=True)
    d = Geo()
    zt = z3 + r3 * 0.55                                                   # chapeau haut de forme
    d.merge(g_tronc(0, 0, zt, zt + 0.25 * s, 1.55 * s, 1.55 * s, 16, uv=("teinte", "noir")))
    d.merge(g_tronc(0, 0, zt + 0.25 * s, zt + 1.8 * s, 1.0 * s, 1.05 * s, 16, uv=("teinte", "noir")))
    d.merge(g_tronc(0, 0, zt + 0.35 * s, zt + 0.75 * s, 1.07 * s, 1.1 * s, 16, uv=("teinte", "rouge"), bas=False, haut=False))
    for sg in (-1, 1):                                                    # yeux
        d.merge(g_sphere(sg * 0.5 * s, -r3 * 0.88, z3 + 0.35 * s, 0.17 * s, 8, 5, uv="noir"))
    nez = g_tronc(0, 0, 0, 1.4 * s, 0.28 * s, 0.0, 8, uv=("teinte", "carotte"))      # carotte vers -y
    d.merge(nez.map(lambda p: (p[0], -r3 * 0.9 - p[2], z3 + p[1])))
    for i in range(5):                                                    # sourire en charbon
        a = -PI / 2 + (i - 2) * 0.32
        d.merge(g_sphere(0.62 * s * math.sin(a + PI / 2) * 1.0, -r3 * 0.86, z3 - 0.45 * s - 0.2 * s * math.cos((i - 2) * 0.55), 0.11 * s, 6, 4, uv="noir"))
    for i in range(3):                                                    # boutons
        zz = z2 + (0.9 - i * 0.8) * s
        rr = math.sqrt(max(r2 ** 2 - (zz - z2) ** 2, 0.01))
        d.merge(g_sphere(0, -rr * 0.98, zz, 0.2 * s, 8, 5, uv="noir"))
    ze = z2 + r2 * 0.78                                                   # écharpe
    d.merge(g_tore((0, 0, ze), r3 * 0.98, 0.38 * s, axe="z", nu=16, nv=6, uv=echarpe))
    queue = g_boite(-0.35 * s, 0.35 * s, -0.22 * s, 0.22 * s, ze - 2.0 * s, ze, uv=("panneau", "echarpe", echarpe, 1))
    yq = -math.sqrt(max(r2 ** 2 - (ze - 1.0 * s - z2) ** 2, 0.01)) - 0.12 * s       # posée sur le ventre
    d.merge(queue.map(lambda p: (p[0] + 0.7 * s, p[1] + yq, p[2])))
    for sg in (-1, 1):                                                    # bras en bois
        bras = [(sg * r2 * 0.8, 0, z2 + 0.3 * s), (sg * (r2 + 1.6 * s), 0, z2 + 1.3 * s), (sg * (r2 + 2.4 * s), 0, z2 + 2.2 * s)]
        d.merge(g_tube(bras, 0.13 * s, 5, uv="brun"))
        d.merge(g_tube([bras[1], (sg * (r2 + 2.2 * s), 0, z2 + 1.3 * s)], 0.09 * s, 5, uv="brun"))
    ctx.geo("deco", d)
    ctx.col("boule", 0, 0, z1, r1, coul="neige")
    ctx.col("boule", 0, 0, z2, r2, coul="neige")
    ctx.col("boule", 0, 0, z3, r3, coul="neige")
    return z3 + r3


def barriere(ctx, x0, x1, y, h=4.0, z0=0.0, col=True, ep=0.5):
    # barrière en bois PLEINE (planches jointives à pointes) le long de x, posée sur z0 ; poteaux tous les ~4 studs
    zb = z0 - (ENTERRE if z0 == 0 else 0.4)
    L = x1 - x0
    # planches : les bouts entrent dans les poteaux d'extrémité, le pied est 0,1 plus haut que celui des poteaux
    # (aucune face des planches dans le même plan qu'une face de poteau)
    p0, p1 = x0 + 0.2, x1 - 0.2
    n = max(1, round((p1 - p0) / 0.8))
    pas = (p1 - p0) / n
    prof = [(p0, zb + 0.1), (p1, zb + 0.1)]
    for i in range(n, 0, -1):
        xa = p0 + i * pas
        prof.append((xa, z0 + h - 0.45))
        prof.append((xa - pas / 2, z0 + h))
    prof.append((p0, z0 + h - 0.45))
    g = g_extrude(prof, "xz", y - ep / 2, y + ep / 2)
    ctx.geo("bois", g)
    npost = max(1, round(L / 4))
    for i in range(npost + 1):
        xp = x0 + L * i / npost
        xa, xb = max(x0 - 0.0, xp - 0.45), min(x1 + 0.0, xp + 0.45)
        if i == 0:
            xa, xb = x0, x0 + 0.9
        if i == npost:
            xa, xb = x1 - 0.9, x1
        ctx.geo("bois", g_boite(xa, xb, y - 0.45, y + 0.45, zb, z0 + h + 0.3))
        ctx.geo("neige", g_boite(xa, xb, y - 0.45, y + 0.45, z0 + h + 0.3, z0 + h + 0.65))
    if col:
        ctx.col("box", x0, x1, y - 0.45, y + 0.45, z0, z0 + h, coul="bois")


def chalet(zone, x, y, k, sym=True, porte_case="vitrine"):
    # chalet du marché de Noël (12 x 8), façade (vitrine + comptoir) vers -y dans son repère, toit enneigé
    ctx = Ctx(zone, T2(k, x, y), sym=sym)
    he, zr = 8.0, 12.0
    creux = [("box", -4.6, 4.6, -5.0, -3.4, 3.8, 7.0)]
    ctx.geo("bois", g_maison(-6, 6, -4, 4, -ENTERRE, he, zr, "x"), creux=creux)
    ctx.boite("deco", -4.65, 4.65, -3.55, -2.6, 3.75, 7.05, col=False, enterre=False, uv=("panneau", porte_case, "brun", 1))
    ctx.boite("bois", -5.2, 5.2, -4.9, -4.0, 3.2, 3.8, col=False, enterre=False)            # comptoir
    ctx.geo("neige", g_chevron(-6, 6, -4, 4, he, zr, 1.0, "x"))
    guirlande_ampoules(ctx, [(-5.4, -4.35, he - 0.5), (5.4, -4.35, he - 0.5)], 1.5)
    ctx.geo("deco", g_tube(reechantillonner([(-5.6, -4.25, he - 0.15), (0, -4.25, he - 1.1), (5.6, -4.25, he - 0.15)], 1.0), 0.26, 6, uv="vert_fonce"))
    ctx.col("box", -6, 6, -4, 4, 0, he, coul="bois")
    ctx.col("box", -5.2, 5.2, -4.9, -4.0, 3.2, 3.8, coul="bois")
    ctx.col("rampe", -6, 6, -4, 0, he, zr + 1.0, "+y", coul="neige")
    ctx.col("rampe", -6, 6, 0, 4, he, zr + 1.0, "-y", coul="neige")


def sapin_simple(ctx, cx, cy, z0, h, r, col=True, etages=3, n=8, fam="sapin"):
    # petit sapin à étages (décor des abords / horizon)
    g = Geo()
    zt = z0
    for i in range(etages):
        f = i / etages
        r0 = r * (1 - 0.28 * f)
        za = z0 + h * (0.18 + 0.27 * i)
        zb_ = za + h * 0.42
        g.merge(g_tronc(cx, cy, za, zb_, r0, r0 * 0.25 if i < etages - 1 else 0.0, n, rot=PI / n * (i % 2), uv=("cyl",), tuile=4.0))
    ctx.geo(fam, g)
    ctx.geo("bois", g_tronc(cx, cy, z0 - ENTERRE, z0 + h * 0.2, r * 0.16, r * 0.14, 6))
    if col:
        ctx.col("cyl", cx, cy, z0, z0 + h * 0.55, r * 0.8, coul="sapin")

def ouverture_x(fx, sens, y0, y1, z0, z1, prof=0.45, inset=0.3):
    # comme fenetre_creuse, pour une façade plane x = fx qui regarde vers sens (-1 : vers -x, +1 : vers +x)
    if sens < 0:
        return ("box", fx - 1, fx + prof, y0, y1, z0, z1), (fx + inset, fx + prof + 0.5, y0 - 0.05, y1 + 0.05, z0 - 0.05, z1 + 0.05)
    return ("box", fx - prof, fx + 1, y0, y1, z0, z1), (fx - prof - 0.5, fx - inset, y0 - 0.05, y1 + 0.05, z0 - 0.05, z1 + 0.05)


def g_boite_tuiles(x0, x1, y0, y1, z0, z1, case, tuile=4.0, teinte="blanc"):
    # boîte FERMÉE dont les 4 côtés sont découpés en carreaux de « tuile » studs, chacun recevant la case entière de
    # l'atlas (rangées calées sur le haut z1, celle du bas est partielle) ; dessus / dessous : une teinte.
    # Sommets partagés (volume étanche : les coupes booléennes y marchent)
    rangs = [z1]
    while rangs[-1] > z0 + 1e-6:
        rangs.append(max(z0, rangs[-1] - tuile))
    rangs = rangs[::-1]                                   # du bas vers le haut
    def divs(a, b):
        n = max(1, round(abs(b - a) / tuile))
        return [a + (b - a) * i / n for i in range(n + 1)]
    xs, ys = divs(x0, x1), divs(y0, y1)
    # tour du périmètre dans le sens trigo vu de dessus : (x, y) + abscisse le long du côté
    tour = [(x, y0) for x in xs[:-1]] + [(x1, y) for y in ys[:-1]] + [(x, y1) for x in xs[::-1][:-1]] + [(x0, y) for y in ys[::-1][:-1]]
    n = len(tour)
    V = [(x, y, z) for z in rangs for (x, y) in tour]
    F, U = [], []
    for r in range(len(rangs) - 1):
        za, zb = rangs[r], rangs[r + 1]
        b0 = 1.0 - (zb - za) / tuile
        for i in range(n):
            j = (i + 1) % n
            F.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
            U.append([uv_case(case, 0, b0), uv_case(case, 1, b0), uv_case(case, 1, 1), uv_case(case, 0, 1)])
    t = uv_teinte(teinte) if isinstance(teinte, str) else teinte
    top = len(rangs) - 1
    F.append(tuple(top * n + i for i in range(n)))
    U.append([t] * n)
    F.append(tuple(i for i in range(n - 1, -1, -1)))
    U.append([t] * n)
    return Geo().add(V, F, U)


def g_buche(c, r, L, axe="y", n=8):
    # bûche : cylindre (écorce) + 2 bouts (cernes) ; axe y ou x
    cx, cy, cz = c
    V, F, U = [], [], []
    for i in range(n):
        a = 2 * PI * i / n + PI / n
        for s in (-1, 1):
            d = s * L / 2
            if axe == "y":
                V.append((cx + r * math.cos(a), cy + d, cz + r * math.sin(a)))
            else:
                V.append((cx + d, cy + r * math.cos(a), cz + r * math.sin(a)))
    for i in range(n):
        j = (i + 1) % n
        a0, a1, b0, b1 = 2 * i, 2 * j, 2 * i + 1, 2 * j + 1
        F.append((a0, b0, b1, a1) if axe == "y" else (a0, a1, b1, b0))
        U.append([uv_case("ecorce", i / n, 0), uv_case("ecorce", (i + 1) / n, 0), uv_case("ecorce", (i + 1) / n, 1), uv_case("ecorce", i / n, 1)])
    for s, k in ((-1, 0), (1, 1)):
        f = [2 * i + k for i in range(n)]
        ab = [(0.5 + 0.5 * math.cos(2 * PI * i / n + PI / n), 0.5 + 0.5 * math.sin(2 * PI * i / n + PI / n)) for i in range(n)]
        if (s < 0) == (axe == "x"):
            f, ab = f[::-1], ab[::-1]
        F.append(tuple(f))
        U.append([uv_case("buche", a, b) for a, b in ab])
    return Geo().add(V, F, U)


VITRINES = ["vitrine", "vitrine_jouets", "vitrine_sucres"]


def rangee_marche(zone, t, fams, decal=0):
    # rangée d'échoppes du marché de Noël, 12 x 8 chacune, collées ; repère local : x de 0 à 12n, façade en y = 0
    # (vers -y) : vitrine éclairée en retrait au-dessus d'un comptoir continu ; toit continu enneigé ; guirlandes
    ctx = Ctx(zone, t, sym=True, echange=True)
    n = len(fams)
    L = 12.0 * n
    HE, P = 8.0, 8.0
    ZR = HE + P / 2 * math.tan(math.radians(50))
    for i, fam in enumerate(fams):
        x0, x1 = 12.0 * i, 12.0 * (i + 1)
        cr, pa = fenetre_creuse(0, x0 + 1.6, x1 - 1.6, 3.9, 7.0, "x", prof=0.6, inset=0.4)
        ctx.geo(fam, g_boite(x0, x1, 0, P, -ENTERRE, HE), creux=[cr])
        ctx.boite("deco", *pa, col=False, enterre=False, uv=("panneau", VITRINES[(i + decal) % 3], "brun", 1))
        ctx.col("box", x0, x1, 0, P, 0, HE, coul=fam)
    ctx.boite("bois", 0, L, -0.9, 0, 3.2, 3.9, enterre=False, coul="bois")             # comptoir
    ctx.geo("bois", g_prisme(0, L, 0, P, HE, ZR, "x"))
    ctx.geo("neige", g_chevron(0, L, 0, P, HE, ZR, 1.0, "x"))
    ctx.col("rampe", 0, L, 0, P / 2, HE, ZR + 1.0, "+y", coul="neige")
    ctx.col("rampe", 0, L, P / 2, P, HE, ZR + 1.0, "-y", coul="neige")
    # guirlande de sapin en festons + ampoules sous le bord du toit
    feston = []
    nseg = 2 * n
    for i in range(nseg):
        xa, xb = 0.6 + i * (L - 1.2) / nseg, 0.6 + (i + 1) * (L - 1.2) / nseg
        for s in range(5):
            if i and s == 0:
                continue
            tt = s / 4
            feston.append((xa + (xb - xa) * tt, -0.32, HE - 0.35 - 0.8 * 4 * tt * (1 - tt)))
    ctx.geo("deco", g_tube(feston, 0.28, 6, uv="vert_fonce"))
    guirlande_ampoules(ctx, [(p[0], -0.62, p[2] - 0.3) for p in feston], 1.5, decal=decal)
    # dos de la rangée (côté rue) : feston de sapin sous l'avant-toit + une couronne par échoppe
    dos = []
    for i in range(nseg):
        xa, xb = 0.6 + i * (L - 1.2) / nseg, 0.6 + (i + 1) * (L - 1.2) / nseg
        for s in range(5):
            if i and s == 0:
                continue
            tt = s / 4
            dos.append((xa + (xb - xa) * tt, P + 0.32, HE - 0.35 - 0.8 * 4 * tt * (1 - tt)))
    ctx.geo("deco", g_tube(dos, 0.28, 6, uv="vert_fonce"))
    for i in range(n):
        couronne(ctx, (12.0 * i + 6.0, P + 0.15, 4.6), 1.0, axe="y", sens=1)
    # couronnes sur les 2 pignons
    couronne(ctx, (-0.15, P / 2, HE + 1.9), 1.0, axe="x", sens=-1)
    couronne(ctx, (L + 0.15, P / 2, HE + 1.9), 1.0, axe="x", sens=1)


def maison_pain_epice(zone, t):
    # LA MAISON EN PAIN D'ÉPICES : murs en biscuit (cordons de glace royale), toit de glace (neige), bonbons,
    # sucres d'orge à la porte ; repère local : corps x -10..10, y -8..8, porte en y = -8 (vers -y)
    ctx = Ctx(zone, t, sym=True)
    W, P, HE = 10.0, 8.0, 10.0
    ZR = HE + W * math.tan(math.radians(40))
    BISCUIT = uv_case("pain_epice", 0.12, 0.55)
    creux, panneaux = [], []
    cr, pa = fenetre_creuse(-P, -2.4, 2.4, 0, 7.6, "x", prof=0.6, inset=0.4)
    creux.append(cr); panneaux.append((pa, "porte_chocolat", 1))
    for xf in (-6.6, 6.6):
        cr, pa = fenetre_creuse(-P, xf - 1.8, xf + 1.8, 3.4, 7.4, "x", prof=0.5, inset=0.3)
        creux.append(cr); panneaux.append((pa, "pain_epice_fenetre", 1))
    cr, pa = fenetre_creuse(-P, -1.6, 1.6, HE + 1.6, HE + 4.8, "x", prof=0.5, inset=0.3)
    creux.append(cr); panneaux.append((pa, "pain_epice_fenetre", 1))
    for sx in (-1, 1):
        for yf in (-3.0, 3.0):
            cr, pa = ouverture_x(sx * W, sx, yf - 1.8, yf + 1.8, 3.4, 7.4, prof=0.5, inset=0.3)
            creux.append(cr); panneaux.append((pa, "pain_epice_fenetre", 0))
    ctx.geo("deco", g_boite_tuiles(-W, W, -P, P, -ENTERRE, HE, "pain_epice", 4.0, BISCUIT), creux=creux, teinte_creux=BISCUIT)
    pignon = g_extrude([(-W, HE), (W, HE), (0, ZR)], "xz", -P, P)
    pignon.uv = [[BISCUIT] * len(f) for f in pignon.f]
    ctx.geo("deco", pignon)
    for pa, case, ax in panneaux:
        ctx.boite("deco", *pa, col=False, enterre=False, uv=("panneau", case, "blanc", ax))
    # toit de glace (affleurant) + festons de glace sous les rives + bonbons
    ctx.geo("neige", g_chevron(-W, W, -P, P, HE, ZR, 1.4, "y"))
    deco = Geo()
    for sy in (-1, 1):
        for sx in (-1, 1):
            pts = []
            for i in range(25):
                tt = i / 24
                x = sx * W * (1 - tt)
                z = HE + (ZR - HE) * tt
                ond = 0.35 * abs(math.sin(tt * PI * 6))
                pts.append((x, sy * (P + 0.25), z - 0.1 - ond))
            deco.merge(g_tube(pts, 0.26, 6, uv="blanc", bouts=True))
    couleurs = ["rouge", "ampoule_verte", "or", "rose", "bleu", "violet"]
    k = 0
    for sx in (-1, 1):
        for u in (0.25, 0.5, 0.75):
            for v in (-0.62, -0.2, 0.2, 0.62):
                x = sx * W * (1 - u)
                z = HE + (ZR - HE) * u + 1.4 + 0.05
                deco.merge(g_sphere(x, v * (P - 1.2), z, 0.55, 10, 6, uv=couleurs[k % 6], sz=0.7))
                k += 1
    for i in range(7):                                                   # boules de gomme sur le faîtage
        y = -P + 1.2 + i * (2 * P - 2.4) / 6
        deco.merge(g_sphere(0, y, ZR + 1.4 + 0.1, 0.7, 10, 6, uv=couleurs[(i + 2) % 6], sz=0.85))
    # sucres d'orge de part et d'autre de la porte
    for sx in (-1, 1):
        x = sx * 3.6
        chemin = [(x, -P - 0.7, -ENTERRE), (x, -P - 0.7, 6.4)]
        for i in range(1, 9):
            a = PI * i / 8
            chemin.append((x - sx * (0.9 - 0.9 * math.cos(a)), -P - 0.7, 6.4 + 0.9 * math.sin(a)))
        deco.merge(g_tube(chemin, 0.32, 8, raye="sucre_orge", bouts=True, periode=2.0, sous=3))
    # cheminée en sucre d'orge
    deco.merge(g_tube([(5.0, 2.0, ZR - 4.5), (5.0, 2.0, ZR + 2.6)], 0.9, 12, raye="bonbon", bouts=True, periode=2.2, sous=3))
    ctx.geo("deco", deco)
    ctx.col("box", -W, W, -P, P, 0, HE, coul="brun")
    ctx.col("cyl", 5.0, 2.0, ZR - 4.5, ZR + 2.6, 0.9, coul="rouge")
    ctx.col("rampe", -W, 0, -P, P, HE, ZR + 1.4, "+x", coul="blanc")
    ctx.col("rampe", 0, W, -P, P, HE, ZR + 1.4, "-x", coul="blanc")
    for sx in (-1, 1):
        ctx.col("box", sx * 3.6 - 0.35, sx * 3.6 + 0.35, -P - 1.05, -P, 0, 6.4, coul="blanc")


def boule_geante(ctx, x, y, r, coul):
    # boule de Noël géante posée dans la neige (enfoncée de 0,3) : bande dorée + attache dorée + anneau
    zc = r - 0.3
    g = g_sphere(x, y, zc, r, 20, 12, uv=coul)
    g.merge(g_tore((x, y, zc), r + 0.02, 0.22, axe="z", nu=24, nv=5, uv="or"))
    g.merge(g_tronc(x, y, zc + r - 0.35, zc + r + 0.55, 0.85, 0.85, 12, uv=("teinte", "or")))
    g.merge(g_tore((x, y, zc + r + 1.0), 0.5, 0.15, axe="y", nu=12, nv=5, uv="or"))
    ctx.geo("deco", g)
    ctx.col("boule", x, y, zc, r, coul=coul)


def mur_neige(ctx, x0, x1, y, h=4.0, ep=2.0):
    # mur de neige (fort de neige) à hauteur de poitrine le long de x (repère local), dessus arrondi
    g = g_boite(x0, x1, y - ep / 2, y + ep / 2, -ENTERRE, h - ep / 2)
    demi = []
    for i in range(9):
        a = PI * i / 8
        demi.append((y + ep / 2 * math.cos(a), h - ep / 2 + ep / 2 * math.sin(a)))
    g.merge(g_extrude(demi, "yz", x0, x1))
    ctx.geo("neige", g, lisse=False)
    # boules de neige empilées au pied (décor)
    d = Geo()
    for (bx, by, bz) in ((x0 + 1.2, y - ep / 2 - 0.55, 0.45), (x0 + 2.1, y - ep / 2 - 0.55, 0.45), (x0 + 1.65, y - ep / 2 - 0.55, 1.2)):
        d.merge(g_sphere(bx, by, bz, 0.5, 10, 6, uv="blanc"))
    ctx.geo("neige", d, lisse=True)
    ctx.col("box", x0, x1, y - ep / 2, y + ep / 2, 0, h, coul="neige")


def tas_buches(ctx, x0, x1, y, h=4.0, prof=2.4):
    # tas de bûches (bouts vers -y et +y) entre 2 montants, petit auvent enneigé ; hauteur de poitrine
    g = Geo()
    r = 0.5
    nr = int(h / (2 * r * 0.9))
    for j in range(nr):
        z = r + j * 2 * r * 0.88
        dx = 0 if j % 2 == 0 else r
        n = int((x1 - x0 - 1.2 - dx) / (2 * r))
        for i in range(n):
            g.merge(g_buche((x0 + 0.6 + dx + r + 2 * r * i, y, z - 0.08), r, prof - 0.2, "y"))
    ctx.geo("deco", g)
    for xp in (x0, x1 - 0.6):
        ctx.geo("bois", g_boite(xp, xp + 0.6, y - prof / 2, y + prof / 2, -ENTERRE, h + 1.4))
    ctx.geo("bois", g_boite(x0 - 0.2, x1 + 0.2, y - prof / 2 - 0.3, y + prof / 2 + 0.3, h + 1.4, h + 1.8))
    ctx.geo("neige", g_boite(x0 - 0.2, x1 + 0.2, y - prof / 2 - 0.3, y + prof / 2 + 0.3, h + 1.8, h + 2.3))
    ctx.col("box", x0, x1, y - prof / 2, y + prof / 2, 0, h, coul="bois")
    ctx.col("box", x0 - 0.2, x1 + 0.2, y - prof / 2 - 0.3, y + prof / 2 + 0.3, h + 1.4, h + 2.3, coul="neige")
    for xp in (x0, x1 - 0.6):
        ctx.col("box", xp, xp + 0.6, y - prof / 2, y + prof / 2, h, h + 1.4, coul="bois")


def sapin_bac(ctx, x, y, h=15.0, r=4.4, bac=7.0):
    # sapin décoré planté dans un grand bac en bois (bac + sapin pleins : on ne grimpe pas dedans)
    hb = 3.0
    ctx.geo("bois", g_boite(x - bac / 2, x + bac / 2, y - bac / 2, y + bac / 2, -ENTERRE, hb))
    ctx.geo("neige", g_boite(x - bac / 2, x + bac / 2, y - bac / 2, y + bac / 2, hb, hb + 0.4))
    z0 = hb + 0.4
    etages = [(z0 - 0.2, z0 + 0.45 * h, r, r * 0.35), (z0 + 0.3 * h, z0 + 0.7 * h, r * 0.78, r * 0.25), (z0 + 0.55 * h, z0 + h, r * 0.56, 0.0)]
    g = Geo()
    d = Geo()
    boules = ["rouge", "or", "argent", "bleu"]
    for e, (za, zb, ra, rb) in enumerate(etages):
        g.merge(g_tronc(x, y, za, zb, ra, rb, 8, rot=PI / 8 * (e % 2), uv=("cyl",), tuile=4.0, haut=(rb > 0)))
        for i in range(8):
            a = PI / 8 * (e % 2) + 2 * PI * i / 8
            zz = za + 0.6
            rr = ra + (rb - ra) * 0.6 / (zb - za) + 0.25
            if i % 2 == e % 2:
                d.merge(g_sphere(x + rr * math.cos(a), y + rr * math.sin(a), zz - 0.5, 0.5, 10, 6, uv=boules[(i // 2 + e) % 4]))
    etoile = g_etoile((x, y, z0 + h + 0.9), 1.3, 0.55, 0.4, "xz")
    etoile.merge(g_etoile((x, y, z0 + h + 0.9), 1.3, 0.55, 0.4, "yz"))
    d.merge(etoile)
    ctx.geo("sapin", g)
    ctx.geo("deco", d)
    ctx.col("box", x - bac / 2, x + bac / 2, y - bac / 2, y + bac / 2, 0, z0, coul="bois")
    ctx.col("cyl", x, y, z0, z0 + 7.6, r * 0.8, coul="sapin")
    ctx.col("cyl", x, y, z0 + 7.6, z0 + 11.0, r * 0.45, coul="sapin")


def bande_patinoire(ctx, ang_deg, apo, long, h=3.6):
    # bande de patinoire (panneau blanc + lisse rouge) le long du côté de l'octogone centré sur ang_deg
    a = math.radians(ang_deg)
    g = g_boite_tuiles(-long / 2, long / 2, -0.3, 0.3, -ENTERRE, h - 0.4, "bande", h - 0.4, "blanc")   # à cheval sur le bord
    g.merge(g_boite(-long / 2 - 0.1, long / 2 + 0.1, -0.4, 0.4, h - 0.4, h, uv=("teinte", "rouge")))
    g = g.map(lambda p: (p[0] * math.cos(a - PI / 2) - (p[1] + apo) * math.sin(a - PI / 2),
                         p[0] * math.sin(a - PI / 2) + (p[1] + apo) * math.cos(a - PI / 2), p[2]))
    ctx.geo("deco", g)
    c = (apo * math.cos(a), apo * math.sin(a))
    ctx.col("obox", c[0], c[1], h / 2, long + 0.2, 0.8, h, ang_deg - 90, coul="blanc")


# =========================================================================================================
# LE PLAN
# =========================================================================================================
APO_PAT = 24.0                       # patinoire : octogone, côtés plats à 24 studs du centre
P_PLACE = 36.0                       # la place : les rangées du marché commencent à 36 studs du centre
XC_ATELIER = 12.0                    # l'atelier est décalé vers l'est (face à la sortie nord-est de la place)


def construire_plan():
    PIECES.clear()
    COLS.clear()

    # ------------------------------------------------------------------ sol + patinoire (centre, sans symétrie)
    centre = Ctx("Centre", sym=False)
    R_PAT = APO_PAT / math.cos(PI / 8)
    xa, xb = XC_ATELIER - 22, XC_ATELIER + 22
    planchers = [("box", xa - 1, xb + 1, 69, 87, -3, 1), ("box", -xb - 1, -xa + 1, -87, -69, -3, 1)]
    centre.boite("neige", -D - 16, D + 16, -D - 16, D + 16, -2, 0, col=False, enterre=False,
                 creux=[("ngon", 0, 0, -3, 1, R_PAT, 8, PI / 8)] + planchers)
    centre.col("box", -D, D, -D, D, -2, 0, coul="neige")
    centre.geo("glace", g_tronc(0, 0, -2, 0, R_PAT, R_PAT, 8, rot=PI / 8))
    for (a0, a1, b0, b1) in ((-420, 420, D + 16, 420), (-420, 420, -420, -D - 16), (-420, -D - 16, -D - 16, D + 16), (D + 16, 420, -D - 16, D + 16)):
        Ctx("Horizon", sym=False).geo("neige", g_boite(a0, a1, b0, b1, -2, 0))

    # ------------------------------------------------------------------ LE GRAND SAPIN
    R_BAC = 13.0
    centre.geo("bois", g_tronc(0, 0, -ENTERRE - 0.5, 3.7, R_BAC, R_BAC, 8, rot=PI / 8))
    centre.geo("deco", g_tronc(0, 0, 3.2, 3.8, R_BAC + 0.25, R_BAC + 0.25, 8, rot=PI / 8, uv=("teinte", "or")))
    centre.col("cyl", 0, 0, 0, 4.0, R_BAC * (1 + math.cos(PI / 8)) / 2, coul="bois")
    ETAGES = [(3.8, 16.0, 13.6, 6.0), (13.0, 25.0, 11.2, 4.4), (22.0, 33.0, 8.8, 2.8), (30.0, 41.0, 6.3, 0.0)]
    feuillage = Geo()
    deco = Geo()
    boules = ["rouge", "or", "argent", "rouge", "bleu", "or", "rouge", "argent"]
    for e, (z0, z1, r0, r1) in enumerate(ETAGES):
        rot = PI / 8 + (PI / 8 if e % 2 else 0)
        feuillage.merge(g_tronc(0, 0, z0, z1, r0, r1, 8, rot=rot, uv=("cyl",), tuile=4.0, haut=(r1 > 0)))
        zg = z0 + (z1 - z0) * (0.22 if e < 3 else 0.3)
        sag = 1.0 if e < 2 else 0.8
        rz = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        for i in range(8):
            a1, a2 = rot + 2 * PI * i / 8, rot + 2 * PI * (i + 1) / 8
            am = (a1 + a2) / 2
            pts = []
            for s in range(9):
                tt = s / 8
                z = zg - sag * 4 * tt * (1 - tt)
                r = rz(z)
                p1 = (r * math.cos(a1), r * math.sin(a1))
                p2 = (r * math.cos(a2), r * math.sin(a2))
                q = (p1[0] + (p2[0] - p1[0]) * tt, p1[1] + (p2[1] - p1[1]) * tt)
                pts.append((q[0] + 0.25 * math.cos(am), q[1] + 0.25 * math.sin(am), z))
            deco.merge(g_tube(pts, 0.22, 5, uv="or_clair", bouts=False))
            rb = 0.95 - 0.12 * e
            zc = zg - 0.15 - rb
            rc = rz(zc)
            deco.merge(g_sphere((rc + 0.35) * math.cos(a1), (rc + 0.35) * math.sin(a1), zc, rb, 10, 6, uv=boules[(i + e) % 8]))
            if e < 3:
                zm = zg + (z1 - zg) * 0.45
                rm = rz(zm) * math.cos(PI / 8)
                deco.merge(g_sphere((rm + 0.3) * math.cos(am), (rm + 0.3) * math.sin(am), zm, rb * 0.85, 10, 6, uv=boules[(i + e + 3) % 8]))
    centre.geo("sapin", feuillage)
    centre.geo("deco", deco)
    etoile = g_etoile((0, 0, 44.4), 3.4, 1.45, 0.9, "xz")
    etoile.merge(g_etoile((0, 0, 44.4), 3.4, 1.45, 0.9, "yz"))
    centre.geo("deco", etoile)
    # collisions du sapin : cylindres empilés sur l'enveloppe ; le 1er va jusqu'à 11,5 (aucune marche atteignable
    # depuis les cadeaux de 4 studs : on ne grimpe pas dans le sapin)
    def enveloppe(z):
        r = 0.0
        for (z0, z1, r0, r1) in ETAGES:
            if z0 <= z <= z1:
                r = max(r, r0 + (r1 - r0) * (z - z0) / (z1 - z0))
        return r * (1 + math.cos(PI / 8)) / 2
    zs = [4, 11.5, 15, 19, 23, 27, 31, 35, 41]
    for i in range(len(zs) - 1):
        za, zb_ = zs[i], zs[i + 1]
        r = max(enveloppe(za + (zb_ - za) * 0.4), 0.8)
        centre.col("cyl", 0, 0, za, zb_, r, coul="sapin")
    centre.col("boule", 0, 0, 44.4, 2.6, coul="or")

    # cadeaux au pied du sapin (4 studs au plus, rien d'empilé) : 2 groupes + leur rotation
    pied = Ctx("Centre", sym=True)
    def polaire(r, a_deg, t=0.0):
        a = math.radians(a_deg)
        return (r * math.cos(a) - t * math.sin(a), r * math.sin(a) + t * math.cos(a))
    R_IN = R_BAC * math.cos(PI / 8)
    x, y = polaire(R_IN + 2.6, 45)
    cadeau(pied, x, y, 0, 5.2, 5.2, 4.0, "R", 45)
    x, y = polaire(R_IN + 1.6, 45, 4.2)
    cadeau(pied, x, y, 0, 3.2, 3.2, 2.6, "B", 45, noeud=True)
    x, y = polaire(R_IN + 2.2, 135)
    cadeau(pied, x, y, 0, 6.0, 4.4, 4.0, "V", 135)
    x, y = polaire(R_IN + 1.6, 135, -3.8)
    cadeau(pied, x, y, 0, 3.2, 3.2, 2.4, "O", 135, noeud=True)
    # bandes de la patinoire sur les 4 côtés en diagonale (couverts bas, on saute par-dessus)
    long_cote = 2 * APO_PAT * math.tan(PI / 8)
    for ang in (45, 135):
        bande_patinoire(Ctx("Centre", sym=True), ang, APO_PAT, long_cote - 3.0)
    # boules géantes aux coins de la place
    boule_geante(Ctx("Centre", sym=True), 28, 28, 3.6, "rouge")
    # (retiré le 2026-12-11, map allégée) boule_geante(Ctx("Centre", sym=True), -28, 28, 3.6, "or")

    # ------------------------------------------------------------------ LE MARCHÉ DE NOËL (4 rangées en moulinet)
    # rangée nord : x -44..16, y 36..44 ; rangée est : x 36..44, y -16..44 ; sud / ouest = rotation
    # (2026-12-11, le user : « mets un peu moins d'obstacles ou de maisons, à 8 on se perd vite ») : 3 échoppes par
    # rangée au lieu de 5, centrées au même endroit (la place s'ouvre, le moulinet reste)
    rangee_marche("Nord", T2(0, -P_PLACE + 4, P_PLACE), ["rouge", "creme", "vert"], 0)
    rangee_marche("Est", T2(3, P_PLACE, P_PLACE - 4), ["bois", "rouge", "creme"], 1)
    # guirlandes lumineuses tendues du haut du sapin aux faîtages du marché (décor en hauteur, sans collision :
    # fil fin + ampoules, toujours à plus de 13 studs du sol, ne cachent personne)
    z_faite = 8.0 + 4.0 * math.tan(math.radians(50)) + 0.5
    for zone, bout in (("Nord", (-24.0, P_PLACE + 4)), ("Nord", (-4.0, P_PLACE + 4)),
                       ("Est", (P_PLACE + 4, 24.0)), ("Est", (P_PLACE + 4, 4.0))):
        a = math.atan2(bout[1], bout[0])
        A = (5.6 * math.cos(a), 5.6 * math.sin(a), 30.8)
        B = (bout[0], bout[1], z_faite)
        L = math.dist(A, B)
        nb = max(8, int(L))
        fil = [(A[0] + (B[0] - A[0]) * i / nb, A[1] + (B[1] - A[1]) * i / nb,
                A[2] + (B[2] - A[2]) * i / nb - 2.2 * 4 * (i / nb) * (1 - i / nb)) for i in range(nb + 1)]
        cz = Ctx(zone, sym=True)
        cz.geo("deco", g_tube(fil, 0.09, 5, uv="vert_fonce", bouts=False))
        guirlande_ampoules(cz, [(p[0], p[1], p[2] - 0.32) for p in fil[1:-1]], 1.7, r=0.3, decal=len(PIECES) % 4)

    # ------------------------------------------------------------------ L'ATELIER (nord) / LA POSTE (sud, en vert)
    atelier = Ctx("Nord", T2(0, XC_ATELIER, 0), sym=True, echange=True)
    X, Y0, Y1, HE, HR = 24, 68, 88, 12, 20.0
    TENON = 0.1

    def ouverture(axe, a0, a1, p0, p1, z0, z1, c=0.8):
        porte = z0 <= 0
        t = TENON
        zb = -3 if porte else z0 - c
        zc = 0 if porte else z0 - c
        zv = -3 if porte else z0
        ztb = 0 if porte else zc - t
        ztv = -3 if porte else zc + t
        def o(a_0, a_1, p_0, p_1, z_0, z_1):
            return (a_0, a_1, p_0, p_1, z_0, z_1) if axe == "y" else (p_0, p_1, a_0, a_1, z_0, z_1)
        m = (p1 - p0) * 0.25
        return (o(a0 - c, a1 + c, p0 - 1, p1 + 1, zb, z1 + c), o(a0 - c, a1 + c, p0, p1, zc, z1 + c),
                o(a0, a1, p0 - 1, p1 + 1, zv, z1), o(a0 - c - t, a1 + c + t, p0 + m, p1 - m, ztb, z1 + c + t),
                o(a0 - c + t, a1 + c - t, p0 + m - 1, p1 - m + 1, ztv, z1 + c - t))
    ouvs = [ouverture("y", -18, -10, Y0, Y0 + 2, 0, 8), ouverture("y", 10, 18, Y0, Y0 + 2, 0, 8),
            ouverture("y", -3, 3, Y0, Y0 + 2, 4, 8), ouverture("y", -4, 4, Y1 - 2, Y1, 0, 8),
            ouverture("x", 75, 81, -X, -X + 2, 0, 8), ouverture("x", 75, 81, X - 2, X, 0, 8)]
    salle = ("box", -X + 2, X - 2, Y0 + 2, Y1 - 2, -3, HE + 1)
    trous_vis, trous_col = [salle], [salle]
    for (tm, cadre, vide, tenon, vide_tenon) in ouvs:
        trous_vis.append(("box",) + tm)
        trous_col.append(("box",) + vide)
        atelier.boite("creme", *cadre, trous=[("box",) + vide], col=False)
        atelier.boite("creme", *tenon, trous=[("box",) + vide_tenon], visuel=True, col=False)
    cr_ens, pa_ens = fenetre_creuse(Y0, -5, 5, 9.3, 11.3, "x", prof=0.4, inset=0.25)
    atelier.boite("rouge", -X, X, Y0, Y1, 0, HE, trous=trous_vis, creux=[cr_ens], col=False)
    for b in decouper(-X, X, Y0, Y1, 0, HE, [c[1:] for c in trous_col]):
        atelier.col("box", *b, coul="rouge")
    x0e, x1e, y0e, y1e, z0e, z1e = pa_ens
    Ctx("Nord", sym=False).boite("deco", x0e + XC_ATELIER, x1e + XC_ATELIER, y0e, y1e, z0e, z1e, col=False, enterre=False,
                                 uv=("panneau", "enseigne_etoile", "or", 1))
    Ctx("Sud", sym=False).boite("deco", -x1e - XC_ATELIER, -x0e - XC_ATELIER, -y1e, -y0e, z0e, z1e, col=False, enterre=False,
                                uv=("panneau", "enseigne_cadeau", "or", 1))
    atelier.geo("rouge", g_prisme(-X, X, Y0, Y1, HE, HR, "x"))
    atelier.geo("neige", g_chevron(-X, X, Y0, Y1, HE, HR, 1.2, "x"))
    atelier.col("rampe", -X, X, Y0, (Y0 + Y1) / 2, HE, HR + 1.2, "+y", coul="neige")
    atelier.col("rampe", -X, X, (Y0 + Y1) / 2, Y1, HE, HR + 1.2, "-y", coul="neige")
    atelier.boite("bois", -X + 2, X - 2, Y0 + 2, Y1 - 2, 11, HE, enterre=False, coul="bois")      # plafond
    atelier.boite("bois", -X + 1, X - 1, Y0 + 1, Y1 - 1, -2, 0, enterre=False, col=False)         # plancher (bords dans les murs)
    atelier.geo("creme", g_boite(12, 15.5, 80, 83.5, 13, 25))
    atelier.geo("neige", g_boite(12, 15.5, 80, 83.5, 25, 25.7))
    atelier.col("box", 12, 15.5, 80, 83.5, 14, 25.7, coul="creme")
    feston = []
    for i in range(7):
        xa_, xb_ = -X + 1 + i * (2 * X - 2) / 7, -X + 1 + (i + 1) * (2 * X - 2) / 7
        for s in range(5):
            tt = s / 4
            if i and s == 0:
                continue
            feston.append((xa_ + (xb_ - xa_) * tt, Y0 - 0.32, HE - 0.4 - 1.0 * 4 * tt * (1 - tt)))
    atelier.geo("deco", g_tube(feston, 0.3, 6, uv="vert_fonce"))
    guirlande_ampoules(atelier, [(p[0], p[1] - 0.3, p[2] - 0.3) for p in feston], 1.6)
    couronne(atelier, (-X - 0.15, 78, 15.0), 1.5, axe="x", sens=-1)
    couronne(atelier, (X + 0.15, 78, 15.0), 1.5, axe="x", sens=1)
    # intérieur : établi central (poitrine) + paquets, 2 vitrines de jouets contre le mur du fond
    atelier.boite("bois", -6, 6, 75.4, 80.6, 0, 3.6, coul="bois")
    atelier.boite("bois", -6.4, 6.4, 75.0, 81.0, 3.6, 4.0, enterre=False, coul="bois")
    for i, (xx, yy, w) in enumerate(((-4.4, 76.6, "R"), (-1.4, 79.2, "C"), (2.0, 76.8, "S"), (4.6, 79.4, "V"), (-4.2, 79.6, "O"), (1.4, 79.4, "B"))):
        cadeau(atelier, xx, yy, 4.0, 1.8, 1.8, 1.4, w, 12 * (i - 2.5), col=False)
    atelier.col("box", -6.4, 6.4, 75.0, 81.0, 4.0, 5.4, coul="cadeau_R")
    for sx in (-1, 1):
        xa_, xb_ = sorted((sx * 12, sx * 22))
        va, vb = sorted((sx * 12.8, sx * 21.2))
        atelier.boite("bois", xa_, xb_, 84.4, 86, 0, 7, creux=[("box", va, vb, 83, 85.0, 0.8, 6.4)], coul="bois")
        atelier.boite("deco", va - 0.05, vb + 0.05, 84.9, 85.6, 0.75, 6.45, col=False, enterre=False, uv=("panneau", "vitrine_jouets", "brun", 1))
    # traîneau du Père Noël (rue nord, devant l'atelier, vers l'ouest) ; au sud : le traîneau à la hotte
    traineau("Nord", -26, 56, pere_noel=True)
    sapin_bac(Ctx("Nord", sym=True), 4, 57)                         # sapin décoré devant l'atelier / la poste
    traineau("Sud", 26, -56, pere_noel=False, k=2)

    # ------------------------------------------------------------------ NORD-OUEST : la maison en pain d'épices
    # (porte vers l'est, face au traîneau), bonshommes de neige, sapin en bac, fort de neige, gros tas de cadeaux
    maison_pain_epice("NO", T2(1, -56, 54))
    no = Ctx("NO", sym=True)
    bonhomme("NO", -40.5, 66, k=1, s=1.2)
    # (retiré le 2026-12-11, map allégée) bonhomme("NO", -36, 77, k=1, s=1.15, echarpe="vert")
    sapin_bac(no, -80, 82)
    barriere(no, -98, -86, 70, h=4.0)
    mur_neige(no, -100, -92, 92, h=4.0)                              # fort de neige en L dans le coin
    mur_neige(Ctx("NO", T2(1, -91, 0), sym=True), 84, 93, 0, h=4.0)
    cadeau(no, -46, 94, 0, 8.0, 12.0, 6.0, "V", 0)
    cadeau(no, -45.6, 93.0, 6.0, 5.6, 5.6, 4.4, "R", 12)
    cadeau(no, -46.4, 98.4, 6.0, 4.0, 3.6, 3.0, "S", -6, noeud=True)
    cadeau(no, -46, 93.0, 10.4, 3.6, 3.6, 3.0, "O", -8, noeud=True)
    # (retiré le 2026-12-11, map allégée) cadeau(no, -84, 40, 0, 8.0, 8.0, 5.0, "B", 0)
    # (retiré le 2026-12-11, map allégée) cadeau(no, -83.6, 40.4, 5.0, 4.8, 4.8, 3.6, "R", 15, noeud=True)

    # ------------------------------------------------------------------ RUELLE NORD : tas de bûches contre les maisons
    tas_buches(Ctx("Nord", sym=True), 8, 20, D - 2.0, h=5.0, prof=4.0)

    # ------------------------------------------------------------------ NORD-EST : chalets (vin chaud, jouets), cadeaux
    chalet("NE", 58, 48, 0)
    ne = Ctx("NE", sym=True)
    cadeau(ne, 48, 56, 0, 8.0, 8.0, 6.0, "O", 0)
    cadeau(ne, 48.4, 55.6, 6.0, 5.6, 5.6, 4.0, "V", -14)
    cadeau(ne, 47.6, 56.2, 10.0, 3.4, 3.4, 2.8, "C", 10, noeud=True)
    bonhomme("NE", 85, 62, k=3, s=1.0, echarpe="vert")
    # (retiré le 2026-12-11, map allégée) chalet("NE", 66, 64, 3)
    chalet("NE", 56, 94, 3)

    # ------------------------------------------------------------------ EST : terrasse de luge + abords
    est = Ctx("Est", sym=True)
    est.boite("bois", 88, D, -32, 32, 0, 7, col=False)
    est.boite("neige", 88, D, -32, 32, 7, 8, enterre=False, col=False)
    est.col("box", 88, D, -32, 32, 0, 8, coul="neige")
    est.geo("neige", g_rampe(88, D, 32, 56, 0, 8, "-y", enterre=ENTERRE))
    est.col("rampe", 88, D, 32, 56, 0, 8, "-y", coul="neige")
    barriere(Ctx("Est", T2(1, 89.4, 0), sym=True), -31.0, -7.0, 0, h=2.6, z0=8)
    barriere(Ctx("Est", T2(1, 89.4, 0), sym=True), 7.0, 31.0, 0, h=2.6, z0=8)
    barriere(est, 89.85, D + 0.6, -31.0, h=2.6, z0=8)                  # (le poteau du bout entre dans la maison)
    bonhomme("Est", 97, -21, z0=8, k=3, s=1.0)
    chalet("Est", 48, 18, 1)                                           # kiosque adossé à la rangée est
    # (retiré le 2026-12-11, map allégée) cadeau(est, 61, -6, 0, 8.0, 8.0, 6.0, "S", 0)
    # (retiré le 2026-12-11, map allégée) cadeau(est, 61.4, -6.4, 6.0, 5.4, 5.4, 4.4, "B", 18, noeud=True)
    cadeau(est, 70, -26, 0, 8.0, 8.0, 6.0, "C", 0)
    cadeau(est, 70, -26, 6.0, 6.0, 6.0, 5.0, "R", 14)
    cadeau(est, 70, -26, 11.0, 4.0, 4.0, 3.6, "V", -10, noeud=True)
    # (retiré le 2026-12-11, map allégée) chalet("Est", 75, 6, 0)
    # (retiré le 2026-12-11, map allégée) bonhomme("Est", 76, 32, k=3, s=1.3, echarpe="vert")
    # (retiré le 2026-12-11, map allégée) cadeau(est, 84, 20, 0, 8.0, 8.0, 6.0, "R", 0)
    # (retiré le 2026-12-11, map allégée) cadeau(est, 84.4, 19.6, 6.0, 4.6, 4.6, 3.4, "C", 20, noeud=True)
    # (retiré le 2026-12-11, map allégée) tas_buches(Ctx("Est", T2(1, 0, 0), sym=True), 18, 30, -62, h=4.0)

    # ------------------------------------------------------------------ ENCEINTE : maisons (nord et est ; sud et ouest = rotation)
    nord = [(-104, -76, "creme", 16, 34, "porte_rouge"), (-76, -52, "rouge", 18, 38, "porte_verte"),
            (-52, -24, "creme", 14, 32, "porte_verte"), (-24, -4, "vert", 18, 40, "porte_rouge"),
            (-4, 24, "bois", 16, 34, "porte_rouge"), (24, 48, "creme", 18, 36, "porte_rouge"),
            (48, 76, "rouge", 16, 34, "porte_verte"), (76, 104, "vert", 14, 34, "porte_rouge")]
    est_m = [(-104, -80, "vert", 16, 38, "porte_rouge"), (-80, -52, "creme", 18, 32, "porte_verte"),
             (-52, -32, "rouge", 14, 40, "porte_verte"), (-32, 0, "creme", 16, 30, "porte_rouge"),
             (0, 28, "bois", 18, 34, "porte_verte"), (28, 52, "rouge", 16, 36, "porte_verte"),
             (52, 80, "creme", 14, 34, "porte_rouge"), (80, 104, "vert", 18, 36, "porte_rouge")]
    for i, (a0, a1, fam, he, pt, porte) in enumerate(nord):
        maison_rangee("EncN", T2(0), a0, a1, fam, he, pt, porte, i)
    for i, (a0, a1, fam, he, pt, porte) in enumerate(est_m):
        maison_rangee("EncE", T2(3), a0, a1, fam, he, pt, porte, i)
    tour_coin("CoinNE", T2(0))
    tour_coin("CoinNO", T2(1))
    for x in (-76, 48):
        sucre_orge("EncN", T2(0, x, D))
    for y in (80, -80):
        sucre_orge("EncE", T2(3, D, y))


# points d'apparition (x, y, hauteur du sol) : 8 dessinés + leur rotation de 180° = 16
SPAWNS = [(-4, 77, 0), (28, 77, 0), (-30, 98, 0), (92, 92, 0), (80, 44, 0), (85, -12, 0), (-74, 96, 0), (-96, 46, 0)]
BARILS = [(0, 30), (54, 32), (-6, 50)]

# ---------------------------------------------------------------------------------------------------------
# TRAÎNEAU + PÈRE NOËL
# ---------------------------------------------------------------------------------------------------------
def traineau(zone, x, y, pere_noel=True, k=0):
    # traîneau rouge et or, avant (col de cygne) vers -x dans son repère ; chargé de cadeaux ; couvert
    ctx = Ctx(zone, T2(k, x, y), sym=False)
    corps = [(-6.2, 1.6), (8.4, 1.6), (9.4, 2.2), (9.9, 3.6), (9.8, 5.4), (9.0, 6.0), (8.2, 5.4), (7.8, 4.0),
             (-4.6, 4.0), (-6.6, 4.6), (-7.8, 5.5), (-8.3, 6.3), (-9.3, 6.1), (-9.4, 5.0), (-8.2, 3.4), (-7.2, 2.2)]
    g = g_extrude(corps, "xz", -3.0, 3.0, uv="rouge")
    # liseré or sur le bord haut des flancs
    bord = [(9.0, 6.0), (8.2, 5.4), (7.8, 4.0), (-4.6, 4.0), (-6.6, 4.6), (-7.8, 5.5), (-8.3, 6.3)]
    for sy in (-3.05, 3.05):
        g.merge(g_tube(reechantillonner([(px, sy, pz) for px, pz in bord], 0.8), 0.2, 6, uv="or"))
        # volutes dorées peintes en relief : 2 spirales reliées par un filet
        for cx_, sens in ((-3.6, 1), (4.4, -1)):
            spir = []
            for i in range(25):
                tt = i / 24
                an = PI * 1.5 + sens * tt * 3.2 * PI / 1.6
                rr = 1.0 * (1 - 0.75 * tt)
                spir.append((cx_ + rr * math.cos(an), sy * 1.0, 2.85 + rr * math.sin(an)))
            g.merge(g_tube(spir, 0.13, 5, uv="or"))
        g.merge(g_tube([(-3.6, sy, 1.85), (4.4, sy, 1.85)], 0.13, 5, uv="or"))
    # patins dorés (enroulés à l'avant) + montants
    for sy in (-3.4, 3.4):
        patin = [(9.8, sy, 0.75), (9.9, sy, 0.3), (-6.5, sy, 0.3), (-8.6, sy, 0.8), (-9.9, sy, 2.2), (-10.2, sy, 3.6),
                 (-9.6, sy, 4.4), (-8.8, sy, 4.3), (-8.6, sy, 3.6)]
        g.merge(g_tube(reechantillonner(patin, 0.7), 0.3, 8, uv="or"))
        ym = sy - math.copysign(0.4, sy)                                   # montants : du patin au flanc
        for px in (-4.0, 2.0, 7.5):
            g.merge(g_boite(px - 0.25, px + 0.25, ym - 0.25, ym + 0.25, 0.3, 1.9, uv=("teinte", "or")))
    ctx.geo("deco", g)
    # chargement : cadeaux à l'arrière
    cadeau(ctx, 6.6, -1.5, 4.0, 2.8, 2.6, 2.4, "R", 5)
    cadeau(ctx, 6.4, 1.6, 4.0, 3.0, 2.6, 3.2, "C", -6)
    cadeau(ctx, 6.5, 0.0, 6.4 if pere_noel else 7.2, 2.2, 2.2, 1.8, "O", 20, noeud=True)
    if pere_noel:
        cadeau(ctx, 3.0, -1.4, 4.0, 2.6, 2.4, 2.2, "B", -10, noeud=True)
        cadeau(ctx, 3.2, 1.5, 4.0, 2.4, 2.6, 3.0, "V", 12)
        pere(ctx, -2.2, 0.0, 4.0)
        ctx.col("cyl", -2.2, 0.0, 4.0, 10.4, 1.7, coul="rouge")
    else:
        # hotte (gros sac) + cadeaux qui dépassent
        h = g_sphere(1.4, 0, 6.2, 2.6, 16, 9, uv="rouge_fonce", sz=0.95)
        h.merge(g_tronc(1.4, 0, 8.3, 9.4, 1.1, 0.9, 10, uv=("teinte", "rouge_fonce")))
        h.merge(g_tore((1.4, 0, 8.6), 1.15, 0.22, axe="z", nu=12, nv=5, uv="or"))
        ctx.geo("deco", h)
        cadeau(ctx, 0.9, 0.6, 9.0, 1.6, 1.6, 1.6, "S", 25, col=False)
        cadeau(ctx, -2.8, 0.0, 4.0, 3.0, 3.0, 2.4, "B", 0, noeud=True)
        ctx.col("boule", 1.4, 0, 6.2, 2.6, coul="rouge_fonce")
        ctx.col("cyl", 1.4, 0, 8.0, 10.6, 1.2, coul="rouge_fonce")
    ctx.col("box", -6.6, 9.9, -3.7, 3.7, 0, 4.0, coul="rouge")
    ctx.col("box", -10.2, -6.6, -3.7, 3.7, 0, 6.4, coul="rouge")
    ctx.col("box", 7.8, 9.9, -3.0, 3.0, 4.0, 6.0, coul="rouge")


def pere(ctx, x, y, z0):
    # Père Noël assis, regarde vers -x (sens de la marche) ; figure stylisée originale (aucune marque)
    g = Geo()
    hz = z0 + 4.7                                                          # centre de la tête
    g.merge(g_tronc(x, y, z0 - 0.3, z0 + 3.4, 1.65, 1.1, 14, uv=("teinte", "rouge"), lisse=True))           # manteau
    g.merge(g_tronc(x, y, z0 + 0.0, z0 + 0.45, 1.75, 1.72, 14, uv=("teinte", "blanc"), lisse=True))          # bord de fourrure
    g.merge(g_tronc(x, y, z0 + 1.25, z0 + 1.75, 1.56, 1.50, 14, uv=("teinte", "noir"), lisse=True))           # ceinture
    g.merge(g_boite(x - 1.75, x - 1.45, y - 0.42, y + 0.42, z0 + 1.15, z0 + 1.85, uv=("teinte", "or")))       # boucle
    g.merge(g_boite(x - 1.66, x - 1.2, y - 0.3, y + 0.3, z0 + 1.85, z0 + 3.2, uv=("teinte", "blanc")))        # fourrure devant
    g.merge(g_tore((x, y, z0 + 3.45), 1.05, 0.32, axe="z", nu=14, nv=6, uv="blanc"))                         # col
    g.merge(g_sphere(x, y, hz, 1.1, 16, 10, uv="peau"))                                                         # tête
    barbe = g_tronc(0, 0, 0, 1.9, 1.05, 0.15, 14, uv=("teinte", "blanc"), lisse=True)
    g.merge(barbe.map(lambda p: (x - 0.45 + p[0] * 0.9, y + p[1], hz + 0.05 - p[2])))
    for sg in (-1, 1):
        g.merge(g_sphere(x - 1.0, y + sg * 0.42, hz - 0.05, 0.38, 10, 6, uv="blanc", sz=0.6))               # moustache
        g.merge(g_sphere(x - 0.98, y + sg * 0.36, hz + 0.42, 0.13, 8, 5, uv="noir"))                       # yeux
        g.merge(g_sphere(x - 0.86, y + sg * 0.62, hz + 0.08, 0.24, 8, 5, uv="joue"))                        # joues
    g.merge(g_sphere(x - 1.12, y, hz + 0.15, 0.24, 8, 5, uv="joue"))                                         # nez
    # bonnet : bord de fourrure + cône penché + pompon
    g.merge(g_tore((x, y, hz + 0.55), 1.02, 0.3, axe="z", nu=14, nv=6, uv="blanc"))
    b1 = g_tronc(0, 0, 0, 1.6, 1.0, 0.45, 12, uv=("teinte", "rouge"), lisse=True)
    g.merge(b1.map(lambda p: (x + p[0] + p[2] * 0.25, y + p[1], hz + 0.6 + p[2])))
    b2 = g_tronc(0, 0, 0, 1.3, 0.45, 0.08, 10, uv=("teinte", "rouge"), lisse=True)
    g.merge(b2.map(lambda p: (x + 0.4 + p[2] * 0.9 + p[0], y + p[1], hz + 2.15 + p[0] * 0.0 - p[2] * 0.55 + 0.0)))
    g.merge(g_sphere(x + 0.4 + 1.25, y, hz + 2.15 - 0.75, 0.38, 10, 6, uv="blanc"))
    # bras : l'un salue (main levée), l'autre posé devant lui
    salut = [(x - 0.2, y - 1.15, z0 + 2.9), (x - 0.4, y - 2.0, z0 + 3.6), (x - 0.6, y - 2.25, z0 + 5.0)]
    g.merge(g_tube(reechantillonner(salut, 0.5), 0.42, 10, uv="rouge"))
    g.merge(g_tore((x - 0.6, y - 2.25, z0 + 4.95), 0.42, 0.18, axe="z", nu=10, nv=5, uv="blanc"))
    g.merge(g_sphere(x - 0.6, y - 2.25, z0 + 5.5, 0.48, 10, 6, uv="noir"))
    renes = [(x - 0.2, y + 1.15, z0 + 2.9), (x - 1.2, y + 1.3, z0 + 2.4), (x - 2.2, y + 0.8, z0 + 2.3)]
    g.merge(g_tube(reechantillonner(renes, 0.5), 0.42, 10, uv="rouge"))
    g.merge(g_sphere(x - 2.35, y + 0.75, z0 + 2.3, 0.48, 10, 6, uv="noir"))
    ctx.geo("deco", g)


# ---------------------------------------------------------------------------------------------------------
# SYMÉTRIE (rotation de 180° autour du centre)
# ---------------------------------------------------------------------------------------------------------
def tourner_piece(p):
    q = Piece(p.fam_rot or p.fam, ZONE_ROT.get(p.zone, p.zone + "_S"), p.kind, None, False, None, p.lisse)
    r6 = lambda c: ((c[0], -c[2], -c[1], -c[4], -c[3], c[5], c[6]) if c[0] == "box" else
                    ("ngon", -c[1], -c[2], c[3], c[4], c[5], c[6], c[7] + PI))
    if p.kind == "box":
        x0, x1, y0, y1, z0, z1 = p.data["b"]
        uv = p.data["uv"]
        if uv is not None and uv[0] == "panneau":
            pass
        q.data = {"b": (-x1, -x0, -y1, -y0, z0, z1), "trous": [r6(c) for c in p.data["trous"]],
                  "creux": [r6(c) for c in p.data["creux"]], "enterre": p.data["enterre"], "uv": uv, "rot": True}
    else:
        q.data = {"g": p.data["g"].map(lambda v: (-v[0], -v[1], v[2])), "creux": [r6(c) for c in p.data["creux"]], "tc": p.data.get("tc")}
    return q


def tourner_col(c):
    d = dict(c)
    d["sym"] = False
    if c.get("ech"):
        d["fam"] = ECHANGE_FAM.get(c["fam"], c["fam"])
    if c["t"] in ("box", "rampe"):
        x0, x1, y0, y1, z0, z1 = c["b"]
        d["b"] = (-x1, -x0, -y1, -y0, z0, z1)
        if c["t"] == "rampe":
            d["haut"] = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y"}[c["haut"]]
    elif c["t"] == "obox":
        d["c"] = (-c["c"][0], -c["c"][1], c["c"][2])
    elif c["t"] == "cyl":
        d["c"] = (-c["c"][0], -c["c"][1])
    elif c["t"] == "boule":
        d["c"] = (-c["c"][0], -c["c"][1], c["c"][2])
    return d


def plan_complet():
    construire_plan()
    pieces = list(PIECES)
    for p in list(PIECES):
        if p.sym:
            pieces.append(tourner_piece(p))
    cols = list(COLS) + [tourner_col(c) for c in COLS if c["sym"]]
    for i, p in enumerate(pieces):
        p.idx = i
    return pieces, cols


def spawns_barils():
    sp = SPAWNS + [(-x, -y, z) for (x, y, z) in SPAWNS]
    ba = BARILS + [(-x, -y) for (x, y) in BARILS]
    return sp, ba


def vers_roblox(x, y, z):
    return [round(x, 3), round(z, 3), round(-y, 3)]


def collisions_json(cols):
    out = []
    for c in cols:
        if c["t"] == "box":
            a0, a1, b0, b1, c0, c1 = c["b"]
            out.append({"t": "box", "c": vers_roblox((a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2),
                        "s": [round(a1 - a0, 3), round(c1 - c0, 3), round(b1 - b0, 3)], "fam": c["fam"]})
        elif c["t"] == "obox":
            (x, y, z), (sx, sy, sz) = c["c"], c["s"]
            out.append({"t": "box", "c": vers_roblox(x, y, z), "s": [round(sx, 3), round(sz, 3), round(sy, 3)],
                        "ry": round(c["yaw"] % 360, 3), "fam": c["fam"]})
        elif c["t"] == "rampe":
            x0, x1, y0, y1, zb, zh = c["b"]
            out.append({"t": "rampe", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (zb + zh) / 2),
                        "s": [round(x1 - x0, 3), round(zh - zb, 3), round(y1 - y0, 3)], "haut": c["haut"], "fam": c["fam"]})
        elif c["t"] == "cyl":
            (x, y), (z0, z1), r = c["c"], c["z"], c["r"]
            out.append({"t": "cyl", "c": vers_roblox(x, y, (z0 + z1) / 2), "s": [round(2 * r, 3), round(z1 - z0, 3), round(2 * r, 3)], "fam": c["fam"]})
        else:
            (x, y, z), r = c["c"], c["r"]
            out.append({"t": "boule", "c": vers_roblox(x, y, z), "s": [round(2 * r, 3)] * 3, "fam": c["fam"]})
    return out


# ---------------------------------------------------------------------------------------------------------
# CONTRÔLES AUTOMATIQUES (python pur + numpy) : places libres, lignes de vue, passages étroits, distances
# ---------------------------------------------------------------------------------------------------------
def _formes_2d(cols, z):
    # coupe horizontale des collisions à la hauteur z : ("rect", cx, cy, hx, hy, yaw_rad) ou ("cercle", cx, cy, r)
    out = []
    for i, c in enumerate(cols):
        t = c["t"]
        if t == "box":
            x0, x1, y0, y1, z0, z1 = c["b"]
            if z0 <= z <= z1:
                out.append(("rect", (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0.0, i))
        elif t == "obox":
            (cx, cy, cz), (sx, sy, sz) = c["c"], c["s"]
            if cz - sz / 2 <= z <= cz + sz / 2:
                out.append(("rect", cx, cy, sx / 2, sy / 2, math.radians(c["yaw"]), i))
        elif t == "rampe":
            x0, x1, y0, y1, zb, zh = c["b"]
            if z < zb or z > zh:
                continue
            f = (z - zb) / (zh - zb)
            h = c["haut"]
            if h == "+x":
                x0 = x0 + (x1 - x0) * f
            elif h == "-x":
                x1 = x1 - (x1 - x0) * f
            elif h == "+y":
                y0 = y0 + (y1 - y0) * f
            else:
                y1 = y1 - (y1 - y0) * f
            out.append(("rect", (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0.0, i))
        elif t == "cyl":
            (cx, cy), (z0, z1), r = c["c"], c["z"], c["r"]
            if z0 <= z <= z1:
                out.append(("cercle", cx, cy, r, 0, 0, i))
        else:
            (cx, cy, cz), r = c["c"], c["r"]
            if abs(z - cz) < r:
                out.append(("cercle", cx, cy, math.sqrt(r * r - (z - cz) ** 2), 0, 0, i))
    return out


def _lancer(formes, P, Dd):
    # distance de chaque rayon (P[i] + t D[i]) à la première forme touchée (numpy)
    import numpy as np
    best = np.full(len(P), 1e9)
    for f in formes:
        if f[0] == "rect":
            _, cx, cy, hx, hy, a, _i = f
            ca, sa = math.cos(-a), math.sin(-a)
            px, py = P[:, 0] - cx, P[:, 1] - cy
            lx, ly = px * ca - py * sa, px * sa + py * ca
            dx, dy = Dd[:, 0] * ca - Dd[:, 1] * sa, Dd[:, 0] * sa + Dd[:, 1] * ca
            with np.errstate(divide="ignore", invalid="ignore"):
                t1x, t2x = (-hx - lx) / dx, (hx - lx) / dx
                t1y, t2y = (-hy - ly) / dy, (hy - ly) / dy
            tminx = np.where(np.abs(dx) < 1e-12, np.where(np.abs(lx) <= hx, -1e9, 1e9), np.minimum(t1x, t2x))
            tmaxx = np.where(np.abs(dx) < 1e-12, np.where(np.abs(lx) <= hx, 1e9, -1e9), np.maximum(t1x, t2x))
            tminy = np.where(np.abs(dy) < 1e-12, np.where(np.abs(ly) <= hy, -1e9, 1e9), np.minimum(t1y, t2y))
            tmaxy = np.where(np.abs(dy) < 1e-12, np.where(np.abs(ly) <= hy, 1e9, -1e9), np.maximum(t1y, t2y))
            te, ts = np.maximum(tminx, tminy), np.minimum(tmaxx, tmaxy)
            ok = (ts >= np.maximum(te, 0))
            t = np.where(ok, np.maximum(te, 0), 1e9)
        else:
            _, cx, cy, r, _a, _b, _i = f
            px, py = P[:, 0] - cx, P[:, 1] - cy
            b = px * Dd[:, 0] + py * Dd[:, 1]
            cc = px * px + py * py - r * r
            disc = b * b - cc
            sq = np.sqrt(np.maximum(disc, 0))
            t0 = -b - sq
            t1 = -b + sq
            t = np.where(disc < 0, 1e9, np.where(t1 < 0, 1e9, np.maximum(t0, 0)))
        best = np.minimum(best, t)
    return best


def _boite_libre(cols, x, y, z0, z1, h=2.0):
    # aucune collision dans la boîte [x-h, x+h] x [y-h, y+h] x [z0, z1]
    for c in cols:
        t = c["t"]
        if t == "box":
            a0, a1, b0, b1, c0, c1 = c["b"]
            if a0 < x + h and a1 > x - h and b0 < y + h and b1 > y - h and c0 < z1 and c1 > z0:
                return False
        elif t == "obox":
            (cx, cy, cz), (sx, sy, sz) = c["c"], c["s"]
            if not (cz - sz / 2 < z1 and cz + sz / 2 > z0):
                continue
            a = math.radians(c["yaw"])
            # SAT 2D entre le carré (axes du monde) et le rectangle tourné
            ok = True
            for ax in ((1, 0), (0, 1), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))):
                p1 = [ax[0] * (x + sx_) + ax[1] * (y + sy_) for sx_ in (-h, h) for sy_ in (-h, h)]
                ux, uy = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
                p2 = [ax[0] * (cx + i * sx / 2 * ux[0] + j * sy / 2 * uy[0]) + ax[1] * (cy + i * sx / 2 * ux[1] + j * sy / 2 * uy[1])
                      for i in (-1, 1) for j in (-1, 1)]
                if max(p1) <= min(p2) or max(p2) <= min(p1):
                    ok = False
                    break
            if ok:
                return False
        elif t == "rampe":
            a0, a1, b0, b1, zb, zh = c["b"]
            if not (a0 < x + h and a1 > x - h and b0 < y + h and b1 > y - h and zb < z1):
                continue
            # hauteur maxi du pan incliné sur la partie commune
            hh = c["haut"]
            if hh in ("+x", "-x"):
                u = (min(a1, x + h) - a0) if hh == "+x" else (a1 - max(a0, x - h))
                L = a1 - a0
            else:
                u = (min(b1, y + h) - b0) if hh == "+y" else (b1 - max(b0, y - h))
                L = b1 - b0
            if zb + (zh - zb) * u / L > z0:
                return False
        elif t == "cyl":
            (cx, cy), (c0, c1), r = c["c"], c["z"], c["r"]
            if c0 < z1 and c1 > z0:
                dx = max(abs(cx - x) - h, 0)
                dy = max(abs(cy - y) - h, 0)
                if dx * dx + dy * dy < r * r:
                    return False
        else:
            (cx, cy, cz), r = c["c"], c["r"]
            dx = max(abs(cx - x) - h, 0)
            dy = max(abs(cy - y) - h, 0)
            dz = max(z0 - cz, cz - z1, 0)
            if dx * dx + dy * dy + dz * dz < r * r:
                return False
    return True


def _poly(f, n=20):
    if f[0] == "rect":
        _, cx, cy, hx, hy, a, _i = f
        ca, sa = math.cos(a), math.sin(a)
        return [(cx + i * hx * ca - j * hy * sa, cy + i * hx * sa + j * hy * ca) for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    _, cx, cy, r, _a, _b, _i = f
    return [(cx + r * math.cos(2 * PI * k / n), cy + r * math.sin(2 * PI * k / n)) for k in range(n)]


def _dist_seg(p, a, b):
    ab = (b[0] - a[0], b[1] - a[1])
    l2 = ab[0] ** 2 + ab[1] ** 2 or 1e-12
    t = max(0, min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / l2))
    return math.hypot(p[0] - a[0] - t * ab[0], p[1] - a[1] - t * ab[1])


def _dist_poly(P, Q):
    # distance entre 2 polygones convexes (0 s'ils se chevauchent)
    def separes(A, B):
        for poly in (A, B):
            for i in range(len(poly)):
                a, b = poly[i], poly[(i + 1) % len(poly)]
                nx, ny = b[1] - a[1], a[0] - b[0]
                pa = [nx * p[0] + ny * p[1] for p in A]
                pb = [nx * p[0] + ny * p[1] for p in B]
                if max(pa) < min(pb) - 1e-9 or max(pb) < min(pa) - 1e-9:
                    return True
        return False
    if not separes(P, Q):
        return 0.0
    d = 1e9
    for p in P:
        for i in range(len(Q)):
            d = min(d, _dist_seg(p, Q[i], Q[(i + 1) % len(Q)]))
    for q in Q:
        for i in range(len(P)):
            d = min(d, _dist_seg(q, P[i], P[(i + 1) % len(P)]))
    return d


def _au_sol(c):
    # obstacle posé au sol (le sol lui-même exclu) : seuls ceux-là forment des passages où l'on marche
    t = c["t"]
    if t in ("box", "rampe"):
        return -1 < c["b"][4] <= 0.5
    if t == "obox":
        return c["c"][2] - c["s"][2] / 2 <= 0.5
    if t == "cyl":
        return c["z"][0] <= 0.5
    return c["c"][2] - c["r"] <= 0.5


def sol_sous(cols, x, y, zmax=30.0):
    # hauteur du dessus de la plus haute collision sous (x, y) dont le dessus est <= zmax (sol = 0)
    h = 0.0
    for c in cols:
        if c["t"] == "box":
            a0, a1, b0, b1, c0, c1 = c["b"]
            if a0 <= x <= a1 and b0 <= y <= b1 and c1 <= zmax:
                h = max(h, c1)
    return h


def _carte_hauteurs(cols, R=0.5):
    # hauteur du dessus des collisions sur une grille de R studs (tout est supposé plein jusqu'au sol)
    import numpy as np
    n = int(2 * D / R)
    xs = -D + (np.arange(n) + 0.5) * R
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    H = np.zeros((n, n))
    for c in cols:
        t = c["t"]
        if t == "box":
            a0, a1, b0, b1, z0, z1 = c["b"]
            if z1 <= 0.01:
                continue
            m = (X >= a0) & (X <= a1) & (Y >= b0) & (Y <= b1)
            H[m] = np.maximum(H[m], z1)
        elif t == "obox":
            (cx, cy, cz), (sx, sy, sz) = c["c"], c["s"]
            a = math.radians(c["yaw"])
            lx = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
            ly = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
            m = (np.abs(lx) <= sx / 2) & (np.abs(ly) <= sy / 2)
            H[m] = np.maximum(H[m], cz + sz / 2)
        elif t == "rampe":
            a0, a1, b0, b1, zb, zh = c["b"]
            m = (X >= a0) & (X <= a1) & (Y >= b0) & (Y <= b1)
            f = {"+x": (X - a0) / (a1 - a0), "-x": (a1 - X) / (a1 - a0), "+y": (Y - b0) / (b1 - b0), "-y": (b1 - Y) / (b1 - b0)}[c["haut"]]
            H[m] = np.maximum(H[m], (zb + (zh - zb) * f)[m])
        elif t == "cyl":
            (cx, cy), (z0, z1), r = c["c"], c["z"], c["r"]
            m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
            H[m] = np.maximum(H[m], z1)
        else:
            (cx, cy, cz), r = c["c"], c["r"]
            d2 = (X - cx) ** 2 + (Y - cy) ** 2
            m = d2 <= r * r
            H[m] = np.maximum(H[m], cz + np.sqrt(np.maximum(r * r - d2[m], 0)))
    return H, R, n


def _visibles(hmap, cib, px, py, pz, zt=4.0):
    # cibles (têtes à zt) vues depuis l'oeil (px, py, pz) : aucun point du segment sous le dessus des collisions
    import numpy as np
    H, R, n = hmap
    dd = np.hypot(cib[:, 0] - px, cib[:, 1] - py)
    s = np.linspace(0.02, 0.98, 600)
    vu = np.ones(len(cib), bool)
    for k0 in range(0, len(cib), 256):
        C = cib[k0:k0 + 256]
        qx = px + (C[:, 0:1] - px) * s
        qy = py + (C[:, 1:2] - py) * s
        qz = pz + (zt - pz) * s
        i = np.clip(((qx + D) / R).astype(int), 0, n - 1)
        j = np.clip(((qy + D) / R).astype(int), 0, n - 1)
        vu[k0:k0 + 256] = ~np.any(H[i, j] > qz, axis=1)
    return dd, vu


def verifier(pieces, cols, ecrire=None, debug_png=None):
    import numpy as np
    lignes = []
    L = lignes.append
    sp, ba = spawns_barils()
    L("VÉRIFICATIONS AUTOMATIQUES — SNOWGLOBE (map_snowglobe.py)")
    L("arène : %d x %d studs (demi = %d) ; %d pièces visuelles ; %d collisions (%s)" % (
        2 * D, 2 * D, D, len(pieces), len(cols),
        ", ".join("%s %d" % (k, sum(1 for c in cols if c["t"] == k)) for k in ("box", "obox", "rampe", "cyl", "boule"))))
    # 1. points d'apparition
    libres = 0
    for (x, y, z) in sp:
        ok = _boite_libre(cols, x, y, z + 3.2 - 2.75, z + 3.2 + 2.75, 2.0) and abs(x) < D - 2 and abs(y) < D - 2
        sol = sol_sous(cols, x, y, z + 0.5)
        ok_sol = abs(sol - z) < 1e-6
        libres += ok and ok_sol
        if not (ok and ok_sol):
            L("  SPAWN NON LIBRE : (%g, %g, %g) sol trouvé %g" % (x, y, z, sol))
    L("points d'apparition libres (boîte 4 x 5,5 x 4 centrée sur sol + 3,2) : %d/%d" % (libres, len(sp)))
    dmin, paire = 1e9, None
    for i in range(len(sp)):
        for j in range(i + 1, len(sp)):
            d = math.dist(sp[i], sp[j])
            if d < dmin:
                dmin, paire = d, (sp[i], sp[j])
    L("distance mini entre 2 points d'apparition : %.1f studs %s (exigé >= 25)" % (dmin, paire))
    # 2. barils
    bl = 0
    for (x, y) in ba:
        ok = _boite_libre(cols, x, y, 0.05, 5.0, 2.0)
        prs = min(math.dist((x, y), (s[0], s[1])) for s in sp)
        mur = D - max(abs(x), abs(y))
        bl += ok and prs >= 8 and mur >= 6
        L("  baril (%g, %g) : %s, spawn le plus proche %.1f, mur %.1f" % (x, y, "libre" if ok else "BLOQUÉ", prs, mur))
    L("barils libres (4 x 5 x 4, loin des spawns et de l'enceinte) : %d/%d" % (bl, len(ba)))
    # 3. lignes de vue (rayons horizontaux à hauteur d'yeux, tous les 5°, depuis une grille de points libres)
    dirs = np.array([(math.cos(a), math.sin(a)) for a in np.radians(np.arange(0, 360, 5))])
    def analyse(z_sol, z_oeil, points):
        if not len(points):
            return None
        P = np.repeat(np.array(points, float), len(dirs), 0)
        Dd = np.tile(dirs, (len(points), 1))
        t = _lancer(_formes_2d(cols, z_oeil), P, Dd)
        return P, Dd, t
    pts_sol = []
    for x in range(-D + 3, D - 2, 3):
        for y in range(-D + 3, D - 2, 3):
            if _boite_libre(cols, x, y, 0.5, 5.5, 1.0) and sol_sous(cols, x, y, 1.0) == 0:
                pts_sol.append((x, y))
    pts_haut = []
    for x in range(-D + 3, D - 2, 2):
        for y in range(-D + 3, D - 2, 2):
            s = sol_sous(cols, x, y, 8.5)
            if 7.5 < s < 8.5 and _boite_libre(cols, x, y, s + 0.5, s + 5.5, 1.0):
                pts_haut.append((x, y))
    res = analyse(0, 4.5, pts_sol)
    P, Dd, t = res
    i = int(np.argmax(t))
    L("lignes de vue au sol (oeil à 4,5 ; %d points x 72 directions) : plus longue %.1f studs depuis (%.0f, %.0f) vers %.0f°" % (
        len(pts_sol), t[i], P[i, 0], P[i, 1], math.degrees(math.atan2(Dd[i, 1], Dd[i, 0])) % 360))
    for seuil in (100, 120, 140):
        L("  rayons > %d studs : %d (%.2f %%)" % (seuil, int((t > seuil).sum()), 100.0 * (t > seuil).mean()))
    pires = []
    ordre = np.argsort(-t)
    for k in ordre[:4000]:
        q = (round(P[k, 0] / 12), round(P[k, 1] / 12), round(math.degrees(math.atan2(Dd[k, 1], Dd[k, 0])) / 20))
        if all(q != p[0] for p in pires):
            pires.append((q, P[k].copy(), Dd[k].copy(), t[k]))
        if len(pires) >= 8:
            break
    for q, p, d, tt in pires:
        L("    %.1f studs depuis (%.0f, %.0f) vers %.0f°" % (tt, p[0], p[1], math.degrees(math.atan2(d[1], d[0])) % 360))
    res_h = analyse(8, 12.5, pts_haut)
    if res_h:
        Ph, Dh, th = res_h
        j = int(np.argmax(th))
        L("lignes de vue depuis les terrasses (oeil à 12,5 ; %d points) : plus longue %.1f depuis (%.0f, %.0f) vers %.0f° ; rayons > 120 : %.1f %%" % (
            len(pts_haut), th[j], Ph[j, 0], Ph[j, 1], math.degrees(math.atan2(Dh[j, 1], Dh[j, 0])) % 360, 100.0 * (th > 120).mean()))
    # vues en 3D depuis les perchoirs (toits atteignables en sautant, terrasses) vers des têtes au sol : carte des
    # hauteurs des collisions (cases de 0,5) + segments échantillonnés tous les 0,5 stud
    hmap = _carte_hauteurs(cols)
    cib = np.array([(x, y) for (x, y) in pts_sol], float)
    perchoirs = [
        ("au sol (les 8 spawns dessinés, oeil 4,5)", [(x, y, z + 4.5) for (x, y, z) in SPAWNS]),
        ("terrasses de luge (oeil 12,5)", [(96, yy, 12.5) for yy in (-24, -8, 8, 24)]),
        ("faîtages du marché (oeil 18,3)", [(xx, 40, 18.3) for xx in (-38, -26, -14, -2, 10)] + [(40, yy, 18.3) for yy in (-10, 2, 14, 26, 38)]),
        ("toits des chalets (oeil 17,5)", [(58, 48, 17.5), (66, 64, 17.5), (75, 6, 17.5)]),
        ("faîtage de la maison en pain d'épices (oeil 24,3)", [(-56, 50, 24.3), (-56, 58, 24.3)]),
        ("sommets des piles de cadeaux (oeil 18 à 19)", [(70, -26, 19.1), (-46, 93, 17.9)]),
    ]
    L("vues 3D vers des têtes au sol (%d cibles) depuis les perchoirs : part des cibles vues / vues à plus de 120 studs / plus loin vu" % len(cib))
    for nom_p, pts in perchoirs:
        tot = vus = loin = 0
        dmax = 0.0
        for (px, py, pz) in pts:
            dd, vu = _visibles(hmap, cib, px, py, pz)
            tot += len(dd)
            vus += int(vu.sum())
            loin += int((vu & (dd > 120)).sum())
            if vu.any():
                dmax = max(dmax, float(dd[vu].max()))
        L("  %-50s %5.1f %% / %4.1f %% / %.0f" % (nom_p, 100.0 * vus / tot, 100.0 * loin / tot, dmax))
    # exposition des spawns
    for (x, y, z) in sp[:len(sp) // 2]:
        Pp = np.repeat(np.array([(x, y)], float), len(dirs), 0)
        tt = _lancer(_formes_2d(cols, z + 4.5), Pp, dirs)
        L("  spawn (%g, %g, %g) : vue dégagée maxi %.0f, directions > 60 studs : %d/72" % (x, y, z, tt.max(), int((tt > 60).sum())))
    # 4. passages étroits (coupes à 0,5 / 2 / 3,5 de haut au sol) : écart entre 2 collisions entre 0,1 et 4 studs
    etroits = []
    vus = set()
    for zc in (0.5, 2.0, 3.5):
        F = [f for f in _formes_2d(cols, zc) if _au_sol(cols[f[-1]]) and (zc < 1 or cols[f[-1]]["t"] != "rampe")]
        polys = [_poly(f) for f in F]
        bb = [(min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)) for q in polys]
        for a in range(len(F)):
            for b in range(a + 1, len(F)):
                if bb[a][0] > bb[b][1] + 4 or bb[b][0] > bb[a][1] + 4 or bb[a][2] > bb[b][3] + 4 or bb[b][2] > bb[a][3] + 4:
                    continue
                d = _dist_poly(polys[a], polys[b])
                if 0.1 < d < 4.0:
                    cle = (F[a][-1], F[b][-1])
                    if cle in vus:
                        continue
                    vus.add(cle)
                    ca, cb = cols[F[a][-1]], cols[F[b][-1]]
                    etroits.append((d, zc, ca, cb))
    L("passages plus étroits que 4 studs (entre 2 collisions, au sol) : %d" % len(etroits))
    for d, zc, ca, cb in etroits[:30]:
        def nom(c):
            if c["t"] in ("box", "rampe"):
                b = c["b"]
                return "%s %s x[%g,%g] y[%g,%g] z[%g,%g]" % (c["t"], c["fam"], b[0], b[1], b[2], b[3], b[4], b[5])
            return "%s %s %s" % (c["t"], c["fam"], tuple(round(v, 1) for v in c["c"]))
        L("    %.2f studs (z=%.1f) : %s  <->  %s" % (d, zc, nom(ca), nom(cb)))
    if ecrire:
        with open(ecrire, "w", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n")
    print("\n".join(lignes))
    if debug_png:
        plan_debug(cols, sp, ba, pires, debug_png)
    return lignes


def plan_debug(cols, sp, ba, pires, chemin):
    # vue de dessus rapide (2 px / stud) : collisions coloriées par hauteur, spawns verts, barils rouges, pires vues
    import numpy as np, zlib, struct
    S = 2.0
    W = int((2 * D + 40) * S)
    img = np.ones((W, W, 3)) * 0.93
    yy, xx = np.mgrid[0:W, 0:W]
    X = xx / S - (D + 20)
    Y = (D + 20) - yy / S
    hmax = np.zeros((W, W))
    for c in cols:
        if c["t"] in ("box", "rampe"):
            a0, a1, b0, b1, c0, c1 = c["b"]
            if c1 <= 0.01:
                continue
            m = (X >= a0) & (X <= a1) & (Y >= b0) & (Y <= b1)
        elif c["t"] == "obox":
            (cx, cy, cz), (sx, sy, sz) = c["c"], c["s"]
            a = math.radians(c["yaw"])
            lx = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
            ly = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
            m = (np.abs(lx) <= sx / 2) & (np.abs(ly) <= sy / 2)
            c1 = cz + sz / 2
        elif c["t"] == "cyl":
            (cx, cy), (c0, c1), r = c["c"], c["z"], c["r"]
            m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
        else:
            (cx, cy, cz), r = c["c"], c["r"]
            m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
            c1 = cz + r
        hmax = np.where(m, np.maximum(hmax, c1), hmax)
    col = np.clip(hmax / 16.0, 0, 1)[..., None]
    occ = (hmax > 0)[..., None]
    teinte = np.where(hmax[..., None] <= 4.6, np.array([0.55, 0.75, 1.0]), np.array([0.15, 0.25, 0.6]))
    img = np.where(occ, teinte * (1 - 0.35 * col), img)
    def point(x, y, r, c):
        m = (X - x) ** 2 + (Y - y) ** 2 <= r * r
        img[m] = c
    for (x, y, z) in sp:
        point(x, y, 2.2, (0.1, 0.8, 0.2))
    for (x, y) in ba:
        point(x, y, 1.8, (0.9, 0.1, 0.1))
    for q, p, d, tt in pires:
        for s in np.arange(0, tt, 0.5):
            point(p[0] + d[0] * s, p[1] + d[1] * s, 0.5, (1.0, 0.4, 0.0))
    a = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    brut = b"".join(b"\x00" + a[r].tobytes() for r in range(W))
    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(chemin, "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
                             + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


# ---------------------------------------------------------------------------------------------------------
# LUMIÈRE PROPOSÉE (format de la table CARTES d'ArenaServer) : plein jour lumineux, neige sans éblouir
# ---------------------------------------------------------------------------------------------------------
LUMIERE = {
    "surMesure": True, "heure": 13.2, "latitude": 35, "eclat": 1.5,
    "ambiance": [168, 176, 200], "dehors": [182, 192, 216],
    "shiftHaut": [255, 250, 240], "shiftBas": [130, 160, 225],
    "envDiff": 0.12, "envSpec": 0, "ombres": True, "ombre": 0.4,
    "densite": 0.10, "offset": 0.20, "atm": [220, 236, 255], "decay": [160, 200, 240], "brume": 0.15, "glare": 0,
    "saturation": 0.06, "contraste": 0.04, "luminosite": -0.02, "teinte": [250, 252, 255], "expo": -0.05,
    "nuages": 0.45, "nuagesCouleur": [250, 252, 255], "bloom": [0.03, 12, 2.4], "rayons": 0,
    # ciel : celui de GRIDLOCK (bleu clair) en attendant un ciel d'hiver ; flocons de neige : voir COMPTE_RENDU.md
    "ciel": {"cote": "rbxassetid://85911128924353", "haut": "rbxassetid://83578194614529", "bas": "rbxassetid://79287996394018"},
}

# regroupement des zones en MeshParts (une MeshPart = une famille x un groupe de zones)
ZONE_GROUPE = {"NE": "Est", "SO": "Ouest", "EncN": "EncNE", "EncE": "EncNE", "CoinNE": "EncNE", "CoinNO": "EncNE",
               "EncS": "EncSO", "EncO": "EncSO", "CoinSO": "EncSO", "CoinSE": "EncSO"}


def nom_groupe(p):
    return "%s_%s" % (p.fam.capitalize(), ZONE_GROUPE.get(p.zone, p.zone))


def _sous_sol(c):
    # une coupe (trou, creux) qui part de z = 0 descend sous le pied enterré : son fond ne doit pas doubler le sol
    if c[0] == "box" and abs(c[5]) < 1e-9:
        return c[:5] + (-ENTERRE - 0.5, c[6])
    if c[0] == "ngon" and abs(c[3]) < 1e-9:
        return c[:3] + (-ENTERRE - 0.5,) + c[4:]
    return c


def geo_piece(p):
    # Geo final d'une pièce (avant coupes) + liste des coupes
    if p.kind == "box":
        x0, x1, y0, y1, z0, z1 = p.data["b"]
        if p.data["enterre"]:
            z0 = z0 - ENTERRE
        g = g_boite(x0, x1, y0, y1, z0, z1, uv=p.data["uv"])
        if p.data["uv"] is None:
            g.uv = [None] * len(g.f)
        return g, [_sous_sol(c) for c in list(p.data["trous"]) + list(p.data["creux"])]
    return p.data["g"], [_sous_sol(c) for c in p.data["creux"]]


def g_coupe(c):
    if c[0] == "box":
        return g_boite(*c[1:7])
    _, x, y, z0, z1, r, n, rot = c
    return g_tronc(x, y, z0, z1, r, r, n, rot=rot)


# ---------------------------------------------------------------------------------------------------------
# CONSTRUCTION DANS BLENDER (en arrière-plan : blender -b --factory-startup -P map_snowglobe.py -- <dossier>)
# ---------------------------------------------------------------------------------------------------------
def _lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def scene_et_collection():
    if bpy.app.background:
        sc = bpy.context.scene
        sc.name = SCENE
    else:
        sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
        if bpy.context.window:
            bpy.context.window.scene = sc
    col = bpy.data.collections.get(COLL)
    if col is None:
        col = bpy.data.collections.new(COLL)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if bpy.app.background:
        for o in list(sc.collection.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return sc, col


def materiau(fam):
    nom = "Snowglobe_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img = nt.nodes.new("ShaderNodeTexImage")
    chemin = os.path.join(TEX, "Snowglobe_%s.png" % fam)
    if os.path.exists(chemin):
        img.image = bpy.data.images.load(chemin, check_existing=True)
        img.image.reload()
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    c = FAMILLES[fam][1]
    mix.inputs[7].default_value = (_lin(c[0]), _lin(c[1]), _lin(c[2]), 1)
    nt.links.new(img.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8 if fam != "glace" else 0.35
    if FAMILLES[fam][2]:
        imn = nt.nodes.new("ShaderNodeTexImage")
        imn.image = bpy.data.images.load(os.path.join(TEX, FAMILLES[fam][2]), check_existing=True)
        imn.image.reload()
        imn.image.colorspace_settings.is_data = True
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(imn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


FAMILLE_DE = {}


def mesh_geo(nom, g, idx, monde_defaut, teinte=None, souder=False):
    # Geo -> mesh Blender (UV, attributs « monde » = UV à calculer selon la famille, « piece » = numéro de pièce)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(g.v, [], g.f)
    uvl = me.uv_layers.new(name="UVMap")
    plat, monde = [], []
    for k, f in enumerate(g.f):
        u = g.uv[k]
        if u is None and monde_defaut == 1 and FAMILLE_DE.get(nom) == "deco":
            u = [uv_teinte("blanc")] * len(f)
        if u is None:
            if teinte is not None:
                plat += list(teinte) * len(f)
                monde.append(0)
            else:
                plat += [0.0, 0.0] * len(f)
                monde.append(monde_defaut)
        else:
            for c in u:
                plat += [c[0], c[1]]
            monde.append(0)
    if len(me.polygons) == len(g.f):
        uvl.data.foreach_set("uv", plat)
        me.attributes.new("monde", "INT", "FACE").data.foreach_set("value", monde)
        me.polygons.foreach_set("use_smooth", [bool(s) for s in g.lisse])
    else:
        raise RuntimeError("pièce %s : %d faces données, %d créées" % (nom, len(g.f), len(me.polygons)))
    me.attributes.new("piece", "INT", "FACE").data.foreach_set("value", [idx] * len(me.polygons))
    if souder:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bm.to_mesh(me)
        bm.free()
    return me


def solveur_exact():
    items = [i.identifier for i in bpy.types.BooleanModifier.bl_rna.properties["solver"].enum_items]
    return "EXACT" if "EXACT" in items else items[0]


def construire():
    t0 = __import__("time").time()
    pieces, cols = plan_complet()
    sc, col = scene_et_collection()
    mats = {f: materiau(f) for f in FAMILLES}
    solv = solveur_exact()
    objs, temps = [], []
    for p in pieces:
        g, coupes = geo_piece(p)
        FAMILLE_DE["p%d" % p.idx] = p.fam
        me = mesh_geo("p%d" % p.idx, g, p.idx, 1, souder=bool(coupes))
        ob = bpy.data.objects.new("p%d" % p.idx, me)
        col.objects.link(ob)
        for c in coupes:
            gc = g_coupe(c)
            if p.fam == "deco":
                tc = p.data.get("tc") if p.kind == "geo" else None
                gc.uv = [None] * len(gc.f)
                mc = mesh_geo("coupe", gc, p.idx, 0, teinte=(tc or uv_teinte("blanc")))
            else:
                gc.uv = [None] * len(gc.f)
                mc = mesh_geo("coupe", gc, p.idx, 1)
            oc = bpy.data.objects.new("coupe", mc)
            col.objects.link(oc)
            oc.hide_render = True
            oc.hide_viewport = True
            temps.append(oc)
            mod = ob.modifiers.new("trou", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = solv
            mod.object = oc
        objs.append((p, ob))
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    groupes = {}
    for p, ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        groupes.setdefault(nom_groupe(p), []).append((p.fam, me))
    for o in [ob for _, ob in objs] + temps:
        m = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if m and m.users == 0:
            bpy.data.meshes.remove(m)
    stats = []
    for cle, lst in sorted(groupes.items()):
        fam = lst[0][0]
        bm = bmesh.new()
        for _f, me in lst:
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        uv = bm.loops.layers.uv.verify()
        lm = bm.faces.layers.int.get("monde")
        T = FAMILLES[fam][0]
        if lm is not None and T:
            for f in bm.faces:
                if f[lm] != 1:
                    continue
                n = f.normal
                ax = max(range(3), key=lambda i: abs(n[i]))
                for l in f.loops:
                    co = l.vert.co
                    if ax == 2:
                        a, b = co.x, co.y
                    elif ax == 0:
                        a, b = co.y, co.z
                    else:
                        a, b = co.x, co.z
                    l[uv].uv = (a / T, b / T)
        me = bpy.data.meshes.new(cle)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mats[fam])
        ob = bpy.data.objects.new(cle, me)
        col.objects.link(ob)
        stats.append((cle, len(me.polygons)))
    for nom, pos in (("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)), ("Marqueur_Z", (0, 0, 50))):
        g = g_boite(pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
        me = bpy.data.meshes.new(nom)
        me.from_pydata(g.v, [], g.f)
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        ob.hide_render = True
    print("construit en %.0f s : %d MeshParts, %d triangles" % (__import__("time").time() - t0, len(stats), sum(n for _, n in stats)))
    return sc, col, pieces, cols, stats


def verifier_coplanaires(col):
    # faces superposées dans un même plan et tournées du même côté, venant de 2 pièces différentes (scintillement)
    import numpy as np
    tris, ids, noms = [], [], []
    for ob in col.objects:
        if ob.name.startswith("Marqueur"):
            continue
        me = ob.data
        lp = me.attributes.get("piece")
        if lp is None:
            continue
        V = np.array([v.co[:] for v in me.vertices])
        pid = [0] * len(me.polygons)
        lp.data.foreach_get("value", pid)
        for k, poly in enumerate(me.polygons):
            vs = poly.vertices
            tris.append(V[[vs[0], vs[1], vs[2]]])
            ids.append(pid[k])
            noms.append(ob.name)
    tris = np.array(tris)
    ids = np.array(ids)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    nrm = np.cross(e1, e2)
    aire = np.linalg.norm(nrm, axis=1) / 2
    ok = aire > 1e-4
    nrm[ok] /= (2 * aire[ok])[:, None]
    d = np.einsum("ij,ij->i", nrm, tris[:, 0])
    seaux = {}
    for i in np.where(ok)[0]:
        k = (round(nrm[i, 0] * 200), round(nrm[i, 1] * 200), round(nrm[i, 2] * 200), round(d[i] * 50))
        seaux.setdefault(k, []).append(i)

    def plan2d(i):
        n = nrm[i]
        a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(n, a)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        return u, v

    def au_dessus(T):
        # triangle 3D coupé par le plan z = 0 (le sol, opaque, cache tout ce qui est dessous)
        out = []
        for k in range(3):
            cur, prv = T[k], T[k - 1]
            cin, pin = cur[2] >= -1e-3, prv[2] >= -1e-3
            if cin != pin:
                t = (0.0 - prv[2]) / (cur[2] - prv[2])
                out.append(prv + t * (cur - prv))
            if cin:
                out.append(cur)
        return out

    def clip(P, Q):
        # Sutherland-Hodgman : P découpé par le polygone convexe Q (sens trigo)
        out = P
        for j in range(len(Q)):
            a, b = Q[j], Q[(j + 1) % len(Q)]
            inp, out = out, []
            if not inp:
                break
            for k in range(len(inp)):
                cur, prv = inp[k], inp[k - 1]
                cin = (b[0] - a[0]) * (cur[1] - a[1]) - (b[1] - a[1]) * (cur[0] - a[0]) >= -1e-9
                pin = (b[0] - a[0]) * (prv[1] - a[1]) - (b[1] - a[1]) * (prv[0] - a[0]) >= -1e-9
                if cin:
                    if not pin:
                        out.append(_inter(prv, cur, a, b))
                    out.append(cur)
                elif pin:
                    out.append(_inter(prv, cur, a, b))
        return out

    def _inter(p, q, a, b):
        x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
        x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-12:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    def aire_poly(P):
        return abs(sum(P[i][0] * P[i - 1][1] - P[i - 1][0] * P[i][1] for i in range(len(P)))) / 2

    def centre_poly(P):
        return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))

    soucis = {}
    cles = list(seaux.keys())
    for k in cles:
        voisins = []
        for dd in (-1, 0, 1):
            voisins += seaux.get((k[0], k[1], k[2], k[3] + dd), [])
        base = seaux[k]
        if len(set(ids[base]) | set(ids[voisins])) < 2:
            continue
        u, v = plan2d(base[0])
        P2 = {}
        for i in set(base) | set(voisins):
            T = au_dessus(tris[i])
            if len(T) < 3:
                continue
            P = [(float(np.dot(p, u)), float(np.dot(p, v))) for p in T]
            if sum(P[m][0] * P[m - 1][1] - P[m - 1][0] * P[m][1] for m in range(len(P))) > 0:
                P = P[::-1]                       # sens trigo pour clip
            P2[i] = P
        bb = {i: (min(p[0] for p in P2[i]), max(p[0] for p in P2[i]), min(p[1] for p in P2[i]), max(p[1] for p in P2[i])) for i in P2}
        for i in base:
            if i not in P2:
                continue
            for j in voisins:
                if j <= i or ids[i] == ids[j] or j not in P2:
                    continue
                A, B = bb[i], bb[j]
                if A[0] >= B[1] - 1e-3 or B[0] >= A[1] - 1e-3 or A[2] >= B[3] - 1e-3 or B[2] >= A[3] - 1e-3:
                    continue
                I = clip(P2[i], P2[j])
                if len(I) >= 3 and aire_poly(I) > 2e-3:
                    cle = (min(ids[i], ids[j]), max(ids[i], ids[j]))
                    ar = aire_poly(I)
                    if cle not in soucis:
                        cu, cv = centre_poly(I)
                        pt = u * cu + v * cv + nrm[i] * d[i]
                        soucis[cle] = [0.0, tuple(round(float(c), 1) for c in pt), tuple(round(float(c), 2) for c in nrm[i])]
                    soucis[cle][0] += ar
    return soucis


def exporter(dossier, col, cols):
    os.makedirs(dossier, exist_ok=True)
    sp, ba = spawns_barils()
    donnees = {
        "collisions": collisions_json(cols),
        "spawns": [vers_roblox(x, y, z + 3.2) for (x, y, z) in sp],
        "barils": [vers_roblox(x, y, 0) for (x, y) in ba],
        "demi": D,
        "lumiere": LUMIERE,
    }
    with open(os.path.join(dossier, "snowglobe_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees, f, separators=(",", ":"), ensure_ascii=False)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in col.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Snowglobe.fbx"), use_selection=True,
                             object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)


if __name__ == "__main__" and bpy is None:
    pieces, cols = plan_complet()
    dbg = None
    if "--debug" in sys.argv:
        dbg = sys.argv[sys.argv.index("--debug") + 1]
    verifier(pieces, cols, ecrire=(os.path.join(DOSSIER, "verifs.txt") if "--verifs" in sys.argv else None), debug_png=dbg)

if __name__ == "__main__" and bpy is not None:
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    dossier = args[0] if args and not args[0].startswith("--") else DOSSIER
    sc, col, pieces, cols, stats = construire()
    lignes = verifier(pieces, cols, ecrire=None)
    copl = verifier_coplanaires(col)
    lignes.append("chevauchements visuels (faces superposées du même côté, 2 pièces différentes, partie au-dessus du sol, aire > 0,002) : %d" % len(copl))
    for (a, b), (ar, pt, nn) in sorted(copl.items(), key=lambda kv: -kv[1][0])[:40]:
        lignes.append("    pièces %d (%s %s) et %d (%s %s) : %.3f studs² vers %s normale %s" % (a, pieces[a].fam, pieces[a].zone, b, pieces[b].fam, pieces[b].zone, ar, pt, nn))
    tot = sum(n for _, n in stats)
    lignes.append("MeshParts : %d (max 60) ; triangles : %d (max 150 000) ; plus grosse pièce : %s %d (max 15 000)" % (
        len(stats), tot, max(stats, key=lambda s: s[1])[0], max(n for _, n in stats)))
    for cle, n in stats:
        lignes.append("    %-16s %6d triangles" % (cle, n))
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "verifs.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    print("\n".join(lignes[-(len(stats) + 3 + min(40, len(copl))):]))
    if "--export" in args:
        exporter(dossier, col, cols)
    if "--rendus" in args:
        import importlib.util
        spec = importlib.util.spec_from_file_location("rendus_snowglobe", os.path.join(DOSSIER, "rendus_snowglobe.py"))
        R = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R)
        R.rendre(sc, col, pieces, cols, os.path.join(dossier, "rendus"), [a for a in args if a.startswith("--vue=")], spawns_barils(), D)
