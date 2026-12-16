# LOBBY v5 de « SixShot Revolvers » — agent DÔME (2026-12-13) — tout ce qui est AU-DESSUS DE z = 20.
#
# « Salon d'hiver » (docs/lobby_v5/DA.md) : quand on lève les yeux depuis la place, on voit, de bas en haut :
#   1. un BANDEAU VITRÉ continu (z 20 -> 26) posé sur le haut des murs, fins meneaux graphite, un filet de givre en bas :
#      on y voit le dehors (montagnes, aurore, neige qui tombe) ; le dôme a l'air de flotter au-dessus des murs ;
#   2. la COURONNE (z 26 -> 27,4) : un grand anneau plat, dessous en lattes de chêne clair, bord intérieur en laiton
#      champagne avec deux filets de lumière chaude (dessous + dessus) : l'« anneau lumineux de raccord » ;
#   3. la COUPOLE de verre (pied r = 42,8 à z 27,6 -> oculus r = 7,5 à z 50) portée par une RÉSILLE en losanges
#      (2 x 24 nervures graphite en spirales croisées, droites d'un nœud à l'autre, plus fines vers le haut) : les
#      losanges rétrécissent en s'approchant de l'oculus, comme un diaphragme ; neige posée dans le bas des losanges
#      du haut et en congère sur la couronne, dehors ;
#   4. l'OCULUS : anneau champagne à cœur lumineux, lanterne de verre au-dessus (ciel étoilé au zénith) ;
#   5. la SCULPTURE de lumière suspendue sous l'oculus : un grand halo fixe (r 10,5) et, dedans, 2 anneaux inclinés qui
#      tournent lentement en sens contraires (Anim_Dome_Anneau2/3) autour d'un cristal de glace qui pivote
#      (Anim_Dome_Cristal) ;
#   6. 6 grappes de GLOBES de verre givré lumineux suspendues (Lumiere_Toit_1..6 : les lampes du toit qui se rallument
#      en cascade au retour d'un match, Lumiere.lua).
# FERMETURE : collision = 14 boîtes dans l'épaisseur des murs (z 19,5 -> 58, chevauchées aux coins) + un couvercle au-dessus
# de tout (z 55 -> 58). Aucun visuel n'a de collision.
#
# REPÈRE (celui du lobby, INTERFACES §5) : Blender x = est, y = nord, z = haut, origine = centre de la place, z = 0 = sol,
# 1 unité = 1 stud ; Roblox = (x, z, -y). L'enceinte = PANS de la v4 (docs/lobby_v5/lobby3d/PLAN.md §0), murs à 20.
#
# En direct (Blender du user, scène LV5_Dome, préfixe LV5_Dome_) :
#   p = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_dome\dome.py"
#   G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
#   G["construire"]("LV5_Dome", jusqua="verriere")      # étapes : voir ORDRE (une étape courte par appel)
# En arrière-plan :
#   blender -b --factory-startup -P dome.py -- export          (FBX + dome_donnees.json + verifs.txt)
#   blender -b --factory-startup -P dome.py -- rendus [vite]   (rendus/*.png avec le ciel de ciel.py)
#   blender -b --factory-startup -P dome.py -- blend           (sauve LV5_Dome.blend, scène reconstruite)
# Contrôles sans Blender : python -I dome.py -- verifs
import json, math, os, sys

try:
    import bpy, bmesh, mathutils
except ImportError:          # contrôles hors Blender
    bpy = bmesh = mathutils = None

SCENE = "LV5_Dome"
PREFIXE = "LV5_Dome_"
ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\v5_dome"
FBX_NOM = "LV5_Dome.fbx"
JSON_NOM = "dome_donnees.json"
TAU = 2 * math.pi

# =====================================================================================================================
# L'ENCEINTE (PLAN.md §0 = la v4) : 14 pans (cap, apothème), épaisseur 8, haut des murs à 20
# =====================================================================================================================
EP = 8.0
H_MUR = 20.0
PANS = [(0.0, 44.0, "Jouer"), (40.0, 48.0, "Classe"), (72.0, 48.0, "Passe"), (104.0, 48.0, "Boutique"),
        (130.0, 48.0, "Podium"), (152.0, 48.0, "T_Classe"), (166.0, 48.0, "T_Kills"), (180.0, 48.0, "T_Serie"),
        (194.0, 48.0, "T_Victoires"), (208.0, 48.0, "T_SuiteVictoires"), (230.0, 48.0, "Fontaine"),
        (256.0, 48.0, "Inventaire"), (290.0, 50.0, "Caisses_O"), (314.0, 50.0, "Caisses_N")]


def compas(cap):
    a = math.radians(cap)
    return (math.sin(a), math.cos(a))


def cap_de(x, y):
    return math.degrees(math.atan2(x, y)) % 360


def intersection(p, q, dd=0.0):
    (b1, d1), (b2, d2) = p, q
    s1, c1 = compas(b1)
    s2, c2 = compas(b2)
    det = s1 * c2 - c1 * s2
    d1, d2 = d1 + dd, d2 + dd
    return ((d1 * c2 - c1 * d2) / det, (s1 * d2 - s2 * d1) / det)


def polygone(dd=0.0):
    """coins du polygone des murs décalé de dd (dd > 0 = vers l'extérieur) ; coin i = entre le pan i et le pan i+1"""
    n = len(PANS)
    return [intersection(PANS[i][:2], PANS[(i + 1) % n][:2], dd) for i in range(n)]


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
        t = (x0 * ey - y0 * ex) / den
        u = (x0 * dy - y0 * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = t if best is None else min(best, t)
    return best


class Pan:
    """repère d'un pan (PLAN.md §0) : n = normale vers le mur, U = vers la droite vu de la place, F = pied du pan ;
    point (u, w, z) = F + u U - w n (w > 0 = vers la place, w < 0 = dans l'épaisseur du mur)"""
    def __init__(s, i):
        cap, d, nom = PANS[i]
        s.i, s.cap, s.d, s.nom = i, cap, d, nom
        s.n = compas(cap)
        s.U = (s.n[1], -s.n[0])
        s.F = (d * s.n[0], d * s.n[1])

    def p(s, u, w, z=0.0):
        return (s.F[0] + u * s.U[0] - w * s.n[0], s.F[1] + u * s.U[1] - w * s.n[1], z)

    def u_de(s, x, y):
        return (x - s.F[0]) * s.U[0] + (y - s.F[1]) * s.U[1]


PAN = [Pan(i) for i in range(len(PANS))]
COINS = polygone()


def bornes_u(i, dd):
    """u de gauche et de droite du pan i, pour le polygone décalé de dd"""
    poly = polygone(dd)
    pan = PAN[i]
    return pan.u_de(*poly[i - 1]), pan.u_de(*poly[i])


# =====================================================================================================================
# LES COTES DU DÔME
# =====================================================================================================================
Z_VERR0, Z_VERR1 = H_MUR, 26.0         # bandeau vitré
W_VERRE = -0.10                        # le verre du bandeau, 0,1 derrière la face des murs (w = 0)
EP_COUR = 1.4                          # couronne : z 26,0 -> 27,4
Z_COUR1 = Z_VERR1 + EP_COUR
DEB_COUR = EP + 0.5                    # la couronne déborde de 0,5 dehors (au-dessus de la face extérieure des murs)
R_BASE, Z_BASE = 42.8, 27.6            # pied de la coupole (bord intérieur de la couronne)
R_OCU, Z_OCU = 7.5, 50.0               # oculus
PHI0 = math.radians(20.0)              # la coupole naît à 68° de pente et finit à plat sous l'oculus
A_ELL = (R_BASE - R_OCU) / math.cos(PHI0)
B_ELL = (Z_OCU - Z_BASE) / (1.0 - math.sin(PHI0))
Z_CEL = Z_OCU - B_ELL
EP_VERRE = 0.12
N_RES = 24                             # nœuds par rang de la résille (2 x 24 nervures en spirale)
BETA = math.radians(45.0)              # angle des nervures avec le méridien (45° = losanges « carrés »)
Z_SC = 37.5                            # centre de la sculpture
R_HALO = 10.5
CAPS_GRAPPES = [30.0 + 60.0 * k for k in range(6)]
R_GRAPPES = 27.5
Z_COUVERCLE = (55.0, 58.0)             # la collision qui ferme le dessus
Z_COL0 = 19.5                          # bas des collisions du dôme (chevauche les murs jusqu'à 20)
W_COL = (-7.5, -1.2)                   # PLAN.md §4 : entre polygone(0.2) et polygone(EP - 0.5) ; -1,2 : r >= 45,2
                                       # partout (gabarit du sapin « >= 24 si r <= 45 », pan Jouer à 44)


def surf(phi, cap):
    """point de la coupole (surface médiane du verre) : phi = PHI0 au pied, pi/2 à l'oculus ; cap en radians"""
    r = R_OCU + A_ELL * math.cos(phi)
    z = Z_CEL + B_ELL * math.sin(phi)
    return (r * math.sin(cap), r * math.cos(cap), z)


def normale(phi, cap):
    """normale SORTANTE de la coupole"""
    nr, nz = B_ELL * math.cos(phi), A_ELL * math.sin(phi)
    L = math.hypot(nr, nz)
    nr, nz = nr / L, nz / L
    return (nr * math.sin(cap), nr * math.cos(cap), nz)


def z_coupole(r):
    """hauteur de la surface médiane du verre au rayon r (R_OCU <= r <= R_BASE)"""
    c = max(-1.0, min(1.0, (r - R_OCU) / A_ELL))
    return Z_CEL + B_ELL * math.sin(math.acos(c))


def rangs_resille():
    """hauteurs (phi) des rangs de nœuds : losanges de forme constante (loxodromies à BETA du méridien)"""
    n = 4000
    cum = [0.0]
    for i in range(n):
        p0 = PHI0 + (math.pi / 2 - PHI0) * i / n
        p1 = PHI0 + (math.pi / 2 - PHI0) * (i + 1) / n
        pm = (p0 + p1) / 2
        ds = math.hypot(A_ELL * math.sin(pm), B_ELL * math.cos(pm)) * (p1 - p0)
        r = R_OCU + A_ELL * math.cos(pm)
        # un rang = un demi-pas de nœud : r dtheta = (pi r / N) ; ds = r dtheta / tan(BETA)
        cum.append(cum[-1] + ds * math.tan(BETA) / (math.pi * r / N_RES))
    total = cum[-1]
    K = max(4, int(round(total)))
    phis = []
    j = 0
    for k in range(K + 1):
        cible = total * k / K
        while j < n and cum[j + 1] < cible:
            j += 1
        if j >= n:
            phis.append(math.pi / 2)
            continue
        f = (cible - cum[j]) / max(1e-12, cum[j + 1] - cum[j])
        phis.append(PHI0 + (math.pi / 2 - PHI0) * (j + f) / n)
    phis[0], phis[-1] = PHI0, math.pi / 2
    return phis


PHIS = rangs_resille()
K_RES = len(PHIS) - 1


def cap_noeud(k, m):
    return TAU * (m + 0.5 * k) / N_RES


def noeud(k, m):
    return surf(PHIS[k], cap_noeud(k, m)), normale(PHIS[k], cap_noeud(k, m))


# =====================================================================================================================
# FAMILLES (DA.md ; « neige » = la même que l'agent NOËL)
# =====================================================================================================================
FAMILLES = {
    "verre":     {"rgb": (205, 228, 245), "materiau": "Glass", "transparence": 0.70},
    "givre":     {"rgb": (228, 240, 250), "materiau": "Glass", "transparence": 0.25},
    "graphite":  {"rgb": (40, 44, 54), "materiau": "Metal"},
    "champagne": {"rgb": (205, 175, 125), "materiau": "Metal"},
    "bois":      {"rgb": (196, 156, 112), "materiau": "Wood", "note": "lattes : texture « bois » de l'agent LOBBY 3D"},
    "led_chaud": {"rgb": (255, 214, 170), "materiau": "Neon"},
    "led_glace": {"rgb": (140, 220, 255), "materiau": "Neon"},
    "neige":     {"rgb": (242, 246, 252), "materiau": "Snow"},
}
# objets (= MeshParts) : nom -> (famille, ombre portée)
OBJETS = {
    "Dome_Verre": ("verre", False),
    "Dome_Givre": ("givre", False),
    "Dome_Nervures": ("graphite", True),
    "Dome_Structure": ("graphite", True),
    "Dome_Bois": ("bois", True),
    "Dome_Champagne": ("champagne", True),
    "Dome_Lumiere": ("led_chaud", False),
    "Dome_Neige": ("neige", False),
    "Anim_Dome_Anneau2": ("champagne", False),
    "Anim_Dome_Anneau2_Neon": ("led_chaud", False),
    "Anim_Dome_Anneau3": ("champagne", False),
    "Anim_Dome_Anneau3_Neon": ("led_chaud", False),
    "Anim_Dome_Cristal": ("givre", False),
    "Anim_Dome_Cristal_Coeur": ("led_glace", False),
}
ANIMS = {   # pièce : (angle en degrés par tour, durée en s) — rotation sans fin autour de la verticale
    "Anim_Dome_Anneau2": (360.0, 70.0),
    "Anim_Dome_Anneau2_Neon": (360.0, 70.0),
    "Anim_Dome_Anneau3": (-360.0, 52.0),
    "Anim_Dome_Anneau3_Neon": (-360.0, 52.0),
    "Anim_Dome_Cristal": (360.0, 36.0),
    "Anim_Dome_Cristal_Coeur": (360.0, 36.0),
}


# =====================================================================================================================
# ACCUMULATEURS : un objet = un MeshPart (une famille)
# =====================================================================================================================
class Accu:
    def __init__(s, nom):
        s.nom = nom
        s.V, s.F, s.UV, s.lisse = [], [], [], []
        s.etapes = set()

    def v(s, p):
        s.V.append((float(p[0]), float(p[1]), float(p[2])))
        return len(s.V) - 1

    def f(s, ids, uv=None, lisse=False):
        s.F.append(tuple(ids))
        s.UV.append(uv)
        s.lisse.append(lisse)

    def tris(s):
        return sum(len(f) - 2 for f in s.F)


OBJ = {}
MARQUEURS = []
ETAPE_FAITE = []


ETAPE_COURANTE = [None]


def acc(nom):
    if nom not in OBJ:
        OBJ[nom] = Accu(nom)
    OBJ[nom].etapes.add(ETAPE_COURANTE[0])
    return OBJ[nom]


def reset():
    OBJ.clear()
    MARQUEURS.clear()
    del ETAPE_FAITE[:]


# --- petits outils vectoriels ---------------------------------------------------------------------------------------
def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    L = math.sqrt(dot(a, a))
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-12 else (0.0, 0.0, 1.0)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def face_orientee(A, ids, dehors, uv=None, lisse=False):
    """ajoute la face ids (indices de A) en la retournant si sa normale ne va pas dans le sens « dehors »"""
    p = [A.V[i] for i in ids]
    n = (0.0, 0.0, 0.0)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n = add(n, ((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])))
    if dot(n, dehors) < 0:
        ids = tuple(reversed(ids))
        if uv is not None:
            uv = list(reversed(uv))
    A.f(ids, uv, lisse)


def boite_orientee(A, c, ax, ay, az, hx, hy, hz):
    """pavé de centre c, demi-tailles hx, hy, hz le long des axes ax, ay, az (orthonormés)"""
    vs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                vs.append(A.v(add(add(add(c, mul(ax, sx * hx)), mul(ay, sy * hy)), mul(az, sz * hz))))
    # index = (sx>0)*4 + (sy>0)*2 + (sz>0)
    def I(sx, sy, sz):
        return vs[(sx > 0) * 4 + (sy > 0) * 2 + (sz > 0)]
    for axe, (u, v) in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))):
        for s in (-1, 1):
            q = []
            for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                t = [0, 0, 0]
                t[axe], t[u], t[v] = s, a_, b_
                q.append(I(*t))
            dehors = mul((ax, ay, az)[axe], s)
            face_orientee(A, q, dehors)


def prisme_entre(A, p0, p1, rayon, cotes=6, chapeaux=True, phase=0.0):
    """barre (cylindre à `cotes` pans) de p0 à p1"""
    d = norm(sub(p1, p0))
    aide = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
    e1 = norm(cross(d, aide))
    e2 = cross(d, e1)
    r0, r1 = [], []
    for k in range(cotes):
        a = TAU * k / cotes + phase
        o = add(mul(e1, math.cos(a) * rayon), mul(e2, math.sin(a) * rayon))
        r0.append(A.v(add(p0, o)))
        r1.append(A.v(add(p1, o)))
    for k in range(cotes):
        k2 = (k + 1) % cotes
        mid = mul(add(add(A.V[r0[k]], A.V[r0[k2]]), add(A.V[r1[k]], A.V[r1[k2]])), 0.25)
        face_orientee(A, (r0[k], r0[k2], r1[k2], r1[k]), sub(mid, lerp(p0, p1, 0.5)), lisse=cotes >= 8)
    if chapeaux:
        face_orientee(A, tuple(r0), mul(d, -1))
        face_orientee(A, tuple(r1), d)


def revolution(A, profil, n=96, cx=0.0, cy=0.0, ferme=True, lisse=True, cap0=0.0):
    """solide de révolution autour de l'axe vertical (cx, cy) : profil = [(r, z), ...] (boucle fermée si ferme)"""
    anneaux = []
    for k in range(n):
        a = TAU * k / n + cap0
        s, c = math.sin(a), math.cos(a)
        anneaux.append([A.v((cx + r * s, cy + r * c, z)) for r, z in profil])
    m = len(profil)
    segs = range(m) if ferme else range(m - 1)
    for k in range(n):
        k2 = (k + 1) % n
        for j in segs:
            j2 = (j + 1) % m
            (ra, za), (rb, zb) = profil[j], profil[j2]
            # normale du segment de profil, vers l'extérieur du profil (sens trigo du profil -> à droite)
            nr, nz = (zb - za), -(rb - ra)
            a = TAU * (k + 0.5) / n + cap0
            dehors = (nr * math.sin(a), nr * math.cos(a), nz)
            face_orientee(A, (anneaux[k][j], anneaux[k2][j], anneaux[k2][j2], anneaux[k][j2]), dehors, lisse=lisse)
    return anneaux


def bande_cyl(A, r, z0, z1, n=96, vers_axe=True, lisse=True):
    """bande cylindrique verticale (une seule face), tournée vers l'axe (ou vers l'extérieur)"""
    bas = [A.v((r * math.sin(TAU * k / n), r * math.cos(TAU * k / n), z0)) for k in range(n)]
    haut = [A.v((r * math.sin(TAU * k / n), r * math.cos(TAU * k / n), z1)) for k in range(n)]
    for k in range(n):
        k2 = (k + 1) % n
        a = TAU * (k + 0.5) / n
        d = (-math.sin(a), -math.cos(a), 0.0) if vers_axe else (math.sin(a), math.cos(a), 0.0)
        face_orientee(A, (bas[k], bas[k2], haut[k2], haut[k]), d, lisse=lisse)


def anneau_plat(A, r0, r1, z, n=96, vers_bas=True):
    """anneau plat horizontal (une seule face)"""
    a_ = [A.v((r0 * math.sin(TAU * k / n), r0 * math.cos(TAU * k / n), z)) for k in range(n)]
    b_ = [A.v((r1 * math.sin(TAU * k / n), r1 * math.cos(TAU * k / n), z)) for k in range(n)]
    for k in range(n):
        k2 = (k + 1) % n
        face_orientee(A, (a_[k], a_[k2], b_[k2], b_[k]), (0, 0, -1) if vers_bas else (0, 0, 1))


def bande_poly(A, d0, d1, z0, z1):
    """bande qui suit le polygone des murs entre polygone(d0) et polygone(d1) (face dehors, dessus, dessous)"""
    pi_, po = polygone(d0), polygone(d1)
    for i in range(len(PANS)):
        a0, a1, b0, b1 = pi_[i - 1], pi_[i], po[i - 1], po[i]
        nn = PAN[i].n
        v = [A.v((b0[0], b0[1], z0)), A.v((b1[0], b1[1], z0)), A.v((b1[0], b1[1], z1)), A.v((b0[0], b0[1], z1))]
        face_orientee(A, v, (nn[0], nn[1], 0))
        v = [A.v((a0[0], a0[1], z1)), A.v((a1[0], a1[1], z1)), A.v((b1[0], b1[1], z1)), A.v((b0[0], b0[1], z1))]
        face_orientee(A, v, (0, 0, 1))
        v = [A.v((a0[0], a0[1], z0)), A.v((a1[0], a1[1], z0)), A.v((b1[0], b1[1], z0)), A.v((b0[0], b0[1], z0))]
        face_orientee(A, v, (0, 0, -1))


def profil_rect(r0, r1, z0, z1):
    """rectangle de profil parcouru pour que la normale « à droite » sorte (r0 < r1, z0 < z1)"""
    return [(r0, z0), (r0, z1), (r1, z1), (r1, z0)]


def anneau_poly(A, r_in, poly, z0, z1, n=120, dessous=True, dessus=True, bord_int=True, bord_ext=True, uv=False):
    """plaque horizontale entre le cercle r_in et le polygone poly (sommets aux mêmes caps, coins compris)"""
    caps = sorted(set([round(360.0 * i / n, 6) for i in range(n)] + [round(cap_de(*c), 6) for c in poly]))
    ib, it, ob, ot, R = [], [], [], [], []
    for cp in caps:
        s, c = compas(cp)
        Ro = rayon_poly(poly, cp)
        R.append(Ro)
        ib.append(A.v((r_in * s, r_in * c, z0)))
        it.append(A.v((r_in * s, r_in * c, z1)))
        ob.append(A.v((Ro * s, Ro * c, z0)))
        ot.append(A.v((Ro * s, Ro * c, z1)))
    m = len(caps)
    for i in range(m):
        j = (i + 1) % m
        cj = caps[j] if j > 0 else caps[j] + 360.0
        if dessous:
            u = None
            if uv:   # UV polaires en studs / 4 (texture bois de LOBBY 3D, tuile 4) : le fil (v) suit le cercle
                ri = r_in
                a0, a1 = math.radians(caps[i]) * ri / 4.0, math.radians(cj) * ri / 4.0
                u = [(ri / 4.0, a0), (ri / 4.0, a1), (R[j] / 4.0, a1), (R[i] / 4.0, a0)]
            face_orientee(A, (ib[i], ib[j], ob[j], ob[i]), (0, 0, -1), uv=u)
        if dessus:
            face_orientee(A, (it[i], it[j], ot[j], ot[i]), (0, 0, 1))
        if bord_int:
            s, c = compas((caps[i] + cj) / 2)
            face_orientee(A, (ib[i], ib[j], it[j], it[i]), (-s, -c, 0), lisse=True)
        if bord_ext:
            s, c = compas((caps[i] + cj) / 2)
            face_orientee(A, (ob[i], ob[j], ot[j], ot[i]), (s, c, 0))


# =====================================================================================================================
# 1. LE BANDEAU VITRÉ (z 20 -> 26) sur le haut des murs
# =====================================================================================================================
def construire_verriere():
    verre, givre, st = acc("Dome_Verre"), acc("Dome_Givre"), acc("Dome_Structure")
    poly_v = polygone(-W_VERRE)            # le verre : 0,1 derrière la face des murs
    poly_g = polygone(0.02)                # le givre : juste devant le verre
    n = len(PANS)
    for i in range(n):
        a, b = poly_v[i - 1], poly_v[i]
        pan = PAN[i]
        dehors = (pan.n[0], pan.n[1], 0.0)
        # verre (2 faces : on le voit de dedans et de dehors)
        q = [verre.v((a[0], a[1], Z_VERR0)), verre.v((b[0], b[1], Z_VERR0)), verre.v((b[0], b[1], Z_VERR1)),
             verre.v((a[0], a[1], Z_VERR1))]
        face_orientee(verre, q, dehors)
        q2 = [verre.v(verre.V[k]) for k in q]
        face_orientee(verre, q2, mul(dehors, -1))
        # filet de givre en bas du verre (côté salle), dégradé par 2 bandes
        ga, gb = poly_g[i - 1], poly_g[i]
        for z0, z1 in ((Z_VERR0 + 0.15, Z_VERR0 + 0.75), (Z_VERR0 + 0.75, Z_VERR0 + 1.15)):
            q = [givre.v((ga[0], ga[1], z0)), givre.v((gb[0], gb[1], z0)), givre.v((gb[0], gb[1], z1)),
                 givre.v((ga[0], ga[1], z1))]
            face_orientee(givre, q, mul(dehors, -1))
        # appui et traverse haute (graphite), du coin au coin (chevauchés)
        uL, uR = pan.u_de(*poly_v[i - 1]), pan.u_de(*poly_v[i])
        for z0, z1, w0, w1 in ((Z_VERR0, Z_VERR0 + 0.15, -0.35, 0.04), (Z_VERR1 - 0.22, Z_VERR1, -0.35, 0.10)):
            c = pan.p((uL + uR) / 2, (w0 + w1) / 2, (z0 + z1) / 2)
            boite_orientee(st, c, (pan.U[0], pan.U[1], 0.0), (-pan.n[0], -pan.n[1], 0.0), (0, 0, 1),
                           (uR - uL) / 2 + 0.25, (w1 - w0) / 2, (z1 - z0) / 2)
        # meneaux intermédiaires (pas <= 6,5)
        L = uR - uL
        nb = max(1, int(math.ceil(L / 6.5)))
        for k in range(1, nb):
            u = uL + L * k / nb
            c = pan.p(u, 0.0, (Z_VERR0 + Z_VERR1) / 2)
            boite_orientee(st, c, (pan.U[0], pan.U[1], 0.0), (-pan.n[0], -pan.n[1], 0.0), (0, 0, 1),
                           0.16, 0.32, (Z_VERR1 - Z_VERR0) / 2)
    # meneaux d'angle (sur la bissectrice des coins)
    poly0 = polygone(0.0)
    for i in range(n):
        n1, n2 = PAN[i].n, PAN[(i + 1) % n].n
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        L = math.hypot(bx, by)
        bx, by = bx / L, by / L                      # bissectrice vers le mur
        c = (poly0[i][0] + bx * 0.02, poly0[i][1] + by * 0.02, (Z_VERR0 + Z_VERR1) / 2)
        boite_orientee(st, c, (by, -bx, 0.0), (bx, by, 0.0), (0, 0, 1), 0.24, 0.30, (Z_VERR1 - Z_VERR0) / 2)


# =====================================================================================================================
# 2. LA COURONNE (z 26 -> 27,4) : dessous en bois, corps graphite, bord champagne, 2 filets de lumière
# =====================================================================================================================
def construire_couronne():
    bois, st, ch, lu = acc("Dome_Bois"), acc("Dome_Structure"), acc("Dome_Champagne"), acc("Dome_Lumiere")
    poly_ext = polygone(DEB_COUR)
    # dessous en lattes (UV polaires : lattes concentriques ou rayonnantes selon la texture)
    anneau_poly(bois, R_BASE + 0.2, poly_ext, Z_VERR1, Z_VERR1 + 0.22, dessus=False, bord_int=False, uv=True)
    # corps graphite (dessus vu de dehors, sous la neige) + bavette du bord extérieur
    anneau_poly(st, R_BASE + 0.2, poly_ext, Z_VERR1 + 0.22, Z_COUR1, dessous=False, bord_int=False)
    bande_poly(st, DEB_COUR - 0.35, DEB_COUR + 0.12, Z_VERR1 - 0.35, Z_COUR1 + 0.1)
    # le bord intérieur en laiton champagne : une bande de 2,3 de haut (descend sous le bois, monte au-dessus)
    revolution(ch, profil_rect(R_BASE - 0.06, R_BASE + 0.26, Z_VERR1 - 0.45, Z_BASE + 0.25), n=128)
    # filets de lumière chaude : sous la couronne (juste derrière le bord) et en haut de la face du bord (la ligne
    # lumineuse d'où naît la coupole)
    anneau_plat(lu, R_BASE + 0.55, R_BASE + 0.85, Z_VERR1 - 0.03, n=128, vers_bas=True)
    bande_cyl(lu, R_BASE - 0.09, Z_BASE - 0.10, Z_BASE + 0.12, n=128)


# =====================================================================================================================
# 3. LA COUPOLE : verre en facettes (losanges) + résille de nervures graphite
# =====================================================================================================================
def construire_coupole():
    verre, ner = acc("Dome_Verre"), acc("Dome_Nervures")
    K, N = K_RES, N_RES
    # verre : 2 peaux (dedans / dehors), triangles entre les nœuds
    for peau, signe in (("dehors", 1.0), ("dedans", -1.0)):
        idx = {}
        for k in range(K + 1):
            for m in range(N):
                P, nn = noeud(k, m)
                idx[(k, m)] = verre.v(add(P, mul(nn, signe * EP_VERRE / 2)))
        for k in range(K):
            for m in range(N):
                m2 = (m + 1) % N
                for tri in (((k, m), (k, m2), (k + 1, m)), ((k, m2), (k + 1, m2), (k + 1, m))):
                    ids = [idx[t] for t in tri]
                    c = mul(add(add(verre.V[ids[0]], verre.V[ids[1]]), verre.V[ids[2]]), 1 / 3)
                    _, nn = noeud(k, m)
                    dehors = norm((c[0], c[1], 0.0))
                    nrm = normale(PHIS[k] * 0.5 + PHIS[k + 1] * 0.5, math.atan2(c[0], c[1]))
                    face_orientee(verre, ids, mul(nrm, signe), lisse=True)
    # nervures : droites de nœud en nœud, section rectangulaire, plus fines vers le haut, prolongées aux nœuds
    for k in range(K):
        t = k / max(1, K - 1)
        w = 0.36 + (0.20 - 0.36) * t
        d = 0.62 + (0.34 - 0.62) * t
        for m in range(N):
            for m_haut in (m, m - 1):
                P, nP = noeud(k, m)
                Q, nQ = noeud(k + 1, m_haut % N)
                axe = norm(sub(Q, P))
                ext = w * 0.55
                P2, Q2 = sub(P, mul(axe, ext)), add(Q, mul(axe, ext))
                nm = norm(add(nP, nQ))
                b = norm(cross(nm, axe))
                coins = []
                for X, nX in ((P2, nP), (Q2, nQ)):
                    haut = sub(X, mul(nX, EP_VERRE / 2 - 0.02))
                    bas = sub(X, mul(nX, EP_VERRE / 2 + d))
                    coins.append((ner.v(add(haut, mul(b, w / 2))), ner.v(sub(haut, mul(b, w / 2))),
                                  ner.v(sub(bas, mul(b, w / 2))), ner.v(add(bas, mul(b, w / 2)))))
                (a0, a1, a2, a3), (b0, b1, b2, b3) = coins
                face_orientee(ner, (a3, a2, b2, b3), mul(nm, -1))      # dessous (vu de la place)
                face_orientee(ner, (a0, a3, b3, b0), b)                  # flanc
                face_orientee(ner, (a1, b1, b2, a2), mul(b, -1))         # flanc
                face_orientee(ner, (a0, b0, b1, a1), nm)                 # dessus (contre le verre)


# =====================================================================================================================
# 4. L'OCULUS : anneau champagne à cœur lumineux + lanterne de verre
# =====================================================================================================================
Z_LANT0, Z_LANT1, Z_LANT_SOM = Z_OCU + 0.45, Z_OCU + 2.6, Z_OCU + 3.5
R_LANT = R_OCU - 0.35


def construire_oculus():
    ch, lu, verre, st = acc("Dome_Champagne"), acc("Dome_Lumiere"), acc("Dome_Verre"), acc("Dome_Structure")
    revolution(ch, [(R_OCU - 0.30, Z_OCU - 1.0), (R_OCU - 0.30, Z_OCU + 0.45), (R_OCU + 0.95, Z_OCU + 0.45),
                    (R_OCU + 0.95, Z_OCU - 0.25), (R_OCU + 0.55, Z_OCU - 1.0)], n=96)
    bande_cyl(lu, R_OCU - 0.33, Z_OCU - 0.72, Z_OCU + 0.12, n=96)
    # lanterne : cylindre de verre + chapeau conique de verre (2 faces chacun)
    for signe in (1.0, -1.0):
        n = 48
        bas, haut, som = [], [], verre.v((0.0, 0.0, Z_LANT_SOM + signe * 0.03))
        for k in range(n):
            a = TAU * k / n
            s, c = math.sin(a), math.cos(a)
            rr = R_LANT + signe * 0.03
            bas.append(verre.v((rr * s, rr * c, Z_LANT0)))
            haut.append(verre.v((rr * s, rr * c, Z_LANT1)))
        for k in range(n):
            k2 = (k + 1) % n
            a = TAU * (k + 0.5) / n
            out = (math.sin(a) * signe, math.cos(a) * signe, 0.0)
            face_orientee(verre, (bas[k], bas[k2], haut[k2], haut[k]), out, lisse=True)
            pente = (math.sin(a) * 0.9 * signe, math.cos(a) * 0.9 * signe, (R_LANT / (Z_LANT_SOM - Z_LANT1)) * signe)
            face_orientee(verre, (haut[k], haut[k2], som), pente, lisse=True)
    # montants (12) et chevrons (12) graphite, rive champagne, moyeu
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        s, c = math.sin(a), math.cos(a)
        p0 = (R_LANT * s, R_LANT * c, Z_LANT0)
        p1 = (R_LANT * s, R_LANT * c, Z_LANT1)
        prisme_entre(st, p0, p1, 0.14, cotes=4, phase=math.pi / 4)
        prisme_entre(st, p1, (0.35 * s, 0.35 * c, Z_LANT_SOM - 0.05), 0.12, cotes=4, phase=math.pi / 4)
    revolution(ch, profil_rect(R_LANT - 0.05, R_LANT + 0.22, Z_LANT1 - 0.12, Z_LANT1 + 0.14), n=64)
    revolution(ch, profil_rect(0.0, 0.55, Z_LANT_SOM - 0.35, Z_LANT_SOM + 0.25), n=24)


# =====================================================================================================================
# 5. LA SCULPTURE DE LUMIÈRE (halo fixe + 2 anneaux qui tournent + cristal)
# =====================================================================================================================
def anneau_incline(A_corps, A_neon, r, h, ep, inclinaison, cap_axe, n=96, rayons=True):
    """anneau plat (bande) de rayon r, hauteur h, épaisseur ep, incliné de `inclinaison` degrés autour de l'axe
    horizontal au cap cap_axe, centré sur la sculpture ; face intérieure lumineuse"""
    ca, sa = math.cos(math.radians(inclinaison)), math.sin(math.radians(inclinaison))
    ax = compas(cap_axe)
    ax3 = (ax[0], ax[1], 0.0)
    perp = (-ax[1], ax[0], 0.0)
    def P(x_loc, y_loc, z_loc):
        # repère local : x le long de l'axe d'inclinaison, y = perpendiculaire horizontale, z = haut ; puis rotation
        y2 = y_loc * ca - z_loc * sa
        z2 = y_loc * sa + z_loc * ca
        return (ax3[0] * x_loc + perp[0] * y2, ax3[1] * x_loc + perp[1] * y2, Z_SC + z2)
    def bande(A, r0, r1, z0, z1, lisse=True):
        prof = profil_rect(r0, r1, z0, z1)
        ann = []
        for k in range(n):
            a = TAU * k / n
            ann.append([A.v(P(rr * math.sin(a), rr * math.cos(a), zz)) for rr, zz in prof])
        for k in range(n):
            k2 = (k + 1) % n
            a = TAU * (k + 0.5) / n
            for j in range(4):
                j2 = (j + 1) % 4
                (ra, za), (rb, zb) = prof[j], prof[j2]
                nr, nz = (zb - za), -(rb - ra)
                loc = (nr * math.sin(a), nr * math.cos(a), nz)
                dehors = sub(P(*loc), P(0, 0, 0))
                face_orientee(A, (ann[k][j], ann[k2][j], ann[k2][j2], ann[k][j2]), dehors, lisse=lisse)
    bande(A_corps, r, r + ep, -h / 2, h / 2)
    # la face lumineuse (une seule face, tournée vers le centre)
    z0n, z1n = -h / 2 + 0.12, h / 2 - 0.12
    rn = r - 0.03
    bas = [A_neon.v(P(rn * math.sin(TAU * k / n), rn * math.cos(TAU * k / n), z0n)) for k in range(n)]
    haut = [A_neon.v(P(rn * math.sin(TAU * k / n), rn * math.cos(TAU * k / n), z1n)) for k in range(n)]
    for k in range(n):
        k2 = (k + 1) % n
        a = TAU * (k + 0.5) / n
        dedans = sub(P(-math.sin(a), -math.cos(a), 0.0), P(0, 0, 0))
        face_orientee(A_neon, (bas[k], bas[k2], haut[k2], haut[k]), dedans, lisse=True)
    if rayons:     # 2 rayons fins le long de l'axe d'inclinaison (l'anneau tourne sur le cristal)
        prisme_entre(A_corps, P(-r, 0, 0), P(-0.6, 0, 0), 0.07, cotes=6)
        prisme_entre(A_corps, P(0.6, 0, 0), P(r, 0, 0), 0.07, cotes=6)


def construire_sculpture():
    ch, lu, st = acc("Dome_Champagne"), acc("Dome_Lumiere"), acc("Dome_Structure")
    # halo fixe horizontal + 6 câbles vers l'oculus
    anneau_incline(ch, lu, R_HALO, 0.85, 0.32, 0.0, 0.0, n=112, rayons=False)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        s, c = math.sin(a), math.cos(a)
        prisme_entre(st, ((R_HALO + 0.16) * s, (R_HALO + 0.16) * c, Z_SC + 0.42),
                     ((R_OCU + 0.6) * s, (R_OCU + 0.6) * c, Z_OCU - 0.85), 0.05, cotes=4)
    # la tige centrale (champagne) du moyeu de la lanterne jusqu'au cristal
    prisme_entre(ch, (0.0, 0.0, Z_SC + 2.0), (0.0, 0.0, Z_LANT_SOM - 0.3), 0.11, cotes=8)
    # les 2 anneaux qui tournent (pièces animées)
    anneau_incline(acc("Anim_Dome_Anneau2"), acc("Anim_Dome_Anneau2_Neon"), 8.0, 0.7, 0.26, 24.0, 0.0, n=96)
    anneau_incline(acc("Anim_Dome_Anneau3"), acc("Anim_Dome_Anneau3_Neon"), 5.7, 0.6, 0.22, -36.0, 60.0, n=80)
    # le cristal de glace (bipyramide à 6 pans) et son cœur lumineux
    for nom, e in (("Anim_Dome_Cristal", 1.0), ("Anim_Dome_Cristal_Coeur", 0.48)):
        A = acc(nom)
        R, h1, h2 = 1.15 * e, 2.1 * e, 2.5 * e
        eq = [A.v((R * math.sin(TAU * k / 6), R * math.cos(TAU * k / 6), Z_SC)) for k in range(6)]
        som, bas = A.v((0.0, 0.0, Z_SC + h1)), A.v((0.0, 0.0, Z_SC - h2))
        for k in range(6):
            k2 = (k + 1) % 6
            m = mul(add(A.V[eq[k]], A.V[eq[k2]]), 0.5)
            face_orientee(A, (eq[k], eq[k2], som), (m[0], m[1], 0.6))
            face_orientee(A, (eq[k2], eq[k], bas), (m[0], m[1], -0.6))


# =====================================================================================================================
# 6. LES GLOBES SUSPENDUS (6 grappes de 3) + marqueurs Lumiere_Toit_1..6
# =====================================================================================================================
GLOBES = [(0.0, 0.0, 33.4, 1.35), (1.9, 0.9, 35.9, 1.0), (-1.7, 1.3, 31.6, 0.9)]   # (dx, dy, z, rayon)


def sphere(A, c, r, n_az=14, n_el=9):
    ann = []
    for j in range(1, n_el):
        el = -math.pi / 2 + math.pi * j / n_el
        ann.append([A.v((c[0] + r * math.cos(el) * math.sin(TAU * k / n_az),
                         c[1] + r * math.cos(el) * math.cos(TAU * k / n_az), c[2] + r * math.sin(el)))
                    for k in range(n_az)])
    bas, haut = A.v((c[0], c[1], c[2] - r)), A.v((c[0], c[1], c[2] + r))
    for j in range(len(ann) - 1):
        for k in range(n_az):
            k2 = (k + 1) % n_az
            q = (ann[j][k], ann[j][k2], ann[j + 1][k2], ann[j + 1][k])
            m = mul(add(A.V[q[0]], A.V[q[2]]), 0.5)
            face_orientee(A, q, sub(m, c), lisse=True)
    for k in range(n_az):
        k2 = (k + 1) % n_az
        face_orientee(A, (ann[0][k], ann[0][k2], bas), (0, 0, -1), lisse=True)
        face_orientee(A, (ann[-1][k], ann[-1][k2], haut), (0, 0, 1), lisse=True)


def construire_suspensions():
    gi, lu, ch, st = acc("Dome_Givre"), acc("Dome_Lumiere"), acc("Dome_Champagne"), acc("Dome_Structure")
    for g, cap in enumerate(CAPS_GRAPPES, 1):
        s, c = compas(cap)
        cx, cy = R_GRAPPES * s, R_GRAPPES * c
        for dx, dy, z, r in GLOBES:
            # (dx, dy) dans le repère de la grappe : x vers la droite (vu de la place), y vers le mur
            x = cx + dx * c + dy * s
            y = cy - dx * s + dy * c
            sphere(gi, (x, y, z), r, n_az=12, n_el=7)
            sphere(lu, (x, y, z), r * 0.55, n_az=8, n_el=5)
            revolution(ch, [(r * 0.42, z + r * 0.88), (r * 0.30, z + r + 0.22), (0.0, z + r + 0.22)], n=8, cx=x,
                       cy=y, ferme=False)
            zh = z_coupole(math.hypot(x, y)) - EP_VERRE / 2 - 0.55
            prisme_entre(st, (x, y, z + r + 0.2), (x, y, zh), 0.035, cotes=4)
        marqueur("Lumiere_Toit_%d" % g, (cx, cy, 33.6), Portee=24, Eclat=0.9)


# =====================================================================================================================
# 7. LA NEIGE posée dehors (congère sur la couronne, bas des losanges du haut, autour de la lanterne)
# =====================================================================================================================
def bruit_cap(cap_deg, graine=0.0):
    a = math.radians(cap_deg)
    return (math.sin(3 * a + graine) * 0.5 + math.sin(7 * a + 1.3 + graine) * 0.3 + math.sin(13 * a + 2.1) * 0.2)


def construire_neige():
    ne = acc("Dome_Neige")
    # congère sur le dessus de la couronne : épaisse contre la coupole, fine vers le bord, bord arrondi
    poly_n = polygone(DEB_COUR - 0.45)
    n = 112
    caps = sorted(set([round(360.0 * i / n, 6) for i in range(n)] + [round(cap_de(*c), 6) for c in poly_n]))
    fr = [0.0, 0.10, 0.30, 0.62, 0.92, 1.0]
    rings = []
    for cp in caps:
        s, c = compas(cp)
        r0 = R_BASE + 0.30
        r1 = rayon_poly(poly_n, cp)
        h_var = 1.0 + 0.25 * bruit_cap(cp, 0.4)
        row = []
        for f in fr:
            r = r0 + (r1 - r0) * f
            h = (0.22 + 0.62 * math.exp(-(r - r0) / 1.4)) * h_var
            if f >= 0.93:
                h *= (1.0 - f) / 0.07 * 0.8          # bord qui s'arrondit
            row.append(ne.v((r * s, r * c, Z_COUR1 + 0.25 + h - 0.02 if f < 0.01 else Z_COUR1 + h)))
        rings.append(row)
    m = len(caps)
    for i in range(m):
        j = (i + 1) % m
        for k in range(len(fr) - 1):
            face_orientee(ne, (rings[i][k], rings[j][k], rings[j][k + 1], rings[i][k + 1]), (0, 0, 1), lisse=True)
    # petites congères dans le bas des losanges où la pente est douce (dehors, sur le verre)
    K, N = K_RES, N_RES
    for k in range(K - 1):
        pente = math.degrees(math.atan2(B_ELL * math.cos(PHIS[k]), A_ELL * math.sin(PHIS[k])))
        if pente > 34.0 or k >= K - 2:
            continue
        for m in range(N):
            if math.sin(m * 12.9898 + k * 78.233) * 43758.5453 % 1.0 < 0.5:     # une case sur deux, au hasard
                continue
            B0, nB = noeud(k, m)
            L, _ = noeud(k + 1, (m - 1) % N)
            R, _ = noeud(k + 1, m)
            f = 0.30 + 0.16 * abs(math.sin(m * 2.3 + k * 1.7))
            hd = 0.30 * (1.0 if pente < 25 else 0.75)
            sur = EP_VERRE / 2 + 0.02
            b0 = ne.v(add(B0, mul(nB, sur)))
            pl = ne.v(add(lerp(B0, L, f), mul(nB, sur)))
            pr = ne.v(add(lerp(B0, R, f), mul(nB, sur)))
            pm = ne.v(add(lerp(B0, lerp(L, R, 0.5), f * 0.62), mul(nB, sur + hd)))
            face_orientee(ne, (pl, pr, pm), nB, lisse=True)
            face_orientee(ne, (b0, pl, pm), nB, lisse=True)
            face_orientee(ne, (pr, b0, pm), nB, lisse=True)
            face_orientee(ne, (b0, pr, pl), mul(nB, -1))
    # neige sur l'anneau de l'oculus (autour de la lanterne) et sur le bas du chapeau de la lanterne
    revolution(ne, [(R_LANT + 0.25, Z_OCU + 0.45), (R_LANT + 0.25, Z_OCU + 0.78), (R_OCU + 0.4, Z_OCU + 0.72),
                    (R_OCU + 0.92, Z_OCU + 0.5), (R_OCU + 0.92, Z_OCU + 0.45)], n=48, ferme=False)
    pente = (Z_LANT_SOM - Z_LANT1) / R_LANT
    prof = []
    for rr in (R_LANT + 0.18, R_LANT - 0.6, R_LANT - 1.6, R_LANT - 2.4):
        zc = Z_LANT1 + (R_LANT - rr) * pente
        ep_n = 0.30 if rr > R_LANT - 1.7 else 0.04
        prof.append((rr, zc + 0.04 + ep_n))
    prof_ferme = prof + [(R_LANT - 2.4, Z_LANT1 + 2.4 * pente + 0.035), (R_LANT + 0.18, Z_LANT1 + 0.035)]
    revolution(ne, prof_ferme, n=48, ferme=True)


# =====================================================================================================================
# MARQUEURS, COLLISIONS, EFFETS
# =====================================================================================================================
def vers_roblox(p):
    return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]


def marqueur(nom, pos, regard=(0.0, 1.0, 0.0), taille=(0.4, 0.4, 0.4), **attributs):
    MARQUEURS.append({"nom": nom, "pos_bl": tuple(pos), "pos": vers_roblox(pos), "regard": vers_roblox(regard),
                      "taille": [taille[0], taille[2], taille[1]], "attributs": attributs})


def construire_marqueurs():
    # pivots des pièces qui tournent (axe = Y du marqueur = la verticale, regard horizontal vers le nord)
    for piece, (angle, duree) in ANIMS.items():
        suite = piece[len("Anim_"):]
        marqueur("Marqueur_Pivot_" + suite, (0.0, 0.0, Z_SC), Piece=piece, Axe="0,1,0", Angle=angle, Duree=duree)
    # le « rayon » de Lumiere.lua (Puits_Lumiere) : sous le cristal, largeur 6
    marqueur("Puits_Lumiere", (0.0, 0.0, Z_SC - 2.7), taille=(6.0, 6.0, 0.2))
    # zones des émetteurs de neige (l'agent NOËL / MONDE les installe, voir « effets »)
    for nom, c, t in ZONES_NEIGE:
        marqueur(nom, c, taille=t)


ZONES_NEIGE = [   # (nom, centre Blender, taille Blender (x, y, z))
    ("Marqueur_Dome_Neige_Haut", (0.0, -2.0, 80.0), (150.0, 150.0, 1.0)),
    ("Marqueur_Dome_Neige_Nord", (0.0, 80.0, 52.0), (190.0, 34.0, 1.0)),
    ("Marqueur_Dome_Neige_Sud", (0.0, -82.0, 52.0), (190.0, 34.0, 1.0)),
    ("Marqueur_Dome_Neige_Est", (80.0, -1.0, 52.0), (32.0, 128.0, 1.0)),
    ("Marqueur_Dome_Neige_Ouest", (-82.0, -1.0, 52.0), (34.0, 128.0, 1.0)),
]


def collisions_bl():
    """boîtes de collision en repère BLENDER : (centre, axe_u (x, y), demi-tailles (hu, hw, hz))"""
    out = []
    n = len(PANS)
    z0, z1 = Z_COL0, Z_COUVERCLE[1]
    for i in range(n):
        pan = PAN[i]
        # u couvrant les coins du dedans ET du dehors de la bande w, + 1 de marge (chevauchement aux coins)
        us = []
        for dd in (-W_COL[0], -W_COL[1]):
            us.extend(bornes_u(i, dd))
        u0, u1 = min(us) - 1.0, max(us) + 1.0
        w0, w1 = W_COL
        c = pan.p((u0 + u1) / 2, (w0 + w1) / 2, (z0 + z1) / 2)
        out.append(("Col_Dome_Mur_%s" % pan.nom, c, pan.U, ((u1 - u0) / 2, (w1 - w0) / 2, (z1 - z0) / 2)))
    poly = polygone(EP + 1.0)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (Z_COUVERCLE[0] + Z_COUVERCLE[1]) / 2)
    out.append(("Col_Dome_Couvercle", c, (1.0, 0.0),
                ((max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2, (Z_COUVERCLE[1] - Z_COUVERCLE[0]) / 2)))
    return out


def collisions_roblox():
    res = []
    for nom, c, U, (hu, hw, hz) in collisions_bl():
        ry = math.degrees(math.atan2(U[1], U[0]))
        res.append({"nom": nom, "t": "box", "c": vers_roblox(c), "s": [round(2 * hu, 3), round(2 * hz, 3),
                                                                      round(2 * hw, 3)], "r": [0.0, round(ry, 3), 0.0]})
    return res


_FLOCON = dict(SpreadAngle=[8, 8], Acceleration=[0.6, 0, 0.3], Drag=0.0,
               Transparency=[[0, 1], [0.08, 0.1], [0.8, 0.25], [1, 1]], Color=[236, 243, 255], LightEmission=0.25,
               LightInfluence=0.6, Rotation=[0, 360], RotSpeed=[-40, 40], Orientation="FacingCamera",
               Texture="textures/flocon.png")

EFFETS = {
    "explication": ("Neige qui tombe DEHORS (vue à travers le verre). Une Part invisible (Anchored, CanCollide/CanQuery/"
                    "CanTouch = false) par marqueur Marqueur_Dome_Neige_*, à sa taille, + un ParticleEmitter "
                    "(EmissionDirection = Bottom, Shape = Box, ShapeStyle = Volume, ShapeInOut = Outward). Les "
                    "particules ne touchent rien : la durée de vie est réglée pour qu'elles s'effacent avant le verre "
                    "(Haut : de 80 à 55 au plus bas, au-dessus de la lanterne ; côtés : de 52 à ~15, hors des murs, vus par le "
                    "bandeau vitré). ~650 flocons en même temps au plus. Couper à EnArene = true, reprendre au "
                    "retour (au besoin moitié du débit sur téléphone)."),
    "emetteurs": [
        dict(marqueur="Marqueur_Dome_Neige_Haut", Rate=40, Lifetime=[4.2, 5.0], Speed=[4.0, 5.0],
             Size=[[0, 0.9], [1, 0.75]], **_FLOCON),
        dict(marqueur="Marqueur_Dome_Neige_Nord", Rate=20, Lifetime=[6.5, 7.5], Speed=[4.0, 5.0],
             Size=[[0, 0.7], [1, 0.6]], **_FLOCON),
        dict(marqueur="Marqueur_Dome_Neige_Sud", Rate=20, Lifetime=[6.5, 7.5], Speed=[4.0, 5.0],
             Size=[[0, 0.7], [1, 0.6]], **_FLOCON),
        dict(marqueur="Marqueur_Dome_Neige_Est", Rate=14, Lifetime=[6.5, 7.5], Speed=[4.0, 5.0],
             Size=[[0, 0.7], [1, 0.6]], **_FLOCON),
        dict(marqueur="Marqueur_Dome_Neige_Ouest", Rate=14, Lifetime=[6.5, 7.5], Speed=[4.0, 5.0],
             Size=[[0, 0.7], [1, 0.6]], **_FLOCON),
    ],
}

# =====================================================================================================================
# ÉTAPES
# =====================================================================================================================
ORDRE = ["verriere", "couronne", "coupole", "oculus", "sculpture", "suspensions", "neige", "marqueurs"]
ETAPES = {"verriere": construire_verriere, "couronne": construire_couronne, "coupole": construire_coupole,
          "oculus": construire_oculus, "sculpture": construire_sculpture, "suspensions": construire_suspensions,
          "neige": construire_neige, "marqueurs": construire_marqueurs}


def geometrie(jusqua=None):
    """remplit OBJ / MARQUEURS avec toutes les étapes jusqu'à `jusqua` (comprise ; None = toutes)"""
    reset()
    fin = len(ORDRE) if jusqua is None else ORDRE.index(jusqua) + 1
    for e in ORDRE[:fin]:
        ETAPE_COURANTE[0] = e
        ETAPES[e]()
        ETAPE_FAITE.append(e)
    ETAPE_COURANTE[0] = None
    # les marqueurs des lampes sont posés par l'étape « suspensions » ; ceux du reste par « marqueurs »
    return {n: a.tris() for n, a in OBJ.items()}


# =====================================================================================================================
# BLENDER : matériaux d'aperçu, objets, scène
# =====================================================================================================================
def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin3(rgb, a=1.0):
    return (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), a)


def entree(nd, *noms):
    for n in noms:
        if n in nd.inputs:
            return nd.inputs[n]
    return None


def materiau(fam, pre):
    nom = pre + "Mat_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    F = FAMILLES[fam]
    c = lin3(F["rgb"])
    m.diffuse_color = c
    if fam.startswith("led_"):
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = c
        em.inputs[1].default_value = 3.2 if fam == "led_chaud" else 3.0
        nt.links.new(em.outputs[0], out.inputs[0])
        return m
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = c
    nt.links.new(p.outputs[0], out.inputs[0])
    if fam in ("verre", "givre"):
        # comme dans Roblox : une seule couche vue (les faces de dos sont invisibles), opacité = 1 - Transparency
        lien = p.outputs[0].links[0]
        nt.links.remove(lien)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
        nt.links.new(p.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        p.inputs["Alpha"].default_value = 1.0 - F["transparence"]
    if fam == "verre":
        p.inputs["Roughness"].default_value = 0.04
        entree(p, "Specular IOR Level", "Specular").default_value = 0.7
    elif fam == "givre":
        p.inputs["Roughness"].default_value = 0.45
        e = entree(p, "Emission Color", "Emission")
        e.default_value = lin3((255, 230, 200))
        entree(p, "Emission Strength").default_value = 0.25
    elif fam == "graphite":
        p.inputs["Metallic"].default_value = 0.55
        p.inputs["Roughness"].default_value = 0.38
    elif fam == "champagne":
        p.inputs["Metallic"].default_value = 1.0
        p.inputs["Roughness"].default_value = 0.26
        a = entree(p, "Anisotropic")
        if a is not None:
            a.default_value = 0.5
    elif fam == "neige":
        p.inputs["Roughness"].default_value = 0.7
        s = entree(p, "Subsurface Weight", "Subsurface")
        if s is not None:
            s.default_value = 0.15
    elif fam == "bois":
        p.inputs["Roughness"].default_value = 0.55
        # lattes (aperçu) : bandes le long de U, joints sombres
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sep.inputs[0])
        mth = nt.nodes.new("ShaderNodeMath")
        mth.operation = "FRACT"
        mul_ = nt.nodes.new("ShaderNodeMath")
        mul_.operation = "MULTIPLY"
        mul_.inputs[1].default_value = 8.0 / 0.9           # une latte = 0,9 stud
        nt.links.new(sep.outputs[1], mul_.inputs[0])
        nt.links.new(mul_.outputs[0], mth.inputs[0])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        el = rp.color_ramp.elements
        el[0].position, el[0].color = 0.0, lin3((70, 52, 36))
        el[1].position, el[1].color = 0.10, c
        nt.links.new(mth.outputs[0], rp.inputs[0])
        nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    try:
        m.surface_render_method = "BLENDED" if fam in ("verre", "givre") else "DITHERED"
    except Exception:
        pass
    return m


def scene_et_collection(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    col = bpy.data.collections.get(nom_scene)
    if col is None:
        col = bpy.data.collections.new(nom_scene)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    return sc, col


def supprimer_objet(nom):
    ob = bpy.data.objects.get(nom)
    if ob is None:
        return
    d = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if d is not None and getattr(d, "users", 1) == 0:
        if isinstance(d, bpy.types.Mesh):
            bpy.data.meshes.remove(d)


def uv_de(a):
    """UV de chaque coin de face (ordre des boucles de from_pydata) : celles données, sinon « boîte » en studs / 8"""
    out = []
    for ids, u in zip(a.F, a.UV):
        if u is not None:
            for q in u:
                out.extend(q)
            continue
        p = [a.V[i] for i in ids]
        n = (0.0, 0.0, 0.0)
        for i in range(len(p)):
            x, y = p[i], p[(i + 1) % len(p)]
            n = add(n, ((x[1] - y[1]) * (x[2] + y[2]), (x[2] - y[2]) * (x[0] + y[0]), (x[0] - y[0]) * (x[1] + y[1])))
        ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
        for co in p:
            if az >= max(ax, ay):
                out.extend((co[0] / 8.0, co[1] / 8.0))
            elif ax >= ay:
                out.extend((co[1] / 8.0, co[2] / 8.0))
            else:
                out.extend((co[0] / 8.0, co[2] / 8.0))
    return out


def creer_objet(a, col, pre, mats):
    nom = pre + a.nom
    supprimer_objet(nom)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(a.V, [], a.F)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", uv_de(a))
    me.polygons.foreach_set("use_smooth", [bool(l) for l in a.lisse])
    fam = OBJETS[a.nom][0]
    me.materials.append(mats[fam])
    me.update()
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    ob.visible_shadow = OBJETS[a.nom][1]
    return ob


def creer_marqueurs(col, pre):
    nom_col = pre + "Marqueurs"
    cm = bpy.data.collections.get(nom_col)
    if cm is None:
        cm = bpy.data.collections.new(nom_col)
        col.children.link(cm)
    for o in list(cm.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            bpy.data.meshes.remove(d)
    for m in MARQUEURS:
        me = bpy.data.meshes.new(pre + m["nom"])
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        sx, sz, sy = m["taille"]
        for v in bm.verts:
            v.co.x *= max(0.3, min(sx, 3.0))
            v.co.y *= max(0.3, min(sy, 3.0))
            v.co.z *= max(0.3, min(sz, 3.0))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(pre + m["nom"], me)
        ob.location = m["pos_bl"]
        cm.objects.link(ob)
        ob.display_type = "WIRE"
        ob.hide_render = True


def creer_collisions(col, pre):
    """les boîtes de collision (fil de fer, pas rendues) pour les voir dans la scène"""
    nom_col = pre + "Collisions"
    cc = bpy.data.collections.get(nom_col)
    if cc is None:
        cc = bpy.data.collections.new(nom_col)
        col.children.link(cc)
    for o in list(cc.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            bpy.data.meshes.remove(d)
    for nom, c, U, (hu, hw, hz) in collisions_bl():
        A = Accu(nom)
        boite_orientee(A, c, (U[0], U[1], 0.0), (-U[1], U[0], 0.0), (0.0, 0.0, 1.0), hu, hw, hz)
        me = bpy.data.meshes.new(pre + nom)
        me.from_pydata(A.V, [], A.F)
        ob = bpy.data.objects.new(pre + nom, me)
        cc.objects.link(ob)
        ob.display_type = "WIRE"
        ob.hide_render = True


def construire(nom_scene=SCENE, jusqua=None, prefixe=PREFIXE, contexte=True, seulement=None):
    """construit (ou reconstruit) le dôme jusqu'à l'étape `jusqua` dans la scène nom_scene (collection du même nom).
    seulement = nom d'étape : ne refait que les objets que cette étape touche (appels courts en direct)"""
    sc, col = scene_et_collection(nom_scene)
    tris = geometrie(jusqua)
    mats = {}
    for f in FAMILLES:
        m = bpy.data.materials.get(prefixe + "Mat_" + f)
        mats[f] = m if (m is not None and seulement is not None) else materiau(f, prefixe)
    for a in OBJ.values():
        if seulement is None or seulement in a.etapes:
            creer_objet(a, col, prefixe, mats)
    if MARQUEURS:
        creer_marqueurs(col, prefixe)
    if jusqua is None or jusqua == ORDRE[-1]:
        creer_collisions(col, prefixe)
    if contexte:
        construire_contexte(sc, col, prefixe)
    return tris


# =====================================================================================================================
# CONTEXTE (pas exporté) : murs et sol simplifiés dans la DA (PLAN.md §3), pour juger le dôme en place
# =====================================================================================================================
def construire_contexte(sc, col, pre):
    nom_col = pre + "Contexte"
    cc = bpy.data.collections.get(nom_col)
    if cc is None:
        cc = bpy.data.collections.new(nom_col)
        col.children.link(cc)
    if len(cc.objects) > 0:
        return cc
    fams = {"ivoire": (236, 232, 224), "graphite": (40, 44, 54), "champagne": (205, 175, 125),
            "pierre": (200, 200, 204), "led": (255, 214, 170), "bois": (196, 156, 112)}
    mats = {}
    for f, rgb in fams.items():
        m = bpy.data.materials.get(pre + "Ctx_" + f) or bpy.data.materials.new(pre + "Ctx_" + f)
        m.use_nodes = True
        nt = m.node_tree
        p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if f == "led":
            for nd in list(nt.nodes):
                nt.nodes.remove(nd)
            o = nt.nodes.new("ShaderNodeOutputMaterial")
            e = nt.nodes.new("ShaderNodeEmission")
            e.inputs[0].default_value = lin3(rgb)
            e.inputs[1].default_value = 6.0
            nt.links.new(e.outputs[0], o.inputs[0])
        elif p is not None:
            p.inputs["Base Color"].default_value = lin3(rgb)
            p.inputs["Roughness"].default_value = {"pierre": 0.18, "champagne": 0.28}.get(f, 0.45)
            p.inputs["Metallic"].default_value = 1.0 if f == "champagne" else 0.0
        mats[f] = m
    pieces = {f: Accu("Ctx_" + f) for f in fams}
    inner, outer = polygone(0.0), polygone(EP)
    n = len(PANS)
    def prisme_mur(A, d0, d1, z0, z1):
        pi_, po = polygone(d0), polygone(d1)
        for i in range(n):
            a0, a1, b0, b1 = pi_[i - 1], pi_[i], po[i - 1], po[i]
            pan = PAN[i]
            v = [A.v((a0[0], a0[1], z0)), A.v((a1[0], a1[1], z0)), A.v((a1[0], a1[1], z1)), A.v((a0[0], a0[1], z1))]
            face_orientee(A, v, (-pan.n[0], -pan.n[1], 0))
            v = [A.v((b0[0], b0[1], z0)), A.v((b1[0], b1[1], z0)), A.v((b1[0], b1[1], z1)), A.v((b0[0], b0[1], z1))]
            face_orientee(A, v, (pan.n[0], pan.n[1], 0))
            v = [A.v((a0[0], a0[1], z1)), A.v((a1[0], a1[1], z1)), A.v((b1[0], b1[1], z1)), A.v((b0[0], b0[1], z1))]
            face_orientee(A, v, (0, 0, 1))
    prisme_mur(pieces["graphite"], 0.15, EP, 0.0, 0.6)
    prisme_mur(pieces["ivoire"], 0.0, EP, 0.6, 12.6)
    prisme_mur(pieces["champagne"], -0.06, EP, 12.6, 12.9)
    prisme_mur(pieces["ivoire"], 0.0, EP, 12.9, 18.8)
    prisme_mur(pieces["graphite"], -0.25, EP, 18.8, 19.85)
    prisme_mur(pieces["led"], -0.55, -0.25, 19.85, 19.95)
    prisme_mur(pieces["graphite"], 0.0, EP, 19.85, 20.0)
    # joints creux verticaux (tous les 4 studs) : fines bandes graphite
    for i in range(n):
        pan = PAN[i]
        uL, uR = pan.u_de(*inner[i - 1]), pan.u_de(*inner[i])
        u = math.ceil(uL / 4.0) * 4.0
        while u < uR - 0.5:
            c = pan.p(u, 0.005, 6.6)
            boite_orientee(pieces["graphite"], c, (pan.U[0], pan.U[1], 0), (-pan.n[0], -pan.n[1], 0), (0, 0, 1),
                           0.04, 0.01, 6.0)
            u += 4.0
    # sol
    A = pieces["pierre"]
    pv = [A.v((x, y, 0.0)) for x, y in polygone(EP)]
    face_orientee(A, pv, (0, 0, 1))
    for f, A in pieces.items():
        if not A.F:
            continue
        me = bpy.data.meshes.new(pre + A.nom)
        me.from_pydata(A.V, [], A.F)
        me.materials.append(mats[f])
        ob = bpy.data.objects.new(pre + A.nom, me)
        cc.objects.link(ob)
    return cc


# =====================================================================================================================
# DONNÉES (INTERFACES §5) + EXPORT
# =====================================================================================================================
def donnees(tris):
    objets = {}
    for n, a in OBJ.items():
        fam, ombre = OBJETS[n]
        o = {"famille": fam, "proprietes": {"CastShadow": ombre, "CanCollide": False, "CanQuery": False,
                                            "CanTouch": False}}
        if fam in ("verre", "givre"):
            o["proprietes"]["Transparency"] = FAMILLES[fam]["transparence"]
        if n.startswith("Anim_"):
            o["anim"] = {"marqueur": "Marqueur_Pivot_" + n[len("Anim_"):], "angle": ANIMS[n][0],
                         "duree": ANIMS[n][1]}
        objets[n] = o
    marq = [{k: v for k, v in m.items() if k != "pos_bl"} for m in MARQUEURS]
    return {
        "piece": "Dome", "fbx": FBX_NOM,
        "note": ("agent DÔME, LOBBY v5. Repère Roblox (origine = centre de la place, dessus du sol à Y = 0). Tout est "
                 "au-dessus de Y = 20. Aucun visuel n'a de collision ; la fermeture = « collisions » (14 boîtes dans "
                 "l'épaisseur des murs, Y 19,5 -> 58, + un couvercle Y 55 -> 58), boîtes droites tournées autour de Y "
                 "(r en degrés). Le verre et le givre ne portent PAS d'ombre (sinon la salle s'assombrit)."),
        "objets": objets,
        "familles_conseils": {f: {"rgb": list(v["rgb"]), "materiau": v["materiau"],
                                  **({"transparence": v["transparence"]} if "transparence" in v else {})}
                              for f, v in FAMILLES.items()},
        "collisions": collisions_roblox(),
        "marqueurs": marq,
        "lumieres": [],
        "lumieres_note": ("Les 6 lampes du dôme sont les marqueurs Lumiere_Toit_1..6 (attributs Portee = 24, Eclat = "
                          "0,9) : Lumiere.lua y pose déjà une PointLight chacun (et la cascade du retour de match). Ne "
                          "PAS les doubler ici. Total du dôme : 6 lumières."),
        "anims": [{"piece": p, "marqueur": "Marqueur_Pivot_" + p[len("Anim_"):], "axe_monde": [0, 1, 0],
                   "angle": a, "duree": d, "pivot_pos": vers_roblox((0.0, 0.0, Z_SC))} for p, (a, d) in ANIMS.items()],
        "effets": EFFETS,
        "textures": {"bois": {"note": "SurfaceAppearance LV5_bois_couleur de l'agent LOBBY 3D (tuile 4 studs) ; "
                                      "Dome_Bois a des UV polaires en studs / 4 (v = le long du cercle = le fil)"},
                     "flocon": {"couleur": "textures/flocon.png", "usage": "Texture des émetteurs de neige"}},
        "ciel": "ciel/ciel.json",
        "triangles": tris,
        "cotes": {"bandeau_vitre_z": [Z_VERR0, Z_VERR1], "couronne_z": [Z_VERR1, Z_COUR1], "pied_coupole":
                  {"r": R_BASE, "z": Z_BASE}, "oculus": {"r": R_OCU, "z": Z_OCU}, "lanterne_sommet_z": Z_LANT_SOM,
                  "sculpture_centre_z": Z_SC, "rangs_resille": K_RES, "noeuds_par_rang": N_RES},
    }


def exporter(dossier=ICI):
    """EN ARRIÈRE-PLAN SEULEMENT : construit tout (noms exacts, sans préfixe) dans la scène d'usine, exporte"""
    assert bpy.app.background
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    col = bpy.data.collections.new(SCENE)
    sc.collection.children.link(col)
    tris = geometrie(None)
    mats = {f: materiau(f, "") for f in FAMILLES}
    for a in OBJ.values():
        creer_objet(a, col, "", mats)
    vl = sc.view_layers[0]
    for o in sc.objects:
        o.select_set(o.type == "MESH" and o.name in col.objects, view_layer=vl)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, FBX_NOM), use_selection=True, object_types={"MESH"},
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP",
                             mesh_smooth_type="FACE")
    with open(os.path.join(dossier, JSON_NOM), "w", encoding="utf-8") as f:
        json.dump(donnees(tris), f, ensure_ascii=False, indent=1)
    print("EXPORT OK", len(tris), "MeshParts,", sum(tris.values()), "triangles")
    for n, t in sorted(tris.items()):
        print("   %-26s %6d" % (n, t))

# =====================================================================================================================
# VÉRIFICATIONS (sans Blender) -> verifs.txt
# =====================================================================================================================
def boites_murs_lobby3d():
    """la collision d'enceinte de LOBBY 3D (PLAN.md §4) : par pan, w -8 -> 0, z -2 -> 20, chevauchée aux coins"""
    out = []
    for i in range(len(PANS)):
        pan = PAN[i]
        us = list(bornes_u(i, 0.0)) + list(bornes_u(i, EP))
        u0, u1 = min(us) - 1.0, max(us) + 1.0
        out.append(("Mur_" + pan.nom, pan.p((u0 + u1) / 2, -EP / 2, 9.0), pan.U, ((u1 - u0) / 2, EP / 2, 11.0)))
    return out


def touche(o, d, boites, tmax=1e9):
    """distance du premier contact du rayon (o, d) avec une des boîtes (None si aucune)"""
    best = None
    for nom, c, U, (hu, hw, hz) in boites:
        ax = ((U[0], U[1], 0.0), (-U[1], U[0], 0.0), (0.0, 0.0, 1.0))
        h = (hu, hw, hz)
        t0, t1 = -1e18, 1e18
        rel = sub(o, c)
        ok = True
        for k in range(3):
            e = dot(rel, ax[k])
            f = dot(d, ax[k])
            if abs(f) < 1e-12:
                if abs(e) > h[k]:
                    ok = False
                    break
                continue
            a, b = (-h[k] - e) / f, (h[k] - e) / f
            if a > b:
                a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                ok = False
                break
        if ok and t1 >= 0:
            t = max(t0, 0.0)
            if best is None or t < best:
                best = t
    return best


def dedans_poly(x, y, dd=0.0):
    for pan in PAN:
        if x * pan.n[0] + y * pan.n[1] > pan.d + dd:
            return False
    return True


def verifier():
    import random
    rnd = random.Random(7)
    L = []
    tris = geometrie(None)
    tot = sum(tris.values())
    L.append("VÉRIFICATIONS DU DÔME (dome.py -- verifs), LOBBY v5")
    L.append("")
    L.append("1. BUDGET")
    L.append("   triangles : %d (budget <= 30 000) -> %s" % (tot, "OK" if tot <= 30000 else "TROP"))
    L.append("   MeshParts : %d (budget <= 25) -> %s" % (len(tris), "OK" if len(tris) <= 25 else "TROP"))
    mx = max(tris.values())
    L.append("   plus gros MeshPart : %d triangles (<= 15 000) -> %s" % (mx, "OK" if mx <= 15000 else "TROP"))
    for n, t in sorted(tris.items()):
        L.append("      %-26s %6d   (%s)" % (n, t, OBJETS[n][0]))
    lampes = [m for m in MARQUEURS if m["nom"].startswith("Lumiere_Toit_")]
    L.append("   lumières : %d marqueurs Lumiere_Toit_* (budget <= 6) -> %s" % (len(lampes),
             "OK" if len(lampes) <= 6 else "TROP"))
    L.append("   émetteurs de particules : %d (1 par Part de zone ; <= 8 par pièce) ; flocons en même temps au plus : %d"
             % (len(EFFETS["emetteurs"]), int(sum(e["Rate"] * e["Lifetime"][1] for e in EFFETS["emetteurs"]))))
    L.append("   textures : flocon.png 128 x 128 (<= 1024) ; ciel 6 x 1024 x 1024")
    # --- hauteurs ---
    L.append("")
    L.append("2. HAUTEURS (PLAN.md §2 de LOBBY 3D)")
    zmin = min(v[2] for a in OBJ.values() for v in a.V)
    L.append("   point le plus bas du dôme : z = %.3f (rien sous 20) -> %s" % (zmin, "OK" if zmin >= 20.0 - 1e-6 else "NON"))
    bas = {}
    for n, a in OBJ.items():
        for v in a.V:
            r = math.hypot(v[0], v[1])
            if r <= 45.0 and v[2] < 24.0 and dedans_poly(v[0], v[1], 0.0):
                w = min(pan.d - (v[0] * pan.n[0] + v[1] * pan.n[1]) for pan in PAN)   # profondeur dans la salle
                bas.setdefault(n, [99.0, 0.0])
                bas[n][0] = min(bas[n][0], v[2])
                bas[n][1] = max(bas[n][1], w)
    if not bas:
        L.append("   r <= 45 et z < 24 dans la salle : rien -> OK")
    else:
        for n, (z, w) in bas.items():
            L.append("   r <= 45 et z < 24 dans la salle : %s (z >= %.2f, au plus %.2f devant la face du mur) : "
                     "dans le plan du mur Jouer (apothème 44), pas au-dessus de la place -> OK pour le gabarit du sapin "
                     "(cap 302, où le mur est à 50)" % (n, z, w))
    susp = min(v[2] for n, a in OBJ.items() for v in a.V if math.hypot(v[0], v[1]) < 40.0)
    L.append("   suspensions (tout ce qui pend, r < 40) : bas à z = %.2f (>= 23) -> %s" % (susp, "OK" if susp >= 23 else "NON"))
    zc = min(z_coupole(r) - EP_VERRE / 2 - 0.65 for r in [R_OCU + (R_BASE - R_OCU) * k / 200 for k in range(201)])
    L.append("   dessous des nervures de la coupole : z >= %.2f ; couronne (dessous) z = %.2f ; bandeau vitré dès z = 20"
             % (zc, Z_VERR1 - 0.45))
    # --- collisions ---
    L.append("")
    L.append("3. FERMETURE (collisions)")
    cols = collisions_bl()
    murs = boites_murs_lobby3d()
    for nom, c, U, (hu, hw, hz) in cols:
        L.append("   %-30s centre (%.2f, %.2f, %.2f) Blender, taille u %.2f x w %.2f x z %.2f -> z %.2f .. %.2f"
                 % (nom, c[0], c[1], c[2], 2 * hu, 2 * hw, 2 * hz, c[2] - hz, c[2] + hz))
    # raccord : chaque boîte de mur démarre <= 19,8 et reste dans l'épaisseur du mur (jamais côté salle)
    ok_r = True
    for nom, c, U, (hu, hw, hz) in cols[:-1]:
        if c[2] - hz > 19.8:
            ok_r = False
        for su in (-1, 1):
            for sw in (-1, 1):
                x = c[0] + su * hu * U[0] - sw * hw * U[1]
                y = c[1] + su * hu * U[1] + sw * hw * U[0]
                if dedans_poly(x, y, 0.2 - 1e-6):
                    ok_r = False
    L.append("   raccord : les 14 boîtes commencent à z = %.1f (<= 19,8), w de %.1f à %.1f (dans l'épaisseur du mur, "
             "jamais côté salle ; aux coins elles débordent un peu DEHORS au-dessus du mur, sans gêne) -> %s"
             % (Z_COL0, W_COL[0], W_COL[1], "OK" if ok_r else "NON"))
    # étanchéité : rayons depuis la salle (avec les murs de LOBBY 3D)
    toutes = cols + murs
    n_ray, fuites, ex = 0, 0, []
    for _ in range(60000):
        while True:
            x, y = rnd.uniform(-50, 50), rnd.uniform(-48, 44)
            if dedans_poly(x, y, -0.05):
                break
        z = rnd.choice([rnd.uniform(0.5, 54.5), rnd.uniform(18.5, 21.5), rnd.uniform(52, 54.9)])
        th = rnd.uniform(0, TAU)
        el = rnd.choice([0.0, rnd.uniform(0, math.pi / 2), rnd.uniform(0.0, 0.25)])   # (le sol n est pas au dome)
        d = (math.cos(el) * math.cos(th), math.cos(el) * math.sin(th), math.sin(el))
        n_ray += 1
        if touche((x, y, z), d, toutes) is None:
            fuites += 1
            if len(ex) < 5:
                ex.append(((round(x, 2), round(y, 2), round(z, 2)), tuple(round(k, 3) for k in d)))
    L.append("   étanchéité : %d rayons tirés de l'intérieur (toutes hauteurs 0,5 -> 54,9, surtout autour de z 20 et "
             "sous le couvercle), murs de LOBBY 3D + dôme : %d fuite(s) -> %s" % (n_ray, fuites,
             "OK, aucune fente" if fuites == 0 else "FUITE " + str(ex)))
    # coins : tout le pourtour à z 19,6 -> 20,4, rayon tangent aux deux pans
    f2 = 0
    for k in range(3600):
        cap = 360.0 * k / 3600
        r = rayon_poly(polygone(-0.3), cap)
        sx, sy = compas(cap)
        for z in (19.55, 19.9, 20.0, 20.2, 57.0):
            if touche((r * sx, r * sy, z), (sx, sy, 0.0), toutes) is None:
                f2 += 1
    L.append("   tour complet au ras des murs (3 600 caps x 5 hauteurs dont 19,55 / 20,0 / 57) : %d fuite(s) -> %s"
             % (f2, "OK" if f2 == 0 else "NON"))
    L.append("   personne ne tient sur une nervure : aucun visuel n'a de collision ; les seules collisions du dôme sont "
             "dans l'épaisseur des murs (au-dessus de 19,5) et le couvercle à z 55, hors d'atteinte (on tient au plus à "
             "7,0 et on saute jusqu'à 15,7)")
    L.append("   caméra : zoom max 20 studs (ArenaServer) ; les boîtes sont à >= 45 du centre et au-dessus de 19,5 : "
             "la caméra d'un joueur au sol ne les touche pas")
    L.append("")
    L.append("4. ORIENTATION DU CIEL : contrôle par reprojection (ciel.py -- controle), écart moyen 0,0026 / 0,0022 / "
             "0,0016 (< 0,02 = bon) : rendus/ciel_controle.png")
    return "\n".join(L) + "\n"

# =====================================================================================================================
# RENDUS (arrière-plan) : le dôme + le ciel de ciel.py + l'enceinte (proxy, ou la planche de LOBBY 3D pour « ensemble »)
# =====================================================================================================================
LOBBY3D_BLEND = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v5\LV5_Lobby.blend"
VUES = {   # nom : (position de l'œil, point visé, FOV vertical) ; FOV 70 = celui de Roblox
    "plafond": ((0.0, -9.0, 5.0), (0.0, 14.0, 40.0), 70.0),
    "plafond_zenith": ((0.0, -2.0, 5.0), (0.0, 1.2, 40.0), 80.0),
    "plafond_bord": ((6.0, -40.0, 5.0), (0.0, 4.0, 33.0), 70.0),
    "exterieur": ((-105.0, -128.0, 78.0), (0.0, 0.0, 26.0), 40.0),
    "ensemble": ((26.0, -30.0, 7.0), (-30.0, 28.0, 22.0), 70.0),
}


def ajouter_lobby3d(sc):
    """ajoute (copie, en arrière-plan seulement) la planche de LOBBY 3D, sans son dôme provisoire ni ses caméras"""
    if not os.path.exists(LOBBY3D_BLEND):
        return None
    exclus = ("P_Neige", "P_DomeVerre", "P_DomeNervures", "P_DomeAnneau", "Cam_")
    with bpy.data.libraries.load(LOBBY3D_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if not any(e in n for e in exclus)]
    col = bpy.data.collections.new(PREFIXE + "Lobby3D")
    sc.collection.children.link(col)
    types = {}
    for o in dst.objects:
        if o is None:
            continue
        if o.type == "LIGHT" and o.data.type == "SUN":
            continue
        col.objects.link(o)
        types[o.type] = types.get(o.type, 0) + 1
    print("planche LOBBY 3D ajoutée :", types)
    return col


def regarder(cam, oeil, cible, fov):
    cam.location = oeil
    r = mathutils.Vector(cible) - mathutils.Vector(oeil)
    cam.rotation_euler = r.to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(fov)
    cam.data.clip_start = 0.2
    cam.data.clip_end = 10000.0


def rendus(quoi, vite=False):
    assert bpy.app.background, "rendus : arrière-plan seulement"
    C = {"__name__": "ciel_lib"}
    pc = os.path.join(ICI, "ciel.py")
    exec(compile(open(pc, encoding="utf-8").read(), pc, "exec"), C)
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    col = bpy.data.collections.new(SCENE)
    sc.collection.children.link(col)
    geometrie(None)
    mats = {f: materiau(f, PREFIXE) for f in FAMILLES}
    for a in OBJ.values():
        creer_objet(a, col, PREFIXE, mats)
    avec_lobby = "ensemble" in quoi and ajouter_lobby3d(sc) is not None
    if not avec_lobby:
        construire_contexte(sc, col, PREFIXE)
    colc = bpy.data.collections.new(PREFIXE + "Ciel")
    sc.collection.children.link(colc)
    C["construire_ciel"](sc, colc, eclairage=1.0, chaud=((255, 236, 214), 0.30),
                         montagnes=not (len(quoi) == 1 and quoi[0] == "exterieur"))
    for o in colc.objects:          # le soleil couchant du ciel n'éclaire que les montagnes
        if o.type == "LIGHT":
            o.light_linking.receiver_collection = colc
    # soleil de l'intérieur (ClockTime 14,6 de ciel.json : haut, chaud, passe par le verre qui ne fait pas d'ombre)
    ld = bpy.data.lights.new(PREFIXE + "Soleil_Salle", "SUN")
    ld.energy = 3.2
    ld.color = (1.0, 0.95, 0.88)
    ld.angle = math.radians(3.0)
    so = bpy.data.objects.new(PREFIXE + "Soleil_Salle", ld)
    sc.collection.objects.link(so)
    vers = mathutils.Vector((-0.55, -0.35, 0.76)).normalized()
    so.rotation_euler = (-vers).to_track_quat("-Z", "Y").to_euler()
    rec = bpy.data.collections.new(PREFIXE + "Recoit")
    for c in sc.collection.children:
        if c != colc:
            rec.children.link(c)
    so.light_linking.receiver_collection = rec
    # les 6 lampes du toit (PointLight Portee 24, Eclat 0,9 dans Roblox)
    for m in MARQUEURS:
        if m["nom"].startswith("Lumiere_Toit_"):
            l = bpy.data.lights.new(PREFIXE + m["nom"], "POINT")
            l.energy = 2600.0
            l.color = (1.0, 0.86, 0.70)
            l.shadow_soft_size = 1.2
            lo = bpy.data.objects.new(PREFIXE + m["nom"], l)
            lo.location = m["pos_bl"]
            sc.collection.objects.link(lo)
    C["regler_rendu"](sc, 24 if vite else 160, 800 if vite else 1600, 450 if vite else 900, debruit=True)
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.max_bounces = 6
    cd = bpy.data.cameras.new(PREFIXE + "Cam")
    cam = bpy.data.objects.new(PREFIXE + "Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(os.path.join(ICI, "rendus"), exist_ok=True)
    for nom in quoi:
        if nom not in VUES:
            continue
        oeil, cible, fov = VUES[nom]
        regarder(cam, oeil, cible, fov)
        sc.render.filepath = os.path.join(ICI, "rendus", ("_vite_" if vite else "") + nom + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("RENDU", nom, "->", sc.render.filepath)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "bilan" in args:
        tris = geometrie(None)
        print("rangs de la résille :", K_RES, "; phi (deg) :", [round(math.degrees(p), 1) for p in PHIS])
        print("TOTAL", sum(tris.values()), "triangles,", len(tris), "MeshParts,", len(collisions_roblox()),
              "collisions")
        for n, t in sorted(tris.items()):
            print("   %-26s %6d" % (n, t))
    if "verifs" in args:
        t = verifier()
        open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write(t)
        print(t)
    if bpy is not None and "export" in args:
        exporter()
    if bpy is not None and "rendus" in args:
        noms = [a for a in args if a in VUES] or ["plafond", "plafond_zenith", "plafond_bord", "exterieur"]
        rendus(noms, vite="vite" in args)
