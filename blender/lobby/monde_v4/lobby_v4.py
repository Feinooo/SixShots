# LOBBY v4 de « SixShot Revolvers » (2026-12-12, nuit) — la v3 (ci-dessous) montée d'un cran, même plan, mêmes zones,
# mêmes couleurs, mêmes marqueurs (tous gardés) :
#   - PORTAIL PLAY À DEUX ÉTATS : un DIAPHRAGME de 6 LAMES en spirale (Portail_Jouer_Lame_1..6, pièces séparées,
#     posées FERMÉES) au fond de la chambre du barillet ; pour ouvrir, chaque lame tourne de +50° autour de son pivot
#     (Marqueur_Pivot_Lame_i, axe Y = axe de rotation) et disparaît dans le barillet et la tour ; derrière, le vortex.
#     Portail_Jouer_Barriere (bouche le passage, rendue solide par le serveur hors match), Portail_Jouer_Voyant (les 4
#     chambres lumineuses du barillet : rouge fermé, vert ouvert), Lumiere_Portail_Jouer (lampe dans la chambre) ;
#   - finitions partout : lambris + cimaise or et blanche + frise d'étoiles sous la corniche, socles des caisses à
#     rivets d'or et double liseré, vitrine de l'inventaire en colonnes de VERRE à cœur lumineux, soleil qui tourne,
#     bacs à plantes, coupe du podium qui tourne, tapis rouge, étoiles incrustées autour de la place, Noël plus soigné
#     (guirlande lumineuse, sucres d'orge, neige), pièces animables Anim_* (+ Marqueur_Pivot_*) ;
#   - moins de MeshParts (panneaux fusionnés en un seul fond, secteurs regroupés) pour garder les perfs.
#
# --- LOBBY v3 (pour mémoire) : la v2 « façon Arène » (salle ronde, place en barillet, zones autour, 3 grands
# écrans) AMÉLIORÉE (Blender -> FBX + données + installeur) :
#   - TOIT OUVRANT : tambour blanc à fenêtres en plein cintre posé sur l'enceinte, toiture claire vue d'en dessous
#     (sous-face blanche, fermes bleues, pannes, lampes suspendues), anneau orange autour d'une grande ouverture
#     au-dessus de la place, 2 grands VOLETS coulissés à l'est et à l'ouest sur 2 rails gris qui traversent le ciel
#     (toit de stade « entrouvert ») ;
#   - PORTAIL PLAY = un énorme BARILLET orange dressé (sa chambre centrale est le passage, 4 chambres lumineuses, 6
#     cannelures), planté dans le sol devant la tour bleue, 2 cartouches géantes de part et d'autre, écran d'état
#     sur la couronne ; RANKED = même famille, plus petit, violet + or, fermé par sa grille d'or ronde ;
#   - stands SETTINGS et DAILY REWARDS retirés : à leur place un PODIUM des champions (1-2-3 + coupe géante) et une
#     FONTAINE au revolver d'or ;
#   - INVENTORY sans armes au mur : une VITRINE ronde (scène à 2 étages, 3 colonnes, anneaux or + néon, soleil de
#     rayons au fond de l'alcôve) où le code fait flotter le Sheriff équipé, le couteau et le carrousel des skins ;
#   - 4 RONDS incrustés au sol devant SHOP, INVENTORY, BATTLE PASS et CRATES ; socles des caisses à étages (tambour
#     cannelé, liseré néon de la couleur de la caisse) ; bords de la place en PENTE DOUCE (glissade).
#
# REPÈRE (Blender) : x = est, y = nord, z = haut ; 1 unité = 1 stud ; origine = centre de la place, dessus du sol à
# z = 0. Roblox = (x, z, -y). « cap » = direction en degrés (0 = nord, 90 = est), comme une boussole.
# Dans le sens des aiguilles d'une montre :
#   0 PLAY | 40 RANKED | 72 BATTLE PASS (+ socle du Wyrmfire) | 104 SHOP | 130 PODIUM | 152-208 LEADERBOARDS
#   (5 tableaux) | 230 FONTAINE | 256 INVENTORY | 302 CRATES (5 socles en arc, Noël au milieu, sapin derrière)
#
# Méthode = celle de la v2 : pièces décrites ici (boîtes orientées, prismes, révolutions, maillages), visuel fusionné
# par famille et par secteur, collisions exactes en JSON (boîtes droites, boîtes tournées, cylindres, RAMPES en coin
# pour le bord de la place). Pièges des « filets blancs » : pieds enterrés, cadres EN SAILLIE (jamais deux faces dans
# le même plan), incrustations du sol creusées dans la dalle (affleurantes).
#
# En direct (Blender du user, scène LV4_Lobby, préfixe LV4_) : exec(..., {"__name__": "direct"}) puis
#   construire("LV4_Lobby", etapes=[...], prefixe="LV4_")       (une étape courte par appel, voir ETAPES)
# En arrière-plan : blender -b --factory-startup -P lobby_v4.py -- <dossier>     (construit tout + exporte)
# Contrôles sans Blender : python -I lobby_v4_verifs.py (exécute ce fichier avec __name__ = "plan")
import json, math, os, sys

try:
    import bpy, bmesh, mathutils
except ImportError:          # contrôles automatiques hors Blender
    bpy = bmesh = mathutils = None

SCENE = "LV4_Lobby"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v4"
FBX_NOM = "Map_Lobby_v4.fbx"
TEX = r"C:\Users\User\Documents\SixShots\blender\lobby\monde\textures"     # = images GRIDLOCK (lecture seule)
TAU = 2 * math.pi
TUILE_TEX = 8.0   # une texture quadrillée = 2 x 2 carreaux de 4 studs
ENTERRE = 1.0     # pied enterré des pièces posées au sol (visuel seulement)

# ---------------------------------------------------------------------------------------------------------
# FAMILLES : (image, couleur d'aperçu Blender (sRGB), teinte Roblox (SurfaceAppearance.Color)) — celles de la v2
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
    # v4 : lambris (bas des murs, un cran plus soutenu que le mur), et deux familles SANS image :
    "lavande": ("Gridlock_mur.png",   (150, 164, 250), (138, 152, 255)),
    "verre":  (None,                  (205, 240, 255), (205, 240, 255)),   # Material Glass (transparence 0,55)
    "fond":   (None,                  (24, 30, 52),    (24, 30, 52)),      # fond des panneaux (SmoothPlastic)
    "neon":   (None,                  (255, 255, 255), (255, 255, 255)),
}
# couleur des néons (Material Neon) selon leur clé (MeshPart « Neon_<clé> », « Toit_Neon » pour les lampes du toit)
NEON = {"Jouer": (255, 168, 70), "Classe": (178, 112, 255), "Grille": (200, 150, 255), "Passe": (255, 110, 50),
        "Inventaire": (70, 220, 255), "Toit": (255, 244, 222), "Starter": (70, 230, 120), "Outlaw": (70, 150, 255),
        "Bounty": (185, 100, 255), "Vault": (255, 165, 40), "Noel": (255, 60, 80),
        "Guirlande": (255, 214, 90)}
ECRAN = (24, 30, 52)       # fond des tableaux et des écrans (le pilote dessine dessus en SurfaceGui)
# couleurs du VOYANT du portail PLAY (les 4 chambres du barillet) : le code les applique (installé : FERME)
VOYANT = {"ferme": (255, 64, 56), "ouvert": (70, 235, 100), "attente": (255, 168, 70)}
NEON["Voyant"] = VOYANT["ferme"]
# PIÈCES SPÉCIALES (MeshPart à leur nom exact, que le code anime ou colore) : nom -> famille (+ secteur)
SPECIALES = {}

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
#   fn     : maillage fabriqué par une fonction (toiture) ; visuel seulement
# =========================================================================================================
PIECES = []
COUPES_SOL = []          # contours des incrustations du sol (creusés dans la dalle)
COLLIS = []              # collisions sans visuel : (fam, zone, rep, b, trous)
RAMPES = []              # collisions en coin (WedgePart) : (fam, zone, (cx, cy, cz), (large, haut, long), (dx, dy))
REP0 = (0.0, 0.0, 0.0)
REP3_SOL = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

def special(p, nom):
    """pièce à part, à son nom exact (lames, voyant, Anim_*) : MeshPart séparé dans le FBX"""
    if nom:
        p["nom"] = nom
        SPECIALES.setdefault(nom, {"fam": p["fam"], "secteur": p.get("secteur") or None})
    return p

def boite(fam, zone, b, rep=REP0, trous=(), creux=(), visuel=False, enterre=True, secteur=None, neon=None, nom=None):
    p = {"t": "box", "fam": fam, "zone": zone, "b": tuple(float(v) for v in b), "rep": tuple(float(v) for v in rep),
         "trous": [tuple(float(v) for v in t) for t in trous], "creux": [tuple(float(v) for v in c) for c in creux],
         "visuel": visuel, "enterre": enterre, "secteur": secteur, "coupes": [], "neon": neon}
    PIECES.append(p)
    return special(p, nom)

def colli(fam, zone, b, rep=REP0, trous=()):
    COLLIS.append((fam, zone, tuple(float(v) for v in rep), tuple(float(v) for v in b),
                   [tuple(float(v) for v in t) for t in trous]))

def prisme(fam, zone, loops, w0, w1, rep=REP3_SOL, col=(), coupes=(), secteur=None, uv="monde", centre=None, rayon=None,
           neon=None, nom=None):
    p = {"t": "prisme", "fam": fam, "zone": zone, "loops": [[tuple(map(float, q)) for q in l] for l in loops],
         "w0": float(w0), "w1": float(w1), "rep": rep, "col": list(col), "coupes": list(coupes), "visuel": True,
         "secteur": secteur, "uv": uv, "centre": centre, "rayon": rayon, "neon": neon}
    PIECES.append(p)
    return special(p, nom)

def revol(fam, zone, cx, cy, profil, n=40, col=(), groupe=None, secteur=None, ferme=False, neon=None, nom=None):
    """pièce de révolution ; ferme = profil fermé (anneau : le dernier point rejoint le premier, pas de disque)"""
    p = {"t": "revol", "fam": fam, "zone": zone, "cx": float(cx), "cy": float(cy),
         "profil": [(float(r), float(z)) for (r, z) in profil], "n": n, "col": list(col), "groupe": groupe,
         "visuel": True, "secteur": secteur, "coupes": [], "ferme": ferme, "neon": neon}
    PIECES.append(p)
    return special(p, nom)

def sphere(fam, zone, c, r, subdiv=1, secteur=None, nom=None, neon=None):
    p = {"t": "sphere", "fam": fam, "zone": zone, "c": tuple(map(float, c)), "r": float(r), "subdiv": subdiv,
         "col": [], "visuel": True, "secteur": secteur, "coupes": [], "neon": neon}
    PIECES.append(p)
    return special(p, nom)

def maillage(fam, zone, fn, secteur=None, neon=None, nom=None):
    p = {"t": "fn", "fam": fam, "zone": zone, "fn": fn, "col": [], "visuel": True, "secteur": secteur, "coupes": [],
         "neon": neon}
    PIECES.append(p)
    return special(p, nom)

def incruste(fam, loops, zone="Sol"):
    """incrustation du sol : prisme de z = -1 à 0, creusé dans la dalle (affleurant), sans collision"""
    COUPES_SOL.append(loops)
    return prisme(fam, zone, loops, -1.0, 0.0)

def rampe(fam, zone, centre, taille, haut_vers):
    """rampe de collision (WedgePart Roblox) : centre (x, y, z), taille (large, haut, long), haut_vers = direction
    horizontale (x, y) du côté HAUT de la pente"""
    RAMPES.append((fam, zone, tuple(map(float, centre)), tuple(map(float, taille)), tuple(map(float, haut_vers))))

# --- formes 2D ---
def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def cercle(cx, cy, r, n=32, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]

def cercle_compas(r, n=192, cx=0.0, cy=0.0):
    """cercle paramétré comme contour_flute (même sommet i au même angle) : pour faire des anneaux"""
    return [(cx + r * math.sin(TAU * i / n), cy + r * math.cos(TAU * i / n)) for i in range(n)]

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

def arche_2d(ro, ri, n=12):
    # demi-anneau (anse de cadenas) posé sur v = 0
    pts = [(ro * math.cos(math.pi * i / n), ro * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts += [(ri * math.cos(math.pi * (n - i) / n), ri * math.sin(math.pi * (n - i) / n)) for i in range(n + 1)]
    return pts

def contour_flute(R, rn, cn, n=192, decal=0.0, k=6):
    """contour d'un BARILLET : cercle R entaillé de k cannelures (cercles de rayon rn centrés à cn du centre), la
    première au cap « decal » (0 = en haut) ; sommet i à l'angle compas 360 i / n (comme cercle_compas)"""
    pts = []
    for i in range(n):
        t = TAU * i / n
        d = (math.sin(t), math.cos(t))
        rr = R
        for j in range(k):
            c = compas(decal + 360.0 / k * j)
            dc = d[0] * c[0] * cn + d[1] * c[1] * cn
            disc = dc * dc - cn * cn + rn * rn
            if disc >= 0 and dc > 0:
                rr = min(rr, dc - math.sqrt(disc))
        pts.append((rr * d[0], rr * d[1]))
    return pts

def fenetre_2d(W, z0, z1, n=12):
    """fenêtre en plein cintre : rectangle de largeur W de z0 à z1, surmonté d'un demi-cercle de rayon W/2 centré en
    (0, z1) ; deux fenêtres concentriques ont le même nombre de sommets (cadres)"""
    r = W / 2
    pts = [(-r, z0), (r, z0)]
    pts += [(r * math.cos(math.pi * i / n), z1 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return pts

def tube_fn(chemin, r, cotes=8, tranches=None):
    """maillage (pour maillage()) : tube de rayon r le long d'un chemin 3D (liste de points), bouts fermés ;
    tranches = liste de (i0, i1) (indices du chemin) : seulement ces morceaux (rayures d'un sucre d'orge)"""
    P = [tuple(map(float, p)) for p in chemin]
    n = len(P)
    def tangente(i):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        d = [b[k] - a[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in d)) or 1.0
        return [x / L for x in d]
    def repere(i, ref):
        t = tangente(i)
        # normale = composante de ref perpendiculaire à t (transport parallèle simple)
        dp = sum(ref[k] * t[k] for k in range(3))
        nv = [ref[k] - dp * t[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in nv))
        if L < 1e-6:
            ref = [0.0, 0.0, 1.0] if abs(t[2]) < 0.9 else [1.0, 0.0, 0.0]
            dp = sum(ref[k] * t[k] for k in range(3))
            nv = [ref[k] - dp * t[k] for k in range(3)]
            L = math.sqrt(sum(x * x for x in nv))
        nv = [x / L for x in nv]
        bv = [t[1] * nv[2] - t[2] * nv[1], t[2] * nv[0] - t[0] * nv[2], t[0] * nv[1] - t[1] * nv[0]]
        return nv, bv
    cadres = []
    ref = [0.0, 0.0, 1.0] if abs(tangente(0)[2]) < 0.9 else [1.0, 0.0, 0.0]
    for i in range(n):
        nv, bv = repere(i, ref)
        cadres.append((nv, bv))
        ref = nv
    morceaux = tranches or [(0, n - 1)]
    def fn(bm):
        faces = []
        for (i0, i1) in morceaux:
            anneaux = []
            for i in range(i0, i1 + 1):
                nv, bv = cadres[i]
                anneaux.append([bm.verts.new(tuple(P[i][k] + r * (math.cos(TAU * j / cotes) * nv[k] +
                                                                     math.sin(TAU * j / cotes) * bv[k])
                                                   for k in range(3))) for j in range(cotes)])
            for a, b in zip(anneaux, anneaux[1:]):
                for j in range(cotes):
                    faces.append(bm.faces.new([a[j], a[(j + 1) % cotes], b[(j + 1) % cotes], b[j]]))
            faces.append(bm.faces.new(anneaux[0][::-1]))
            faces.append(bm.faces.new(anneaux[-1]))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    return fn

def bande(a, b, e):
    """bande de demi-largeur e de a à b (2D)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    px, py = -dy / L * e, dx / L * e
    return [(a[0] - px, a[1] - py), (b[0] - px, b[1] - py), (b[0] + px, b[1] + py), (a[0] + px, a[1] + py)]

# =========================================================================================================
# L'ENCEINTE : polygone convexe de PANS (cap, apothème) — chaque zone a son pan de mur, face à la place
# =========================================================================================================
EP = 8.0          # épaisseur de l'enceinte (les niches y sont creusées)
H_MUR = 18.0      # hauteur de l'enceinte
H_CORN = 1.2      # corniche orange (en saillie de 0,4 vers la place)
SAILLIE_CORN = 0.4
D_PAN = 48.0
PANS = [(0.0, 44.0, "Jouer"), (40.0, D_PAN, "Classe"), (72.0, D_PAN, "Passe"), (104.0, D_PAN, "Boutique"),
        (130.0, D_PAN, "Podium"), (152.0, D_PAN, "T_Classe"), (166.0, D_PAN, "T_Kills"), (180.0, D_PAN, "T_Serie"),
        (194.0, D_PAN, "T_Victoires"), (208.0, D_PAN, "T_SuiteVictoires"), (230.0, D_PAN, "Fontaine"),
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

def marqueur(nom, pos, regard=None, taille=(1.0, 1.0, 1.0), rotY=None, haut=None, **attrs):
    """marqueur = Part invisible créée par l'installeur : pos = CENTRE de la Part (repère Blender), regard = direction
    (x, y) ou (x, y, z) de son LookVector, taille = Size Roblox (X, Y, Z) ; rotY (degrés) pour les caisses de décor ;
    haut = (x, y, z) Blender de son UpVector (pivots : axe Y = axe de rotation ; perpendiculaire à regard)"""
    assert not any(m["nom"] == nom for m in MARQUEURS), "marqueur en double : " + nom
    MARQUEURS.append({"nom": nom, "pos": tuple(float(v) for v in pos),
                      "regard": None if regard is None else tuple(float(v) for v in regard),
                      "taille": tuple(float(v) for v in taille), "rotY": rotY,
                      "haut": None if haut is None else tuple(float(v) for v in haut), "attrs": attrs})

def cadre_saillie(fam, zone, pan, u0, u1, zh, c, w_av, z_bas=0.0, secteur=None, inset=0.2):
    """cadre en U (2 montants + linteau) EN SAILLIE devant le pan (de w = -0,2 à w_av), autour d'une ouverture u0..u1 x
    z_bas..zh ; le cadre déborde de 0,2 dans l'ouverture (aucune face dans le plan des parois de la niche)"""
    return boite(fam, zone, pan.b(u0 - c, u1 + c, -0.2, w_av, z_bas, zh + c), rep=pan.rep,
                 trous=[pan.b(u0 + inset, u1 - inset, -1.0, w_av + 1.0, -3.0, zh - inset)], secteur=secteur)

def rond_sol(nom, fam, cx, cy, regard, menu, d=7.6, bord=1.0):
    """ROND au sol devant un stand : anneau épais à la couleur de la zone + centre clair, incrustés (affleurants) ;
    marqueur Rond_<nom> : Part plate (diamètre x 0,2 x diamètre), dessus au niveau du sol, LookVector = direction
    place -> stand ; le Marqueur_Zone_<nom> est posé au même endroit (secours du code)"""
    R = d / 2
    incruste(fam, [cercle(cx, cy, R, 48), cercle(cx, cy, R - bord, 48)], zone=nom)
    incruste("blanc", [cercle(cx, cy, R - bord, 48)], zone=nom)
    marqueur("Rond_" + nom, (cx, cy, -0.1), regard, taille=(d, 0.2, d), Diametre=d, Zone=nom, Menu=menu)
    marqueur("Marqueur_Zone_" + nom, (cx, cy, 0.0), regard)
    RONDS[nom] = (cx, cy, d)

RONDS = {}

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

def bissectrice(i, poly):
    cx, cy = poly[i]
    n1 = compas(PANS[i][0])
    n2 = compas(PANS[(i + 1) % len(PANS)][0])
    bx, by = -(n1[0] + n2[0]), -(n1[1] + n2[1])
    L = math.hypot(bx, by)
    return cx, cy, bx / L, by / L                                  # coin, bissectrice vers la place

def pilastre(i):
    cx, cy, bx, by = bissectrice(i, COINS)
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

# --- v4 : FINITIONS DES MURS (fini les grands aplats) : LAMBRIS lavande au-dessus de la plinthe, CIMAISE blanche à
# filet d'or, petit FILET blanc sous la corniche, ÉTOILES blanches sur la corniche orange. Tout est EN SAILLIE (aucune
# face dans le plan du mur) et creusé aux niches comme la plinthe ; derrière les cadres / panneaux, c'est caché.
Z_LAMB0, Z_CIM0, Z_CIM1, Z_FIL1 = H_PLINTHE, 7.0, 7.55, 7.72      # bandes bout à bout (aucune face commune de même sens)
LAMBRIS = prisme("lavande", "Enceinte", [polygone(1.0), polygone(-0.12)], Z_LAMB0, Z_CIM0)
LAMBRIS["coupes_enceinte"] = True
CIMAISE = prisme("blanc", "Enceinte", [polygone(1.0), polygone(-0.32)], Z_CIM0, Z_CIM1)
CIMAISE["coupes_enceinte"] = True
FILET_CIM = prisme("or", "Enceinte", [polygone(1.0), polygone(-0.22)], Z_CIM1, Z_FIL1)
FILET_CIM["coupes_enceinte"] = True
prisme("blanc", "Enceinte", [polygone(1.0), polygone(-0.18)], H_MUR - 0.55, H_MUR - 0.25)
for nom, pan in PAN.items():
    if nom in ("Jouer",):
        continue
    L = pan.uR - pan.uL
    # étoiles sur la corniche (face à w = SAILLIE_CORN), espacées de ~4,6 studs, à 1,4 stud des coins
    n_et = max(1, int((L - 2.8) / 4.6) + 1)
    pas_et = (L - 2.8) / max(n_et - 1, 1)
    for j in range(n_et):
        uu = pan.uL + 1.4 + pas_et * j if n_et > 1 else pan.u_mil
        prisme("blanc", "Enceinte", [etoile_2d(0.52, 0.24, n=6)], SAILLIE_CORN - 0.05, SAILLIE_CORN + 0.1,
               rep=pan.rep3(uu, 0.0, H_MUR + H_CORN / 2))
# ---------------------------------------------------------------------------------------------------------
# NORD (cap 0) : la TOUR bleue et le PORTAIL PLAY = un BARILLET géant dressé, planté dans le sol (sa chambre
# centrale est le passage, où tourne le vortex), 4 chambres lumineuses, 6 cannelures ; 2 CARTOUCHES géantes de part
# et d'autre ; écran d'état sur la couronne du barillet, enseigne PLAY et TITRE au-dessus
# ---------------------------------------------------------------------------------------------------------
PJ = PAN["Jouer"]                      # façade y = 44
LT, HT = 18.0, 42.0                    # demi-largeur et hauteur de la tour (elle traverse le toit)
PROF_P = 6.0                           # profondeur du passage derrière le barillet
RO_J, RB_J, ZC_J = 7.2, 12.4, 4.6      # barillet PLAY : rayon de l'ouverture, rayon extérieur, hauteur du centre
RCH_J, RC_J = 9.8, 1.85                # chambres : rayon du cercle des chambres, rayon d'une chambre
W0_J, W1_J = 0.0, 5.2                  # v4 : le barillet entre d'1 stud dans la tour (face à w = 1) : les lames du
                                       # diaphragme, au fond de la chambre, s'y cachent quand il s'ouvre
LP_COL = 5.4                           # demi-largeur du passage (collision)
niche(PJ, -7.9, 7.9, 12.4, PROF_P + 0.5)
TOUR = boite("bleu", "Jouer", PJ.b(-LT, LT, -16.0, 1.0, 0.0, HT), rep=PJ.rep,
             trous=[PJ.b(-7.6, 7.6, -PROF_P, 2.0, -3.0, 12.0)])
boite("orange", "Jouer", PJ.b(-LT - 0.4, LT + 0.4, -16.4, 1.4, HT, HT + 1.4), rep=PJ.rep, enterre=False)
# bandeaux orange verticaux aux arêtes de la tour (en saillie de 0,4)
for s in (-1, 1):
    boite("orange", "Jouer", PJ.b(s * (LT - 0.6) - 0.65, s * (LT - 0.6) + 0.65, 0.95, 1.38, 0.0, HT + 0.3), rep=PJ.rep,
          visuel=True)
# fond lumineux du passage (on le voit à travers le vortex)
boite("neon", "Jouer", PJ.b(-7.6, 7.6, -PROF_P - 0.1, -PROF_P + 0.5, 0.0, 12.0), rep=PJ.rep, visuel=True, enterre=False)
# le passage fait LP_COL de demi-largeur (collisions des côtés de la niche, cachés derrière le barillet)
for s in (-1, 1):
    colli("bleu", "Jouer", PJ.b(min(s * LP_COL, s * 7.7), max(s * LP_COL, s * 7.7), -PROF_P - 0.2, W0_J + 0.1, 0.0, 12.0),
          rep=PJ.rep)
REPR_J = PJ.rep3(0.0, 0.0, ZC_J)
COUPE_BAS_J = ("prisme", [rect(-25, 25, -30, -1.0 - ZC_J)], -3.0, 9.0, REPR_J)      # rien sous z = -1
CH_J = [(RCH_J * compas(30 + 60 * k)[0], RCH_J * compas(30 + 60 * k)[1]) for k in range(6)]
CH_J = [(u, v) for (u, v) in CH_J if v + ZC_J > 0]               # les 4 chambres au-dessus du sol
prisme("orange", "Jouer", [contour_flute(RB_J, 1.7, RB_J + 0.8, decal=0.0), cercle_compas(RO_J)], W0_J, W1_J,
       rep=REPR_J, coupes=[COUPE_BAS_J] + [("prisme", [cercle(u, v, RC_J, 32)], W1_J - 1.2, W1_J + 1.0, REPR_J)
                                           for (u, v) in CH_J])
for (u, v) in CH_J:
    # v4 : les 4 chambres lumineuses = le VOYANT du portail (une seule pièce, que le code colore : rouge fermé,
    # vert ouvert) ; une lentille bombée (disque + dôme bas) au fond de chaque chambre
    prisme("neon", "Jouer", [cercle(u, v, RC_J + 0.05, 32)], W1_J - 1.25, W1_J - 1.12, rep=REPR_J, neon="Voyant",
           nom="Portail_Jouer_Voyant")
    prisme("neon", "Jouer", [cercle(u, v, RC_J * 0.62, 24)], W1_J - 1.13, W1_J - 0.98, rep=REPR_J, neon="Voyant",
           nom="Portail_Jouer_Voyant")
    prisme("blanc", "Jouer", [cercle(u, v, RC_J + 0.6, 32), cercle(u, v, RC_J + 0.1, 32)], W1_J - 0.15, W1_J + 0.25,
           rep=REPR_J)
    # 3 rivets d'or sur la bague de chaque chambre
    for a in (0.0, 120.0, 240.0):
        du, dv = compas(a + 60.0)
        prisme("or", "Jouer", [cercle(u + (RC_J + 0.35) * du, v + (RC_J + 0.35) * dv, 0.17, 8)], W1_J + 0.2,
               W1_J + 0.38, rep=REPR_J)
# lèvre blanche autour du passage (devant) et anneau or à mi-épaisseur (sur la tranche du barillet)
prisme("blanc", "Jouer", [cercle_compas(RO_J + 0.75), cercle_compas(RO_J + 0.05)], W1_J - 0.22, W1_J + 0.3, rep=REPR_J)
WM_J = (W0_J + W1_J) / 2 + 0.5
prisme("or", "Jouer", [cercle_compas(RB_J + 0.12, 192), cercle_compas(RB_J - 1.0, 192)], WM_J - 0.4, WM_J + 0.4,
       rep=REPR_J, coupes=[COUPE_BAS_J])
# filet or sur la lèvre (bague de la bouche) et 12 rivets d'or sur la couronne extérieure, entre les cannelures
prisme("or", "Jouer", [cercle_compas(RO_J + 0.98), cercle_compas(RO_J + 0.72)], W1_J - 0.12, W1_J + 0.18, rep=REPR_J)
for k in range(12):
    if k % 2 == 0:
        continue                       # entre deux cannelures seulement (les cannelures sont aux caps 0, 60, ...)
    du, dv = compas(15.0 * k)
    if ZC_J + 11.55 * dv < 0.8:
        continue
    prisme("or", "Jouer", [cercle(11.55 * du, 11.55 * dv, 0.26, 10)], W1_J - 0.05, W1_J + 0.16, rep=REPR_J)

# --- LE DIAPHRAGME (v4) : 6 LAMES en spirale au fond de la chambre, en 2 couches (impaires devant, blanches ; paires
# derrière, acier), posées FERMÉES. Ouvrir = tourner chaque lame de IRIS_ANGLE (sens trigo vu de la place = rotation
# directe autour de l'axe qui pointe vers la place) autour de son pivot : elle rentre dans le barillet et dans la tour
# (rayon >= 8,3 partout, toute la trajectoire contrôlée). Chaque lame = un corps (la part visible, de r = 0 à 7,45,
# entre deux spirales) + une patte (cachée) qui va jusqu'à son pivot (r = 11,8).
IRIS_TORSION, IRIS_RC = 35.0, 7.45     # torsion des spirales (degrés, du centre au bord), rayon du corps
IRIS_RP, IRIS_PANG, IRIS_ANGLE = 11.8, 85.0, 50.0   # pivot de la lame 1 : rayon, angle (trigo, depuis la droite)
IRIS_COUCHES = {1: (0.50, 0.80), 0: (0.12, 0.42)}   # lames impaires (devant) / paires (derrière) : w0, w1
IRIS_FAM = {1: "blanc", 0: "gris"}      # blanc / acier : jamais la couleur de la tour (bleue) derrière -> se lit « fermé »
IRIS_DUREE = 0.9                       # durée conseillée de l'ouverture (et de la fermeture), en secondes
IRIS = []                              # [(nom, pivot (u, v), w milieu)]

def iris_corps(i, n=28):
    a0, a1 = math.radians(60.0 * i), math.radians(60.0 * i + 60.0)
    tw = math.radians(IRIS_TORSION)
    t_ = [k / (n - 1) for k in range(n)]
    c0 = [(IRIS_RC * t * math.cos(a0 + tw * t), IRIS_RC * t * math.sin(a0 + tw * t)) for t in t_]
    c1 = [(IRIS_RC * t * math.cos(a1 + tw * t), IRIS_RC * t * math.sin(a1 + tw * t)) for t in t_]
    arc = [(IRIS_RC * math.cos(a0 + tw + (a1 - a0) * k / 13), IRIS_RC * math.sin(a0 + tw + (a1 - a0) * k / 13))
           for k in range(1, 13)]
    return c0 + arc + c1[::-1][:-1]

def enveloppe(pts):
    P = sorted(set((round(x, 6), round(y, 6)) for (x, y) in pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]

def iris_pivot(i):
    a = math.radians(IRIS_PANG + 60.0 * i)
    return (IRIS_RP * math.cos(a), IRIS_RP * math.sin(a))

def iris_patte(i):
    pu, pv = iris_pivot(i)
    pts = [(7.3 * math.cos(math.radians(IRIS_PANG + 60.0 * i + s)), 7.3 * math.sin(math.radians(IRIS_PANG + 60.0 * i + s)))
           for s in (-9.0, 9.0)]
    pts += [(pu + 1.0 * math.cos(TAU * k / 16), pv + 1.0 * math.sin(TAU * k / 16)) for k in range(16)]
    return enveloppe(pts)

def iris_rep(w=0.0):
    return PJ.rep3(0.0, w, ZC_J)

def iris_nervure(i, larg=0.42, n=18):
    a1, tw = math.radians(60.0 * i + 60.0), math.radians(IRIS_TORSION)
    ts = [0.2 + 0.76 * k / (n - 1) for k in range(n)]
    ext = [(IRIS_RC * t * math.cos(a1 + tw * t), IRIS_RC * t * math.sin(a1 + tw * t)) for t in ts]
    inn = [(IRIS_RC * t * math.cos(a1 + tw * t - larg / (IRIS_RC * t)), IRIS_RC * t * math.sin(a1 + tw * t - larg / (IRIS_RC * t)))
           for t in ts]
    # léger retrait (0,1) depuis le bord exact, pour ne pas toucher la lame voisine
    def retrait(p, q):
        return (p[0] + (q[0] - p[0]) * 0.22, p[1] + (q[1] - p[1]) * 0.22)
    ext = [retrait(p, q) for p, q in zip(ext, inn)]
    return ext + inn[::-1]

IRIS_NERVURE = {1: 0.13, 0: 0.06}      # hauteur de la nervure : devant / derrière (sous la couche de devant)

for i in range(6):
    k = i + 1
    nom = "Portail_Jouer_Lame_%d" % k
    w0, w1 = IRIS_COUCHES[k % 2]
    fam = IRIS_FAM[k % 2]
    prisme(fam, "Jouer", [iris_corps(i)], w0, w1, rep=iris_rep(), nom=nom)
    prisme(fam, "Jouer", [iris_nervure(i)], w1 - 0.02, w1 + IRIS_NERVURE[k % 2], rep=iris_rep(), nom=nom)
    prisme(fam, "Jouer", [iris_patte(i)], w0 + 0.03, w1 - 0.03, rep=iris_rep(), nom=nom)
    IRIS.append((nom, iris_pivot(i), (w0 + w1) / 2))
# collision du barillet et des cartouches (une boîte par côté, le passage au milieu)
colli("orange", "Jouer", PJ.b(-17.4, 17.4, W0_J, W1_J, 0.0, 18.0), rep=PJ.rep,
      trous=[PJ.b(-LP_COL, LP_COL, -1.0, 7.0, -1.0, 11.0)])
# couronne : support or dans la cannelure du haut + ÉCRAN D'ÉTAT du portail (Portail_Jouer_Ecran)
boite("or", "Jouer", PJ.b(-1.3, 1.3, 2.6, W1_J - 0.3, 15.4, 17.7), rep=PJ.rep, visuel=True, enterre=False)
panneau("Portail_Jouer_Ecran", PJ, 0.0, 19.35, 11.0, 3.0, ECRAN, "Jouer", w_face=W1_J - 0.75, cadre="or", c=0.45,
        ep=0.5, texte="MATCH LIVE - JUMP IN!")
# 2 CARTOUCHES géantes (étui or à bourrelet, balle cuivre) de part et d'autre du barillet
for s in (-1, 1):
    cx, cy, _ = PJ.p(s * 15.25, 3.15)
    revol("or", "Jouer", cx, cy, [(0, -1.0), (2.05, -1.0), (2.05, 0.8), (1.8, 0.8), (1.8, 1.15), (1.92, 1.45),
                                  (1.92, 10.2), (0, 10.2)], n=28)
    revol("orange", "Jouer", cx, cy, [(0, 10.15), (1.8, 10.15), (1.74, 11.5), (1.45, 12.7), (0.98, 13.6),
                                      (0.45, 14.15), (0, 14.3)], n=28)
panneau("Enseigne_Jouer", PJ, 0.0, 25.6, 16.0, 4.4, (255, 121, 38), "Jouer", w_face=1.0, cadre="orange", c=0.6,
        texte="PLAY")
panneau("Enseigne_Titre", PJ, 0.0, 32.7, 27.0, 6.2, (255, 202, 24), "Jouer", w_face=1.0, cadre="orange", c=0.9,
        texte="SIXSHOT REVOLVERS", couleur_texte=(255, 202, 24))
# tapis orange bordé de blanc, de devant le barillet jusqu'au fond du passage
Y_TAPIS = 31.6
incruste("orange", [rect(-4.4, 4.4, Y_TAPIS, PJ.d + PROF_P - 0.7)], zone="Jouer")
incruste("blanc", [[(-5.2, Y_TAPIS - 2.0), (5.2, Y_TAPIS - 2.0), (5.2, PJ.d + PROF_P - 0.7), (4.4, PJ.d + PROF_P - 0.7),
                    (4.4, Y_TAPIS), (-4.4, Y_TAPIS), (-4.4, PJ.d + PROF_P - 0.7), (-5.2, PJ.d + PROF_P - 0.7)]], zone="Jouer")
marqueur("Marqueur_Zone_Jouer", PJ.p(0.0, 7.2, 0.0), PJ.n)
# SEUIL (y entrer = rejoindre si c'est ouvert ; fermé : le code dit « ça ouvre au prochain match ») : dans la chambre
# du barillet, DEVANT le diaphragme (on peut y arriver dans les deux états). Le VORTEX, lui, est DERRIÈRE les lames :
# il n'apparaît que quand elles s'écartent.
W_SEUIL = 3.0
marqueur("Portail_Jouer", PJ.p(0.0, W_SEUIL, 4.0), PJ.n, taille=(2 * LP_COL - 0.4, 8.0, 3.0))
W_VORTEX = -0.25
marqueur("Portail_Jouer_Vortex", PJ.p(0.0, W_VORTEX, ZC_J), PJ.interieur, taille=(2 * RO_J + 0.2, 2 * RO_J + 0.2, 0.2),
         Rayon=RO_J, SousLeSol=round(RO_J - ZC_J, 2))
# BARRIÈRE : bouche tout le passage au niveau des lames (le serveur la rend solide quand c'est fermé)
W_BAR0, W_BAR1, H_BAR = 0.12, 0.82, 11.3
marqueur("Portail_Jouer_Barriere", PJ.p(0.0, (W_BAR0 + W_BAR1) / 2, H_BAR / 2), PJ.interieur,
         taille=(2 * LP_COL + 0.2, H_BAR, W_BAR1 - W_BAR0))
# PIVOTS des lames : Part dont l'axe Y (UpVector) = axe de rotation (vers la place), LookVector = vers le centre du
# diaphragme ; ouvrir = tourner la lame de OuvertureAngle autour de l'axe Y du pivot (CFrame.Angles(0, a, 0))
W_PIV = PJ.interieur + (0.0,)
for k, (nom, (pu, pv), wm) in enumerate(IRIS, 1):
    L = math.hypot(pu, pv)
    vers_centre = (-pu / L * PJ.U[0], -pu / L * PJ.U[1], -pv / L)
    marqueur("Marqueur_Pivot_Lame_%d" % k, PJ.p(pu, wm, ZC_J + pv), vers_centre, taille=(0.4, 0.4, 0.4), haut=W_PIV,
             Lame=nom, OuvertureAxe=(0.0, 1.0, 0.0), OuvertureAngle=IRIS_ANGLE, OuvertureDuree=IRIS_DUREE,
             OuvertureDecalage=0.0)
# lampe dans la chambre, devant les lames (le code y met une lumière douce : rouge fermé, verte ouverte)
marqueur("Lumiere_Portail_Jouer", PJ.p(0.0, 2.6, ZC_J + 1.0), PJ.interieur, Portee=16)

# ---------------------------------------------------------------------------------------------------------
# NORD-EST (cap 40) : RANKED — même famille : barillet violet + or, plus petit, FERMÉ par sa grille d'or ronde
# (rideau lumineux violet derrière, cadenas) ; secteur / zone « Grille » : le pilote les retire pour ouvrir
# ---------------------------------------------------------------------------------------------------------
PC = PAN["Classe"]
UC = PC.u_mil
RO_C, RB_C, ZC_C = 5.0, 8.8, 3.4
RCH_C, RC_C = 6.9, 1.3
W0_C, W1_C = -0.4, 3.6
LP_C = 3.6                              # demi-largeur du passage (collision)
PROF_R = 5.0
niche(PC, UC - 5.3, UC + 5.3, 8.9, PROF_R)
boite("neon", "Classe", PC.b(UC - 5.3, UC + 5.3, -PROF_R - 0.1, -PROF_R + 0.5, 0.0, 8.9), rep=PC.rep, visuel=True,
      enterre=False)
for s in (-1, 1):
    colli("violet", "Classe", PC.b(min(UC + s * LP_C, UC + s * 5.4), max(UC + s * LP_C, UC + s * 5.4), -PROF_R - 0.2,
                                   W0_C + 0.1, 0.0, 8.9), rep=PC.rep)
REPR_C = PC.rep3(UC, 0.0, ZC_C)
COUPE_BAS_C = ("prisme", [rect(-20, 20, -20, -1.0 - ZC_C)], -3.0, 8.0, REPR_C)
CH_C = [(RCH_C * compas(30 + 60 * k)[0], RCH_C * compas(30 + 60 * k)[1]) for k in range(6)]
CH_C = [(u, v) for (u, v) in CH_C if v + ZC_C > 0]
prisme("violet", "Classe", [contour_flute(RB_C, 1.25, RB_C + 0.6, decal=0.0), cercle_compas(RO_C)], W0_C, W1_C,
       rep=REPR_C, coupes=[COUPE_BAS_C] + [("prisme", [cercle(u, v, RC_C, 32)], W1_C - 0.9, W1_C + 1.0, REPR_C)
                                           for (u, v) in CH_C])
for (u, v) in CH_C:
    prisme("neon", "Classe", [cercle(u, v, RC_C + 0.05, 32)], W1_C - 0.95, W1_C - 0.82, rep=REPR_C)
    prisme("or", "Classe", [cercle(u, v, RC_C + 0.45, 32), cercle(u, v, RC_C + 0.1, 32)], W1_C - 0.15, W1_C + 0.25,
           rep=REPR_C)
prisme("or", "Classe", [cercle_compas(RO_C + 0.6), cercle_compas(RO_C + 0.05)], W1_C - 0.22, W1_C + 0.3, rep=REPR_C)
# v4 (même famille que PLAY) : rivets d'or sur la couronne, entre les cannelures
for k in range(1, 24, 2):
    du, dv = compas(15.0 * k)
    if ZC_C + 8.1 * dv < 0.8:
        continue
    prisme("or", "Classe", [cercle(8.1 * du, 8.1 * dv, 0.2, 10)], W1_C - 0.05, W1_C + 0.14, rep=REPR_C)
prisme("or", "Classe", [cercle_compas(RB_C + 0.1, 192), cercle_compas(RB_C - 0.8, 192)], 1.2, 1.9, rep=REPR_C,
       coupes=[COUPE_BAS_C])
colli("violet", "Classe", PC.b(PC.uL, PC.uR, W0_C, W1_C, 0.0, 12.6), rep=PC.rep,   # jusqu aux pilastres (pas de fente)
      trous=[PC.b(UC - LP_C, UC + LP_C, -1.0, 6.0, -1.0, 8.2)])
# GRILLE d'or ronde (5 barreaux, 2 traverses), rideau lumineux violet, cadenas ; collision « Grille »
for k in range(-2, 3):
    uu = 1.5 * k
    zt = ZC_C + math.sqrt(RO_C ** 2 - uu ** 2) + 0.3
    boite("or", "Grille", PC.b(UC + uu - 0.22, UC + uu + 0.22, 1.3, 1.75, 0.0, zt), rep=PC.rep, visuel=True,
          secteur="Grille")
for zz in (2.6, 5.8):
    demi = math.sqrt(RO_C ** 2 - (zz - ZC_C) ** 2) + 0.2
    boite("or", "Grille", PC.b(UC - demi, UC + demi, 1.2, 1.85, zz - 0.25, zz + 0.25), rep=PC.rep, visuel=True,
          enterre=False, secteur="Grille")
prisme("neon", "Grille", [cercle_compas(RO_C + 0.1, 96)], 0.0, 0.35, rep=REPR_C, secteur="Grille")
boite("or", "Grille", PC.b(UC - 1.2, UC + 1.2, 1.85, 2.6, 3.3, 5.2), rep=PC.rep, visuel=True, enterre=False,
      secteur="Grille")
prisme("or", "Grille", [arche_2d(0.95, 0.55)], -0.15, 0.15, rep=PC.rep3(UC, 2.22, 5.1), secteur="Grille")
colli("or", "Grille", PC.b(UC - LP_C - 0.05, UC + LP_C + 0.05, W0_C, W1_C, 0.0, 8.6), rep=PC.rep)
panneau("Enseigne_Classe", PC, UC, 15.2, 12.0, 2.8, (120, 64, 240), "Classe", cadre="or", c=0.5, texte="RANKED",
        couleur_texte=(255, 202, 24))
# tapis violet bordé d'or devant la grille
incruste("violet", [[PC.p(UC + a, b)[:2] for (a, b) in ((-2.8, W1_C), (2.8, W1_C), (2.8, 8.4), (-2.8, 8.4))]],
         zone="Classe")
incruste("or", [[PC.p(UC + a, b)[:2] for (a, b) in ((-3.6, W1_C), (-2.8, W1_C), (-2.8, 8.4), (2.8, 8.4), (2.8, W1_C),
                                                    (3.6, W1_C), (3.6, 9.2), (-3.6, 9.2))]], zone="Classe")
marqueur("Marqueur_Zone_Classe", PC.p(UC, 6.0, 0.0), PC.n)
marqueur("Portail_Classe", PC.p(UC, -2.2, 4.0), PC.n, taille=(2 * LP_C - 0.2, 8.0, 3.0))
marqueur("Portail_Classe_Vortex", PC.p(UC, 0.6, ZC_C), PC.interieur, taille=(2 * RO_C + 0.2, 2 * RO_C + 0.2, 0.2),
         Rayon=RO_C, SousLeSol=round(RO_C - ZC_C, 2))

# ---------------------------------------------------------------------------------------------------------
# EST-NORD-EST (cap 72) : BATTLE PASS — tableau des paliers (paysage) + socle vitrine du WYRMFIRE devant (à étages,
# tambour cannelé, liseré néon) + ROND au sol devant
# ---------------------------------------------------------------------------------------------------------
PP = PAN["Passe"]
UP_ = PP.u_mil
panneau("Tableau_Passe", PP, UP_, 7.6, 18.0, 10.0, ECRAN, "Passe", cadre="cyan", c=1.0, texte="BATTLE PASS TIERS")
panneau("Enseigne_Passe", PP, UP_, 15.9, 14.0, 3.0, (25, 195, 235), "Passe", cadre="cyan", c=0.5, texte="BATTLE PASS")
WX, WY, _ = PP.p(UP_, 8.0)
revol("blanc", "Passe", WX, WY, [(0, -1.0), (3.2, -1.0), (3.2, 0.25), (3.05, 0.4), (0, 0.4)], n=48, groupe="wyrm",
      col=[("cyl", (WX, WY, 2.9, 0.0, 7.2))])        # jusqu'au-dessus du revolver exposé
revol("orange", "Passe", WX, WY, [(0, 0.35), (2.85, 0.35), (2.85, 0.85), (0, 0.85)], n=48, groupe="wyrm")
revol("neon", "Passe", WX, WY, [(2.45, 0.85), (2.9, 0.85), (2.9, 1.05), (2.45, 1.05)], n=48, ferme=True)
prisme("blanc", "Passe", [contour_flute(2.15, 0.5, 2.35, n=96, decal=30.0, k=6)], 1.0, 2.8,
       rep=((WX, WY, 0.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
revol("or", "Passe", WX, WY, [(0, 2.75), (2.5, 2.75), (2.5, 3.15), (0, 3.15)], n=48, groupe="wyrm")
revol("orange", "Passe", WX, WY, [(0, 3.1), (2.2, 3.1), (2.2, 3.4), (0, 3.4)], n=48, groupe="wyrm")
marqueur("Socle_Wyrmfire", (WX, WY, 5.4), PP.interieur)
rond_sol("Passe", "cyan", *PP.p(UP_, 15.6)[:2], PP.n, "passe")

# ---------------------------------------------------------------------------------------------------------
# EST-SUD-EST (cap 104) : SHOP — niche encadrée de rose, comptoir rose, étagères, auvent rayé + ROND devant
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
NB = 7
LA = (2 * (LB_ + 1.4)) / NB
for i in range(NB):
    f = "rose" if i % 2 == 0 else "blanc"
    u0 = UB - LB_ - 1.4 + LA * i
    boite(f, "Boutique", PB.b(u0, u0 + LA, -0.1, 4.6, 11.2, 11.9), rep=PB.rep, visuel=True, enterre=False)
    boite(f, "Boutique", PB.b(u0, u0 + LA, 4.0, 4.6, 10.4, 11.2), rep=PB.rep, visuel=True, enterre=False)
panneau("Enseigne_Boutique", PB, UB, 15.6, 13.0, 3.0, (255, 80, 165), "Boutique", cadre="rose", c=0.5, texte="SHOP")
rond_sol("Boutique", "rose", *PB.p(UB, 6.8)[:2], PB.n, "boutique")

# ---------------------------------------------------------------------------------------------------------
# SUD-EST (cap 130, ancien stand SETTINGS) : le PODIUM DES CHAMPIONS — 3 marches 2-1-3 (argent, or, bronze) où l'on
# monte poser, chiffres en relief, COUPE géante sur une console au-dessus, 2 étoiles d'or
# ---------------------------------------------------------------------------------------------------------
PPo = PAN["Podium"]
UPo = PPo.u_mil
P_PROF = 4.6
MARCHES = [("2", -9.75, -3.25, 2.0, "blanc", "bleu"), ("1", -3.25, 3.25, 3.0, "or", "blanc"),
           ("3", 3.25, 9.75, 1.0, "orange", "blanc")]

def chiffre(ch, pan, uc, z0, H, w_face, fam, zone, t=None):
    """chiffre « 7 segments » en relief (boîtes qui se touchent sans se chevaucher) sur la face w = w_face"""
    W = H * 0.62
    t = t or H * 0.2
    u0 = uc - W / 2
    segs = {"1": [(W / 2 - t / 2, W / 2 + t / 2, t, H), (0.12 * W, 0.88 * W, 0, t),
                  (W / 2 - t / 2 - 0.9 * t, W / 2 - t / 2, H - 1.5 * t, H - 0.5 * t)],
            "2": [(0, W, H - t, H), (W - t, W, H / 2 + t / 2, H - t), (0, W, H / 2 - t / 2, H / 2 + t / 2),
                  (0, t, t, H / 2 - t / 2), (0, W, 0, t)],
            "3": [(0, W, H - t, H), (W - t, W, t, H - t), (0.25 * W, W - t, H / 2 - t / 2, H / 2 + t / 2), (0, W, 0, t)]}
    for (a, b, c, d) in segs[ch]:
        boite(fam, zone, pan.b(u0 + a, u0 + b, w_face - 0.05, w_face + 0.22, z0 + c, z0 + d), rep=pan.rep,
              visuel=True, enterre=False)

for km, (ch, ua, ub, h, fam, fch) in enumerate(MARCHES):
    boite(fam, "Podium", PPo.b(UPo + ua, UPo + ub, -0.2, P_PROF, 0.0, h), rep=PPo.rep)
    boite("blanc" if fam != "blanc" else "or", "Podium", PPo.b(UPo + ua - 0.12, UPo + ub + 0.12, -0.15 + 0.02 * km,
                                                              P_PROF + 0.12,
                                                              h - 0.01, h + 0.18), rep=PPo.rep, visuel=True,
          enterre=False)
    Hc = min(h * 0.72, 1.9)
    chiffre(ch, PPo, UPo + (ua + ub) / 2, (h - Hc) / 2 - 0.05, Hc, P_PROF, fch, "Podium")
    colli(fam, "Podium", PPo.b(UPo + ua, UPo + ub, -0.2, P_PROF, h, h + 0.18), rep=PPo.rep)
# console bleue et COUPE géante (hors de portée : on ne la touche pas même en sautant depuis la 1re marche)
boite("bleu", "Podium", PPo.b(UPo - 2.7, UPo + 2.7, -0.2, 3.2, 10.9, 11.5), rep=PPo.rep, visuel=True, enterre=False)
boite("or", "Podium", PPo.b(UPo - 2.9, UPo + 2.9, -0.2, 3.4, 10.6, 10.9), rep=PPo.rep, visuel=True, enterre=False)
CX_T, CY_T, _ = PPo.p(UPo, 1.75)
# socle de la coupe (fixe) ; la COUPE elle-même (v4) est une pièce à part qui TOURNE lentement (Anim_Coupe_Podium)
revol("or", "Podium", CX_T, CY_T, [(0, 11.45), (1.75, 11.45), (1.75, 11.95), (1.1, 12.25), (0, 12.25)], n=36)
revol("or", "Podium", CX_T, CY_T, [(0, 12.2), (0.42, 12.2), (0.42, 12.55), (0.4, 13.7),
                                   (0.95, 14.15), (1.75, 14.9), (2.25, 16.2), (2.3, 17.3), (1.95, 17.3), (1.9, 16.4),
                                   (0, 16.4)], n=36, nom="Anim_Coupe_Podium")
revol("or", "Podium", CX_T, CY_T, [(0.43, 13.25), (0.62, 13.25), (0.62, 13.55), (0.43, 13.55)], n=24, ferme=True,
      nom="Anim_Coupe_Podium")
for s in (-1, 1):            # anses de la coupe (demi-anneaux sur les côtés)
    pts = [(s * (2.05 + 1.15 * math.sin(math.pi * i / 12)), 16.25 - 1.15 * (1 - math.cos(math.pi * i / 12)))
           for i in range(13)]
    pts += [(s * (2.05 + 0.7 * math.sin(math.pi * (12 - i) / 12)), 16.25 - 0.45 - 0.7 * (1 - math.cos(math.pi * (12 - i) / 12)))
            for i in range(13)]
    prisme("or", "Podium", [pts], -0.22, 0.22, rep=PPo.rep3(UPo, 1.75, 0.0), nom="Anim_Coupe_Podium")
for s in (-1, 1):
    prisme("or", "Podium", [etoile_2d(1.35, 0.58)], -0.1, 0.3, rep=PPo.rep3(UPo + s * 6.0, 0.0, 13.8))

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
# SUD-OUEST (cap 230, ancien stand DAILY REWARDS) : la FONTAINE AU REVOLVER D'OR — bassin en demi-lune contre le mur
# (on peut y marcher : l'eau est au niveau de la margelle), piédestal, revolver d'or dressé canon en l'air, 4 jets
# ---------------------------------------------------------------------------------------------------------
PF = PAN["Fontaine"]
UF = PF.u_mil
R_BASSIN = 6.6
FX, FY, _ = PF.p(UF, 0.0)
revol("blanc", "Fontaine", FX, FY, [(R_BASSIN - 0.75, -1.0), (R_BASSIN, -1.0), (R_BASSIN, 0.82), (R_BASSIN - 0.15, 1.0),
                                    (R_BASSIN - 0.6, 1.0), (R_BASSIN - 0.75, 0.9)], n=64, ferme=True,
      col=[("cyl", (FX, FY, R_BASSIN, 0.0, 1.0))])
revol("cyan", "Fontaine", FX, FY, [(0, -1.0), (R_BASSIN - 0.7, -1.0), (R_BASSIN - 0.7, 0.86), (0, 0.86)], n=64)
SX, SY, _ = PF.p(UF, 2.4)
revol("bleu", "Fontaine", SX, SY, [(0, -1.0), (2.2, -1.0), (2.2, 1.55), (0, 1.55)], n=40,
      col=[("cyl", (SX, SY, 2.2, 0.0, 4.0))])
revol("blanc", "Fontaine", SX, SY, [(0, 1.5), (1.7, 1.5), (1.7, 3.6), (0, 3.6)], n=40)
revol("or", "Fontaine", SX, SY, [(0, 3.55), (2.05, 3.55), (2.05, 4.0), (0, 4.0)], n=40)
# la STATUE : un revolver d'or en volume (carcasse, barillet cannelé, canon rond), penché canon vers le haut, vu de
# profil depuis la place ; de son canon (bouche bleue) tombe un filet d'eau dans le bassin
E_STAT, TILT = 1.55, math.radians(18.0)
PIV_U, PIV_Z, W_STAT = -1.6, 4.0, 2.4          # le bas de la crosse se pose sur le piédestal

def stat_pt(u, v):
    """point (u, v) de revolver_2d (échelle 1) -> (u, z) dans le plan de la statue (repère du pan, u depuis UF)"""
    x, y = (u - 0.5) * E_STAT, v * E_STAT
    c, s_ = math.cos(TILT), math.sin(TILT)
    return (PIV_U + x * c - y * s_, PIV_Z + x * s_ + y * c)

REP_STAT = PF.rep3(UF, W_STAT, 0.0)
prisme("or", "Fontaine", [[stat_pt(u, v) for (u, v) in revolver_2d(1.0)]], -0.36, 0.36, rep=REP_STAT)
D_STAT = tuple(math.cos(TILT) * PF.U[i] + (math.sin(TILT) if i == 2 else 0.0) for i in range(2)) + (math.sin(TILT),)
N_STAT = (-math.sin(TILT) * PF.U[0], -math.sin(TILT) * PF.U[1], math.cos(TILT))
W_PLACE = (-PF.n[0], -PF.n[1], 0.0)

def rep_axe(u, v):
    """repère d'une pièce tournée autour de l'axe du canon, à partir du point (u, v) de la silhouette"""
    a, z = stat_pt(u, v)
    return (PF.p(UF + a, W_STAT, z), N_STAT, W_PLACE, D_STAT)

prisme("or", "Fontaine", [contour_flute(0.55 * E_STAT, 0.15 * E_STAT, 0.6 * E_STAT, n=48, decal=0.0, k=6)],
       0.0, 1.3 * E_STAT, rep=rep_axe(2.03, 1.80))                              # barillet
prisme("or", "Fontaine", [cercle(0, 0, 0.29 * E_STAT, 20)], 0.0, 2.05 * E_STAT, rep=rep_axe(3.38, 1.83))   # canon
prisme("bleu", "Fontaine", [cercle(0, 0, 0.15 * E_STAT, 16)], 2.05 * E_STAT - 0.06, 2.05 * E_STAT + 0.04,
       rep=rep_axe(3.38, 1.83))                                                  # bouche du canon (l'eau en sort)
colli("or", "Fontaine", PF.b(UF - 2.7, UF + 5.0, -0.2, 4.7, 1.0, 10.0), rep=PF.rep)      # statue, piédestal, dessous du canon
# filet d'eau : du bout du canon, une courbe qui retombe dans le bassin
m0 = stat_pt(5.45, 1.83)
dirc = (math.cos(TILT), math.sin(TILT))
P1 = (m0[0] + 1.0 * dirc[0], m0[1] + 1.0 * dirc[1])
P2 = (5.0, 0.8)
gauche, droite = [], []
for k in range(17):
    t = k / 16
    bx = (1 - t) ** 2 * m0[0] + 2 * (1 - t) * t * P1[0] + t * t * P2[0]
    bz = (1 - t) ** 2 * m0[1] + 2 * (1 - t) * t * P1[1] + t * t * P2[1]
    tx = 2 * (1 - t) * (P1[0] - m0[0]) + 2 * t * (P2[0] - P1[0])
    tz = 2 * (1 - t) * (P1[1] - m0[1]) + 2 * t * (P2[1] - P1[1])
    L = math.hypot(tx, tz)
    e = 0.2 + 0.1 * t
    gauche.append((bx - tz / L * e, bz + tx / L * e))
    droite.append((bx + tz / L * e, bz - tx / L * e))
prisme("cyan", "Fontaine", [gauche + droite[::-1]], -0.2, 0.2, rep=REP_STAT)
for a in (112.0, 150.0):          # 2 jets d'eau (rubans cyan en arc), de la margelle vers le piédestal
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    A = (UF + (R_BASSIN - 0.5) * ca, (R_BASSIN - 0.5) * sa)
    B = (UF + 2.3 * ca, 2.4 + 2.3 * sa)
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    du, dw = (B[0] - A[0]) / L, (B[1] - A[1]) / L
    O = PF.p(A[0], A[1], 0.0)
    U = (du * PF.U[0] - dw * PF.n[0], du * PF.U[1] - dw * PF.n[1], 0.0)
    Wt = (-U[1], U[0], 0.0)
    haut = [(L * k / 12, 1.05 + 0.65 * k / 12 + 4 * 2.4 * (k / 12) * (1 - k / 12)) for k in range(13)]
    bas = [(s_, z - 0.32) for (s_, z) in haut[::-1]]
    prisme("cyan", "Fontaine", [haut + bas], -0.17, 0.17, rep=(O, U, (0.0, 0.0, 1.0), Wt))

# ---------------------------------------------------------------------------------------------------------
# OUEST (cap 256) : INVENTORY — plus d'armes au mur : une VITRINE vivante. Alcôve encadrée de bleu (casiers blancs sur les
# côtés, SOLEIL de rayons cyan et blancs au fond, barre de lumière sous le linteau), scène ronde à 2 étages à moitié dans l'alcôve, rambarde d'or ;
# 3 colonnes : au centre, dans l'alcôve, le Sheriff ÉQUIPÉ (Presentoir_Arme, anneau d'or vertical + orbite néon) ;
# devant, à gauche le COUTEAU (Presentoir_Couteau), à droite le CARROUSEL des skins (Presentoir_Collection). Le code
# les fait flotter et tourner.
# ---------------------------------------------------------------------------------------------------------
PI = PAN["Inventaire"]
UI = -2.6
LI, HI, PROF_I = 7.0, 10.0, 7.2
niche(PI, UI - LI, UI + LI, HI, PROF_I)
cadre_saillie("bleu", "Inventaire", PI, UI - LI, UI + LI, HI, 1.4, 0.6)
for s_ in (-1, 1):           # casiers contre les côtés de la niche (rainures entre les portes)
    if s_ < 0:
        u0, u1, face = UI - LI - 0.1, UI - 5.3, UI - 5.3
        cu = (face - 0.1, face + 1.0)
    else:
        u0, u1, face = UI + 5.3, UI + LI + 0.1, UI + 5.3
        cu = (face - 1.0, face + 0.1)
    creux = [PI.b(cu[0], cu[1], ww - 0.07, ww + 0.07, 0.4, 8.2) for ww in (-4.9, -2.5)]
    boite("blanc", "Inventaire", PI.b(u0, u1, -PROF_I - 0.1, -0.1, 0.0, 8.6), rep=PI.rep, creux=creux)
boite("neon", "Inventaire", PI.b(UI - 5.2, UI + 5.2, -1.2, -0.5, HI - 0.85, HI - 0.45), rep=PI.rep, visuel=True,
      enterre=False)                                   # barre de lumière sous le linteau
boite("cyan", "Inventaire", PI.b(UI - 5.4, UI + 5.4, -1.3, -0.4, HI - 0.45, HI + 0.2), rep=PI.rep, visuel=True,
      enterre=False)                                   # son support (entre dans le plafond)
# soleil de rayons au fond de l'alcôve, médaillon or au centre. v4 : les rayons (cyan, longs et courts) forment UNE
# pièce qui TOURNE lentement (Anim_Soleil_Inventaire, pivot Marqueur_Pivot_Soleil_Inventaire) ; un disque blanc fixe
# derrière (le fond du soleil) et un anneau or autour
Z_SOLEIL = 5.6
prisme("blanc", "Inventaire", [cercle(0.0, Z_SOLEIL, 4.55, 48)], -PROF_I - 0.05, -PROF_I + 0.08, rep=PI.rep3(UI, 0.0, 0.0))
prisme("or", "Inventaire", [cercle(0.0, Z_SOLEIL, 4.85, 48), cercle(0.0, Z_SOLEIL, 4.5, 48)], -PROF_I - 0.09,
       -PROF_I + 0.26, rep=PI.rep3(UI, 0.0, 0.0))
for k in range(12):
    a, da = TAU * k / 12, TAU / 12 * 0.36
    rl = 4.35 if k % 2 == 0 else 3.3
    tri = [(1.05 * math.sin(a - da * 0.4), Z_SOLEIL + 1.05 * math.cos(a - da * 0.4)),
           (rl * math.sin(a - da / rl * 2.6), Z_SOLEIL + rl * math.cos(a - da / rl * 2.6)),
           (rl * math.sin(a), Z_SOLEIL + rl * math.cos(a)),
           (rl * math.sin(a + da / rl * 2.6), Z_SOLEIL + rl * math.cos(a + da / rl * 2.6)),
           (1.05 * math.sin(a + da * 0.4), Z_SOLEIL + 1.05 * math.cos(a + da * 0.4))]
    prisme("cyan", "Inventaire", [tri], -PROF_I + 0.1, -PROF_I + 0.22, rep=PI.rep3(UI, 0.0, 0.0),
           nom="Anim_Soleil_Inventaire")
prisme("or", "Inventaire", [cercle(0.0, Z_SOLEIL, 1.25, 32)], -PROF_I - 0.13, -PROF_I + 0.36, rep=PI.rep3(UI, 0.0, 0.0))
prisme("blanc", "Inventaire", [etoile_2d(0.85, 0.4, n=6)], -PROF_I + 0.3, -PROF_I + 0.44,
       rep=PI.rep3(UI, 0.0, Z_SOLEIL))
# scène ronde (centre sur le bord de l'alcôve) : marche blanche, étage bleu à liseré néon, rambarde d'or
SC_X, SC_Y, _ = PI.p(UI, 0.0)
R_SCENE = 7.0
revol("blanc", "Inventaire", SC_X, SC_Y, [(0, -1.0), (R_SCENE, -1.0), (R_SCENE, 0.35), (R_SCENE - 0.2, 0.55), (0, 0.55)],
      n=64)
revol("bleu", "Inventaire", SC_X, SC_Y, [(0, 0.5), (5.6, 0.5), (5.6, 1.0), (0, 1.0)], n=64)
revol("neon", "Inventaire", SC_X, SC_Y, [(5.3, 0.62), (5.68, 0.62), (5.68, 0.84), (5.3, 0.84)], n=64, ferme=True)
ARC = [((R_SCENE - 0.05) * math.cos(math.radians(a)), (R_SCENE - 0.05) * math.sin(math.radians(a)))
       for a in [-4 + 188 * i / 32 for i in range(33)]]
ARC_I = [((R_SCENE - 0.35) * math.cos(math.radians(a)), (R_SCENE - 0.35) * math.sin(math.radians(a)))
         for a in [184 - 188 * i / 32 for i in range(33)]]
REP_SC = (PI.p(UI, 0.0, 0.0), (PI.U[0], PI.U[1], 0.0), (-PI.n[0], -PI.n[1], 0.0), (0.0, 0.0, 1.0))
prisme("or", "Inventaire", [ARC + ARC_I], 1.55, 1.85, rep=REP_SC)
for a in range(10, 180, 32):
    px_, py_, _ = PI.p(UI + (R_SCENE - 0.2) * math.cos(math.radians(a)), (R_SCENE - 0.2) * math.sin(math.radians(a)))
    revol("or", "Inventaire", px_, py_, [(0, 0.5), (0.16, 0.5), (0.16, 1.6), (0, 1.6)], n=8)
# les 3 colonnes : le Sheriff ÉQUIPÉ au centre, dans l'alcôve devant le soleil (le jeu l'agrandit 2,2 fois : ~5 studs,
# il balaie ~2,6 studs de rayon en tournant) ; le couteau et la collection devant, à gauche et à droite, sur la scène
PRES = {"Arme": (UI, -2.3, 5.9), "Couteau": (UI - 4.3, 3.0, 6.2), "Collection": (UI + 4.3, 3.0, 6.2)}
ax, ay, _ = PI.p(PRES["Arme"][0], PRES["Arme"][1])

def colonne_verre(x, y, r, z0, z1, n=32):
    """v4 : colonne de VITRINE = socle or, tube de VERRE, cœur lumineux (néon) dedans, chapiteau or"""
    revol("or", "Inventaire", x, y, [(0, z0 - 0.05), (r + 0.25, z0 - 0.05), (r + 0.25, z0 + 0.3), (r + 0.05, z0 + 0.42),
                                     (0, z0 + 0.42)], n=n)
    revol("verre", "Inventaire", x, y, [(r - 0.12, z0 + 0.4), (r, z0 + 0.4), (r, z1 + 0.02), (r - 0.12, z1 + 0.02)], n=n,
          ferme=True)
    revol("neon", "Inventaire", x, y, [(0, z0 + 0.4), (r * 0.32, z0 + 0.4), (r * 0.32, z1), (0, z1)], n=12)
    revol("blanc", "Inventaire", x, y, [(0, z0 + 0.4), (r * 0.62, z0 + 0.4), (r * 0.62, z0 + 0.62), (0, z0 + 0.62)], n=n)

colonne_verre(ax, ay, 1.7, 0.95, 3.15, n=40)
revol("or", "Inventaire", ax, ay, [(0, 3.15), (2.3, 3.15), (2.3, 3.55), (0, 3.55)], n=40)
revol("neon", "Inventaire", ax, ay, [(0, 3.5), (1.25, 3.5), (1.25, 3.7), (0, 3.7)], n=32)
for k in ("Couteau", "Collection"):
    kx, ky, _ = PI.p(PRES[k][0], PRES[k][1])
    colonne_verre(kx, ky, 1.12, 0.95, 3.65, n=32)
    revol("or", "Inventaire", kx, ky, [(0, 3.65), (1.6, 3.65), (1.6, 4.05), (0, 4.05)], n=32)
    revol("neon", "Inventaire", kx, ky, [(0, 4.0), (0.9, 4.0), (0.9, 4.18), (0, 4.18)], n=24)
    revol("cyan", "Inventaire", kx, ky, [(1.12, 2.1), (1.3, 2.1), (1.3, 2.4), (1.12, 2.4)], n=32, ferme=True)
# anneau d'or vertical (face à la place) et orbite néon horizontale autour du Sheriff (rayon libre > 2,9)
uA, wA, zA = PRES["Arme"]
prisme("or", "Inventaire", [cercle_compas(3.38, 64), cercle_compas(3.02, 64)], -0.16, 0.16, rep=PI.rep3(uA, wA, zA))
prisme("neon", "Inventaire", [cercle_compas(2.75, 64, ax, ay), cercle_compas(2.5, 64, ax, ay)], zA - 1.55, zA - 1.42)
# collision : toute la vitrine (alcôve + scène ronde) jusqu'au-dessus des objets exposés
colli("blanc", "Inventaire", PI.b(UI - LI, UI + LI, -PROF_I, 0.0, 0.0, 9.6), rep=PI.rep)
COLLIS_CYL = [("blanc", "Inventaire", (SC_X, SC_Y, R_SCENE, 0.0, 9.6))]
for k, (u, w, z) in PRES.items():
    marqueur("Presentoir_" + k, PI.p(u, w, z), PI.interieur)
panneau("Enseigne_Inventaire", PI, UI, 14.4, 13.0, 3.0, (62, 130, 255), "Inventaire", cadre="bleu", c=0.5,
        texte="INVENTORY")
rond_sol("Inventaire", "bleu", *PI.p(UI, R_SCENE + 1.2 + 3.8)[:2], PI.n, "inventaire")
PRESENTOIR = (PI.p(*PRES["Arme"]), PI.interieur)

# ---------------------------------------------------------------------------------------------------------
# NORD-OUEST (cap 302) : CRATES — 5 socles en arc face à la place (à étages, tambour cannelé façon barillet, liseré
# néon de la couleur de la caisse), celui de NOËL au milieu (plus haut, neige, guirlande), le SAPIN dans le coin
# derrière lui, 2 piles de caisses de décor contre les murs ; ROND au sol devant le socle de Noël
# ---------------------------------------------------------------------------------------------------------
B0 = 302.0
R_SOC, R_NOEL, R_SAPIN = 38.5, 35.0, 45.3
TH1, TH2 = 18.5, 34.7
SOCLES = [("Starter", B0 - TH2, "vert"), ("Outlaw", B0 - TH1, "bleu"), ("Noel", B0, "rouge"),
          ("Bounty", B0 + TH1, "violet"), ("Vault", B0 + TH2, "orange")]
SOCLE_POS = {}

def balles_socle(cx, cy, zone, secteur=None, r_axe=2.55, z0=1.15, n=10):
    """6 balles (étui or + pointe cuivre) debout dans les 6 cannelures du tambour d'un socle (caps 30 + 60 j)"""
    for j in range(6):
        sx, sy = compas(30.0 + 60.0 * j)
        bx, by = cx + r_axe * sx, cy + r_axe * sy
        revol("or", zone, bx, by, [(0, z0), (0.35, z0), (0.35, z0 + 0.1), (0.31, z0 + 0.14), (0.31, z0 + 0.95),
                                   (0, z0 + 0.95)], n=n, secteur=secteur)
        revol("orange", zone, bx, by, [(0, z0 + 0.93), (0.3, z0 + 0.93), (0.27, z0 + 1.12), (0.18, z0 + 1.28),
                                       (0.07, z0 + 1.36), (0, z0 + 1.38)], n=n, secteur=secteur)

for nom, cap, fam in SOCLES:
    dx, dy = compas(cap)
    R = R_NOEL if nom == "Noel" else R_SOC
    cx, cy = R * dx, R * dy
    SOCLE_POS[nom] = (cx, cy)
    if nom == "Noel":
        continue
    g = "socle_" + nom
    revol("blanc", "Caisses", cx, cy, [(0, -1.0), (3.45, -1.0), (3.45, 0.3), (3.3, 0.45), (0, 0.45)], n=48, groupe=g,
          col=[("cyl", (cx, cy, 3.2, 0.0, 3.2 + 3.4))])   # socle + caisse posée dessus
    revol(fam, "Caisses", cx, cy, [(0, 0.4), (3.15, 0.4), (3.15, 0.95), (0, 0.95)], n=48, groupe=g)
    revol("neon", "Caisses", cx, cy, [(2.7, 0.95), (3.18, 0.95), (3.18, 1.15), (2.7, 1.15)], n=48, ferme=True, neon=nom)
    prisme("blanc", "Caisses", [contour_flute(2.5, 0.55, 2.75, n=96, decal=30.0, k=6)], 1.1, 2.65,
           rep=((cx, cy, 0.0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    revol("or", "Caisses", cx, cy, [(0, 2.6), (3.05, 2.6), (3.05, 2.9), (0, 2.9)], n=48, groupe=g)
    revol(fam, "Caisses", cx, cy, [(0, 2.85), (2.8, 2.85), (2.8, 3.2), (0, 3.2)], n=48, groupe=g)
    # v4 : le tambour devient un BARILLET chargé : une balle (étui or, pointe cuivre) dans chacune des 6 cannelures ;
    # pied d'or à la base ; second liseré néon sous la caisse
    balles_socle(cx, cy, "Caisses")
    revol("or", "Caisses", cx, cy, [(3.43, 0.0), (3.62, 0.0), (3.62, 0.22), (3.43, 0.22)], n=48, ferme=True)
    revol("neon", "Caisses", cx, cy, [(2.5, 3.19), (2.86, 3.19), (2.86, 3.27), (2.5, 3.27)], n=48, ferme=True, neon=nom)
    marqueur("Socle_Caisse_" + nom, (cx, cy, 3.2), (-dx, -dy), Caisse=nom)
# socle de Noël : base enneigée, tambour rouge (guirlande d'ampoules), fût blanc, plateau or, liseré néon rouge
NX, NY = SOCLE_POS["Noel"]
dxn, dyn = compas(B0)
revol("blanc", "Noel", NX, NY, [(0, -1.0), (4.6, -1.0), (4.6, 0.3), (4.35, 0.62), (4.0, 0.8), (0, 0.8)], n=48,
      groupe="socle_Noel", col=[("cyl", (NX, NY, 4.6, 0.0, 0.8))], secteur="Noel")
revol("rouge", "Noel", NX, NY, [(0, 0.7), (4.0, 0.7), (4.0, 1.7), (0, 1.7)], n=48, groupe="socle_Noel",
      col=[("cyl", (NX, NY, 4.0, 0.8, 3.8 + 4.9))], secteur="Noel")
revol("blanc", "Noel", NX, NY, [(0, 1.6), (3.4, 1.6), (3.4, 3.2), (0, 3.2)], n=48, groupe="socle_Noel", secteur="Noel")
revol("neon", "Noel", NX, NY, [(3.3, 2.25), (3.48, 2.25), (3.48, 2.55), (3.3, 2.55)], n=48, ferme=True, neon="Noel",
      secteur="Noel")
revol("or", "Noel", NX, NY, [(0, 3.1), (3.9, 3.1), (3.9, 3.8), (0, 3.8)], n=48, groupe="socle_Noel", secteur="Noel")
for i in range(16):
    a = TAU * i / 16
    sphere(("rouge", "or", "vert", "blanc")[i % 4], "Noel", (NX + 4.02 * math.cos(a), NY + 4.02 * math.sin(a), 1.2),
           0.3, secteur="Noel")
marqueur("Socle_Caisse_Noel", (NX, NY, 3.8), (-dxn, -dyn), Caisse="Noel")
TX, TY = R_SAPIN * dxn, R_SAPIN * dyn
R_COL_SAPIN = 6.4
revol("rouge", "Noel", TX, TY, [(0, -1.0), (2.4, -1.0), (2.4, 1.6), (2.7, 1.6), (2.7, 2.3), (0, 2.3)], n=32,
      groupe="sapin", col=[("cyl", (TX, TY, R_COL_SAPIN, 0.0, 17.0))], secteur="Noel")
for (rb, z0, z1) in ((6.0, 2.2, 9.0), (4.7, 7.0, 12.8), (3.3, 10.8, 16.0)):
    revol("vert", "Noel", TX, TY, [(0, z0), (rb, z0), (rb * 0.16, z1), (0, z1)], n=32, groupe="sapin", secteur="Noel")
PN = Pan(B0, R_SAPIN)
prisme("or", "Noel", [etoile_2d(1.6, 0.66)], -0.3, 0.3, rep=((TX, TY, 17.1), PN.rep3(0, 0, 0)[1], (0, 0, 1),
                                                              PN.rep3(0, 0, 0)[3]), secteur="Noel",
       nom="Anim_Etoile_Sapin")                 # v4 : l'étoile du sapin tourne (pivot Marqueur_Pivot_Etoile_Sapin)
for i in range(18):
    a = TAU * i / 18 * 2.35 + 0.4
    h = 3.4 + 0.7 * i
    rr = max(6.0 * (1 - (h - 2.2) / 13.8) + 0.2, 1.0)
    sphere(("rouge", "or", "blanc", "or")[i % 4], "Noel", (TX + rr * math.cos(a), TY + rr * math.sin(a), h), 0.45,
           secteur="Noel")

def cadeau(pan, zone, u, w, z, s, h, fam, ruban, secteur=None, colli_=False):
    boite(fam, zone, pan.b(u - s / 2, u + s / 2, w - s / 2, w + s / 2, z, z + h), rep=pan.rep, visuel=not colli_,
          enterre=False, secteur=secteur)
    boite(ruban, zone, pan.b(u - s / 2 - 0.05, u + s / 2 + 0.05, w - 0.3, w + 0.3, z, z + h + 0.05), rep=pan.rep,
          visuel=True, enterre=False, secteur=secteur)
    boite(ruban, zone, pan.b(u - 0.3, u + 0.3, w - s / 2 - 0.05, w + s / 2 + 0.05, z, z + h + 0.08), rep=pan.rep,
          visuel=True, enterre=False, secteur=secteur)

for (gu, gw, gs, gh, gf, gr) in ((-3.6, 1.2, 2.2, 1.8, "rouge", "or"), (3.4, 1.4, 2.0, 1.6, "vert", "rouge"),
                                 (0.2, 3.7, 1.8, 1.4, "blanc", "rouge"), (-1.4, -3.9, 2.0, 2.0, "or", "rouge")):
    cadeau(PN, "Noel", gu, gw, 0.0, gs, gh, gf, gr, secteur="Noel")
for (u, w, r, h) in ((0.0, 6.5, 7.6, 0.12), (-5.0, 12.5, 3.2, 0.10), (5.4, 11.8, 2.6, 0.14)):
    cx, cy, _ = Pan(B0, R_SAPIN).p(u, w)
    prisme("blanc", "Noel", [cercle(cx, cy, r, 40)], 0.0, h, secteur="Noel")
# piles de caisses de décor contre les murs (entre les socles), avec leur collision
CAISSE_L, CAISSE_H, CAISSE_P = 4.5, 3.3, 3.6
DECO = []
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
rond_sol("Caisses", "or", MC[0], MC[1], compas(B0), "caisses")

# ---------------------------------------------------------------------------------------------------------
# GRANDS ÉCRANS en hauteur, au-dessus de l'enceinte, penchés vers la place (sous le toit)
# ---------------------------------------------------------------------------------------------------------
ecran("Ecran_Noel", 314.0, 27.4, (235, 45, 65), "rouge", "CHRISTMAS CRATE\nHOLLYQUILL BUNDLE", d=50.0, secteur="Ouest")
ecran("Ecran_Classe", cap_de(*PC.p(UC, 0.0)[:2]), 27.4, (120, 64, 240), "violet", "RANKED\nOPENS IN 10 DAYS", d=D_PAN,
      secteur="Nord")
ecran("Ecran_Passe", 74.0, 27.4, (25, 195, 235), "cyan", "PREMIUM PASS\nWYRMFIRE", d=D_PAN, secteur="Est")

# ---------------------------------------------------------------------------------------------------------
# LA PLACE : plateforme ronde (Ø 30, dessus à 1, bord en PENTE DOUCE jusqu'à Ø 37,2), BARILLET de revolver bleu à 6
# chambres, bord orange en saillie, ÉTOILE DE SHÉRIF blanche au moyeu orange ; 12 apparitions
# ---------------------------------------------------------------------------------------------------------
R_PLACE, R_PENTE, Z_PLACE = 15.0, 18.6, 1.0
R_BORD = 13.8
R_CH, RC_EXT, RC_INT = 7.6, 2.7, 1.95
R_MOYEU = 2.6
Z_MOS = 0.6                     # bas de la mosaïque du dessus
revol("blanc", "Place", 0, 0, [(0, -1.0), (R_PENTE, -1.0), (R_PENTE, 0.0), (R_PLACE - 0.05, Z_PLACE - 0.01),
                               (R_PLACE - 0.2, Z_MOS), (0, Z_MOS)], n=96,
      col=[("cyl", (0, 0, R_PLACE, 0.0, Z_PLACE))])
revol("orange", "Place", 0, 0, [(R_BORD, Z_MOS - 0.3), (R_PLACE, Z_MOS - 0.3), (R_PLACE, Z_PLACE + 0.15),
                                (R_BORD, Z_PLACE + 0.15)], n=96, ferme=True)
N_RAMPES = 32
for k in range(N_RAMPES):          # pente douce (15°) : 32 coins de collision, côté haut vers le centre
    a = TAU * k / N_RAMPES
    rm = (R_PLACE + R_PENTE) / 2
    large = 2 * R_PENTE * math.tan(math.pi / N_RAMPES) * 1.04
    rampe("blanc", "Place", (rm * math.cos(a), rm * math.sin(a), Z_PLACE / 2), (large, Z_PLACE, R_PENTE - R_PLACE),
          (-math.cos(a), -math.sin(a)))
incruste("bleu", [cercle(0, 0, 20.1, 96), cercle(0, 0, 19.1, 96)], zone="Place")

def barillet_2d(r=12.6, rn=2.0, cn=13.2, n=192):
    return contour_flute(r, rn, cn, n, decal=30.0)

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
prisme("orange", "Place", [cercle(0, 0, R_MOYEU, 40)], Z_MOS, Z_PLACE,
       coupes=[("prisme", [ETOILE], Z_MOS - 0.01, Z_PLACE + 1.0, REP3_SOL)])
prisme("blanc", "Place", [ETOILE], Z_MOS, Z_PLACE)

# --- chemins de chevrons : de la place vers chaque zone, dans la couleur de la zone (avant le rond s'il y en a un) ---
def chemin(fam, zone, cible, n=2, debut=22.6, pas=4.8):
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
COULEUR_ZONE = {"Jouer": "orange", "Classe": "violet", "Passe": "cyan", "Boutique": "rose", "Classements": "or",
                "Inventaire": "bleu", "Caisses": "or"}
N_CHEVRONS = {"Jouer": 2, "Classe": 2, "Classements": 2, "Boutique": 2, "Inventaire": 2, "Passe": 1, "Caisses": 0}
for z, (pos, reg) in ZONES.items():
    chemin(COULEUR_ZONE[z], z, pos, n=N_CHEVRONS[z])

# =========================================================================================================
# v4 : PETITS DÉTAILS QUI RÉCOMPENSENT (sol, podium, cactus, Noël)
# =========================================================================================================
# --- ÉTOILES DE SHÉRIF incrustées dans le sol (or, dans un rond blanc), en couronne autour de la place, loin des
# chevrons (12 degrés au moins) et des ronds ---
R_ETOILES_SOL = 24.4
CAPS_CHEVRONS = [cap_de(pos[0], pos[1]) for z, (pos, reg) in ZONES.items() if N_CHEVRONS.get(z, 0) > 0]
ETOILES_SOL = []
for k in range(16):
    cap = 11.25 + 22.5 * k
    if any(min(abs(cap - c), 360 - abs(cap - c)) < 12.0 for c in CAPS_CHEVRONS):
        continue
    ex, ey = R_ETOILES_SOL * compas(cap)[0], R_ETOILES_SOL * compas(cap)[1]
    if any(math.hypot(ex - rx, ey - ry) < rd / 2 + 2.5 for (rx, ry, rd) in RONDS.values()):
        continue
    ETOILES_SOL.append((ex, ey))
    incruste("blanc", [cercle(ex, ey, 1.45, 32), cercle(ex, ey, 1.12, 32)], zone="Sol")
    incruste("or", [[(ex + x, ey + y) for (x, y) in etoile_2d(0.98, 0.45, n=6, a0=math.radians(cap))]], zone="Sol")

# --- TAPIS ROUGE bordé d'or devant le PODIUM (incrusté, affleurant) ---
def rect_pan(pan, u0, u1, w0, w1):
    return [pan.p(u0, w0)[:2], pan.p(u1, w0)[:2], pan.p(u1, w1)[:2], pan.p(u0, w1)[:2]]
L_TAPIS, W_TAPIS0, W_TAPIS1 = 5.6, P_PROF + 0.05, P_PROF + 7.4
incruste("or", [rect_pan(PPo, UPo - L_TAPIS, UPo + L_TAPIS, W_TAPIS0, W_TAPIS1),
                rect_pan(PPo, UPo - L_TAPIS + 0.5, UPo + L_TAPIS - 0.5, W_TAPIS0 + 0.5, W_TAPIS1 - 0.5)], zone="Podium")
incruste("rouge", [rect_pan(PPo, UPo - L_TAPIS + 0.5, UPo + L_TAPIS - 0.5, W_TAPIS0 + 0.5, W_TAPIS1 - 0.5)], zone="Podium")

# --- CACTUS en pot (western) : pot orange cerclé d'or, sable, cactus vert à 2 bras, fleur rose. Posés sur le
# COMPTOIR du SHOP, à ses deux bouts (dans sa collision : rien à contourner, aucun recoin créé au sol) ---
CACTUS = []

def cactus(x, y, z0=0.0, e=1.0, cap_bras=0.0, zone="Boutique"):
    def P(r, z):
        return (r * e, z0 + z * e)
    revol("orange", zone, x, y, [P(0, -0.05), P(1.0, -0.05), P(1.18, 1.25), P(0, 1.25)], n=24)
    revol("or", zone, x, y, [P(1.12, 1.1), P(1.32, 1.1), P(1.32, 1.42), P(1.12, 1.42)], n=24, ferme=True)
    revol("blanc", zone, x, y, [P(0, 1.2), P(1.14, 1.2), P(1.14, 1.3), P(0, 1.3)], n=24)          # sable clair
    h, rc = 4.3, 0.62
    prof = [(0, 1.25)] + [(rc, 1.25 + (h - rc - 1.25) * t / 3) for t in range(4)]
    prof += [(rc * math.cos(math.radians(a)), h - rc + rc * math.sin(math.radians(a))) for a in (30, 55, 75)]
    prof += [(0, h)]
    revol("vert", zone, x, y, [P(r, z) for (r, z) in prof], n=16)
    dx, dy = compas(cap_bras)
    for (s_, zb, lh) in ((1, 2.0, 1.1), (-1, 2.6, 0.8)):
        ch = [(x + s_ * dx * e * (0.45 + 0.75 * math.sin(math.pi / 2 * t / 6)),
               y + s_ * dy * e * (0.45 + 0.75 * math.sin(math.pi / 2 * t / 6)),
               z0 + e * (zb + 0.75 * (1 - math.cos(math.pi / 2 * t / 6)))) for t in range(7)]
        ex, ey = x + s_ * dx * e * 1.2, y + s_ * dy * e * 1.2
        ch += [(ex, ey, z0 + e * (zb + 0.75 + lh * t / 3)) for t in range(1, 4)]
        maillage("vert", zone, tube_fn(ch, 0.34 * e, cotes=10))
        sphere("vert", zone, (ex, ey, z0 + e * (zb + 0.75 + lh)), 0.34 * e, subdiv=1)
    sphere("rose", zone, (x, y, z0 + e * (h + 0.05)), 0.3 * e, subdiv=1)
    CACTUS.append((x, y, z0))

for uu in (-LB_ + 0.9, LB_ - 0.9):
    cx_, cy_, _ = PB.p(UB + uu, -0.2)
    cactus(cx_, cy_, z0=3.9, e=0.85, cap_bras=PB.cap + 90.0)

# --- NOËL : 2 SUCRES D'ORGE contre le socle de Noël, GUIRLANDE en festons (ampoules) au-dessus des socles ---
def sucre_orge(x, y, cap_crosse, z0=0.8, h=5.4, r=0.38):
    dx, dy = compas(cap_crosse)
    ch = [(x, y, z0 + (h - z0) * t / 8) for t in range(9)]
    ch += [(x + dx * 0.72 * (1 - math.cos(math.pi * t / 8)), y + dy * 0.72 * (1 - math.cos(math.pi * t / 8)),
            h + 0.72 * math.sin(math.pi * t / 8)) for t in range(1, 9)]
    ch += [(x + dx * 1.44, y + dy * 1.44, h - 0.45)]
    maillage("blanc", "Noel", tube_fn(ch, r, cotes=12), secteur="Noel")
    # rayures rouges en relief (anneaux un peu plus gros) le long de la canne
    tranches = [(i, i + 1) for i in range(1, len(ch) - 2, 2)]
    maillage("rouge", "Noel", tube_fn(ch, r + 0.05, cotes=12, tranches=tranches), secteur="Noel")

for s in (-1, 1):
    a = B0 + 180.0 + s * 62.0                      # de part et d'autre de la face du socle, côté place
    sx, sy = NX + 4.15 * compas(a)[0], NY + 4.15 * compas(a)[1]
    sucre_orge(sx, sy, a + s * 90.0)

GUIRLANDE_Z, GUIRLANDE_FLECHE = 12.4, 1.1
for pan in (PAN["Caisses_O"], PAN["Caisses_N"]):
    u0, u1 = pan.uL + 2.6, pan.uR - 2.6
    n_f = max(1, int(round((u1 - u0) / 5.6)))
    pas = (u1 - u0) / n_f
    for j in range(n_f):
        ch = []
        for t in range(13):
            uu = u0 + pas * (j + t / 12)
            zz = GUIRLANDE_Z - GUIRLANDE_FLECHE * math.sin(math.pi * t / 12)
            ch.append(pan.p(uu, 0.75, zz))
        maillage("vert", "Noel", tube_fn(ch, 0.26, cotes=8), secteur="Noel")
        for kb, t in enumerate((2, 4, 6, 8, 10)):
            uu = u0 + pas * (j + t / 12)
            zz = GUIRLANDE_Z - GUIRLANDE_FLECHE * math.sin(math.pi * t / 12) - 0.42
            if kb % 2 == 0:
                sphere("neon", "Noel", pan.p(uu, 0.75, zz), 0.24, subdiv=1, secteur="Noel", neon="Noel")
            else:
                sphere("or", "Noel", pan.p(uu, 0.75, zz), 0.24, subdiv=1, secteur="Noel")
        # crochet or à chaque attache
        sphere("or", "Noel", pan.p(u0 + pas * j, 0.75, GUIRLANDE_Z + 0.05), 0.32, subdiv=1, secteur="Noel")
    sphere("or", "Noel", pan.p(u1, 0.75, GUIRLANDE_Z + 0.05), 0.32, subdiv=1, secteur="Noel")

# --- PIÈCES ANIMÉES : marqueurs de pivot (Part invisible : UpVector = axe de rotation, attributs pour le code) ---
ANIMS = []

def pivot_anim(nom, piece, pos, haut, regard, angle=360.0, duree=20.0, va_et_vient=False, deplacement=(0.0, 0.0, 0.0),
               phase=0.0, **attrs):
    marqueur(nom, pos, regard, taille=(0.4, 0.4, 0.4), haut=haut, Piece=piece, Axe=(0.0, 1.0, 0.0), Angle=angle,
             Deplacement=deplacement, Duree=duree, VaEtVient=va_et_vient, Phase=phase, **attrs)
    ANIMS.append({"marqueur": nom, "piece": piece, "angle": angle, "duree": duree, "va_et_vient": va_et_vient})

pivot_anim("Marqueur_Pivot_Soleil_Inventaire", "Anim_Soleil_Inventaire", PI.p(UI, -PROF_I + 0.16, Z_SOLEIL),
           PI.interieur + (0.0,), (0.0, 0.0, 1.0), angle=360.0, duree=40.0)
pivot_anim("Marqueur_Pivot_Coupe_Podium", "Anim_Coupe_Podium", (CX_T, CY_T, 12.2), (0.0, 0.0, 1.0),
           PPo.interieur, angle=360.0, duree=16.0)
pivot_anim("Marqueur_Pivot_Etoile_Sapin", "Anim_Etoile_Sapin", (TX, TY, 17.1), (0.0, 0.0, 1.0), (-dxn, -dyn),
           angle=360.0, duree=7.0, Secteur="Noel")

# =========================================================================================================
# LE TOIT OUVRANT
#   tambour blanc (posé sur l'enceinte, fenêtres en plein cintre, pilastres bleus), toiture conique (sous-face
#   BLANCHE, dessus bleu, rive orange) qui MONTE vers une grande ouverture ronde au-dessus de la place (anneau orange),
#   14 fermes bleues + 1 cercle de pannes, 12 lampes suspendues, 2 rails gris qui traversent l'ouverture et 2 grands
#   VOLETS (dessous blanc, dessus orange) coulissés à l'est et à l'ouest : le ciel se voit par une fente de 29 studs.
#   Tout ce qui est au-dessus des têtes s'appelle Toit_* (le pilote règle leurs ombres) ; le tambour : *_Tambour.
# =========================================================================================================
R_OUV = 23.0                   # rayon libre de l'ouverture (intérieur de l'anneau)
Z_OUV = 40.5                   # sous-face du toit au bord de l'ouverture
PENTE_TOIT = 0.1406            # la sous-face descend de 0,14 stud par stud vers le tambour
EP_SOUS, EP_TOIT = 0.6, 2.2    # couche blanche (sous-face), épaisseur totale
DEMI_FENTE = 14.5              # les volets laissent |x| < 14,5 ouvert
Y_RAIL = 16.5

def z_toit(r):
    return Z_OUV - (r - R_OUV) * PENTE_TOIT

Z_ANNEAU_B = z_toit(25.0) - 1.3
Z_ANNEAU_H = z_toit(25.0) + EP_TOIT + 0.9
Z_VOLET = Z_ANNEAU_H + 1.4      # dessous des volets (posés sur les rails)
Z_TAMBOUR = 37.0                # haut du tambour (caché dans la toiture)
POLY_TAMB = polygone(EP - 2.5)  # face intérieure du tambour

def rayon_poly(poly, cap):
    """distance du centre au polygone convexe poly le long du cap"""
    dx, dy = compas(cap)
    best = None
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x0 * ey - y0 * ex) / den            # t d = P0 + u E
        u = (x0 * dy - y0 * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = t if best is None else min(best, t)
    return best

def anneau_toit(r_in, dz0, dz1, marge=0.4, n=96):
    """couche de toiture entre le cercle r_in et le polygone de l'enceinte (+ marge), épaisseur dz0..dz1 au-dessus
    de la sous-face z_toit(r) : solide fermé, sommets aux mêmes caps (coins du polygone compris)"""
    poly = polygone(EP + marge)
    caps = sorted(set([round(360.0 * i / n, 6) for i in range(n)] + [round(cap_de(*c), 6) for c in poly]))
    def fn(bm):
        ib, it, ob, ot = [], [], [], []
        for cp in caps:
            s, c = compas(cp)
            R = rayon_poly(poly, cp)
            ib.append(bm.verts.new((r_in * s, r_in * c, z_toit(r_in) + dz0)))
            it.append(bm.verts.new((r_in * s, r_in * c, z_toit(r_in) + dz1)))
            ob.append(bm.verts.new((R * s, R * c, z_toit(R) + dz0)))
            ot.append(bm.verts.new((R * s, R * c, z_toit(R) + dz1)))
        faces = []
        m = len(caps)
        for i in range(m):
            j = (i + 1) % m
            faces.append(bm.faces.new([ib[i], ob[i], ob[j], ib[j]]))
            faces.append(bm.faces.new([it[i], it[j], ot[j], ot[i]]))
            faces.append(bm.faces.new([ib[i], ib[j], it[j], it[i]]))
            faces.append(bm.faces.new([ob[i], ot[i], ot[j], ob[j]]))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
    return fn

maillage("blanc", "Toit", anneau_toit(24.8, 0.0, EP_SOUS))
maillage("bleu", "Toit", anneau_toit(24.8, EP_SOUS, EP_TOIT))
# rive orange autour de la toiture (vue d'en haut et de loin) et anneau orange de l'ouverture (bande blanche dedans)
prisme("orange", "Toit", [polygone(EP + 0.9), polygone(EP + 0.25)], z_toit(60.0) - 0.4, z_toit(50.0) + EP_TOIT + 0.3)
revol("orange", "Toit", 0, 0, [(R_OUV, Z_ANNEAU_B), (25.4, Z_ANNEAU_B), (25.4, Z_ANNEAU_H), (R_OUV, Z_ANNEAU_H)], n=96,
      ferme=True)
revol("blanc", "Toit", 0, 0, [(R_OUV - 0.15, Z_ANNEAU_B + 0.45), (R_OUV + 0.05, Z_ANNEAU_B + 0.45),
                              (R_OUV + 0.05, Z_ANNEAU_B + 1.05), (R_OUV - 0.15, Z_ANNEAU_B + 1.05)], n=96, ferme=True)
revol("blanc", "Toit", 0, 0, [(25.35, Z_ANNEAU_B - 0.01), (25.6, Z_ANNEAU_B - 0.01), (25.6, z_toit(25.6) + 0.05),
                              (25.35, z_toit(25.35) + 0.05)], n=96, ferme=True)

# --- le tambour (posé sur l'enceinte, derrière la corniche) : fenêtres en plein cintre, cadres et pilastres bleus ---
FENETRES = [("Boutique", 10.0), ("Podium", 9.0), ("T_Classe", 6.4), ("T_SuiteVictoires", 6.4), ("Fontaine", 9.0),
            ("Inventaire", 11.0), ("Caisses_O", 10.0)]
Z_FEN0, Z_FEN_HAUT = 22.6, 34.0
coupes_fen = []
for nom, W in FENETRES:
    pan = PAN[nom]
    rep = pan.rep3(pan.u_mil, 0.0, 0.0)
    z1 = Z_FEN_HAUT - W / 2
    coupes_fen.append(("prisme", [fenetre_2d(W, Z_FEN0, z1)], -EP - 1.0, -EP + 3.0, rep))
    prisme("bleu", "Tambour", [fenetre_2d(W + 1.2, Z_FEN0 - 0.6, z1), fenetre_2d(W - 0.3, Z_FEN0 + 0.15, z1)],
           -(EP - 2.5) - 0.1, -(EP - 2.5) + 0.35, rep=rep)
    boite("orange", "Tambour", pan.b(pan.u_mil - W / 2 - 0.9, pan.u_mil + W / 2 + 0.9, -(EP - 2.5) - 0.1,
                                     -(EP - 2.5) + 0.75, Z_FEN0 - 1.0, Z_FEN0 - 0.6), rep=pan.rep, visuel=True,
          enterre=False)
TAMBOUR = prisme("blanc", "Tambour", [polygone(EP - 0.06), POLY_TAMB], H_MUR + 0.6, Z_TAMBOUR, coupes=coupes_fen)
for i in range(len(PANS)):     # pilastres bleus du tambour (les fermes du toit s'y posent)
    cx, cy, bx, by = bissectrice(i, POLY_TAMB)
    tx, ty = by, -bx
    a = math.degrees(math.atan2(ty, tx))
    boite("bleu", "Tambour", (-1.2, 1.2, -0.5, 0.7, H_MUR + 0.9, Z_TAMBOUR - 0.1), rep=(cx, cy, a), visuel=True,
          enterre=False)

# --- fermes (treillis bleus) : une par coin, de l'anneau au pilastre du tambour ---
CAPS_FERMES = [cap_de(*c) for c in POLY_TAMB]

def ferme(cap, r0, r1, n_pan=6):
    s, c = compas(cap)
    rep = ((0.0, 0.0, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0), (c, -s, 0.0))
    zt = lambda r: z_toit(r) + 0.15
    D = lambda r: 1.6 + 1.4 * (r - r0) / (r1 - r0)
    zb = lambda r: z_toit(r) - D(r)
    prisme("bleu", "Toit", [[(r0, zt(r0) - 0.75), (r1, zt(r1) - 0.75), (r1, zt(r1)), (r0, zt(r0))]], -0.6, 0.6, rep=rep)
    prisme("bleu", "Toit", [[(r0, zb(r0)), (r1, zb(r1)), (r1, zb(r1) + 0.6), (r0, zb(r0) + 0.6)]], -0.6, 0.6, rep=rep)
    haut = lambda r: zt(r) - 0.375
    bas = lambda r: zb(r) + 0.3
    rs = [r0 + (r1 - r0) * i / n_pan for i in range(n_pan + 1)]
    for i in range(n_pan):
        a_ = (rs[i], haut(rs[i])) if i % 2 == 0 else (rs[i], bas(rs[i]))
        b_ = (rs[i + 1], bas(rs[i + 1])) if i % 2 == 0 else (rs[i + 1], haut(rs[i + 1]))
        e_ = 0.40 if i % 2 == 0 else 0.36
        prisme("bleu", "Toit", [bande(a_, b_, 0.22)], -e_, e_, rep=rep)
    for r in (r0 + 0.36, r1 - 0.36):
        prisme("bleu", "Toit", [bande((r, bas(r)), (r, haut(r)), 0.3)], -0.47, 0.47, rep=rep)

for i, cp in enumerate(CAPS_FERMES):
    ferme(cp, 25.2, math.hypot(*POLY_TAMB[i]) - 0.2)

# --- cercle de pannes (r = 37) et 12 LAMPES suspendues au milieu des pannes (marqueurs Lumiere_Toit_*) ---
R_PANNE = 37.0
LAMPES = []
SANS_LAMPE = {5, 7}                      # 2 des 5 travées étroites du sud (12 lampes en tout)
for i in range(len(CAPS_FERMES)):
    c1, c2 = CAPS_FERMES[i], CAPS_FERMES[(i + 1) % len(CAPS_FERMES)]
    P1 = (R_PANNE * compas(c1)[0], R_PANNE * compas(c1)[1])
    P2 = (R_PANNE * compas(c2)[0], R_PANNE * compas(c2)[1])
    L = math.hypot(P2[0] - P1[0], P2[1] - P1[1])
    U = ((P2[0] - P1[0]) / L, (P2[1] - P1[1]) / L, 0.0)
    zp = z_toit(R_PANNE)
    prisme("bleu", "Toit", [rect(0.0, L, zp - 0.8 + 0.03 * (i % 2), zp + 0.25 - 0.03 * (i % 2))], -0.35, 0.35,
           rep=((P1[0], P1[1], 0.0), U, (0.0, 0.0, 1.0), (-U[1], U[0], 0.0)))
    if i in SANS_LAMPE:
        continue
    mx, my = (P1[0] + P2[0]) / 2, (P1[1] + P2[1]) / 2
    za = zp - 0.8
    revol("gris", "Toit", mx, my, [(0, za - 0.9), (0.18, za - 0.9), (0.18, za + 0.1), (0, za + 0.1)], n=8)
    revol("blanc", "Toit", mx, my, [(0, za - 0.75), (0.45, za - 0.75), (1.5, za - 1.75), (1.5, za - 1.9), (0, za - 1.9)],
          n=24)
    revol("neon", "Toit", mx, my, [(0, za - 2.0), (1.32, za - 2.0), (1.32, za - 1.85), (0, za - 1.85)], n=24)
    LAMPES.append((mx, my, za - 2.5))
for k, (x, y, z) in enumerate(LAMPES, 1):
    marqueur("Lumiere_Toit_%d" % k, (x, y, z))

# --- rails (gris) qui traversent l'ouverture, poteaux sur la toiture, VOLETS coulissés à l'est et à l'ouest ---
for yr in (-Y_RAIL, Y_RAIL):
    boite("gris", "Toit", (-51.0, 51.0, yr - 0.55, yr + 0.55, Z_ANNEAU_H, Z_ANNEAU_H + 1.4), visuel=True, enterre=False)
    for s in (-1, 1):
        for xp in (21.0, 28.0, 35.0, 42.0, 49.0):
            r = math.hypot(xp, yr)
            boite("gris", "Toit", (s * xp - 0.45, s * xp + 0.45, yr - 0.45, yr + 0.45, z_toit(r) + EP_TOIT - 0.3,
                                   Z_ANNEAU_H + 0.05), visuel=True, enterre=False)
for s in (-1, 1):
    x0, x1 = sorted((s * DEMI_FENTE, s * 46.0))
    boite("blanc", "Toit", (x0, x1, -27.0, 27.0, Z_VOLET, Z_VOLET + 0.45), visuel=True, enterre=False)
    boite("orange", "Toit", (x0, x1, -27.0, 27.0, Z_VOLET + 0.45, Z_VOLET + 1.9), visuel=True, enterre=False)
    xb = s * DEMI_FENTE
    boite("blanc", "Toit", (min(xb, xb - s * 0.2), max(xb, xb - s * 0.2), -27.1, 27.1, Z_VOLET + 0.7, Z_VOLET + 1.3),
          visuel=True, enterre=False)                     # bande blanche sur la tranche qui coulisse
    for xr in (21.5, 28.0, 34.5, 41.0):
        boite("bleu", "Toit", (s * xr - 0.4, s * xr + 0.4, -26.6, 26.6, Z_VOLET + 1.85, Z_VOLET + 2.35), visuel=True,
              enterre=False)
marqueur("Puits_Lumiere", (0.0, 0.0, Z_ANNEAU_B), None, taille=(2 * DEMI_FENTE, 0.2, 2 * R_OUV), Rayon=R_OUV,
         DemiFente=DEMI_FENTE, HautVolets=round(Z_VOLET - Z_ANNEAU_B, 2))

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
PORTAILS = {m["nom"][len("Portail_"):]: m for m in MARQUEURS if m["nom"] in ("Portail_Jouer", "Portail_Classe")}
# marqueurs des panneaux (le pilote y colle un SurfaceGui Face = Front) : Part (largeur, hauteur, 0,2) dont la face
# arrière est 0,05 DEVANT la surface visible du panneau, LookVector = normale (vers le joueur, penchée pour les écrans)
for nom, pa in PANNEAUX.items():
    c, nn = pa["centre"], pa["normale"]
    d = pa["ep"] / 2 + 0.05 + 0.1
    marqueur(nom, tuple(c[i] + nn[i] * d for i in range(3)), nn, taille=(pa["larg"], pa["haut"], 0.2))

# lumière proposée : celle de GRIDLOCK / du lobby v2 (même DA), au format de la table `lumiere` des CARTES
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
# COLLISIONS (boîtes droites, boîtes tournées, cylindres, rampes) — repère Blender, converties au format Roblox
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
    """[(fam, zone, type, données)] : exactement ce qui part dans le JSON (box / boxr / cyl / wedge)"""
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
    for (fam, zone, d) in COLLIS_CYL:
        out.append((fam, zone, "cyl", tuple(d)))
    for (fam, zone, c, s, h) in RAMPES:
        out.append((fam, zone, "wedge", (c[0], c[1], c[2], s[0], s[1], s[2], h[0], h[1])))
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
        elif t == "wedge":
            cx, cy, cz, large, haut, long_, hx, hy = d
            out.append({"t": "wedge", "c": vers_roblox(cx, cy, cz), "s": [round(large, 3), round(haut, 3), round(long_, 3)],
                        "haut_vers": regard_roblox((hx, hy)), "fam": fam, "zone": zone})
        else:
            cx, cy, r, z0, z1 = d
            out.append({"t": "cyl", "c": vers_roblox(cx, cy, (z0 + z1) / 2), "h": round(z1 - z0, 3),
                        "d": round(2 * r, 3), "fam": fam, "zone": zone})
    return out

# =========================================================================================================
# SECTEURS (regroupement des MeshParts) et ÉTAPES (construction en direct)
# =========================================================================================================
# v4 : moins de MeshParts (l'enceinte et le tambour rejoignent le centre ; les petits secteurs sont regroupés)
SECTEUR = {"Sol": "Centre", "Place": "Centre", "Enceinte": "Centre", "Jouer": "Nord", "Classe": "Nord",
           "Grille": "Grille", "Passe": "Est", "Boutique": "Est", "Podium": "Sud", "Classements": "Sud",
           "Fontaine": "Sud", "Inventaire": "Ouest", "Caisses": "Ouest", "Noel": "Noel", "Ecrans": "Haut",
           "Toit": "Toit", "Tambour": "Centre"}
ETAPES = {
    "sol": ["Sol"], "place": ["Place"], "enceinte": ["Enceinte"], "jouer": ["Jouer"], "classe": ["Classe", "Grille"],
    "passe": ["Passe"], "boutique": ["Boutique"], "podium": ["Podium"], "classements": ["Classements"],
    "fontaine": ["Fontaine"], "inventaire": ["Inventaire"], "caisses": ["Caisses", "Noel"], "ecrans": ["Ecrans"],
    "tambour": ["Tambour"], "toit": ["Toit"],
}

def secteur_de(p):
    return p.get("secteur") or SECTEUR.get(p["zone"], p["zone"])

def cle_neon(p):
    return p.get("neon") or p["zone"]

def zone_mesh(p):
    if p.get("nom"):
        return p["nom"]                    # pièce spéciale (lame, voyant, Anim_*) : MeshPart à son nom exact
    if p["fam"] == "neon":
        k = cle_neon(p)
        return "Toit_Neon" if k == "Toit" else "Neon_" + k
    if p.get("sol"):
        return "Sol_Centre"
    if secteur_de(p) == "Toit":
        return "Toit_" + p["fam"].capitalize()
    nom = "%s_%s" % (p["fam"].capitalize(), secteur_de(p))
    return FUSION.get(nom, nom)

# v4 : les tout petits MeshParts rejoignent un plus gros de la même famille (moins de MeshParts)
FUSION = {"Bleu_Est": "Bleu_Centre", "Bleu_Nord": "Bleu_Centre", "Orange_Sud": "Orange_Centre",
          "Rouge_Ouest": "Rouge_Centre", "Rouge_Sud": "Rouge_Centre"}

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
    if fam == "verre":
        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Alpha"].default_value = 0.42
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    elif fam == "fond":
        bsdf.inputs["Roughness"].default_value = 0.5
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
    elif p["t"] == "fn":
        p["fn"](bm)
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
        if h < 1e-9:                       # face dégénérée (aire nulle) : UV quelconques
            tx, ty = 1.0, 0.0
        else:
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

def reset(nom_scene=SCENE, prefixe="LV4_"):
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

def ambiance_directe(nom_scene=SCENE, pre="LV4_"):
    """EN DIRECT : un soleil et un ciel clair à NOTRE scène (pour que le user la voie bien en mode Rendu)"""
    sc = bpy.data.scenes[nom_scene]
    col = bpy.data.collections[nom_scene]
    nom = pre + "Soleil"
    sun = bpy.data.objects.get(nom)
    if sun is None:
        sun = bpy.data.objects.new(nom, bpy.data.lights.new(nom, "SUN"))
        col.objects.link(sun)
    sun.data.energy = 3.6
    sun.data.angle = math.radians(1.5)
    sun.rotation_euler = (math.radians(34), 0, math.radians(-35))
    w = bpy.data.worlds.get(pre + "Ciel") or bpy.data.worlds.new(pre + "Ciel")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.50, 0.68, 1.0, 1)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass

def construire(nom_scene=SCENE, etapes=None, prefixe="", controle=False):
    """construit les étapes demandées (toutes si None) dans la scène nom_scene, collection du même nom ; prefixe =
    « LV4_ » dans le Blender du user (tout ce qu'on crée le porte), « » en arrière-plan (noms exacts du FBX)"""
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
        p0 = lst[0][0]
        me.materials.append(mats["neon_" + cle_neon(p0)] if p0["fam"] == "neon" else mats[p0["fam"]])
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        TRIANGLES[cle] = len(me.polygons)
    if "panneaux" in etapes:
        poser_panneaux_marqueurs(col, pre)
    return sc

NOM_FOND = "Fond_Panneaux"

def poser_panneaux_marqueurs(col, pre):
    # v4 : TOUS les panneaux (enseignes, tableaux, écrans) = UN SEUL MeshPart sombre « Fond_Panneaux » (le code dessine
    # sur les Part-marqueurs du même nom que chaque panneau, posées juste devant : rien ne change pour lui)
    nom_f = pre + NOM_FOND
    ancien = bpy.data.objects.get(nom_f)
    if ancien is not None:
        d = ancien.data
        bpy.data.objects.remove(ancien, do_unlink=True)
        if d.users == 0:
            bpy.data.meshes.remove(d)
    me = bpy.data.meshes.new(nom_f)
    bm = bmesh.new()
    for nom, pa in PANNEAUX.items():
        bm_boite_orientee(bm, pa["centre"], pa["droite"], pa["haut_v"], pa["normale"], pa["larg"], pa["haut"], pa["ep"])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(materiau("fond", pre))
    ob = bpy.data.objects.new(nom_f, me)
    col.objects.link(ob)
    TRIANGLES[NOM_FOND] = len(me.polygons)
    # marqueurs : petits cubes (les 4 d'orientation + tous les marqueurs)
    orient = [("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)),
              ("Marqueur_Z", (0, 0, 50))]
    for nom, pos in orient + [(m["nom"], m["pos"]) for m in MARQUEURS]:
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
        if m.get("haut") is not None:
            e["haut"] = regard_roblox(m["haut"])
        if m["rotY"] is not None:
            e["rotY"] = m["rotY"]
        if m["attrs"]:
            # attributs : les vecteurs (axes, déplacements) sont écrits dans le REPÈRE DU MARQUEUR (pas de conversion)
            e["attributs"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in m["attrs"].items()}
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
    def simple(nom):
        return {"pos": marq[nom]["pos"], "taille": marq[nom]["taille"], "regard": marq[nom].get("regard")}
    return {
        "repere": "Roblox, origine = centre de la place (dessus du sol à Y = 0), Y = haut ; Blender (x, y, z) -> (x, z, -y)",
        "collisions": collisions(),
        "spawns": [{"nom": "Marqueur_Spawn_%d" % i, "pos": R(x, y, z), "pos_perso": R(x, y, z + 3.2),
                    "regard": regard_roblox(REGARD_SPAWN)} for i, (x, y, z) in enumerate(SPAWNS, 1)],
        "regard": regard_roblox(REGARD_SPAWN),
        "zones": {z: {"pos": R(*pos), "regard": regard_roblox(reg)} for z, (pos, reg) in ZONES.items()},
        "portails": {z: {"centre": marq["Portail_" + z]["pos"], "taille": marq["Portail_" + z]["taille"],
                         "regard": marq["Portail_" + z]["regard"]} for z in PORTAILS},
        "vortex": {z: simple("Portail_%s_Vortex" % z) for z in PORTAILS},
        "ronds": {z: dict(simple("Rond_" + z), diametre=d) for z, (cx, cy, d) in RONDS.items()},
        "enseignes": panneaux("Enseigne_"),
        "tableaux": panneaux("Tableau_"),
        "ecrans": panneaux("Ecran_"),
        "ecrans_portails": panneaux("Portail_"),
        "socles": {m["nom"][len("Socle_Caisse_"):]: {"pos": marq[m["nom"]]["pos"], "regard": marq[m["nom"]]["regard"]}
                   for m in MARQUEURS if m["nom"].startswith("Socle_Caisse_")},
        "socle_wyrmfire": {"pos": marq["Socle_Wyrmfire"]["pos"], "regard": marq["Socle_Wyrmfire"]["regard"]},
        "deco_caisses": [{"nom": m["nom"], "pos": marq[m["nom"]]["pos"], "rotY": m["rotY"], "type": m["attrs"]["Type"],
                          "echelle": m["attrs"]["Echelle"], "taille": list(m["taille"]), "pile": m["attrs"]["Pile"],
                          "niveau": m["attrs"]["Niveau"]} for m in MARQUEURS if m["nom"].startswith("Deco_Caisse_")],
        "presentoir": {"pos": R(*PRESENTOIR[0]), "regard": regard_roblox(PRESENTOIR[1])},
        "presentoirs": {k: simple("Presentoir_" + k) for k in PRES},
        "puits_lumiere": dict(simple("Puits_Lumiere"), attributs=marq["Puits_Lumiere"]["attributs"]),
        "lumieres_toit": [marq["Lumiere_Toit_%d" % k]["pos"] for k in range(1, len(LAMPES) + 1)],
        "toit": {"sous_face_ouverture": Z_OUV, "pente": PENTE_TOIT, "rayon_ouverture": R_OUV,
                 "demi_fente": DEMI_FENTE, "haut_tambour": Z_TAMBOUR},
        "marqueurs": marq,
        "familles": {f: list(v[2]) for f, v in FAMILLES.items()},
        "images_familles": {f: v[0] for f, v in FAMILLES.items()},
        "neon": {z: list(c) for z, c in NEON.items()},
        "demi": round(max(max(abs(x), abs(y)) for x, y in COINS), 3),
        "rayon_enceinte": round(max(math.hypot(x, y) for x, y in COINS), 2),   # coin intérieur le plus loin
        "portail_iris": {
            "explication": ("6 lames posées FERMÉES ; ouvrir = tourner chaque lame de OuvertureAngle degrés autour de "
                            "l'axe OuvertureAxe (repère de son Marqueur_Pivot_Lame_i : axe Y = vers la place) : "
                            "cf = Pivot.CFrame * CFrame.fromAxisAngle(axe, angle) * Pivot.CFrame:ToObjectSpace(lame0)"),
            "lames": [{"piece": nom, "pivot": "Marqueur_Pivot_Lame_%d" % k,
                       "pivot_pos": marq["Marqueur_Pivot_Lame_%d" % k]["pos"],
                       "axe_monde": marq["Marqueur_Pivot_Lame_%d" % k]["haut"], "angle": IRIS_ANGLE,
                       "duree": IRIS_DUREE, "decalage": 0.0} for k, (nom, _, _) in enumerate(IRIS, 1)],
            "barriere": simple("Portail_Jouer_Barriere"), "voyant": "Portail_Jouer_Voyant",
            "couleurs_voyant": {k: list(v) for k, v in VOYANT.items()},
            "lumiere": marq["Lumiere_Portail_Jouer"]["pos"]},
        "anims": [dict(a, pivot_pos=marq[a["marqueur"]]["pos"], axe_monde=marq[a["marqueur"]]["haut"]) for a in ANIMS],
        "pieces_speciales": SPECIALES,
        "panneaux_fusionnes": NOM_FOND,
        "secteurs_noel": ["Noel"],
        "secteurs_grille": ["Grille"],
        "secteurs_toit": ["Toit"],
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
            o.select_set(o.type == "MESH", view_layer=vl)
        bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True,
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
