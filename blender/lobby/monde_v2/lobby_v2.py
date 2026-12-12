# LOBBY v2 de « SixShot Revolvers » — plus petit, serré, FAÇON LOBBY D'ARÈNE (Blender -> FBX + données + installeur)
# Une ARÈNE RONDE à ciel ouvert (enceinte à 14 pans, ~100 studs) : au centre la PLACE RONDE (barillet de revolver
# incrusté, bord orange, étoile de shérif au moyeu, 12 apparitions), et tout autour, FACE À ELLE, chaque zone dans
# son pan de mur ; 3 GRANDS ÉCRANS penchés au-dessus de l'enceinte (Noël, passe, classé). Même DA que GRIDLOCK /
# VERTEX (sol blanc-bleu quadrillé, enceinte lavande à corniche orange, bleu et orange francs, arêtes vives) ; mêmes
# images (IDs de GRIDLOCK), les couleurs de zone sont des TEINTES de ces images (aucun envoi d'image).
#
# REPÈRE (Blender) : x = est, y = nord, z = haut ; 1 unité = 1 stud ; origine = centre de la place, dessus du sol à
# z = 0. Roblox = (x, z, -y). « cap » = direction en degrés (0 = nord, 90 = est), comme une boussole.
# Les apparitions regardent le NORD : PLAY en face (grand portail orange, titre au-dessus), RANKED à droite (grille
# fermée), l'écran de Noël à gauche au-dessus des caisses. Dans le sens des aiguilles d'une montre :
#   0 PLAY | 40 RANKED | 72 BATTLE PASS (+ socle du Wyrmfire) | 104 SHOP | 130 SETTINGS | 152-208 LEADERBOARDS
#   (5 tableaux) | 230 DAILY REWARDS | 256 INVENTORY | 302 CRATES (5 socles en arc, Noël au milieu, sapin derrière)
#
# Méthode = celle de la v1 (blender/lobby/monde/lobby.py) : pièces décrites ici (boîtes orientées, prismes,
# révolutions), visuel fusionné par famille et par secteur, collisions exactes en JSON (boîtes droites, boîtes
# tournées « boxr », cylindres). Pièges des « filets blancs » : pieds enterrés, cadres EN SAILLIE (jamais deux faces
# dans le même plan), incrustations du sol creusées dans la dalle (affleurantes).
#
# En direct (Blender du user, scène LV2_Lobby, préfixe LV2_) : exec(..., {"__name__": "direct"}) puis
#   construire("LV2_Lobby", etapes=[...], prefixe="LV2_")       (une étape courte par appel, voir ETAPES)
# En arrière-plan : blender -b --factory-startup -P lobby_v2.py -- <dossier>     (construit tout + exporte)
# Contrôles sans Blender : python -I lobby_v2_verifs.py (exécute ce fichier avec __name__ = "plan")
import json, math, os, sys

try:
    import bpy, bmesh, mathutils
except ImportError:          # contrôles automatiques hors Blender
    bpy = bmesh = mathutils = None

SCENE = "LV2_Lobby"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v2"
TEX = r"C:\Users\User\Documents\SixShots\blender\lobby\monde\textures"     # = images GRIDLOCK (lecture seule)
TAU = 2 * math.pi
TUILE_TEX = 8.0   # une texture quadrillée = 2 x 2 carreaux de 4 studs
ENTERRE = 1.0     # pied enterré des pièces posées au sol (visuel seulement)

# ---------------------------------------------------------------------------------------------------------
# FAMILLES : (image, couleur d'aperçu Blender (sRGB), teinte Roblox (SurfaceAppearance.Color)) — celles de la v1
# ---------------------------------------------------------------------------------------------------------
FAMILLES = {
    "sol":    ("Gridlock_sol.png",    (198, 216, 252), (165, 190, 255)),
    "mur":    ("Gridlock_mur.png",    (182, 202, 252), (156, 180, 255)),
    "bleu":   ("Gridlock_bleu.png",   (50, 150, 249),  (62, 130, 255)),
    "orange": ("Gridlock_orange.png", (243, 133, 24),  (255, 121, 38)),
    "blanc":  ("Gridlock_mur.png",    (240, 244, 255), (236, 240, 255)),
    "violet": ("Gridlock_bleu.png",   (124, 70, 232),  (120, 64, 240)),
    "or":     ("Gridlock_orange.png", (255, 194, 48),  (255, 188, 40)),
    "vert":   ("Gridlock_bleu.png",   (44, 200, 104),  (40, 200, 100)),
    "rose":   ("Gridlock_orange.png", (255, 84, 168),  (255, 80, 165)),
    "cyan":   ("Gridlock_bleu.png",   (26, 196, 236),  (25, 195, 235)),
    "rouge":  ("Gridlock_orange.png", (234, 50, 70),   (235, 45, 65)),
    "gris":   ("Gridlock_mur.png",    (128, 140, 170), (130, 142, 175)),
    "caisse": ("Gridlock_caisse.png", (255, 255, 255), (255, 255, 255)),
    "neon":   (None,                  (255, 255, 255), (255, 255, 255)),
}
# couleur des néons (Material Neon) selon la zone de la pièce (nom « Neon_<zone> »)
NEON = {"Jouer": (255, 168, 70), "Classe": (178, 112, 255), "Grille": (200, 150, 255), "Passe": (255, 110, 50)}
ECRAN = (24, 30, 52)       # fond des tableaux et des écrans (le pilote dessine dessus en SurfaceGui)

def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))

def cap_de(x, y):
    return math.degrees(math.atan2(x, y)) % 360

# =========================================================================================================
# PIÈCES
#   box    : b = (x0, x1, y0, y1, z0, z1) dans le repère rep = (ox, oy, angle en degrés, sens trigo) ;
#            trous (visuel + collision), creux (visuel seulement), même repère
#   prisme : polygone (u, v) extrudé de w0 à w1 dans un repère 3D (O, U, V, W) ; loops = [contour] ou [contour, trou]
#            (anneau : même nombre de sommets) ; coupes = autres prismes / boîtes à soustraire ; collisions à part
#   revol  : solide de révolution autour d'un axe vertical (profil [(r, z)] de bas en haut) ; collisions à part
#   sphere : petite sphère décorative (visuel seulement)
# =========================================================================================================
PIECES = []
COUPES_SOL = []          # contours des incrustations du sol (creusés dans la dalle)
COLLIS = []              # collisions sans visuel : (fam, zone, rep, b, trous)
REP0 = (0.0, 0.0, 0.0)
REP3_SOL = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

def boite(fam, zone, b, rep=REP0, trous=(), creux=(), visuel=False, enterre=True, secteur=None):
    p = {"t": "box", "fam": fam, "zone": zone, "b": tuple(float(v) for v in b), "rep": tuple(float(v) for v in rep),
         "trous": [tuple(float(v) for v in t) for t in trous], "creux": [tuple(float(v) for v in c) for c in creux],
         "visuel": visuel, "enterre": enterre, "secteur": secteur, "coupes": []}
    PIECES.append(p)
    return p

def colli(fam, zone, b, rep=REP0, trous=()):
    COLLIS.append((fam, zone, tuple(float(v) for v in rep), tuple(float(v) for v in b),
                   [tuple(float(v) for v in t) for t in trous]))

def prisme(fam, zone, loops, w0, w1, rep=REP3_SOL, col=(), coupes=(), secteur=None, uv="monde", centre=None, rayon=None):
    p = {"t": "prisme", "fam": fam, "zone": zone, "loops": [[tuple(map(float, q)) for q in l] for l in loops],
         "w0": float(w0), "w1": float(w1), "rep": rep, "col": list(col), "coupes": list(coupes), "visuel": True,
         "secteur": secteur, "uv": uv, "centre": centre, "rayon": rayon}
    PIECES.append(p)
    return p

def revol(fam, zone, cx, cy, profil, n=40, col=(), groupe=None, secteur=None, ferme=False):
    """pièce de révolution ; ferme = profil fermé (anneau : le dernier point rejoint le premier, pas de disque)"""
    p = {"t": "revol", "fam": fam, "zone": zone, "cx": float(cx), "cy": float(cy),
         "profil": [(float(r), float(z)) for (r, z) in profil], "n": n, "col": list(col), "groupe": groupe,
         "visuel": True, "secteur": secteur, "coupes": [], "ferme": ferme}
    PIECES.append(p)
    return p

def sphere(fam, zone, c, r, subdiv=1, secteur=None):
    p = {"t": "sphere", "fam": fam, "zone": zone, "c": tuple(map(float, c)), "r": float(r), "subdiv": subdiv,
         "col": [], "visuel": True, "secteur": secteur, "coupes": []}
    PIECES.append(p)
    return p

def incruste(fam, loops, zone="Sol"):
    """incrustation du sol : prisme de z = -1 à 0, creusé dans la dalle (affleurant), sans collision"""
    COUPES_SOL.append(loops)
    return prisme(fam, zone, loops, -1.0, 0.0)

# --- formes 2D ---
def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def cercle(cx, cy, r, n=32, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]

def chevron(cx, cy, ang, W=5.2, H=2.6, T=1.8):
    # chevron « > » qui pointe vers l'angle ang (radians, 0 = +x), centré sur (cx, cy)
    loc = [(H / 2, 0), (-H / 2, W / 2), (-H / 2 - T, W / 2), (H / 2 - T, 0), (-H / 2 - T, -W / 2), (-H / 2, -W / 2)]
    loc = [(u + T / 2, v) for (u, v) in loc]
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + u * c - v * s, cy + u * s + v * c) for (u, v) in loc]

def revolver_2d(e=1.0):
    # silhouette de revolver (profil, canon vers +u), 5,4 x 2,45 studs à l'échelle 1
    pts = [(0.00, 0.00), (0.95, 0.00), (1.05, 0.95), (1.45, 0.95), (1.55, 0.70), (2.05, 0.70), (2.10, 1.05),
           (2.35, 1.30), (3.40, 1.30), (3.40, 1.55), (5.40, 1.55), (5.40, 2.10), (3.40, 2.10), (3.40, 2.30),
           (1.95, 2.30), (1.95, 2.10), (1.10, 2.10), (0.75, 2.45), (0.45, 2.40), (0.70, 1.95), (0.55, 1.55)]
    return [(u * e, v * e) for (u, v) in pts]

def etoile_2d(r1=1.3, r2=0.55, n=5, a0=0.0):
    return [((r1 if i % 2 == 0 else r2) * math.sin(a0 + math.pi * i / n),
             (r1 if i % 2 == 0 else r2) * math.cos(a0 + math.pi * i / n)) for i in range(2 * n)]

def engrenage_2d(dents=8, ro=2.6, rr=2.0, ri=0.9):
    ext, inn = [], []
    for k in range(dents):
        t = TAU * k / dents
        for (r, da) in ((rr, -0.27), (ro, -0.17), (ro, 0.17), (rr, 0.27)):
            ext.append((r * math.cos(t + da), r * math.sin(t + da)))
            inn.append((ri * math.cos(t + da), ri * math.sin(t + da)))
    return [ext, inn]

def arche_2d(ro, ri, n=12):
    # demi-anneau (anse de cadenas) posé sur v = 0
    pts = [(ro * math.cos(math.pi * i / n), ro * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts += [(ri * math.cos(math.pi * (n - i) / n), ri * math.sin(math.pi * (n - i) / n)) for i in range(n + 1)]
    return pts

# =========================================================================================================
# L'ENCEINTE : polygone convexe de PANS (cap, apothème) — chaque zone a son pan de mur, face à la place
# =========================================================================================================
EP = 8.0          # épaisseur de l'enceinte (les niches y sont creusées)
H_MUR = 18.0      # hauteur de l'enceinte
H_CORN = 1.2      # corniche orange (en saillie de 0,4 vers la place)
SAILLIE_CORN = 0.4
D_PAN = 48.0
PANS = [(0.0, 44.0, "Jouer"), (40.0, D_PAN, "Classe"), (72.0, D_PAN, "Passe"), (104.0, D_PAN, "Boutique"),
        (130.0, D_PAN, "Reglages"), (152.0, D_PAN, "T_Classe"), (166.0, D_PAN, "T_Kills"), (180.0, D_PAN, "T_Serie"),
        (194.0, D_PAN, "T_Victoires"), (208.0, D_PAN, "T_SuiteVictoires"), (230.0, D_PAN, "Recompenses"),
        (256.0, D_PAN, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]

def intersection(p, q, dd=0.0):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    d1, d2 = d1 + dd, d2 + dd
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)

def polygone(dd=0.0):
    n = len(PANS)
    return [intersection(PANS[i][:2], PANS[(i + 1) % n][:2], dd) for i in range(n)]

COINS = polygone()        # COINS[i] = coin entre le pan i et le pan i+1 (dans le sens des aiguilles d'une montre)

class Pan:
    """repère d'un pan de mur : u = vers la droite (vu de la place), w = vers la place (> 0 devant le mur), z = haut"""
    def __init__(s, cap, d, nom=None, uL=None, uR=None):
        s.cap, s.d, s.nom = cap, d, nom
        s.n = compas(cap)                          # normale sortante (vers le mur)
        s.U = (s.n[1], -s.n[0])                    # droite
        s.F = (d * s.n[0], d * s.n[1])             # pied du pan (milieu théorique)
        s.rep = (s.F[0], s.F[1], -cap)             # repère des boîtes : x = u, y = -w
        s.uL, s.uR = uL, uR
        s.trous_col = []                           # ouvertures dans la collision de l'enceinte

    def b(s, u0, u1, w0, w1, z0, z1):
        return (u0, u1, -w1, -w0, z0, z1)

    def p(s, u, w, z=0.0):
        return (s.F[0] + u * s.U[0] - w * s.n[0], s.F[1] + u * s.U[1] - w * s.n[1], z)

    def u_de(s, x, y):
        return (x - s.F[0]) * s.U[0] + (y - s.F[1]) * s.U[1]

    def rep3(s, u, w, z):
        # repère 3D d'un objet plaqué sur le pan : U = droite, V = haut, W = vers la place
        return (s.p(u, w, z), (s.U[0], s.U[1], 0.0), (0.0, 0.0, 1.0), (-s.n[0], -s.n[1], 0.0))

    @property
    def u_mil(s):
        return (s.uL + s.uR) / 2

    @property
    def interieur(s):
        return (-s.n[0], -s.n[1])

PAN = {}
for i, (cap, d, nom) in enumerate(PANS):
    pg, pd = COINS[i - 1], COINS[i]
    pan = Pan(cap, d, nom)
    pan.uL, pan.uR = pan.u_de(*pg), pan.u_de(*pd)
    PAN[nom] = pan

COUPES_ENCEINTE = []     # boîtes (rep, b) creusées dans l'enceinte (niches, portails)

def niche(pan, u0, u1, zh, prof, w_dev=2.0):
    """ouverture creusée dans l'enceinte (et dans sa collision) : u0..u1, 0..zh, profondeur prof"""
    b = pan.b(u0, u1, -prof, w_dev, -3.0, zh)
    COUPES_ENCEINTE.append((pan.rep, b))
    pan.trous_col.append(b)
    return b

# =========================================================================================================
# PANNEAUX (enseignes, tableaux, écrans : pièces à part où le pilote dessine en SurfaceGui) ET MARQUEURS
# =========================================================================================================
PANNEAUX = {}
MARQUEURS = []

def panneau(nom, pan, u_c, z_c, larg, haut, couleur, zone, w_face=0.0, cadre="blanc", c=0.6, ep=0.6, texte=None,
            couleur_texte=(255, 255, 255), secteur=None, bord=None):
    """panneau plat plaqué sur une face verticale (plan w = w_face du pan) ; dos incrusté de 0,1 ; cadre en saillie
    de 0,3 devant le panneau. Normale = vers la place."""
    if cadre:
        boite(cadre, zone, pan.b(u_c - larg / 2 - c, u_c + larg / 2 + c, w_face - 0.1, w_face + ep + 0.2,
                                 z_c - haut / 2 - c, z_c + haut / 2 + c), rep=pan.rep,
              trous=[pan.b(u_c - larg / 2, u_c + larg / 2, w_face - 3, w_face + 3, z_c - haut / 2, z_c + haut / 2)],
              enterre=False, visuel=True, secteur=secteur)
    wc = w_face + ep / 2 - 0.1
    N = (-pan.n[0], -pan.n[1], 0.0)
    PANNEAUX[nom] = {"centre": pan.p(u_c, wc, z_c), "larg": larg, "haut": haut, "ep": ep, "normale": N,
                     "droite": (pan.U[0], pan.U[1], 0.0), "haut_v": (0.0, 0.0, 1.0), "couleur": couleur,
                     "zone": zone, "texte": texte, "couleur_texte": couleur_texte, "bord": bord or cadre}

def ecran(nom, cap, z_c, couleur_bord, zone_bord, texte, larg=20.0, haut=11.25, c=1.2, incl=12.0, w_s=-1.6, d=50.0,
          secteur="Haut"):
    """GRAND ÉCRAN 16:9 en hauteur, au-dessus de l'enceinte, penché vers la place (incl degrés vers le bas), bord épais
    coloré, monté devant un panneau-support vertical posé sur l'enceinte. Le pilote dessine sur Ecran_<nom>."""
    pan = Pan(cap, d)
    a = math.radians(incl)
    Wh = (-pan.n[0], -pan.n[1], 0.0)
    R = (pan.U[0], pan.U[1], 0.0)
    Up = (math.sin(a) * Wh[0], math.sin(a) * Wh[1], math.cos(a))
    N = (math.cos(a) * Wh[0], math.cos(a) * Wh[1], -math.sin(a))
    O = pan.p(0.0, w_s, z_c)                       # centre de la face avant de l'écran
    ep = 0.9
    C = tuple(O[i] - N[i] * ep / 2 for i in range(3))
    # bord épais : anneau rectangulaire en saillie de 0,35 devant l'écran, 1,0 derrière
    L2, H2 = larg / 2, haut / 2
    prisme(zone_bord, "Ecrans", [[(-L2 - c, -H2 - c), (L2 + c, -H2 - c), (L2 + c, H2 + c), (-L2 - c, H2 + c)],
                                 [(-L2, -H2), (L2, -H2), (L2, H2), (-L2, H2)]], -1.0, 0.35, rep=(O, R, Up, N),
           secteur=secteur)
    # support : panneau vertical posé sur l'enceinte, juste derrière le bas de l'écran (l'écran s'y appuie)
    bas_arr = -math.sin(a) * (H2 + c) - math.cos(a) * 1.0 + w_s       # w du coin arrière bas de l'écran
    wf = bas_arr + 0.45
    zb = z_c - math.cos(a) * (H2 + c)
    boite("bleu", "Ecrans", pan.b(-L2 - c + 0.6, L2 + c - 0.6, wf - 1.8, wf, H_MUR + H_CORN - 0.2, zb + 6.0),
          rep=pan.rep, visuel=True, enterre=False, secteur=secteur)
    boite("orange", "Ecrans", pan.b(-L2 - c + 0.4, L2 + c - 0.4, wf - 2.0, wf + 0.2, zb + 6.0, zb + 6.6),
          rep=pan.rep, visuel=True, enterre=False, secteur=secteur)
    PANNEAUX[nom] = {"centre": C, "larg": larg, "haut": haut, "ep": ep, "normale": N, "droite": R, "haut_v": Up,
                     "couleur": ECRAN, "zone": "Ecrans", "texte": texte, "couleur_texte": (255, 255, 255),
                     "bord": zone_bord, "couleur_bord": couleur_bord}
    return pan

def marqueur(nom, pos, regard=None, taille=(1.0, 1.0, 1.0), rotY=None, **attrs):
    """marqueur = Part invisible créée par l'installeur : pos = CENTRE de la Part (repère Blender), regard = direction
    (x, y) ou (x, y, z) de son LookVector, taille = Size Roblox (X, Y, Z) ; rotY (degrés) pour les caisses de décor"""
    MARQUEURS.append({"nom": nom, "pos": tuple(float(v) for v in pos),
                      "regard": None if regard is None else tuple(float(v) for v in regard),
                      "taille": tuple(float(v) for v in taille), "rotY": rotY, "attrs": attrs})

def cadre_saillie(fam, zone, pan, u0, u1, zh, c, w_av, z_bas=0.0, secteur=None, inset=0.2):
    """cadre en U (2 montants + linteau) EN SAILLIE devant le pan (de w = -0,2 à w_av), autour d'une ouverture u0..u1 x
    z_bas..zh ; le cadre déborde de 0,2 dans l'ouverture (aucune face dans le plan des parois de la niche)"""
    return boite(fam, zone, pan.b(u0 - c, u1 + c, -0.2, w_av, z_bas, zh + c), rep=pan.rep,
                 trous=[pan.b(u0 + inset, u1 - inset, -1.0, w_av + 1.0, -3.0, zh - inset)], secteur=secteur)

# =========================================================================================================
# LE PLAN
# =========================================================================================================
# --- sol (une dalle polygonale ; les incrustations y sont creusées) et enceinte (prisme annulaire lavande) ---
POLY_EXT = polygone(EP)
POLY_CORN = polygone(-SAILLIE_CORN)
SOL = prisme("sol", "Sol", [polygone(EP - 0.3)], -2.0, 0.0)      # bord caché dans le pied de l'enceinte
SOL["sol"] = True
xs_ext = [p[0] for p in POLY_EXT]
ys_ext = [p[1] for p in POLY_EXT]
colli("sol", "Sol", (min(xs_ext), max(xs_ext), min(ys_ext), max(ys_ext), -2.0, 0.0))
ENCEINTE = prisme("mur", "Enceinte", [POLY_EXT, COINS], -1.0, H_MUR)
CORNICHE = prisme("orange", "Enceinte", [POLY_EXT, POLY_CORN], H_MUR, H_MUR + H_CORN)
# plinthe bleue au pied de toute l'enceinte (en saillie de 0,35, creusée aux niches ; sa collision est dans celle de
# l'enceinte) et pilastres bleus aux coins libres (en saillie de 0,7, chapiteau orange)
H_PLINTHE, SAILLIE_PLINTHE = 2.2, 0.35
PLINTHE = prisme("bleu", "Enceinte", [polygone(1.0), polygone(-SAILLIE_PLINTHE)], -1.0, H_PLINTHE)
PLINTHE["coupes_enceinte"] = True
COINS_PILASTRES = [0, 1, 2, 3, 4, 9, 10]
PIL_L, PIL_AV, PIL_AR = 2.0, 0.7, 2.0
def pilastre(i):
    cx, cy = COINS[i]
    n1 = compas(PANS[i][0])
    n2 = compas(PANS[(i + 1) % len(PANS)][0])
    bx, by = -(n1[0] + n2[0]), -(n1[1] + n2[1])
    L = math.hypot(bx, by)
    bx, by = bx / L, by / L                                   # bissectrice, vers la place
    tx, ty = by, -bx
    a = math.degrees(math.atan2(ty, tx))
    w_c = (PIL_AV - PIL_AR) / 2
    rep = (cx + bx * w_c, cy + by * w_c, a)                    # x local = t, y local = b
    boite("bleu", "Enceinte", (-PIL_L / 2, PIL_L / 2, -(PIL_AV + PIL_AR) / 2, (PIL_AV + PIL_AR) / 2, 0.0, H_MUR - 0.5),
          rep=rep)
    # chapiteau : entre dans la corniche (dessus à 18,6, au-dessus du bas de la corniche : aucune face commune)
    boite("orange", "Enceinte", (-PIL_L / 2 - 0.3, PIL_L / 2 + 0.3, -(PIL_AV + PIL_AR) / 2 + 0.3, (PIL_AV + PIL_AR) / 2 + 0.3,
                                 H_MUR - 1.6, H_MUR + 0.6), rep=rep, visuel=True, enterre=False)
for i in COINS_PILASTRES:
    pilastre(i)

# ---------------------------------------------------------------------------------------------------------
# NORD (cap 0) : la PORTE DE L'ARÈNE — tour bleue, grand portail PLAY orange (néon), enseigne PLAY, TITRE au-dessus
# ---------------------------------------------------------------------------------------------------------
PJ = PAN["Jouer"]                      # façade y = 44
LT, HT = 16.0, 34.0                    # demi-largeur et hauteur de la tour
LP, HP, PROF_P = 8.0, 15.0, 7.0        # demi-largeur, hauteur et profondeur du passage PLAY
b_niche_p = niche(PJ, -LP - 0.5, LP + 0.5, HP + 0.5, PROF_P + 0.5)   # plus grande : ses faces restent cachées dans la tour
TOUR = boite("bleu", "Jouer", PJ.b(-LT, LT, -16.0, 1.0, 0.0, HT), rep=PJ.rep,
             trous=[PJ.b(-LP, LP, -PROF_P, 2.0, -3.0, HP)])
boite("orange", "Jouer", PJ.b(-LT - 0.4, LT + 0.4, -16.4, 1.4, HT, HT + 1.4), rep=PJ.rep, enterre=False)
boite("neon", "Jouer", PJ.b(-LP, LP, -PROF_P - 0.1, -PROF_P + 0.6, 0.0, HP), rep=PJ.rep, visuel=True, enterre=False)
cadre_saillie("orange", "Jouer", PJ, -LP, LP, HP, 2.4, 1.8)
# voûte blanche en anse de panier dans le haut du passage (porte d'arène) ; au-dessus des têtes (bas à 9,5) : visuel
H_VOUTE = 5.5
VOUTE = [(-LP - 0.1, HP + 0.1), (-LP - 0.1, HP - H_VOUTE)]
VOUTE += [(LP * math.cos(math.pi * (1 - i / 32)), HP - H_VOUTE + (H_VOUTE - 0.25) * math.sin(math.pi * i / 32))
          for i in range(1, 32)]
VOUTE += [(LP + 0.1, HP - H_VOUTE), (LP + 0.1, HP + 0.1)]
prisme("blanc", "Jouer", [VOUTE], -PROF_P + 0.7, 1.7, rep=PJ.rep3(0.0, 0.0, 0.0))
# bandeaux blancs verticaux de part et d'autre du portail (dos incrusté de 0,1 dans la tour)
for s in (-1, 1):
    boite("blanc", "Jouer", PJ.b(s * 12.6 - 1.0, s * 12.6 + 1.0, 0.9, 1.5, 0.0, 17.4), rep=PJ.rep, visuel=True)
panneau("Enseigne_Jouer", PJ, 0.0, 20.7, 16.0, 4.4, (255, 121, 38), "Jouer", w_face=1.0, cadre="orange", c=0.6,
        texte="PLAY")
panneau("Enseigne_Titre", PJ, 0.0, 28.4, 28.0, 6.6, (255, 202, 24), "Jouer", w_face=1.0, cadre="orange", c=0.9,
        texte="SIXSHOT REVOLVERS", couleur_texte=(255, 202, 24))
# tapis orange bordé de blanc, du fond du passage jusque devant la tour
Y_TAPIS = PJ.d - 7.0
incruste("orange", [rect(-6.0, 6.0, Y_TAPIS, PJ.d + PROF_P - 0.7)], zone="Jouer")
incruste("blanc", [[(-6.8, Y_TAPIS - 2.0), (6.8, Y_TAPIS - 2.0), (6.8, PJ.d + PROF_P - 0.7), (6.0, PJ.d + PROF_P - 0.7),
                    (6.0, Y_TAPIS), (-6.0, Y_TAPIS), (-6.0, PJ.d + PROF_P - 0.7), (-6.8, PJ.d + PROF_P - 0.7)]], zone="Jouer")
marqueur("Marqueur_Zone_Jouer", PJ.p(0.0, 1.0, 0.0), PJ.n)
marqueur("Portail_Jouer", PJ.p(0.0, -0.5, 4.0), PJ.n, taille=(15.0, 8.0, 3.0))

# ---------------------------------------------------------------------------------------------------------
# NORD-EST (cap 40) : RANKED — portail violet + or, FERMÉ : rideau lumineux violet, grille d'or et cadenas
# (secteur « Grille » : le pilote retire visuel + collision de ce secteur pour l'ouvrir)
# ---------------------------------------------------------------------------------------------------------
PC = PAN["Classe"]
UC = PC.u_mil
LR, HR, PROF_R = 4.5, 11.0, 6.0
niche(PC, UC - LR, UC + LR, HR, PROF_R)
boite("neon", "Classe", PC.b(UC - LR, UC + LR, -PROF_R - 0.1, -PROF_R + 0.5, 0.0, HR), rep=PC.rep, visuel=True,
      enterre=False)
cadre_saillie("or", "Classe", PC, UC - 6.3, UC + 6.3, 12.8, 1.0, 0.5, inset=0.0)
cadre_saillie("violet", "Classe", PC, UC - LR, UC + LR, HR, 1.8, 0.9)
# rideau lumineux (néon violet clair) juste derrière le seuil, barreaux d'or devant, 2 traverses, cadenas
boite("neon", "Grille", PC.b(UC - LR, UC + LR, -0.75, -0.35, 0.0, HR), rep=PC.rep, visuel=True, enterre=False,
      secteur="Grille")
for k in range(-2, 3):
    boite("or", "Grille", PC.b(UC + 1.5 * k - 0.22, UC + 1.5 * k + 0.22, -0.1, 0.34, 0.0, HR - 0.2 + 0.3), rep=PC.rep,
          visuel=True, secteur="Grille")
for zz in (3.6, 7.6):
    boite("or", "Grille", PC.b(UC - LR, UC + LR, -0.16, 0.4, zz - 0.25, zz + 0.25), rep=PC.rep, visuel=True,
          enterre=False, secteur="Grille")
boite("or", "Grille", PC.b(UC - 1.3, UC + 1.3, 0.3, 1.1, 4.4, 6.5), rep=PC.rep, visuel=True, enterre=False,
      secteur="Grille")
prisme("or", "Grille", [arche_2d(1.0, 0.55)], -0.15, 0.15, rep=PC.rep3(UC, 0.7, 6.4), secteur="Grille")
colli("or", "Grille", PC.b(UC - LR, UC + LR, -0.75, 1.1, 0.0, HR), rep=PC.rep)
panneau("Enseigne_Classe", PC, UC, 15.85, 12.0, 2.8, (120, 64, 240), "Classe", cadre="or", c=0.5, texte="RANKED",
        couleur_texte=(255, 202, 24))
# tapis violet bordé d'or devant la grille
incruste("violet", [[PC.p(UC + a, b)[:2] for (a, b) in ((-3.4, 1.2), (3.4, 1.2), (3.4, 6.0), (-3.4, 6.0))]],
         zone="Classe")
incruste("or", [[PC.p(UC + a, b)[:2] for (a, b) in ((-4.2, 1.2), (-3.4, 1.2), (-3.4, 6.0), (3.4, 6.0), (3.4, 1.2),
                                                    (4.2, 1.2), (4.2, 6.8), (-4.2, 6.8))]], zone="Classe")
marqueur("Marqueur_Zone_Classe", PC.p(UC, 3.4, 0.0), PC.n)
marqueur("Portail_Classe", PC.p(UC, -2.25, 4.0), PC.n, taille=(9.0, 8.0, 3.0))

# ---------------------------------------------------------------------------------------------------------
# EST-NORD-EST (cap 72) : BATTLE PASS — tableau des paliers (paysage) + socle vitrine du WYRMFIRE devant
# ---------------------------------------------------------------------------------------------------------
PP = PAN["Passe"]
UP_ = PP.u_mil
panneau("Tableau_Passe", PP, UP_, 7.6, 18.0, 10.0, ECRAN, "Passe", cadre="cyan", c=1.0, texte="BATTLE PASS TIERS")
panneau("Enseigne_Passe", PP, UP_, 15.9, 14.0, 3.0, (25, 195, 235), "Passe", cadre="cyan", c=0.5, texte="BATTLE PASS")
WX, WY, _ = PP.p(UP_, 8.0)
revol("orange", "Passe", WX, WY, [(0, -1.0), (2.8, -1.0), (2.8, 0.6), (0, 0.6)], n=40, groupe="wyrm",
      col=[("cyl", (WX, WY, 2.8, 0.0, 7.2))])        # jusqu'au-dessus du revolver exposé
revol("blanc", "Passe", WX, WY, [(0, 0.5), (1.8, 0.5), (1.8, 2.9), (0, 2.9)], n=40, groupe="wyrm")
revol("neon", "Passe", WX, WY, [(0, 1.4), (1.92, 1.4), (1.92, 1.8), (0, 1.8)], n=40, groupe="wyrm")
revol("or", "Passe", WX, WY, [(0, 2.8), (2.4, 2.8), (2.4, 3.4), (0, 3.4)], n=40, groupe="wyrm")
marqueur("Socle_Wyrmfire", (WX, WY, 5.4), PP.interieur)
marqueur("Marqueur_Zone_Passe", PP.p(UP_, 13.0, 0.0), PP.n)

# ---------------------------------------------------------------------------------------------------------
# EST-SUD-EST (cap 104) : SHOP — niche encadrée de rose, comptoir rose, étagères, auvent rayé
# ---------------------------------------------------------------------------------------------------------
PB = PAN["Boutique"]
UB = PB.u_mil
LB_, HB_, PROF_B = 7.0, 9.4, 7.2
niche(PB, UB - LB_, UB + LB_, HB_, PROF_B)
cadre_saillie("rose", "Boutique", PB, UB - LB_, UB + LB_, HB_, 1.4, 0.6)
boite("rose", "Boutique", PB.b(UB - LB_ - 0.2, UB + LB_ + 0.2, -2.6, 1.8, 0.0, 3.4), rep=PB.rep)      # comptoir
boite("blanc", "Boutique", PB.b(UB - LB_ - 0.2, UB + LB_ + 0.2, -2.6, 2.0, 3.4, 3.9), rep=PB.rep, enterre=False)
colli("blanc", "Boutique", PB.b(UB - LB_, UB + LB_, -2.6, 2.0, 3.9, HB_), rep=PB.rep)   # on ne monte pas sur le comptoir
for zz in (5.4, 7.6):
    boite("blanc", "Boutique", PB.b(UB - LB_ - 0.1, UB + LB_ + 0.1, -PROF_B - 0.1, -PROF_B + 1.2, zz, zz + 0.35),
          rep=PB.rep, visuel=True, enterre=False)
# marchandises : paquets sur les étagères, piles de pièces d'or
for k, (uu, ff) in enumerate(((-5.2, "rose"), (-2.6, "cyan"), (2.6, "or"), (5.2, "cyan"))):
    for zz, sgn in ((5.4, 1), (7.6, -1)):
        u1 = UB + uu * sgn
        if zz > 7 and abs(uu) < 3:
            continue                     # place des 2 petites caisses de décor sur l'étagère du haut
        boite(ff if zz < 7 else ("or" if ff in ("rose", "cyan") else "rose"), "Boutique",
              PB.b(u1 - 0.7, u1 + 0.7, -PROF_B + 0.1, -PROF_B + 1.1, zz + 0.35, zz + 1.6), rep=PB.rep, visuel=True,
              enterre=False)
for k, uu in enumerate((-4.6, 0.0, 4.4)):
    cx, cy, _ = PB.p(UB + uu, 0.6)
    revol("or", "Boutique", cx, cy, [(0, 3.85), (0.7, 3.85), (0.7, 4.5 + 0.35 * (k % 2)), (0, 4.5 + 0.35 * (k % 2))],
          n=16)
# auvent rayé rose / blanc (7 bandes) et lambrequin
NB = 7
LA = (2 * (LB_ + 1.4)) / NB
for i in range(NB):
    f = "rose" if i % 2 == 0 else "blanc"
    u0 = UB - LB_ - 1.4 + LA * i
    boite(f, "Boutique", PB.b(u0, u0 + LA, -0.1, 4.6, 11.2, 11.9), rep=PB.rep, visuel=True, enterre=False)
    boite(f, "Boutique", PB.b(u0, u0 + LA, 4.0, 4.6, 10.4, 11.2), rep=PB.rep, visuel=True, enterre=False)
panneau("Enseigne_Boutique", PB, UB, 15.6, 13.0, 3.0, (255, 80, 165), "Boutique", cadre="rose", c=0.5, texte="SHOP")
marqueur("Marqueur_Zone_Boutique", PB.p(UB, 5.0, 0.0), PB.n)

# ---------------------------------------------------------------------------------------------------------
# SUD-EST (cap 130) : SETTINGS — borne grise collée au mur, écran cyan, grand engrenage blanc au-dessus
# ---------------------------------------------------------------------------------------------------------
PR = PAN["Reglages"]
UR = PR.u_mil
boite("gris", "Reglages", PR.b(UR - 1.6, UR + 1.6, -0.2, 2.2, 0.0, 5.4), rep=PR.rep)
boite("cyan", "Reglages", PR.b(UR - 1.1, UR + 1.1, 2.2, 2.36, 2.6, 4.6), rep=PR.rep, visuel=True, enterre=False)
boite("blanc", "Reglages", PR.b(UR - 1.8, UR + 1.8, -0.2, 2.5, 5.4, 5.8), rep=PR.rep, enterre=False)
prisme("blanc", "Reglages", engrenage_2d(dents=8, ro=2.8, rr=2.15, ri=0.95), -0.1, 0.6, rep=PR.rep3(UR, 0.0, 9.4))
panneau("Enseigne_Reglages", PR, UR, 14.2, 10.0, 2.6, (130, 142, 175), "Reglages", cadre="gris", c=0.5,
        texte="SETTINGS")
marqueur("Marqueur_Zone_Reglages", PR.p(UR, 5.4, 0.0), PR.n)

# ---------------------------------------------------------------------------------------------------------
# SUD (caps 152 à 208) : LEADERBOARDS — 5 tableaux portrait (10 x 16, cadres or), un par pan, enseigne sur un
# fronton au-dessus du pan central ; de gauche à droite vu de la place : RANK, KILLS, STREAK, WINS, WIN STREAK
# ---------------------------------------------------------------------------------------------------------
TABLEAUX = ["Classe", "Kills", "Serie", "Victoires", "SuiteVictoires"]
TITRES = {"Classe": "TOP RANK", "Kills": "TOP KILLS", "Serie": "TOP STREAK", "Victoires": "TOP WINS",
          "SuiteVictoires": "TOP WIN STREAK"}
for nom in TABLEAUX:
    pt = PAN["T_" + nom]
    panneau("Tableau_" + nom, pt, 0.0, 9.4, 10.0, 16.0, ECRAN, "Classements", cadre="or", c=0.5, texte=TITRES[nom])
PS = PAN["T_Serie"]
boite("blanc", "Classements", PS.b(-12.6, 12.6, -5.0, -1.6, H_MUR + H_CORN - 0.2, 25.6), rep=PS.rep, visuel=True,
      enterre=False)
boite("or", "Classements", PS.b(-12.9, 12.9, -5.3, -1.3, 25.6, 26.4), rep=PS.rep, visuel=True, enterre=False)
panneau("Enseigne_Classements", PS, 0.0, 22.4, 22.0, 4.2, (255, 188, 40), "Classements", w_face=-1.6, cadre="or",
        c=0.6, texte="LEADERBOARDS")
for s in (-1, 1):            # coupes d'or posées sur le fronton
    cx, cy, _ = PS.p(s * 9.6, -3.3)
    revol("or", "Classements", cx, cy, [(0, 26.3), (1.1, 26.3), (1.1, 26.7), (0.35, 26.9), (0.35, 27.8), (1.3, 28.3),
                                         (1.5, 30.0), (0, 30.0)], n=24)
marqueur("Marqueur_Zone_Classements", PS.p(0.0, 9.0, 0.0), PS.n)

# ---------------------------------------------------------------------------------------------------------
# SUD-OUEST (cap 230) : DAILY REWARDS — kiosque à cadeaux collé au mur (comptoir rouge, toit rayé, cadeaux)
# ---------------------------------------------------------------------------------------------------------
PK = PAN["Recompenses"]
UK = PK.u_mil
boite("rouge", "Recompenses", PK.b(UK - 4.5, UK + 4.5, -0.2, 3.6, 0.0, 3.2), rep=PK.rep)
boite("blanc", "Recompenses", PK.b(UK - 4.5, UK + 4.5, -0.2, 3.8, 3.2, 3.7), rep=PK.rep, enterre=False)
colli("blanc", "Recompenses", PK.b(UK - 4.5, UK + 4.5, -0.2, 3.8, 3.7, 10.2), rep=PK.rep)  # ni sur le comptoir
for s in (-1, 1):
    boite("or", "Recompenses", PK.b(UK + s * 4.1 - 0.4, UK + s * 4.1 + 0.4, 2.8, 3.6, 3.7, 9.4), rep=PK.rep,
          enterre=False)
NK = 5
for i in range(NK):
    u0 = UK - 5.0 + 2.0 * i
    boite("rouge" if i % 2 == 0 else "blanc", "Recompenses", PK.b(u0, u0 + 2.0, -0.2, 4.8, 9.4, 10.2), rep=PK.rep,
          enterre=False)
def cadeau(pan, zone, u, w, z, s, h, fam, ruban, secteur=None, colli_=False):
    boite(fam, zone, pan.b(u - s / 2, u + s / 2, w - s / 2, w + s / 2, z, z + h), rep=pan.rep, visuel=not colli_,
          enterre=False, secteur=secteur)
    boite(ruban, zone, pan.b(u - s / 2 - 0.05, u + s / 2 + 0.05, w - 0.3, w + 0.3, z, z + h + 0.05), rep=pan.rep,
          visuel=True, enterre=False, secteur=secteur)
    boite(ruban, zone, pan.b(u - 0.3, u + 0.3, w - s / 2 - 0.05, w + s / 2 + 0.05, z, z + h + 0.08), rep=pan.rep,
          visuel=True, enterre=False, secteur=secteur)
cadeau(PK, "Recompenses", UK - 3.0, 1.6, 10.2, 2.4, 2.0, "vert", "or")
cadeau(PK, "Recompenses", UK + 3.0, 1.4, 10.2, 2.0, 2.6, "cyan", "blanc")
cadeau(PK, "Recompenses", UK + 1.6, 1.6, 3.7, 1.4, 1.3, "violet", "or")
cadeau(PK, "Recompenses", UK - 1.8, 1.6, 3.7, 1.6, 1.1, "or", "rouge")
panneau("Enseigne_Recompenses", PK, UK, 14.3, 12.0, 2.8, (235, 45, 65), "Recompenses", cadre="rouge", c=0.5,
        texte="DAILY REWARDS")
marqueur("Marqueur_Zone_Recompenses", PK.p(UK, 6.2, 0.0), PK.n)

# ---------------------------------------------------------------------------------------------------------
# OUEST (cap 256) : INVENTORY — armurerie : niche encadrée de bleu, râtelier de 6 revolvers, casiers, présentoir
# ---------------------------------------------------------------------------------------------------------
PI = PAN["Inventaire"]
UI = -2.0
LI, HI, PROF_I = 7.0, 10.0, 7.2
niche(PI, UI - LI, UI + LI, HI, PROF_I)
cadre_saillie("bleu", "Inventaire", PI, UI - LI, UI + LI, HI, 1.4, 0.6)
boite("blanc", "Inventaire", PI.b(UI - 4.8, UI + 4.8, -PROF_I - 0.1, -PROF_I + 0.4, 1.6, 8.8), rep=PI.rep,
      visuel=True, enterre=False)
for (fam, uu, zz) in (("orange", -4.5, 6.6), ("cyan", 0.2, 6.6), ("violet", -4.5, 4.4),
                      ("or", 0.2, 4.4), ("rouge", -4.5, 2.2), ("vert", 0.2, 2.2)):
    prisme(fam, "Inventaire", [revolver_2d(0.8)], -0.05, 0.35, rep=PI.rep3(UI + uu, -PROF_I + 0.4, zz))
for s_ in (-1, 1):           # casiers contre les côtés de la niche (rainures entre les portes)
    if s_ < 0:
        u0, u1, face = UI - LI - 0.1, UI - 5.3, UI - 5.3
        cu = (face - 0.1, face + 1.0)
    else:
        u0, u1, face = UI + 5.3, UI + LI + 0.1, UI + 5.3
        cu = (face - 1.0, face + 0.1)
    creux = [PI.b(cu[0], cu[1], ww - 0.07, ww + 0.07, 0.4, 8.2) for ww in (-4.9, -2.5)]
    # jusqu'au cadre (w = -0,1 : la collision touche celle du cadre, aucun recoin entre les deux)
    boite("bleu", "Inventaire", PI.b(u0, u1, -PROF_I - 0.1, -0.1, 0.0, 8.6), rep=PI.rep, creux=creux)
PX, PY, _ = PI.p(UI, 7.6)
revol("cyan", "Inventaire", PX, PY, [(0, -1.0), (2.4, -1.0), (2.4, 0.5), (0, 0.5)], groupe="presentoir",
      col=[("cyl", (PX, PY, 2.4, 0.0, 7.2))])        # jusqu'au-dessus de l'arme exposée
revol("blanc", "Inventaire", PX, PY, [(0, 0.4), (1.8, 0.4), (1.8, 3.0), (0, 3.0)], groupe="presentoir")
revol("cyan", "Inventaire", PX, PY, [(0, 2.9), (2.2, 2.9), (2.2, 3.4), (0, 3.4)], groupe="presentoir")
PRESENTOIR = ((PX, PY, 5.4), PI.interieur)
panneau("Enseigne_Inventaire", PI, UI, 14.4, 13.0, 3.0, (62, 130, 255), "Inventaire", cadre="bleu", c=0.5,
        texte="INVENTORY")
marqueur("Marqueur_Zone_Inventaire", PI.p(UI, 12.2, 0.0), PI.n)

# ---------------------------------------------------------------------------------------------------------
# NORD-OUEST (cap 302, coin entre les pans 290 et 314) : CRATES — 5 socles en arc face à la place, celui de NOËL au
# milieu (plus haut, neige, guirlande), le SAPIN dans le coin derrière lui (sa collision touche le socle et les
# deux murs : aucun recoin), 2 piles de caisses de décor contre les murs
# ---------------------------------------------------------------------------------------------------------
B0 = 302.0
R_SOC, R_NOEL, R_SAPIN = 38.5, 35.0, 45.3
TH1, TH2 = 18.5, 34.7
SOCLES = [("Starter", B0 - TH2, "vert"), ("Outlaw", B0 - TH1, "bleu"), ("Noel", B0, "rouge"),
          ("Bounty", B0 + TH1, "violet"), ("Vault", B0 + TH2, "orange")]
SOCLE_POS = {}
for nom, cap, fam in SOCLES:
    dx, dy = compas(cap)
    R = R_NOEL if nom == "Noel" else R_SOC
    cx, cy = R * dx, R * dy
    SOCLE_POS[nom] = (cx, cy)
    if nom == "Noel":
        continue
    revol(fam, "Caisses", cx, cy, [(0, -1.0), (3.2, -1.0), (3.2, 0.6), (0, 0.6)], n=40, groupe="socle_" + nom,
          col=[("cyl", (cx, cy, 3.2, 0.0, 3.2 + 3.4))])   # socle + caisse posée dessus
    revol("blanc", "Caisses", cx, cy, [(0, 0.5), (2.6, 0.5), (2.6, 2.7), (0, 2.7)], n=40, groupe="socle_" + nom)
    revol(fam, "Caisses", cx, cy, [(0, 2.6), (3.0, 2.6), (3.0, 3.2), (0, 3.2)], n=40, groupe="socle_" + nom)
    marqueur("Socle_Caisse_" + nom, (cx, cy, 3.2), (-dx, -dy), Caisse=nom)
# socle de Noël : base enneigée, tambour rouge (guirlande d'ampoules), fût blanc, plateau or
NX, NY = SOCLE_POS["Noel"]
dxn, dyn = compas(B0)
revol("blanc", "Noel", NX, NY, [(0, -1.0), (4.6, -1.0), (4.6, 0.3), (4.35, 0.62), (4.0, 0.8), (0, 0.8)], n=48,
      groupe="socle_Noel", col=[("cyl", (NX, NY, 4.6, 0.0, 0.8))], secteur="Noel")
revol("rouge", "Noel", NX, NY, [(0, 0.7), (4.0, 0.7), (4.0, 1.7), (0, 1.7)], n=48, groupe="socle_Noel",
      col=[("cyl", (NX, NY, 4.0, 0.8, 3.8 + 4.9))], secteur="Noel")
revol("blanc", "Noel", NX, NY, [(0, 1.6), (3.4, 1.6), (3.4, 3.2), (0, 3.2)], n=48, groupe="socle_Noel", secteur="Noel")
revol("or", "Noel", NX, NY, [(0, 3.1), (3.9, 3.1), (3.9, 3.8), (0, 3.8)], n=48, groupe="socle_Noel", secteur="Noel")
for i in range(16):
    a = TAU * i / 16
    sphere(("rouge", "or", "vert", "blanc")[i % 4], "Noel", (NX + 4.02 * math.cos(a), NY + 4.02 * math.sin(a), 1.2),
           0.3, secteur="Noel")
marqueur("Socle_Caisse_Noel", (NX, NY, 3.8), (-dxn, -dyn), Caisse="Noel")
# sapin de Noël (pot rouge, 3 étages, étoile d'or, boules), cadeaux sous les branches ; collision ronde r 6
TX, TY = R_SAPIN * dxn, R_SAPIN * dyn
R_COL_SAPIN = 6.4
revol("rouge", "Noel", TX, TY, [(0, -1.0), (2.4, -1.0), (2.4, 1.6), (2.7, 1.6), (2.7, 2.3), (0, 2.3)], n=32,
      groupe="sapin", col=[("cyl", (TX, TY, R_COL_SAPIN, 0.0, 17.0))], secteur="Noel")
for (rb, z0, z1) in ((6.0, 2.2, 9.0), (4.7, 7.0, 12.8), (3.3, 10.8, 16.0)):
    revol("vert", "Noel", TX, TY, [(0, z0), (rb, z0), (rb * 0.16, z1), (0, z1)], n=32, groupe="sapin", secteur="Noel")
PN = Pan(B0, R_SAPIN)
prisme("or", "Noel", [etoile_2d(1.6, 0.66)], -0.3, 0.3, rep=((TX, TY, 17.1), PN.rep3(0, 0, 0)[1], (0, 0, 1),
                                                              PN.rep3(0, 0, 0)[3]), secteur="Noel")
for i in range(18):
    a = TAU * i / 18 * 2.35 + 0.4
    h = 3.4 + 0.7 * i
    rr = max(6.0 * (1 - (h - 2.2) / 13.8) + 0.2, 1.0)
    sphere(("rouge", "or", "blanc", "or")[i % 4], "Noel", (TX + rr * math.cos(a), TY + rr * math.sin(a), h), 0.45,
           secteur="Noel")
for (gu, gw, gs, gh, gf, gr) in ((-3.6, 1.2, 2.2, 1.8, "rouge", "or"), (3.4, 1.4, 2.0, 1.6, "vert", "rouge"),
                                 (0.2, 3.7, 1.8, 1.4, "blanc", "rouge"), (-1.4, -3.9, 2.0, 2.0, "or", "rouge")):
    cadeau(PN, "Noel", gu, gw, 0.0, gs, gh, gf, gr, secteur="Noel")
# neige au sol (plaques plates de 0,12, sans collision) autour du socle et du sapin
for (u, w, r, h) in ((0.0, 6.5, 7.6, 0.12), (-5.0, 12.5, 3.2, 0.10), (5.4, 11.8, 2.6, 0.14)):
    cx, cy, _ = Pan(B0, R_SAPIN).p(u, w)
    prisme("blanc", "Noel", [cercle(cx, cy, r, 40)], 0.0, h, secteur="Noel")
# piles de caisses de décor contre les murs (entre les socles), avec leur collision
CAISSE_L, CAISSE_H, CAISSE_P = 4.5, 3.3, 3.6
DECO = []
# chaque pile est calée dans un coin de l'enceinte (angle intérieur > 90° : la caisse y entre sans toucher le mur
# voisin) ; sa collision déborde dans le coin (aucun recoin)
PILES = [(PAN["Caisses_O"], -1, ["Starter", "Outlaw"]), (PAN["Caisses_N"], 1, ["Bounty", "Starter"])]
for k, (pan, cote, types) in enumerate(PILES, 1):
    bord = pan.uL if cote < 0 else pan.uR
    ux = bord - cote * (CAISSE_L / 2 + 0.15)
    for n, t in enumerate(types):
        tourne = 7 if n % 2 else 0
        cx, cy, _ = pan.p(ux - cote * (0.3 if tourne else 0.0), CAISSE_P / 2 + (0.75 if tourne else 0.45))
        DECO.append({"pos": (cx, cy, CAISSE_H * n), "rot": (-pan.cap + 180 + tourne) % 360, "type": t,
                     "pile": k, "niveau": n})
    u_a, u_b = sorted((bord + cote * 0.6, ux - cote * (CAISSE_L / 2 + 0.6)))
    colli("caisse", "Caisses", pan.b(u_a, u_b, -0.2, CAISSE_P + 1.1, 0.0, CAISSE_H * len(types)), rep=pan.rep)
# 2 petites caisses sur l'étagère du haut de la boutique (à l'échelle 0,4)
for k, uu in enumerate((-1.3, 1.3)):
    cx, cy, _ = PB.p(UB + uu, -PROF_B + 0.75)
    DECO.append({"pos": (cx, cy, 7.95), "rot": (-PB.cap + 180) % 360, "type": ("Vault", "Bounty")[k], "pile": 3,
                 "niveau": 0, "echelle": 0.4})
for i, d in enumerate(DECO, 1):
    e = d.get("echelle", 1.0)
    x, y, zb = d["pos"]
    a = math.radians(d["rot"])
    marqueur("Deco_Caisse_%d" % i, (x, y, zb + CAISSE_H * e / 2), (-math.sin(a), math.cos(a)),
             taille=(CAISSE_L * e, CAISSE_H * e, CAISSE_P * e), rotY=d["rot"], Type=d["type"], Echelle=e,
             Pile=d["pile"], Niveau=d["niveau"])
PCO = PAN["Caisses_O"]
panneau("Enseigne_Caisses", PCO, PCO.u_mil - 2.0, 14.6, 13.0, 3.0, (255, 202, 24), "Caisses", cadre="or", c=0.5,
        texte="CRATES")
MC = Pan(B0, R_NOEL).p(0.0, 9.0)
marqueur("Marqueur_Zone_Caisses", (MC[0], MC[1], 0.0), compas(B0))

# ---------------------------------------------------------------------------------------------------------
# GRANDS ÉCRANS en hauteur, au-dessus de l'enceinte, penchés vers la place
# ---------------------------------------------------------------------------------------------------------
ecran("Ecran_Noel", 314.0, 27.4, (235, 45, 65), "rouge", "CHRISTMAS CRATE\nHOLLYQUILL BUNDLE", d=50.0, secteur="Ouest")
ecran("Ecran_Classe", cap_de(*PC.p(UC, 0.0)[:2]), 27.4, (120, 64, 240), "violet", "RANKED\nOPENS IN 10 DAYS", d=D_PAN,
      secteur="Nord")
ecran("Ecran_Passe", 74.0, 27.4, (25, 195, 235), "cyan", "PREMIUM PASS\nWYRMFIRE", d=D_PAN, secteur="Est")

# ---------------------------------------------------------------------------------------------------------
# LA PLACE : plateforme ronde (Ø 30, marche à 0,5 puis dessus à 1), BARILLET de revolver bleu à 6 chambres, bord
# orange en saillie, ÉTOILE DE SHÉRIF blanche au moyeu orange ; 12 apparitions (6 chambres + 6 cannelures)
# ---------------------------------------------------------------------------------------------------------
R_PLACE, R_MARCHE, Z_PLACE, Z_MARCHE = 15.0, 16.8, 1.0, 0.5
R_BORD = 13.8
R_CH, RC_EXT, RC_INT = 7.6, 2.7, 1.95
R_MOYEU = 2.6
Z_MOS = 0.6                     # bas de la mosaïque du dessus
revol("blanc", "Place", 0, 0, [(0, -1.0), (R_MARCHE, -1.0), (R_MARCHE, Z_MARCHE), (R_PLACE - 0.2, Z_MARCHE),
                               (R_PLACE - 0.2, Z_MOS), (0, Z_MOS)], n=96,
      col=[("cyl", (0, 0, R_MARCHE, 0.0, Z_MARCHE)), ("cyl", (0, 0, R_PLACE, 0.0, Z_PLACE))])
revol("orange", "Place", 0, 0, [(R_BORD, Z_MOS - 0.3), (R_PLACE, Z_MOS - 0.3), (R_PLACE, Z_PLACE + 0.15),
                                (R_BORD, Z_PLACE + 0.15)], n=96, ferme=True)
# anneau bleu incrusté dans le sol autour de la place (entre la marche et les chevrons)
incruste("bleu", [cercle(0, 0, 18.7, 96), cercle(0, 0, 17.7, 96)], zone="Place")

def barillet_2d(r=12.6, rn=2.0, cn=13.2, n=192):
    pts = []
    for i in range(n):
        t = TAU * i / n
        d = (math.sin(t), math.cos(t))
        rr = r
        for k in range(6):
            c = compas(30 + 60 * k)
            dc = d[0] * c[0] * cn + d[1] * c[1] * cn
            disc = dc * dc - cn * cn + rn * rn
            if disc >= 0 and dc > 0:
                rr = min(rr, dc - math.sqrt(disc))
        pts.append((rr * d[0], rr * d[1]))
    return pts

BAR = barillet_2d()
COUPE_BAR = ("prisme", [BAR], Z_MOS - 0.01, Z_PLACE + 1.0, REP3_SOL)
prisme("blanc", "Place", [cercle(0, 0, R_BORD + 0.1, 96)], Z_MOS, Z_PLACE, coupes=[COUPE_BAR])
coupes_ch = [("prisme", [cercle(R_CH * compas(60 * k)[0], R_CH * compas(60 * k)[1], RC_EXT, 40)], Z_MOS - 0.01,
              Z_PLACE + 1.0, REP3_SOL) for k in range(6)]
prisme("bleu", "Place", [BAR], Z_MOS, Z_PLACE,
       coupes=coupes_ch + [("prisme", [cercle(0, 0, R_MOYEU, 40)], Z_MOS - 0.01, Z_PLACE + 1.0, REP3_SOL)])
for k in range(6):
    cx, cy = R_CH * compas(60 * k)[0], R_CH * compas(60 * k)[1]
    prisme("orange", "Place", [cercle(cx, cy, RC_EXT, 40), cercle(cx, cy, RC_INT, 40)], Z_MOS, Z_PLACE)
    prisme("blanc", "Place", [cercle(cx, cy, RC_INT, 40)], Z_MOS, Z_PLACE)
ETOILE = etoile_2d(2.05, 1.0, n=6)
ETOILE = [(x, y) for (x, y) in ETOILE]
prisme("orange", "Place", [cercle(0, 0, R_MOYEU, 40)], Z_MOS, Z_PLACE,
       coupes=[("prisme", [ETOILE], Z_MOS - 0.01, Z_PLACE + 1.0, REP3_SOL)])
prisme("blanc", "Place", [ETOILE], Z_MOS, Z_PLACE)

# --- chemins de chevrons : de la place vers chaque zone, dans la couleur de la zone ---
def chemin(fam, zone, cible, n=2, debut=21.4, pas=5.0):
    x1, y1 = cible[0], cible[1]
    L = math.hypot(x1, y1)
    ux, uy = x1 / L, y1 / L
    ang = math.atan2(uy, ux)
    for i in range(n):
        d = debut + pas * i
        incruste(fam, [chevron(ux * d, uy * d, ang, W=5.4, H=2.6, T=1.9)], zone=zone)

ZONES = {}
for m in MARQUEURS:
    if m["nom"].startswith("Marqueur_Zone_"):
        ZONES[m["nom"][len("Marqueur_Zone_"):]] = (m["pos"], m["regard"])
COULEUR_ZONE = {"Jouer": "orange", "Classe": "violet", "Passe": "cyan", "Boutique": "rose", "Reglages": "gris",
                "Classements": "or", "Recompenses": "rouge", "Inventaire": "bleu", "Caisses": "vert"}
for z, (pos, reg) in ZONES.items():
    n = 3 if z in ("Jouer",) else 2
    chemin(COULEUR_ZONE[z], z, pos, n=n)

# ---------------------------------------------------------------------------------------------------------
# APPARITIONS
# ---------------------------------------------------------------------------------------------------------
SPAWNS = []
for k in range(6):
    dx, dy = compas(60 * k)
    SPAWNS.append((R_CH * dx, R_CH * dy, Z_PLACE))          # dans les 6 chambres du barillet
for k in range(6):
    dx, dy = compas(30 + 60 * k)
    SPAWNS.append((11.5 * dx, 11.5 * dy, Z_PLACE))          # dans les 6 cannelures
REGARD_SPAWN = (0.0, 1.0)                                    # vers PLAY (nord)
for i, (x, y, z) in enumerate(SPAWNS, 1):
    marqueur("Marqueur_Spawn_%d" % i, (x, y, z), REGARD_SPAWN, taille=(2.0, 1.0, 2.0))
PORTAILS = {m["nom"][len("Portail_"):]: m for m in MARQUEURS if m["nom"].startswith("Portail_")}
# marqueurs des panneaux (le pilote y colle un SurfaceGui Face = Front) : Part (largeur, hauteur, 0,2) dont la face
# arrière est 0,05 DEVANT la surface visible du panneau, LookVector = normale (vers le joueur, penchée pour les écrans)
for nom, pa in PANNEAUX.items():
    c, nn = pa["centre"], pa["normale"]
    d = pa["ep"] / 2 + 0.05 + 0.1
    marqueur(nom, tuple(c[i] + nn[i] * d for i in range(3)), nn, taille=(pa["larg"], pa["haut"], 0.2))

# lumière proposée : celle de GRIDLOCK / du lobby v1 (même DA), au format de la table `lumiere` des CARTES
LUMIERE = {
    "surMesure": True, "heure": 13.6, "latitude": 30, "eclat": 1.7,
    "ambiance": [175, 178, 192], "dehors": [195, 198, 212],
    "shiftHaut": [255, 252, 244], "shiftBas": [120, 150, 230],
    "envDiff": 0.10, "envSpec": 0, "ombres": True, "ombre": 0.5,
    "densite": 0.12, "offset": 0.22, "atm": [64, 244, 252], "decay": [18, 226, 250],
    "brume": 0.18, "glare": 0, "saturation": 0.05, "contraste": 0, "luminosite": 0.02,
    "teinte": [255, 255, 255], "expo": 0.12, "nuages": 0.50, "nuagesCouleur": [250, 254, 255],
    "bloom": [0.06, 14, 1.9], "rayons": 0,
    "ciel": {"cote": "rbxassetid://85911128924353", "haut": "rbxassetid://83578194614529",
             "bas": "rbxassetid://79287996394018"},
}

# =========================================================================================================
# COLLISIONS (boîtes droites, boîtes tournées, cylindres) — repère Blender, converties au format Roblox dans le JSON
# =========================================================================================================
def decouper(x0, x1, y0, y1, z0, z1, trous):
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
    for axe in (4, 0, 2):           # fusion gloutonne des cellules voisines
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
    return [tuple(c) for c in cellules if all(c[k + 1] - c[k] > 1e-6 for k in (0, 2, 4))]

def vers_monde(rep, x, y):
    ox, oy, a = rep
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (ox + x * c - y * s, oy + x * s + y * c)

def boite_monde(rep, b):
    """boîte locale -> ('box', (x0..z1)) si le repère est droit (multiple de 90°), sinon ('boxr', (cx, cy, cz, sx, sy,
    sz, angle))"""
    x0, x1, y0, y1, z0, z1 = b
    a = rep[2] % 360
    if abs(a - round(a / 90) * 90) < 1e-6:
        pts = [vers_monde(rep, x, y) for x in (x0, x1) for y in (y0, y1)]
        X = [round(p[0], 6) for p in pts]
        Y = [round(p[1], 6) for p in pts]
        return ("box", (min(X), max(X), min(Y), max(Y), z0, z1))
    cx, cy = vers_monde(rep, (x0 + x1) / 2, (y0 + y1) / 2)
    return ("boxr", (cx, cy, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, a))

def solides_collision():
    """[(fam, zone, type, données)] : exactement ce qui part dans le JSON (box / boxr / cyl)"""
    out = []
    for p in PIECES:
        if p["t"] == "box":
            if p["visuel"]:
                continue
            for c in decouper(*p["b"], p["trous"]):
                t, d = boite_monde(p["rep"], c)
                out.append((p["fam"], p["zone"], t, d))
        elif p is ENCEINTE:
            for nom, pan in PAN.items():
                b = pan.b(pan.uL - 0.6, pan.uR + 0.6, -EP, 0.0, 0.0, H_MUR + H_CORN)
                for c in decouper(*b, pan.trous_col):
                    t, d = boite_monde(pan.rep, c)
                    out.append(("mur", "Enceinte", t, d))
                b = pan.b(pan.uL - 0.6, pan.uR + 0.6, -0.5, SAILLIE_PLINTHE, 0.0, H_PLINTHE)     # plinthe
                for c in decouper(*b, pan.trous_col):
                    t, d = boite_monde(pan.rep, c)
                    out.append(("mur", "Enceinte", t, d))
        else:
            for (t, d) in p.get("col", []):
                out.append((p["fam"], p["zone"], t, tuple(d)))
    for (fam, zone, rep, b, trous) in COLLIS:
        for c in decouper(*b, trous):
            t, d = boite_monde(rep, c)
            out.append((fam, zone, t, d))
    return out

def vers_roblox(x, y, z):
    # FBX -Z avant / Y haut : Blender (x, y, z) -> Roblox (x, z, -y)  (vérifié avec les marqueurs à l'import)
    return [round(x, 3) + 0.0, round(z, 3) + 0.0, round(-y, 3) + 0.0]

def regard_roblox(r):
    if len(r) == 2:
        return [round(r[0], 4) + 0.0, 0.0, round(-r[1], 4) + 0.0]
    return [round(r[0], 4) + 0.0, round(r[2], 4) + 0.0, round(-r[1], 4) + 0.0]

def collisions():
    out = []
    for fam, zone, t, d in solides_collision():
        if t == "box":
            x0, x1, y0, y1, z0, z1 = d
            out.append({"t": "box", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                        "s": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "fam": fam, "zone": zone})
        elif t == "boxr":
            cx, cy, cz, sx, sy, sz, a = d
            out.append({"t": "boxr", "c": vers_roblox(cx, cy, cz), "s": [round(sx, 3), round(sz, 3), round(sy, 3)],
                        "rotY": round(a, 4), "fam": fam, "zone": zone})
        else:
            cx, cy, r, z0, z1 = d
            out.append({"t": "cyl", "c": vers_roblox(cx, cy, (z0 + z1) / 2), "h": round(z1 - z0, 3),
                        "d": round(2 * r, 3), "fam": fam, "zone": zone})
    return out

# =========================================================================================================
# SECTEURS (regroupement des MeshParts) et ÉTAPES (construction en direct)
# =========================================================================================================
SECTEUR = {"Sol": "Centre", "Place": "Centre", "Enceinte": "Enceinte", "Jouer": "Nord", "Classe": "Nord",
           "Grille": "Grille", "Passe": "Est", "Boutique": "Est", "Reglages": "Est", "Classements": "Sud",
           "Recompenses": "Ouest", "Inventaire": "Ouest", "Caisses": "Ouest", "Noel": "Noel", "Ecrans": "Haut"}
ETAPES = {
    "sol": ["Sol"], "place": ["Place"], "enceinte": ["Enceinte"], "jouer": ["Jouer"], "classe": ["Classe", "Grille"],
    "passe": ["Passe"], "boutique": ["Boutique", "Reglages"], "classements": ["Classements"],
    "ouest": ["Recompenses", "Inventaire"], "caisses": ["Caisses", "Noel"], "ecrans": ["Ecrans"],
}

def secteur_de(p):
    return p.get("secteur") or SECTEUR.get(p["zone"], p["zone"])

def zone_mesh(p):
    if p["fam"] == "neon":
        return "Neon_" + p["zone"]
    if p.get("sol"):
        return "Sol_Centre"
    return "%s_%s" % (p["fam"].capitalize(), secteur_de(p))

def etape_de(p):
    for e, zones in ETAPES.items():
        if p["zone"] in zones:
            return e
    return "sol"

# =========================================================================================================
# CONSTRUCTION DANS BLENDER
# =========================================================================================================
def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def materiau(fam, pre):
    nom = pre + "Lobby_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    fichier, c, _ = FAMILLES[fam]
    chemin = os.path.join(TEX, fichier) if fichier else None
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[7].default_value = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
    if chemin and os.path.exists(chemin):
        img = nt.nodes.new("ShaderNodeTexImage")
        nom_img = pre + fichier
        im = bpy.data.images.get(nom_img)
        if im is None:
            im = bpy.data.images.load(chemin)
            im.name = nom_img
        img.image = im
        nt.links.new(img.outputs["Color"], mix.inputs[6])
    else:
        mix.inputs[6].default_value = (1, 1, 1, 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def materiau_uni(nom, rgb, emission=0.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    col = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.8
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def bm_boite(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F_ = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return [bm.faces.new([v[i] for i in f]) for f in F_]

def bm_boite_orientee(bm, C, U, V, W, du, dv, dw):
    pts = []
    for sw in (-1, 1):
        for sv in (-1, 1):
            for su in (-1, 1):
                pts.append(tuple(C[i] + su * U[i] * du / 2 + sv * V[i] * dv / 2 + sw * W[i] * dw / 2 for i in range(3)))
    v = [bm.verts.new(p) for p in pts]
    F_ = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    faces = [bm.faces.new([v[i] for i in f]) for f in F_]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces

def bm_prisme(bm, loops, w0, w1, rep=REP3_SOL):
    O, U, V, W = rep
    P = lambda u, v, w: tuple(O[i] + u * U[i] + v * V[i] + w * W[i] for i in range(3))
    faces = []
    ext = loops[0]
    n = len(ext)
    if len(loops) == 1:
        vb = [bm.verts.new(P(u, v, w0)) for (u, v) in ext]
        vt = [bm.verts.new(P(u, v, w1)) for (u, v) in ext]
        faces.append(bm.faces.new(vb[::-1]))
        faces.append(bm.faces.new(vt))
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
    else:
        inn = loops[1]
        assert len(inn) == n, "anneau : même nombre de sommets dehors et dedans"
        ob = [bm.verts.new(P(u, v, w0)) for (u, v) in ext]
        ot = [bm.verts.new(P(u, v, w1)) for (u, v) in ext]
        ib = [bm.verts.new(P(u, v, w0)) for (u, v) in inn]
        it = [bm.verts.new(P(u, v, w1)) for (u, v) in inn]
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new([ot[i], ot[j], it[j], it[i]]))
            faces.append(bm.faces.new([ob[j], ob[i], ib[i], ib[j]]))
            faces.append(bm.faces.new([ob[i], ob[j], ot[j], ot[i]]))
            faces.append(bm.faces.new([ib[j], ib[i], it[i], it[j]]))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces

def bm_revol(bm, cx, cy, profil, n=32, ferme=False):
    anneaux = []
    for (r, z) in profil:
        if r < 1e-6:
            anneaux.append([bm.verts.new((cx, cy, z))])
        else:
            anneaux.append([bm.verts.new((cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n), z)) for i in range(n)])
    faces = []
    paires = list(zip(anneaux, anneaux[1:])) + ([(anneaux[-1], anneaux[0])] if ferme else [])
    for a, b in paires:
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            faces += [bm.faces.new([a[0], b[i], b[(i + 1) % n]]) for i in range(n)]
        elif len(b) == 1:
            faces += [bm.faces.new([a[i], a[(i + 1) % n], b[0]]) for i in range(n)]
        else:
            faces += [bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]) for i in range(n)]
    if len(anneaux[0]) > 1 and not ferme:
        faces.append(bm.faces.new(anneaux[0][::-1]))
    if len(anneaux[-1]) > 1 and not ferme:
        faces.append(bm.faces.new(anneaux[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces

def bm_vers_monde(bm, verts, rep):
    ox, oy, a = rep
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    for v in verts:
        x, y = v.co.x, v.co.y
        v.co.x, v.co.y = ox + x * c - y * s, oy + x * s + y * c

def bas_visuel(p):
    z0 = p["b"][4]
    if p["t"] == "box" and z0 == 0 and p["fam"] != "neon" and p.get("enterre", True):
        return z0 - ENTERRE
    return z0

def remplir(bm, p):
    """géométrie d'une pièce (sans ses coupes), dans le repère du monde"""
    if p["t"] == "box":
        x0, x1, y0, y1, z0, z1 = p["b"]
        f = bm_boite(bm, x0, x1, y0, y1, bas_visuel(p), z1)
        bm_vers_monde(bm, bm.verts[:], p["rep"])
    elif p["t"] == "prisme":
        bm_prisme(bm, p["loops"], p["w0"], p["w1"], p["rep"])
    elif p["t"] == "revol":
        bm_revol(bm, p["cx"], p["cy"], p["profil"], p["n"], p.get("ferme", False))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=p["subdiv"], radius=p["r"],
                                   matrix=mathutils.Matrix.Translation(p["c"]))

def coupes_de(p):
    """coupeurs (boîtes ou prismes) à soustraire de la pièce"""
    out = []
    if p["t"] == "box":
        out += [("box", p["rep"], t) for t in p["trous"] + p["creux"]]
    if p is ENCEINTE:
        out += [("box", rep, b) for (rep, b) in COUPES_ENCEINTE]
    if p.get("coupes_enceinte"):            # plinthe : coupée 0,05 plus large (ses faces de coupe restent dans le mur)
        out += [("box", rep, (b[0] - 0.05, b[1] + 0.05, b[2], b[3], b[4], b[5] + 0.05)) for (rep, b) in COUPES_ENCEINTE]
    out += p.get("coupes", [])
    return out

def remplir_coupe(bm, c):
    if c[0] == "box":
        _, rep, b = c
        bm_boite(bm, *b)
        bm_vers_monde(bm, bm.verts[:], rep)
    else:
        _, loops, w0, w1, rep = c
        bm_prisme(bm, loops, w0, w1, rep)

def objet_temp(col, nom, fn):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    fn(bm)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    return o

def uv_piece(me, p):
    """UV alignés sur le monde (texture de 8 studs) : faces horizontales en (x, y), faces verticales le long de leur
    plan (u = position sur la face, mesurée depuis le pied de la perpendiculaire à l'origine), pièces rondes en
    déroulé cylindrique autour de leur axe"""
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    rond = p["t"] in ("revol", "sphere")
    if rond:
        cx, cy = (p["cx"], p["cy"]) if p["t"] == "revol" else (p["c"][0], p["c"][1])
        R = max(r for r, z in p["profil"]) if p["t"] == "revol" else p["r"]
    for f in bm.faces:
        n = f.normal
        if rond and abs(n.z) < 0.75:
            angs = [math.atan2(l.vert.co.y - cy, l.vert.co.x - cx) for l in f.loops]
            if max(angs) - min(angs) > math.pi:
                angs = [a + TAU if a < 0 else a for a in angs]
            for l, a in zip(f.loops, angs):
                l[uv].uv = (a * R / TUILE_TEX, l.vert.co.z / TUILE_TEX)
            continue
        if abs(n.z) >= 0.70:
            for l in f.loops:
                l[uv].uv = (l.vert.co.x / TUILE_TEX, l.vert.co.y / TUILE_TEX)
            continue
        h = math.hypot(n.x, n.y)
        tx, ty = -n.y / h, n.x / h
        for l in f.loops:
            co = l.vert.co
            l[uv].uv = ((co.x * tx + co.y * ty) / TUILE_TEX, co.z / TUILE_TEX)
    bm.to_mesh(me)
    bm.free()

TRIANGLES = {}
MESHES_PIECES = {}         # index de pièce -> maillage évalué (pour le contrôle des faces superposées)

def scene_et_collection(nom_scene, pre):
    """scène et collection À NOUS (jamais la scène affichée du user : on ne la change pas)"""
    sc = bpy.data.scenes.get(nom_scene) or bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene) or bpy.data.collections.new(nom_scene)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    return sc, col

def vider(col, pre, prefixes_objets=None):
    """supprime les objets de NOTRE collection (et leurs maillages), éventuellement seulement ceux d'une étape"""
    for o in list(col.objects):
        if prefixes_objets is not None and not any(o.name.startswith(pre + q) for q in prefixes_objets):
            continue
        if not o.name.startswith(pre) and pre:
            continue
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh):
            bpy.data.meshes.remove(d)

def reset(nom_scene=SCENE, prefixe="LV2_"):
    """repart de zéro : supprime les objets (et maillages) de NOTRE collection seulement"""
    col = bpy.data.collections.get(nom_scene)
    if col is None:
        return 0
    n = 0
    for o in list(col.objects):
        if prefixe and not o.name.startswith(prefixe):
            continue
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(d, bpy.types.Mesh) and d.users == 0:
            bpy.data.meshes.remove(d)
        n += 1
    return n

def construire(nom_scene=SCENE, etapes=None, prefixe="", controle=False):
    """construit les étapes demandées (toutes si None) dans la scène nom_scene, collection du même nom ; prefixe =
    « LV2_ » dans le Blender du user (tout ce qu'on crée le porte), « » en arrière-plan (noms exacts du FBX)"""
    pre = prefixe
    sc, col = scene_et_collection(nom_scene, pre)
    toutes = etapes is None
    etapes = list(ETAPES) + ["panneaux"] if toutes else list(etapes)
    mats = {f: materiau(f, pre) for f in FAMILLES if f != "neon"}
    for z, rgb in NEON.items():
        mats["neon_" + z] = materiau_uni(pre + "Lobby_neon_" + z, rgb, emission=1.5)
    pieces = [(i, p) for i, p in enumerate(PIECES) if etape_de(p) in etapes]
    # objets temporaires (pièces + coupeurs), évaluation des booléens dans NOTRE scène (temp_override)
    temps, objs = [], []
    col_coupes = None
    for i, p in pieces:
        ob = objet_temp(col, pre + "tmp_%d" % i, lambda bm, p=p: remplir(bm, p))
        for k, c in enumerate(coupes_de(p)):
            oc = objet_temp(col, pre + "tmpc_%d_%d" % (i, k), lambda bm, c=c: remplir_coupe(bm, c))
            temps.append(oc)
            m = ob.modifiers.new("trou", "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.solver = "EXACT"
            m.object = oc
        if p is SOL:
            col_coupes = bpy.data.collections.new(pre + "Coupes_sol")
            sc.collection.children.link(col_coupes)
            for k, loops in enumerate(COUPES_SOL):
                objet_temp(col_coupes, pre + "tmps_%d" % k, lambda bm, loops=loops: bm_prisme(bm, loops, -1.0, 1.0))
            m = ob.modifiers.new("incrustations", "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.solver = "EXACT"
            m.operand_type = "COLLECTION"
            m.collection = col_coupes
        objs.append((i, p, ob))
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        groupes = {}
        for i, p, ob in objs:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
            uv_piece(me, p)
            if controle:
                bt = bmesh.new()
                bt.from_mesh(me)
                bmesh.ops.triangulate(bt, faces=bt.faces[:])
                MESHES_PIECES[i] = [tuple(tuple(v.co) for v in f.verts) for f in bt.faces]
                bt.free()
            cle = zone_mesh(p) if toutes else zone_mesh(p) + "__" + etape_de(p)
            groupes.setdefault(cle, []).append((p, me))
    for i, p, ob in objs:
        d = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(d)
    for o in temps:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(d)
    if col_coupes is not None:
        for o in list(col_coupes.objects):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.meshes.remove(d)
        sc.collection.children.unlink(col_coupes)
        bpy.data.collections.remove(col_coupes)
    for cle, lst in sorted(groupes.items()):
        nom = pre + cle
        ancien = bpy.data.objects.get(nom)
        if ancien is not None and ancien.name in col.objects:
            d = ancien.data
            bpy.data.objects.remove(ancien, do_unlink=True)
            if d.users == 0:
                bpy.data.meshes.remove(d)
        bm = bmesh.new()
        for p, me in lst:
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        fam = lst[0][0]["fam"]
        me.materials.append(mats["neon_" + lst[0][0]["zone"]] if fam == "neon" else mats[fam])
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        TRIANGLES[cle] = len(me.polygons)
    if "panneaux" in etapes:
        poser_panneaux_marqueurs(col, pre)
    return sc

def poser_panneaux_marqueurs(col, pre):
    # panneaux (enseignes, tableaux, écrans) : pièces visibles à part, à leur nom exact
    for nom, pa in PANNEAUX.items():
        me = bpy.data.meshes.new(pre + nom)
        bm = bmesh.new()
        bm_boite_orientee(bm, pa["centre"], pa["droite"], pa["haut_v"], pa["normale"], pa["larg"], pa["haut"], pa["ep"])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(materiau_uni(pre + "Lobby_panneau_" + nom, pa["couleur"]))
        ob = bpy.data.objects.new(pre + nom, me)
        col.objects.link(ob)
        TRIANGLES[nom] = len(me.polygons)
    # marqueurs : petits cubes (les 4 d'orientation + ceux qui n'ont pas déjà une pièce à leur nom)
    orient = [("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)),
              ("Marqueur_Z", (0, 0, 50))]
    for nom, pos in orient + [(m["nom"], m["pos"]) for m in MARQUEURS if m["nom"] not in PANNEAUX]:
        me = bpy.data.meshes.new(pre + nom)
        bm = bmesh.new()
        bm_boite(bm, pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(pre + nom, me)
        col.objects.link(ob)
        ob.hide_render = True
        ob.display_type = "WIRE"

def donnees():
    R = vers_roblox
    marq = {}
    for m in MARQUEURS:
        e = {"pos": R(*m["pos"]), "taille": [round(v, 3) for v in m["taille"]]}
        if m["regard"] is not None:
            e["regard"] = regard_roblox(m["regard"])
        if m["rotY"] is not None:
            e["rotY"] = m["rotY"]
        if m["attrs"]:
            e["attributs"] = m["attrs"]
        marq[m["nom"]] = e
    def panneaux(prefixe):
        out = {}
        for nom, pa in PANNEAUX.items():
            if not nom.startswith(prefixe):
                continue
            c, nn = pa["centre"], pa["normale"]
            s = pa["ep"] / 2
            out[nom[len(prefixe):]] = {
                "centre": marq[nom]["pos"], "taille": [pa["larg"], pa["haut"]], "normale": regard_roblox(nn),
                "haut": regard_roblox(pa["haut_v"]),
                "surface": R(*(c[i] + nn[i] * s for i in range(3))), "centre_panneau": R(*c), "epaisseur": pa["ep"],
                "couleur": list(pa["couleur"]), "texte": pa["texte"]}
        return out
    return {
        "repere": "Roblox, origine = centre de la place (dessus du sol à Y = 0), Y = haut ; Blender (x, y, z) -> (x, z, -y)",
        "collisions": collisions(),
        "spawns": [{"nom": "Marqueur_Spawn_%d" % i, "pos": R(x, y, z), "pos_perso": R(x, y, z + 3.2),
                    "regard": regard_roblox(REGARD_SPAWN)} for i, (x, y, z) in enumerate(SPAWNS, 1)],
        "regard": regard_roblox(REGARD_SPAWN),
        "zones": {z: {"pos": R(*pos), "regard": regard_roblox(reg)} for z, (pos, reg) in ZONES.items()},
        "portails": {z: {"centre": marq["Portail_" + z]["pos"], "taille": marq["Portail_" + z]["taille"],
                         "regard": marq["Portail_" + z]["regard"]} for z in PORTAILS},
        "enseignes": panneaux("Enseigne_"),
        "tableaux": panneaux("Tableau_"),
        "ecrans": panneaux("Ecran_"),
        "socles": {m["nom"][len("Socle_Caisse_"):]: {"pos": marq[m["nom"]]["pos"], "regard": marq[m["nom"]]["regard"]}
                   for m in MARQUEURS if m["nom"].startswith("Socle_Caisse_")},
        "socle_wyrmfire": {"pos": marq["Socle_Wyrmfire"]["pos"], "regard": marq["Socle_Wyrmfire"]["regard"]},
        "deco_caisses": [{"nom": m["nom"], "pos": marq[m["nom"]]["pos"], "rotY": m["rotY"], "type": m["attrs"]["Type"],
                          "echelle": m["attrs"]["Echelle"], "taille": list(m["taille"]), "pile": m["attrs"]["Pile"],
                          "niveau": m["attrs"]["Niveau"]} for m in MARQUEURS if m["nom"].startswith("Deco_Caisse_")],
        "presentoir": {"pos": R(*PRESENTOIR[0]), "regard": regard_roblox(PRESENTOIR[1])},
        "marqueurs": marq,
        "familles": {f: list(v[2]) for f, v in FAMILLES.items()},
        "images_familles": {f: v[0] for f, v in FAMILLES.items()},
        "neon": {z: list(c) for z, c in NEON.items()},
        "demi": round(max(max(abs(x), abs(y)) for x, y in COINS), 3),
        "rayon_enceinte": round(max(math.hypot(x, y) for x, y in COINS), 2),   # coin intérieur le plus loin
        "secteurs_noel": ["Noel"],
        "secteurs_grille": ["Grille"],
        "lumiere": LUMIERE,
    }

def exporter(dossier, nom_scene=SCENE, pre=""):
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "lobby_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees(), f, separators=(",", ":"), ensure_ascii=False)
    sc = bpy.data.scenes[nom_scene]
    col = bpy.data.collections[nom_scene]
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        vl = sc.view_layers[0]
        vl.update()
        for o in sc.objects:
            if o.name not in col.objects:
                o.select_set(False, view_layer=vl)
        for o in col.objects:
            o.hide_set(False, view_layer=vl)
            o.select_set(True, view_layer=vl)
        bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Lobby_v2.fbx"), use_selection=True,
                                 object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                                 axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)

def preparer_arriere_plan(nom_scene=SCENE):
    """EN ARRIÈRE-PLAN SEULEMENT (Blender -b --factory-startup, jamais le Blender du user) : la scène d'usine devient
    la nôtre, vidée (l'export FBX lit la sélection de la scène courante)"""
    assert bpy.app.background
    s0 = bpy.context.scene
    if s0.name != nom_scene:
        for o in list(s0.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        s0.name = nom_scene
    return s0

if __name__ == "__main__":
    preparer_arriere_plan()
    construire(SCENE)
    print("TOTAL", sum(TRIANGLES.values()), "triangles,", len(TRIANGLES), "MeshParts,", len(collisions()), "collisions")
    for k, v in sorted(TRIANGLES.items()):
        print("   %-26s %6d" % (k, v))
    if "--" in sys.argv:
        exporter(sys.argv[sys.argv.index("--") + 1])
