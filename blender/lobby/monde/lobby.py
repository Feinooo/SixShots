# LOBBY de « SixShot Revolvers » — le monde 3D où l'on marche (Blender -> FBX + données + installeur Studio)
# Thème : la PLACE D'ENTRAÎNEMENT devant la porte de l'arène. Même DA que GRIDLOCK / VERTEX (sol blanc-bleu quadrillé
# à croix, enceinte lavande, bleu et orange francs, arêtes vives, tout sur la grille de 4 studs, plein jour), mêmes
# images (IDs de GRIDLOCK) ; les couleurs de zone sont des TEINTES de ces mêmes images (aucun envoi d'image).
#
# PLAN (repère Blender : x = est, y = nord, z = haut ; 1 unité = 1 stud ; origine = centre du sol 160 x 160) :
#   - au centre, la PLACE : un barillet de revolver incrusté dans le sol (6 chambres), 12 apparitions dessus, regard
#     vers le nord ; de la place partent des CHEVRONS au sol, un chemin par zone, dans la couleur de la zone ;
#   - au nord, la PORTE DE L'ARÈNE (façade bleue, corniche orange) : le grand portail PLAY (orange) au milieu, le titre
#     au-dessus, le portail RANKED (violet + or, couronne, tapis violet) à droite, l'écran du BATTLE PASS à gauche ;
#     derrière, les gradins de l'arène et 4 projecteurs (décor lointain, hors du sol jouable) ;
#   - à l'est la BOUTIQUE (comptoir rose sous un auvent rayé), à l'ouest l'ARMURERIE (râtelier de revolvers, casiers,
#     présentoir de l'arme équipée), au sud le MUR DES CLASSEMENTS (5 grands tableaux, cadres or) ;
#   - au sud-est la COUR DES CAISSES (5 socles en arc, celui de Noël au milieu avec son sapin, le dépôt vert et ses
#     piles de caisses), au sud-ouest la TRIBUNE (marches de 1 stud, 3 cartouches géantes) ;
#   - près de l'apparition : le KIOSQUE À CADEAUX (rouge, nord-ouest de la place) et la BORNE des réglages (nord-est) ;
#   - coins nord-est / nord-ouest : petits stands de tir (cibles au mur, ligne de tir au sol, caisses en bois).
#
# Méthode = celle de map_gridlock.py / map_vertex.py : pièces décrites ici (boîtes, rampes, prismes, révolutions),
# visuel fusionné par famille et par zone (UV alignés sur le monde, texture de 8 studs), collisions exactes en JSON.
# Pièges des « filets blancs » : pieds ENTERRÉS, pièces couvertes qui montent dans la dalle (couvert()), tenons cachés,
# aucune face superposée (verifier_chevauchements()), incrustations du sol creusées dans la dalle (affleurantes).
#
# En arrière-plan : blender -b --factory-startup -P lobby.py -- <dossier_sortie>      (construit + exporte)
# Rendus + contrôles : blender -b --factory-startup -P lobby_rendus.py -- [export] [plan] [aerien] [oeil] [verifs]
# Sans Blender (plan seul) : python -I lobby_verifs.py   (exécute ce fichier avec __name__ = "plan")
import json, math, os, sys

try:
    import bpy, bmesh, mathutils
except ImportError:          # contrôles automatiques hors Blender
    bpy = bmesh = mathutils = None

SCENE = "Lobby"
COLL = "Lobby"
COLL_APERCU = "Lobby_Apercu"        # panneaux de texte / caisses provisoires des rendus (jamais exportés)
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde"
TEX = os.path.join(ICI, "textures")
BISEAU_CAISSE = 0.06
ENTERRE = 1.0     # pied enterré des pièces posées au sol (visuel seulement)
TUILE_TEX = 8.0   # une texture quadrillée = 2 x 2 carreaux de 4 studs
TUILE_CAISSE = 4.0
TENON = 0.1
TAU = 2 * math.pi

# ---------------------------------------------------------------------------------------------------------
# FAMILLES : (image, couleur d'aperçu Blender (sRGB), teinte Roblox (SurfaceAppearance.Color))
# Les 5 premières = GRIDLOCK telles quelles. Les autres = les MÊMES images teintées (fond blanc + motif => la couleur
# vient de la teinte) : aucune image nouvelle à envoyer. « neon » : sans image (Material Neon dans Roblox).
# ---------------------------------------------------------------------------------------------------------
FAMILLES = {
    "sol":    ("Gridlock_sol.png",    (198, 216, 252), (165, 190, 255)),
    "mur":    ("Gridlock_mur.png",    (182, 202, 252), (156, 180, 255)),
    "bleu":   ("Gridlock_bleu.png",   (50, 150, 249),  (62, 130, 255)),
    "orange": ("Gridlock_orange.png", (243, 133, 24),  (255, 121, 38)),
    "caisse": ("Gridlock_caisse.png", (255, 255, 255), (255, 255, 255)),
    "blanc":  ("Gridlock_mur.png",    (240, 244, 255), (236, 240, 255)),
    "violet": ("Gridlock_bleu.png",   (124, 70, 232),  (120, 64, 240)),
    "or":     ("Gridlock_orange.png", (255, 194, 48),  (255, 188, 40)),
    "vert":   ("Gridlock_bleu.png",   (44, 200, 104),  (40, 200, 100)),
    "rose":   ("Gridlock_orange.png", (255, 84, 168),  (255, 80, 165)),
    "cyan":   ("Gridlock_bleu.png",   (26, 196, 236),  (25, 195, 235)),
    "rouge":  ("Gridlock_orange.png", (234, 50, 70),   (235, 45, 65)),
    "gris":   ("Gridlock_mur.png",    (128, 140, 170), (130, 142, 175)),
    "neon":   (None,                  (255, 255, 255), (255, 255, 255)),
}
# couleur des néons (Material Neon) selon la zone de la pièce (nom « Neon_<zone> »)
NEON = {"Jouer": (255, 168, 70), "Classe": (178, 112, 255), "Projecteur": (255, 250, 236)}
ECRAN = (36, 56, 128)      # fond des tableaux (le pilote écrit en clair dessus)

# ---------------------------------------------------------------------------------------------------------
# PIÈCES
#   box    : b = (x0, x1, y0, y1, z0, z1), trous (visuel + collision), creux (visuel seulement), trous_col
#   rampe  : b = (x0, x1, y0, y1, zbas, zhaut), haut = côté haut
#   prisme : polygone (u, v) extrudé de w0 à w1 dans un repère (O, U, V, W) ; loops = [contour] ou [contour, trou]
#            (anneau : même nombre de sommets) ; visuel seulement, collisions données à part (col)
#   revol  : solide de révolution autour d'un axe vertical (profil [(r, z)] de bas en haut) ; col à part
#   sphere : petite sphère décorative (visuel seulement)
#   incrustation du sol : prisme de z = -1 à 0, creusé dans la dalle du sol (affleurant), sans collision
# ---------------------------------------------------------------------------------------------------------
PIECES = []
COUPES_SOL = []          # contours des incrustations (creusés dans la dalle du sol)

def box(fam, zone, b, trous=(), creux=(), trous_col=(), visuel=False, colli=False, enterre=True, enveloppe=False):
    # enveloppe=True : ruban de paquet cadeau qui ENTOURE une boîte (0,05 plus large de chaque côté : aucune face
    # superposée, il dépasse partout) => pas compté comme chevauchement
    p = {"t": "box", "fam": fam, "zone": zone, "b": tuple(float(v) for v in b), "trous": [tuple(t) for t in trous],
         "creux": [tuple(c) for c in creux], "trous_col": [tuple(t) for t in trous_col], "visuel": visuel,
         "colli": colli, "enterre": enterre, "enveloppe": enveloppe}
    PIECES.append(p)
    return p

def rampe(fam, zone, b, haut, colli=False):
    p = {"t": "rampe", "fam": fam, "zone": zone, "b": tuple(float(v) for v in b), "haut": haut, "trous": [],
         "creux": [], "trous_col": [], "visuel": False, "colli": colli}
    PIECES.append(p)
    return p

REP_SOL = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

def prisme(fam, zone, loops, w0, w1, rep=REP_SOL, col=(), uv="monde", centre=None, rayon=None, groupe=None):
    p = {"t": "prisme", "fam": fam, "zone": zone, "loops": [[tuple(map(float, q)) for q in l] for l in loops],
         "w0": float(w0), "w1": float(w1), "rep": rep, "col": list(col), "uv": uv, "centre": centre,
         "rayon": rayon, "groupe": groupe, "visuel": True, "colli": False}
    PIECES.append(p)
    return p

def revol(fam, zone, cx, cy, profil, n=32, col=(), groupe=None):
    p = {"t": "revol", "fam": fam, "zone": zone, "cx": float(cx), "cy": float(cy),
         "profil": [(float(r), float(z)) for (r, z) in profil], "n": n, "col": list(col), "groupe": groupe,
         "visuel": True, "colli": False}
    PIECES.append(p)
    return p

def sphere(fam, zone, c, r, subdiv=1):
    p = {"t": "sphere", "fam": fam, "zone": zone, "c": tuple(map(float, c)), "r": float(r), "subdiv": subdiv,
         "col": [], "visuel": True, "colli": False}
    PIECES.append(p)
    return p

def incruste(fam, loops, zone="Sol"):
    COUPES_SOL.append(loops)
    return prisme(fam, zone, loops, -1.0, 0.0)

# --- formes 2D ---
def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def cercle(cx, cy, r, n=32, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]

def compas(deg):
    # direction d'un cap (0 = nord, 90 = est) en (x, y)
    a = math.radians(deg)
    return (math.sin(a), math.cos(a))

def chevron(cx, cy, ang, W=5.2, H=2.6, T=1.8):
    # chevron « > » qui pointe vers l'angle ang (radians, 0 = +x), centré sur (cx, cy) ; bras ~1,3 stud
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

def couronne_2d(L=7.0, H=3.8):
    return [(0, 0), (L, 0), (L, H * 0.79), (L * 0.75, H * 0.45), (L * 0.5, H), (L * 0.25, H * 0.45), (0, H * 0.79)]

def etoile_2d(r1=1.3, r2=0.55, n=5):
    return [((r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n), (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n))
            for i in range(2 * n)]

def engrenage_2d(dents=8, ro=2.6, rr=2.0, ri=0.9):
    ext, inn = [], []
    for k in range(dents):
        t = TAU * k / dents
        for (r, da) in ((rr, -0.27), (ro, -0.17), (ro, 0.17), (rr, 0.27)):
            ext.append((r * math.cos(t + da), r * math.sin(t + da)))
            inn.append((ri * math.cos(t + da), ri * math.sin(t + da)))
    return [ext, inn]

def repere_mural(axe, F, s, a_c, z_c):
    # repère d'un objet posé à plat sur une face de mur : u le long du mur, v = haut, w = vers le joueur (-s)
    if axe == "y":       # mur perpendiculaire à y, face à y = F ; vers le joueur = -s en y
        return ((a_c, F, z_c), (-s * 1.0, 0.0, 0.0) if s > 0 else (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -s * 1.0, 0.0))
    return ((F, a_c, z_c), (0.0, 1.0, 0.0) if s > 0 else (0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (-s * 1.0, 0.0, 0.0))

def repere_cap(cx, cy, z, cap_deg):
    # repère d'un objet vertical dont la face regarde vers le cap donné (0 = nord) : u = sa droite, v = haut, w = avant
    fx, fy = compas(cap_deg)
    return ((cx, cy, z), (fy, -fx, 0.0), (0.0, 0.0, 1.0), (fx, fy, 0.0))

# ---------------------------------------------------------------------------------------------------------
# PANNEAUX (enseignes + tableaux, pièces à part où le pilote écrit en SurfaceGui) et MARQUEURS
# ---------------------------------------------------------------------------------------------------------
PANNEAUX = {}
MARQUEURS = []

def panneau(nom, axe, F, s, a_c, z_c, larg, haut, couleur, zone, cadre="blanc", c=0.8, texte=None, ep=0.6,
            couleur_texte=(255, 255, 255)):
    """panneau plat posé sur une face de mur (F = coordonnée de la face sur l'axe « y » ou « x », s = sens VERS
    l'intérieur du mur) ; a_c = centre le long du mur, z_c = hauteur du centre ; normale = -s. Le dos est incrusté de
    0,1 dans le mur (pas de fente de lumière) ; cadre affleurant autour (épaisseur c), 0,3 plus saillant que le panneau."""
    def W(A0, A1, P0, P1, Z0, Z1):
        q0, q1 = sorted((F + s * P0, F + s * P1))
        return (A0, A1, q0, q1, Z0, Z1) if axe == "y" else (q0, q1, A0, A1, Z0, Z1)
    a0, a1, z0, z1 = a_c - larg / 2, a_c + larg / 2, z_c - haut / 2, z_c + haut / 2
    if cadre:
        box(cadre, zone, W(a0 - c, a1 + c, -(ep - 0.1) - 0.3, 0.1, z0 - c, z1 + c),
            trous=[W(a0, a1, -3, 1, z0, z1)], enterre=False)
    pc = (0.1 - (ep - 0.1)) / 2
    centre = (a_c, F + s * pc, z_c) if axe == "y" else (F + s * pc, a_c, z_c)
    normale = (0.0, -float(s)) if axe == "y" else (-float(s), 0.0)
    PANNEAUX[nom] = {"centre": centre, "larg": larg, "haut": haut, "ep": ep, "normale": normale,
                     "couleur": couleur, "zone": zone, "texte": texte, "couleur_texte": couleur_texte}

def panneau_libre(nom, centre, larg, haut, cap_deg, couleur, zone, texte=None, ep=0.6, couleur_texte=(255, 255, 255)):
    fx, fy = compas(cap_deg)
    PANNEAUX[nom] = {"centre": tuple(map(float, centre)), "larg": larg, "haut": haut, "ep": ep,
                     "normale": (fx, fy), "couleur": couleur, "zone": zone, "texte": texte,
                     "couleur_texte": couleur_texte}

def marqueur(nom, pos, regard=None, taille=(1.0, 1.0, 1.0), rotY=None, **attrs):
    """marqueur = Part invisible créée par l'installeur (conventions du pilote) : pos = CENTRE de la Part (repère
    Blender), regard = direction horizontale (x, y) de son LookVector, taille = Size Roblox (X, Y, Z) ; rotY (degrés)
    à la place du regard pour les caisses de décor (X = longueur de la caisse)."""
    MARQUEURS.append({"nom": nom, "pos": tuple(float(v) for v in pos),
                      "regard": None if regard is None else tuple(float(v) for v in regard),
                      "taille": tuple(float(v) for v in taille), "rotY": rotY, "attrs": attrs})

# --- ouverture encadrée + niche (reprise de l'« ouverture » de GRIDLOCK v3, adaptée à une niche) ---
def baie(axe, F, s, zone, a0, a1, zh, cadres, pc=2.0, pr=8.0, neon=None):
    """ouverture de a0..a1 (le long du mur) et 0..zh dans un mur dont la face avant est à F, s = sens vers
    l'intérieur ; cadres = [(famille, épaisseur)] de l'intérieur vers l'extérieur, AFFLEURANTS (dans le plan du mur),
    profonds de pc ; niche de profondeur pr derrière l'ouverture, fond = panneau néon si neon. Tenon caché autour du
    cadre extérieur (ferme la jointure : pas de filet blanc). Renvoie les trous à creuser dans le mur hôte."""
    def W(A0, A1, P0, P1, Z0, Z1):
        q0, q1 = sorted((F + s * P0, F + s * P1))
        return (A0, A1, q0, q1, Z0, Z1) if axe == "y" else (q0, q1, A0, A1, Z0, Z1)
    ia0, ia1, izh = a0, a1, zh
    for fam, c in cadres:
        oa0, oa1, ozh = ia0 - c, ia1 + c, izh + c
        box(fam, zone, W(oa0, oa1, 0, pc, 0, ozh), trous=[W(ia0, ia1, -1, pc + 1, -3, izh)])
        ia0, ia1, izh = oa0, oa1, ozh
    t, m = TENON, pc * 0.25
    box(cadres[-1][0], zone, W(ia0 - t, ia1 + t, m, pc - m, 0, izh + t),
        trous=[W(ia0 + t, ia1 - t, m - 1, pc - m + 1, -3, izh - t)], visuel=True)
    trous = [W(ia0, ia1, -1, pc, -3, izh), W(a0, a1, pc - 0.5, pr, -3, zh)]
    if neon:
        box("neon", neon, W(a0, a1, pr - 1, pr, 0, zh))
    return trous

def corniche(fam, zone, b, larg=1.0, fam_dessous=None):
    """corniche = anneau de « larg » de large posé sur le haut d'un bloc (même emprise, affleurant) : le toit du bloc
    reste de sa couleur (comme le pavillon de GRIDLOCK). Tenon caché en anneau (couleur du bloc) à cheval sur la
    jointure, en retrait de 0,1 des faces : jamais de filet blanc."""
    x0, x1, y0, y1, z0, z1 = b
    box(fam, zone, b, trous=[(x0 + larg, x1 - larg, y0 + larg, y1 - larg, z0 - 1, z1 + 1)], enterre=False)
    t = TENON
    box(fam_dessous or fam, zone, (x0 + t, x1 - t, y0 + t, y1 - t, z0 - t, z0 + t),
        trous=[(x0 + larg - t, x1 - larg + t, y0 + larg - t, y1 - larg + t, z0 - 1, z0 + 1)], visuel=True, enterre=False)

def caisse_bois(zone, x0, y0, z0=0):
    # caisse en bois 4 x 4 x 4 de GRIDLOCK (cadre 0,6, panneaux en retrait de 0,14), sur la grille de 4
    x1, y1, z1 = x0 + 4, y0 + 4, z0 + 4
    assert x0 % 4 == 0 and y0 % 4 == 0 and z0 % 4 == 0, "caisse hors grille"
    c, r = 0.6, 0.14
    creux = [
        (x0 - 1, x0 + r, y0 + c, y1 - c, z0 + c, z1 - c), (x1 - r, x1 + 1, y0 + c, y1 - c, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 - 1, y0 + r, z0 + c, z1 - c), (x0 + c, x1 - c, y1 - r, y1 + 1, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 + c, y1 - c, z1 - r, z1 + 1),
    ]
    box("caisse", zone, (x0, x1, y0, y1, z0, z1), creux=creux)

# =========================================================================================================
# LE PLAN
# =========================================================================================================
D = 80          # face intérieure de l'enceinte : sol jouable 160 x 160
H_MUR = 16      # enceinte (multiple de 4 : croix coupées en T sur l'arête du haut)
YF = 48         # face avant de la porte de l'arène (nord)
XT, HT = 28, 42 # tour centrale de la porte : demi-largeur, hauteur (corniche orange au-dessus, +2)
HC = 28         # ailes de la porte (corniche orange au-dessus, +2)

# --- sol (une dalle ; les incrustations y sont creusées) et enceinte (UN seul bloc lavande, comme GRIDLOCK) ---
SOL = box("sol", "Centre", (-D, D, -D, D, -2, 0), enterre=False)
box("mur", "Enceinte", (-D - 4, D + 4, -D - 4, D + 4, 0, H_MUR), trous=[(-D, D, -D, D, -3, H_MUR + 1)])

# ---------------------------------------------------------------------------------------------------------
# NORD : LA PORTE DE L'ARÈNE — PLAY au milieu (titre au-dessus), RANKED à droite, BATTLE PASS à gauche
# ---------------------------------------------------------------------------------------------------------
XC = 38         # centre des portails latéraux (RANKED à +XC, écran du passe à -XC)
LP, HP = 10, 17 # demi-largeur et hauteur du passage PLAY (le plus grand : c'est là qu'on va jouer)
LR, HR = 7, 14  # demi-largeur et hauteur du passage RANKED
trous_tour = baie("y", YF, +1, "Facade", -LP, LP, HP, [("orange", 2.0)], pc=2, pr=8, neon="Jouer")
box("bleu", "Facade", (-XT, XT, YF, D, 0, HT), trous=trous_tour)
corniche("orange", "Facade", (-XT, XT, YF, D, HT, HT + 2), fam_dessous="bleu")
trous_est = baie("y", YF, +1, "Classe", XC - LR, XC + LR, HR, [("violet", 1.4), ("or", 1.0)], pc=2, pr=8, neon="Classe")
box("bleu", "Facade", (XT, D, YF, D, 0, HC), trous=trous_est)
corniche("orange", "Facade", (XT, D, YF, D, HC, HC + 2), fam_dessous="bleu")
box("bleu", "Facade", (-D, -XT, YF, D, 0, HC))
corniche("orange", "Facade", (-D, -XT, YF, D, HC, HC + 2), fam_dessous="bleu")
# bannières orange de part et d'autre du portail PLAY (dos incrusté de 0,1 dans la tour)
for sx in (-1, 1):
    box("orange", "Facade", (sx * 20 - 2.5, sx * 20 + 2.5, YF - 0.5, YF + 0.1, 6, 24), enterre=False)
    box("blanc", "Facade", (sx * 20 - 2.5, sx * 20 + 2.5, YF - 0.6, YF + 0.1, 24, 25), enterre=False)
# tapis orange bordé de blanc devant / dans le portail PLAY, tapis violet bordé d'or du portail RANKED
def tapis(fam, bord, x0, x1, ya, yb):
    incruste(fam, [rect(x0, x1, ya, yb)])
    incruste(bord, [[(x0 - 1, ya - 1), (x1 + 1, ya - 1), (x1 + 1, YF), (x1, YF), (x1, ya), (x0, ya), (x0, YF), (x0 - 1, YF)]])
tapis("orange", "blanc", -LP, LP, YF - 8, YF + 7)
tapis("violet", "or", XC - LR, XC + LR, YF - 12, YF + 7)
# couronne d'or au-dessus de l'enseigne RANKED (posée sur la façade, dos incrusté de 0,1)
prisme("or", "Classe", [couronne_2d(7.0, 3.6)], -0.1, 0.8,
       rep=((XC - 3.5, YF, 23.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)))
# enseignes et titre
panneau("Enseigne_Titre", "y", YF, +1, 0, 33.6, 50, 8.6, (250, 250, 255), "Facade", cadre="orange", c=1.0,
        texte="SIXSHOT REVOLVERS", couleur_texte=(255, 121, 38))
panneau("Enseigne_Jouer", "y", YF, +1, 0, 23.6, 20, 6.0, (255, 121, 38), "Facade", texte="PLAY")
panneau("Enseigne_Classe", "y", YF, +1, XC, 19.8, 15, 4.8, (120, 64, 240), "Classe", cadre="or", texte="RANKED")
# BATTLE PASS : grand écran (paliers écrits par le pilote) dans un cadre cyan, enseigne au-dessus
panneau("Tableau_Passe", "y", YF, +1, -XC, 10.6, 26, 13, ECRAN, "Passe", cadre="cyan", c=1.2, texte="BATTLE PASS TIERS")
panneau("Enseigne_Passe", "y", YF, +1, -XC, 22.0, 17, 4.8, (25, 195, 235), "Passe", texte="BATTLE PASS")

# ---------------------------------------------------------------------------------------------------------
# EST : LA BOUTIQUE — bâtiment blanc, niche encadrée de rose, comptoir rose, étagères, auvent rayé rose / blanc
# ---------------------------------------------------------------------------------------------------------
XB = 56
trous_bout = baie("x", XB, +1, "Boutique", -12, 12, 12, [("rose", 1.2)], pc=2, pr=7)
box("blanc", "Boutique", (XB, D, -16, 16, 0, 24), trous=trous_bout)
corniche("rose", "Boutique", (XB, D, -16, 16, 24, 26), fam_dessous="blanc")
box("rose", "Boutique", (XB - 3, XB + 7, -12, 12, 0, 3.4))                 # comptoir (dépasse de 3 devant)
box("blanc", "Boutique", (XB - 3, XB + 7, -12, 12, 3.4, 4.0))              # dessus du comptoir
for zz in (6.6, 9.6):
    box("blanc", "Boutique", (XB + 5, XB + 7, -12, 12, zz, zz + 0.4))      # étagères (d'un mur à l'autre)
for i in range(7):                                                         # auvent rayé (7 bandes de 4)
    f = "rose" if i % 2 == 0 else "blanc"
    box(f, "Boutique", (XB - 6, XB, -14 + 4 * i, -10 + 4 * i, 13.6, 14.4))
    box(f, "Boutique", (XB - 6, XB - 5.2, -14 + 4 * i, -10 + 4 * i, 12.6, 13.6))   # lambrequin
# marchandises : paquets cadeaux et piles de pièces sur les étagères et le comptoir
for j, (yy, ff) in enumerate(((-9.5, "rouge"), (-5.5, "cyan"), (5.5, "vert"), (9.5, "violet"))):
    box(ff, "Boutique", (XB + 5.3, XB + 6.7, yy - 0.7, yy + 0.7, 7.0, 8.4), enterre=False)
    box(ff, "Boutique", (XB + 5.3, XB + 6.7, -yy - 0.7, -yy + 0.7, 10.0, 11.4), enterre=False)
for yy in (-2.0, 0.0, 2.0):
    revol("or", "Boutique", XB + 6.0, yy, [(0, 6.9), (0.6, 6.9), (0.6, 7.0 + 0.5 * (2 + abs(yy))), (0, 7.0 + 0.5 * (2 + abs(yy)))], n=16)
for yy in (-7.0, 7.5):
    revol("or", "Boutique", XB - 1.2, yy, [(0, 3.9), (0.7, 3.9), (0.7, 5.1), (0, 5.1)], n=16)
box("gris", "Boutique", (XB - 1.4, XB + 1.0, -2, 2, 4.0, 5.6), enterre=False)                # caisse enregistreuse
panneau("Enseigne_Boutique", "x", XB, +1, 0, 19.4, 18, 5.4, (255, 80, 165), "Boutique", texte="SHOP")

# ---------------------------------------------------------------------------------------------------------
# OUEST : L'ARMURERIE — bâtiment blanc, niche encadrée de bleu : râtelier de 6 revolvers, casiers, présentoir
# ---------------------------------------------------------------------------------------------------------
XA = -56
trous_arm = baie("x", XA, -1, "Inventaire", -14, 14, 13, [("bleu", 1.2)], pc=2, pr=8)
box("blanc", "Inventaire", (-D, XA, -20, 20, 0, 24), trous=trous_arm)
corniche("bleu", "Inventaire", (-D, XA, -20, 20, 24, 26), fam_dessous="blanc")
FOND_ARM = XA - 8          # mur du fond de la niche (x = -64)
box("bleu", "Inventaire", (FOND_ARM - 0.1, FOND_ARM + 0.5, -9, 9, 2, 11.2), enterre=False)   # panneau du râtelier
for k, (fam, yy, zz) in enumerate((("orange", -8.4, 7.4), ("cyan", -2.7, 7.4), ("violet", 3.0, 7.4),
                                   ("or", -8.4, 3.2), ("rose", -2.7, 3.2), ("vert", 3.0, 3.2))):
    prisme(fam, "Inventaire", [revolver_2d(1.0)], -0.05, 0.4,
           rep=((FOND_ARM + 0.5, yy, zz), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
for sy in (-1, 1):          # casiers contre les côtés de la niche (portes = rainures, aérations)
    y0, y1 = sorted((sy * 12, sy * 14))
    face_y = y0 if sy > 0 else y1
    creux = []
    for xx in (FOND_ARM + 2, FOND_ARM + 4):
        creux.append((xx - 0.07, xx + 0.07, face_y - 0.1 if sy > 0 else face_y - 1, face_y + 1 if sy > 0 else face_y + 0.1, 0.4, 8.6))
    for x0 in (FOND_ARM, FOND_ARM + 2, FOND_ARM + 4):
        for zz in (7.2, 7.7):
            creux.append((x0 + 0.5, x0 + 1.5, face_y - 0.1 if sy > 0 else face_y - 1, face_y + 1 if sy > 0 else face_y + 0.1, zz, zz + 0.2))
    box("bleu", "Inventaire", (FOND_ARM, FOND_ARM + 6, y0, y1, 0, 9), creux=creux)
# présentoir de l'arme équipée : socle rond blanc et cyan devant la niche
XP = -48
revol("cyan", "Inventaire", XP, 0, [(0, -0.5), (2.4, -0.5), (2.4, 0.5), (0, 0.5)], groupe="presentoir",
      col=[("cyl", (XP, 0, 2.4, 0, 3.4))])
revol("blanc", "Inventaire", XP, 0, [(0, 0.4), (1.8, 0.4), (1.8, 3.0), (0, 3.0)], groupe="presentoir")
revol("cyan", "Inventaire", XP, 0, [(0, 2.9), (2.2, 2.9), (2.2, 3.4), (0, 3.4)], groupe="presentoir")
panneau("Enseigne_Inventaire", "x", XA, -1, 0, 19.4, 20, 5.4, (62, 130, 255), "Inventaire", texte="INVENTORY")

# ---------------------------------------------------------------------------------------------------------
# SUD : LE MUR DES CLASSEMENTS — 5 grands tableaux (12 x 16) dans des cadres or, enseigne au-dessus
# ---------------------------------------------------------------------------------------------------------
YH = -60
box("blanc", "Classements", (-44, 44, -D, YH, 0, 30))
corniche("or", "Classements", (-44, 44, -D, YH, 30, 32), fam_dessous="blanc")
TABLEAUX = ["Classe", "Kills", "Serie", "Victoires", "SuiteVictoires"]
TITRES = {"Classe": "TOP RANK", "Kills": "TOP KILLS", "Serie": "TOP STREAK", "Victoires": "TOP WINS",
          "SuiteVictoires": "TOP WIN STREAK"}
for i, nom in enumerate(TABLEAUX):
    # face au mur (regard vers le sud), la gauche du joueur est à l'est : TOP RANK à gauche, lu dans l'ordre
    panneau("Tableau_" + nom, "y", YH, -1, 30 - 15 * i, 11.0, 12, 16, ECRAN, "Classements", cadre="or", c=1.0,
            texte=TITRES[nom])
panneau("Enseigne_Classements", "y", YH, -1, 0, 24.6, 36, 6.2, (255, 188, 40), "Classements", texte="LEADERBOARDS")

# ---------------------------------------------------------------------------------------------------------
# SUD-EST : LA COUR DES CAISSES — 5 socles en arc autour du point d'interaction, sapin de Noël, dépôt vert
# ---------------------------------------------------------------------------------------------------------
MC = (42.0, -28.0)          # point d'interaction de la cour (Marqueur_Zone_Caisses)
R_ARC = 22.0                # socles à 22 du point d'interaction, 33° d'écart : >= 4 studs entre deux socles
CAP_NOEL = 148
SOCLES = [("Starter", 82, "vert"), ("Outlaw", 115, "bleu"), ("Noel", CAP_NOEL, "rouge"), ("Bounty", 181, "violet"),
          ("Vault", 214, "orange")]
SOCLE_POS = {}
for nom, cap, fam in SOCLES:
    dx, dy = compas(cap)
    cx, cy = MC[0] + R_ARC * dx, MC[1] + R_ARC * dy
    SOCLE_POS[nom] = (cx, cy)
    if nom == "Noel":
        continue
    # socle de présentation : plinthe de couleur, fût blanc, plateau de couleur (dessus à 3,2)
    revol(fam, "Caisses", cx, cy, [(0, -0.5), (3.6, -0.5), (3.6, 0.6), (0, 0.6)], n=40, groupe="socle_" + nom,
          col=[("cyl", (cx, cy, 3.6, 0, 3.2))])
    revol("blanc", "Caisses", cx, cy, [(0, 0.5), (3.0, 0.5), (3.0, 2.7), (0, 2.7)], n=40, groupe="socle_" + nom)
    revol(fam, "Caisses", cx, cy, [(0, 2.6), (3.4, 2.6), (3.4, 3.2), (0, 3.2)], n=40, groupe="socle_" + nom)
    marqueur("Socle_Caisse_" + nom, (cx, cy, 3.2), (-dx, -dy), Caisse=nom)
# socle de Noël : plus grand, sur un tapis de neige, plinthe rouge, fût blanc, plateau or, guirlande d'ampoules
NX, NY = SOCLE_POS["Noel"]
dxn, dyn = compas(CAP_NOEL)
revol("blanc", "Noel", NX, NY, [(0, -0.5), (4.8, -0.5), (4.8, 0.2), (4.5, 0.55), (4.2, 0.8), (0, 0.8)], n=40,
      groupe="socle_Noel", col=[("cyl", (NX, NY, 4.8, 0, 0.8))])
revol("rouge", "Noel", NX, NY, [(0, 0.7), (4.0, 0.7), (4.0, 1.6), (0, 1.6)], n=40, groupe="socle_Noel",
      col=[("cyl", (NX, NY, 4.0, 0.8, 3.8))])
revol("blanc", "Noel", NX, NY, [(0, 1.5), (3.4, 1.5), (3.4, 3.2), (0, 3.2)], n=40, groupe="socle_Noel")
revol("or", "Noel", NX, NY, [(0, 3.1), (3.9, 3.1), (3.9, 3.8), (0, 3.8)], n=40, groupe="socle_Noel")
for i in range(14):
    a = TAU * i / 14
    sphere(("rouge", "or", "vert", "blanc")[i % 4] if i % 4 != 3 else "cyan", "Noel",
           (NX + 3.55 * math.cos(a), NY + 3.55 * math.sin(a), 2.35), 0.32)
marqueur("Socle_Caisse_Noel", (NX, NY, 3.8), (-dxn, -dyn), Caisse="Noel")
# sapin de Noël derrière le socle (pot rouge, 3 étages, étoile d'or, boules), cadeaux au pied : une seule
# collision ronde (r 6,2) englobe le sapin ET ses cadeaux (aucune fente entre eux)
TX, TY = MC[0] + 37.2 * dxn, MC[1] + 37.2 * dyn
revol("rouge", "Noel", TX, TY, [(0, -0.5), (2.4, -0.5), (2.4, 1.6), (2.7, 1.6), (2.7, 2.3), (0, 2.3)], n=32,
      groupe="sapin", col=[("cyl", (TX, TY, 6.2, 0, 16.0))])
for (rb, z0, z1) in ((5.2, 2.2, 8.6), (4.0, 6.8, 12.0), (2.8, 10.4, 15.2)):
    revol("vert", "Noel", TX, TY, [(0, z0), (rb, z0), (rb * 0.18, z1), (0, z1)], n=32, groupe="sapin")
prisme("or", "Noel", [etoile_2d(1.5, 0.62)], -0.3, 0.3, rep=repere_cap(TX, TY, 16.5, CAP_NOEL + 180))
for i in range(16):
    a = TAU * i / 16 * 2.3
    h = 3.4 + 0.72 * i
    rr = 5.2 * (1 - (h - 2.2) / 13.0) + 0.15
    rr = max(rr, 1.0)
    sphere(("rouge", "or", "cyan", "blanc")[i % 4], "Noel", (TX + rr * math.cos(a), TY + rr * math.sin(a), h), 0.42)
for (gx, gy, gs, gh, gf, gr) in ((-4.3, 1.6, 2.4, 2.0, "rouge", "or"), (-2.0, -4.0, 2.0, 1.6, "vert", "rouge"),
                                 (3.2, -3.0, 2.2, 2.4, "cyan", "blanc")):
    x0, y0 = TX + gx - gs / 2, TY + gy - gs / 2
    box(gf, "Noel", (x0, x0 + gs, y0, y0 + gs, 0, gh), trous_col=[(x0 - 1, x0 + gs + 1, y0 - 1, y0 + gs + 1, -1, gh + 1)])
    box(gr, "Noel", (x0 - 0.05, x0 + gs + 0.05, y0 + gs / 2 - 0.3, y0 + gs / 2 + 0.3, 0, gh + 0.05), visuel=True,
        enterre=False, enveloppe=True)
# le dépôt (bâtiment blanc, corniche verte, porte de garage) contre l'enceinte est, enseigne CRATES
XD = 72
box("blanc", "Caisses", (XD, D, -D, -16, 0, 20), trous=baie("x", XD, +1, "Caisses", -46, -30, 8, [("vert", 1.2)],
                                                           pc=1.2, pr=2.6))
corniche("vert", "Caisses", (XD, D, -D, -16, 20, 22), fam_dessous="blanc")
creux_porte = [(XD + 1.6 - 0.12, XD + 3, -46, -30, zz, zz + 0.16) for zz in (1.6, 3.2, 4.8, 6.4)]
box("blanc", "Caisses", (XD + 1.6, XD + 2.6, -46, -30, 0, 8), creux=creux_porte)                  # porte roulante
panneau("Enseigne_Caisses", "x", XD, +1, -38, 13.4, 20, 5.6, (40, 200, 100), "Caisses", texte="CRATES")

# piles de caisses de décor (le pilote y pose des copies des caisses du jeu) : 4,5 x 3,2 x 3,2 supposées
CAISSE_L, CAISSE_H, CAISSE_P = 4.5, 3.2, 3.2
PILES = [
    # (x, y, rotation Y en degrés (0 = grand côté le long de x), [types de bas en haut]) : rangées serrées contre
    # les murs, loin des socles et du sapin (aucune fente où l'on se coince)
    (XD - 1.9, -70.6, 90, ["Bounty", "Outlaw"]),
    (XD - 1.9, -75.2, 90, ["Starter", "Starter", "Vault"]),
    (66.0, -D + 1.9, 0, ["Outlaw", "Starter"]),
    (61.4, -D + 1.9, 0, ["Starter"]),
    (56.8, -D + 1.9, 0, ["Starter", "Bounty", "Vault"]),
    (52.2, -D + 1.9, 0, ["Outlaw"]),
    (47.6, -D + 1.9, 0, ["Starter", "Starter"]),
    (45.9, -63.0, 90, ["Starter", "Outlaw"]),                  # au bout du mur des classements (0,3 d'écart : la caisse tournée de 6° ne rentre pas dans le mur)
    (45.9, -67.6, 90, ["Bounty"]),
]
DECO = []
for k, (x, y, rot, types) in enumerate(PILES, 1):
    for n, t in enumerate(types):
        DECO.append({"pos": (x, y, CAISSE_H * n), "rot": rot + (6 if n % 2 else 0), "type": t, "pile": k, "niveau": n})
# pyramide (2 en bas, 1 au-dessus) devant la rangée du mur sud
for (x, y) in ((59.1, -D + 5.1), (54.5, -D + 5.1)):
    DECO.append({"pos": (x, y, 0.0), "rot": 0, "type": "Starter", "pile": len(PILES) + 1, "niveau": 0})
DECO.append({"pos": (56.8, -D + 5.1, CAISSE_H), "rot": 0, "type": "Outlaw", "pile": len(PILES) + 1, "niveau": 1})
for i, d in enumerate(DECO, 1):
    # Part de la taille de la caisse, centrée sur la caisse ; rotY : rotation autour de la verticale (Blender z
    # anti-horaire = CFrame.Angles(0, rotY, 0) dans Roblox) ; LookVector = (-sin, 0, -cos) => cap Blender -rotY
    x, y, zb = d["pos"]
    marqueur("Deco_Caisse_%d" % i, (x, y, zb + CAISSE_H / 2), compas(-d["rot"]),
             taille=(CAISSE_L, CAISSE_H, CAISSE_P), rotY=d["rot"], Type=d["type"], Echelle=1.0, Pile=d["pile"],
             Niveau=d["niveau"])

# ---------------------------------------------------------------------------------------------------------
# SUD-OUEST : LA TRIBUNE (4 marches de 1 stud) et 3 cartouches géantes (or / cuivre)
# ---------------------------------------------------------------------------------------------------------
for k in range(4):
    e = -44 - 4 * k
    box("bleu" if k < 3 else "orange", "Tribune", (-D, e, -D, e, k, k + 1), enterre=(k == 0))

def cartouche(zone, cx, cy, z0, h, r):
    zc = z0 + h * 0.6
    revol("or", zone, cx, cy, [(0, z0 - 0.1), (r * 1.1, z0 - 0.1), (r * 1.1, z0 + 0.55), (r * 0.93, z0 + 0.7),
                               (r * 0.93, z0 + 0.95), (r, z0 + 1.1), (r * 0.97, zc), (0, zc)], n=32,
          groupe="cartouche%g" % cx, col=[("cyl", (cx, cy, r * 1.1, z0, z0 + h))])
    prof = [(0, zc - 0.1), (r * 0.9, zc - 0.1)]
    for f, k in ((0.0, 0.9), (0.2, 0.89), (0.42, 0.82), (0.62, 0.68), (0.8, 0.47), (0.92, 0.26), (1.0, 0.0)):
        prof.append((r * k, zc + (z0 + h - zc) * f + (0.001 if f == 0 else 0)))
    revol("orange", zone, cx, cy, prof, n=32, groupe="cartouche%g" % cx)

cartouche("Tribune", -D + 2.9, -D + 2.9, 4, 16, 2.6)
cartouche("Tribune", -D + 2.3, -D + 13.4, 4, 12, 2.1)
cartouche("Tribune", -D + 13.4, -D + 2.3, 4, 12, 2.1)

# ---------------------------------------------------------------------------------------------------------
# PRÈS DE L'APPARITION : le KIOSQUE À CADEAUX (DAILY REWARDS) et la BORNE des réglages (SETTINGS)
# ---------------------------------------------------------------------------------------------------------
# kiosque tourné vers l'est (face à la place, lu à ~20° depuis le centre), assez à l'ouest pour ne cacher ni
# l'écran du BATTLE PASS (caméra de jeu derrière le perso) ni la niche de l'armurerie
KX, KY = -40.0, 16.0
def kb(u0, u1, v0, v1, z0, z1):
    """boîte du kiosque en coordonnées locales : u = vers l'avant (l'est), v = vers le nord"""
    return (KX + u0, KX + u1, KY + v0, KY + v1, z0, z1)
box("rouge", "Recompenses", kb(-4, 4, -4, 4, 0, 3.2))
box("blanc", "Recompenses", kb(-4, 4, -4, 4, 3.2, 3.8))
box("blanc", "Recompenses", kb(-4, -3, -4, 4, 3.8, 9.2))                                # fond
for v0 in (-4, 3):
    box("or", "Recompenses", kb(3, 4, v0, v0 + 1, 3.8, 9.2))                            # poteaux avant
for i in range(5):                                                                     # toit rayé
    box("rouge" if i % 2 == 0 else "blanc", "Recompenses", kb(-5, 5, -5 + 2 * i, -3 + 2 * i, 9.2, 10.2))
for v0 in (-3.5, 2.5):
    box("or", "Recompenses", kb(3, 4, v0, v0 + 1, 10.2, 13.8), enterre=False)           # supports de l'enseigne
panneau("Enseigne_Recompenses", "x", KX + 4, -1, KY, 12.8, 12, 3.6, (235, 45, 65), "Recompenses",
        texte="DAILY REWARDS")
# cadeaux sur le toit (derrière l'enseigne) et sur le comptoir
box("rouge", "Recompenses", kb(-3, 1, -2, 2, 10.2, 13.6), enterre=False)
box("or", "Recompenses", kb(-3.06, 1.06, -0.4, 0.4, 10.2, 13.66), visuel=True, enterre=False, enveloppe=True)
for (va, vb) in ((-2.06, -0.4), (0.4, 2.06)):
    box("or", "Recompenses", kb(-1.4, -0.6, va, vb, 10.2, 13.66), visuel=True, enterre=False, enveloppe=True)
box("vert", "Recompenses", kb(-2.2, 0.2, -1.2, 1.2, 13.6, 15.6), enterre=False)
for dv in (-0.55, 0.55):
    sphere("or", "Recompenses", (KX - 1.0, KY + dv, 13.95), 0.5)
for (v0, ff) in ((-2.4, "vert"), (1.2, "cyan")):
    box(ff, "Recompenses", kb(1.0, 2.4, v0, v0 + 1.4, 3.8, 5.2), enterre=False)
# borne des réglages : pilier gris, écran cyan, enseigne, engrenage blanc au sommet
BX, BY = 36.0, 16.0            # hors de la ligne de vue apparition -> RANKED
box("gris", "Reglages", (BX - 1.2, BX + 1.2, BY - 1.2, BY + 1.2, 0, 4.4))
box("cyan", "Reglages", (BX - 1.6, BX - 1.1, BY - 0.8, BY + 0.8, 2.4, 3.9), enterre=False, visuel=True)
box("gris", "Reglages", (BX - 0.4, BX + 0.4, BY - 0.4, BY + 0.4, 4.4, 10.0), enterre=False)
panneau("Enseigne_Reglages", "x", BX - 0.4, +1, BY, 6.6, 8, 2.6, (130, 142, 175), "Reglages", c=0.6,
        texte="SETTINGS")
prisme("blanc", "Reglages", engrenage_2d(), -0.6, 0.6, rep=((BX, BY, 11.0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)))

# ---------------------------------------------------------------------------------------------------------
# COINS NORD-EST / NORD-OUEST : petits stands de tir (cibles au mur, ligne de tir au sol, caisses en bois)
# ---------------------------------------------------------------------------------------------------------
for sx in (-1, 1):
    zone = "TirE" if sx > 0 else "TirO"
    for yy in (27.0, 35.0, 43.0):
        for (r0, r1, fam) in ((0.0, 0.9, "orange"), (0.9, 1.9, "blanc"), (1.9, 2.9, "orange"), (2.9, 3.5, "blanc")):
            loops = [cercle(0, 0, r1, 32)] if r0 == 0 else [cercle(0, 0, r1, 32), cercle(0, 0, r0, 32)]
            prisme(fam, zone, loops, -0.1, 0.4, rep=((sx * D, yy, 7.0), (0, 1, 0), (0, 0, 1), (-sx, 0, 0)))
    for i in range(5):                                   # ligne de tir (tirets orange au sol, s'arrête avant les caisses)
        y0 = 22 + 4.4 * i
        incruste("orange", [rect(sx * 62 - 0.6, sx * 62 + 0.6, y0, y0 + 2.6)])
    xa = 56 if sx > 0 else -60
    caisse_bois(zone, xa, YF - 4)
    caisse_bois(zone, xa, YF - 4, 4)
    caisse_bois(zone, xa + 4 * sx, YF - 4)

# ---------------------------------------------------------------------------------------------------------
# LA PLACE : barillet de revolver incrusté (6 chambres orange, anneau et moyeu bleus) + chemins de chevrons
# ---------------------------------------------------------------------------------------------------------
incruste("bleu", [cercle(0, 0, 18.0, 64), cercle(0, 0, 16.4, 64)])
incruste("bleu", [cercle(0, 0, 2.4, 24)])
R_CH = 10.5
for k in range(6):
    dx, dy = compas(60 * k)
    incruste("orange", [cercle(R_CH * dx, R_CH * dy, 3.4, 32), cercle(R_CH * dx, R_CH * dy, 2.5, 32)])

def chemin(fam, depart, arrivee, n, pas=6.0, debut=2.4, bords=True):
    """couloir vers une zone : n chevrons tous les « pas » studs + 2 lignes de bord (0,6 de large, à ±4,6 de l'axe)"""
    (x0, y0), (x1, y1) = depart, arrivee
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    ang = math.atan2(uy, ux)
    for i in range(n):
        d = debut + pas * i
        incruste(fam, [chevron(x0 + ux * d, y0 + uy * d, ang, W=6.2, H=3.0, T=2.2)])
    if bords:
        fin = debut + pas * (n - 1) + 2.4
        for sgn in (-1, 1):
            px, py = -uy * 4.6 * sgn, ux * 4.6 * sgn
            pts = [(x0 + px + ux * a - uy * b * sgn, y0 + py + uy * a + ux * b * sgn) for (a, b) in
                   ((0.4, -0.3), (fin, -0.3), (fin, 0.3), (0.4, 0.3))]
            incruste(fam, [pts])

chemin("orange", (0, 20), (0, YF), 3, debut=3.0, bords=False)                     # PLAY (le tapis prend le relais)
chemin("violet", (20 * compas(30)[0], 20 * compas(30)[1]), (XC, YF - 13), 4)      # RANKED
chemin("cyan", (20 * compas(-30)[0], 20 * compas(-30)[1]), (-XC, YF - 8), 4)     # BATTLE PASS
chemin("rose", (20, 0), (XB, 0), 4)                                                # SHOP
chemin("bleu", (-20, 0), (XA, 0), 3)                                               # INVENTORY
chemin("vert", (20 * compas(124)[0], 20 * compas(124)[1]), MC, 4)                 # CRATES
chemin("or", (0, -20), (0, YH), 4)                                                 # LEADERBOARDS

# ---------------------------------------------------------------------------------------------------------
# DÉCOR LOINTAIN (hors du sol jouable, sans collision) : gradins de l'arène derrière la porte, 4 projecteurs
# ---------------------------------------------------------------------------------------------------------
for (x0, y0, y1, h) in ((-112, D + 4, 100, 36), (-104, 100, 112, 44), (-96, 112, 124, 54)):
    box("mur", "Lointain", (x0, -x0, y0, y1, 0, h), visuel=True)
    box("orange", "Lointain", (x0, -x0, y0, y1, h, h + 2), trous=[(x0 + 1, -x0 - 1, y0 + 1, y1 - 1, h - 1, h + 3)],
        visuel=True, enterre=False)
for (px, py) in ((-104, 132), (104, 132)):
    box("gris", "Lointain", (px - 1.2, px + 1.2, py - 1.2, py + 1.2, 0, 70), visuel=True)
    box("gris", "Lointain", (px - 5, px + 5, py - 1.6, py + 1.6, 70, 76), visuel=True, enterre=False)
    # face lumineuse tournée vers la place (incrustée de 0,1 dans la tête du projecteur)
    yn = (py - 2.0, py - 1.5) if py > 0 else (py + 1.5, py + 2.0)
    box("neon", "Projecteur", (px - 4.2, px + 4.2) + yn + (70.8, 75.2), visuel=True, enterre=False)

# ---------------------------------------------------------------------------------------------------------
# APPARITIONS ET POINTS D'INTERACTION
# ---------------------------------------------------------------------------------------------------------
SPAWNS = []
for k in range(6):
    dx, dy = compas(60 * k)
    SPAWNS.append((R_CH * dx, R_CH * dy, 0.0))          # dans les 6 chambres du barillet
for k in range(6):
    dx, dy = compas(30 + 60 * k)
    SPAWNS.append((5.4 * dx, 5.4 * dy, 0.0))            # entre les chambres, près du moyeu
REGARD_SPAWN = (0.0, 1.0)                                # vers les portails (nord)
for i, (x, y, z) in enumerate(SPAWNS, 1):
    # Part 2 x 1 x 2 centrée sur le point au sol (dessus du sol), LookVector = regard
    marqueur("Marqueur_Spawn_%d" % i, (x, y, z), REGARD_SPAWN, taille=(2.0, 1.0, 2.0))

ZONES = {
    # zone : (position au sol où l'on se tient, regard vers l'objet)
    "Jouer": ((0.0, YF, 0.0), (0.0, 1.0)),
    "Classe": ((XC, YF, 0.0), (0.0, 1.0)),
    "Passe": ((-XC, YF - 8, 0.0), (0.0, 1.0)),
    "Boutique": ((XB - 7, 0.0, 0.0), (1.0, 0.0)),
    "Inventaire": ((XP + 6, 0.0, 0.0), (-1.0, 0.0)),
    "Caisses": ((MC[0], MC[1], 0.0), compas(CAP_NOEL)),
    "Classements": ((0.0, YH + 10, 0.0), (0.0, -1.0)),
    "Recompenses": ((KX + 6, KY, 0.0), (-1.0, 0.0)),
    "Reglages": ((BX - 4.5, BY, 0.0), (1.0, 0.0)),
}
for z, (pos, reg) in ZONES.items():
    marqueur("Marqueur_Zone_" + z, pos, reg)
PRESENTOIR = ((XP, 0.0, 5.4), (1.0, 0.0))
marqueur("Presentoir_Arme", PRESENTOIR[0], PRESENTOIR[1])
# volumes des seuils des portails (entrer dedans = lancer la partie / le classé) : largeur du passage x 8 x 3,
# juste derrière le seuil (dans la niche, de y = YF à YF + 3), LookVector = vers l'intérieur du portail
PORTAILS = {"Jouer": (0.0, 16.0), "Classe": (float(XC), 12.0)}
for z, (cx, larg) in PORTAILS.items():
    marqueur("Portail_" + z, (cx, YF + 1.5, 4.0), (0.0, 1.0), taille=(larg, 8.0, 3.0))
# marqueurs des panneaux (le pilote y colle un SurfaceGui Face = Front) : Part (largeur, hauteur, 0,2) dont la face
# arrière est 0,05 DEVANT la surface visible du panneau, LookVector = normale (vers le joueur)
for nom, pa in PANNEAUX.items():
    cx, cy, cz = pa["centre"]
    nx, ny = pa["normale"]
    d = pa["ep"] / 2 + 0.05 + 0.1
    marqueur(nom, (cx + nx * d, cy + ny * d, cz), (nx, ny), taille=(pa["larg"], pa["haut"], 0.2))

# lumière proposée : celle de GRIDLOCK (même DA), au format de la table `lumiere` des CARTES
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
# COLLISIONS (boîtes exactes, rampes, cylindres) — repère Blender, converties au format Roblox dans le JSON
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
    return [tuple(c) for c in cellules]

def solides_collision():
    """[(fam, zone, type, données)] : exactement ce qui part dans le JSON (type box / rampe / cyl)"""
    out = []
    for p in PIECES:
        if p["t"] == "box":
            if p["visuel"]:
                continue
            for c in decouper(*p["b"], p["trous"] + p["trous_col"]):
                out.append((p["fam"], p["zone"], "box", c))
        elif p["t"] == "rampe":
            out.append((p["fam"], p["zone"], "rampe", (p["b"], p["haut"])))
        else:
            for (t, d) in p.get("col", []):
                out.append((p["fam"], p["zone"], t, tuple(d)))
    return out

def vers_roblox(x, y, z):
    # FBX -Z avant / Y haut : Blender (x, y, z) -> Roblox (x, z, -y)  (vérifié avec les marqueurs à l'import)
    return [round(x, 3) + 0.0, round(z, 3) + 0.0, round(-y, 3) + 0.0]

def regard_roblox(r):
    return [round(r[0], 4) + 0.0, 0.0, round(-r[1], 4) + 0.0]

def collisions():
    out = []
    for fam, zone, t, d in solides_collision():
        if t == "box":
            x0, x1, y0, y1, z0, z1 = d
            out.append({"t": "box", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                        "s": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "fam": fam, "zone": zone})
        elif t == "rampe":
            (x0, x1, y0, y1, z0, z1), haut = d
            out.append({"t": "rampe", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                        "s": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "haut": haut, "fam": fam,
                        "zone": zone})
        else:
            cx, cy, r, z0, z1 = d
            out.append({"t": "cyl", "c": vers_roblox(cx, cy, (z0 + z1) / 2), "h": round(z1 - z0, 3),
                        "d": round(2 * r, 3), "fam": fam, "zone": zone})
    return out

# =========================================================================================================
# CONTRÔLES DU PLAN
# =========================================================================================================
def boites_visuelles():
    """volumes visibles en boîtes : boîtes découpées (comme GRIDLOCK) ; pour les pièces rondes, leurs volumes de
    collision (cylindres -> boîte englobante seulement contre les boîtes)"""
    sol = []
    for i, p in enumerate(PIECES):
        if p["colli"]:
            continue
        if p["t"] == "box":
            if p.get("enveloppe"):
                continue
            sol += [(i, p["fam"], p.get("groupe"), b) for b in decouper(*p["b"], p["trous"] + p["trous_col"])]
        elif p["t"] == "rampe":
            sol.append((i, p["fam"], None, p["b"]))
    return sol

def verifier_chevauchements():
    # deux boîtes visibles qui se chevauchent en volume = faces superposées (scintillement en jeu) : liste vide attendue
    solides = boites_visuelles()
    soucis = []
    E = 0.15        # les incrustations voulues (dos des panneaux, tenons : 0,1) ne comptent pas
    for a in range(len(solides)):
        ia, fa, ga, A = solides[a]
        for b in range(a + 1, len(solides)):
            ib, fb, gb, B = solides[b]
            if ia == ib:
                continue
            if all(min(A[k + 1], B[k + 1]) - max(A[k], B[k]) > E for k in (0, 2, 4)):
                soucis.append((fa, A, fb, B))
    # pièces rondes : cylindres de collision de groupes différents qui s'interpénètrent, ou qui entrent dans une boîte
    cyl = []
    for i, p in enumerate(PIECES):
        for (t, d) in p.get("col", []) if p["t"] in ("prisme", "revol") else []:
            if t == "cyl":
                cyl.append((i, p.get("groupe") or i, d))
    for a in range(len(cyl)):
        ia, ga, (xa, ya, ra, za0, za1) = cyl[a]
        for b in range(a + 1, len(cyl)):
            ib, gb, (xb, yb, rb, zb0, zb1) = cyl[b]
            if ga == gb:
                continue
            if math.hypot(xa - xb, ya - yb) < ra + rb - E and min(za1, zb1) - max(za0, zb0) > E:
                soucis.append(("cyl", cyl[a][2], "cyl", cyl[b][2]))
        for (ib, fb, gb, B) in solides:
            if PIECES[ib]["fam"] == "sol":
                continue
            qx, qy = min(max(xa, B[0]), B[1]), min(max(ya, B[2]), B[3])
            if math.hypot(xa - qx, ya - qy) < ra - E and min(za1, B[5]) - max(za0, B[4]) > E:
                soucis.append(("cyl", cyl[a][2], fb, B))
    return soucis

def couvert(p):
    # 0,5 si une autre boîte est posée pile sur le dessus de p et recouvre toute sa surface (sans trou au-dessus)
    x0, x1, y0, y1, z0, z1 = p["b"]
    if p["fam"] in ("sol", "caisse") or p["visuel"]:
        return 0.0
    for q in PIECES:
        if q is p or q["t"] != "box" or q["fam"] == "caisse" or q["visuel"] or q["colli"] or abs(q["b"][4] - z1) > 1e-6:
            continue
        a0, a1, b0, b1, c0, c1 = q["b"]
        if not (a0 <= x0 and a1 >= x1 and b0 <= y0 and b1 >= y1):
            continue
        if any(t[0] < x1 and t[1] > x0 and t[2] < y1 and t[3] > y0 and t[4] < z1 + 0.5 and t[5] > z1 for t in q["trous"]):
            continue
        if a0 == x0 or a1 == x1 or b0 == y0 or b1 == y1:
            # boîte du dessus affleurante sur un côté : pas de surépaisseur (faces de côté superposées) ; tenon caché
            return 0.0
        return min(0.5, (c1 - c0) * 0.5)
    return 0.0

def tenons_de_jointure():
    # pièce posée pile sur un bloc de même section (corniches, comptoir) : tenon caché de la couleur du bloc, en
    # retrait de 0,1 sur les côtés et de 0,1 dans chaque pièce => jamais de filet blanc à la jointure
    for p in list(PIECES):
        if p["t"] != "box" or p["fam"] in ("sol", "caisse") or p["visuel"] or p["colli"]:
            continue
        x0, x1, y0, y1, z0, z1 = p["b"]
        for q in list(PIECES):
            if q is p or q["t"] != "box" or q["fam"] == "caisse" or q["visuel"] or q["colli"] or abs(q["b"][4] - z1) > 1e-6:
                continue
            a0, a1, b0, b1 = q["b"][:4]
            if a0 <= x0 and a1 >= x1 and b0 <= y0 and b1 >= y1 and (a0 == x0 or a1 == x1 or b0 == y0 or b1 == y1) \
                    and not q["trous"] and min(x1 - x0, y1 - y0) > 0.6:
                box(p["fam"], p["zone"], (x0 + TENON, x1 - TENON, y0 + TENON, y1 - TENON, z1 - TENON, z1 + TENON),
                    visuel=True, enterre=False)

tenons_de_jointure()

def bas_visuel(p):
    # pied enterré de 1 stud dans le sol (sauf sol, caisses en bois, pièces cachées et pièces posées en hauteur)
    z0 = p["b"][4]
    if p["t"] == "box" and z0 == 0 and p["fam"] not in ("sol", "caisse") and not p["visuel"] and p.get("enterre", True):
        return z0 - ENTERRE
    return z0

SECTEUR = {"Facade": "Nord", "Classe": "Nord", "Passe": "Nord", "Jouer": "Nord", "TirE": "Nord", "TirO": "Nord",
           "Recompenses": "Nord", "Reglages": "Nord", "Boutique": "Milieu", "Inventaire": "Milieu", "Sol": "Milieu",
           "Classements": "Sud", "Caisses": "Sud", "Tribune": "Sud"}

def zone_mesh(p):
    # regroupement des MeshParts : famille + grand secteur ; Noël à part (à retirer après les fêtes), néons par zone
    if p["fam"] == "neon":
        return "Neon_" + p["zone"]
    return "%s_%s" % (p["fam"].capitalize(), SECTEUR.get(p["zone"], p["zone"]))

# =========================================================================================================
# CONSTRUCTION DANS BLENDER (en arrière-plan ; dans le Blender du user, on y ajoute le résultat : lobby_direct.py)
# =========================================================================================================
def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def scene_et_collection():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    if bpy.context.window:
        bpy.context.window.scene = sc
    # LEÇON : on détache (sans rien supprimer) toute collection qui n'est pas à nous, on ne vide que la nôtre
    for c in list(sc.collection.children):
        if c.name not in (COLL, COLL_APERCU):
            sc.collection.children.unlink(c)
    col = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc, col

def materiau(fam):
    nom = "Lobby_" + fam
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
        img.image = bpy.data.images.load(chemin, check_existing=True)
        nt.links.new(img.outputs["Color"], mix.inputs[6])
    else:
        mix.inputs[6].default_value = (1, 1, 1, 1)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    chemin_n = chemin.replace(".png", "_normal.png") if chemin else None
    if chemin_n and os.path.exists(chemin_n):
        imn = nt.nodes.new("ShaderNodeTexImage")
        imn.image = bpy.data.images.load(chemin_n, check_existing=True)
        imn.image.colorspace_settings.is_data = True
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(imn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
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

def bm_rampe(bm, x0, x1, y0, y1, zb, zh, haut):
    if haut in ("+x", "-x"):
        xh = x1 if haut == "+x" else x0
        xb = x0 if haut == "+x" else x1
        P = [(xb, y0, zb), (xh, y0, zb), (xh, y0, zh), (xb, y1, zb), (xh, y1, zb), (xh, y1, zh)]
    else:
        yh = y1 if haut == "+y" else y0
        yb = y0 if haut == "+y" else y1
        P = [(x0, yb, zb), (x0, yh, zb), (x0, yh, zh), (x1, yb, zb), (x1, yh, zb), (x1, yh, zh)]
    v = [bm.verts.new(p) for p in P]
    out = []
    for f in [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]:
        try:
            out.append(bm.faces.new([v[i] for i in f]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=out)
    return out

def bm_prisme(bm, loops, w0, w1, rep=REP_SOL):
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

def bm_revol(bm, cx, cy, profil, n=32):
    anneaux = []
    for (r, z) in profil:
        if r < 1e-6:
            anneaux.append([bm.verts.new((cx, cy, z))])
        else:
            anneaux.append([bm.verts.new((cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n), z)) for i in range(n)])
    faces = []
    for a, b in zip(anneaux, anneaux[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            faces += [bm.faces.new([a[0], b[i], b[(i + 1) % n]]) for i in range(n)]
        elif len(b) == 1:
            faces += [bm.faces.new([a[i], a[(i + 1) % n], b[0]]) for i in range(n)]
        else:
            faces += [bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]) for i in range(n)]
    if len(anneaux[0]) > 1:
        faces.append(bm.faces.new(anneaux[0][::-1]))
    if len(anneaux[-1]) > 1:
        faces.append(bm.faces.new(anneaux[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return faces

def objet_coupe(col, remplir):
    mc = bpy.data.meshes.new("coupe")
    bc = bmesh.new()
    remplir(bc)
    bc.to_mesh(mc)
    bc.free()
    oc = bpy.data.objects.new("coupe", mc)
    col.objects.link(oc)
    oc.hide_render = True
    oc.hide_set(True)
    return oc

def objet_piece(p, col, col_coupes):
    me = bpy.data.meshes.new("tmp")
    bm = bmesh.new()
    if p["t"] == "box":
        x0, x1, y0, y1, z0, z1 = p["b"]
        bm_boite(bm, x0, x1, y0, y1, bas_visuel(p), z1 + couvert(p))
    elif p["t"] == "rampe":
        bm_rampe(bm, *p["b"], p["haut"])
    elif p["t"] == "prisme":
        bm_prisme(bm, p["loops"], p["w0"], p["w1"], p["rep"])
    elif p["t"] == "revol":
        bm_revol(bm, p["cx"], p["cy"], p["profil"], p["n"])
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=p["subdiv"], radius=p["r"],
                                   matrix=mathutils.Matrix.Translation(p["c"]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("tmp_" + p["fam"], me)
    col.objects.link(ob)
    temps = []
    for t in p.get("trous", []) + p.get("creux", []):
        temps.append(objet_coupe(col, lambda bc, t=t: bm_boite(bc, *t)))
    for oc in temps:
        mod = ob.modifiers.new("trou", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = oc
    if p is SOL and col_coupes is not None:
        # incrustations : tous les contours creusés d'un coup (opérande = collection de prismes de z -1 à +1)
        mod = ob.modifiers.new("incrustations", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.operand_type = "COLLECTION"
        mod.collection = col_coupes
    if p["fam"] == "caisse":
        bev = ob.modifiers.new("biseau", "BEVEL")
        bev.width = BISEAU_CAISSE
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(30)
        bev.use_clamp_overlap = True
        bev.harden_normals = True
    return ob, temps

def uv_piece(me, p):
    """UV alignés sur le monde (texture de 8 studs) ; pièces rondes : déroulé cylindrique autour de leur axe ;
    caisses en bois : une variante entière de l'atlas par face (comme GRIDLOCK)"""
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    rond = p["t"] in ("revol", "sphere") or p.get("uv") == "cyl"
    if rond:
        cx, cy = (p["cx"], p["cy"]) if p["t"] == "revol" else ((p["c"][0], p["c"][1]) if p["t"] == "sphere" else p["centre"])
        R = max(r for r, z in p["profil"]) if p["t"] == "revol" else (p["r"] if p["t"] == "sphere" else p["rayon"])
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        if p["fam"] == "caisse":
            c = f.calc_center_median() - n * 0.5
            cell = [math.floor(c[i] / TUILE_CAISSE) * TUILE_CAISSE for i in range(3)]
            h = (int(cell[0]) * 73856093) ^ (int(cell[1]) * 19349663) ^ (int(cell[2]) * 83492791) ^ (ax * 2654435761) ^ (int(n[ax] > 0) * 40503)
            h = abs(h) // 7
            k, rot = h % 4, (h // 4) % 2
            for l in f.loops:
                co = l.vert.co
                loc = [min(max((co[i] - cell[i]) / TUILE_CAISSE, 0.0), 1.0) for i in range(3)]
                a, b = {2: (loc[0], loc[1]), 0: (loc[1], loc[2]), 1: (loc[0], loc[2])}[ax]
                if rot:
                    a, b = b, 1 - a
                l[uv].uv = (((k % 2) + 0.004 + a * 0.992) * 0.5, ((k // 2) + 0.004 + b * 0.992) * 0.5)
            continue
        if rond and abs(n.z) < 0.75:
            angs = [math.atan2(l.vert.co.y - cy, l.vert.co.x - cx) for l in f.loops]
            if max(angs) - min(angs) > math.pi:
                angs = [a + TAU if a < 0 else a for a in angs]
            for l, a in zip(f.loops, angs):
                l[uv].uv = (a * R / TUILE_TEX, l.vert.co.z / TUILE_TEX)
            continue
        for l in f.loops:
            co = l.vert.co
            if ax == 2:
                u, v = co.x, co.y
            elif ax == 0:
                u, v = co.y, co.z
            else:
                u, v = co.x, co.z
            l[uv].uv = (u / TUILE_TEX, v / TUILE_TEX)
    bm.to_mesh(me)
    bm.free()

TRIANGLES = {}

def construire():
    sc, col = scene_et_collection()
    mats = {f: materiau(f) for f in FAMILLES if f != "neon"}
    for z, rgb in NEON.items():
        mats["neon_" + z] = materiau_uni("Lobby_neon_" + z, rgb, emission=2.5)
    # prismes des incrustations (z -1 .. +1), creusés dans la dalle du sol
    col_coupes = bpy.data.collections.get("Lobby_Coupes") or bpy.data.collections.new("Lobby_Coupes")
    if col_coupes.name not in sc.collection.children:
        sc.collection.children.link(col_coupes)
    for o in list(col_coupes.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for loops in COUPES_SOL:
        objet_coupe(col_coupes, lambda bc, loops=loops: bm_prisme(bc, loops, -1.0, 1.0))
    objs, temps_tous = [], []
    for p in PIECES:
        if p["colli"]:
            continue
        ob, temps = objet_piece(p, col, col_coupes)
        objs.append((p, ob))
        temps_tous += temps
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    groupes = {}
    for p, ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        uv_piece(me, p)
        groupes.setdefault(zone_mesh(p), []).append((p, me))
    for o in [ob for _, ob in objs] + temps_tous + list(col_coupes.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.collection.children.unlink(col_coupes)
    bpy.data.collections.remove(col_coupes)
    TRIANGLES.clear()
    for cle, lst in sorted(groupes.items()):
        bm = bmesh.new()
        for p, me in lst:
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(cle)
        bm.to_mesh(me)
        bm.free()
        fam = lst[0][0]["fam"]
        me.materials.append(mats["neon_" + lst[0][0]["zone"]] if fam == "neon" else mats[fam])
        ob = bpy.data.objects.new(cle, me)
        col.objects.link(ob)
        TRIANGLES[cle] = len(me.polygons)
    # panneaux (enseignes, tableaux) : pièces visibles à part, à leur nom exact
    for nom, pa in PANNEAUX.items():
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        nx, ny = pa["normale"]
        bm_boite_orientee(bm, pa["centre"], (-ny, nx, 0.0), (0.0, 0.0, 1.0), (nx, ny, 0.0), pa["larg"], pa["haut"], pa["ep"])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(materiau_uni("Lobby_panneau_" + nom, pa["couleur"]))
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        TRIANGLES[nom] = len(me.polygons)
    # marqueurs : petits cubes (les 4 d'orientation + ceux du lobby qui n'ont pas déjà une pièce à leur nom)
    orient = [("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)), ("Marqueur_Z", (0, 0, 50))]
    for nom, pos in orient + [(m["nom"], m["pos"]) for m in MARQUEURS if m["nom"] not in PANNEAUX]:
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        bm_boite(bm, pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        ob.hide_render = True
        ob.display_type = "WIRE"
    visuels = {k: v for k, v in TRIANGLES.items()}
    print("TOTAL", sum(visuels.values()), "triangles,", len(visuels), "MeshParts visuels,", len(PIECES), "pièces,",
          len(collisions()), "collisions,", len(MARQUEURS), "marqueurs")
    print("chevauchements :", verifier_chevauchements() or "aucun")
    return sc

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
            cx, cy, cz = pa["centre"]
            nx, ny = pa["normale"]
            s = pa["ep"] / 2
            out[nom[len(prefixe):]] = {
                "centre": marq[nom]["pos"], "taille": [pa["larg"], pa["haut"]], "normale": regard_roblox((nx, ny)),
                "surface": R(cx + nx * s, cy + ny * s, cz), "centre_panneau": R(cx, cy, cz), "epaisseur": pa["ep"],
                "couleur": list(pa["couleur"]), "texte": pa["texte"]}
        return out
    return {
        "repere": "Roblox, origine = centre du sol (dessus du sol à Y = 0), Y = haut ; Blender (x, y, z) -> (x, z, -y)",
        "collisions": collisions(),
        "spawns": [{"nom": "Marqueur_Spawn_%d" % i, "pos": R(x, y, z), "pos_perso": R(x, y, z + 3.2),
                    "regard": regard_roblox(REGARD_SPAWN)} for i, (x, y, z) in enumerate(SPAWNS, 1)],
        "regard": regard_roblox(REGARD_SPAWN),
        "zones": {z: {"pos": R(*pos), "regard": regard_roblox(reg)} for z, (pos, reg) in ZONES.items()},
        "portails": {z: {"centre": marq["Portail_" + z]["pos"], "taille": marq["Portail_" + z]["taille"],
                         "regard": marq["Portail_" + z]["regard"]} for z in PORTAILS},
        "enseignes": panneaux("Enseigne_"),
        "tableaux": panneaux("Tableau_"),
        "socles": {m["nom"][len("Socle_Caisse_"):]: {"pos": marq[m["nom"]]["pos"], "regard": marq[m["nom"]]["regard"]}
                   for m in MARQUEURS if m["nom"].startswith("Socle_Caisse_")},
        "deco_caisses": [{"nom": m["nom"], "pos": marq[m["nom"]]["pos"], "rotY": m["rotY"], "type": m["attrs"]["Type"],
                          "echelle": m["attrs"]["Echelle"], "taille": list(m["taille"]), "pile": m["attrs"]["Pile"],
                          "niveau": m["attrs"]["Niveau"]} for m in MARQUEURS if m["nom"].startswith("Deco_Caisse_")],
        "presentoir": {"pos": R(*PRESENTOIR[0]), "regard": regard_roblox(PRESENTOIR[1])},
        "marqueurs": marq,
        "familles": {f: list(v[2]) for f, v in FAMILLES.items()},
        "images_familles": {f: v[0] for f, v in FAMILLES.items()},
        "neon": {z: list(c) for z, c in NEON.items()},
        "demi": D,
        "lumiere": LUMIERE,
    }

def exporter(dossier):
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "lobby_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees(), f, separators=(",", ":"), ensure_ascii=False)
    col = bpy.data.collections[COLL]
    vl = bpy.context.view_layer
    vl.update()
    for o in list(vl.objects):
        if o is not None:
            o.select_set(False)
    for o in col.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Lobby.fbx"), use_selection=True,
                             object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)

if __name__ == "__main__":
    construire()
    if "--" in sys.argv:
        exporter(sys.argv[sys.argv.index("--") + 1])
