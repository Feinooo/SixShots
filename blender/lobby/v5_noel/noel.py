# -*- coding: utf-8 -*-
# NOËL du LOBBY v5 de « SixShot Revolvers » (agent NOËL, mission LOBBY v5, 2026-12-13).
# Contrat : docs/lobby_v5/CONTRAT_NOEL.md ; DA : docs/lobby_v5/DA.md (« salon d'hiver ») ; format : INTERFACES.md §5 ;
# emplacements : docs/lobby_v5/lobby3d/PLAN.md (§2 emprises, §3 murs, §4 fermeture).
#
# Ce que ce script construit (tout porte le secteur « Noel » : facile à retirer après les fêtes) :
#   - le GRAND SAPIN MODERNE dans le coin des caisses (cap 302) : 11 étages plissés « origami » vert sapin (facettes
#     nettes, pointes givrées par la texture), un coeur vert, une pointe, un mât champagne, l'ÉTOILE à 14 branches
#     (Neon or chaud, Anim_Etoile_Sapin, qui tourne lentement), ~300 petites lumières blanc chaud (3 groupes qui
#     scintillent en décalé, aussi au fond, entre les étages), des boules velours rouge / or / verre, un socle rond
#     graphite à liseré champagne qui « flotte » sur un filet de lumière, un tapis de neige ;
#   - des CADEAUX élégants (velours rouge, ivoire, graphite, vert sapin ; rubans champagne, noeuds) sous le sapin et
#     autour du socle de la CHRISTMAS CRATE, avec de la neige ;
#   - des GUIRLANDES de lumières blanc chaud en festons sous la gorge lumineuse des murs ; des RIDEAUX lumineux de
#     part et d'autre du portail PLAY et dans le coin derrière le sapin ; 5 COURONNES modernes (cerceau de laiton
#     champagne + branchage asymétrique + lumières + noeud velours + un peu de neige).
#
# REPÈRE : celui du lobby. x = est, y = nord, z = haut, origine = centre du dessus du sol de la place, 1 unité = 1 stud.
# Roblox = (x, z, -y). Le FBX est exporté avec cette origine (les objets sont déjà à leur place).
#
# En direct (Blender du user, scène LV5_Noel, préfixe LV5_Noel_) :
#   G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
#   G["construire"]("LV5_Noel", etapes=["sapin"], prefixe="LV5_Noel_")     (une étape par appel, voir ORDRE)
# En arrière-plan (export FBX + JSON + texture) :
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P noel.py -- export
import json, math, os, random, sys

try:
    import bpy, bmesh, mathutils
except ImportError:            # contrôles hors Blender
    bpy = bmesh = mathutils = None

SCENE = "LV5_Noel"
PREFIXE = "LV5_Noel_"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_noel"
FBX_NOM = "LV5_Noel.fbx"
JSON_NOM = "noel_donnees.json"
TEX_SAPIN = "Noel_Sapin_couleur.png"
TAU = 2 * math.pi

# =====================================================================================================================
# PLAN (repère du lobby) : docs/lobby_v5/lobby3d/PLAN.md v1
# =====================================================================================================================
def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))

# enceinte : (cap, apothème = face intérieure du mur, nom) — plan v4 gardé (PLAN §0), haut des murs z = 20
PANS = [(0.0, 44.0, "Jouer"), (40.0, 48.0, "Classe"), (72.0, 48.0, "Passe"), (104.0, 48.0, "Boutique"),
        (130.0, 48.0, "Podium"), (152.0, 48.0, "T_Classe"), (166.0, 48.0, "T_Kills"), (180.0, 48.0, "T_Serie"),
        (194.0, 48.0, "T_Victoires"), (208.0, 48.0, "T_SuiteVictoires"), (230.0, 48.0, "Fontaine"),
        (256.0, 48.0, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]
H_MUR = 20.0

# SAPIN (PLAN §2) : centre (-37.74, 23.58) = cap 302 à R 44,5 ; rayon <= 4,5 sous z = 3, <= 6,0 au-dessus ; z <= 22
CAP_SAPIN = 302.0
SAPIN = (44.5 * compas(CAP_SAPIN)[0], 44.5 * compas(CAP_SAPIN)[1])
R_PIED, R_HAUT, Z_PIED, Z_MAX = 4.5, 6.0, 3.0, 22.0
# socle de la CHRISTMAS CRATE (agent LOBBY 3D, PLAN §2) : centre, rayon du socle ; mon habillage : anneau 3,8 .. 6,0,
# z <= 1,5, face avant (vers Rond_Caisses = vers la place) dégagée
SOCLE_NOEL = (-29.68, 18.55)
R_SOCLE, R_HABILLAGE = 3.8, 6.0
CAP_FACE = (CAP_SAPIN + 180.0) % 360.0   # du coin vers la place

# GUIRLANDES (PLAN v2 §3) : festons sous la gorge lumineuse, de z 18,7 à z >= 16,6, à w <= 0,8 devant le mur ; pas
# devant les enseignes / écrans / tableaux (en attendant les rectangles de la phase 2 : u_milieu +- 8 sur Classe, Passe,
# Boutique, Inventaire, Caisses_O ; Caisses_N u -2 .. 11 ; les 5 pans T_* ; Jouer u -16 .. 21), pas sur les pilastres
# d'angle (1 stud de part et d'autre du coin), pas au-dessus des pièces maîtresses FONTAINE / PODIUM (elles montent à 19)
Z_CROCHET = 18.55                        # crochets des festons
FLECHE = 0.8                             # creux d'un feston (ampoule la plus basse : ~17,55)
PAS_FESTON = 6.6                         # longueur visée d'un feston
PAS_AMPOULE = 1.15                       # une ampoule tous les ~1,15 stud
GUIRLANDE_W = 0.45                       # devant la face du mur
MARGE_COIN = 1.15                        # pilastres d'angle : 1 stud de part et d'autre du coin
TROUS_MILIEU = ["Classe", "Passe", "Boutique", "Inventaire", "Caisses_O"]
TROUS_FIXES = {"Jouer": [(-16.0, 99.0)], "Caisses_N": [(-2.0, 11.0)],
               "T_Classe": [(-99.0, 99.0)], "T_Kills": [(-99.0, 99.0)], "T_Serie": [(-99.0, 99.0)],
               "T_Victoires": [(-99.0, 99.0)], "T_SuiteVictoires": [(-99.0, 99.0)],
               "Fontaine": [(-8.6, 10.3)], "Podium": [(-10.3, 8.6)]}

# RIDEAUX lumineux : (pan, u0, u1, z du haut, longueur aux bords, longueur au milieu) ; bas en arc ; brins tous les
# PAS_BRIN. Pan Jouer : côté gauche du portail seulement (u -26 .. -12, z 0,6 -> 16,6) ; coin derrière le sapin.
RIDEAUX = [("Jouer", -25.0, -13.4, 16.3, 9.2, 5.6),
           ("Caisses_O", 7.6, 9.4, 18.35, 7.4, 7.8), ("Caisses_N", -9.4, -7.2, 18.35, 7.4, 7.8)]
PAS_BRIN = 0.9
PAS_GOUTTE = 0.8

# COURONNES : (pan, u, z du centre, rayon) — murs libres du PLAN v2 §3 (hors pilastres, hors enseignes / écrans)
COURONNES = [("Jouer", -19.2, 12.4, 1.7),
             ("Classe", -8.3, 15.0, 1.4), ("Classe", 10.8, 15.0, 1.4),          # de part et d'autre de RANKED
             ("Passe", -10.9, 15.0, 1.4), ("Passe", 10.9, 15.0, 1.4),          # de part et d'autre du passe
             ("Inventaire", -7.3, 15.0, 1.4), ("Inventaire", 14.6, 15.0, 1.4)]  # de part et d'autre de la vitrine

# =====================================================================================================================
# FAMILLES (DA.md) : couleur Roblox (RGB), rendu Roblox conseillé
# =====================================================================================================================
FAMILLES = {
    "noel_vert":  {"rgb": (22, 86, 56),    "materiau": "SmoothPlastic", "texture": TEX_SAPIN,
                   "note": "SurfaceAppearance ColorMap = texture (dégradé coeur sombre -> pointe givrée)"},
    "noel_rouge": {"rgb": (165, 22, 38),   "materiau": "SmoothPlastic", "note": "velours rouge profond (PLAN §7)"},
    "or":         {"rgb": (255, 200, 90),  "materiau": "Metal"},
    "champagne":  {"rgb": (205, 175, 125), "materiau": "Metal", "note": "laiton champagne brossé (signature DA)"},
    "verre":      {"rgb": (205, 228, 245), "materiau": "Glass", "transparence": 0.6},
    "ivoire":     {"rgb": (236, 232, 224), "materiau": "SmoothPlastic"},
    "graphite":   {"rgb": (40, 44, 54),    "materiau": "SmoothPlastic"},
    "neige":      {"rgb": (242, 246, 252), "materiau": "Snow", "note": "NOUVELLE famille : neige"},
    "led_chaud":  {"rgb": (255, 214, 170), "materiau": "Neon"},
    "led_or":     {"rgb": (255, 196, 110), "materiau": "Neon", "note": "NOUVELLE famille : l'étoile du sapin"},
}

def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lin3(rgb):
    return (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1.0)

# =====================================================================================================================
# ACCUMULATEURS : un objet = un MeshPart Roblox (une famille)
# =====================================================================================================================
class Accu:
    def __init__(s, nom, fam, angle=40.0):
        s.nom, s.fam, s.angle = nom, fam, angle
        s.V, s.F, s.UV, s.L, s.D = [], [], [], [], []

    def v(s, p):
        s.V.append((float(p[0]), float(p[1]), float(p[2])))
        return len(s.V) - 1

    def f(s, ids, uv=None, lisse=True, vers=None):
        """vers : direction voulue de la normale (faces simples, ouvertes : rubans tournés vers la place)"""
        s.F.append(tuple(ids))
        s.UV.append(uv)
        s.L.append(lisse)
        s.D.append(vers)

    def tris(s):
        return sum(len(f) - 2 for f in s.F)

OBJ = {}

def acc(nom, fam, angle=40.0):
    if nom not in OBJ:
        OBJ[nom] = Accu(nom, fam, angle)
    return OBJ[nom]

def reset():
    OBJ.clear()
    MARQUEURS.clear()
    COLLISIONS.clear()

MARQUEURS = []         # {nom, pos (Blender), regard (Blender), taille, attributs}
COLLISIONS = []        # repère ROBLOX (INTERFACES §5)

def vers_roblox(p):
    return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]

def marqueur(nom, pos, regard=(0.0, -1.0, 0.0), taille=(0.4, 0.4, 0.4), **attributs):
    MARQUEURS.append({"nom": nom, "pos": vers_roblox(pos), "regard": vers_roblox(regard),
                      "taille": [taille[0], taille[2], taille[1]], "attributs": attributs})

# chaque collision porte aussi son nom, sa famille et le secteur « Noel » (le retrait d'après les fêtes, agent MONDE,
# retire tout ce qui a Secteur ou Zone = « Noel », collisions comprises : sinon un mur invisible resterait à la place
# du sapin)
def _colli(d, nom, fam):
    d.update({"nom": nom, "famille": fam, "zone": "Noel", "secteur": "Noel",
              "attributs": {"Secteur": "Noel", "Zone": "Noel", "Famille": fam}})
    COLLISIONS.append(d)

def colli_cyl(cx, cy, z0, z1, r, nom="Col_Noel_Sapin", fam="noel_vert"):
    """cylindre vertical (Roblox : l'axe d'un Part Cylinder est son X -> r = [0, 0, 90], s = [hauteur, d, d])"""
    _colli({"t": "cyl", "c": vers_roblox((cx, cy, (z0 + z1) / 2)), "s": [round(z1 - z0, 3), round(2 * r, 3),
            round(2 * r, 3)], "r": [0, 0, 90]}, nom, fam)

def colli_boite(cx, cy, z0, z1, sx, sy, rotz=0.0, nom="Col_Noel_Cadeau", fam="noel_rouge"):
    """boîte droite (sx le long de x, sy le long de y avant rotation rotz en degrés, sens trigo vu de dessus)"""
    _colli({"t": "box", "c": vers_roblox((cx, cy, (z0 + z1) / 2)), "s": [round(sx, 3), round(z1 - z0, 3),
            round(sy, 3)], "r": [0, round(rotz, 3), 0]}, nom, fam)

# =====================================================================================================================
# FORMES (toutes FERMÉES : les normales sont recalculées par îlot ; Roblox n'affiche qu'une face)
# =====================================================================================================================
def anneau(a, c, r, z, n, a0=0.0, rz=None):
    return [a.v((c[0] + r * math.cos(a0 + TAU * j / n), c[1] + r * math.sin(a0 + TAU * j / n), z)) for j in range(n)]

def bande(a, A, B, uv=None, ferme=True, lisse=True):
    n = len(A)
    for j in range(n if ferme else n - 1):
        k = (j + 1) % n
        a.f((A[j], A[k], B[k], B[j]), uv=uv, lisse=lisse)

def capuchon(a, A, centre, uv=None, lisse=False):
    c = a.v(centre)
    n = len(A)
    for j in range(n):
        a.f((A[j], A[(j + 1) % n], c), uv=uv, lisse=lisse)

def revol(a, c, profil, n=32, lisse=True, a0=0.0, uv=None):
    """solide de révolution vertical ; profil [(r, z)] de bas en haut ; r = 0 aux bouts = pôle ; sinon disque"""
    anneaux = []
    for (r, z) in profil:
        if r <= 1e-6:
            anneaux.append(a.v((c[0], c[1], z)))
        else:
            anneaux.append(anneau(a, c, r, z, n, a0))
    for A, B in zip(anneaux, anneaux[1:]):
        if isinstance(A, int) and isinstance(B, int):
            continue
        if isinstance(A, int):
            for j in range(n):
                a.f((A, B[(j + 1) % n], B[j]), uv=uv, lisse=lisse)
        elif isinstance(B, int):
            for j in range(n):
                a.f((A[j], A[(j + 1) % n], B), uv=uv, lisse=lisse)
        else:
            bande(a, A, B, uv=uv, lisse=lisse)
    if not isinstance(anneaux[0], int):
        capuchon(a, anneaux[0], (c[0], c[1], profil[0][1]), uv=uv)
    if not isinstance(anneaux[-1], int):
        capuchon(a, anneaux[-1], (c[0], c[1], profil[-1][1]), uv=uv)

def anneau_plein(a, c, r0, r1, z0, z1, n=48):
    """anneau fermé à section rectangulaire (r0..r1, z0..z1)"""
    A = anneau(a, c, r0, z0, n)
    B = anneau(a, c, r1, z0, n)
    Cc = anneau(a, c, r1, z1, n)
    D = anneau(a, c, r0, z1, n)
    for X, Y in ((A, B), (B, Cc), (Cc, D), (D, A)):
        bande(a, X, Y, lisse=False)

def boite(a, c, s, rotz=0.0, uv=None):
    """boîte de centre c (x, y, z), tailles s, tournée de rotz degrés autour de z"""
    ca, sa = math.cos(math.radians(rotz)), math.sin(math.radians(rotz))
    ids = []
    for dz in (-1, 1):
        for (dx, dy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = dx * s[0] / 2, dy * s[1] / 2
            ids.append(a.v((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + dz * s[2] / 2)))
    b, h = ids[:4], ids[4:]
    a.f(b[::-1], uv=uv, lisse=False)
    a.f(h, uv=uv, lisse=False)
    for j in range(4):
        k = (j + 1) % 4
        a.f((b[j], b[k], h[k], h[j]), uv=uv, lisse=False)

_ICO = {}

def ico_unite(sub):
    if sub not in _ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        _ICO[sub] = ([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces])
        bm.free()
    return _ICO[sub]

def sphere(a, c, r, sub=2, ech=(1.0, 1.0, 1.0), uv=None):
    V, F = ico_unite(sub)
    base = len(a.V)
    for p in V:
        a.v((c[0] + p[0] * r * ech[0], c[1] + p[1] * r * ech[1], c[2] + p[2] * r * ech[2]))
    for f in F:
        a.f(tuple(base + i for i in f), uv=uv)

def octa(a, c, r, h=1.0):
    """petite ampoule (octaèdre, 8 triangles), étirée de h en hauteur"""
    p = [a.v((c[0] + r, c[1], c[2])), a.v((c[0], c[1] + r, c[2])), a.v((c[0] - r, c[1], c[2])),
         a.v((c[0], c[1] - r, c[2])), a.v((c[0], c[1], c[2] + r * h)), a.v((c[0], c[1], c[2] - r * h))]
    for j in range(4):
        k = (j + 1) % 4
        a.f((p[j], p[k], p[4]), lisse=False)
        a.f((p[k], p[j], p[5]), lisse=False)

def tube(a, chemin, r, cotes=4, uv=None, lisse=True):
    """tube fermé le long d'un chemin 3D (transport parallèle du repère)"""
    P = [tuple(map(float, p)) for p in chemin]
    n = len(P)
    def norm(v):
        L = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / L for x in v]
    def tang(i):
        u, w = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        return norm([w[k] - u[k] for k in range(3)])
    t0 = tang(0)
    ref = [0.0, 0.0, 1.0] if abs(t0[2]) < 0.9 else [1.0, 0.0, 0.0]
    anneaux = []
    for i in range(n):
        t = tang(i)
        dp = sum(ref[k] * t[k] for k in range(3))
        nv = norm([ref[k] - dp * t[k] for k in range(3)])
        bv = [t[1] * nv[2] - t[2] * nv[1], t[2] * nv[0] - t[0] * nv[2], t[0] * nv[1] - t[1] * nv[0]]
        anneaux.append([a.v(tuple(P[i][k] + r * (math.cos(TAU * j / cotes) * nv[k] + math.sin(TAU * j / cotes) * bv[k])
                                  for k in range(3))) for j in range(cotes)])
        ref = nv
    for A, B in zip(anneaux, anneaux[1:]):
        bande(a, A, B, uv=uv, lisse=lisse)
    a.f(anneaux[0][::-1], uv=uv, lisse=False)
    a.f(anneaux[-1], uv=uv, lisse=False)

def tore(a, c, R, r, U, V, n=16, m=5, arc=(0.0, TAU), uv=None):
    """tore (ou arc de tore fermé aux bouts) de centre c dans le plan (U, V) ; W = U x V"""
    W = (U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0])
    plein = abs(arc[1] - arc[0] - TAU) < 1e-6
    nn = n if plein else n + 1
    anneaux = []
    for i in range(nn):
        t = arc[0] + (arc[1] - arc[0]) * i / n
        d = [math.cos(t) * U[k] + math.sin(t) * V[k] for k in range(3)]
        anneaux.append([a.v(tuple(c[k] + (R + r * math.cos(TAU * j / m)) * d[k] + r * math.sin(TAU * j / m) * W[k]
                                  for k in range(3))) for j in range(m)])
    for i in range(nn if plein else nn - 1):
        bande(a, anneaux[i], anneaux[(i + 1) % nn], uv=uv)
    if not plein:
        a.f(anneaux[0][::-1], uv=uv, lisse=False)
        a.f(anneaux[-1], uv=uv, lisse=False)

def pyramide(a, c, d, L, b, d0=0.15):
    """pointe d'étoile : base carrée de demi-côté b à d0 du centre, sommet à L, dans la direction d"""
    d = [x / math.sqrt(sum(y * y for y in d)) for x in d]
    ref = [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0.0, 0.0]
    u = [ref[1] * d[2] - ref[2] * d[1], ref[2] * d[0] - ref[0] * d[2], ref[0] * d[1] - ref[1] * d[0]]
    lu = math.sqrt(sum(x * x for x in u))
    u = [x / lu for x in u]
    w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    base = [a.v(tuple(c[k] + d0 * d[k] + b * (sx * u[k] + sy * w[k]) for k in range(3)))
            for (sx, sy) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    s = a.v(tuple(c[k] + L * d[k] for k in range(3)))
    for j in range(4):
        a.f((base[j], base[(j + 1) % 4], s), lisse=False)
    a.f(base[::-1], lisse=False)

def blob(a, c, r, h, graine, n=14, z0=0.0, uv=None):
    """plaque de neige irrégulière posée au sol (bord en biseau doux, dessus bombé)"""
    rnd = random.Random(graine)
    ph = [rnd.uniform(0, TAU) for _ in range(3)]
    def ray(t):
        return r * (1.0 + 0.16 * math.sin(2 * t + ph[0]) + 0.10 * math.sin(3 * t + ph[1]) + 0.06 * math.sin(5 * t + ph[2]))
    bas = [a.v((c[0] + ray(TAU * j / n) * math.cos(TAU * j / n), c[1] + ray(TAU * j / n) * math.sin(TAU * j / n), z0))
           for j in range(n)]
    mi = [a.v((c[0] + 0.86 * ray(TAU * j / n) * math.cos(TAU * j / n),
               c[1] + 0.86 * ray(TAU * j / n) * math.sin(TAU * j / n), z0 + 0.62 * h)) for j in range(n)]
    ha = [a.v((c[0] + 0.5 * ray(TAU * j / n) * math.cos(TAU * j / n),
               c[1] + 0.5 * ray(TAU * j / n) * math.sin(TAU * j / n), z0 + 0.93 * h)) for j in range(n)]
    bande(a, bas, mi, uv=uv)
    bande(a, mi, ha, uv=uv)
    capuchon(a, ha, (c[0], c[1], z0 + h), uv=uv, lisse=True)
    capuchon(a, bas[::-1], (c[0], c[1], z0), uv=uv)

# =====================================================================================================================
# LE SAPIN
# =====================================================================================================================
DAIS_R, DAIS_H = 4.4, 0.3                # socle rond (dans R_PIED = 4,5)
ETAGES = []                              # (z_pointe, R, chute, K, rot) de bas en haut
N_ETAGES = 11
for i in range(N_ETAGES):
    R = 5.8 - i * 0.48
    K = max(5, int(round(TAU * R / 1.9)))
    ETAGES.append((3.1 + i * 1.4, R, 0.78 * R, K, (i * 0.5 + 0.13 * i) * TAU / K))
Z_POINTE = ETAGES[-1][0] + 2.35          # sommet de la pointe (19,45)
Z_ETOILE = Z_POINTE + 0.85               # centre de l'étoile (20,3) ; haut de l'étoile 21,6
R_IN = 0.32                              # rayon intérieur des étages (autour du mât)
Z_COEUR = (5.0, ETAGES[-1][0] + 1.0)     # coeur vert entre les étages : de z 5,0 (r 3,0) à z 18,1 (r 0,3)
R_COEUR = (3.0, 0.3)
# collision : pied r 4,5 jusqu'à z 3 ; branches r 5,6 de z 3 jusqu'au-dessus de l'étoile (dessus >= 16 : PLAN §4)
H_COLLI_SAPIN = Z_ETOILE + 1.55

def z_surface(zp, R, chute, s):
    """hauteur du dessus d'un étage à la fraction s (0 = mât, 1 = pointes) : retombée qui s'adoucit vers le bout"""
    return zp + chute - chute * (1.25 * s - 0.25 * s * s)

def epaisseur(s):
    return 0.55 * (1 - s) + 0.09 * s

def dans_un_etage(r, z, marge=0.12):
    """vrai si le point (rayon r, hauteur z) est dans la masse d'un étage (profil des pointes, le plus large)"""
    for (zp, R, chute, K, rot) in ETAGES:
        if r > R + marge:
            continue
        s = max(0.0, min(1.0, (r - R_IN) / (R - R_IN)))
        zt = z_surface(zp, R, chute, s) + 0.42 * s
        zb = z_surface(zp, R, chute, s) - epaisseur(s)
        if zb - marge < z < zt + marge:
            return True
    return False

def etage(a, c, zp, R, chute, K, rot, r_in=R_IN):
    """un étage plissé : étoile à K pointes (2 échantillons par pointe : pointe, creux), creux relevés (pli),
    dessus en 3 bandes, dessous en 2, tranche fine ; UV : u = 0,25 dessus / 0,75 dessous, v = s (givre aux pointes)"""
    S = 2 * K
    def rayon(j):
        return R if j % 2 == 0 else 0.79 * R
    def releve(j):
        return 0.0 if j % 2 == 0 else 0.42
    def ang(j):
        return rot + TAU * j / S
    s_dessus = (0.0, 0.4, 0.75, 1.0)
    s_dessous = (1.0, 0.6, 0.0)
    dessus, dessous = [], []
    for s in s_dessus:
        ring = []
        for j in range(S):
            r = r_in + (rayon(j) - r_in) * s
            z = z_surface(zp, R, chute, s) + releve(j) * s
            ring.append(a.v((c[0] + r * math.cos(ang(j)), c[1] + r * math.sin(ang(j)), z)))
        dessus.append((s, ring))
    for s in s_dessous:
        ring = []
        for j in range(S):
            r = r_in + (rayon(j) - r_in) * s
            z = z_surface(zp, R, chute, s) + releve(j) * s - epaisseur(s)
            ring.append(a.v((c[0] + r * math.cos(ang(j)), c[1] + r * math.sin(ang(j)), z)))
        dessous.append((s, ring))
    def vv(s, j):
        # le givre n'est qu'au bout des POINTES (les creux restent verts) : v = 1 à la pointe, 0,86 au creux
        return s * 0.86 if s < 0.999 else (1.0 if j % 2 == 0 else 0.86)
    def uu(j):
        # u : pointe 0,03, creux 0,47 (colonne « dessus » de la texture) : les stries suivent chaque facette
        return 0.03 if j % 2 == 0 else 0.47
    for (s0, A), (s1, B) in zip(dessus, dessus[1:]):
        for j in range(S):
            k = (j + 1) % S
            a.f((A[j], A[k], B[k], B[j]), uv=[(uu(j), vv(s0, j)), (uu(k), vv(s0, k)), (uu(k), vv(s1, k)),
                                              (uu(j), vv(s1, j))])
    for (s0, A), (s1, B) in zip(dessous, dessous[1:]):
        for j in range(S):
            k = (j + 1) % S
            a.f((A[j], A[k], B[k], B[j]), uv=[(0.75, s0), (0.75, s0), (0.75, s1), (0.75, s1)])
    # tranche (bout des branches) et fermeture autour du mât
    A, B = dessus[-1][1], dessous[0][1]
    for j in range(S):
        k = (j + 1) % S
        a.f((A[j], B[j], B[k], A[k]), uv=[(0.25, vv(1.0, j)), (0.25, vv(1.0, j) - 0.04), (0.25, vv(1.0, k) - 0.04),
                                          (0.25, vv(1.0, k))], lisse=False)
    A, B = dessus[0][1], dessous[-1][1]
    for j in range(S):
        k = (j + 1) % S
        a.f((A[j], A[k], B[k], B[j]), uv=[(0.75, 0.0)] * 4)

def construire_sapin():
    cx, cy = SAPIN
    vert = acc("Noel_Sapin", "noel_vert", angle=36.0)
    grap = acc("Noel_Graphite", "graphite")
    cha = acc("Noel_Champagne", "champagne", angle=50.0)
    led = acc("Noel_Led", "led_chaud")
    # socle rond graphite qui « flotte » : pied en retrait (ombre), filet de lumière dessous, liseré champagne
    revol(grap, (cx, cy), [(DAIS_R - 0.5, -0.4), (DAIS_R - 0.5, 0.1), (DAIS_R, 0.1), (DAIS_R, DAIS_H),
                           (DAIS_R - 0.06, DAIS_H + 0.02), (0.0, DAIS_H + 0.02)], n=48, lisse=False)
    anneau_plein(cha, (cx, cy), DAIS_R - 0.03, DAIS_R + 0.045, 0.13, DAIS_H - 0.03, 48)
    anneau_plein(led, (cx, cy), DAIS_R - 0.56, DAIS_R - 0.47, 0.015, 0.085, 48)
    # tronc graphite (caché sous les étages)
    revol(grap, (cx, cy), [(0.0, DAIS_H), (0.5, DAIS_H), (0.42, 7.3), (0.0, 7.3)], n=10)
    # étages
    for (zp, R, chute, K, rot) in ETAGES:
        etage(vert, (cx, cy), zp, R, chute, K, rot)
    # coeur vert (entre les étages on voit du feuillage et les lumières du fond, pas le mur)
    revol(vert, (cx, cy), [(0.0, Z_COEUR[0]), (R_COEUR[0], Z_COEUR[0]), (R_COEUR[1], Z_COEUR[1]), (0.0, Z_COEUR[1])],
          n=20, uv=[(0.25, 0.5)] * 4)
    # pointe : petit cône plissé
    K = 6
    base = ETAGES[-1][0] + 0.55
    rot = ETAGES[-1][4] + TAU / 12
    anneaux = []
    for (r, z) in ((0.78, base), (0.5, base + 0.95), (0.22, base + 1.7)):
        anneaux.append([vert.v((cx + (r if j % 2 == 0 else 0.8 * r) * math.cos(rot + TAU * j / (2 * K)),
                                cy + (r if j % 2 == 0 else 0.8 * r) * math.sin(rot + TAU * j / (2 * K)), z))
                        for j in range(2 * K)])
    for A, B in zip(anneaux, anneaux[1:]):
        bande(vert, A, B, uv=[(0.25, 0.6)] * 4)
    capuchon(vert, anneaux[-1], (cx, cy, Z_POINTE), uv=[(0.25, 0.97)] * 3)
    capuchon(vert, anneaux[0][::-1], (cx, cy, base), uv=[(0.75, 0.2)] * 3)
    # mât champagne jusqu'à l'étoile
    revol(cha, (cx, cy), [(0.0, Z_POINTE - 0.6), (0.075, Z_POINTE - 0.6), (0.075, Z_ETOILE - 0.2),
                          (0.0, Z_ETOILE - 0.2)], n=8)
    # l'ÉTOILE (14 branches, Neon or chaud) : 6 dans les axes + 8 en diagonale ; elle tourne (Monde.lua, pivot)
    et = acc("Anim_Etoile_Sapin", "led_or")
    ce = (cx, cy, Z_ETOILE)
    sphere(et, ce, 0.36, sub=1)
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        pyramide(et, ce, d, 1.38 if d[2] == 0 else (1.55 if d[2] > 0 else 1.05), 0.23)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                pyramide(et, ce, (sx, sy, sz), 0.94, 0.17)
    face = compas(CAP_FACE)
    marqueur("Marqueur_Pivot_Etoile_Sapin", ce, (face[0], face[1], 0.0), Piece="Anim_Etoile_Sapin", Axe="0,1,0",
             Angle=360, Duree=26, Secteur="Noel")
    marqueur("Marqueur_Noel_Etoile", ce, (face[0], face[1], 0.0), Secteur="Noel")
    marqueur("Marqueur_Noel_Sapin", (cx, cy, 10.0), (face[0], face[1], 0.0), taille=(9.0, 9.0, 16.0), Secteur="Noel",
             Hauteur=round(H_COLLI_SAPIN, 2), Rayon=ETAGES[0][1])
    colli_cyl(cx, cy, 0.0, Z_PIED, R_PIED)
    colli_cyl(cx, cy, Z_PIED, H_COLLI_SAPIN, 5.6)

def construire_lumieres_sapin():
    """petites lumières : une au bout de chaque branche, d'autres le long des plis, et au FOND (sur le coeur, entre
    les étages : le sapin brille « de l'intérieur ») ; réparties au hasard dans 3 groupes (scintillement)"""
    cx, cy = SAPIN
    rnd = random.Random(1225)
    grp = [acc("Anim_Noel_Lumieres_%d" % k, "led_chaud") for k in (1, 2, 3)]
    n = 0
    for i, (zp, R, chute, K, rot) in enumerate(ETAGES):
        S = 2 * K
        for j in range(0, S, 2):                       # bout des branches
            a = rot + TAU * j / S
            r = R + 0.06
            z = z_surface(zp, R, chute, 1.0) + 0.05
            octa(grp[rnd.randrange(3)], (cx + r * math.cos(a), cy + r * math.sin(a), z), 0.11, 1.3)
            n += 1
        for j in range(0, S):                          # le long des arêtes, à mi-branche
            if i >= N_ETAGES - 1 and j % 2:
                continue
            if rnd.random() < (0.5 if j % 2 == 0 else 0.35):
                s = rnd.uniform(0.5, 0.8)
                a = rot + TAU * j / S
                rr = R_IN + ((R if j % 2 == 0 else 0.79 * R) - R_IN) * s
                z = z_surface(zp, R, chute, s) + (0.0 if j % 2 == 0 else 0.42 * s) + 0.13
                octa(grp[rnd.randrange(3)], (cx + rr * math.cos(a), cy + rr * math.sin(a), z), 0.09, 1.25)
                n += 1
    # au fond : sur le coeur, là où il n'est pas caché dans un étage
    z = Z_COEUR[0] + 0.3
    while z < Z_COEUR[1] - 0.6:
        t = (z - Z_COEUR[0]) / (Z_COEUR[1] - Z_COEUR[0])
        rc = R_COEUR[0] + (R_COEUR[1] - R_COEUR[0]) * t + 0.12
        for q in range(14):
            a = TAU * q / 14 + rnd.uniform(-0.2, 0.2) + z * 1.7
            if not dans_un_etage(rc, z) and rnd.random() < 0.55:
                octa(grp[rnd.randrange(3)], (cx + rc * math.cos(a), cy + rc * math.sin(a), z), 0.1, 1.2)
                n += 1
        z += 0.32
    return n

def construire_boules():
    """boules suspendues sous le bord des creux : velours rouge, or, verre ; petite attache or"""
    cx, cy = SAPIN
    rouge = acc("Noel_Rouge", "noel_rouge")
    orr = acc("Noel_Or", "or", angle=60.0)
    verre = acc("Noel_Verre", "verre")
    rnd = random.Random(2412)
    par_etage = [5, 4, 4, 4, 3, 3, 2, 2, 1, 0, 0]
    familles = [rouge, orr, verre, rouge, orr, rouge, verre, orr]
    k = 0
    phi = 0.0
    nb = 0
    for i, (zp, R, chute, K, rot) in enumerate(ETAGES):
        S = 2 * K
        creux = list(range(1, S, 2))
        nbe = par_etage[i]
        pris = set()
        for b in range(nbe):
            phi += 2.39996                             # angle d'or : réparties sans motif visible
            j = creux[int((phi / TAU % 1.0) * len(creux)) % len(creux)]
            while j in pris:
                j = creux[(creux.index(j) + 1) % len(creux)]
            pris.add(j)
            a = rot + TAU * j / S
            rb = 0.58 - 0.028 * i + rnd.uniform(-0.05, 0.05)
            r_bord = 0.79 * R
            z_bord = z_surface(zp, R, chute, 1.0) + 0.42 - 0.09
            pc = (cx + (r_bord - 0.05) * math.cos(a), cy + (r_bord - 0.05) * math.sin(a), z_bord - 0.28 - rb)
            sphere(familles[k % len(familles)], pc, rb, sub=2)
            revol(orr, (pc[0], pc[1]), [(0.0, pc[2] + rb * 0.88), (rb * 0.28, pc[2] + rb * 0.88),
                                        (rb * 0.28, pc[2] + rb * 1.12), (0.0, pc[2] + rb * 1.12)], n=6, lisse=False)
            k += 1
            nb += 1
    return nb

# =====================================================================================================================
# LES CADEAUX (sous le sapin, et autour du socle de la CHRISTMAS CRATE)
# =====================================================================================================================
# (distance au centre, angle relatif au « devant » (vers la place) en degrés, largeur, profondeur, hauteur, rotation
#  propre, famille, noeud, empilé sur l'index)
CADEAUX_SAPIN = [
    (2.7, 0.0, 1.6, 1.0, 0.9, 30.0, "graphite", True, None),
    (2.95, 50.0, 1.9, 1.9, 1.7, 12.0, "noel_rouge", True, None),
    (3.2, 100.0, 1.5, 1.5, 1.1, -20.0, "ivoire", False, None),
    (0.0, 0.0, 1.0, 1.0, 0.75, 18.0, "noel_rouge", True, 2),        # posé sur le cadeau ivoire
    (3.1, -50.0, 1.3, 1.3, 2.2, -8.0, "noel_vert", True, None),
    (3.15, -97.0, 1.7, 1.5, 1.1, 40.0, "ivoire", False, None),
    (0.0, 0.0, 0.95, 0.95, 0.7, 35.0, "graphite", True, 5),         # posé sur le cadeau ivoire de droite
    (3.0, 145.0, 1.2, 1.2, 1.0, 10.0, "noel_rouge", True, None),
    (3.0, -142.0, 1.1, 1.1, 1.4, -25.0, "noel_vert", True, None),
]
CADEAUX_SOCLE = [
    (4.9, 80.0, 1.3, 1.3, 1.1, 14.0, "noel_rouge", True, None),
    (5.15, 118.0, 1.0, 1.0, 0.8, -22.0, "ivoire", True, None),
    (4.9, -82.0, 1.4, 1.2, 0.9, 28.0, "graphite", True, None),
    (5.05, -120.0, 1.1, 1.1, 1.3, -12.0, "noel_vert", True, None),
]
NOM_FAM_CADEAU = {"noel_rouge": "Noel_Rouge", "ivoire": "Noel_Ivoire", "graphite": "Noel_Graphite",
                  "noel_vert": "Noel_Sapin"}

def noeud(a, c, s, rot):
    """noeud moderne : deux boucles (arcs de tore) inclinées + un petit noeud central"""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for sgn in (-1, 1):
        U = (sgn * ca * 0.75, sgn * sa * 0.75, 0.66)
        lu = math.sqrt(sum(x * x for x in U))
        U = tuple(x / lu for x in U)
        V = (-sa, ca, 0.0)
        R = 0.26 * s
        cc = (c[0] + U[0] * R * 0.9, c[1] + U[1] * R * 0.9, c[2] + U[2] * R * 0.9)
        tore(a, cc, R, 0.045 * s + 0.02, U, V, n=8, m=4)
    sphere(a, (c[0], c[1], c[2] + 0.05), 0.09 * s + 0.04, sub=1)

def poser_cadeaux(liste, centre, z_sol, collision_si):
    """pose une liste de cadeaux autour d'un centre ; collision_si(d, hd) -> vrai si le cadeau a sa propre boîte"""
    cx, cy = centre
    cha = acc("Noel_Champagne", "champagne", angle=50.0)
    poses = []
    for (d, ang, w, p, h, rot, fam, avec_noeud, sur) in liste:
        dx, dy = compas(CAP_FACE + ang)
        hd = 0.5 * math.hypot(w, p)
        if sur is not None:                            # empilé : même centre que le cadeau du dessous
            x, y, z0 = poses[sur][0], poses[sur][1], poses[sur][2]
        else:
            x, y, z0 = cx + d * dx, cy + d * dy, z_sol
        rz = math.degrees(math.atan2(dy, dx)) + rot
        a = acc(NOM_FAM_CADEAU[fam], fam)
        uvc = [(0.25, 0.5)] * 4 if fam == "noel_vert" else None
        boite(a, (x, y, z0 + h / 2), (w, p, h), rz, uv=uvc)
        # rubans champagne : deux sangles en saillie (jamais deux faces dans le même plan)
        boite(cha, (x, y, z0 + h / 2 + 0.012), (w + 0.04, 0.2, h + 0.03), rz)
        boite(cha, (x, y, z0 + h / 2 + 0.02), (0.2, p + 0.06, h + 0.045), rz)
        if avec_noeud:
            noeud(cha, (x, y, z0 + h + 0.04), min(w, p), rz + 45.0)
        poses.append((x, y, z0 + h, w, p, rz))
        if collision_si(d, hd):
            colli_boite(x, y, 0.0 if sur is None else z0, z0 + h, w, p, rz, fam=fam)
    return poses

def construire_cadeaux():
    cx, cy = SAPIN
    # sous le sapin : sur le socle, dans le rayon du pied (la colonne de collision du sapin les couvre)
    for (d, ang, w, p, h, rot, fam, nd, sur) in CADEAUX_SAPIN:
        assert sur is not None or d + 0.5 * math.hypot(w, p) <= DAIS_R - 0.05, "cadeau hors du socle du sapin"
    poser_cadeaux(CADEAUX_SAPIN, SAPIN, DAIS_H + 0.02, lambda d, hd: False)
    # autour du socle de la CHRISTMAS CRATE : sur les côtés (l'avant reste dégagé), au sol, avec leur collision
    for (d, ang, w, p, h, rot, fam, nd, sur) in CADEAUX_SOCLE:
        hd = 0.5 * math.hypot(w, p)
        assert d - hd >= R_SOCLE + 0.05 and d + hd <= R_HABILLAGE and h <= 1.5, "cadeau hors de l'anneau du socle"
    poser_cadeaux(CADEAUX_SOCLE, SOCLE_NOEL, 0.0, lambda d, hd: True)
    face = compas(CAP_FACE)
    marqueur("Marqueur_Noel_Cadeaux", (cx + 5.0 * face[0], cy + 5.0 * face[1], 2.2), (face[0], face[1], 0.0),
             Secteur="Noel")

# =====================================================================================================================
# GUIRLANDES (haut des murs), RIDEAUX LUMINEUX, COURONNES
# =====================================================================================================================
def intersection(p, q):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)

def coins():
    n = len(PANS)
    return [intersection(PANS[i][:2], PANS[(i + 1) % n][:2]) for i in range(n)]

class Pan:
    """repère d'un pan (PLAN §0) : u = droite vue de la place, w = vers la place, z = haut"""
    def __init__(s, cap, d, nom, pg, pd):
        s.cap, s.d, s.nom = cap, d, nom
        s.n = compas(cap)
        s.U = (s.n[1], -s.n[0])
        s.F = (d * s.n[0], d * s.n[1])
        s.uL = (pg[0] - s.F[0]) * s.U[0] + (pg[1] - s.F[1]) * s.U[1]
        s.uR = (pd[0] - s.F[0]) * s.U[0] + (pd[1] - s.F[1]) * s.U[1]

    def p(s, u, w, z=0.0):
        return (s.F[0] + u * s.U[0] - w * s.n[0], s.F[1] + u * s.U[1] - w * s.n[1], z)

def pans():
    C = coins()
    res = {}
    for i, (cap, d, nom) in enumerate(PANS):
        res[nom] = Pan(cap, d, nom, C[i - 1], C[i])
    return res

def intervalles_libres(pan):
    """morceaux du haut du pan où l'on peut tendre une guirlande (u0, u1)"""
    a, b = pan.uL + MARGE_COIN, pan.uR - MARGE_COIN
    trous = list(TROUS_FIXES.get(pan.nom, []))
    if pan.nom in TROUS_MILIEU:
        m = (pan.uL + pan.uR) / 2
        trous.append((m - 8.0, m + 8.0))
    libres = [(a, b)]
    for (t0, t1) in trous:
        res = []
        for (x0, x1) in libres:
            if t1 <= x0 or t0 >= x1:
                res.append((x0, x1))
                continue
            if t0 > x0:
                res.append((x0, t0 - 0.3))
            if t1 < x1:
                res.append((t1 + 0.3, x1))
        libres = res
    return [(x0, x1) for (x0, x1) in libres if x1 - x0 >= 2.4]

def construire_guirlandes():
    grp = [acc("Anim_Noel_Lumieres_%d" % k, "led_chaud") for k in (1, 2, 3)]
    cha = acc("Noel_Champagne", "champagne", angle=50.0)
    fil = cha
    rnd = random.Random(1912)
    n_amp = 0
    for nom, pan in pans().items():
        for (u0, u1) in intervalles_libres(pan):
            L = u1 - u0
            nf = max(1, int(round(L / PAS_FESTON)))
            pas = L / nf
            for f in range(nf):
                ua = u0 + f * pas
                # fil : ruban plat tourné vers la place (2 triangles par morceau ; on ne le voit jamais de derrière)
                ids_h, ids_b = [], []
                for i in range(9):
                    t = i / 8
                    z = Z_CROCHET - FLECHE * math.sin(math.pi * t)
                    ids_h.append(fil.v(pan.p(ua + pas * t, GUIRLANDE_W, z + 0.03)))
                    ids_b.append(fil.v(pan.p(ua + pas * t, GUIRLANDE_W, z - 0.03)))
                vers = (-pan.n[0], -pan.n[1], 0.0)
                for i in range(8):
                    fil.f((ids_b[i], ids_b[i + 1], ids_h[i + 1], ids_h[i]), lisse=False, vers=vers)
                na = max(2, int(round(pas / PAS_AMPOULE)))
                for i in range(na):
                    t = (i + 0.5) / na
                    z = Z_CROCHET - FLECHE * math.sin(math.pi * t) - 0.2
                    octa(grp[rnd.randrange(3)], pan.p(ua + pas * t, GUIRLANDE_W, z), 0.11, 1.3)
                    n_amp += 1
                octa(cha, pan.p(ua, GUIRLANDE_W, Z_CROCHET + 0.02), 0.12, 1.0)     # crochet : perle champagne
            octa(cha, pan.p(u1, GUIRLANDE_W, Z_CROCHET + 0.02), 0.12, 1.0)
    return n_amp

def construire_rideaux():
    grp = [acc("Anim_Noel_Lumieres_%d" % k, "led_chaud") for k in (1, 2, 3)]
    fil = acc("Noel_Ivoire", "ivoire")
    rnd = random.Random(2512)
    P = pans()
    n_amp = 0
    for (nom, u0, u1, zh, l_bord, l_mil) in RIDEAUX:
        pan = P[nom]
        nb = int(abs(u1 - u0) / PAS_BRIN) + 1
        for b in range(nb):
            t = b / max(1, nb - 1)
            u = u0 + (u1 - u0) * t
            long_ = l_mil + (l_bord - l_mil) * (2 * t - 1) ** 2 + rnd.uniform(-0.25, 0.25)
            a0, b0 = pan.p(u - 0.03, 0.2, zh), pan.p(u + 0.03, 0.2, zh)
            ids = [fil.v((a0[0], a0[1], zh - long_)), fil.v((b0[0], b0[1], zh - long_)),
                   fil.v((b0[0], b0[1], zh)), fil.v((a0[0], a0[1], zh))]
            fil.f(ids, lisse=False, vers=(-pan.n[0], -pan.n[1], 0.0))   # fil : ruban plat tourné vers la place
            dec = rnd.uniform(0.0, PAS_GOUTTE)
            g = 0
            while True:
                z = zh - 0.3 - dec * 0.5 - g * PAS_GOUTTE
                if z < zh - long_:
                    break
                octa(grp[rnd.randrange(3)], pan.p(u, 0.28, z), 0.09, 1.4)
                n_amp += 1
                g += 1
    return n_amp

def construire_couronnes():
    grp = [acc("Anim_Noel_Lumieres_%d" % k, "led_chaud") for k in (1, 2, 3)]
    cha = acc("Noel_Champagne", "champagne", angle=50.0)
    vert = acc("Noel_Sapin", "noel_vert", angle=36.0)
    rouge = acc("Noel_Rouge", "noel_rouge")
    neige = acc("Noel_Neige", "neige", angle=60.0)
    P = pans()
    rnd = random.Random(3112)
    for (nom, u, zc, R) in COURONNES:
        pan = P[nom]
        c = pan.p(u, 0.4, zc)
        U = (pan.U[0], pan.U[1], 0.0)
        Vv = (0.0, 0.0, 1.0)
        Wn = (-pan.n[0], -pan.n[1], 0.0)                # vers la place
        tore(cha, c, R, 0.06, U, Vv, n=28, m=4)
        # branchage asymétrique : feuilles en losange (pyramides plates) le long de l'arc bas-gauche (200° à 320°)
        nf = 12
        for k in range(nf):
            t = math.radians(200 + k * (120.0 / (nf - 1)) + rnd.uniform(-3, 3))
            rr = R + rnd.uniform(-0.12, 0.12)
            base = [c[q] + rr * (math.cos(t) * U[q] + math.sin(t) * Vv[q]) + 0.1 * Wn[q] for q in range(3)]
            tg = [-math.sin(t) * U[q] + math.cos(t) * Vv[q] for q in range(3)]
            ext = [math.cos(t) * U[q] + math.sin(t) * Vv[q] for q in range(3)]
            for sgn in (-1, 1):
                d = [tg[q] * 0.75 + ext[q] * 0.65 * sgn for q in range(3)]
                ld = math.sqrt(sum(x * x for x in d))
                d = [x / ld for x in d]
                L = rnd.uniform(0.55, 0.8) * (1.0 - 0.35 * abs(k - (nf - 1) / 2) / ((nf - 1) / 2)) * (R / 1.7)
                bout = [base[q] + d[q] * L + Wn[q] * 0.05 for q in range(3)]
                lat = [d[1] * Wn[2] - d[2] * Wn[1], d[2] * Wn[0] - d[0] * Wn[2], d[0] * Wn[1] - d[1] * Wn[0]]
                mi = [base[q] + d[q] * L * 0.45 for q in range(3)]
                l1 = vert.v(base)
                l2 = vert.v([mi[q] + lat[q] * 0.16 + Wn[q] * 0.06 for q in range(3)])
                l3 = vert.v(bout)
                l4 = vert.v([mi[q] - lat[q] * 0.16 + Wn[q] * 0.06 for q in range(3)])
                l5 = vert.v([mi[q] - Wn[q] * 0.05 for q in range(3)])
                uvd = [(0.25, 0.8)] * 3
                uvs = [(0.75, 0.6)] * 3
                vert.f((l1, l2, l3), uv=uvd)
                vert.f((l1, l3, l4), uv=uvd)
                vert.f((l1, l4, l5), uv=uvs)
                vert.f((l4, l3, l5), uv=uvs)
                vert.f((l3, l2, l5), uv=uvs)
                vert.f((l2, l1, l5), uv=uvs)
        # lumières sur le branchage
        for k in range(6):
            t = math.radians(208 + k * 21)
            p = [c[q] + (R + 0.22 * (-1) ** k) * (math.cos(t) * U[q] + math.sin(t) * Vv[q]) + 0.3 * Wn[q]
                 for q in range(3)]
            octa(grp[rnd.randrange(3)], p, 0.085, 1.0)
        # noeud velours rouge en bas à droite (deux boucles + deux pans)
        t = math.radians(322)
        pn = [c[q] + R * (math.cos(t) * U[q] + math.sin(t) * Vv[q]) + 0.2 * Wn[q] for q in range(3)]
        e = R / 1.7
        for sgn in (-1, 1):
            Ub = tuple(U[q] * 0.8 * sgn + Vv[q] * 0.6 for q in range(3))
            cc = tuple(pn[q] + Ub[q] * 0.3 * e for q in range(3))
            tore(rouge, cc, 0.28 * e, 0.065, Ub, Wn, n=8, m=3)
            tube(rouge, [pn, [pn[q] + U[q] * 0.25 * sgn * e - Vv[q] * 0.65 * e for q in range(3)]], 0.055, cotes=3)
        sphere(rouge, pn, 0.11, sub=1)
        # un peu de neige posée sur le haut du cerceau
        for k in range(2):
            t = math.radians(80 + k * 18)
            p = [c[q] + R * (math.cos(t) * U[q] + math.sin(t) * Vv[q]) for q in range(3)]
            sphere(neige, (p[0], p[1], p[2] + 0.06), 0.13, sub=1, ech=(1.0, 1.0, 0.5))

# =====================================================================================================================
# NEIGE au sol
# =====================================================================================================================
def construire_neige():
    cx, cy = SAPIN
    neige = acc("Noel_Neige", "neige", angle=60.0)
    # tapis de neige sur le socle du sapin (bombé, festonné, s'arrête avant le liseré champagne)
    rnd = random.Random(77)
    n = 36
    rings = []
    for (fr, dz) in ((1.0, 0.0), (0.86, 0.14), (0.55, 0.26), (0.25, 0.32)):
        ring = []
        for j in range(n):
            t = TAU * j / n
            r = (DAIS_R - 0.15) * fr * (1.0 + (0.03 * math.sin(5 * t + 1.0) if fr < 1 else 0.0))
            ring.append(neige.v((cx + r * math.cos(t), cy + r * math.sin(t),
                                 DAIS_H + 0.02 + dz + (rnd.uniform(-0.04, 0.05) if 0 < fr < 1 else 0.0))))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        bande(neige, A, B)
    capuchon(neige, rings[-1], (cx, cy, DAIS_H + 0.38), lisse=True)
    capuchon(neige, rings[0][::-1], (cx, cy, DAIS_H + 0.02))
    # autour du socle de la CHRISTMAS CRATE : plaques sur les côtés et sous les cadeaux (l'avant reste dégagé)
    sx, sy = SOCLE_NOEL
    for (ang, d, r, h, g) in ((62.0, 4.75, 0.8, 0.2, 11), (95.0, 4.85, 0.85, 0.22, 12), (128.0, 4.9, 0.85, 0.2, 13),
                              (-64.0, 4.75, 0.8, 0.18, 14), (-98.0, 4.85, 0.85, 0.22, 15), (-130.0, 4.9, 0.85, 0.2, 16)):
        dx, dy = compas(CAP_FACE + ang)
        blob(neige, (sx + d * dx, sy + d * dy), r, h, g, n=12)

# =====================================================================================================================
# MATÉRIAUX D'APERÇU (Blender) + TEXTURE DU SAPIN
# =====================================================================================================================
def chemin_tex():
    return os.path.join(ICI, "textures", TEX_SAPIN)

def fabriquer_texture_sapin():
    """256 x 256 : colonne gauche (u < 0,5) = dessus des branches (coeur sombre -> vert sapin -> pointe givrée),
    colonne droite = dessous (plus sombre) ; v = s (0 = mât, 1 = bout)"""
    import numpy as np
    H = W = 512
    v = (np.arange(H) + 0.5) / H
    def grad(stops):
        out = np.zeros((H, 3))
        for c in range(3):
            out[:, c] = np.interp(v, [s for s, _ in stops], [col[c] for _, col in stops])
        return out
    dessus = grad([(0.0, (6, 30, 19)), (0.4, (12, 58, 37)), (0.75, (18, 84, 52)), (0.86, (25, 100, 63)),
                   (0.92, (88, 142, 124)), (0.97, (214, 228, 230)), (1.0, (236, 244, 246))])
    dessous = grad([(0.0, (6, 24, 17)), (0.5, (10, 40, 28)), (0.85, (16, 58, 40)), (1.0, (22, 70, 48))])
    img = np.zeros((H, W, 4))
    # stries fines (aiguilles) dans le sens des branches : bruit lissé le long de u, plus discret vers le givre
    rng = np.random.default_rng(1225)
    bruit = rng.normal(0.0, 1.0, W // 2)
    for _ in range(2):
        bruit = (np.roll(bruit, 1) + bruit + np.roll(bruit, -1)) / 3.0
    bruit = bruit / (np.abs(bruit).max() + 1e-6)
    force = np.clip(1.0 - (v - 0.8) / 0.15, 0.0, 1.0)[:, None] * 0.16
    img[:, : W // 2, :3] = np.clip(dessus[:, None, :] / 255.0 * (1.0 + force * bruit[None, :])[:, :, None], 0, 1)
    img[:, W // 2:, :3] = dessous[:, None, :] / 255.0
    img[:, :, 3] = 1.0
    os.makedirs(os.path.dirname(chemin_tex()), exist_ok=True)
    nom = PREFIXE + "TexTmp"
    im = bpy.data.images.get(nom) or bpy.data.images.new(nom, W, H, alpha=False)
    im.scale(W, H)
    im.pixels.foreach_set(img.astype("float32").ravel())
    im.filepath_raw = chemin_tex()
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)

TEX_ECLAT = "Noel_Eclat.png"

def fabriquer_texture_eclat():
    """128 x 128, fond transparent : petit éclat de lumière (coeur doux + 4 rayons fins, 2 plus longs) pour les
    particules de l'étoile et du sapin (LobbyNoel.lua). Fait maison."""
    import numpy as np
    W = 128
    c = (np.arange(W) + 0.5) / W * 2.0 - 1.0
    x, y = np.meshgrid(c, c)
    r = np.sqrt(x * x + y * y)
    coeur = np.exp(-(r / 0.13) ** 2) + 0.35 * np.exp(-(r / 0.35) ** 2)
    rayons = (np.exp(-(np.abs(y) / 0.022) ** 2) * np.exp(-(np.abs(x) / 0.85) ** 2) +
              np.exp(-(np.abs(x) / 0.022) ** 2) * np.exp(-(np.abs(y) / 0.85) ** 2))
    d1, d2 = (x + y) / math.sqrt(2), (x - y) / math.sqrt(2)
    diag = 0.35 * (np.exp(-(np.abs(d1) / 0.018) ** 2) * np.exp(-(np.abs(d2) / 0.4) ** 2) +
                   np.exp(-(np.abs(d2) / 0.018) ** 2) * np.exp(-(np.abs(d1) / 0.4) ** 2))
    a = np.clip(coeur + rayons + diag, 0.0, 1.0) * np.clip((1.0 - r) / 0.1, 0.0, 1.0)
    img = np.ones((W, W, 4))
    img[:, :, 3] = a
    chemin = os.path.join(ICI, "textures", TEX_ECLAT)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    nom = PREFIXE + "EclatTmp"
    im = bpy.data.images.get(nom) or bpy.data.images.new(nom, W, W, alpha=True)
    im.scale(W, W)
    im.pixels.foreach_set(img.astype("float32").ravel())
    im.filepath_raw = chemin
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)

def materiau(fam, pre):
    nom = pre + "Mat_" + fam
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    F = FAMILLES[fam]
    col = lin3(F["rgb"])
    entree = lambda n_: bsdf.inputs[n_]
    entree("Base Color").default_value = col
    entree("Roughness").default_value = 0.5
    if fam == "noel_vert":
        tex = nt.nodes.new("ShaderNodeTexImage")
        p = chemin_tex()
        nim = pre + "Tex_Sapin"
        im = bpy.data.images.get(nim)
        if im is None and os.path.exists(p):
            im = bpy.data.images.load(p)
            im.name = nim
        if im is not None:
            im.reload()
            tex.image = im
            tex.interpolation = "Linear"
            nt.links.new(tex.outputs[0], entree("Base Color"))
        entree("Roughness").default_value = 0.62
        entree("Sheen Weight").default_value = 0.4
    elif fam == "noel_rouge":
        entree("Roughness").default_value = 0.7
        entree("Sheen Weight").default_value = 1.0
        entree("Sheen Roughness").default_value = 0.35
        entree("Sheen Tint").default_value = (1.0, 0.45, 0.5, 1.0)
    elif fam in ("or", "champagne"):
        entree("Metallic").default_value = 1.0
        entree("Roughness").default_value = 0.26 if fam == "or" else 0.36
        if fam == "champagne":
            entree("Anisotropic").default_value = 0.5
    elif fam == "verre":
        entree("Transmission Weight").default_value = 1.0
        entree("Roughness").default_value = 0.04
        entree("IOR").default_value = 1.45
        entree("Base Color").default_value = (0.85, 0.92, 1.0, 1.0)
    elif fam == "ivoire":
        entree("Roughness").default_value = 0.42
    elif fam == "graphite":
        entree("Roughness").default_value = 0.42
    elif fam == "neige":
        entree("Roughness").default_value = 0.85
        entree("Subsurface Weight").default_value = 0.25
        entree("Subsurface Radius").default_value = (0.4, 0.5, 0.7)
    elif fam in ("led_chaud", "led_or"):
        entree("Emission Color").default_value = col
        entree("Emission Strength").default_value = {"led_chaud": 4.0, "led_or": 6.0}[fam]
    return m

# =====================================================================================================================
# CONSTRUCTION
# =====================================================================================================================
ETAPES = {
    "sapin": [construire_sapin],
    "lumieres": [construire_lumieres_sapin],
    "boules": [construire_boules],
    "cadeaux": [construire_cadeaux],
    "guirlandes": [construire_guirlandes, construire_rideaux],
    "couronnes": [construire_couronnes],
    "neige": [construire_neige],
}
ORDRE = ["sapin", "lumieres", "boules", "cadeaux", "guirlandes", "couronnes", "neige"]

def scene_et_collection(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene)
    if col is None:
        col = bpy.data.collections.new(nom_scene)
    if col.name not in [c.name for c in sc.collection.children]:
        sc.collection.children.link(col)
    return sc, col

def creer_objet(a, col, pre, mats):
    nom = pre + a.nom
    ob = bpy.data.objects.get(nom)
    if ob is not None:
        vieux = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if vieux is not None and vieux.users == 0:
            bpy.data.meshes.remove(vieux)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(a.V, [], [list(f) for f in a.F])
    uvl = me.uv_layers.new(name="UVMap")
    uvs = []
    for pi, poly in enumerate(me.polygons):
        u = a.UV[pi]
        for k in range(poly.loop_total):
            uvs.extend(u[k] if (u is not None and k < len(u)) else (0.5, 0.5))
    uvl.data.foreach_set("uv", uvs)
    me.polygons.foreach_set("use_smooth", [bool(x) for x in a.L])
    # normales vers l'extérieur, îlot par îlot (toutes les formes sont fermées)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    a_inverser = [f for f in bm.faces if a.D[f.index] is not None and
                  f.normal.dot(mathutils.Vector(a.D[f.index])) < 0.0]
    if a_inverser:
        bmesh.ops.reverse_faces(bm, faces=a_inverser)
    bm.to_mesh(me)
    bm.free()
    try:
        me.set_sharp_from_angle(angle=math.radians(a.angle))
    except Exception:
        pass
    me.materials.append(mats[a.fam])
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    return ob

def construire(nom_scene=SCENE, etapes=None, prefixe=PREFIXE):
    """construit les étapes demandées (toutes si None). Chaque étape refait les objets qu'elle touche à partir de
    TOUTES les étapes déjà faites (les objets sont partagés entre étapes : on reconstruit les étapes jusqu'à elle)."""
    sc, col = scene_et_collection(nom_scene)
    if not os.path.exists(chemin_tex()):
        fabriquer_texture_sapin()
    mats = {f: materiau(f, prefixe) for f in FAMILLES}
    voulues = ORDRE if etapes is None else etapes
    jusqua = max(ORDRE.index(e) for e in voulues)
    reset()
    for e in ORDRE[: jusqua + 1]:
        for fn in ETAPES[e]:
            fn()
    for a in OBJ.values():
        creer_objet(a, col, prefixe, mats)
    return {n: a.tris() for n, a in OBJ.items()}

def bilan():
    reset()
    for e in ORDRE:
        for fn in ETAPES[e]:
            fn()
    return {n: (a.fam, a.tris()) for n, a in OBJ.items()}

# =====================================================================================================================
# DONNÉES (INTERFACES §5) + EXPORT
# =====================================================================================================================
LUMIERES = [
    {"type": "PointLight", "marqueur": "Marqueur_Noel_Sapin", "couleur": [255, 196, 140], "portee": 22,
     "luminosite": 0.9},
    {"type": "PointLight", "marqueur": "Marqueur_Noel_Etoile", "couleur": [255, 222, 175], "portee": 14,
     "luminosite": 1.4},
    {"type": "PointLight", "marqueur": "Marqueur_Noel_Cadeaux", "couleur": [255, 186, 130], "portee": 11,
     "luminosite": 0.8},
]

def donnees():
    objets = {}
    for n, a in OBJ.items():
        o = {"famille": a.fam, "secteur": "Noel", "attributs": {"Secteur": "Noel"}}
        if n.startswith("Anim_Noel_Lumieres_"):
            o["attributs"]["Scintille"] = int(n[-1])
        objets[n] = o
    return {
        "piece": "Noel", "fbx": FBX_NOM,
        "note": "agent NOËL, LOBBY v5. Tout est secteur Noel (à retirer après C.NOEL.FIN). Aucun visuel n'a de "
                "collision (CanCollide = false). Collisions : repère Roblox, degrés ; cyl = Part Cylinder (axe = X "
                "du Part) donc vertical = r [0, 0, 90], s = [hauteur, diamètre, diamètre].",
        "objets": objets,
        "familles_nouvelles": {f: {"rgb": list(FAMILLES[f]["rgb"]), "materiau": FAMILLES[f]["materiau"]}
                               for f in ("neige", "led_or")},
        "familles_conseils": {f: {"rgb": list(v["rgb"]), "materiau": v["materiau"],
                                  **({"transparence": v["transparence"]} if "transparence" in v else {})}
                              for f, v in FAMILLES.items()},
        "collisions": COLLISIONS,
        "marqueurs": MARQUEURS,
        "lumieres": LUMIERES,
        "textures": {"Noel_Sapin": {"couleur": "textures/" + TEX_SAPIN}},
        "particules": {"eclat": "textures/" + TEX_ECLAT,
                       "note": "image (type Image) des éclats de LobbyNoel.lua : son id va dans IMAGES.eclat"},
        "triangles": {n: a.tris() for n, a in OBJ.items()},
    }

def exporter(dossier=ICI):
    """EN ARRIÈRE-PLAN SEULEMENT : construit tout (noms exacts, sans préfixe) dans la scène d'usine, exporte"""
    assert bpy.app.background
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    fabriquer_texture_sapin()
    fabriquer_texture_eclat()
    tris = construire(sc.name, None, "")
    col = bpy.data.collections[sc.name]
    for o in sc.objects:
        o.select_set(o.type == "MESH")
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP",
                             mesh_smooth_type="FACE")
    d = donnees()
    with open(os.path.join(dossier, JSON_NOM), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    total = sum(tris.values())
    print("EXPORT OK", len(tris), "MeshParts,", total, "triangles")
    for n, t in sorted(tris.items()):
        print("  ", n, t)

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "export" in args:
        exporter()
