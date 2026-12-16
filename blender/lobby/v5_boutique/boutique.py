# -*- coding: utf-8 -*-
# LOBBY v5 de « SixShot Revolvers » — LA BOUTIQUE 3D (agent BOUTIQUE 3D, 2026-12-13)
# Contrat : docs/lobby_v5/CONTRAT_BOUTIQUE3D.md ; DA : docs/lobby_v5/DA.md (« salon d'hiver ») ; format des pièces :
# docs/lobby_v5/INTERFACES.md §5. Journal : docs/lobby_v5/boutique3d/JOURNAL.md.
#
# CE QUE C'EST (vu depuis la place) : une vitrine de boutique haut de gamme encastrée dans le pan de mur de la
# boutique (cap 104, est-sud-est) :
#   - un grand PORTAIL graphite aux angles hauts arrondis, liseré de champagne brossé et souligné d'un filet de
#     lumière or (la couleur de repère de la BOUTIQUE) qui dessine l'ouverture ;
#   - au-dessus (z 15,4 -> 18,4), l'ENSEIGNE « SHOP » n'est PAS à moi : elle est à l'agent LOBBY 3D (PLAN.md v2 §2) ;
#   - dedans, une NICHE en voûte douce (profondeur 7) : fond en lattes de chêne clair, plafond ivoire avec un disque
#     de lumière chaude au-dessus de la vedette, gorges lumineuses le long des parois ;
#   - au fond, au centre, un ÉCRAN encadré de graphite et de champagne : le code y fait défiler les vraies offres
#     (VIP, luck, caisses, pièces, couleurs à 10 Robux...) — marqueur Marqueur_Boutique_Ecran ;
#   - devant, au centre, la VEDETTE : un socle rond ivoire et champagne à anneau lumineux, au-dessus duquel le code
#     fait flotter et tourner l'offre vedette (caisse de Noël, ...) dans un anneau de champagne qui tourne
#     (Anim_Boutique_Halo) — marqueurs Marqueur_Boutique_Vedette, Marqueur_Pivot_Boutique_Halo ;
#   - de chaque côté, un PRÉSENTOIR : meuble bas graphite (piles de pièces d'or modélisées sur le dessus), deux
#     étagères de verre à chant champagne et filet lumineux, où le code pose de vraies caisses (à gauche) et de vrais
#     revolvers (à droite) — marqueurs Marqueur_Boutique_Etagere_G1/G2/D1/D2 ;
#   - à l'avant, un GARDE-CORPS de verre sur un socle de chêne, main courante champagne (on ne rentre pas dans la
#     vitrine : une vitre invisible au droit du garde-corps la ferme ; règle du lobby fermé : PLAN.md v2 §4).
#
# REPÈRE : celui du lobby (INTERFACES §5) : x = est, y = nord, z = haut, origine = centre de la place (dessus du sol
# z = 0), 1 unité = 1 stud ; Roblox = (x, z, -y). La boutique est construite dans le repère de SON PAN :
#   u = vers la droite (vu de la place), w = vers la place (w = 0 : nu du mur), z = haut ; u = 0 au milieu du pan.
# Emplacement : docs/lobby_v5/lobby3d/PLAN.md v2 (l'enceinte garde le plan v4) : pan Boutique cap 104, apothème 48 ;
# emprise réservée : u -12,5 .. 9,8 (repère du PLAN, u = 0 au pied du pan), w -7,0 .. 6,0, z 0 .. 15,0. Ici u = 0 au
# milieu du pan (u du PLAN = u d'ici + U_DECALAGE = u - 1,34) : la boutique (±11,07) tient dans l'emprise.
#
# EN DIRECT (Blender du user, scène LV5_Boutique, préfixe LV5_Boutique_) :
#   p = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_boutique\boutique.py"
#   G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
#   G["construire"]("LV5_Boutique", etapes=["portail"])     # puis "niche", "ecran", "presentoirs", "vedette", ...
# EN ARRIÈRE-PLAN : blender -b --factory-startup -P boutique.py -- <dossier>   (construit tout, exporte FBX + JSON)
# SANS BLENDER (contrôles, JSON) : python -I boutique.py --plan
import json, math, os, sys

try:
    import bpy, bmesh, mathutils
except ImportError:          # contrôles hors Blender
    bpy = bmesh = mathutils = None

SCENE = "LV5_Boutique"
PREF = "LV5_Boutique_"
PIECE = "Boutique"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_boutique"
FBX_NOM = "LV5_Boutique.fbx"
JSON_NOM = "boutique_donnees.json"
TUILE = 8.0                  # UV : 1 unité de texture = 8 studs (comme la v4), projection « boîte » en coordonnées du monde

# =========================================================================================================
# EMPLACEMENT : le pan de la boutique (plan v4 : cap 104, apothème 48)
# =========================================================================================================
PANS_V4 = [(0.0, 44.0, "Jouer"), (40.0, 48.0, "Classe"), (72.0, 48.0, "Passe"), (104.0, 48.0, "Boutique"),
           (130.0, 48.0, "Podium"), (152.0, 48.0, "T_Classe"), (166.0, 48.0, "T_Kills"), (180.0, 48.0, "T_Serie"),
           (194.0, 48.0, "T_Victoires"), (208.0, 48.0, "T_SuiteVictoires"), (230.0, 48.0, "Fontaine"),
           (256.0, 48.0, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]
CAP = 104.0
APOTHEME = 48.0
U_DECALAGE = None            # None = milieu du pan v4 (entre ses deux coins) ; sinon u du centre de la boutique


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def _intersection(p, q):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)


N_PAN = compas(CAP)                            # normale sortante (vers le mur)
U_PAN = (N_PAN[1], -N_PAN[0])                  # droite vue de la place
W_PAN = (-N_PAN[0], -N_PAN[1])                 # vers la place
F_PAN = (APOTHEME * N_PAN[0], APOTHEME * N_PAN[1])
if U_DECALAGE is None:
    _i = [p[2] for p in PANS_V4].index("Boutique")
    _cg = _intersection(PANS_V4[_i - 1][:2], PANS_V4[_i][:2])
    _cd = _intersection(PANS_V4[_i][:2], PANS_V4[(_i + 1) % len(PANS_V4)][:2])
    _ul = (_cg[0] - F_PAN[0]) * U_PAN[0] + (_cg[1] - F_PAN[1]) * U_PAN[1]
    _ur = (_cd[0] - F_PAN[0]) * U_PAN[0] + (_cd[1] - F_PAN[1]) * U_PAN[1]
    U_DECALAGE = (_ul + _ur) / 2
    DEMI_PAN = (_ur - _ul) / 2                 # 12,42 : la boutique (±11) tient dans le pan
else:
    DEMI_PAN = None
O_PAN = (F_PAN[0] + U_DECALAGE * U_PAN[0], F_PAN[1] + U_DECALAGE * U_PAN[1])


def monde(u, w, z):
    """repère de la boutique (u, w, z) -> repère du lobby (Blender)"""
    return (O_PAN[0] + u * U_PAN[0] + w * W_PAN[0], O_PAN[1] + u * U_PAN[1] + w * W_PAN[1], z)


def dir_monde(du, dw, dz):
    return (du * U_PAN[0] + dw * W_PAN[0], du * U_PAN[1] + dw * W_PAN[1], dz)


def roblox(p):
    return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]


ROT_Y = round(math.degrees(math.atan2(U_PAN[1], U_PAN[0])) % 360, 3)   # orientation Roblox (Y) d'une boîte du pan

# =========================================================================================================
# COTES (repère du pan). Tout est ici : changer une cote change le visuel, les marqueurs ET les collisions.
# =========================================================================================================
DEMI_L = 11.0                # portail : 22 de large
H_PORTAIL = 15.0             # haut du portail (emprise : z <= 15 ; l'enseigne de LOBBY 3D est au-dessus, 15,4 -> 18,4)
R_PORTAIL = 2.4              # rayon des angles hauts du portail
EP_PORTAIL = 1.0             # le portail sort du mur de 1,0
DEMI_O = 9.4                 # ouverture de la niche : 18,8 de large
H_O = 13.0                   # ... 13 de haut
R_O = 1.3                    # rayon des angles hauts de l'ouverture (la niche garde ce profil sur toute sa profondeur)
PROF = 6.8                   # profondeur de la niche (dans le mur ; avec le fond : w >= -7,0, la limite du PLAN)
EP_NICHE = 0.3               # épaisseur de la doublure de la niche
Z_SOL_N = 0.5                # dessus du sol surélevé de la niche
ENTERRE = 0.2                # pieds enterrés dans le sol du lobby (visuel seulement)
# enseigne
# écran du fond
ECR_L, ECR_H, ECR_Z = 10.0, 5.625, 9.4    # surface de l'écran (16:9), centre z
ECR_CADRE = 0.42
W_LATTES0, W_LATTES1 = -PROF + 0.12, -PROF + 0.38     # lattes de chêne du fond
ECR_W0, ECR_W1 = W_LATTES1, W_LATTES1 + 0.4           # cadre de l'écran posé sur les lattes
# présentoirs latéraux (de |u| = BAY0 à DEMI_O)
BAY0 = 5.75
MEUBLE_H = 3.0               # dessus du meuble bas
MEUBLE_W1 = -4.7             # avant du meuble bas (présentoirs profonds de 2 : les caisses y sont plus grandes)
ETAGERES_Z = (5.4, 8.6)      # dessous des 2 étagères de verre
ETAGERE_EP = 0.12
ETAGERE_W0, ETAGERE_W1 = W_LATTES1 + 0.02, -4.6
# vedette
VED_W = -3.0                 # centre du socle (dans la niche)
VED_R = 2.05
VED_HAUT = 2.9               # dessus du socle
VED_Z = 4.8                  # centre de l'objet vedette (flotte au-dessus du socle)
VED_TAILLE = 3.4             # l'objet tient dans un cube de 3,4
HALO_R, HALO_EP, HALO_INCL = 2.45, 0.07, 14.0
# garde-corps
GC_W0, GC_W1 = 0.06, 0.94    # socle de chêne
GC_Z_SOCLE = 0.9
GC_Z_VERRE = 3.05            # haut du verre
GC_Z_MAIN = 3.25             # haut de la main courante

# =========================================================================================================
# FAMILLES (DA « salon d'hiver ») et PIÈCES (une MeshPart par famille ; Anim_* à part)
# =========================================================================================================
FAMILLES = {
    "graphite": (40, 44, 54), "ivoire": (236, 232, 224), "champagne": (205, 175, 125), "bois": (196, 156, 112),
    "verre": (205, 228, 245), "pierre": (200, 200, 204), "led_chaud": (255, 214, 170),
    "neon_boutique": (255, 196, 80), "or": (255, 200, 90),
}
OBJETS = {                   # nom exporté (= MeshPart dans Roblox) -> famille
    "Boutique_Graphite": "graphite", "Boutique_Ivoire": "ivoire", "Boutique_Champagne": "champagne",
    "Boutique_Bois": "bois", "Boutique_Verre": "verre", "Boutique_Pierre": "pierre",
    "Boutique_LedChaud": "led_chaud", "Neon_Boutique": "neon_boutique", "Boutique_Or": "or",
    "Anim_Boutique_Halo": "champagne",
}
BISEAU = {"Boutique_Graphite": (0.06, 2), "Boutique_Ivoire": (0.045, 2), "Boutique_Champagne": (0.02, 1),
          "Boutique_Bois": (0.025, 1), "Boutique_Verre": (0.012, 1), "Boutique_Pierre": (0.04, 1)}   # (largeur, segments)

# =========================================================================================================
# GÉOMÉTRIE (pur Python : listes de sommets / faces par pièce, en repère du pan ; converties à la fin)
# =========================================================================================================
GEO = {}


def _obj(nom):
    if nom not in GEO:
        GEO[nom] = {"v": [], "f": []}
    return GEO[nom]


def ajouter(nom, verts, faces):
    g = _obj(nom)
    k = len(g["v"])
    g["v"].extend(verts)
    g["f"].extend([tuple(i + k for i in f) for f in faces])


def boite(nom, u0, u1, w0, w1, z0, z1):
    v = [(u, w, z) for z in (z0, z1) for w in (w0, w1) for u in (u0, u1)]
    # 0:(u0,w0,z0) 1:(u1,w0,z0) 2:(u0,w1,z0) 3:(u1,w1,z0) 4..7 idem en z1
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    ajouter(nom, v, f)


def arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def chemin_arche(x0, x1, z0, z1, r, n=8):
    """profil en U (plan u, z) : du pied gauche (x0, z0), angle haut gauche, haut, angle haut droit, pied droit"""
    return [(x0, z0)] + arc(x0 + r, z1 - r, r, 180, 90, n) + arc(x1 - r, z1 - r, r, 90, 0, n) + [(x1, z0)]


def rectangle_arrondi(cx, cz, L, H, r, n=6):
    """contour fermé (plan u, z), 4 angles arrondis, sens trigonométrique"""
    x0, x1, z0, z1 = cx - L / 2, cx + L / 2, cz - H / 2, cz + H / 2
    return (arc(x1 - r, z0 + r, r, -90, 0, n) + arc(x1 - r, z1 - r, r, 0, 90, n) + arc(x0 + r, z1 - r, r, 90, 180, n)
            + arc(x0 + r, z0 + r, r, 180, 270, n))


def bande(nom, ext, inte, w0, w1, ferme):
    """volume entre deux profils (u, z) de même nombre de points, épaissi de w0 à w1 (cadre, portail, doublure)"""
    n = len(ext)
    v = []
    for (a, b) in ext:
        v += [(a, w0, b), (a, w1, b)]
    for (a, b) in inte:
        v += [(a, w0, b), (a, w1, b)]
    E0, E1, I0, I1 = (lambda i: 2 * i), (lambda i: 2 * i + 1), (lambda i: 2 * n + 2 * i), (lambda i: 2 * n + 2 * i + 1)
    f = []
    segs = range(n) if ferme else range(n - 1)
    for i in segs:
        j = (i + 1) % n
        f += [(E1(i), E1(j), I1(j), I1(i)), (E0(i), I0(i), I0(j), E0(j)),
              (E0(i), E0(j), E1(j), E1(i)), (I0(i), I1(i), I1(j), I0(j))]
    if not ferme:
        for i in (0, n - 1):
            f.append((E0(i), E1(i), I1(i), I0(i)))
    ajouter(nom, v, f)


def prisme_uz(nom, poly, w0, w1):
    """polygone convexe (u, z) épaissi de w0 à w1"""
    n = len(poly)
    v = [(a, w0, b) for (a, b) in poly] + [(a, w1, b) for (a, b) in poly]
    f = [tuple(range(n)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    ajouter(nom, v, f)


def prisme_uw(nom, poly, z0, z1):
    """polygone convexe (u, w) épaissi de z0 à z1"""
    n = len(poly)
    v = [(a, b, z0) for (a, b) in poly] + [(a, b, z1) for (a, b) in poly]
    f = [tuple(range(n)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    ajouter(nom, v, f)


def revol(nom, cu, cw, prof, n=48):
    """solide de révolution autour de l'axe vertical (cu, cw) ; profil [(r, z)] de bas en haut (r = 0 : sur l'axe)"""
    anneaux = []
    v = []
    for (r, z) in prof:
        if r <= 1e-6:
            anneaux.append([len(v)])
            v.append((cu, cw, z))
        else:
            idx = []
            for i in range(n):
                a = 2 * math.pi * i / n
                idx.append(len(v))
                v.append((cu + r * math.cos(a), cw + r * math.sin(a), z))
            anneaux.append(idx)
    f = []
    for A, B in zip(anneaux, anneaux[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        if len(A) == 1:
            for i in range(n):
                f.append((A[0], B[(i + 1) % n], B[i]))
        elif len(B) == 1:
            for i in range(n):
                f.append((A[i], A[(i + 1) % n], B[0]))
        else:
            for i in range(n):
                j = (i + 1) % n
                f.append((A[i], A[j], B[j], B[i]))
    if len(anneaux[0]) > 1:
        f.append(tuple(reversed(anneaux[0])))
    if len(anneaux[-1]) > 1:
        f.append(tuple(anneaux[-1]))
    ajouter(nom, v, f)


def anneau_plat(nom, cu, cw, r0, r1, z0, z1, n=48):
    """couronne (rondelle) horizontale"""
    v = []
    for (r, z) in ((r0, z0), (r1, z0), (r0, z1), (r1, z1)):
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((cu + r * math.cos(a), cw + r * math.sin(a), z))
    I0, E0, I1, E1 = 0, n, 2 * n, 3 * n
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(I0 + i, I0 + j, E0 + j, E0 + i), (I1 + i, E1 + i, E1 + j, I1 + j),
              (E0 + i, E0 + j, E1 + j, E1 + i), (I0 + i, I1 + i, I1 + j, I0 + j)]
    ajouter(nom, v, f)


def tore(nom, cu, cw, cz, R, r, incl, n=72, m=6):
    """anneau (tore) incliné de incl degrés autour de l'axe u"""
    ci, si = math.cos(math.radians(incl)), math.sin(math.radians(incl))
    v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        for k in range(m):
            b = 2 * math.pi * k / m
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            v.append((cu + x, cw + y * ci - z * si, cz + y * si + z * ci))
    f = []
    for i in range(n):
        for k in range(m):
            i2, k2 = (i + 1) % n, (k + 1) % m
            f.append((i * m + k, i2 * m + k, i2 * m + k2, i * m + k2))
    ajouter(nom, v, f)


def pile_pieces(nom, cu, cw, z0, nb, r=0.42, ep=0.105, n=14):
    """pile de pièces d'or : un seul solide, un chanfrein en haut de chaque pièce (elles accrochent la lumière)"""
    prof = [(0.0, z0), (r - 0.03, z0)]
    for k in range(nb):
        zb = z0 + k * ep
        prof += [(r, zb + ep * 0.72), (r - 0.04, zb + ep)]
    prof.append((0.0, z0 + nb * ep))
    revol(nom, cu, cw, prof, n=n)


def piece_couchee(nom, cu, cw, z0, angle_deg, incl_deg, r=0.42, ep=0.105, n=14):
    """une pièce posée de travers (appuyée contre une pile)"""
    a, t = math.radians(angle_deg), math.radians(incl_deg)
    ax = (math.cos(a), math.sin(a))
    v = []
    for side in (0.0, ep):
        for i in range(n):
            b = 2 * math.pi * i / n
            lx, ly, lz = r * math.cos(b), r * math.sin(b), side
            # inclinaison autour de l'axe (ax) : ly part vers le haut
            ly2, lz2 = ly * math.cos(t) - lz * math.sin(t), ly * math.sin(t) + lz * math.cos(t)
            du = lx * ax[0] - ly2 * ax[1]
            dw = lx * ax[1] + ly2 * ax[0]
            v.append((cu + du, cw + dw, z0 + r * math.sin(t) + lz2))
    f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    ajouter(nom, v, f)


def hauteur_arche(u, demi, h, r):
    """hauteur de l'intérieur de la niche (profil de l'ouverture) à l'abscisse u"""
    du = abs(u) - (demi - r)
    if du <= 0:
        return h
    du = min(du, r)
    return h - r + math.sqrt(max(r * r - du * du, 0.0))


# --- MARQUEURS, COLLISIONS, LUMIÈRES (repère du pan ; convertis en repère Roblox par donnees()) ---
MARQUEURS = []
COLLISIONS = []
LUMIERES = []


def marqueur(nom, u, w, z, taille=(1.0, 1.0, 1.0), regard=(0.0, 1.0, 0.0), **attrs):
    """taille = (largeur le long de u, hauteur, épaisseur le long du regard) ; regard en repère du pan (du, dw, dz)"""
    MARQUEURS.append({"nom": nom, "p": (u, w, z), "taille": taille, "regard": regard, "attributs": attrs})


# =========================================================================================================
# LES ÉTAPES (chacune ajoute ses pièces ; en direct on les montre une par une)
# =========================================================================================================
def etape_portail():
    # portail graphite en U (les pieds plongent sous le sol) ; même nombre de points dedans et dehors
    ext = chemin_arche(-DEMI_L, DEMI_L, -ENTERRE, H_PORTAIL, R_PORTAIL, n=10)
    inte = chemin_arche(-DEMI_O, DEMI_O, -ENTERRE, H_O, R_O, n=10)
    bande("Boutique_Graphite", ext, inte, -0.05, EP_PORTAIL, ferme=False)
    # liseré champagne au bord de l'ouverture (sur la face avant)
    lis = chemin_arche(-DEMI_O - 0.2, DEMI_O + 0.2, -ENTERRE, H_O + 0.2, R_O + 0.2, n=10)
    bande("Boutique_Champagne", lis, inte, EP_PORTAIL - 0.02, EP_PORTAIL + 0.07, ferme=False)
    # filet de lumière or qui dessine l'ouverture (un peu plus loin que le liseré)
    f0 = chemin_arche(-DEMI_O - 0.62, DEMI_O + 0.62, -ENTERRE, H_O + 0.62, R_O + 0.62, n=10)
    f1 = chemin_arche(-DEMI_O - 0.48, DEMI_O + 0.48, -ENTERRE, H_O + 0.48, R_O + 0.48, n=10)
    bande("Neon_Boutique", f0, f1, EP_PORTAIL - 0.02, EP_PORTAIL + 0.035, ferme=False)
    # retour de lumière : un fin liseré champagne sur le contour extérieur du portail (le portail se détache du mur)
    e1 = chemin_arche(-DEMI_L - 0.08, DEMI_L + 0.08, -ENTERRE, H_PORTAIL + 0.08, R_PORTAIL + 0.08, n=10)
    bande("Boutique_Champagne", e1, ext, 0.35, 0.55, ferme=False)
    # (l'ENSEIGNE « SHOP » au-dessus du portail est à LOBBY 3D : marqueur Enseigne_Boutique, z 15,4 -> 18,4)
    # lumière en flaque d'or devant la boutique (sur Rond_Boutique, w = 10,5), depuis le haut du portail
    a = math.atan2(10.5 - (EP_PORTAIL + 0.1), H_O + 1.0)
    marqueur("Marqueur_Boutique_Sol", 0.0, EP_PORTAIL + 0.1, H_O + 1.0, taille=(0.4, 0.4, 0.4),
             regard=(0.0, math.sin(a), -math.cos(a)), Role="lumiere_sol")


def etape_niche():
    # doublure de la niche : le profil de l'ouverture (voûte douce) sur toute la profondeur, + son fond
    inte = chemin_arche(-DEMI_O, DEMI_O, Z_SOL_N - 0.05, H_O, R_O, n=10)
    ext = chemin_arche(-DEMI_O - EP_NICHE, DEMI_O + EP_NICHE, Z_SOL_N - 0.05, H_O + EP_NICHE, R_O + EP_NICHE, n=10)
    bande("Boutique_Ivoire", ext, inte, -PROF - 0.2, -0.05, ferme=False)     # (le portail prend le relais à -0,05)
    fond = chemin_arche(-DEMI_O, DEMI_O, Z_SOL_N - 0.05, H_O, R_O, n=10)
    prisme_uz("Boutique_Graphite", fond, -PROF - 0.2, W_LATTES0)
    # sol surélevé de la niche (pierre claire, comme la place) + nez de marche champagne
    boite("Boutique_Pierre", -DEMI_O, DEMI_O, -PROF - 0.1, 0.02, -ENTERRE, Z_SOL_N)
    # lattes de chêne verticales sur tout le fond (rythme, chaleur)
    pas, larg = 0.46, 0.32
    nb = int((2 * DEMI_O - 0.1) / pas)
    u0 = -nb * pas / 2 + (pas - larg) / 2
    for i in range(nb):
        a = u0 + i * pas
        b = a + larg
        h = min(hauteur_arche(a, DEMI_O, H_O, R_O), hauteur_arche(b, DEMI_O, H_O, R_O)) - 0.06
        boite("Boutique_Bois", a, b, W_LATTES0, W_LATTES1, Z_SOL_N, h)
    # gorges lumineuses : un filet chaud vertical au bord avant de chaque paroi, un filet au bord avant du plafond
    for s in (-1, 1):
        u = s * (DEMI_O - 0.02)
        boite("Boutique_LedChaud", min(u, u - s * 0.06), max(u, u - s * 0.06), -0.55, -0.43, Z_SOL_N + 0.3, H_O - R_O)
    boite("Boutique_LedChaud", -DEMI_O + R_O, DEMI_O - R_O, -0.55, -0.43, H_O - 0.06, H_O + 0.01)
    # plafond : couronne de lumière chaude au-dessus de la vedette (écho de l'anneau qui tourne dessous), cerclée de
    # champagne, cœur graphite avec un petit spot au centre
    anneau_plat("Boutique_LedChaud", 0.0, VED_W, 1.72, 2.0, H_O - 0.07, H_O + 0.02, n=48)
    anneau_plat("Boutique_Champagne", 0.0, VED_W, 2.0, 2.22, H_O - 0.12, H_O + 0.02, n=48)
    revol("Boutique_Graphite", 0.0, VED_W, [(0.0, H_O - 0.04), (1.72, H_O - 0.04), (1.72, H_O + 0.02), (0.0, H_O + 0.02)], n=48)
    revol("Boutique_LedChaud", 0.0, VED_W, [(0.0, H_O - 0.08), (0.34, H_O - 0.08), (0.34, H_O - 0.03), (0.0, H_O - 0.03)], n=24)
    marqueur("Marqueur_Boutique_Spot", 0.0, VED_W, H_O - 0.3, taille=(0.4, 0.4, 0.4), Role="lumiere_vedette")
    marqueur("Marqueur_Boutique_Lumiere", 0.0, -1.2, H_O - 1.6, taille=(0.4, 0.4, 0.4), Role="lumiere_niche")


def etape_ecran():
    # cadre graphite de l'écran posé sur les lattes, liseré champagne autour de la surface
    ext = rectangle_arrondi(0, ECR_Z, ECR_L + 2 * ECR_CADRE, ECR_H + 2 * ECR_CADRE, 0.35, n=5)
    prisme_uz("Boutique_Graphite", ext, ECR_W0, ECR_W1)
    s0 = rectangle_arrondi(0, ECR_Z, ECR_L + 0.24, ECR_H + 0.24, 0.12, n=4)
    s1 = rectangle_arrondi(0, ECR_Z, ECR_L, ECR_H, 0.04, n=4)
    bande("Boutique_Champagne", s0, s1, ECR_W1 - 0.02, ECR_W1 + 0.05, ferme=True)
    # tablette champagne sous l'écran (ligne de force horizontale)
    boite("Boutique_Champagne", -ECR_L / 2 - ECR_CADRE, ECR_L / 2 + ECR_CADRE, ECR_W0, ECR_W1 + 0.1,
          ECR_Z - ECR_H / 2 - ECR_CADRE - 0.12, ECR_Z - ECR_H / 2 - ECR_CADRE)
    marqueur("Marqueur_Boutique_Ecran", 0.0, ECR_W1 + 0.01 - 0.1, ECR_Z, taille=(ECR_L, ECR_H, 0.2), Role="ecran")


def etape_presentoirs():
    for s, cote in ((-1, "G"), (1, "D")):
        ua, ub = sorted((s * BAY0, s * DEMI_O))
        # meuble bas graphite (l'or des pièces y ressort), plinthe graphite en retrait, chant champagne
        boite("Boutique_Graphite", ua, ub, W_LATTES1, MEUBLE_W1, Z_SOL_N + 0.25, MEUBLE_H)
        boite("Boutique_Graphite", ua + 0.1, ub - 0.1, W_LATTES1, MEUBLE_W1 - 0.12, Z_SOL_N - 0.02, Z_SOL_N + 0.27)
        boite("Boutique_Champagne", ua, ub, MEUBLE_W1 - 0.02, MEUBLE_W1 + 0.05, MEUBLE_H - 0.14, MEUBLE_H)
        boite("Boutique_LedChaud", ua + 0.1, ub - 0.1, MEUBLE_W1 - 0.3, MEUBLE_W1 - 0.14, Z_SOL_N + 0.22, Z_SOL_N + 0.27)
        # 2 montants champagne à l'avant, 2 étagères de verre à chant champagne et filet lumineux dessous
        for uu in (ua + 0.08, ub - 0.08):
            boite("Boutique_Champagne", uu - 0.07, uu + 0.07, ETAGERE_W1 - 0.16, ETAGERE_W1 - 0.02, MEUBLE_H,
                  hauteur_arche(uu, DEMI_O, H_O, R_O) - 0.05)
        for k, zb in enumerate(ETAGERES_Z, 1):
            boite("Boutique_Verre", ua + 0.16, ub - 0.16, ETAGERE_W0, ETAGERE_W1, zb, zb + ETAGERE_EP)
            boite("Boutique_Champagne", ua + 0.16, ub - 0.16, ETAGERE_W1, ETAGERE_W1 + 0.05, zb - 0.02, zb + ETAGERE_EP + 0.02)
            boite("Boutique_LedChaud", ua + 0.22, ub - 0.22, ETAGERE_W1 - 0.16, ETAGERE_W1 - 0.06, zb - 0.05, zb)
            # case d'exposition (le code y pose une caisse à gauche, un revolver à droite) : boîte = place libre
            zh = ETAGERES_Z[k] if k < len(ETAGERES_Z) else min(hauteur_arche(ua, DEMI_O, H_O, R_O),
                                                               hauteur_arche(ub, DEMI_O, H_O, R_O))
            haut = min(zh - (zb + ETAGERE_EP) - 0.35, 2.6)
            marqueur("Marqueur_Boutique_Etagere_%s%d" % (cote, k), (ua + ub) / 2, (ETAGERE_W0 + ETAGERE_W1) / 2,
                     zb + ETAGERE_EP + haut / 2, taille=(ub - ua - 0.5, haut, ETAGERE_W1 - ETAGERE_W0 - 0.1),
                     Role="etagere", Cote=cote, Niveau=k, Contenu=("caisse" if cote == "G" else "arme"))
        # pièces d'or sur le meuble bas : 3 piles et 2 pièces couchées
        cu = (ua + ub) / 2
        cw = (W_LATTES1 + MEUBLE_W1) / 2
        # (les pièces restent sur le meuble : centres à |dw| <= 0,5 de son milieu, à |du| <= 1,3 du milieu de la baie)
        for (du, dw, nb) in ((-1.25, 0.3, 4), (-0.42, -0.22, 7), (0.4, 0.2, 10), (1.22, -0.3, 5)):
            pile_pieces("Boutique_Or", cu + s * du, cw + dw, MEUBLE_H, nb)
        piece_couchee("Boutique_Or", cu - s * 0.05, cw + 0.52, MEUBLE_H + 0.02, 90, 66)


def etape_vedette():
    # socle rond : pied champagne, fût ivoire légèrement galbé, collier champagne, dessus graphite, anneau lumineux
    z0 = Z_SOL_N
    revol("Boutique_Champagne", 0.0, VED_W, [(0.0, z0 - 0.02), (VED_R + 0.25, z0 - 0.02), (VED_R + 0.25, z0 + 0.18),
                                             (VED_R + 0.12, z0 + 0.3), (0.0, z0 + 0.3)], n=48)
    revol("Boutique_Ivoire", 0.0, VED_W, [(0.0, z0 + 0.3), (VED_R, z0 + 0.3), (VED_R - 0.04, z0 + 1.2),
                                          (VED_R - 0.12, VED_HAUT - 0.3), (0.0, VED_HAUT - 0.3)], n=48)
    revol("Boutique_Champagne", 0.0, VED_W, [(0.0, VED_HAUT - 0.3), (VED_R - 0.02, VED_HAUT - 0.3),
                                             (VED_R - 0.02, VED_HAUT - 0.14), (0.0, VED_HAUT - 0.14)], n=48)
    revol("Boutique_Graphite", 0.0, VED_W, [(0.0, VED_HAUT - 0.14), (VED_R - 0.1, VED_HAUT - 0.14),
                                            (VED_R - 0.16, VED_HAUT), (0.0, VED_HAUT)], n=48)
    anneau_plat("Neon_Boutique", 0.0, VED_W, VED_R - 0.62, VED_R - 0.42, VED_HAUT - 0.02, VED_HAUT + 0.03, n=48)
    # anneau de champagne qui tourne autour de l'offre vedette (le code l'anime)
    tore("Anim_Boutique_Halo", 0.0, VED_W, VED_Z, HALO_R, HALO_EP, HALO_INCL, n=72, m=6)
    marqueur("Marqueur_Boutique_Vedette", 0.0, VED_W, VED_Z, taille=(VED_TAILLE, VED_TAILLE, VED_TAILLE), Role="vedette",
             Socle=VED_HAUT)
    marqueur("Marqueur_Pivot_Boutique_Halo", 0.0, VED_W, VED_Z, taille=(0.4, 0.4, 0.4), Role="pivot_halo",
             Inclinaison=HALO_INCL)


def etape_garde_corps():
    # socle de chêne, chapeau champagne, verre, main courante champagne, filet lumineux au pied
    boite("Boutique_Bois", -DEMI_O, DEMI_O, GC_W0, GC_W1, -ENTERRE, GC_Z_SOCLE)
    boite("Boutique_Champagne", -DEMI_O, DEMI_O, GC_W0 - 0.04, GC_W1 + 0.04, GC_Z_SOCLE, GC_Z_SOCLE + 0.08)
    boite("Boutique_Verre", -DEMI_O + 0.05, DEMI_O - 0.05, 0.46, 0.54, GC_Z_SOCLE + 0.06, GC_Z_VERRE + 0.04)
    boite("Boutique_Champagne", -DEMI_O, DEMI_O, 0.38, 0.62, GC_Z_VERRE, GC_Z_MAIN)
    boite("Neon_Boutique", -DEMI_O + 0.1, DEMI_O - 0.1, GC_W1 - 0.03, GC_W1 + 0.015, 0.06, 0.16)
    marqueur("Marqueur_Boutique_Balayage", 0.0, 0.62, (GC_Z_SOCLE + GC_Z_VERRE) / 2 + 0.05,
             taille=(2 * DEMI_O - 0.3, GC_Z_VERRE - GC_Z_SOCLE - 0.05, 0.1), Role="balayage")


ETAPES = [("portail", etape_portail), ("niche", etape_niche), ("ecran", etape_ecran),
          ("presentoirs", etape_presentoirs), ("vedette", etape_vedette), ("garde_corps", etape_garde_corps)]


def calculer(etapes=None):
    GEO.clear()
    MARQUEURS.clear()
    COLLISIONS.clear()
    LUMIERES.clear()
    noms = [e for e, _ in ETAPES] if etapes is None else etapes
    for nom, f in ETAPES:
        if nom in noms:
            f()
    # COLLISIONS (règle du lobby fermé, PLAN.md v2 §4 : dessus <= 7,0, ou >= 16,0, ou fermé par un plafond) :
    #  - les 2 montants et le linteau du portail : colonnes jusqu'à z = 16 (le visuel s'arrête à 15 ; le mètre de
    #    plus est hors d'atteinte : on tient au plus à 7,0 et on saute à 15,7) ;
    #  - le garde-corps : dessus à 3,25 (on peut y monter, pas plus haut) ;
    #  - au-dessus du garde-corps, une VITRE INVISIBLE jusqu'au linteau (dessus fermé par le linteau) : personne
    #    n'entre dans la niche (étagères, socle, écran : aucune collision, rien où grimper).
    W_AV = EP_PORTAIL + 0.07
    COLLISIONS.extend([
        {"t": "box", "u": (-DEMI_L - 0.05, -DEMI_O), "w": (-0.3, W_AV), "z": (0.0, 16.0), "role": "montant_gauche"},
        {"t": "box", "u": (DEMI_O, DEMI_L + 0.05), "w": (-0.3, W_AV), "z": (0.0, 16.0), "role": "montant_droit"},
        {"t": "box", "u": (-DEMI_O, DEMI_O), "w": (-0.3, W_AV), "z": (H_O, 16.0), "role": "linteau"},
        {"t": "box", "u": (-DEMI_O, DEMI_O), "w": (GC_W0 - 0.04, GC_W1 + 0.04), "z": (0.0, GC_Z_MAIN), "role": "garde_corps"},
        {"t": "box", "u": (-DEMI_O, DEMI_O), "w": (0.3, 0.7), "z": (GC_Z_MAIN, H_O), "role": "vitre_invisible"},
    ])
    # LUMIÈRES (4 au plus) : posées par l'installeur sur les marqueurs
    LUMIERES.extend([
        {"type": "SpotLight", "marqueur": "Marqueur_Boutique_Spot", "couleur": [255, 236, 214], "portee": 14,
         "luminosite": 3.0, "angle": 48, "face": "Bottom"},
        {"type": "PointLight", "marqueur": "Marqueur_Boutique_Lumiere", "couleur": [255, 214, 170], "portee": 18,
         "luminosite": 1.1},
        {"type": "SurfaceLight", "marqueur": "Marqueur_Boutique_Ecran", "couleur": [150, 190, 255], "portee": 10,
         "luminosite": 0.9, "angle": 110, "face": "Front"},
        {"type": "SpotLight", "marqueur": "Marqueur_Boutique_Sol", "couleur": [255, 196, 80], "portee": 24,
         "luminosite": 1.4, "angle": 50, "face": "Front"},
    ])


# =========================================================================================================
# DONNÉES (repère du lobby, puis Roblox) : sommets, triangles, JSON
# =========================================================================================================
def sommets_monde(nom):
    return [monde(*p) for p in GEO[nom]["v"]]


def triangles_bruts():
    return {nom: sum(len(f) - 2 for f in g["f"]) for nom, g in GEO.items()}


def donnees(triangles=None):
    marq = []
    for m in MARQUEURS:
        u, w, z = m["p"]
        p = monde(u, w, z)
        r = dir_monde(*m["regard"])
        e = {"nom": m["nom"], "pos": roblox(p), "regard": [round(r[0], 4), round(r[2], 4), round(-r[1], 4)],
             "taille": [round(x, 3) for x in m["taille"]], "attributs": dict(m["attributs"], Stand=PIECE)}
        # (Monde.lua lit l'attribut « Piece » d'un Marqueur_Pivot_* comme le NOM de la pièce à animer : ici, celui du
        # halo ; Monde ne l'anime pas pour autant (pas d'attribut de mouvement, et Anim_Boutique_* est à mon module))
        if m["nom"].startswith("Marqueur_Pivot_"):
            e["attributs"]["Piece"] = "Anim_" + m["nom"][len("Marqueur_Pivot_"):]
        marq.append(e)
    cols = []
    for c in COLLISIONS:
        (u0, u1), (w0, w1), (z0, z1) = c["u"], c["w"], c["z"]
        cc = monde((u0 + u1) / 2, (w0 + w1) / 2, (z0 + z1) / 2)
        cols.append({"t": "box", "c": roblox(cc), "s": [round(u1 - u0, 3), round(z1 - z0, 3), round(w1 - w0, 3)],
                     "r": [0, ROT_Y, 0], "role": c["role"]})
    objets = {}
    for nom, fam in OBJETS.items():
        if nom in GEO:
            o = {"famille": fam}
            if nom.startswith("Anim_"):
                o["attributs"] = {"AnimePar": "LobbyBoutique3D", "Pivot": "Marqueur_Pivot_Boutique_Halo"}
            if fam in ("led_chaud", "neon_boutique"):
                o["attributs"] = dict(o.get("attributs", {}), Ombre=False)
            objets[nom] = o
    return {
        "piece": PIECE, "fbx": FBX_NOM, "version": "v5 (2026-12-13, agent BOUTIQUE 3D)",
        "repere": "Roblox, origine = centre de la place (dessus du sol à Y = 0), Y = haut ; Blender (x, y, z) -> (x, z, -y)",
        "emplacement": {"cap": CAP, "apotheme": APOTHEME, "u_centre": round(U_DECALAGE, 3),
                        "centre_sol": roblox(monde(0, 0, 0)), "vers_la_place": [round(W_PAN[0], 4), 0, round(-W_PAN[1], 4)],
                        "droite": [round(U_PAN[0], 4), 0, round(-U_PAN[1], 4)], "largeur": 2 * DEMI_L,
                        "hauteur": H_PORTAIL, "avance_vers_la_place": round(EP_PORTAIL + 0.07, 2), "profondeur_niche": PROF,
                        "repere_u": "u d'ici = 0 au milieu du pan ; u du PLAN (pied du pan) = u d'ici + u_centre"},
        # trou à creuser dans le mur du lobby (visuel ET collision), au format du PLAN.md v2 §2 (repère du PLAN :
        # u depuis le pied du pan, vers la droite vue de la place ; prof = jusqu'où la niche entre dans le mur)
        "niche": {"u0": round(U_DECALAGE - DEMI_O - EP_NICHE, 3), "u1": round(U_DECALAGE + DEMI_O + EP_NICHE, 3),
                  "z0": 0.0, "z1": round(H_O + EP_NICHE, 3), "prof": round(PROF + 0.2, 3)},
        "objets": objets,
        "collisions": cols,
        "marqueurs": marq,
        "lumieres": LUMIERES,
        "textures": {},
        "familles": {f: list(c) for f, c in FAMILLES.items() if f in OBJETS.values()},
        "triangles": triangles or triangles_bruts(),
        "module": "src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua",
    }


# =========================================================================================================
# BLENDER : matériaux d'aperçu, objets, modificateurs, export
# =========================================================================================================
def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def materiau(fam):
    nom = PREF + "Mat_" + fam
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
    r, g, b = FAMILLES[fam]
    m.diffuse_color = (lin(r), lin(g), lin(b), 1.0)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return m
    bsdf.inputs["Base Color"].default_value = (lin(r), lin(g), lin(b), 1.0)
    reglages = {
        "graphite": dict(Roughness=0.42, Metallic=0.25), "ivoire": dict(Roughness=0.38, Metallic=0.0),
        "champagne": dict(Roughness=0.3, Metallic=1.0), "bois": dict(Roughness=0.55, Metallic=0.0),
        "verre": dict(Roughness=0.03, Metallic=0.0), "pierre": dict(Roughness=0.28, Metallic=0.0),
        "or": dict(Roughness=0.22, Metallic=1.0),
    }.get(fam, {})
    for k, v in reglages.items():
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = v
    if fam == "verre":
        for nom_e in ("Transmission Weight", "Transmission"):
            if nom_e in bsdf.inputs:
                bsdf.inputs[nom_e].default_value = 1.0
                break
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = 1.45
    if fam in ("led_chaud", "neon_boutique"):
        for nom_e in ("Emission Color", "Emission"):
            if nom_e in bsdf.inputs:
                bsdf.inputs[nom_e].default_value = (lin(r), lin(g), lin(b), 1.0)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 4.0 if fam == "neon_boutique" else 3.0
    return m


def _scene_et_collection(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene)
    if col is None:
        col = bpy.data.collections.new(nom_scene)
    if col.name not in [c.name for c in sc.collection.children]:
        sc.collection.children.link(col)
    return sc, col


def _uv_boite(bm):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            a, b = {2: (c.x, c.y), 0: (c.y, c.z), 1: (c.x, c.z)}[ax]
            l[uv].uv = (a / TUILE, b / TUILE)


def _remplir_maillage(me, nom):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in sommets_monde(nom)]
    bm.verts.ensure_lookup_table()
    for f in GEO[nom]["f"]:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass                                   # face déjà là (ne doit pas arriver)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _uv_boite(bm)
    bm.to_mesh(me)
    bm.free()
    me.update()


def construire(nom_scene=SCENE, etapes=None, marqueurs_visibles=True):
    """construit (ou reconstruit) la boutique dans la scène nom_scene, sans jamais toucher aux autres scènes.
    etapes = liste de noms d'ETAPES (cumulatif : on reconstruit toutes les étapes demandées) ; None = tout."""
    calculer(etapes)
    sc, col = _scene_et_collection(nom_scene)
    faits = []
    for nom, fam in OBJETS.items():
        onom = PREF + nom
        ob = bpy.data.objects.get(onom)
        if nom not in GEO:
            if ob is not None:
                bpy.data.objects.remove(ob, do_unlink=True)
            continue
        if ob is None:
            me = bpy.data.meshes.new(onom)
            ob = bpy.data.objects.new(onom, me)
            col.objects.link(ob)
        me = ob.data
        _remplir_maillage(me, nom)
        me.materials.clear()
        me.materials.append(materiau(fam))
        # modificateurs : biseau (lumière sur les arêtes) + normales pondérées
        for md in list(ob.modifiers):
            ob.modifiers.remove(md)
        b, nseg = BISEAU.get(nom, (0.0, 0))
        if b > 0:
            md = ob.modifiers.new(PREF + "Biseau", "BEVEL")
            md.width = b
            md.segments = nseg
            md.limit_method = "ANGLE"
            md.angle_limit = math.radians(35)
            md.harden_normals = True
            md.miter_outer = "MITER_ARC"
            ob.modifiers.new(PREF + "Normales", "WEIGHTED_NORMAL").keep_sharp = True
        for p in me.polygons:
            p.use_smooth = nom.startswith(("Anim_", "Boutique_Or")) or b > 0
        if fam in ("led_chaud", "neon_boutique"):
            ob.visible_shadow = False
        faits.append(nom)
    # marqueurs : boîtes en fil de fer (jamais rendues, jamais exportées)
    vus = set()
    for m in MARQUEURS:
        onom = PREF + "M_" + m["nom"]
        vus.add(onom)
        ob = bpy.data.objects.get(onom)
        if ob is None:
            me = bpy.data.meshes.new(onom)
            ob = bpy.data.objects.new(onom, me)
            col.objects.link(ob)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(ob.data)
        bm.free()
        u, w, z = m["p"]
        p = mathutils.Vector(monde(u, w, z))
        r = mathutils.Vector(dir_monde(*m["regard"])).normalized()
        haut = mathutils.Vector((0, 0, 1))
        if abs(r.dot(haut)) > 0.99:
            haut = mathutils.Vector(dir_monde(0, 1, 0))
        x = haut.cross(-r).normalized()           # droite (Roblox : RightVector) ; -r = axe Z local du Part
        y = (-r).cross(x).normalized()
        M = mathutils.Matrix((x, y, -r)).transposed().to_4x4()
        sx, sy, sz = m["taille"]
        ob.matrix_world = mathutils.Matrix.Translation(p) @ M @ mathutils.Matrix.Diagonal((sx, sy, sz, 1.0))
        ob.display_type = "WIRE"
        ob.hide_render = True
        ob.hide_viewport = not marqueurs_visibles
    for ob in list(col.objects):
        if ob.name.startswith(PREF + "M_") and ob.name not in vus:
            bpy.data.objects.remove(ob, do_unlink=True)
    return faits


def triangles_finaux(nom_scene=SCENE):
    """triangles après modificateurs (ce qui part dans le FBX)"""
    assert bpy.app.background        # (en direct, le graphe évalué serait celui de la scène affichée par le user)
    deps = bpy.context.evaluated_depsgraph_get()
    res = {}
    for nom in OBJETS:
        ob = bpy.data.objects.get(PREF + nom)
        if ob is None:
            continue
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        res[nom] = sum(len(p.vertices) - 2 for p in me.polygons)
        ev.to_mesh_clear()
    return res


def preparer_arriere_plan(nom_scene=SCENE):
    """EN ARRIÈRE-PLAN SEULEMENT : la scène d'usine devient la nôtre, vidée"""
    assert bpy.app.background
    s0 = bpy.context.scene
    for o in list(s0.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    s0.name = nom_scene
    return s0


def exporter(dossier, nom_scene=SCENE):
    """EN ARRIÈRE-PLAN SEULEMENT : FBX (pièces renommées sans le préfixe Blender : Boutique_*, Neon_Boutique,
    Anim_Boutique_Halo) + JSON"""
    assert bpy.app.background
    os.makedirs(dossier, exist_ok=True)
    sc = bpy.data.scenes[nom_scene]
    col = bpy.data.collections[nom_scene]
    tri = triangles_finaux(nom_scene)
    with open(os.path.join(dossier, JSON_NOM), "w", encoding="utf-8") as f:
        json.dump(donnees(tri), f, indent=1, ensure_ascii=False)
    exp = [bpy.data.objects[PREF + n] for n in OBJETS if bpy.data.objects.get(PREF + n)]
    for ob in exp:
        ob.name = ob.name[len(PREF):]
        ob.data.name = ob.name
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        vl = sc.view_layers[0]
        vl.update()
        for o in sc.objects:
            o.select_set(False, view_layer=vl)
        for o in exp:
            o.hide_set(False, view_layer=vl)
            o.select_set(True, view_layer=vl)
        bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True,
                                 object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", use_mesh_modifiers=True,
                                 axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    for ob in exp:                                       # on remet le préfixe (la scène reste la nôtre)
        ob.name = PREF + ob.name
        ob.data.name = ob.name
    print("TOTAL", sum(tri.values()), "triangles,", len(tri), "MeshParts")
    for k, v in sorted(tri.items()):
        print("   %-24s %6d" % (k, v))
    print("exporté dans", dossier)
    return tri


if __name__ == "__main__":
    if bpy is None or "--plan" in sys.argv:
        calculer()
        d = donnees()
        print(json.dumps({k: d[k] for k in ("emplacement", "collisions", "triangles")}, indent=1, ensure_ascii=False))
        print(len(d["marqueurs"]), "marqueurs")
    else:
        preparer_arriere_plan()
        construire(SCENE)
        if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1:]:
            exporter(sys.argv[sys.argv.index("--") + 1])
