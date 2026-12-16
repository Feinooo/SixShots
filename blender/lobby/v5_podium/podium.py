# -*- coding: utf-8 -*-
# PODIUM DES CHAMPIONS du lobby v5 (« salon d'hiver ») — agent PODIUM, 2026-12-13
#
# Le dessin (pan cap 130, apothème 48, sud-est ; emprise PLAN.md §2 : u -10..8,3 / w -4..11 / z 0..19) :
#   - une grande DALLE-PORTAIL ivoire (17,2 x 18,5) percée d'une ARCHE en plein cintre ; autour de l'arche un FILET DE
#     LUMIÈRE chaude dans une rainure et un fin LISERÉ CHAMPAGNE sur l'arête ; un liseré champagne qui prolonge celui
#     des murs (z 12,6) ;
#   - derrière l'arche, une ALCÔVE creusée dans le mur (niche de 3,2 : clé `niche` du JSON, le LOBBY 3D la creuse),
#     voûte ivoire, fond en LATTES DE CHÊNE clair sur fond graphite ;
#   - sur le fond, un grand HALO champagne (anneau à filet lumineux + contre-jour lumineux) derrière le n°1, et une
#     ENSEIGNE graphite cadrée de champagne (comme les enseignes du lobby ; le code y écrit « CHAMPIONS » : traduit) ;
#   - 3 MARCHES ivoire « flottantes » (socle graphite en retrait + LED), coiffe champagne, CHIFFRES 1 2 3 champagne
#     dessinés ici (traits géométriques), n°1 au centre et plus haut ; une ESTRADE en pierre claire (bord arrondi,
#     socle LED, jonc champagne incrusté) ;
#   - les 3 meilleurs joueurs (ou des statues) sont posés par le code (LobbyPodium.lua) sur Marqueur_Podium_Place_1..3.
# Pas de pièce animée (pas de Anim_* : les champions sont le spectacle ; la vie = le code : poses, halo, étincelles).
#
# Repère : celui du lobby (INTERFACES §5) : Blender x = est, y = nord, z = haut, origine = centre de la place, z = 0 =
# sol, 1 unité = 1 stud ; Roblox = (x, z, -y). Repère du pan (PLAN.md §0) : point (u, w, z) = F + u U - w n, ici avec
# u compté depuis le CENTRE du pan (UC ~ -0,88).
#
# En direct (Blender du user, scène LV5_Podium, jamais une autre) :
#   exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G := {"__name__": "direct"}); G["construire"](etapes=[...])
# En arrière-plan : blender -b --factory-startup -P podium.py -- tout     (construit + rendus + FBX + JSON + .blend)
#                   blender -b --factory-startup -P podium.py -- rendus   (rendus seulement)
# Sans Blender (JSON + contrôles) : python -I podium.py json
import json, math, os, sys

try:
    import bpy, bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bpy = bmesh = Matrix = Vector = None

SCENE = "LV5_Podium"
PRE = "LV5_Podium_"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_podium"
FBX_NOM = "LV5_Podium.fbx"
JSON_NOM = "podium_donnees.json"
TAU = 2 * math.pi

# =====================================================================================================================
# PLACEMENT : le pan du podium (PLAN.md §0 et §2)
# =====================================================================================================================
CAP, APO = 130.0, 48.0
VOISIN_G, VOISIN_D = (104.0, 48.0), (152.0, 48.0)


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def intersection(p, q):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)


N = compas(CAP)                    # normale vers le mur
U = (N[1], -N[0])                  # vers la droite vu de la place
F = (APO * N[0], APO * N[1])       # pied du pan


def u_de(x, y):
    return (x - F[0]) * U[0] + (y - F[1]) * U[1]


UL = u_de(*intersection(VOISIN_G, (CAP, APO)))
UR = u_de(*intersection((CAP, APO), VOISIN_D))
UC = (UL + UR) / 2                 # centre du pan (~ -0,88) : u = 0 ici


def W(u, w, z):
    """point du pan (u depuis le centre du pan, w vers la place, z haut) -> Blender (x, y, z)"""
    ua = UC + u
    return (F[0] + ua * U[0] - w * N[0], F[1] + ua * U[1] - w * N[1], z)


def roblox(p):
    return (p[0], p[2], -p[1])


def r3(v, k=3):
    return [round(float(x), k) for x in v]


def rep_face(a, b, c):             # élévation : a = u, b = z, c = w
    return W(a, c, b)


def rep_plan(a, b, c):             # plan : a = u, b = w, c = z
    return W(a, b, c)

# =====================================================================================================================
# DIMENSIONS (studs)
# =====================================================================================================================
# dalle-portail et arche
DALLE_U = 8.6          # demi-largeur de la dalle
DALLE_Z = 18.5         # haut de la dalle
DALLE_W0, DALLE_W1 = -0.15, 0.93     # arrière (dans le mur) / face avant
FACE_W = 0.81          # fond de la rainure lumineuse (la face avant de la dalle est à DALLE_W1)
Z_SOUB = 0.6           # haut du soubassement graphite en retrait (= la plinthe des murs, PLAN.md §3)
A_ARCHE = 6.9          # demi-ouverture de l'arche (= rayon de la voûte)
ZS = 10.4              # naissance de la voûte
APEX = ZS + A_ARCHE    # 17,3
LISERE = 0.1           # liseré champagne sur l'arête de l'arche
RAINURE = (0.48, 0.62) # rainure lumineuse : de A + 0,48 à A + 0,62
# alcôve
EP_VOUTE = 0.3
FOND_W = -3.2          # fond de la niche
LATTE_W = (-3.05, -2.9)
NICHE = {"u0": -7.3, "u1": 7.3, "z0": 0.0, "z1": 17.9, "prof": 3.2}
# halo
HALO_Z = 7.35
HALO_R = (3.45, 4.0)
HALO_W = (-2.86, -2.62)
# plaque
PLAQUE = {"u": 3.0, "z0": 12.35, "z1": 13.75}
# marches : (rang, u0, u1, w0, w1, hauteur, rayons des coins avant)
H_ESTRADE = 0.3
MARCHES = [
    (1, -2.45, 2.45, -2.85, 2.4, 2.9, {"HG": 0.5, "HD": 0.5}),
    (2, -6.75, -2.55, -2.85, 1.9, 2.1, {"HG": 0.7}),
    (3, 2.55, 6.75, -2.85, 1.9, 1.45, {"HD": 0.7}),
]
# estrade
EST_U, EST_W1, EST_R = 8.3, 5.6, 2.2
EST_NICHE_U = 6.86
EST_W_ARR = DALLE_W1 - 0.14   # bord arrière de la partie avant de l'estrade (contre le soubassement en retrait)
# places des champions (u, w, rotation du regard en degrés : + = vers +U ; 2 et 3 se tournent un peu vers le centre)
PLACES = {1: (0.0, -0.2, 0.0), 2: (-4.65, -0.45, 9.0), 3: (4.65, -0.45, -9.0)}

# =====================================================================================================================
# GÉOMÉTRIE (pur Python : sommets + faces par (groupe, famille))
# =====================================================================================================================
GEO = {}


def ajouter(groupe, fam, verts, faces):
    g = GEO.setdefault((groupe, fam), [[], []])
    o = len(g[0])
    g[0].extend(verts)
    g[1].extend([tuple(i + o for i in f) for f in faces])


def aire(poly):
    n = len(poly)
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))


def prisme(groupe, fam, poly, c0, c1, rep):
    """polygone (a, b) extrudé de c0 à c1 (les normales sont recalculées à la construction)"""
    poly = list(poly)
    if aire(poly) < 0:
        poly.reverse()
    n = len(poly)
    verts = [rep(a, b, c0) for a, b in poly] + [rep(a, b, c1) for a, b in poly]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ajouter(groupe, fam, verts, faces)


def bande(groupe, fam, ext, inn, c0, c1, rep, fermee=False):
    """bande pleine entre deux lignes de même nombre de points (anneau si fermee), extrudée de c0 à c1"""
    k = len(ext)
    assert len(inn) == k
    V = [rep(a, b, c0) for a, b in ext] + [rep(a, b, c1) for a, b in ext]
    V += [rep(a, b, c0) for a, b in inn] + [rep(a, b, c1) for a, b in inn]
    Fs = []
    for i in (range(k) if fermee else range(k - 1)):
        j = (i + 1) % k
        Fs += [(k + i, k + j, 3 * k + j, 3 * k + i), (i, 2 * k + i, 2 * k + j, j),
               (i, j, k + j, k + i), (2 * k + i, 3 * k + i, 3 * k + j, 2 * k + j)]
    if not fermee:
        Fs += [(0, k, 3 * k, 2 * k), (k - 1, 3 * k - 1, 4 * k - 1, 2 * k - 1)]
    ajouter(groupe, fam, V, Fs)


def unit(v):
    L = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / L, v[1] / L)


def decaler(pts, d):
    """ligne décalée à gauche de d (joints en onglet, onglet limité)"""
    res = []
    k = len(pts)
    for i in range(k):
        if i == 0 or i == k - 1:
            a, b = (pts[0], pts[1]) if i == 0 else (pts[-2], pts[-1])
            t = unit((b[0] - a[0], b[1] - a[1]))
            res.append((pts[i][0] - t[1] * d, pts[i][1] + t[0] * d))
            continue
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        t1 = unit((p1[0] - p0[0], p1[1] - p0[1]))
        t2 = unit((p2[0] - p1[0], p2[1] - p1[1]))
        n1, n2 = (-t1[1], t1[0]), (-t2[1], t2[0])
        m = unit((n1[0] + n2[0], n1[1] + n2[1]))
        c = max(0.45, m[0] * n1[0] + m[1] * n1[1])
        res.append((p1[0] + m[0] * d / c, p1[1] + m[1] * d / c))
    return res


def trait(groupe, fam, pts, larg, c0, c1, rep):
    bande(groupe, fam, decaler(pts, larg / 2), decaler(pts, -larg / 2), c0, c1, rep)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def cercle(r, n=64, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(TAU * i / n), cy + r * math.sin(TAU * i / n)) for i in range(n)]


def rect_arrondi(u0, u1, w0, w1, rayons=None, n=8):
    """rectangle (a de u0 à u1, b de w0 à w1) aux coins arrondis : BG (u0, w0), BD (u1, w0), HD (u1, w1), HG (u0, w1)"""
    r = rayons or {}
    pts = []
    for coin, (cx, cy, s0) in (("BG", (u0, w0, 180)), ("BD", (u1, w0, 270)), ("HD", (u1, w1, 0)), ("HG", (u0, w1, 90))):
        rr = r.get(coin, 0.0)
        if rr <= 0:
            pts.append((cx, cy))
        else:
            ox = cx + (rr if coin in ("BG", "HG") else -rr)
            oy = cy + (rr if coin in ("BG", "BD") else -rr)
            pts += arc(ox, oy, rr, s0, s0 + 90, n)
    return pts


def contour_arche(a, zb, n=48):
    """pied gauche -> voûte -> pied droit (même paramétrage pour tous les rayons : bandes alignées)"""
    return [(-a, zb)] + arc(0.0, ZS, a, 180.0, 0.0, n) + [(a, zb)]


# ---------------------------------------------------------------------------------------------------------------------
# chiffres 1 2 3 (traits géométriques à bouts droits, dessinés ici) : boîte (0..W, 0..H), trait s
# ---------------------------------------------------------------------------------------------------------------------
def traits_chiffre(ch, H):
    s = 0.17 * H
    if ch == "1":
        W_ = 0.5 * H
        xs = 0.62 * W_
        return W_, s, [[(xs, 0.0), (xs, H)], [(0.08 * W_, H - 0.34 * H), (xs - 0.05 * s, H - 0.55 * s)]]
    W_ = 0.62 * H
    if ch == "2":
        R = (W_ - s) / 2
        cx, cy = W_ / 2, H - s / 2 - R
        bout = (0.62 * s, 0.85 * s)
        meilleur = None
        for k in range(10, 80):          # fin de l'arc telle que la diagonale (tangente) arrive au bout
            t = math.radians(-k)
            ex, ey = cx + R * math.cos(t), cy + R * math.sin(t)
            dx, dy = math.sin(t), -math.cos(t)
            lam = (bout[1] - ey) / dy
            err = abs(ex + lam * dx - bout[0])
            if meilleur is None or err < meilleur[0]:
                meilleur = (err, -k)
        pts = arc(cx, cy, R, 168.0, float(meilleur[1]), 20) + [bout]
        return W_, s, [pts, [(0.0, s / 2), (W_, s / 2)]]
    if ch == "3":
        ym = 0.535 * H
        R1 = (H - s / 2 - ym) / 2
        R2 = (ym - s / 2) / 2
        c1 = (W_ - s / 2 - R1, ym + R1)
        c2 = (W_ - s / 2 - R2, s / 2 + R2)
        haut = arc(c1[0], c1[1], R1, 158.0, -90.0, 18) + [(c2[0] - 0.1 * W_, ym)]
        bas = arc(c2[0], c2[1], R2, 90.0, -158.0, 20)
        return W_, s, [haut, bas]
    raise ValueError(ch)


def chiffre(groupe, ch, uc, zc, H, w_face):
    W_, s, traits = traits_chiffre(ch, H)
    if ch == "1":                         # fût + drapeau jointifs (aucune face qui se chevauche)
        xs = traits[0][0][0]
        x0, y0 = uc - W_ / 2, zc - H / 2
        g_, d_ = xs - s / 2, xs + s / 2
        prisme(groupe, "champagne", [(x0 + g_, y0), (x0 + d_, y0), (x0 + d_, y0 + H), (x0 + g_, y0 + H)],
               w_face - 0.02, w_face + 0.06, rep_face)
        L = g_ - 0.04 * W_
        dx, dy = -1.0, -0.62
        A = (x0 + g_, y0 + H)
        B = (x0 + g_, y0 + H - 1.05 * s)
        prisme(groupe, "champagne", [B, A, (A[0] + L * dx, A[1] + L * dy), (B[0] + L * dx, B[1] + L * dy)][::-1],
               w_face - 0.02, w_face + 0.06, rep_face)
        return
    for pts in traits:
        pp = [(uc - W_ / 2 + x, zc - H / 2 + y) for (x, y) in pts]
        trait(groupe, "champagne", pp, s, w_face - 0.02, w_face + 0.06, rep_face)

# =====================================================================================================================
# LE PODIUM
# =====================================================================================================================
COLLISIONS = []
MARQUEURS = []
LUMIERES = []


def generer():
    GEO.clear()
    COLLISIONS.clear()
    MARQUEURS.clear()
    LUMIERES.clear()
    a = A_ARCHE
    # ---------------- DALLE-PORTAIL ----------------
    # corps (U percé de l'arche) de l'arrière jusqu'au fond de la rainure, au-dessus du soubassement (z = Z_SOUB)
    def dalle_percee(r_ouv):
        ouv = contour_arche(r_ouv, Z_SOUB)
        return [(-DALLE_U, Z_SOUB)] + ouv + [(DALLE_U, Z_SOUB), (DALLE_U, DALLE_Z), (-DALLE_U, DALLE_Z)]
    prisme("Dalle", "ivoire", dalle_percee(a), DALLE_W0, FACE_W, rep_face)
    # face avant en 2 morceaux séparés par la rainure lumineuse : bande intérieure (A + liseré .. A + 0,48) et le reste
    bande("Dalle", "ivoire", contour_arche(a + RAINURE[0], Z_SOUB), contour_arche(a + LISERE, Z_SOUB), FACE_W - 0.01,
          DALLE_W1, rep_face)
    prisme("Dalle", "ivoire", dalle_percee(a + RAINURE[1]), FACE_W - 0.01, DALLE_W1, rep_face)
    # filet lumineux au fond de la rainure (en retrait de 0,09), du soubassement jusqu'en haut
    bande("Dalle", "led_chaud", contour_arche(a + RAINURE[1] - 0.005, Z_SOUB),
          contour_arche(a + RAINURE[0] + 0.005, Z_SOUB), FACE_W - 0.02, FACE_W + 0.03, rep_face)
    # liseré champagne sur l'arête de l'arche (dépasse de 0,03), de l'estrade jusqu'en haut
    bande("Dalle", "champagne", contour_arche(a + LISERE, H_ESTRADE - 0.02), contour_arche(a, H_ESTRADE - 0.02),
          DALLE_W0 + 0.3, DALLE_W1 + 0.03, rep_face)
    # liseré champagne horizontal qui prolonge celui des murs (z 12,6 .. 12,9), de part et d'autre de l'arche
    z0l, z1l = 12.6, 12.9
    u_arc = math.sqrt(max(0.0, (a + RAINURE[1]) ** 2 - (z1l - ZS) ** 2)) + 0.25
    for sgn in (-1, 1):
        ua, ub = sorted((sgn * u_arc, sgn * (DALLE_U - 0.0)))
        prisme("Dalle", "champagne", [(ua, z0l), (ub, z0l), (ub, z1l), (ua, z1l)], DALLE_W1 - 0.02, DALLE_W1 + 0.04,
               rep_face)
    # soubassement graphite EN RETRAIT de 0,15 sous la dalle (comme la plinthe des murs), de part et d'autre de l'arche
    for sgn in (-1, 1):
        ua, ub = sorted((sgn * (a + LISERE), sgn * (DALLE_U - 0.15)))
        prisme("Dalle", "graphite", [(ua, -0.1), (ub, -0.1), (ub, Z_SOUB + 0.02), (ua, Z_SOUB + 0.02)], DALLE_W0,
               DALLE_W1 - 0.15, rep_face)
    # ---------------- ALCÔVE ----------------
    # voûte et joues (bande en arche, de l'arrière de la dalle jusqu'au fond)
    bande("Alcove", "ivoire", contour_arche(a + EP_VOUTE, -0.1), contour_arche(a, -0.1), FOND_W, DALLE_W0 + 0.01,
          rep_face)
    # fond graphite + lattes de chêne
    fond = contour_arche(a + EP_VOUTE, -0.1)
    prisme("Alcove", "graphite", fond, FOND_W - 0.1, LATTE_W[0], rep_face)
    pas, larg = 0.46, 0.34
    nb = int((2 * a - 0.1) / pas)
    u0 = -nb * pas / 2
    for i in range(nb):
        ua = u0 + i * pas + (pas - larg) / 2
        ub = ua + larg
        ra = a + 0.12                    # le dessus suit l'arche et rentre sous la voûte (aucun escalier visible)
        haut = [(uu, ZS + math.sqrt(max(0.0, ra * ra - uu * uu))) for uu in (ub, ub - larg / 3, ua + larg / 3, ua)]
        prisme("Alcove", "bois", [(ua, 0.0), (ub, 0.0)] + haut, LATTE_W[0], LATTE_W[1], rep_face)
    # ---------------- HALO ----------------
    def anneau(groupe, fam, r0, r1, c0, c1, n=72):
        bande(groupe, fam, cercle(r1, n, 0.0, HALO_Z), cercle(r0, n, 0.0, HALO_Z), c0, c1, rep_face, fermee=True)
    ri, ro = HALO_R
    anneau("Halo", "champagne", ri, ro, HALO_W[0], HALO_W[1] - 0.05)                # corps
    anneau("Halo", "champagne", ri, ri + 0.2, HALO_W[0], HALO_W[1])                  # lèvre intérieure
    anneau("Halo", "champagne", ro - 0.2, ro, HALO_W[0], HALO_W[1])                  # lèvre extérieure
    anneau("Halo", "led_chaud", ri + 0.2, ro - 0.2, HALO_W[1] - 0.06, HALO_W[1] - 0.03)   # filet lumineux en creux
    anneau("Halo", "led_chaud", ro - 0.05, ro + 0.11, LATTE_W[1] + 0.005, LATTE_W[1] + 0.04)  # contre-jour (lueur)
    # ---------------- ENSEIGNE (graphite cadré de champagne, comme celles du lobby ; le code y écrit) ----------------
    pu, pz0, pz1 = PLAQUE["u"], PLAQUE["z0"], PLAQUE["z1"]
    prisme("Plaque", "graphite", [(-pu, pz0), (pu, pz0), (pu, pz1), (-pu, pz1)], LATTE_W[1] - 0.02, LATTE_W[1] + 0.12,
           rep_face)
    e = 0.12
    bande("Plaque", "champagne", [(-pu - e, pz0 - e), (pu + e, pz0 - e), (pu + e, pz1 + e), (-pu - e, pz1 + e)],
          [(-pu, pz0), (pu, pz0), (pu, pz1), (-pu, pz1)], LATTE_W[1] - 0.02, LATTE_W[1] + 0.17, rep_face, fermee=True)
    # ---------------- ESTRADE ----------------
    def contour_estrade(d):
        """contour de l'estrade décalé de d vers l'intérieur (partie dans la niche + partie devant, coins arrondis)"""
        un, ue = EST_NICHE_U - d, EST_U - d
        w0, w1 = -3.0 + d, EST_W1 - d
        r = EST_R - d
        pts = [(-un, w0), (un, w0), (un, EST_W_ARR + d), (ue, EST_W_ARR + d)]
        pts += arc(ue - r, w1 - r, r, 0.0, 90.0, 10)
        pts += arc(-ue + r, w1 - r, r, 90.0, 180.0, 10)
        pts += [(-ue, EST_W_ARR + d), (-un, EST_W_ARR + d)]
        return pts
    prisme("Estrade", "graphite", contour_estrade(0.16), -0.1, 0.15, rep_plan)
    prisme("Estrade", "led_chaud", contour_estrade(0.14), 0.04, 0.09, rep_plan)
    prisme("Estrade", "pierre", contour_estrade(0.0), 0.15, H_ESTRADE, rep_plan)
    # jonc champagne incrusté sur le dessus, à 0,4 du bord avant
    c = contour_estrade(0.42)
    avant = [p for p in c if p[1] > DALLE_W1 + 0.6]
    trait("Estrade", "champagne", avant, 0.07, H_ESTRADE - 0.01, H_ESTRADE + 0.012, rep_plan)
    # ---------------- MARCHES ----------------
    for rang, u0_, u1_, w0, w1, h, rayons in MARCHES:
        g = "Marche_%d" % rang

        def rr(d):
            return {k: max(0.05, v - d) for k, v in rayons.items()}
        socle = rect_arrondi(u0_ + 0.12, u1_ - 0.12, w0, w1 - 0.12, rr(0.12))
        prisme(g, "graphite", socle, H_ESTRADE - 0.05, H_ESTRADE + 0.26, rep_plan)
        prisme(g, "led_chaud", rect_arrondi(u0_ + 0.1, u1_ - 0.1, w0, w1 - 0.1, rr(0.1)), H_ESTRADE + 0.07,
               H_ESTRADE + 0.12, rep_plan)
        prisme(g, "ivoire", rect_arrondi(u0_, u1_, w0, w1, rayons), H_ESTRADE + 0.25, h - 0.1, rep_plan)
        prisme(g, "champagne", rect_arrondi(u0_ - 0.03, u1_ + 0.03, w0, w1 + 0.03, rr(-0.03)), h - 0.1, h, rep_plan)
        # chiffre sur la face avant
        zb, zh = H_ESTRADE + 0.25, h - 0.1
        Hc = {1: 1.3, 2: 0.95, 3: 0.62}[rang]
        chiffre(g, str(rang), (u0_ + u1_) / 2, (zb + zh) / 2, Hc, w1)
        # collisions (repère du pan) : boîtes + cylindres aux coins arrondis
        r_max = max(rayons.values())
        col_box(u0_, u1_, w0, w1 - r_max, 0.0, h, "Podium")
        col_box(u0_ + rayons.get("HG", 0.0), u1_ - rayons.get("HD", 0.0), w1 - r_max, w1, 0.0, h, "Podium")
        for coin, rc in rayons.items():
            cu = (u0_ + rc) if coin == "HG" else (u1_ - rc)
            col_cyl(cu, w1 - rc, rc, 0.0, h, "Podium")
    # ---------------- COLLISIONS de l'arche et de l'alcôve ----------------
    for sgn in (-1, 1):
        ua, ub = sorted((sgn * a, sgn * DALLE_U))
        col_box(ua, ub, DALLE_W0, DALLE_W1, 0.0, 20.0, "Podium")                       # piliers (colonnes -> 20)
        ua, ub = sorted((sgn * a, sgn * (a + 0.4)))
        col_box(ua, ub, FOND_W, DALLE_W0 + 0.05, 0.0, 16.0, "Podium")   # joues de l'alcôve (colonnes -> 16, cachées derrière la voûte)
    col_box(-DALLE_U, DALLE_U, DALLE_W0, DALLE_W1, APEX, 20.0, "Podium")                # au-dessus de l'arche
    nv = 8
    for k in range(nv):                                                                # voûte : plafond en 8 dalles
        t0 = math.pi * k / nv
        t1 = math.pi * (k + 1) / nv
        tm = (t0 + t1) / 2
        L = 2 * a * math.tan((t1 - t0) / 2) + 0.25
        ep = 0.5
        rad = (math.cos(tm), math.sin(tm))          # vers l'extérieur, dans le plan (u, z)
        cu, cz = (a + ep / 2) * rad[0], ZS + (a + ep / 2) * rad[1]
        col_tournee(cu, cz, (FOND_W + DALLE_W1) / 2, L, ep, DALLE_W1 - FOND_W, tm)
    # estrade : partie dans la niche, partie devant (boîte + coins ronds)
    col_box(-EST_NICHE_U, EST_NICHE_U, -3.0, EST_W_ARR, 0.0, H_ESTRADE, "Podium")
    col_box(-EST_U, EST_U, EST_W_ARR, EST_W1 - EST_R, 0.0, H_ESTRADE, "Podium")
    col_box(-EST_U + EST_R, EST_U - EST_R, EST_W1 - EST_R, EST_W1, 0.0, H_ESTRADE, "Podium")
    for sgn in (-1, 1):
        col_cyl(sgn * (EST_U - EST_R), EST_W1 - EST_R, EST_R, 0.0, H_ESTRADE, "Podium")
    # ---------------- MARQUEURS ET LUMIÈRES ----------------
    vers_place = (-N[0], -N[1], 0.0)
    for rang, (pu_, pw_, rot) in PLACES.items():
        h = MARCHES[rang - 1][5]
        t = math.radians(rot)
        # regard : vers la place, tourné de rot degrés (positif = vers la gauche vue de la place = vers -U... non : vers
        # le centre de l'estrade pour 2 et 3)
        d = (vers_place[0] * math.cos(t) - vers_place[1] * math.sin(t), vers_place[0] * math.sin(t) +
             vers_place[1] * math.cos(t), 0.0)
        marqueur("Marqueur_Podium_Place_%d" % rang, W(pu_, pw_, h - 0.1), d, (2.0, 0.2, 2.0),
                 {"Rang": rang, "Hauteur": h})
    marqueur("Marqueur_Podium_Plaque", W(0.0, LATTE_W[1] + 0.125, (pz0 + pz1) / 2), vers_place,
             (2 * pu, pz1 - pz0, 0.05), {})
    cible1 = W(0.0, PLACES[1][1], MARCHES[0][5] + 4.4)
    src1 = W(0.0, 7.5, 17.2)
    marqueur("Marqueur_Podium_Lumiere_Champion", src1, vec(src1, cible1), (1, 1, 1), {})
    cible2 = W(0.0, -0.4, 3.6)
    src2 = W(0.0, 10.5, 15.5)
    marqueur("Marqueur_Podium_Lumiere_Scene", src2, vec(src2, cible2), (1, 1, 1), {})
    srch = W(0.0, -1.9, HALO_Z + 0.3)
    marqueur("Marqueur_Podium_Lumiere_Halo", srch, vers_place, (1, 1, 1), {})
    # (marqueurs à plat qui regardent la place : la lumière / les confettis sortent par leur face Bottom ; un regard
    # vertical rendrait CFrame.lookAt instable)
    srcv = W(0.0, -1.3, APEX - 0.45)
    marqueur("Marqueur_Podium_Lumiere_Voute", srcv, vers_place, (6.0, 0.2, 3.0), {})
    marqueur("Marqueur_Podium_Confettis", W(0.0, -0.6, APEX - 1.6), vers_place, (11.0, 0.4, 2.4), {})
    LUMIERES.extend([
        {"type": "SpotLight", "marqueur": "Marqueur_Podium_Lumiere_Champion", "couleur": [255, 232, 200], "portee": 26,
         "luminosite": 3.2, "angle": 30, "face": "Front", "ombres": True},
        {"type": "SpotLight", "marqueur": "Marqueur_Podium_Lumiere_Scene", "couleur": [226, 234, 255], "portee": 26,
         "luminosite": 1.3, "angle": 70, "face": "Front"},
        {"type": "PointLight", "marqueur": "Marqueur_Podium_Lumiere_Halo", "couleur": [255, 198, 132], "portee": 9,
         "luminosite": 1.6},
        {"type": "SurfaceLight", "marqueur": "Marqueur_Podium_Lumiere_Voute", "couleur": [255, 228, 196], "portee": 14,
         "luminosite": 0.7, "angle": 110, "face": "Bottom"},
    ])


def vec(a, b):
    d = [b[i] - a[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in d)) or 1.0
    return tuple(x / L for x in d)


def marqueur(nom, pos, regard, taille, attributs):
    MARQUEURS.append({"nom": nom, "pos_blender": pos, "regard_blender": regard, "taille": list(taille),
                      "attributs": attributs})


# --- collisions (repère du pan -> Roblox) ---
ANGLE_PAN = math.degrees(math.atan2(U[1], U[0]))     # rotation (autour de Y Roblox) qui aligne X de la Part sur U


def col_box(u0, u1, w0, w1, z0, z1, zone):
    c = W((u0 + u1) / 2, (w0 + w1) / 2, (z0 + z1) / 2)
    COLLISIONS.append({"t": "box", "c": r3(roblox(c)), "s": r3((u1 - u0, z1 - z0, w1 - w0)),
                       "r": [0.0, round(ANGLE_PAN, 3), 0.0], "zone": zone,
                       "_pan": [u0, u1, w0, w1, z0, z1]})


def col_cyl(u, w, r, z0, z1, zone):
    c = W(u, w, (z0 + z1) / 2)
    COLLISIONS.append({"t": "cyl", "c": r3(roblox(c)), "h": round(z1 - z0, 3), "d": round(2 * r, 3),
                       "s": r3((z1 - z0, 2 * r, 2 * r)), "r": [0.0, 0.0, 90.0], "zone": zone,
                       "_pan": [u, w, r, z0, z1]})


def col_tournee(cu, cz, cw, L, ep, prof, t):
    """boîte tournée dans le plan (u, z) du pan : X = tangente, Y = rayon (vers l'extérieur), Z = profondeur (w)"""
    c = W(cu, cw, cz)
    # axes en Blender
    ux, uy = U
    tang = (-math.sin(t), math.cos(t))      # tangente (dans le plan u, z), sens trigo
    radi = (math.cos(t), math.sin(t))
    X = (tang[0] * ux, tang[0] * uy, tang[1])
    Y = (radi[0] * ux, radi[0] * uy, radi[1])
    Z = (-N[0], -N[1], 0.0)
    # base orthonormée directe ?
    cr = (X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0])
    if sum(cr[i] * Z[i] for i in range(3)) < 0:
        Z = (N[0], N[1], 0.0)
    Xr, Yr, Zr = roblox(X), roblox(Y), roblox(Z)
    # CFrame Roblox : colonnes = RightVector (X), UpVector (Y), -LookVector (Z)
    cf = list(r3(roblox(c))) + [round(v, 6) for v in (Xr[0], Yr[0], Zr[0], Xr[1], Yr[1], Zr[1], Xr[2], Yr[2], Zr[2])]
    COLLISIONS.append({"t": "boxcf", "c": r3(roblox(c)), "s": r3((L, ep, prof)), "cf": cf,
                       "r": orientation_yxz(Xr, Yr, Zr), "zone": "Podium",
                       "_pan": [cu, cz, cw, L, ep, prof, math.degrees(t)]})


def orientation_yxz(X, Y, Z):
    """angles (degrés) de la propriété Orientation de Roblox (ordre Y, X, Z) pour la matrice [X Y Z] (colonnes)"""
    R = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
    rx = math.asin(max(-1.0, min(1.0, -R[1][2])))
    if abs(math.cos(rx)) > 1e-6:
        ry = math.atan2(R[0][2], R[2][2])
        rz = math.atan2(R[1][0], R[1][1])
    else:
        ry = math.atan2(-R[2][0], R[0][0])
        rz = 0.0
    return [round(math.degrees(rx), 3), round(math.degrees(ry), 3), round(math.degrees(rz), 3)]


# =====================================================================================================================
# FAMILLES (DA.md) : couleur d'aperçu Blender (sRGB) + rendu Roblox
# =====================================================================================================================
FAMILLES = {
    "ivoire": (236, 232, 224), "graphite": (40, 44, 54), "pierre": (200, 200, 204), "champagne": (205, 175, 125),
    "bois": (196, 156, 112), "givre": (228, 240, 250), "led_chaud": (255, 214, 170), "noel_rouge": (165, 22, 38),
}
# nom de l'objet exporté (MeshPart) par famille ; le halo lumineux est à part (le code le fait respirer)
OBJETS = {"ivoire": "Ivoire", "graphite": "Graphite", "pierre": "Pierre", "champagne": "Champagne", "bois": "Bois",
          "givre": "Givre", "led_chaud": "Led", "noel_rouge": "Velours"}


def nom_objet(groupe, fam):
    if groupe == "Halo" and fam == "led_chaud":
        return PRE + "Halo_Led"
    return PRE + OBJETS[fam]


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

# =====================================================================================================================
# DONNÉES (JSON) ET CONTRÔLES
# =====================================================================================================================
def triangles():
    tot = {}
    for (g, fam), (V, Fs) in GEO.items():
        n = sum(len(f) - 2 for f in Fs)
        tot[nom_objet(g, fam)] = tot.get(nom_objet(g, fam), 0) + n
    return tot


def bornes(nom):
    pts = []
    for (g, fam), (V, Fs) in GEO.items():
        if nom_objet(g, fam) == nom:
            pts += V
    xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
    mn, mx = (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))
    return mn, mx


def donnees():
    generer()
    tri = triangles()
    objets = {}
    for (g, fam) in sorted(GEO):
        nom = nom_objet(g, fam)
        if nom in objets:
            continue
        mn, mx = bornes(nom)
        c = [(mn[i] + mx[i]) / 2 for i in range(3)]
        s = [mx[i] - mn[i] for i in range(3)]
        attrs = {}
        if nom.endswith("Halo_Led"):
            attrs["Role"] = "Halo"
        objets[nom] = {"famille": fam, "attributs": attrs, "triangles": tri[nom],
                       "centre_roblox": r3(roblox(c)), "taille_roblox": r3((s[0], s[2], s[1]))}
    marq = []
    for m in MARQUEURS:
        marq.append({"nom": m["nom"], "pos": r3(roblox(m["pos_blender"])), "regard": r3(roblox(m["regard_blender"]), 4),
                     "taille": r3(m["taille"]), "attributs": m["attributs"]})
    cols = []
    for c in COLLISIONS:
        cols.append({k: v for k, v in c.items() if not k.startswith("_")})
    trou = None
    d = {
        "piece": "Podium", "fbx": FBX_NOM, "version": "v5-1 (2026-12-13)",
        "repere": "Roblox, origine = centre de la place (dessus du sol à Y = 0) ; Blender (x, y, z) -> (x, z, -y)",
        "pan": {"cap": CAP, "apotheme": APO, "u_centre": round(UC, 3),
                "note": "u relatif au centre du pan (u_centre) ; w vers la place"},
        "objets": objets,
        "collisions": cols,
        "collisions_note": ("box : c = centre, s = Size, r = Orientation (degrés, rotation autour de Y seulement) ; "
                            "cyl : VERTICAL, h = hauteur, d = diamètre (Part Shape Cylinder : Size = s = (h, d, d), "
                            "Orientation r = (0, 0, 90)) ; boxcf : boîte tournée, cf = les 12 nombres de CFrame.new "
                            "(x, y, z, R00..R22), s = Size, r = Orientation équivalente (ordre Y X Z)."),
        "marqueurs": marq,
        "marqueurs_note": ("pos = centre de la Part ; regard = LookVector ; taille = Size (X le long de la droite du "
                           "marqueur, Y haut, Z profondeur). Marqueur_Podium_Place_i : DESSUS de la Part = dessus de la "
                           "marche (les pieds du champion) ; regard = où il regarde."),
        "lumieres": LUMIERES,
        "textures": {},
        "textures_note": ("aucune texture propre : SurfaceAppearance des familles du LOBBY 3D (LV5_terrazzo_* sur "
                          "Pierre, LV5_bois_couleur sur Bois, LV5_champagne_* sur Champagne si voulu). UV des "
                          "MeshParts = projection monde comme planche_v5.uv_monde : 1 tuile = 16 studs (pierre), "
                          "4 studs (bois, champagne, le reste)."),
        "niche": {k: (round(UC + v, 3) if k in ("u0", "u1") else v) for k, v in NICHE.items()},
        "niche_note": "u0/u1 ABSOLUS dans le repère du pan (PLAN.md §0) ; le fond de la niche est à w = -prof.",
        "points_hauts": {"praticable_max": max(m[5] for m in MARCHES),
                         "note": "on tient au plus à 2,9 (dessus de la marche 1) ; le reste : colonnes jusqu'à 20 et "
                                 "plafond de la voûte (dessus fermé)"},
        "anciens_marqueurs_supprimes": ["Marqueur_Pivot_Coupe_Podium", "Anim_Coupe_Podium"],
        "budget": {"meshparts": len(objets), "triangles": sum(tri.values()), "lumieres": len(LUMIERES)},
    }
    return d


def controles(d):
    print("MeshParts :", d["budget"]["meshparts"], "| triangles :", d["budget"]["triangles"],
          "| lumières :", d["budget"]["lumieres"], "| collisions :", len(d["collisions"]))
    for nom, o in sorted(d["objets"].items()):
        print("  %-26s %-11s %6d tri" % (nom, o["famille"], o["triangles"]))
    assert d["budget"]["meshparts"] <= 15 and d["budget"]["triangles"] <= 20000 and d["budget"]["lumieres"] <= 4
    # fermeture (PLAN §4) : dessus <= 7 ou >= 16 (ou plafond)
    for c in COLLISIONS:
        if c["t"] == "box":
            z1 = c["_pan"][5]
        elif c["t"] == "cyl":
            z1 = c["_pan"][4]
        else:
            continue          # dalles de la voûte : plafond, dessus dans la niche fermée
        assert z1 <= 7.0 or z1 >= 16.0, ("collision dans la zone interdite", c)
    # emprise (PLAN §2) : u absolu -10..8,3 ; w -4..11 ; z 0..19
    for (g, fam), (V, Fs) in GEO.items():
        for p in V:
            ua = u_de(p[0], p[1])
            w = -((p[0] - F[0]) * N[0] + (p[1] - F[1]) * N[1])
            assert -10.0 - 1e-6 <= ua <= 8.3 + 1e-6, (g, fam, ua)
            assert -4.0 - 1e-6 <= w <= 11.0 + 1e-6, (g, fam, w)
            assert -0.2 <= p[2] <= 19.0, (g, fam, p[2])
    print("contrôles OK (budget, fermeture, emprise)")


def ecrire_json(dossier=ICI):
    d = donnees()
    controles(d)
    with open(os.path.join(dossier, JSON_NOM), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("JSON écrit :", os.path.join(dossier, JSON_NOM))
    return d

# =====================================================================================================================
# BLENDER : scène, matériaux, objets
# =====================================================================================================================
def scene_a_moi(nom=SCENE):
    sc = bpy.data.scenes.get(nom)
    if sc is None:
        sc = bpy.data.scenes.new(nom)
    col = bpy.data.collections.get(nom)
    if col is None:
        col = bpy.data.collections.new(nom)
    if col.name not in [c.name for c in sc.collection.children]:
        sc.collection.children.link(col)
    return sc, col


def sous_collection(col, nom):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom)
    if c.name not in [x.name for x in col.children]:
        col.children.link(c)
    return c


def materiau(fam):
    nom = PRE + "M_" + fam
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
        m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = FAMILLES.get(fam, (200, 200, 200))
    col = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1.0)
    m.diffuse_color = col

    def entree(nomx, v):
        for i in bsdf.inputs:
            if i.name == nomx:
                try:
                    i.default_value = v
                except Exception:
                    pass
                return
    entree("Base Color", col)
    entree("Metallic", 0.0)
    entree("Roughness", 0.45)
    entree("Emission Strength", 0.0)
    if fam == "champagne":
        entree("Metallic", 1.0)
        entree("Roughness", 0.27)
        entree("Anisotropic", 0.55)
    elif fam == "graphite":
        entree("Metallic", 0.25)
        entree("Roughness", 0.42)
    elif fam == "pierre":
        entree("Roughness", 0.2)
        terrazzo(nt, bsdf, col)
    elif fam == "ivoire":
        entree("Roughness", 0.38)
        entree("Coat Weight", 0.12)
    elif fam == "bois":
        entree("Roughness", 0.5)
        veinage(nt, bsdf, col)
    elif fam == "givre":
        entree("Roughness", 0.55)
        entree("Emission Color", (1.0, 0.95, 0.88, 1.0))
        entree("Emission Strength", 1.4)
    elif fam == "led_chaud":
        entree("Emission Color", col)
        entree("Emission Strength", 9.0)
    elif fam == "noel_rouge":
        entree("Roughness", 0.85)
        entree("Sheen Weight", 0.7)
    elif fam.startswith("mq_"):
        pass
    return m


def terrazzo(nt, bsdf, col):
    """pierre claire à grain fin (aperçu Blender seulement)"""
    if any(n.type == "TEX_VORONOI" for n in nt.nodes):
        return
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 9.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (col[0] * 0.82, col[1] * 0.82, col[2] * 0.84, 1.0)
    ramp.color_ramp.elements[1].position = 0.25
    ramp.color_ramp.elements[1].color = col
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])


def veinage(nt, bsdf, col):
    if any(n.type == "TEX_WAVE" for n in nt.nodes):
        return
    wa = nt.nodes.new("ShaderNodeTexWave")
    wa.inputs["Scale"].default_value = 3.0
    wa.inputs["Distortion"].default_value = 6.0
    try:
        wa.bands_direction = "Z"
    except Exception:
        pass
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (col[0] * 0.78, col[1] * 0.74, col[2] * 0.7, 1.0)
    ramp.color_ramp.elements[1].color = col
    nt.links.new(wa.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])


ECHELLE_UV = {"pierre": 16.0, "bois": 4.0, "champagne": 4.0}


def objet_maille(nom, verts, faces, fam, col, uv=True):
    me = bpy.data.meshes.get(nom)
    if me is not None:
        old = bpy.data.objects.get(nom)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(verts, [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    if uv:                   # UV « monde » comme le LOBBY 3D (planche_v5.uv_monde) : 1 tuile = ECHELLE_UV studs
        e = ECHELLE_UV.get(fam, 4.0)
        lay = bm.loops.layers.uv.new("UVMap")
        bm.normal_update()
        for f in bm.faces:
            n_ = f.normal
            if abs(n_.z) > 0.7:
                for l in f.loops:
                    l[lay].uv = (l.vert.co.x / e, l.vert.co.y / e)
            else:
                h_ = math.hypot(n_.x, n_.y) or 1.0
                tx, ty = -n_.y / h_, n_.x / h_
                for l in f.loops:
                    co = l.vert.co
                    l[lay].uv = ((co.x * tx + co.y * ty) / e, co.z / e)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(materiau(fam))
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    return o


ETAPES = ["Estrade", "Marche_1", "Marche_2", "Marche_3", "Dalle", "Alcove", "Halo", "Plaque"]


def construire(nom_scene=SCENE, etapes=None, fusion=False, marqueurs=True):
    """construit dans la scène nom_scene (jamais une autre). etapes = groupes à (re)construire (défaut : tout).
    fusion = un objet par famille (l'export) ; sinon un objet par (groupe, famille) (le direct, par étapes)."""
    sc, col = scene_a_moi(nom_scene)
    generer()
    cp = sous_collection(col, PRE + "Piece")
    groupes = etapes or ETAPES
    if fusion:
        par_nom = {}
        for (g, fam), (V, Fs) in GEO.items():
            e = par_nom.setdefault(nom_objet(g, fam), [[], [], fam])
            o = len(e[0])
            e[0].extend(V)
            e[1].extend([tuple(i + o for i in f) for f in Fs])
        for nom, (V, Fs, fam) in par_nom.items():
            objet_maille(nom, V, Fs, fam, cp)
    else:
        for (g, fam), (V, Fs) in GEO.items():
            if g in groupes:
                objet_maille(PRE + g + "_" + OBJETS[fam] + ("_Halo" if (g == "Halo" and fam == "led_chaud") else ""),
                             V, Fs, fam, cp)
    if marqueurs:
        cm = sous_collection(col, PRE + "Marqueurs")
        for m in MARQUEURS:
            nom = PRE + "Mk_" + m["nom"].replace("Marqueur_Podium_", "")
            o = bpy.data.objects.get(nom)
            if o is None:
                o = bpy.data.objects.new(nom, None)
                cm.objects.link(o)
            o.empty_display_type = "SINGLE_ARROW"
            o.empty_display_size = 1.2
            o.location = m["pos_blender"]
            d = Vector(m["regard_blender"])
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return sc

# =====================================================================================================================
# MANNEQUINS R15 (aperçu des champions : mêmes angles de pose que LobbyPodium.lua)
# =====================================================================================================================
# parties : taille (x, y, z), centre au repos, parent, articulation, pivot (repère du modèle : x = droite du perso,
# y = haut, z = arrière ; le perso regarde vers -z ; pieds à y = 0)
R15 = {
    "LowerTorso": ((1.95, 0.45, 0.95), (0, 3.225, 0), None, None, None),
    "UpperTorso": ((2.0, 1.6, 1.0), (0, 4.25, 0), "LowerTorso", "Waist", (0, 3.45, 0)),
    "Head": ((1.2, 1.2, 1.2), (0, 5.66, 0), "UpperTorso", "Neck", (0, 5.05, 0)),
    "RightUpperArm": ((0.95, 1.2, 0.95), (1.5, 4.45, 0), "UpperTorso", "RightShoulder", (1.2, 4.85, 0)),
    "RightLowerArm": ((0.9, 1.1, 0.9), (1.5, 3.3, 0), "RightUpperArm", "RightElbow", (1.5, 3.85, 0)),
    "RightHand": ((0.85, 0.32, 0.85), (1.5, 2.6, 0), "RightLowerArm", "RightWrist", (1.5, 2.75, 0)),
    "LeftUpperArm": ((0.95, 1.2, 0.95), (-1.5, 4.45, 0), "UpperTorso", "LeftShoulder", (-1.2, 4.85, 0)),
    "LeftLowerArm": ((0.9, 1.1, 0.9), (-1.5, 3.3, 0), "LeftUpperArm", "LeftElbow", (-1.5, 3.85, 0)),
    "LeftHand": ((0.85, 0.32, 0.85), (-1.5, 2.6, 0), "LeftLowerArm", "LeftWrist", (-1.5, 2.75, 0)),
    "RightUpperLeg": ((0.98, 1.4, 0.98), (0.5, 2.3, 0), "LowerTorso", "RightHip", (0.5, 3.0, 0)),
    "RightLowerLeg": ((0.95, 1.3, 0.95), (0.5, 0.95, 0), "RightUpperLeg", "RightKnee", (0.5, 1.6, 0)),
    "RightFoot": ((0.95, 0.3, 1.05), (0.5, 0.15, -0.05), "RightLowerLeg", "RightAnkle", (0.5, 0.3, 0)),
    "LeftUpperLeg": ((0.98, 1.4, 0.98), (-0.5, 2.3, 0), "LowerTorso", "LeftHip", (-0.5, 3.0, 0)),
    "LeftLowerLeg": ((0.95, 1.3, 0.95), (-0.5, 0.95, 0), "LeftUpperLeg", "LeftKnee", (-0.5, 1.6, 0)),
    "LeftFoot": ((0.95, 0.3, 1.05), (-0.5, 0.15, -0.05), "LeftLowerLeg", "LeftAnkle", (-0.5, 0.3, 0)),
}
ORDRE_R15 = ["LowerTorso", "UpperTorso", "Head", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm",
             "LeftLowerArm", "LeftHand", "RightUpperLeg", "RightLowerLeg", "RightFoot", "LeftUpperLeg", "LeftLowerLeg",
             "LeftFoot"]
# POSES DE VICTOIRE (radians, CFrame.Angles(x, y, z) appliqué au .Transform de l'articulation) : COPIE EXACTE de
# POSES dans LobbyPodium.lua (garder les deux identiques)
POSES = {
    1: {"Waist": (0.07, 0, 0), "Neck": (0.13, 0, 0), "RightShoulder": (-0.22, 0, 2.5), "LeftShoulder": (-0.22, 0, -2.5),
        "RightElbow": (0.35, 0, 0), "LeftElbow": (0.35, 0, 0), "RightHip": (0, 0, 0.06), "LeftHip": (0, 0, -0.06),
        "RightAnkle": (0, 0, -0.06), "LeftAnkle": (0, 0, 0.06)},
    2: {"Waist": (0.03, 0.08, 0), "Neck": (0.06, 0.1, 0), "RightShoulder": (-0.25, 0, 2.75), "RightElbow": (0.6, 0, 0),
        "LeftShoulder": (0.1, 0, -0.2), "LeftElbow": (0.3, 0, 0), "RightHip": (0, 0, 0.05), "LeftHip": (0, 0, -0.05),
        "RightAnkle": (0, 0, -0.05), "LeftAnkle": (0, 0, 0.05)},
    3: {"Waist": (0.03, -0.08, 0), "Neck": (0.06, -0.1, 0), "LeftShoulder": (-0.25, 0, -2.75), "LeftElbow": (0.6, 0, 0),
        "RightShoulder": (0.1, 0, 0.2), "RightElbow": (0.3, 0, 0), "RightHip": (0, 0, 0.05), "LeftHip": (0, 0, -0.05),
        "RightAnkle": (0, 0, -0.05), "LeftAnkle": (0, 0, 0.05)},
}
H_AVATAR = 5.8     # taille des champions (LobbyPodium.lua : TAILLE_AVATAR)


def rot_angles(x, y, z):
    return Matrix.Rotation(x, 4, "X") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(z, 4, "Z")


def mannequin(nom, rang, couleurs, col, statue=None):
    """un perso R15 en blocs posé sur la marche rang ; couleurs = {partie: famille de matériau}"""
    pu, pw, rot = PLACES[rang]
    h = MARCHES[rang - 1][5]
    pose = POSES[rang]
    poses = {}
    for p in ORDRE_R15:
        taille, centre, parent, art, piv = R15[p]
        if parent is None:
            poses[p] = Matrix.Identity(4)
            continue
        rx, ry, rz = pose.get(art, (0, 0, 0))
        T = Matrix.Translation(Vector(piv))
        poses[p] = poses[parent] @ T @ rot_angles(rx, ry, rz) @ T.inverted()
    # repère du modèle -> monde : x -> droite du perso, y -> haut, z -> arrière ; mis à l'échelle (pieds au sol)
    t = math.radians(rot)
    vp = (-N[0], -N[1])
    D = (vp[0] * math.cos(t) - vp[1] * math.sin(t), vp[0] * math.sin(t) + vp[1] * math.cos(t))
    Rg = (D[1], -D[0])
    s = H_AVATAR / 6.26
    base = Vector(W(pu, pw, h))
    M = Matrix(((Rg[0] * s, 0, -D[0] * s, base.x), (Rg[1] * s, 0, -D[1] * s, base.y), (0, s, 0, base.z),
                (0, 0, 0, 1)))
    objs = []
    for p in ORDRE_R15:
        taille, centre, parent, art, piv = R15[p]
        sx, sy, sz = taille
        cx, cy, cz = centre
        V = []
        for dx in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                for dz in (-0.5, 0.5):
                    V.append(M @ (poses[p] @ Vector((cx + dx * sx, cy + dy * sy, cz + dz * sz))))
        Fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        fam = statue or couleurs.get(p, couleurs["_"])
        o = objet_maille(PRE + "Mq_%s_%s" % (nom, p), [tuple(v) for v in V], Fs, fam, col, uv=False)
        bev = o.modifiers.new("biseau", "BEVEL")
        bev.width = 0.06 * s
        bev.segments = 2
        objs.append(o)
    if not statue:      # cheveux
        taille, centre = (1.3, 0.45, 1.3), (0.0, 6.2, 0.05)
        V = []
        for dx in (-0.5, 0.5):
            for dy in (-0.5, 0.5):
                for dz in (-0.5, 0.5):
                    V.append(M @ (poses["Head"] @ Vector((centre[0] + dx * taille[0], centre[1] + dy * taille[1],
                                                           centre[2] + dz * taille[2]))))
        Fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        o = objet_maille(PRE + "Mq_%s_Cheveux" % nom, [tuple(v) for v in V], Fs, couleurs["Cheveux"], col, uv=False)
        o.modifiers.new("biseau", "BEVEL").width = 0.12 * s
        objs.append(o)
    return objs, M, poses


def couleur_mq(nom, rgb, metal=0.0, rough=0.5):
    fam = "mq_" + nom
    FAMILLES[fam] = rgb
    m = materiau(fam)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    return fam


def mannequins(col, statues=False):
    c = sous_collection(col, PRE + "Mannequins")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if statues:
        st = {1: couleur_mq("statue_or", (226, 190, 120), 1.0, 0.22), 2: couleur_mq("statue_argent", (214, 218, 226), 1.0, 0.2),
              3: couleur_mq("statue_bronze", (190, 122, 78), 1.0, 0.26)}
        for r in (1, 2, 3):
            mannequin("S%d" % r, r, {"_": st[r]}, c, statue=st[r])
        return c
    peau = [couleur_mq("peau1", (234, 184, 146)), couleur_mq("peau2", (160, 105, 70)), couleur_mq("peau3", (204, 142, 105))]
    tenues = [
        {"haut": couleur_mq("haut1", (196, 38, 48)), "bas": couleur_mq("bas1", (38, 40, 50)),
         "Cheveux": couleur_mq("chev1", (52, 34, 24))},
        {"haut": couleur_mq("haut2", (52, 112, 205)), "bas": couleur_mq("bas2", (92, 96, 112)),
         "Cheveux": couleur_mq("chev2", (20, 20, 24))},
        {"haut": couleur_mq("haut3", (58, 150, 92)), "bas": couleur_mq("bas3", (58, 78, 128)),
         "Cheveux": couleur_mq("chev3", (222, 182, 92))},
    ]
    for r in (1, 2, 3):
        t = tenues[r - 1]
        cols = {"_": t["haut"], "Head": peau[r - 1], "RightHand": peau[r - 1], "LeftHand": peau[r - 1],
                "RightLowerArm": t["haut"], "LeftLowerArm": t["haut"], "Cheveux": t["Cheveux"]}
        for p in ("LowerTorso", "RightUpperLeg", "RightLowerLeg", "LeftUpperLeg", "LeftLowerLeg"):
            cols[p] = t["bas"]
        cols["RightFoot"] = cols["LeftFoot"] = couleur_mq("chaussure", (30, 30, 34))
        mannequin("J%d" % r, r, cols, c)
    return c

# =====================================================================================================================
# TEXTES D'APERÇU (rendus seulement : en jeu, c'est LobbyPodium.lua qui écrit, traduit)
# =====================================================================================================================
def textes_rendu(col, joueurs):
    c = sous_collection(col, PRE + "Textes")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    police = None
    for f in (r"C:\Windows\Fonts\bahnschrift.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
        if os.path.exists(f):
            police = bpy.data.fonts.load(f, check_existing=True)
            break

    def emissif(nom, rgb, force):
        m = bpy.data.materials.get(PRE + "M_txt_" + nom) or bpy.data.materials.new(PRE + "M_txt_" + nom)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        cc = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1.0)
        bsdf.inputs["Base Color"].default_value = cc
        bsdf.inputs["Emission Color"].default_value = cc
        bsdf.inputs["Emission Strength"].default_value = force
        bsdf.inputs["Roughness"].default_value = 0.5
        return m
    n3 = (-N[0], -N[1], 0.0)
    rot = Matrix(((U[0], 0.0, n3[0]), (U[1], 0.0, n3[1]), (0.0, 1.0, 0.0))).to_euler()

    def texte(nom, chaine, u, w, z, taille, mat, espace=1.0):
        cu = bpy.data.curves.new(PRE + nom, "FONT")
        cu.body = chaine
        cu.size = taille
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.space_character = espace
        cu.extrude = 0.004
        if police:
            cu.font = police
        o = bpy.data.objects.new(PRE + nom, cu)
        o.location = W(u, w, z)
        o.rotation_euler = rot
        o.data.materials.append(mat)
        c.objects.link(o)
        return o

    def panneau(nom, u, w, z, lu, lz, mat):
        r = min(lz / 2, 0.22)
        pts = rect_arrondi(u - lu / 2, u + lu / 2, z - lz / 2, z + lz / 2, {"BG": r, "BD": r, "HG": r, "HD": r})
        V = [rep_face(a_, b_, w) for a_, b_ in pts]
        me = bpy.data.meshes.new(PRE + nom)
        me.from_pydata(V, [], [tuple(range(len(V)))])
        o = bpy.data.objects.new(PRE + nom, me)
        o.data.materials.append(mat)
        c.objects.link(o)
    lettres = emissif("lettres", (238, 214, 170), 1.6)
    blanc = emissif("blanc", (250, 248, 244), 2.2)
    fond = emissif("fond", (30, 33, 42), 0.0)
    wp = LATTE_W[1] + 0.13
    texte("T_Titre", "CHAMPIONS", 0.0, wp, PLAQUE["z0"] + 0.86, 0.62, lettres, 1.25)
    texte("T_Sous", "LAST MATCH  -  GRIDLOCK" if joueurs else "PLAY A MATCH TO BE HERE", 0.0, wp,
          PLAQUE["z0"] + 0.34, 0.27, blanc, 1.15)
    if not joueurs:
        return c
    noms = {1: ("NovaStrike", 14), 2: ("Kestrel", 11), 3: ("Bramble", 9)}
    for r, (pu_, pw_, _) in PLACES.items():
        h = MARCHES[r - 1][5]
        z = h + H_AVATAR + 1.25
        w_ = pw_ + 0.6
        panneau("T_Fond_%d" % r, pu_, w_ - 0.01, z, 3.3, 1.08, fond)
        texte("T_Nom_%d" % r, noms[r][0], pu_ + 0.25, w_, z + 0.2, 0.42, blanc)
        texte("T_Rang_%d" % r, str(r), pu_ - 1.35, w_, z + 0.2, 0.42, lettres)
        texte("T_Kills_%d" % r, "%d KILLS" % noms[r][1], pu_, w_, z - 0.27, 0.3, lettres, 1.15)
    return c

# =====================================================================================================================
# CONTEXTE DE RENDU (sol, murs voisins selon PLAN.md §3 ; jamais exporté)
# =====================================================================================================================
def contexte(col):
    c = sous_collection(col, PRE + "Contexte")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sol_fam = couleur_mq("ctx_sol", (214, 212, 208), 0.0, 0.18)
    terrazzo(bpy.data.materials[PRE + "M_" + sol_fam].node_tree,
             next(n for n in bpy.data.materials[PRE + "M_" + sol_fam].node_tree.nodes if n.type == "BSDF_PRINCIPLED"),
             (lin(214), lin(212), lin(208), 1.0))
    mur = couleur_mq("ctx_mur", (232, 228, 220), 0.0, 0.4)
    graph = "graphite"
    champ = "champagne"
    led = "led_chaud"
    GEO_CTX = {}

    def ajc(fam, verts, faces):
        g = GEO_CTX.setdefault(fam, [[], []])
        o = len(g[0])
        g[0].extend(verts)
        g[1].extend([tuple(i + o for i in f) for f in faces])

    # sol : un grand disque autour du podium
    centre = W(0.0, 14.0, 0.0)
    pts = [(centre[0] + 34 * math.cos(TAU * i / 64), centre[1] + 34 * math.sin(TAU * i / 64)) for i in range(64)]
    ajc(sol_fam, [(x, y, -0.5) for x, y in pts] + [(x, y, 0.0) for x, y in pts],
        [tuple(range(63, -1, -1)), tuple(range(64, 128))] + [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)])
    # murs : pan du podium (troué par la niche) + 2 voisins, avec plinthe, liseré, gorge
    for cap, apo in (VOISIN_G, (CAP, APO), VOISIN_D):
        n = compas(cap)
        u = (n[1], -n[0])
        f = (apo * n[0], apo * n[1])
        # bornes du pan
        if cap == CAP:
            ul, ur = UL, UR
        elif cap == VOISIN_G[0]:
            ul, ur = -13.76, 11.08
        else:
            ul, ur = -9.33, 5.89

        def Pm(uu, ww, zz, f=f, u=u, n=n):
            return (f[0] + uu * u[0] - ww * n[0], f[1] + uu * u[1] - ww * n[1], zz)

        def boite(fam, u0, u1, w0, w1, z0, z1):
            V = [Pm(a, b, c) for a in (u0, u1) for b in (w0, w1) for c in (z0, z1)]
            ajc(fam, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        if cap == CAP:
            nu0, nu1 = UC + NICHE["u0"], UC + NICHE["u1"]
            boite(mur, ul - 1, nu0, -8, 0, -0.5, 20)
            boite(mur, nu1, ur + 1, -8, 0, -0.5, 20)
            boite(mur, nu0, nu1, -8, 0, NICHE["z1"], 20)
            boite(mur, nu0, nu1, -8, -NICHE["prof"], -0.5, NICHE["z1"])
        else:
            boite(mur, ul - 1, ur + 1, -8, 0, -0.5, 20)
        # sur le pan du podium, la dalle cache le mur : liseré, joints et plinthe seulement de part et d'autre
        morceaux = [(ul, UC - DALLE_U), (UC + DALLE_U, ur)] if cap == CAP else [(ul, ur)]
        boite(graph, ul, ur, -0.2, 0.02, 18.8, 20.0)
        boite(led, ul, ur, 0.0, 0.06, 18.85, 18.95)
        for a0, a1 in morceaux:
            boite(champ, a0, a1, 0.0, 0.06, 12.6, 12.9)
            # joints creux verticaux tous les 4 studs (panneaux ivoire)
            k = math.ceil(a0 / 4.0)
            while 4.0 * k < a1 - 0.2:
                if 4.0 * k > a0 + 0.2:
                    boite(graph, 4.0 * k - 0.04, 4.0 * k + 0.04, -0.05, 0.01, 0.6, 12.6)
                k += 1
            boite(graph, a0, a1, -0.3, -0.15 + 0.01, -0.5, 0.6)
            boite(led, a0, a1, -0.15, -0.1, 0.02, 0.08)
    for fam, (V, Fs) in GEO_CTX.items():
        objet_maille(PRE + "Ctx_" + fam, V, Fs, fam, c, uv=False)
    return c

# =====================================================================================================================
# RENDUS (arrière-plan seulement)
# =====================================================================================================================
def lumieres_blender(col):
    c = sous_collection(col, PRE + "Lumieres")
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mk = {m["nom"]: m for m in MARQUEURS}

    def lampe(nom, type_, pos, regard, energie, couleur, taille=0.3, angle=None):
        ld = bpy.data.lights.new(PRE + nom, type_)
        ld.energy = energie
        ld.color = couleur
        if type_ in ("SPOT", "POINT"):
            ld.shadow_soft_size = taille
        if type_ == "SPOT":
            ld.spot_size = math.radians(angle)
            ld.spot_blend = 0.35
        if type_ == "AREA":
            ld.size = taille
        o = bpy.data.objects.new(PRE + nom, ld)
        o.location = pos
        o.rotation_euler = Vector(regard).to_track_quat("-Z", "Y").to_euler()
        c.objects.link(o)
        return o
    m = mk["Marqueur_Podium_Lumiere_Champion"]
    lampe("L_Champion", "SPOT", m["pos_blender"], m["regard_blender"], 2600, (1.0, 0.9, 0.78), 0.6, 30)
    m = mk["Marqueur_Podium_Lumiere_Scene"]
    lampe("L_Scene", "SPOT", m["pos_blender"], m["regard_blender"], 2400, (0.88, 0.92, 1.0), 1.2, 70)
    m = mk["Marqueur_Podium_Lumiere_Halo"]
    lampe("L_Halo", "POINT", m["pos_blender"], m["regard_blender"], 160, (1.0, 0.76, 0.5), 0.4)
    m = mk["Marqueur_Podium_Lumiere_Voute"]
    lampe("L_Voute", "AREA", m["pos_blender"], (0.0, 0.0, -1.0), 260, (1.0, 0.88, 0.75), 4.0)   # face Bottom
    # lumière générale du lobby (salon clair et chaud) : grande source douce au-dessus de la place + rebond
    lampe("L_Lobby", "AREA", W(0.0, 30.0, 26.0), vec(W(0.0, 30.0, 26.0), W(0.0, 0.0, 4.0)), 9000,
          (1.0, 0.93, 0.84), 26.0)
    lampe("L_Rebond", "AREA", W(-14.0, 20.0, 6.0), vec(W(-14.0, 20.0, 6.0), W(0.0, 0.0, 6.0)), 1800,
          (0.86, 0.9, 1.0), 14.0)


def regler_rendu(sc, ech=96, res=(1600, 900)):
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                ok = False
                for d in prefs.devices:
                    d.use = d.type == t
                    ok = ok or d.use
                if ok:
                    sc.cycles.device = "GPU"
                    break
            except TypeError:
                continue
    except Exception as e:
        print("GPU indisponible :", e)
    sc.cycles.samples = ech
    sc.cycles.use_denoising = True
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 2.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    try:
        sc.view_settings.view_transform = "Standard"     # (AgX rend les rouges saumon)
    except TypeError as e:
        print("vue Standard indisponible :", e)
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    sc.world.use_nodes = True
    bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.065, 0.1, 1.0)
    bg.inputs["Strength"].default_value = 1.0


def camera(sc, col, nom, pos, cible, focale):
    c = sous_collection(col, PRE + "Cameras")
    cd = bpy.data.cameras.get(PRE + nom) or bpy.data.cameras.new(PRE + nom)
    cd.lens = focale
    cd.clip_end = 400
    o = bpy.data.objects.get(PRE + nom) or bpy.data.objects.new(PRE + nom, cd)
    if o.name not in c.objects:
        c.objects.link(o)
    o.location = pos
    o.rotation_euler = Vector(vec(pos, cible)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    return o


PLANS = {
    "face": ((0.0, 25.0, 6.2), (0.0, 0.0, 8.4), 27),
    "trois_quarts": ((-13.0, 19.0, 5.4), (0.2, 1.0, 6.4), 30),
    "avec_joueurs": ((5.5, 15.5, 5.6), (-0.6, -0.5, 6.3), 30),
    "detail": ((2.6, 8.6, 2.4), (-0.2, 2.2, 1.5), 50),
    "joueur_proche": ((0.0, 11.0, 5.2), (0.0, -0.5, 7.5), 24),
}


def rendre(sc, col, plans, dossier, ech=96):
    os.makedirs(dossier, exist_ok=True)
    regler_rendu(sc, ech)
    for nom in plans:
        pos, cible, f = PLANS[nom]
        camera(sc, col, "Cam_" + nom, W(*pos), W(*cible), f)
        sc.render.filepath = os.path.join(dossier, nom + ".png")
        with bpy.context.temp_override(scene=sc):
            bpy.ops.render.render(write_still=True, scene=sc.name)
        print("rendu :", sc.render.filepath)


def preparer_arriere_plan():
    """EN ARRIÈRE-PLAN SEULEMENT (blender -b --factory-startup) : la scène d'usine devient la nôtre, vidée"""
    assert bpy.app.background
    sc = bpy.data.scenes[0]
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    return sc


def exporter_fbx(sc, dossier=ICI):
    cp = bpy.data.collections[PRE + "Piece"]
    for o in sc.objects:
        o.select_set(False)
    for o in cp.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP",
                             mesh_smooth_type="FACE")
    print("FBX :", os.path.join(dossier, FBX_NOM), [o.name for o in cp.objects])


def sauver_blend(sc, dossier=ICI):
    chemin = os.path.join(dossier, "LV5_Podium.blend")
    bpy.data.libraries.write(chemin, {sc}, path_remap="RELATIVE_ALL", compress=True)
    print("blend :", chemin)


def principal(args):
    mode = args[0] if args else "tout"
    if mode == "json":
        ecrire_json()
        return
    sc = preparer_arriere_plan()
    construire(SCENE, fusion=True)
    col = bpy.data.collections[SCENE]
    if mode in ("tout", "export"):
        ecrire_json()
        exporter_fbx(sc)
    if mode in ("tout", "rendus"):
        contexte(col)
        lumieres_blender(col)
        mannequins(col, statues=True)
        textes_rendu(col, joueurs=False)
        rendre(sc, col, ["face", "detail"], os.path.join(ICI, "rendus"), ech=int(args[1]) if len(args) > 1 else 96)
        mannequins(col, statues=False)
        textes_rendu(col, joueurs=True)
        rendre(sc, col, ["trois_quarts", "avec_joueurs", "joueur_proche"], os.path.join(ICI, "rendus"),
               ech=int(args[1]) if len(args) > 1 else 96)
    if mode in ("tout", "blend"):
        sauver_blend(sc)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if bpy is None:
        ecrire_json()
    else:
        principal(a)
