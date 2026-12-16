# FONTAINE du lobby v5 de « SixShot Revolvers » (agent FONTAINE, 2026-12-13) : « la Source des six coups ».
#
# Une pièce maîtresse moderne dans la DA « salon d'hiver » (pierre claire, graphite, laiton champagne, lumière) :
#   - un MUR D'EAU : stèle de graphite poli entre deux lames d'ivoire effilées qui sortent de l'eau ; en haut, un bec en
#     laiton champagne dont la fente lumineuse (LED chaude) lâche une lame d'eau de 12,5 studs ;
#   - un BASSIN À DÉBORDEMENT (pierre claire, murets ivoire à liseré champagne) : à l'avant, l'eau passe par-dessus un
#     fil de laiton, glisse sur une face graphite et tombe dans une rigole éclairée (LED glacée) ;
#   - au fond, sous l'eau, un médaillon en BARILLET (anneau champagne cannelé, 6 chambres) : ses 6 chambres lancent 6
#     JETS LAMINAIRES en couronne (« six coups ») ; de temps en temps une SALVE (les jets repartent un par un).
#
# Ce fichier construit l'ARCHITECTURE (exportée en FBX, fusionnée par famille) et, pour les rendus seulement, l'eau
# telle que le module client LobbyFontaine.lua la fera vivre dans Roblox (mêmes cotes, lues dans les marqueurs).
#
# REPÈRE : celui du lobby (INTERFACES §5) : Blender x = est, y = nord, z = haut, origine = centre de la place,
# 1 unité = 1 stud ; Roblox = (x, z, -y). Repère du PAN (mur cap 230) : u = vers la droite vu de la place,
# w = vers la place (0 = face du mur), z = haut ; u = 0 au milieu du pan.
#
# En direct (Blender du user, scène LV5_Fontaine, préfixe LV5_Fontaine_, une étape courte par appel) :
#   p = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_fontaine\fontaine.py"
#   G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
#   G["construire"]("LV5_Fontaine", etapes=["scene"])      puis "archi", "eau", "marqueurs", "contexte"
#   G["sauver_blend"]("LV5_Fontaine")
# En arrière-plan (jamais le Blender du user) :
#   blender -b --factory-startup -P fontaine.py -- tout                 (construit + JSON + FBX + .blend)
#   blender -b --factory-startup -P fontaine.py -- rendre face nuit     (rendus dans rendus/)
import json, math, os, sys

try:
    import bpy, bmesh
except ImportError:          # contrôles sans Blender
    bpy = bmesh = None

SCENE = "LV5_Fontaine"
PRE = "LV5_"                 # préfixe Blender : LV5_ + « Fontaine_... » = LV5_Fontaine_...
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_fontaine"
TEX = os.path.join(ICI, "textures")
FBX_NOM = "LV5_Fontaine.fbx"
TAU = 2 * math.pi

# ---------------------------------------------------------------------------------------------------------
# LE PAN (plan v4 tant que docs/lobby_v5/lobby3d/PLAN.md ne dit pas autre chose) : cap, apothème, voisins
# ---------------------------------------------------------------------------------------------------------
CAP, D_PAN = 230.0, 48.0
CAP_G, D_G = 208.0, 48.0     # pan voisin à gauche (vu de la place)
CAP_D, D_D = 256.0, 48.0     # pan voisin à droite
W0 = 0.0                     # recul de la face du mur (si l'agent LOBBY 3D habille le mur, décaler ici)


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def intersection(c1, d1, c2, d2):
    s1, k1 = compas(c1)
    s2, k2 = compas(c2)
    det = s1 * k2 - k1 * s2
    return ((d1 * k2 - k1 * d2) / det, (s1 * d2 - s2 * d1) / det)


N = compas(CAP)                              # normale sortante (vers le mur)
U = (N[1], -N[0])                            # droite (vu de la place)
F = (D_PAN * N[0], D_PAN * N[1])             # pied de l'apothème
_cg = intersection(CAP_G, D_G, CAP, D_PAN)
_cd = intersection(CAP, D_PAN, CAP_D, D_D)
U_G = (_cg[0] - F[0]) * U[0] + (_cg[1] - F[1]) * U[1]
U_D = (_cd[0] - F[0]) * U[0] + (_cd[1] - F[1]) * U[1]
U_MIL = (U_G + U_D) / 2                      # milieu du pan


def P(u, w, z=0.0):
    """repère du pan -> monde Blender"""
    uu, ww = U_MIL + u, W0 + w
    return (F[0] + uu * U[0] - ww * N[0], F[1] + uu * U[1] - ww * N[1], z)


def R(x, y, z):
    """Blender -> Roblox"""
    return [round(x, 3), round(z, 3), round(-y, 3)]


def RP(u, w, z):
    return R(*P(u, w, z))


def dir_roblox(du, dw, dz=0.0):
    """direction (repère du pan) -> Roblox"""
    x = du * U[0] - dw * N[0]
    y = du * U[1] - dw * N[1]
    return [round(x, 4), round(dz, 4), round(-y, 4)]


ROT_Y = round(math.degrees(math.atan2(U[1], U[0])) % 360, 3)    # CFrame.Angles(0, rad(ROT_Y), 0) : X = le long du mur

# ---------------------------------------------------------------------------------------------------------
# COTES (studs, repère du pan)
# ---------------------------------------------------------------------------------------------------------
UE = 8.9          # demi-largeur hors tout
UI = 7.5          # demi-largeur intérieure du bassin (les bancs de chêne font 1,4 de large)
W_AV_INT = 8.5    # face intérieure du muret avant (fil d'eau)
W_AV = 9.2        # face avant du muret (où glisse le débordement)
W_RIG = 10.2      # fond de la rigole côté place
W_TOT = 10.7      # bordure avant
Z_SOCLE = 0.22    # haut du socle graphite en retrait (le bassin « flotte » au-dessus d'un filet de lumière)
RETRAIT = 0.25
Z_FOND = 0.25     # fond du bassin
Z_EAU = 1.15      # surface de l'eau (au ras du fil de laiton : elle déborde)
Z_MURET = 1.32    # haut des murets ivoire (arrière)
Z_BANC = 1.42     # dessus des lattes de chêne des bancs (côtés)
Z_BORD = 0.46     # haut de la bordure de la rigole
Z_RIG_FOND = 0.26
Z_RIG_EAU = 0.36  # eau de la rigole
W_ARR = 0.8       # muret arrière (de part et d'autre de la stèle)
# stèle
US = 3.85         # demi-largeur de la dalle graphite
UL = 5.0          # bord extérieur des lames d'ivoire
W_DALLE = 0.9
W_LAME_BAS, W_LAME_HAUT = 2.2, 1.3   # profondeur des lames en bas / en haut (galbe en voile)
Z_LAME = 17.0     # haut des lames d'ivoire
Z_DALLE = 16.4
Z_BEC0, Z_BEC1 = 14.6, 15.05
Z_FENTE = 14.57   # dessous de la fente lumineuse = départ de la lame d'eau
W_EAU_LAME = 1.15 # plan de la lame d'eau
U_LAME = 3.6      # demi-largeur de la lame d'eau
# médaillon en barillet + jets
W_MED = 4.95
R_MED = 1.6
R_MED_INT = 1.38
R_BUSE = 0.86     # rayon où sont les 6 chambres
R_CHUTE = 3.3     # rayon où retombent les jets (cercle de laiton au fond)
H_JET = 5.0       # flèche des jets au-dessus de l'eau
H_SALVE = 6.3     # flèche pendant le bouquet de la salve
TORSION = 35.0    # chaque jet retombe 35° plus loin dans le sens horaire (vu de haut) : la couronne « tourne » comme
                  # un barillet, et de face les 6 arcs ne se cachent plus deux à deux
ANGLE0 = 30.0     # cap (repère du pan, 0 = vers la place, 90 = vers la droite) de la 1re chambre
NB_JETS = 6
Z_MED = 0.70
Z_BUSE = 0.74


def angles_jets():
    return [ANGLE0 + 360.0 / NB_JETS * k for k in range(NB_JETS)]


def pt_med(r, cap, z=0.0):
    a = math.radians(cap)
    return (r * math.sin(a), W_MED + r * math.cos(a), z)


def jet_bezier(k, h=H_JET):
    """les 4 points de contrôle (repère du pan) du jet k : parabole exacte en Bézier cubique (comme le Beam)"""
    cap = angles_jets()[k]
    p0 = pt_med(R_BUSE, cap, Z_EAU)
    p3 = pt_med(R_CHUTE, cap + TORSION, Z_EAU)
    du, dw = p3[0] - p0[0], p3[1] - p0[1]          # trajet horizontal (droit) de la buse au point de chute
    p1 = (p0[0] + du / 3, p0[1] + dw / 3, p0[2] + 4 * h / 3)
    p2 = (p3[0] - du / 3, p3[1] - dw / 3, p3[2] + 4 * h / 3)
    return p0, p1, p2, p3


def bezier(pts, t):
    a, b, c, d = pts
    m = 1 - t
    return tuple(m * m * m * a[i] + 3 * m * m * t * b[i] + 3 * m * t * t * c[i] + t * t * t * d[i] for i in range(3))


# ---------------------------------------------------------------------------------------------------------
# FAMILLES (DA.md) : couleur sRGB (aperçu + Roblox), rendu Blender
# ---------------------------------------------------------------------------------------------------------
FAMILLES = {
    "ivoire": (236, 232, 224),
    "graphite": (40, 44, 54),
    "champagne": (205, 175, 125),
    "pierre": (200, 200, 204),
    "led_chaud": (255, 214, 170),
    "led_glace": (140, 220, 255),
    "bois": (196, 156, 112),
}
OBJETS_FBX = {           # objet du FBX -> famille
    "Fontaine_Ivoire": "ivoire",
    "Fontaine_Graphite": "graphite",
    "Fontaine_Champagne": "champagne",
    "Fontaine_Pierre": "pierre",
    "Fontaine_Led_Chaud": "led_chaud",
    "Fontaine_Led_Glace": "led_glace",
    "Fontaine_Bois": "bois",
}


# =========================================================================================================
# FORMES (listes de pièces, sans Blender) : chaque pièce = (famille, type, paramètres), en repère du pan
# =========================================================================================================
def rect(u0, u1, w0, w1):
    return [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]


def rect_arrondi(u0, u1, w0, w1, r, coins=(True, True, True, True), n=6):
    """rectangle (sens trigo) aux coins arrondis ; coins = (bas-gauche, bas-droite, haut-droite, haut-gauche)"""
    pts = []
    defs = [((u0, w0), (u0 + r, w0 + r), 180), ((u1, w0), (u1 - r, w0 + r), 270),
            ((u1, w1), (u1 - r, w1 - r), 0), ((u0, w1), (u0 + r, w1 - r), 90)]
    for i, (coin, centre, a0) in enumerate(defs):
        if coins[i]:
            for j in range(n + 1):
                a = math.radians(a0 + 90.0 * j / n)
                pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)))
        else:
            pts.append(coin)
    return pts


def cercle(cx, cy, r, n=32, a0=0.0):
    return [(cx + r * math.cos(a0 + TAU * i / n), cy + r * math.sin(a0 + TAU * i / n)) for i in range(n)]


def contour_flute(cx, cy, R_, rn, cn, n=96, k=6, decal=0.0):
    """cercle R_ entaillé de k cannelures (cercles rn centrés à cn) ; sommet i à l'angle TAU i / n (sens trigo)"""
    pts = []
    for i in range(n):
        t = TAU * i / n
        d = (math.cos(t), math.sin(t))
        rr = R_
        for j in range(k):
            a = math.radians(decal) + TAU * j / k
            c = (math.cos(a), math.sin(a))
            dc = (d[0] * c[0] + d[1] * c[1]) * cn
            disc = dc * dc - cn * cn + rn * rn
            if disc >= 0 and dc > 0:
                rr = min(rr, dc - math.sqrt(disc))
        pts.append((cx + rr * d[0], cy + rr * d[1]))
    return pts


PIECES = []      # (famille, dict)


def prisme(fam, poly, e0, e1, plan="uw", trou=None):
    """polygone 2D extrudé : plan « uw » (extrusion en z), « wz » (extrusion en u), « uz » (extrusion en w) ;
    trou = polygone intérieur au même nombre de sommets (anneau)"""
    PIECES.append((fam, {"t": "prisme", "poly": poly, "e0": e0, "e1": e1, "plan": plan, "trou": trou}))


def boite(fam, u0, u1, w0, w1, z0, z1):
    prisme(fam, rect(u0, u1, w0, w1), z0, z1)


def loft(fam, polys, zs):
    PIECES.append((fam, {"t": "loft", "polys": polys, "zs": zs}))


def pieces():
    PIECES.clear()
    # --- socle graphite en retrait + filet de lumière chaude dessous (le bassin flotte) ---
    boite("graphite", -UE + RETRAIT, UE - RETRAIT, 0.0, W_TOT - RETRAIT, 0.0, Z_SOCLE)
    for s in (-1, 1):
        a, b = sorted((s * (UE - RETRAIT), s * (UE - RETRAIT + 0.06)))
        boite("led_chaud", a, b, 0.15, W_TOT - RETRAIT, 0.05, 0.16)
    boite("led_chaud", -UE + RETRAIT, UE - RETRAIT, W_TOT - RETRAIT, W_TOT - RETRAIT + 0.06, 0.05, 0.16)
    # --- côtés : BANCS (corps ivoire + 5 lattes de chêne) ; arrière : murets ivoire de part et d'autre de la stèle ---
    for s in (-1, 1):
        a, b = sorted((s * UI, s * UE))
        boite("ivoire", a, b, 0.0, W_AV, Z_SOCLE, Z_BANC - 0.15)
        larg, jeu = 0.24, 0.045
        for i in range(5):
            u0 = UI + 0.03 + i * (larg + jeu)
            a, b = sorted((s * u0, s * (u0 + larg)))
            prisme("bois", rect_arrondi(a, b, 0.3, W_AV - 0.12, 0.08, n=2), Z_BANC - 0.15, Z_BANC)
        a, b = sorted((s * UL, s * UI))
        boite("ivoire", a, b, 0.0, W_ARR, Z_SOCLE, Z_MURET)
    # bordure de la rigole : un U (bord intérieur droit, coins avant arrondis)
    r = 0.45
    contour = [(-UE, W_AV), (-UI, W_AV), (-UI, W_RIG), (UI, W_RIG), (UI, W_AV), (UE, W_AV)]
    contour += [(UE - r + r * math.cos(math.radians(a)), W_TOT - r + r * math.sin(math.radians(a)))
                for a in range(0, 91, 15)]
    contour += [(-UE + r + r * math.cos(math.radians(a)), W_TOT - r + r * math.sin(math.radians(a)))
                for a in range(90, 181, 15)]
    prisme("ivoire", contour, Z_SOCLE, Z_BORD)
    # liserés champagne (fins, au bord intérieur des murets et de la bordure)
    for s in (-1, 1):
        a, b = sorted((s * UL, s * UI))
        boite("champagne", a, b, W_ARR - 0.07, W_ARR, Z_MURET, Z_MURET + 0.015)
    boite("champagne", -UI, UI, W_RIG, W_RIG + 0.07, Z_BORD, Z_BORD + 0.015)
    # --- fond du bassin et de la rigole (pierre claire) + cercle de laiton sous l'eau, là où retombent les jets ---
    boite("pierre", -UI, UI, 0.0, W_AV_INT, Z_SOCLE, Z_FOND)
    boite("pierre", -UI, UI, W_AV, W_RIG, Z_SOCLE, Z_RIG_FOND)
    prisme("champagne", cercle(0.0, W_MED, R_CHUTE + 0.05, 96), Z_FOND, Z_FOND + 0.012,
           trou=cercle(0.0, W_MED, R_CHUTE - 0.05, 96))
    # --- muret avant en graphite (le débordement glisse dessus) + fil de laiton arrondi ---
    boite("graphite", -UI, UI, W_AV_INT, W_AV, Z_SOCLE, 1.06)
    fil = [(W_AV_INT - 0.02, 1.06), (W_AV - 0.02, 1.06), (W_AV + 0.035, 1.082), (W_AV + 0.05, 1.105),
           (W_AV + 0.03, 1.125), (W_AV - 0.01, 1.13), (W_AV_INT - 0.02, 1.13)]
    prisme("champagne", fil, -UI, UI, plan="wz")
    # LED glacée : au fond de la rigole (éclaire le débordement) et sous l'eau le long du muret avant
    boite("led_glace", -UI + 0.2, UI - 0.2, W_AV + 0.04, W_AV + 0.14, Z_RIG_FOND, Z_RIG_FOND + 0.03)
    boite("led_glace", -UI + 0.3, UI - 0.3, W_AV_INT - 0.05, W_AV_INT, 0.32, 0.4)
    # --- la STÈLE : dalle graphite, deux lames d'ivoire effilées (nez arrondi), bec et fente, couronnement ---
    boite("graphite", -US, US, 0.0, W_DALLE, Z_SOCLE, Z_DALLE)
    boite("champagne", -US, US, 0.0, W_DALLE + 0.06, Z_DALLE, Z_DALLE + 0.07)
    # dalle CANNELÉE derrière la lame d'eau : 15 côtes verticales en demi-ellipse (l'eau qui coule dessus accroche
    # la lumière en rayures verticales)
    nb_cotes = 15
    pas = 2 * U_LAME / nb_cotes
    for i in range(nb_cotes):
        u0 = -U_LAME + i * pas
        prof = [(u0 + pas * (1 - math.cos(math.pi * j / 6)) / 2, W_DALLE + 0.13 * math.sin(math.pi * j / 6))
                for j in range(7)]
        prisme("graphite", prof, Z_EAU - 0.2, Z_FENTE - 0.02)
    for s in (-1, 1):
        a, b = sorted((s * US, s * UL))
        # plan de la lame (nez arrondi côté place) en bas puis en haut : même nombre de sommets -> loft
        # galbe en voile : profondeur w(z) = haut + (bas - haut) * (1 - t^1.7), t = z / Z_LAME (8 niveaux)
        niveaux, zs = [], []
        for i in range(9):
            t = i / 8
            z = t * (Z_LAME - 0.07)
            wf = W_LAME_HAUT + (W_LAME_BAS - W_LAME_HAUT) * (1 - t ** 1.7)
            niveaux.append(rect_arrondi(a, b, 0.0, wf, 0.5, coins=(False, False, True, True), n=6))
            zs.append(z)
        niveaux.append(rect_arrondi(a + 0.06, b - 0.06, 0.0, W_LAME_HAUT - 0.06, 0.44,
                                    coins=(False, False, True, True), n=6))
        zs.append(Z_LAME)                                                     # petit chanfrein en haut
        loft("ivoire", niveaux, zs)
        # HALO : filet de lumière chaude sur le mur, autour de la stèle (elle se détache du mur)
        a3, b3 = sorted((s * (UL + 0.14), s * (UL + 0.22)))
        boite("led_chaud", a3, b3, 0.0, 0.035, Z_MURET + 0.1, Z_LAME + 0.25)
        # LED chaude verticale sur la face intérieure de la lame : elle frôle la lame d'eau
        a2, b2 = sorted((s * (US - 0.04), s * US))
        boite("led_chaud", a2, b2, W_EAU_LAME + 0.1, W_EAU_LAME + 0.22, Z_EAU + 0.35, Z_FENTE - 0.25)
    bec = [(W_DALLE - 0.02, Z_BEC0), (1.45, Z_BEC0), (1.56, Z_BEC0 + 0.04), (1.61, Z_BEC0 + 0.13),
           (1.6, Z_BEC0 + 0.27), (1.53, Z_BEC1 - 0.05), (1.42, Z_BEC1), (W_DALLE - 0.02, Z_BEC1)]
    prisme("champagne", bec, -US, US, plan="wz")
    boite("led_chaud", -U_LAME, U_LAME, 1.0, 1.32, Z_FENTE, Z_BEC0 + 0.01)
    boite("led_chaud", -UL - 0.22, UL + 0.22, 0.0, 0.035, Z_LAME + 0.25, Z_LAME + 0.33)       # haut du halo
    # rosette du barillet (poinçon discret) gravée en laiton au-dessus du bec
    zr = (Z_BEC1 + Z_DALLE) / 2
    prisme("champagne", cercle(0.0, zr, 0.42, 40), W_DALLE - 0.01, W_DALLE + 0.03, plan="uz",
           trou=cercle(0.0, zr, 0.34, 40))
    for k in range(6):
        a = math.radians(90 + 60 * k)
        prisme("champagne", cercle(0.21 * math.cos(a), zr + 0.21 * math.sin(a), 0.065, 12),
               W_DALLE - 0.01, W_DALLE + 0.03, plan="uz")
    # --- le MÉDAILLON EN BARILLET sous l'eau ---
    # cannelures ENTRE les chambres (comme un vrai barillet) : cap des chambres + 30 ; contour_flute compte en
    # angle trigo depuis +u (trigo = 90 - cap)
    prisme("champagne", contour_flute(0.0, W_MED, R_MED, 0.2, R_MED + 0.08, n=96, decal=90.0 - (ANGLE0 + 30.0)),
           Z_FOND, Z_MED, trou=cercle(0.0, W_MED, R_MED_INT, 96))
    prisme("graphite", cercle(0.0, W_MED, R_MED_INT + 0.01, 48), Z_FOND, Z_MED - 0.08)
    for cap in angles_jets():
        cu, cw, _ = pt_med(R_BUSE, cap)
        prisme("champagne", cercle(cu, cw, 0.27, 20), Z_MED - 0.08, Z_BUSE, trou=cercle(cu, cw, 0.2, 20))
    prisme("champagne", cercle(0.0, W_MED, 0.26, 24), Z_MED - 0.08, Z_BUSE)
    prisme("champagne", cercle(0.0, W_MED, 0.15, 16), Z_BUSE, Z_BUSE + 0.06)
    return PIECES


# =========================================================================================================
# COLLISIONS (repère ROBLOX) : rien de haut où monter
# =========================================================================================================
def boite_col(u0, u1, w0, w1, z0, z1, role):
    c = RP((u0 + u1) / 2, (w0 + w1) / 2, (z0 + z1) / 2)
    return {"t": "box", "c": c, "s": [round(u1 - u0, 3), round(z1 - z0, 3), round(w1 - w0, 3)], "r": [0, ROT_Y, 0],
            "role": role}


def collisions():
    cols = [
        # la stèle (PLAN v2 §4, lobby fermé) : colonne pleine jusqu'à 16,4 (>= 16 : hors d'atteinte ; jamais plus haut
        # que le visuel : dalle 16,4, lames 17) ; sa face à w = 1,25 = juste devant la lame d'eau (on ne passe pas
        # derrière l'eau) ; le pied galbé des lames (w 1,25 -> 2,0) a sa propre boîte, dessus à 7,0 (sous le visuel)
        boite_col(-UL, UL, 0.0, 1.25, 0.0, Z_DALLE, "stele (colonne, dessus 16,4 hors d'atteinte)"),
        boite_col(-UL, -US, 1.25, 2.0, 0.0, 7.0, "pied de la lame gauche"),
        boite_col(US, UL, 1.25, 2.0, 0.0, 7.0, "pied de la lame droite"),
        # fond du bassin et de la rigole (on peut entrer dans l'eau : elle arrive aux mollets)
        boite_col(-UI, UI, 0.0, W_AV_INT, 0.0, Z_FOND, "fond du bassin"),
        boite_col(-UI, UI, W_AV, W_RIG, 0.0, Z_RIG_FOND, "fond de la rigole"),
        # murets bas
        boite_col(-UI, UI, W_AV_INT, W_AV, 0.0, 1.13, "muret avant (fil d'eau)"),
        boite_col(-UE, UE, W_RIG, W_TOT, 0.0, Z_BORD, "bordure avant"),
        # médaillon (petite marche sous l'eau)
        boite_col(-1.15, 1.15, W_MED - 1.15, W_MED + 1.15, 0.0, Z_BUSE, "medaillon"),
    ]
    for s, nom in ((-1, "gauche"), (1, "droit")):
        a, b = sorted((s * UI, s * UE))
        cols.append(boite_col(a, b, 0.0, W_AV, 0.0, Z_BANC, "banc " + nom))
        cols.append(boite_col(a, b, W_AV, W_RIG, 0.0, Z_BORD, "bordure " + nom))
        a, b = sorted((s * UL, s * UI))
        cols.append(boite_col(a, b, 0.0, W_ARR, 0.0, Z_MURET, "muret arriere " + nom))
    return cols


# =========================================================================================================
# MARQUEURS (repère ROBLOX) et LUMIÈRES : tout ce que le module LobbyFontaine.lua lit
# =========================================================================================================
REGARD = dir_roblox(0.0, 1.0)          # vers la place


def vstr(v):
    return "%g,%g,%g" % tuple(v)


def marqueur(nom, u, w, z, taille=(1.0, 1.0, 1.0), attrs=None):
    a = {"Regard": vstr(REGARD), "Taille": vstr([round(t, 3) for t in taille])}
    a.update(attrs or {})
    return {"nom": nom, "pos": RP(u, w, z), "regard": REGARD, "taille": [round(t, 3) for t in taille],
            "attributs": a}


LUMIERES = [
    # nom du marqueur, (u, w, z), type, couleur, portée, luminosité, angle, face
    ("Marqueur_Fontaine_Lumiere_Source", (0.0, 1.3, Z_FENTE - 0.25), "SpotLight", (255, 214, 170), 16, 2.4, 75,
     "Bottom"),
    ("Marqueur_Fontaine_Lumiere_Bassin_G", (-5.2, W_MED, 0.75), "PointLight", (110, 205, 255), 11, 1.6, None, None),
    ("Marqueur_Fontaine_Lumiere_Bassin_D", (5.2, W_MED, 0.75), "PointLight", (110, 205, 255), 11, 1.6, None, None),
    ("Marqueur_Fontaine_Lumiere_Couronne", (0.0, W_MED, 1.7), "PointLight", (170, 230, 255), 9, 1.1, None, None),
]


def marqueurs():
    w_eau0, w_eau1 = W_ARR, W_AV_INT
    m = [
        marqueur("Marqueur_Fontaine_Eau", 0.0, (w_eau0 + w_eau1) / 2, Z_EAU, (2 * UI, 0.05, w_eau1 - w_eau0),
                 {"Fond": Z_FOND - Z_EAU + 0.012, "Role": "surface du bassin (le fond = Fond studs plus bas)"}),
        marqueur("Marqueur_Fontaine_Rigole", 0.0, (W_AV + W_RIG) / 2, Z_RIG_EAU, (2 * UI, 0.05, W_RIG - W_AV),
                 {"Role": "surface de la rigole"}),
        marqueur("Marqueur_Fontaine_Lame", 0.0, W_EAU_LAME, (Z_FENTE + Z_EAU) / 2,
                 (2 * U_LAME, Z_FENTE - Z_EAU, 0.05), {"Role": "lame d'eau du mur (face avant vers la place)"}),
        marqueur("Marqueur_Fontaine_Debord", 0.0, W_AV + 0.06, (Z_RIG_EAU + Z_EAU) / 2,
                 (2 * UI, Z_EAU - Z_RIG_EAU, 0.05), {"Role": "nappe du débordement (face avant vers la place)"}),
        marqueur("Marqueur_Fontaine_Couronne", 0.0, W_MED, Z_EAU, (2 * R_CHUTE, 0.1, 2 * R_CHUTE),
                 {"RayonBuse": R_BUSE, "RayonChute": R_CHUTE, "Hauteur": H_JET, "HauteurSalve": H_SALVE,
                  "Torsion": TORSION,
                  "Nombre": NB_JETS, "AngleDepart": ANGLE0, "ChambreZ": round(Z_BUSE - 0.05 - Z_EAU, 3),
                  "ChambreRayon": 0.19,
                  "Role": "centre du barillet au niveau de l'eau ; angle 0 = vers la place, 90 = vers la droite"}),
        marqueur("Marqueur_Fontaine_Son", 0.0, 2.6, 2.4, (1, 1, 1), {"Role": "son d'eau en boucle (AudioEmitter)"}),
    ]
    for nom, (u, w, z), typ, coul, portee, lum, angle, face in LUMIERES:
        a = {"Type": typ, "Couleur": vstr(coul), "Portee": portee, "Luminosite": lum,
             "Role": "lumière de la fontaine (ondule, coupée en match)"}
        if angle:
            a["Angle"] = angle
        if face:
            a["Face"] = face
        m.append(marqueur(nom, u, w, z, (0.4, 0.4, 0.4), a))
    return m


def lumieres():
    out = []
    for nom, _, typ, coul, portee, lum, angle, face in LUMIERES:
        e = {"type": typ, "marqueur": nom, "couleur": list(coul), "portee": portee, "luminosite": lum}
        if angle:
            e["angle"] = angle
        if face:
            e["face"] = face
        out.append(e)
    return out


def donnees(triangles=None):
    pieces()
    return {
        "piece": "Fontaine", "fbx": FBX_NOM,
        "repere": ("Roblox, origine = centre de la place (dessus du sol à Y = 0) ; Blender (x, y, z) -> Roblox "
                   "(x, z, -y). Les sommets du FBX sont déjà à leur place dans ce repère. Le FBX contient aussi les 4 "
                   "cubes d'orientation Marqueur_Origine (0,0,0), Marqueur_X (100,0,0), Marqueur_Y (0,100,0), "
                   "Marqueur_Z (0,0,50) (coordonnées Blender), comme la v4."),
        "pan": {"cap": CAP, "apotheme": D_PAN, "u_mil": round(U_MIL, 3), "recul_mur": W0,
                "emprise": {"largeur_le_long_du_mur": 2 * UE, "vers_la_place": W_TOT, "hauteur": Z_LAME}},
        "emprise_plan_v2": {"u": [-8.3, 10.0], "w": [-4.0, 11.0], "z": [-1.0, 19.0],
                            "occupe": {"u": [round(U_MIL - UE, 3), round(U_MIL + UE, 3)], "w": [0.0, W_TOT],
                                       "z": [0.0, round(Z_LAME + 0.33, 3)]},
                            "niche": None, "trou_sol": None},
        "objets": {nom: {"famille": fam, "attributs": {"Piece": "Fontaine"}} for nom, fam in OBJETS_FBX.items()},
        "rendu_roblox": {
            "Fontaine_Ivoire": "SmoothPlastic (236,232,224)",
            "Fontaine_Graphite": "SmoothPlastic (40,44,54), Reflectance 0,08 (la dalle derrière l'eau doit briller)",
            "Fontaine_Champagne": "Metal (205,175,125) (+ SurfaceAppearance LV5_champagne_* de LOBBY 3D si dispo)",
            "Fontaine_Pierre": "SurfaceAppearance LV5_terrazzo_* de LOBBY 3D (sinon SmoothPlastic (200,200,204))",
            "Fontaine_Led_Chaud": "Neon (255,214,170)",
            "Fontaine_Led_Glace": "Neon (140,220,255) (sous l'eau : rigole et pied du muret avant)",
            "Fontaine_Bois": "SurfaceAppearance LV5_bois_couleur de LOBBY 3D, tuile 4 (sinon WoodPlanks (196,156,112))"},
        "collisions": collisions(),
        "convention_collisions": ("box : CFrame.new(c) * CFrame.Angles(0, math.rad(r[2]), 0), Size = s ; X = le long "
                                  "du mur, Y = haut, Z = vers la place. Toutes ancrées, invisibles."),
        "marqueurs": marqueurs(),
        "convention_marqueurs": ("Part invisible en pos, tournée vers « regard » (CFrame.lookAt(pos, pos + regard)), "
                                 "Size = taille (X = le long du mur, Y = haut, Z = épaisseur vers la place). Les "
                                 "attributs Regard / Taille (texte « x,y,z ») redisent la même chose : le module "
                                 "s'en sert, il ne dépend donc que de pos."),
        "lumieres": lumieres(),
        "textures": {},
        "textures_code": {
            "note": ("images d'eau faites maison, lues par LobbyFontaine.lua (table IMAGES en haut du module) : le "
                     "pilote les envoie (type Image) et colle les IDs ; pas de SurfaceAppearance"),
            "ondes": "textures/eau_ondes.png", "caustiques": "textures/eau_caustiques.png",
            "lame": "textures/eau_lame.png", "jet": "textures/eau_jet.png", "goutte": "textures/goutte.png",
            "ecume": "textures/ecume.png", "brume": "textures/brume.png"},
        "son_code": {"eau": "son/fontaine_eau.wav (fait maison, boucle 16 s ; table SONS du module)"},
        "triangles": triangles or {},
        "jets": {"angles": angles_jets(), "bezier_pan": [[list(map(lambda v: round(v, 3), p)) for p in jet_bezier(k)]
                                                        for k in range(NB_JETS)]},
    }


# =========================================================================================================
# BLENDER
# =========================================================================================================
def nom(n):
    return PRE + n          # « Fontaine_X » -> « LV5_Fontaine_X »


def vers_monde(u, w, z):
    return P(u, w, z)


def bm_prisme(bm, d):
    poly, e0, e1, plan, trou = d["poly"], d["e0"], d["e1"], d["plan"], d["trou"]

    def v3(a, b, e):
        if plan == "uw":
            return vers_monde(a, b, e)
        if plan == "wz":
            return vers_monde(e, a, b)
        return vers_monde(a, e, b)          # « uz »

    def anneau(pl, e):
        return [bm.verts.new(v3(a, b, e)) for (a, b) in pl]

    bas, haut = anneau(poly, e0), anneau(poly, e1)
    n = len(poly)
    faces = []
    if trou:
        bi, hi = anneau(trou, e0), anneau(trou, e1)
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new([bas[i], bas[j], haut[j], haut[i]]))
            faces.append(bm.faces.new([bi[j], bi[i], hi[i], hi[j]]))
            faces.append(bm.faces.new([haut[i], haut[j], hi[j], hi[i]]))
            faces.append(bm.faces.new([bas[j], bas[i], bi[i], bi[j]]))
    else:
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new([bas[i], bas[j], haut[j], haut[i]]))
        faces.append(bm.faces.new(haut))
        faces.append(bm.faces.new(bas[::-1]))
    return faces


def bm_loft(bm, d):
    polys, zs = d["polys"], d["zs"]
    anneaux = [[bm.verts.new(vers_monde(a, b, z)) for (a, b) in pl] for pl, z in zip(polys, zs)]
    n = len(polys[0])
    faces = []
    for A, B in zip(anneaux, anneaux[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new([A[i], A[j], B[j], B[i]]))
    faces.append(bm.faces.new(anneaux[-1]))
    faces.append(bm.faces.new(anneaux[0][::-1]))
    return faces


def ma_scene(nom_scene):
    return bpy.data.scenes[nom_scene]


def collection(nom_scene, suffixe=None):
    sc = ma_scene(nom_scene)
    racine = bpy.data.collections.get(nom_scene)
    if racine is None:
        racine = bpy.data.collections.new(nom_scene)
        sc.collection.children.link(racine)
    if not suffixe:
        return racine
    n = nom_scene + "_" + suffixe
    c = bpy.data.collections.get(n)
    if c is None:
        c = bpy.data.collections.new(n)
        racine.children.link(c)
    return c


def vider_collection(c):
    """supprime les objets (et leurs maillages) de MA collection seulement (tous à mon préfixe)"""
    for o in list(c.objects):
        assert o.name.startswith(PRE + "Fontaine"), o.name
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0 and getattr(d, "name", "").startswith(PRE + "Fontaine"):
            if isinstance(d, bpy.types.Mesh):
                bpy.data.meshes.remove(d)
            elif isinstance(d, bpy.types.Curve):
                bpy.data.curves.remove(d)
            elif isinstance(d, bpy.types.Light):
                bpy.data.lights.remove(d)
            elif isinstance(d, bpy.types.Camera):
                bpy.data.cameras.remove(d)


def lin(c):
    def f(x):
        x /= 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def image(fichier):
    n = nom("Fontaine_img_" + os.path.splitext(fichier)[0])
    im = bpy.data.images.get(n)
    if im is None:
        im = bpy.data.images.load(os.path.join(TEX, fichier))
        im.name = n
    return im


def noeud(nt, typ, x=0, y=0):
    n = nt.nodes.new(typ)
    n.location = (x, y)
    return n


def principled(nt):
    return next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def mat_base(n):
    m = bpy.data.materials.get(n)
    if m is None:
        m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    for x in list(nt.nodes):
        nt.nodes.remove(x)
    out = noeud(nt, "ShaderNodeOutputMaterial", 600, 0)
    return m, nt, out


def mat_famille(fam):
    m, nt, out = mat_base(nom("Fontaine_M_" + fam))
    c = FAMILLES[fam]
    if fam.startswith("led"):
        em = noeud(nt, "ShaderNodeEmission", 300, 0)
        em.inputs["Color"].default_value = lin(c)
        em.inputs["Strength"].default_value = 7.0
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return m
    b = noeud(nt, "ShaderNodeBsdfPrincipled", 300, 0)
    b.inputs["Base Color"].default_value = lin(c)
    rough = {"ivoire": 0.42, "graphite": 0.16, "champagne": 0.28, "pierre": 0.33, "bois": 0.5}[fam]
    b.inputs["Roughness"].default_value = rough
    if fam == "bois":
        # fil du chêne clair (le jeu aura la SurfaceAppearance « lattes » de l'agent LOBBY 3D)
        tc = noeud(nt, "ShaderNodeTexCoord", -700, 100)
        wv = noeud(nt, "ShaderNodeTexWave", -450, 100)
        wv.inputs["Scale"].default_value = 1.6
        wv.inputs["Distortion"].default_value = 6.0
        wv.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        mix = noeud(nt, "ShaderNodeMix", -150, 100)
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = lin(c)
        mix.inputs[7].default_value = lin((168, 126, 86))
        mf = noeud(nt, "ShaderNodeMath", -300, 250)
        mf.operation = "MULTIPLY"
        mf.inputs[1].default_value = 0.45
        nt.links.new(wv.outputs["Fac"], mf.inputs[0])
        nt.links.new(mf.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if fam == "champagne":
        b.inputs["Metallic"].default_value = 1.0
        try:
            b.inputs["Anisotropic"].default_value = 0.5
        except KeyError:
            pass
    if fam in ("pierre", "ivoire"):
        # grain très fin (terrazzo / pierre adoucie), discret comme une SurfaceAppearance du jeu
        vo = noeud(nt, "ShaderNodeTexVoronoi", -300, 100)
        vo.inputs["Scale"].default_value = 9.0 if fam == "pierre" else 3.0
        tc = noeud(nt, "ShaderNodeTexCoord", -500, 100)
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        mix = noeud(nt, "ShaderNodeMix", 0, 100)
        mix.data_type = "RGBA"
        mix.inputs[0].default_value = 0.06 if fam == "pierre" else 0.03
        mix.inputs[6].default_value = lin(c)
        mix.inputs[7].default_value = lin((150, 150, 156)) if fam == "pierre" else lin((220, 214, 204))
        nt.links.new(vo.outputs["Distance"], mix.inputs[0])
        mul = noeud(nt, "ShaderNodeMath", -150, 200)
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 0.12 if fam == "pierre" else 0.05
        nt.links.new(vo.outputs["Distance"], mul.inputs[0])
        nt.links.new(mul.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def mat_eau_surface():
    """surface du bassin comme dans Roblox : plastique lisse transparent teinté + 2 couches d'ondes + reflet"""
    m, nt, out = mat_base(nom("Fontaine_M_eau_surface"))
    b = noeud(nt, "ShaderNodeBsdfPrincipled", 300, 0)
    uv = noeud(nt, "ShaderNodeTexCoord", -900, 0)
    calques = []
    for i, (ech, dec) in enumerate(((1 / 7.0, (0.0, 0.0)), (1 / 11.0, (0.37, 0.61)))):
        mp = noeud(nt, "ShaderNodeMapping", -700, 200 - 250 * i)
        mp.inputs["Scale"].default_value = (ech, ech, 1)
        mp.inputs["Location"].default_value = (dec[0], dec[1], 0)
        nt.links.new(uv.outputs["Object"], mp.inputs["Vector"])
        tx = noeud(nt, "ShaderNodeTexImage", -500, 200 - 250 * i)
        tx.image = image("eau_ondes.png")
        nt.links.new(mp.outputs[0], tx.inputs["Vector"])
        calques.append(tx)
    a1 = noeud(nt, "ShaderNodeMath", -250, 100)
    a1.operation = "MULTIPLY"
    a1.inputs[1].default_value = 0.65
    nt.links.new(calques[0].outputs["Alpha"], a1.inputs[0])
    a2 = noeud(nt, "ShaderNodeMath", -250, -100)
    a2.operation = "MULTIPLY"
    a2.inputs[1].default_value = 0.45
    nt.links.new(calques[1].outputs["Alpha"], a2.inputs[0])
    s = noeud(nt, "ShaderNodeMath", -80, 0)
    s.operation = "ADD"
    s.use_clamp = True
    nt.links.new(a1.outputs[0], s.inputs[0])
    nt.links.new(a2.outputs[0], s.inputs[1])
    col = noeud(nt, "ShaderNodeMix", 100, 200)
    col.data_type = "RGBA"
    col.inputs[6].default_value = lin((64, 170, 225))
    col.inputs[7].default_value = (1, 1, 1, 1)
    nt.links.new(s.outputs[0], col.inputs[0])
    nt.links.new(col.outputs[2], b.inputs["Base Color"])
    al = noeud(nt, "ShaderNodeMapRange", 100, -150)
    al.inputs["From Min"].default_value = 0.0
    al.inputs["From Max"].default_value = 1.0
    al.inputs["To Min"].default_value = 0.5
    al.inputs["To Max"].default_value = 0.95
    nt.links.new(s.outputs[0], al.inputs[0])
    nt.links.new(al.outputs[0], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.04
    try:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        nt.links.new(s.outputs[0], b.inputs["Emission Strength"])
    except KeyError:
        pass
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def mat_image_emissive(n, fichier, couleur, force, alpha_max, echelle=(1.0, 1.0), tex_coord="UV"):
    """plan transparent qui ne montre que l'image (caustiques, lame d'eau, nappe) comme une Texture Roblox"""
    m, nt, out = mat_base(nom(n))
    tc = noeud(nt, "ShaderNodeTexCoord", -900, 0)
    mp = noeud(nt, "ShaderNodeMapping", -700, 0)
    mp.inputs["Scale"].default_value = (echelle[0], echelle[1], 1)
    nt.links.new(tc.outputs[tex_coord], mp.inputs["Vector"])
    tx = noeud(nt, "ShaderNodeTexImage", -500, 0)
    tx.image = image(fichier)
    nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    b = noeud(nt, "ShaderNodeBsdfPrincipled", 0, 0)
    b.inputs["Base Color"].default_value = lin(couleur)
    b.inputs["Roughness"].default_value = 0.1
    try:
        b.inputs["Emission Color"].default_value = lin(couleur)
        b.inputs["Emission Strength"].default_value = force
    except KeyError:
        pass
    mu = noeud(nt, "ShaderNodeMath", -200, -200)
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = alpha_max
    nt.links.new(tx.outputs["Alpha"], mu.inputs[0])
    nt.links.new(mu.outputs[0], b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def mat_emission(n, couleur, force, alpha=1.0):
    m, nt, out = mat_base(nom(n))
    em = noeud(nt, "ShaderNodeEmission", 0, 0)
    em.inputs["Color"].default_value = lin(couleur)
    em.inputs["Strength"].default_value = force
    if alpha < 1.0:
        tr = noeud(nt, "ShaderNodeBsdfTransparent", 0, -150)
        mx = noeud(nt, "ShaderNodeMixShader", 300, 0)
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def mat_jet():
    """jet laminaire comme un Beam Roblox (LightEmission) : tube translucide lumineux, coeur plus clair"""
    m, nt, out = mat_base(nom("Fontaine_M_jet"))
    lw = noeud(nt, "ShaderNodeLayerWeight", -400, 0)
    lw.inputs["Blend"].default_value = 0.35
    em = noeud(nt, "ShaderNodeEmission", 0, 100)
    em.inputs["Color"].default_value = lin((200, 238, 255))
    em.inputs["Strength"].default_value = 1.3
    tr = noeud(nt, "ShaderNodeBsdfTransparent", 0, -100)
    inv = noeud(nt, "ShaderNodeMapRange", -200, 0)          # coeur plus dense (0,8), bords qui s'effacent
    inv.inputs["From Min"].default_value = 0.0
    inv.inputs["From Max"].default_value = 1.0
    inv.inputs["To Min"].default_value = 0.55
    inv.inputs["To Max"].default_value = 0.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[0])
    mx = noeud(nt, "ShaderNodeMixShader", 300, 0)
    nt.links.new(inv.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def objet_bm(nom_obj, bm, mat, col):
    me = bpy.data.meshes.get(nom_obj)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(nom_obj)
    bm.to_mesh(me)
    bm.free()
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(nom_obj, me)
    col.objects.link(ob)
    return ob


def plan_uv(bm, coins_monde, tuiles):
    """quadrilatère (4 coins monde, sens : bas-gauche, bas-droite, haut-droite, haut-gauche) avec UV en tuiles"""
    vs = [bm.verts.new(c) for c in coins_monde]
    f = bm.faces.new(vs)
    lay = bm.loops.layers.uv.verify()
    uvs = [(0, 0), (tuiles[0], 0), (tuiles[0], tuiles[1]), (0, tuiles[1])]
    for lp, uv in zip(f.loops, uvs):
        lp[lay].uv = uv
    return f


TRIANGLES = {}


def etape_scene(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    collection(nom_scene)
    for f in ("Archi", "Eau", "Marqueurs", "Contexte"):
        collection(nom_scene, f)
    w = bpy.data.worlds.get(nom("Fontaine_Monde"))
    if w is None:
        w = bpy.data.worlds.new(nom("Fontaine_Monde"))
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = lin((96, 88, 80))
    bg.inputs["Strength"].default_value = 0.35
    sc.world = w
    sc.unit_settings.system = "NONE"
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1600, 900, 100
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoising_use_gpu = False      # débruitage sur le CPU (la carte est partagée avec les autres agents)
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 3.0
    for fam in FAMILLES:
        mat_famille(fam)
    print("scène", nom_scene, "prête")


def etape_archi(nom_scene):
    col = collection(nom_scene, "Archi")
    vider_collection(col)
    par_fam = {}
    for fam, d in pieces():
        bm = par_fam.setdefault(fam, bmesh.new())
        if d["t"] == "prisme":
            bm_prisme(bm, d)
        else:
            bm_loft(bm, d)
    TRIANGLES.clear()
    for objn, fam in OBJETS_FBX.items():
        bm = par_fam.get(fam)
        if bm is None:
            continue
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
        TRIANGLES[objn] = len(bm.faces)
        objet_bm(nom(objn), bm, bpy.data.materials[nom("Fontaine_M_" + fam)], col)
    print("archi :", TRIANGLES, "total", sum(TRIANGLES.values()))


def etape_eau(nom_scene, h_jets=H_JET):
    """l'eau POUR LES RENDUS, telle que LobbyFontaine.lua la crée dans Roblox (mêmes cotes, mêmes textures)"""
    col = collection(nom_scene, "Eau")
    vider_collection(col)
    # surface du bassin et de la rigole (ondes en 2 couches), caustiques au fond
    surf = mat_eau_surface()
    bm = bmesh.new()
    for (w0, w1, z) in ((W_ARR, W_AV_INT, Z_EAU), (W_AV, W_RIG, Z_RIG_EAU)):
        plan_uv(bm, [P(-UI, w0, z), P(UI, w0, z), P(UI, w1, z), P(-UI, w1, z)], (2 * UI, w1 - w0))
    ob = objet_bm(nom("Fontaine_R_Eau"), bm, surf, col)
    caus = mat_image_emissive("Fontaine_M_caustiques", "eau_caustiques.png", (205, 240, 255), 1.6, 0.6,
                              echelle=(1 / 5.5, 1 / 5.5), tex_coord="Object")
    bm = bmesh.new()
    plan_uv(bm, [P(-UI, W_ARR, Z_FOND + 0.02), P(UI, W_ARR, Z_FOND + 0.02), P(UI, W_AV_INT, Z_FOND + 0.02),
                 P(-UI, W_AV_INT, Z_FOND + 0.02)], (1, 1))
    objet_bm(nom("Fontaine_R_Caustiques"), bm, caus, col)
    # lame d'eau du mur et nappe du débordement (filets verticaux) : UV en studs / tuile comme la Texture du jeu
    lame = mat_image_emissive("Fontaine_M_lame", "eau_lame.png", (235, 248, 255), 0.35, 0.9)
    bm = bmesh.new()
    zl0, zl1 = Z_EAU, Z_FENTE
    plan_uv(bm, [P(-U_LAME, W_EAU_LAME, zl0), P(U_LAME, W_EAU_LAME, zl0), P(U_LAME, W_EAU_LAME, zl1),
                 P(-U_LAME, W_EAU_LAME, zl1)], (2 * U_LAME / 3.0, (zl1 - zl0) / 6.0))
    objet_bm(nom("Fontaine_R_Lame"), bm, lame, col)
    bm = bmesh.new()
    wd = W_AV + 0.06
    plan_uv(bm, [P(-UI, wd, Z_RIG_EAU), P(UI, wd, Z_RIG_EAU), P(UI, wd, Z_EAU), P(-UI, wd, Z_EAU)],
            (2 * UI / 2.5, (Z_EAU - Z_RIG_EAU) / 1.6))
    objet_bm(nom("Fontaine_R_Debord"), bm, lame, col)
    # 6 jets laminaires (tubes le long de la même Bézier que le Beam)
    mj = mat_jet()
    bm = bmesh.new()
    for k in range(NB_JETS):
        pts = jet_bezier(k, h_jets)
        chemin = [vers_monde(*bezier(pts, i / 28)) for i in range(29)]
        tube(bm, chemin, 0.12, 0.085, 10)
    objet_bm(nom("Fontaine_R_Jets"), bm, mj, col)
    # chambres lumineuses (Neon créé par le module) + gouttes des gerbes (particules du module)
    mc = mat_emission("Fontaine_M_chambre", (120, 225, 255), 9.0)
    bm = bmesh.new()
    for cap in angles_jets():
        cu, cw, _ = pt_med(R_BUSE, cap)
        bm_prisme(bm, {"poly": cercle(cu, cw, 0.19, 16), "e0": Z_BUSE - 0.07, "e1": Z_BUSE - 0.03, "plan": "uw",
                       "trou": None})
    objet_bm(nom("Fontaine_R_Chambres"), bm, mc, col)
    mg = mat_emission("Fontaine_M_gouttes", (235, 250, 255), 2.5, alpha=0.85)
    bm = bmesh.new()
    import random
    rnd = random.Random(7)
    for k in range(NB_JETS):
        cu, cw, _ = pt_med(R_CHUTE, angles_jets()[k] + TORSION)
        for _ in range(16):
            a = rnd.uniform(0, TAU)
            r = rnd.uniform(0.0, 0.45)
            z = Z_EAU + rnd.uniform(0.02, 0.9) ** 1.6
            sphere(bm, vers_monde(cu + r * math.cos(a), cw + r * math.sin(a), z), rnd.uniform(0.03, 0.065))
    for _ in range(70):            # écume au pied de la lame
        u = rnd.uniform(-U_LAME, U_LAME)
        sphere(bm, vers_monde(u, W_EAU_LAME + rnd.uniform(0.0, 0.45), Z_EAU + rnd.uniform(0.0, 0.5) ** 1.5),
               rnd.uniform(0.03, 0.07))
    objet_bm(nom("Fontaine_R_Gouttes"), bm, mg, col)
    print("eau (rendu) prête")


def tube(bm, chemin, r0, r1, cotes):
    n = len(chemin)
    anneaux = []
    for i, p in enumerate(chemin):
        a = chemin[max(i - 1, 0)]
        b = chemin[min(i + 1, n - 1)]
        t = [b[k] - a[k] for k in range(3)]
        L = math.sqrt(sum(x * x for x in t)) or 1.0
        t = [x / L for x in t]
        ref = (0.0, 0.0, 1.0) if abs(t[2]) < 0.95 else (1.0, 0.0, 0.0)
        dp = sum(ref[k] * t[k] for k in range(3))
        nv = [ref[k] - dp * t[k] for k in range(3)]
        Ln = math.sqrt(sum(x * x for x in nv))
        nv = [x / Ln for x in nv]
        bv = [t[1] * nv[2] - t[2] * nv[1], t[2] * nv[0] - t[0] * nv[2], t[0] * nv[1] - t[1] * nv[0]]
        r = r0 + (r1 - r0) * i / (n - 1)
        anneaux.append([bm.verts.new(tuple(p[k] + r * (math.cos(TAU * j / cotes) * nv[k] +
                                                       math.sin(TAU * j / cotes) * bv[k]) for k in range(3)))
                        for j in range(cotes)])
    for A, B in zip(anneaux, anneaux[1:]):
        for j in range(cotes):
            bm.faces.new([A[j], A[(j + 1) % cotes], B[(j + 1) % cotes], B[j]])
    bm.faces.new(anneaux[0][::-1])
    bm.faces.new(anneaux[-1])


def sphere(bm, c, r):
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in res["verts"]:
        for f in v.link_faces:
            f.smooth = True
        v.co.x += c[0]
        v.co.y += c[1]
        v.co.z += c[2]


def etape_marqueurs(nom_scene):
    col = collection(nom_scene, "Marqueurs")
    vider_collection(col)
    orient = [("Mk_Origine", (0, 0, 0)), ("Mk_X", (100, 0, 0)), ("Mk_Y", (0, 100, 0)), ("Mk_Z", (0, 0, 50))]
    pts = [(n, p) for n, p in orient]
    for m in marqueurs():
        x, z, my = m["pos"]
        pts.append(("Mk_" + m["nom"][len("Marqueur_Fontaine_"):], (x, -my, z)))
    for n, p in pts:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.3)
        for v in bm.verts:
            v.co.x += p[0]
            v.co.y += p[1]
            v.co.z += p[2]
        ob = objet_bm(nom("Fontaine_" + n), bm, None, col)
        ob.hide_render = True
        ob.display_type = "WIRE"
    print(len(pts), "marqueurs")


def etape_contexte(nom_scene):
    """POUR LES RENDUS SEULEMENT : sol de pierre, le mur du pan et ses voisins, lumière d'intérieur, caméras"""
    col = collection(nom_scene, "Contexte")
    vider_collection(col)
    sol = bpy.data.materials.get(nom("Fontaine_M_ctx_sol")) or mat_famille_ctx("ctx_sol", (200, 200, 204), 0.22)
    mur = bpy.data.materials.get(nom("Fontaine_M_ctx_mur")) or mat_famille_ctx("ctx_mur", (236, 232, 224), 0.5)
    joint = bpy.data.materials[nom("Fontaine_M_graphite")]
    bm = bmesh.new()
    plan_uv(bm, [P(-30, -1, 0), P(30, -1, 0), P(30, 40, 0), P(-30, 40, 0)], (1, 1))
    objet_bm(nom("Fontaine_C_Sol"), bm, sol, col)
    # le mur du pan et ses deux voisins (20 de haut), plinthe et joints creux graphite (stand-in de l'agent LOBBY 3D)
    bm = bmesh.new()
    bj = bmesh.new()
    for (cap, d) in ((CAP_G, D_G), (CAP, D_PAN), (CAP_D, D_D)):
        n = compas(cap)
        uu = (n[1], -n[0])
        f = (d * n[0], d * n[1])
        a, b = (f[0] - 14 * uu[0], f[1] - 14 * uu[1]), (f[0] + 14 * uu[0], f[1] + 14 * uu[1])
        bm.faces.new([bm.verts.new((a[0], a[1], 0.0)), bm.verts.new((b[0], b[1], 0.0)),
                      bm.verts.new((b[0], b[1], 20.0)), bm.verts.new((a[0], a[1], 20.0))])
        for (z0, z1, e) in ((0.0, 0.45, 0.06), (6.0, 6.05, 0.02), (12.0, 12.05, 0.02)):
            a2 = (a[0] - n[0] * e, a[1] - n[1] * e)
            b2 = (b[0] - n[0] * e, b[1] - n[1] * e)
            bj.faces.new([bj.verts.new((a2[0], a2[1], z0)), bj.verts.new((b2[0], b2[1], z0)),
                          bj.verts.new((b2[0], b2[1], z1)), bj.verts.new((a2[0], a2[1], z1))])
    objet_bm(nom("Fontaine_C_Murs"), bm, mur, col)
    objet_bm(nom("Fontaine_C_Joints"), bj, joint, col)
    # plafond (dessous du dôme) : fermé pour la lumière
    bm = bmesh.new()
    plan_uv(bm, [P(-30, -1, 20), P(-30, 40, 20), P(30, 40, 20), P(30, -1, 20)], (1, 1))
    objet_bm(nom("Fontaine_C_Plafond"), bm, mur, col)

    def viser(ob, cible):
        d = [cible[i] - ob.location[i] for i in range(3)]
        ob.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0.0, math.atan2(d[1], d[0]) - math.pi / 2)

    # lumières : ambiance d'intérieur chaude (rendus de jour) + celles de la fontaine (= marqueurs du jeu)
    def lampe(n, typ, pos, coul, energie, rot=None, taille=None, spot=None, contexte=False):
        li = bpy.data.lights.get(nom(n))
        if li is None or li.type != typ:
            li = bpy.data.lights.new(nom(n), typ)
        li.color = lin(coul)[:3]
        li.energy = energie
        if taille and typ == "AREA":
            li.size = taille
        if spot:
            li.spot_size = math.radians(spot)
            li.spot_blend = 0.6
        if typ in ("POINT", "SPOT"):
            li.shadow_soft_size = 0.25
        ob = bpy.data.objects.new(nom(n), li)
        ob.location = pos
        if rot:
            ob.rotation_euler = rot
        ob["contexte"] = contexte
        col.objects.link(ob)
        return ob
    lampe("Fontaine_L_Plafond", "AREA", P(0, 12, 19.5), (255, 236, 214), 3200, taille=26, contexte=True)
    lf = lampe("Fontaine_L_Face", "AREA", P(0, 30, 13), (255, 240, 225), 1300, taille=14, contexte=True)
    viser(lf, P(0, 3, 4))
    for nomm, (u, w, z), typ, coul, portee, lum, angle, face in LUMIERES:
        t = "SPOT" if typ == "SpotLight" else "POINT"
        e = {"Marqueur_Fontaine_Lumiere_Source": 900, "Marqueur_Fontaine_Lumiere_Couronne": 120}.get(nomm, 160)
        lampe("Fontaine_L_" + nomm[len("Marqueur_Fontaine_Lumiere_"):], t, P(u, w, z), coul, e, spot=angle)
        # (le spot de la fente vise vers le bas : rotation nulle = -Z en Blender)

    # caméras (FOV vertical, comme Roblox : 70 par défaut)
    def camera(n, pos, cible, fov=70.0):
        cam = bpy.data.cameras.get(nom(n)) or bpy.data.cameras.new(nom(n))
        cam.sensor_fit = "VERTICAL"
        cam.angle_y = math.radians(fov)
        cam.clip_start = 0.1
        cam.clip_end = 400
        ob = bpy.data.objects.new(nom(n), cam)
        ob.location = pos
        viser(ob, cible)
        col.objects.link(ob)
        return ob
    camera("Fontaine_Cam_Face", P(0, W_TOT + 12.0, 5.2), P(0, 2.0, 7.6), 70)
    ang = math.radians(38)
    camera("Fontaine_Cam_TroisQuarts", P(17.0 * math.sin(ang) + 1.0, 4.5 + 17.0 * math.cos(ang), 8.5),
           P(-0.6, 3.6, 5.0), 62)
    camera("Fontaine_Cam_DetailEau", P(3.6, W_MED + 6.2, 3.2), P(0.0, W_MED - 0.4, 1.9), 46)
    camera("Fontaine_Cam_Nuit", P(0, W_TOT + 12.0, 5.2), P(0, 2.0, 7.6), 70)
    sc = ma_scene(nom_scene)
    sc.camera = bpy.data.objects[nom("Fontaine_Cam_Face")]
    print("contexte prêt")


def mat_famille_ctx(n, c, rough):
    m, nt, out = mat_base(nom("Fontaine_M_" + n))
    b = noeud(nt, "ShaderNodeBsdfPrincipled", 300, 0)
    b.inputs["Base Color"].default_value = lin(c)
    b.inputs["Roughness"].default_value = rough
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


ETAPES = ["scene", "archi", "eau", "marqueurs", "contexte"]


def construire(nom_scene=SCENE, etapes=None):
    for e in (etapes or ETAPES):
        {"scene": etape_scene, "archi": etape_archi, "eau": etape_eau, "marqueurs": etape_marqueurs,
         "contexte": etape_contexte}[e](nom_scene)


def sauver_blend(nom_scene=SCENE):
    sc = ma_scene(nom_scene)
    chemin = os.path.join(ICI, "LV5_Fontaine.blend")
    bpy.data.libraries.write(chemin, {sc}, path_remap="RELATIVE_ALL", compress=True)
    print("sauvé", chemin)


# =========================================================================================================
# ARRIÈRE-PLAN : export, rendus
# =========================================================================================================
def preparer_arriere_plan(nom_scene=SCENE):
    assert bpy.app.background
    s0 = bpy.context.scene
    if s0.name != nom_scene:
        for o in list(s0.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        s0.name = nom_scene
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for d in pr.devices:
            d.use = True
        s0.cycles.device = "GPU"
    except Exception as e:
        print("GPU indisponible :", e)
    return s0


def exporter(nom_scene=SCENE):
    sc = ma_scene(nom_scene)
    tri = {}
    for objn in OBJETS_FBX:
        o = bpy.data.objects.get(nom(objn))
        if o:
            tri[objn] = len(o.data.polygons)
    with open(os.path.join(ICI, "fontaine_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees(tri), f, indent=1, ensure_ascii=False)
    # noms du FBX = sans « LV5_ » (Fontaine_Ivoire...) ; cubes d'orientation = Marqueur_Origine / X / Y / Z
    a_exporter = []
    for objn in OBJETS_FBX:
        o = bpy.data.objects.get(nom(objn))
        if o:
            o.name = objn
            a_exporter.append(o)
    for k in ("Origine", "X", "Y", "Z"):
        o = bpy.data.objects.get(nom("Fontaine_Mk_" + k))
        o.name = "Marqueur_" + k
        a_exporter.append(o)
    vl = sc.view_layers[0]
    with bpy.context.temp_override(scene=sc, view_layer=vl):
        for o in sc.objects:
            o.select_set(o in a_exporter, view_layer=vl)
        bpy.ops.export_scene.fbx(filepath=os.path.join(ICI, FBX_NOM), use_selection=True, object_types={"MESH"},
                                 apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                                 path_mode="STRIP", mesh_smooth_type="FACE")
    for o in a_exporter:                    # on remet les noms (le .blend garde le préfixe)
        o.name = nom(o.name if o.name.startswith("Fontaine_") else "Fontaine_Mk_" + o.name[len("Marqueur_"):])
    print("FBX + JSON écrits ; triangles", tri, "total", sum(tri.values()))


VUES = {"face": "Fontaine_Cam_Face", "trois_quarts": "Fontaine_Cam_TroisQuarts",
        "detail_eau": "Fontaine_Cam_DetailEau", "nuit": "Fontaine_Cam_Nuit"}


def rendre(vues, nom_scene=SCENE, echantillons=96, dossier=None):
    sc = ma_scene(nom_scene)
    dossier = dossier or os.path.join(ICI, "rendus")
    os.makedirs(dossier, exist_ok=True)
    sc.cycles.samples = echantillons
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    for v in vues:
        nuit = v == "nuit"
        sc.camera = bpy.data.objects[nom(VUES[v])]
        bg.inputs["Strength"].default_value = 0.0 if nuit else 0.35
        for o in bpy.data.collections[nom_scene + "_Contexte"].objects:
            if o.type == "LIGHT" and o.get("contexte"):
                o.hide_render = nuit
        sc.view_settings.exposure = 0.6 if nuit else 0.0
        sc.render.filepath = os.path.join(dossier, v + ".png")
        with bpy.context.temp_override(scene=sc):
            bpy.ops.render.render(write_still=True, scene=sc.name)
        print("rendu", v)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["tout"]
    preparer_arriere_plan()
    construire(SCENE)
    if "tout" in args or "exporter" in args:
        sauver_blend(SCENE)
        exporter(SCENE)
    if "rendre" in args:
        vues = [a for a in args if a in VUES] or list(VUES)
        n = 96
        for a in args:
            if a.startswith("ech="):
                n = int(a[4:])
        rendre(vues, echantillons=n)
