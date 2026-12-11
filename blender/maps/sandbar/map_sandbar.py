# MAP « SANDBAR » — Six Shots (4e map, DA plage tropicale en plein midi)
# Même méthode que GRIDLOCK (blender/map_gridlock.py) : plan en boîtes / rampes / toits sur une grille de 4 studs,
# symétrie par rotation de 180° autour du centre, visuel fusionné par famille et par zone, collisions exactes en JSON.
#
# LE PLAN (x = est, y = nord ; la mer est au SUD, au-delà de la promenade et de la digue). Passe 2 : un plan à ZONES,
# peu d'éléments, grands et voulus, séparés par des allées de sable (le sable domine, densité proche de GRIDLOCK) :
#   - au centre « la Vigie » : tour de maître-nageur (plateforme à 8 sur 4 pieds, remise dessous, cabine jaune,
#     toit corail, garde-corps blanc), 2 rampes en bois décalées (moulinet), place de sable autour ;
#   - au sud la promenade en planches (z = 4) le long de la mer, 2 kiosques, le ponton (décor, hors de l'arène) ;
#     au nord sa jumelle (rotation) au pied des falaises ;
#   - le village de cabanes au sud-ouest (nord-est = rotation) : trame de 12, ruelles de 8, 2 cabanes où l'on entre ;
#   - la plage du sud : rangée de cabines de bain, barque échouée, kiosque à glaces (cornet sur le toit) + chariot,
#     dune basse, glacière ;
#   - les dunes du sud-est : 2 longues dunes basses (4) ; 2 grandes rangées de cabines autour de la place ;
#   - 2 rochers à gradins (4 -> 8) par moitié : l'éperon de l'est (soudé à la falaise) et le rocher du sud-est ;
#   - enceinte : falaises en blocs (grès + herbe sur les terrasses, palmiers en haut) au nord, à l'est et à l'ouest ;
#     au sud la mer turquoise derrière la digue basse de rochers et la rambarde de la promenade.
#
# Unités : 1 unité Blender = 1 stud. Pièges des « filets blancs » repris de GRIDLOCK : pieds enterrés (ENTERRE),
# pièce couverte qui monte dans la dalle (couvert()), cadres affleurants + tenon caché, rien de superposé
# (verifier_chevauchements()). Massifs (falaises, digue, dunes, rochers) = champs de hauteur sur la grille de 4,
# maillés d'un seul tenant (aucune face interne, aucun joint en T).
#
# Ce fichier marche AUSSI sans Blender (python -I map_sandbar.py --verifs / --plan) : plan, collisions, contrôles.
# En arrière-plan :   blender -b --factory-startup -P map_sandbar.py -- <dossier_sortie>
# Dans le Blender du user :  G = {"__name__": "sandbar"}; exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
#                            G["construire"]() ; G["exporter"](dossier)
import json, math, os, sys

try:
    import bpy, bmesh
    from mathutils import Vector
except ImportError:      # contrôles / plan sans Blender
    bpy = None

ID = "Sandbar"
SCENE = "Map_Sandbar"
COLL = "Sandbar"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\maps\sandbar"
TEX = os.path.join(DOSSIER, "textures")
D = 100          # face intérieure de l'enceinte (arène 200 x 200, comme GRIDLOCK et PORT CARGO)
ENTERRE = 1.0    # pieds enterrés dans le sol (visuel seulement)
BAS_MASSIF = -4.0  # bas des massifs (sous le sol de l'arène et sous la mer)
Z_MER = -1.2     # surface de la mer (hors de l'arène)

# couleurs d'aperçu Blender (= couleurs visées à l'écran). deco et eau : couleurs DANS la texture (teinte blanche).
COULEURS = {
    "sable":     (240, 214, 160),
    "roche":     (206, 194, 174),
    "bois":      (198, 148, 100),
    "corail":    (255, 110, 90),
    "turquoise": (40, 170, 170),
    "jaune":     (255, 210, 60),
    "deco":      (255, 255, 255),
    "eau":       (255, 255, 255),
}
# texture de chaque famille (corail / turquoise / jaune partagent la même image de planches peintes)
IMAGE = {"sable": "Sandbar_sable", "roche": "Sandbar_roche", "bois": "Sandbar_bois", "corail": "Sandbar_peint",
         "turquoise": "Sandbar_peint", "jaune": "Sandbar_peint", "deco": "Sandbar_deco", "eau": "Sandbar_eau"}
TUILE = {"sable": 16.0, "roche": 16.0, "bois": 8.0, "corail": 8.0, "turquoise": 8.0, "jaune": 8.0, "eau": 48.0}

# palette « deco » : atlas 4 x 4 cases (couleurs réelles). index -> (nom, sRGB)
PALETTE = [
    ("blanc", (246, 244, 238)), ("herbe", (104, 200, 72)), ("feuille", (58, 170, 78)), ("tronc", (150, 104, 66)),
    ("corail", (255, 110, 90)), ("turquoise", (40, 180, 178)), ("jaune", (255, 210, 60)), ("rouge", (232, 52, 48)),
    ("marine", (34, 62, 108)), ("bois_clair", (222, 182, 128)), ("feuille_claire", (128, 214, 84)), ("ciel", (110, 200, 240)),
    ("rose", (255, 150, 170)), ("gris", (150, 158, 170)), ("noir", (40, 44, 52)), ("orange", (255, 150, 50)),
]
CASE = {nom: i for i, (nom, _c) in enumerate(PALETTE)}

# ---------------------------------------------------------------------------------------------------------
# PLAN (x, y = sol, z = haut)
#   ("box", fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, sym, opt)
#   ("rampe", fam, zone, x0, x1, y0, y1, zbas, zhaut, cote_haut, sym, opt)
#   ("toit", fam, zone, x0, x1, y0, y1, zbas, zhaut, axe_faitage, sym, opt)   toit à 2 pentes (collisions = 2 rampes)
# opt : uv (axe des planches "x"/"y"), case (case de la palette deco), fam2 (famille de la jumelle tournée),
#       visuel (pas de collision), col (False = pas de collision), rgb (couleur des éclats pour une collision deco)
# trous = ouvertures (creusées ET retirées des collisions) ; creux = décor seulement.
# ---------------------------------------------------------------------------------------------------------
PIECES = []
VISUEL = set()       # id() des pièces purement visuelles (tenons cachés) : ni collision, ni « couvert »
MASSIFS = []         # champs de hauteur : dict(fam, zone, cells{(i,j): h}, cap, sym, col, fam2)
DECOR = []           # objets décoratifs maillés à part : dict(type, zone, params, cols[boîtes], sym)

def box(fam, zone, x0, x1, y0, y1, z0, z1, trous=None, creux=None, sym=True, visuel=False, **opt):
    p = ["box", fam, zone, x0, x1, y0, y1, z0, z1, trous or [], creux or [], sym, opt]
    PIECES.append(p)
    if visuel:
        VISUEL.add(id(p))
    return p

def rampe(fam, zone, x0, x1, y0, y1, zb, zh, haut, sym=True, **opt):
    p = ["rampe", fam, zone, x0, x1, y0, y1, zb, zh, haut, sym, opt]
    PIECES.append(p)
    return p

def toit(fam, zone, x0, x1, y0, y1, zb, zh, axe, sym=True, **opt):
    p = ["toit", fam, zone, x0, x1, y0, y1, zb, zh, axe, sym, opt]
    PIECES.append(p)
    return p

def massif(fam, zone, rects, cap=None, sym=False, col=True, fam2=None, bas=BAS_MASSIF, col_exact=None):
    # col_exact (enceinte) : collisions exactes seulement pour les cases à moins de col_exact du centre (distance
    # de Tchebychev : la face côté arène) ; au-delà, UNE boîte par massif, à la hauteur de la case la plus basse
    # (jamais plus haute que le rocher qu'on voit) : les balles qui y vont s'arrêtent, personne ne peut y monter
    # rects : liste (x0, x1, y0, y1, h) sur la grille de 4 ; la plus haute l'emporte là où ils se recouvrent
    cells = {}
    for (x0, x1, y0, y1, h) in rects:
        assert x0 % 4 == 0 and x1 % 4 == 0 and y0 % 4 == 0 and y1 % 4 == 0, ("massif hors grille", x0, x1, y0, y1)
        for i in range(int(x0) // 4, int(x1) // 4):
            for j in range(int(y0) // 4, int(y1) // 4):
                cells[(i, j)] = max(cells.get((i, j), -99), h)
    m = dict(fam=fam, zone=zone, cells=cells, cap=cap, sym=sym, col=col, fam2=fam2, bas=bas, col_exact=col_exact)
    MASSIFS.append(m)
    return m

def deco(typ, zone, sym=True, cols=(), **params):
    d = dict(type=typ, zone=zone, sym=sym, cols=[tuple(c) for c in cols], params=params)
    DECOR.append(d)
    return d

# --- ouvertures encadrées (reprises de GRIDLOCK v3) : cadre AFFLEURANT (faces dans le plan du mur), trou du mur =
# extérieur du cadre, tenon caché au milieu de l'épaisseur qui déborde de 0,1 sous la jointure (pas de filet blanc).
TENON = 0.1
def ouverture(axe, a0, a1, p0, p1, z0, z1, c=0.6, base=0.0):
    porte = z0 <= base
    t = TENON
    zb = base - 3 if porte else z0 - c
    zc = base if porte else z0 - c
    zv = base - 3 if porte else z0
    ztb = base if porte else zc - t
    ztv = base - 3 if porte else zc + t
    def oriente(a_0, a_1, p_0, p_1, z_0, z_1):
        return (a_0, a_1, p_0, p_1, z_0, z_1) if axe == "y" else (p_0, p_1, a_0, a_1, z_0, z_1)
    trou_mur = oriente(a0 - c, a1 + c, p0 - 1, p1 + 1, zb, z1 + c)
    cadre = oriente(a0 - c, a1 + c, p0, p1, zc, z1 + c)
    vide = oriente(a0, a1, p0 - 1, p1 + 1, zv, z1)
    m = (p1 - p0) * 0.25
    tenon = oriente(a0 - c - t, a1 + c + t, p0 + m, p1 - m, ztb, z1 + c + t)
    vide_tenon = oriente(a0 - c + t, a1 + c - t, p0 + m - 1, p1 - m + 1, ztv, z1 + c - t)
    return (trou_mur, cadre, vide, tenon, vide_tenon)

def mur_ouvert(fam, zone, x0, x1, y0, y1, z0, z1, ouvertures, autres_trous=(), sym=True, fam2=None):
    # collisions : le cadre (affleurant, dans l'épaisseur du mur) et le mur ne font qu'un plein percé de
    # l'ouverture intérieure -> moins de boîtes, même forme
    trous = list(autres_trous)
    trous_col = list(autres_trous)
    for (tm, cadre, vide, tenon, vide_tenon) in ouvertures:
        trous.append(tm)
        trous_col.append(vide)
        box("deco", zone, *cadre, trous=[vide], sym=sym, case="blanc", col=False)
        box("deco", zone, *tenon, trous=[vide_tenon], sym=sym, visuel=True, case="blanc")
    return box(fam, zone, x0, x1, y0, y1, z0, z1, trous=trous, sym=sym, fam2=fam2, trous_col=trous_col)

def tenon_anneau(zone, x0, x1, y0, y1, z, ep=1.0, sym=True):
    # anneau caché dans l'épaisseur des murs (à 1/4 de chaque face), de z - 0,5 à z + 0,1 : bouche la jointure
    # mur / toit quand les deux pièces sont affleurantes et de familles différentes. Il ne monte que de 0,1 dans
    # le toit : au bord de l'avant-toit le toit n'a que (pente x 0,25) d'épaisseur, plus haut il percerait.
    m = ep * 0.25
    box("deco", zone, x0 + m, x1 - m, y0 + m, y1 - m, z - 0.5, z + 0.1,
        trous=[(x0 + ep - m, x1 - ep + m, y0 + ep - m, y1 - ep + m, z - 1, z + 1)], sym=sym, visuel=True, case="blanc")

def volet(zone, cote, x0, x1, y0, y1, a0, a1, z0, z1, sym=True, c=0.6, prof=0.6):
    # fausse fenêtre : niche de 0,6 dans la face du mur (creux), cadre blanc affleurant dans la niche, vitre bleu
    # marine au fond (0,1 devant le fond de la niche). Le mur reste plein (collision d'un seul bloc).
    if cote in ("N", "S"):
        yf = y1 if cote == "N" else y0
        sg = 1 if cote == "N" else -1
        niche = (a0 - c, a1 + c, *sorted((yf - sg * prof, yf + sg * 1)), z0 - c, z1 + c)
        cadre = (a0 - c, a1 + c, *sorted((yf - sg * prof, yf)), z0 - c, z1 + c)
        vide = (a0, a1, *sorted((yf - sg * (prof + 0.2), yf + sg * 1)), z0, z1)
        vitre = (a0, a1, *sorted((yf - sg * prof, yf - sg * (prof - 0.1))), z0, z1)
    else:
        xf = x1 if cote == "E" else x0
        sg = 1 if cote == "E" else -1
        niche = (*sorted((xf - sg * prof, xf + sg * 1)), a0 - c, a1 + c, z0 - c, z1 + c)
        cadre = (*sorted((xf - sg * prof, xf)), a0 - c, a1 + c, z0 - c, z1 + c)
        vide = (*sorted((xf - sg * (prof + 0.2), xf + sg * 1)), a0, a1, z0, z1)
        vitre = (*sorted((xf - sg * prof, xf - sg * (prof - 0.1))), a0, a1, z0, z1)
    box("deco", zone, *cadre, trous=[vide], sym=sym, visuel=True, case="blanc")
    box("deco", zone, *vitre, sym=sym, visuel=True, case="marine")
    return niche

def bloc(fam, zone, x0, x1, y0, y1, h=8, volets=(), sym=True, fam2=None, coins=()):
    # petit bâtiment fermé à toit plat (douches / poste) : bloc plein coloré + couronnement blanc + fausses fenêtres
    niches = [volet(zone, cote, x0, x1, y0, y1, a0, a1, 3.2, 6.5, sym=sym) for (cote, a0, a1) in volets]
    box(fam, zone, x0, x1, y0, y1, 0, h, creux=niches, sym=sym, fam2=fam2)
    # corniche qui déborde de 0,3 : le tenon caché du bloc (qui monte dans la dalle) reste dedans, sans face commune
    # coins = angles entaillés ("NO", "SE"...) là où un voisin touche le bloc par la diagonale
    d = 0.3
    entailles = [((x0 - d, x0) if "O" in c else (x1, x1 + d)) + ((y1, y1 + d) if "N" in c else (y0 - d, y0)) + (h - 1, h + 1)
                 for c in coins]
    box("deco", zone, x0 - d, x1 + d, y0 - d, y1 + d, h, h + 0.6, trous=entailles, sym=sym, case="blanc",
        rgb=PALETTE[CASE["blanc"]][1])

def cabane(fam, zone, x0, x1, y0, y1, portes, fenetres, h=8, faitage=None, sym=True, fam2=None, base=0.0, toit_fam="bois",
           volets=()):
    # cabane de plage : 4 murs d'un seul anneau (épaisseur 1), portes 4 x 7 et fenêtres encadrées de blanc, toit à
    # 2 pentes AFFLEURANT (même emprise que les murs) + tenon caché à la jointure.
    # portes / fenetres : liste de (cote, a0, a1) ; cote "N" "S" "E" "O" ; fenêtres de z 3,5 à 6,5 au-dessus de la base
    ouv = []
    def mur(cote):
        return {"S": ("y", y0, y0 + 1), "N": ("y", y1 - 1, y1), "O": ("x", x0, x0 + 1), "E": ("x", x1 - 1, x1)}[cote]
    for (cote, a0, a1) in portes:
        axe, p0, p1 = mur(cote)
        ouv.append(ouverture(axe, a0, a1, p0, p1, base, base + 7, base=base))
    for (cote, a0, a1) in fenetres:
        axe, p0, p1 = mur(cote)
        ouv.append(ouverture(axe, a0, a1, p0, p1, base + 3.5, base + 6.5, base=base))
    niches = [volet(zone, cote, x0, x1, y0, y1, a0, a1, base + 3.2, base + min(6.5, h - 1.3), sym=sym)
              for (cote, a0, a1) in volets]
    if portes or fenetres:
        p = mur_ouvert(fam, zone, x0, x1, y0, y1, base, base + h, ouv,
                       autres_trous=[(x0 + 1, x1 - 1, y0 + 1, y1 - 1, base - 3, base + h + 1)], sym=sym, fam2=fam2)
        p[10].extend(niches)
    else:
        # cabane fermée : un bloc plein (on ne voit jamais dedans)
        box(fam, zone, x0, x1, y0, y1, base, base + h, creux=niches, sym=sym, fam2=fam2)
    if faitage is None:
        faitage = "x" if (x1 - x0) >= (y1 - y0) else "y"
    larg = (y1 - y0) if faitage == "x" else (x1 - x0)
    toit(toit_fam, zone, x0, x1, y0, y1, base + h, base + h + larg * 0.32, faitage, sym=sym)
    tenon_anneau(zone, x0, x1, y0, y1, base + h, sym=sym)

# =========================================================================================================
# ENCEINTE ET DÉCOR HORS ARÈNE (sym = False)
# =========================================================================================================
box("sable", "Sol", -D, D, -D, D, -2, 0, sym=False)

def falaises():
    # champ de hauteur des falaises en 3 gradins (face 16-24, milieu +4/+8, fond +8/+16), herbe en haut de chaque
    # gradin (2 studs). Les hauteurs changent par tronçons de 8 (lisible, pas de bruit). Profondeur 48.
    R = []
    # face par tronçons de 2 à 3 x 8 studs (moins de boîtes de collision, plus lisible)
    face = [20] * 3 + [24] * 2 + [16] * 3 + [20] * 2 + [24] * 3 + [20] * 2 + [16] * 2 + [24] * 3 + [20] * 3 + \
           [16] * 2 + [24] * 2 + [20] * 3 + [16] * 2 + [24] * 3 + [20] * 2
    E = D + 48
    for k, x in enumerate(range(-E, E, 8)):          # nord
        h = face[k % len(face)]
        R.append((x, x + 8, D, D + 8, h))
        R.append((x, x + 8, D + 8, D + 20, h + (8 if k % 3 else 4)))
        R.append((x, x + 8, D + 20, E, h + (12 if k % 4 else 16)))
    for cote in (-1, 1):                              # ouest / est
        for k, y in enumerate(range(-D, D, 8)):
            h = face[(k + (11 if cote > 0 else 23)) % len(face)]
            for (a, b, dh) in ((D, D + 8, 0), (D + 8, D + 20, 8 if k % 3 != 1 else 4), (D + 20, E, 12 if k % 4 else 16)):
                x0, x1 = (a, b) if cote > 0 else (-b, -a)
                R.append((x0, x1, y, y + 8, h + dh))
    massif("roche", "FalaisesN", [r for r in R if r[2] >= D], cap=2, col_exact=D + 8)
    massif("roche", "FalaisesO", [r for r in R if r[1] <= -D and r[2] < D], cap=2, col_exact=D + 8)
    massif("roche", "FalaisesE", [r for r in R if r[0] >= D and r[2] < D], cap=2, col_exact=D + 8)
    # promontoires au sud (hors arène) : la falaise descend vers la mer en avançant vers le large (crique)
    P = []
    for cote in (-1, 1):
        for (y0, y1, h, avance) in [(-D - 8, -D, 20, 0), (-D - 16, -D - 8, 16, 4), (-D - 24, -D - 16, 16, 8),
                                    (-D - 32, -D - 24, 12, 12), (-D - 40, -D - 32, 12, 8), (-D - 48, -D - 40, 8, 4),
                                    (-D - 56, -D - 48, 4, 0)]:
            for (a, b, dh) in ((D - avance, D + 8, 0), (D + 8, D + 20, 4), (D + 20, E, 8)):
                x0, x1 = (a, b) if cote > 0 else (-b, -a)
                P.append((x0, x1, y0, y1, h + dh))
    massif("roche", "Promontoires", P, cap=2, col=False)

falaises()

# digue basse de rochers (sud-ouest, hors arène) : hauteur 4, quelques blocs à 6 ; la mer derrière
DIGUE_X1 = 8
_dig = []
for k, x in enumerate(range(-D, DIGUE_X1, 4)):
    h = 6 if (k % 9 in (3, 4, 5) or x >= DIGUE_X1 - 4) else 4
    _dig.append((x, x + 4, -D - 4, -D, h))
    _dig.append((x, x + 4, -D - 8, -D - 4, h - 2 if (k // 2) % 2 else h))
massif("roche", "Digue", _dig, col_exact=D + 4)

# plage hors arène (sud) : bande de sable qui descend sous la mer
box("sable", "Plage", -D, D, -D - 26, -D, -4, -0.5, sym=False, col=False)

# =========================================================================================================
# LA VIGIE (centre, déjà symétrique) : plateforme à 8 sur 4 pieds, cabine jaune, toit corail, 2 rampes en moulinet
# =========================================================================================================
PL_B, PL_H = 6.5, 8.0
for sx in (-1, 1):
    for sy in (-1, 1):
        box("deco", "Centre", *sorted((sx * 8, sx * 12)), *sorted((sy * 8, sy * 12)), 0, PL_B, sym=False, case="blanc",
            rgb=PALETTE[CASE["blanc"]][1])
box("bois", "Centre", -12, 12, -12, 12, PL_B, PL_H, sym=False, uv="x")
box("deco", "Centre", -12, 12, -12, 12, PL_H, PL_H + 2.5, sym=False, case="blanc", rgb=PALETTE[CASE["blanc"]][1],
    trous=[(-11, 11, -11, 11, PL_H - 1, PL_H + 3.5), (10, 13, -8, 0, PL_H - 1, PL_H + 3.5), (-13, -10, 0, 8, PL_H - 1, PL_H + 3.5)])
cabane("jaune", "Centre", -6, 6, -6, 6, portes=[("N", -2, 2), ("S", -2, 2)], fenetres=[], volets=[("E", -3, 3), ("O", -3, 3)],
       h=8, faitage="y", sym=False, base=PL_H, toit_fam="corail")
rampe("bois", "Centre", 12, 36, -8, 0, 0, PL_H, "-x", sym=False, uv="x")
rampe("bois", "Centre", -36, -12, 0, 8, 0, PL_H, "+x", sym=False, uv="x")
deco("drapeau", "Centre", sym=False, x=0, y=0, z=PL_H + 8 + 12 * 0.32)
box("bois", "Centre", -4, 4, -4, 4, 0, PL_B, sym=False, uv="z")       # remise sous la plateforme (coupe les lignes N-S / E-O)

# =========================================================================================================
# PROMENADE EN PLANCHES (sud, + sa jumelle au nord) ; z = 4 : on y saute depuis le sable (4 < 6,6) ou par les rampes
# =========================================================================================================
PROM = 4.0
box("bois", "PromenadeS", 4, D + 4, -D - 2, -D + 12, 0, PROM, sym=False, uv="x")
box("bois", "PromenadeN", -D - 4, -4, D - 12, D + 4, 0, PROM, sym=False, uv="x")
rampe("bois", "PromenadeS", -12, 4, -D, -D + 12, 0, PROM, "+x", sym=False, uv="x")
rampe("bois", "PromenadeN", -4, 12, D - 12, D, 0, PROM, "-x", sym=False, uv="x")
rampe("bois", "PromenadeS", 80, 88, -D + 12, -D + 24, 0, PROM, "-y", sym=False, uv="y")
rampe("bois", "PromenadeN", -88, -80, D - 24, D - 12, 0, PROM, "+y", sym=False, uv="y")
# kiosque fermé posé sur la promenade (turquoise au sud, corail au nord)
cabane("turquoise", "PromenadeS", 28, 40, -D - 1, -D + 6, portes=[], fenetres=[], h=7, faitage="x", sym=False, base=PROM,
       volets=[("N", 30, 38)])
cabane("corail", "PromenadeN", -40, -28, D - 6, D + 1, portes=[], fenetres=[], h=7, faitage="x", sym=False, base=PROM,
       volets=[("S", -38, -30)])
# 2e cabane sur chaque promenade (location de transats) : casse la grande ligne le long des planches
cabane("jaune", "PromenadeS", 64, 72, -D - 1, -D + 6, portes=[], fenetres=[], h=7, faitage="x", sym=False, base=PROM,
       volets=[("N", 66, 70)])
cabane("turquoise", "PromenadeN", -72, -64, D - 6, D + 1, portes=[], fenetres=[], h=7, faitage="x", sym=False, base=PROM,
       volets=[("S", -70, -66)])
# rambarde blanche côté mer (hors arène), coupée derrière le kiosque
for (xa, xb) in ((DIGUE_X1, 28), (40, 64), (72, D + 2)):
    trous = []
    x = xa
    while x + 4 <= xb:
        trous.append((x + 1, x + 4, -D - 2, -D + 1, PROM + 0.6, PROM + 2.0))
        x += 4
    box("deco", "PromenadeS", xa, xb, -D - 1, -D, PROM, PROM + 2.5, trous=trous, sym=False, case="blanc", col=False,
        rgb=PALETTE[CASE["blanc"]][1])

# =========================================================================================================
# RANGÉES DE CABINES DE BAIN (blocs fermés colorés, porte blanche en relief creux, un seul toit blanc par rangée)
# =========================================================================================================
def rangee_cabines(zone, x0, y0, couleurs, axe="x", face="N", larg=4, prof=4, h=7, pente=0.5, sym=True, fam2=None):
    # cabines côte à côte le long de l'axe ; chacune a SA couleur (famille) ; porte = cadre blanc affleurant dans une
    # niche de 0,6 (visuel), le fond de niche = la porte, de la couleur de la cabine. Tenons cachés aux jointures.
    n = len(couleurs)
    L = n * larg
    x1, y1 = (x0 + L, y0 + prof) if axe == "x" else (x0 + prof, y0 + L)
    for k, fam in enumerate(couleurs):
        if axe == "x":
            a0, a1, b0, b1 = x0 + k * larg, x0 + (k + 1) * larg, y0, y1
        else:
            a0, a1, b0, b1 = x0, x1, y0 + k * larg, y0 + (k + 1) * larg
        # niche de la porte (1,6 x 5) sur la face avant
        if face in ("N", "S"):
            pa, pb = (a0 + a1) / 2 - 1.3, (a0 + a1) / 2 + 1.3
            yf = b1 if face == "N" else b0
            sgn = 1 if face == "N" else -1
            niche = (pa, pb, *sorted((yf - sgn * 0.6, yf + sgn * 1)), -1, 5.6)
            cadre = (pa, pb, *sorted((yf - sgn * 0.7, yf)), 0, 5.6)
            vide = (pa + 0.5, pb - 0.5, *sorted((yf - sgn * 0.8, yf + sgn * 1)), -1, 5.1)
        else:
            pa, pb = (b0 + b1) / 2 - 1.3, (b0 + b1) / 2 + 1.3
            xf = a1 if face == "E" else a0
            sgn = 1 if face == "E" else -1
            niche = (*sorted((xf - sgn * 0.6, xf + sgn * 1)), pa, pb, -1, 5.6)
            cadre = (*sorted((xf - sgn * 0.7, xf)), pa, pb, 0, 5.6)
            vide = (*sorted((xf - sgn * 0.8, xf + sgn * 1)), pa + 0.5, pb - 0.5, -1, 5.1)
        f2 = None
        if fam2:
            f2 = fam2[k]
        box(fam, zone, a0, a1, b0, b1, 0, h, creux=[niche], sym=sym, fam2=f2)
        box("deco", zone, *cadre, trous=[vide], sym=sym, visuel=True, case="blanc")
        if k > 0:   # tenon caché à la jointure entre 2 cabines (couleurs différentes = meshes différents)
            if axe == "x":
                box("deco", zone, a0 - 0.5, a0 + 0.5, b0 + 0.3, b1 - 0.3, -0.5, h - 0.3, sym=sym, visuel=True, case="blanc")
            else:
                box("deco", zone, a0 + 0.3, a1 - 0.3, b0 - 0.5, b0 + 0.5, -0.5, h - 0.3, sym=sym, visuel=True, case="blanc")
    larg_toit = prof
    toit("bois", zone, x0, x1, y0, y1, h, h + larg_toit * pente, "x" if axe == "x" else "y", sym=sym)
    box("deco", zone, x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h - 0.5, h + 0.1, sym=sym, visuel=True, case="blanc")

def dune(zone, rects, coeurs=(), hc=12, sym=True):
    # dune en blocs de 4 de haut (couvert à hauteur de poitrine) ; ses « coeurs » sont des rochers de grès de 12 qui
    # sortent du sable (couvert plein, trop haut pour y grimper depuis la dune : 12 - 4 > saut 6,6)
    trou = set()
    for (x0, x1, y0, y1) in coeurs:
        for i in range(x0 // 4, x1 // 4):
            for j in range(y0 // 4, y1 // 4):
                trou.add((i, j))
    m = massif("sable", zone, [r + (4,) for r in rects], sym=sym, bas=-ENTERRE)
    for c in trou:
        m["cells"].pop(c, None)
    if coeurs:
        massif("roche", "RocherS", [r + (hc,) for r in coeurs], sym=sym, bas=-ENTERRE)
    # touffes d'oyats sur le dessus (herbe des dunes, 1,2 à 1,8 de haut : ne cache personne, ne bloque rien)
    deco("oyats", zone, sym=sym, rects=[tuple(r) for r in rects], z=4.0, graine=len(DECOR))
    return m

# =========================================================================================================
# L'INTÉRIEUR EN ZONES (passe 2) : peu d'éléments, plus grands et voulus, séparés par des allées de sable.
#   - la place de la Vigie au centre (posée plus haut) ;
#   - le VILLAGE au sud-ouest (nord-est = rotation) : cabanes sur une trame de 12 et ruelles de 8 ;
#   - la PLAGE DU SUD (milieu) : barque échouée, kiosque à glaces (+ chariot), glacière ;
#   - les DUNES au sud-est (nord-ouest = rotation) : 2 longues dunes basses (4) ;
#   - 2 ROCHERS à gradins (4 -> 8) avec perchoir par moitié : à l'est contre l'allée du mur, et au sud-est de la place ;
#   - la GRANDE RANGÉE de cabines de bain au sud-ouest de la place (mur coloré de 24) ;
#   - entre les zones : allées de sable dégagées.
# Thème plage à l'intérieur = seulement des choses SOLIDES (cabines, glacières, barque, kiosque) ; serviettes à plat.
# =========================================================================================================
# --- le village (trame : colonnes x -100/-88 | ruelle | -80/-68 | ruelle | -60/-48 ; mêmes rangées en y) ---
cabane("corail", "CabanesS", -100, -88, -100, -88, portes=[("E", -96, -92)], fenetres=[], volets=[("N", -96, -92)],
       fam2="turquoise")
rangee_cabines("CabanesS", -80, -100, ["turquoise", "jaune", "corail"], face="N", fam2=["jaune", "corail", "turquoise"])
cabane("turquoise", "CabanesS", -60, -48, -100, -88, portes=[], fenetres=[], volets=[("N", -56, -52)], fam2="jaune")
deco("surf", "CabanesS", x0=-100, x1=-97, y0=-78, y1=-70, cols=[(-100, -97, -78, -70, 0, 7)], rgb=(255, 110, 90))
cabane("jaune", "CabanesS", -80, -68, -80, -68, portes=[("S", -76, -72), ("E", -76, -72)], fenetres=[], fam2="corail")
cabane("corail", "CabanesS", -60, -48, -80, -68, portes=[], fenetres=[], volets=[("O", -76, -72)], fam2="turquoise")
cabane("turquoise", "CabanesS", -100, -88, -60, -48, portes=[], fenetres=[], volets=[("E", -56, -52)], fam2="jaune")
rangee_cabines("CabanesS", -80, -60, ["corail", "turquoise", "jaune"], face="S", fam2=["turquoise", "jaune", "corail"])
cabane("jaune", "CabanesS", -60, -48, -60, -48, portes=[], fenetres=[], volets=[("N", -56, -52), ("E", -56, -52)], fam2="corail")

# --- la grande rangée de cabines au sud-ouest de la place (coupe la diagonale sud-ouest / nord-est) ---
rangee_cabines("CentreS", -44, -36, ["jaune", "corail", "turquoise", "jaune", "corail", "turquoise"], face="S",
               fam2=["turquoise", "jaune", "corail", "turquoise", "jaune", "corail"])

# --- la rangée de l'est (entre les 2 rochers, face à la place) ---
rangee_cabines("CentreS", 48, -36, ["turquoise", "jaune", "corail", "turquoise", "jaune", "corail"], axe="y", face="O",
               fam2=["corail", "turquoise", "jaune", "corail", "turquoise", "jaune"])

# --- la plage du sud : rangée de cabines de bain côté village, barque, kiosque à glaces, dune, glacière ---
rangee_cabines("CentreS", -36, -68, ["corail", "turquoise", "jaune", "corail", "turquoise", "jaune"], axe="y", face="O",
               fam2=["jaune", "corail", "turquoise", "jaune", "corail", "turquoise"])
dune("DunesS", [(-4, 4, -84, -64)])
deco("barque", "CentreS", x0=-36, x1=-20, y0=-88, y1=-81, h=4.5,
     cols=[(-36, -23, -88, -81, 0, 2.4), (-36, -23, -86.6, -82.4, 2.4, 4.5), (-23, -20, -86, -83, 0, 3.3)],
     rgb=(40, 180, 178))
bloc("jaune", "CentreS", -4, 8, -52, -44, h=7, volets=[("S", 0, 4), ("N", 0, 4)], fam2="corail")
deco("cornet", "CentreS", x=2, y=-48, z=7.6, cols=[(0.6, 3.4, -49.4, -46.6, 7.6, 12.6)], rgb=PALETTE[CASE["rose"]][1])
deco("chariot", "CentreS", x0=-12, x1=-4, y0=-52, y1=-48, cols=[(-12, -4, -52, -48, 0, 4)], rgb=(255, 150, 170))
deco("glaciere", "CentreS", x0=16, x1=22, y0=-82, y1=-78, c="rouge",
     cols=[(16, 22, -82, -78, 0, 4)], rgb=PALETTE[CASE["rouge"]][1])
deco("serviette", "CentreS", x0=-16, x1=-11, y0=-94, y1=-91.5, c1="jaune", c2="blanc", cols=[])
deco("serviette", "CentreS", x0=-44, x1=-41.5, y0=-96, y1=-91, c1="corail", c2="blanc", cols=[])

# --- les dunes du sud-est ---
dune("DunesS", [(40, 80, -76, -68)])
dune("DunesS", [(64, 92, -56, -48)])

# --- les rochers : à l'est (gradins côté ouest et sud) et au sud-est de la place (gradins côté nord-ouest) ---
massif("roche", "RocherE", [(68, 84, -8, 16, 8), (84, 100, -8, 4, 8), (56, 68, -8, 4, 4), (68, 76, -16, -8, 4)], sym=True,
       bas=-ENTERRE)
massif("roche", "RocherS", [(20, 40, -48, -36, 8), (16, 20, -48, -40, 4), (28, 36, -36, -32, 4)], sym=True, bas=-ENTERRE)
deco("surf", "DunesS", x0=97, x1=100, y0=-40, y1=-32, cols=[(97, 100, -40, -32, 0, 7)], rgb=(255, 110, 90))

# =========================================================================================================
# HORS DE L'ARÈNE (sym = False, sans collision) : ponton qui part de la promenade sud dans la mer, épis en bois,
# ligne de bouées, écume au bord de l'eau, parasols sur la plage derrière la digue, palmiers sur les falaises
# =========================================================================================================
box("bois", "PromenadeS", 48, 54, -156, -102, 3.2, 4.0, sym=False, col=False, uv="y")
box("bois", "PromenadeS", 42, 60, -166, -156, 3.2, 4.0, sym=False, col=False, uv="x")
for _y in range(-110, -158, -8):
    for _x in (48, 53.2):
        box("bois", "PromenadeS", _x, _x + 0.8, _y - 0.8, _y, -4, 3.2, sym=False, col=False, uv="z")
for _x in (42, 50, 59.2):
    box("bois", "PromenadeS", _x, _x + 0.8, -166, -165.2, -4, 3.2, sym=False, col=False, uv="z")
    box("bois", "PromenadeS", _x, _x + 0.8, -156.8, -156, -4, 3.2, sym=False, col=False, uv="z")
deco("barque_flot", "Mer", sym=False, x0=62, x1=74, y0=-163, y1=-158)
for _k, _xe in enumerate((-72, -32)):
    for _n in range(16):
        _h = (0.5, 1.1, 0.8, 1.4, 0.7, 1.2)[(_n + _k) % 6]
        box("bois", "Plage", _xe, _xe + 1.2, -125 - _n * 1.6 - 1.2, -125 - _n * 1.6, -4, Z_MER + _h, sym=False, col=False, uv="z")
deco("bouees", "Mer", sym=False, y=-196, x0=-180, x1=180, pas=12)
box("deco", "Mer", -100, 100, -127.5, -126, Z_MER - 0.3, Z_MER + 0.15, sym=False, col=False, case="blanc")
deco("parasol", "Plage", sym=False, x=-78, y=-116, z=-0.5, c1="jaune", c2="blanc", serv=(-75, -70, -119, -116.5, "turquoise", "blanc"))
deco("parasol", "Plage", sym=False, x=-40, y=-118, z=-0.5, c1="corail", c2="blanc", serv=(-37, -32, -121, -118.5, "rouge", "blanc"))
deco("parasol", "Plage", sym=False, x=-6, y=-115, z=-0.5, c1="turquoise", c2="jaune", serv=(-3, 2, -118, -115.5, "jaune", "corail"))
for (_x, _y, _h, _a, _g) in ((-90, -113, 13, 200, 1), (-56, -121, 11, 160, 2), (66, -114, 12, 330, 3), (84, -121, 10, 20, 4)):
    deco("palmier", "Plage", sym=False, x=_x, y=_y, h=_h, cap=_a, graine=_g)
_g = 10
for _x in (-136, -108, -78, -46, -16, 18, 48, 80, 110, 138):
    deco("palmier", "FalaisesN", sym=False, x=_x + (_g % 3) * 2 - 2, y=D + 14 + (_g % 2) * 3, h=11 + (_g * 7) % 5,
         cap=250 + (_g * 37) % 40, graine=_g)
    _g += 1
for _x in (-120, -64, -6, 52, 112):
    deco("palmier", "FalaisesN", sym=False, x=_x, y=D + 34 + (_g % 3) * 3, h=12 + (_g * 5) % 4, cap=(_g * 53) % 360, graine=_g)
    _g += 1
for _c, _z in ((-1, "FalaisesO"), (1, "FalaisesE")):
    for _y in (-84, -52, -20, 12, 44, 76):
        deco("palmier", _z, sym=False, x=_c * (D + 14 + (_g % 2) * 3), y=_y + (_g % 3) * 2, h=11 + (_g * 7) % 5,
             cap=(180 if _c > 0 else 0) + 70 + (_g * 31) % 40, graine=_g)
        _g += 1
    for _y in (-60, 24):
        deco("palmier", _z, sym=False, x=_c * (D + 36), y=_y, h=12, cap=(_g * 53) % 360, graine=_g)
        _g += 1
for _c in (-1, 1):
    for (_y, _dx) in ((-112, 14), (-136, 18)):
        deco("palmier", "Promontoires", sym=False, x=_c * (D + _dx), y=_y, h=10 + _g % 3, cap=(_g * 71) % 360, graine=_g)
        _g += 1

# =========================================================================================================
# ROTATION DE 180° : (x, y) -> (-x, -y)
# =========================================================================================================
def tourner(p):
    r6 = lambda t: (-t[1], -t[0], -t[3], -t[2], t[4], t[5])
    opt = dict(p[-1])
    if "fam2" in opt:
        fam = opt.pop("fam2")
    else:
        fam = p[1]
    if "trous_col" in opt:
        opt["trous_col"] = [r6(t) for t in opt["trous_col"]]
    if p[0] == "box":
        _, _f, zone, x0, x1, y0, y1, z0, z1, trous, creux, s, _o = p
        return ["box", fam, zone[:-1] + "N" if zone.endswith("S") else zone + "_N", -x1, -x0, -y1, -y0, z0, z1,
                [r6(t) for t in trous], [r6(t) for t in creux], False, opt]
    if p[0] == "rampe":
        _, _f, zone, x0, x1, y0, y1, zb, zh, haut, s, _o = p
        inv = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y"}[haut]
        return ["rampe", fam, zone[:-1] + "N" if zone.endswith("S") else zone + "_N", -x1, -x0, -y1, -y0, zb, zh, inv, False, opt]
    _, _f, zone, x0, x1, y0, y1, zb, zh, axe, s, _o = p
    return ["toit", fam, zone[:-1] + "N" if zone.endswith("S") else zone + "_N", -x1, -x0, -y1, -y0, zb, zh, axe, False, opt]

def zone_n(zone):
    return zone[:-1] + "N" if zone.endswith("S") else zone + "_N"

_tournees = []
for p in PIECES:
    if p[-2]:
        q = tourner(p)
        _tournees.append(q)
        if id(p) in VISUEL:
            VISUEL.add(id(q))
PIECES += _tournees
for m in list(MASSIFS):
    if m["sym"]:
        MASSIFS.append(dict(m, zone=zone_n(m["zone"]), cells={(-i - 1, -j - 1): h for (i, j), h in m["cells"].items()},
                            sym=False, fam=m["fam2"] or m["fam"]))
for d in list(DECOR):
    if d["sym"]:
        prm = dict(d["params"])
        for (a, b) in (("x0", "x1"), ("y0", "y1")):
            if a in prm:
                prm[a], prm[b] = -prm[b], -prm[a]
        for k in ("x", "y"):
            if k in prm:
                prm[k] = -prm[k]
        prm["rot"] = prm.get("rot", 0) + 180
        prm["variante"] = 1
        DECOR.append(dict(d, zone=zone_n(d["zone"]), sym=False, params=prm, orig=d["params"], tourne=True,
                          cols=[(-c[1], -c[0], -c[3], -c[2], c[4], c[5]) for c in d["cols"]]))

# points d'apparition (x, y, hauteur du sol) : 8 dessinés + leur rotation = 16
SPAWNS = [(-92, -76, 0), (-92, -36, 0), (-64, -92, 0), (24, -94, PROM), (94, -82, 0), (92, -28, 0), (40, -56, 0), (-40, -42, 0)]
SPAWNS += [(-x, -y, z) for (x, y, z) in SPAWNS]
# barils explosifs (x, y) : posés par le serveur (même modèle que GRIDLOCK / PORT CARGO)
BARILS = [(32, -24), (-24, -60), (56, -84)]
BARILS += [(-x, -y) for (x, y) in BARILS]

# ---------------------------------------------------------------------------------------------------------
# COLLISIONS : boîtes exactes (un bloc troué est découpé en rectangles pleins), rampes, massifs (rectangles)
# ---------------------------------------------------------------------------------------------------------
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
    meilleur = None
    for ordre in ((4, 0, 2), (4, 2, 0), (0, 2, 4), (0, 4, 2), (2, 0, 4), (2, 4, 0)):
        cel = [list(c) for c in cellules]
        for axe in ordre:           # fusion des cellules voisines (par groupes alignés, triés le long de l'axe)
            autres = [i for i in (0, 2, 4) if i != axe]
            groupes = {}
            for c in cel:
                groupes.setdefault(tuple(c[i] for i in autres) + tuple(c[i + 1] for i in autres), []).append(c)
            cel = []
            for g in groupes.values():
                g.sort(key=lambda c: c[axe])
                cur = g[0]
                for c in g[1:]:
                    if c[axe] == cur[axe + 1]:
                        cur[axe + 1] = c[axe + 1]
                    else:
                        cel.append(cur)
                        cur = c
                cel.append(cur)
        if meilleur is None or len(cel) < len(meilleur):
            meilleur = cel
    return [tuple(c) for c in meilleur]

def rects_massif(cells):
    # décomposition gloutonne des cellules (4 x 4) de même hauteur en rectangles
    rest = dict(cells)
    out = []
    while rest:
        (i, j), h = min(rest.items(), key=lambda kv: (kv[0][1], kv[0][0]))
        i1 = i
        while (i1 + 1, j) in rest and rest[(i1 + 1, j)] == h:
            i1 += 1
        j1 = j
        while all((ii, j1 + 1) in rest and rest[(ii, j1 + 1)] == h for ii in range(i, i1 + 1)):
            j1 += 1
        for ii in range(i, i1 + 1):
            for jj in range(j, j1 + 1):
                del rest[(ii, jj)]
        out.append((i * 4, (i1 + 1) * 4, j * 4, (j1 + 1) * 4, h))
    return out

def couleur_col(fam, opt):
    if "rgb" in opt:
        return list(opt["rgb"])
    if fam == "deco":
        return list(PALETTE[CASE[opt.get("case", "blanc")]][1])
    return list(COULEURS[fam])

def vers_roblox(x, y, z):
    # FBX -Z avant / Y haut : Blender (x, y, z) -> Roblox (x, z, -y)  (vérifié avec les marqueurs à l'import)
    return [round(x, 3), round(z, 3), round(-y, 3)]

PROFONDEUR_COL = 20   # collisions des falaises : gradin de face + gradin du milieu (au-delà : personne n'y tire)

_CACHE = {}
def solides():
    if "solides" not in _CACHE:
        _CACHE["solides"] = _solides()
    return _CACHE["solides"]

def _solides():
    # toutes les collisions en coordonnées Blender : ("box", x0..z1, fam, rgb) ou ("rampe", x0..z1, haut, fam, rgb)
    out = []
    for p in PIECES:
        if id(p) in VISUEL or p[-1].get("col") is False:
            continue
        opt = p[-1]
        if p[0] == "box":
            _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s, _o = p
            for b in decouper(x0, x1, y0, y1, z0, z1, opt.get("trous_col", trous)):
                out.append(("box", b, fam, couleur_col(fam, opt)))
        elif p[0] == "rampe":
            _, fam, zone, x0, x1, y0, y1, zb, zh, haut, _s, _o = p
            out.append(("rampe", (x0, x1, y0, y1, zb, zh), haut, fam, couleur_col(fam, opt)))
        else:   # toit à 2 pentes = 2 rampes dos à dos
            _, fam, zone, x0, x1, y0, y1, zb, zh, axe, _s, _o = p
            if axe == "x":
                ym = (y0 + y1) / 2
                out.append(("rampe", (x0, x1, y0, ym, zb, zh), "+y", fam, couleur_col(fam, opt)))
                out.append(("rampe", (x0, x1, ym, y1, zb, zh), "-y", fam, couleur_col(fam, opt)))
            else:
                xm = (x0 + x1) / 2
                out.append(("rampe", (x0, xm, y0, y1, zb, zh), "+x", fam, couleur_col(fam, opt)))
                out.append(("rampe", (xm, x1, y0, y1, zb, zh), "-x", fam, couleur_col(fam, opt)))
    for m in MASSIFS:
        if not m["col"]:
            continue
        lim = m.get("col_exact") or 1e9
        dist = lambda c: max(abs(c[0] * 4 + 2), abs(c[1] * 4 + 2))
        cells = {c: h for c, h in m["cells"].items() if dist(c) < lim}
        for (x0, x1, y0, y1, h) in rects_massif(cells):
            out.append(("box", (x0, x1, y0, y1, 0, h), m["fam"], list(COULEURS[m["fam"]])))
        loin = {c: h for c, h in m["cells"].items() if lim <= dist(c) < D + PROFONDEUR_COL}
        if loin:
            xs = [c[0] for c in loin]
            ys = [c[1] for c in loin]
            out.append(("box", (min(xs) * 4, max(xs) * 4 + 4, min(ys) * 4, max(ys) * 4 + 4, 0, min(loin.values())),
                        m["fam"], list(COULEURS[m["fam"]])))
    for d in DECOR:
        rgb = d["params"].get("rgb", (200, 200, 200))
        for c in d["cols"]:
            out.append(("box", c, "deco", list(rgb)))
    return out

def collisions():
    out = []
    for s in solides():
        if s[0] == "box":
            (a0, a1, b0, b1, c0, c1), fam, rgb = s[1], s[2], s[3]
            out.append({"t": "box", "c": vers_roblox((a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2),
                        "s": [round(a1 - a0, 3), round(c1 - c0, 3), round(b1 - b0, 3)], "fam": fam, "rgb": rgb})
        else:
            (x0, x1, y0, y1, zb, zh), haut, fam, rgb = s[1], s[2], s[3], s[4]
            out.append({"t": "rampe", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (zb + zh) / 2),
                        "s": [round(x1 - x0, 3), round(zh - zb, 3), round(y1 - y0, 3)], "haut": haut, "fam": fam, "rgb": rgb})
    return out

# ---------------------------------------------------------------------------------------------------------
# CONTRÔLES AUTOMATIQUES (verifs.txt)
# ---------------------------------------------------------------------------------------------------------
def boites_occultantes(marches=6):
    # boîtes pour les tests de place / de vue : les rampes sont découpées en marches
    bx = []
    for s in solides():
        if s[0] == "box":
            bx.append(s[1])
        else:
            (x0, x1, y0, y1, zb, zh), haut = s[1], s[2]
            for k in range(marches):
                f0, f1 = k / marches, (k + 1) / marches
                z = zb + (zh - zb) * (k + 0.5) / marches      # hauteur au milieu de la marche (léger, dans les 2 sens)
                if haut == "+x":
                    bx.append((x0 + (x1 - x0) * f0, x0 + (x1 - x0) * f1, y0, y1, zb, z))
                elif haut == "-x":
                    bx.append((x1 - (x1 - x0) * f1, x1 - (x1 - x0) * f0, y0, y1, zb, z))
                elif haut == "+y":
                    bx.append((x0, x1, y0 + (y1 - y0) * f0, y0 + (y1 - y0) * f1, zb, z))
                else:
                    bx.append((x0, x1, y1 - (y1 - y0) * f1, y1 - (y1 - y0) * f0, zb, z))
    return bx

def verifier_chevauchements():
    # deux pièces qui se chevauchent en volume DANS l'arène = faces superposées (scintillement) : doit être vide.
    # (les tenons cachés et les ancrages dans la falaise, hors de l'arène, ne comptent pas)
    sol = []
    for i, p in enumerate(PIECES):
        if id(p) in VISUEL or p[2] in ("Sol", "Plage"):
            continue
        if p[0] == "box":
            sol += [(i, p[1], p[2], b) for b in decouper(*p[3:9], p[9])]
        else:
            sol.append((i, p[1], p[2], tuple(p[3:9])))
    for k, m in enumerate(MASSIFS):
        for r in rects_massif(m["cells"]):
            sol.append((1000 + k, m["fam"], m["zone"], (r[0], r[1], r[2], r[3], 0, r[4])))
    for k, d in enumerate(DECOR):
        for c in d["cols"]:
            sol.append((5000 + k, "deco", d["zone"], c))
    def clip(b):
        return (max(b[0], -D), min(b[1], D), max(b[2], -D), min(b[3], D), b[4], b[5])
    soucis = []
    E = 0.15
    sol = [(i, f, z, clip(b)) for (i, f, z, b) in sol]
    for a in range(len(sol)):
        ia, fa, za, A = sol[a]
        if A[1] - A[0] <= 0 or A[3] - A[2] <= 0:
            continue
        for b in range(a + 1, len(sol)):
            ib, fb, zb, B = sol[b]
            if ia == ib:
                continue
            if all(min(A[k + 1], B[k + 1]) - max(A[k], B[k]) > E for k in (0, 2, 4)):
                soucis.append((fa, za, A, fb, zb, B))
    return soucis

def sols():
    # surfaces où l'on se tient : (x0, x1, y0, y1, z) = dessus des boîtes et des massifs (sans rien au-dessus)
    s = [(-D, D, -D, D, 0.0)]
    for b in boites_occultantes(1):
        s.append((b[0], b[1], b[2], b[3], b[5]))
    return s

def hauteur_sol(x, y, bx, zmax=1e9):
    # plus haute surface sous (x, y) qui ne dépasse pas zmax (0 = sable de l'arène)
    h = 0.0
    for b in bx:
        if b[0] <= x <= b[1] and b[2] <= y <= b[3] and b[5] <= zmax + 0.01:
            h = max(h, b[5])
    return h

def libre(x, y, z, bx, dx=2.0, h0=0.45, h1=5.95):
    # boîte du serveur : 4 x 5,5 x 4 centrée à (x, z + 3,2, y)
    for (a0, a1, b0, b1, c0, c1) in bx:
        if a0 < x + dx and a1 > x - dx and b0 < y + dx and b1 > y - dx and c0 < z + h1 and c1 > z + h0:
            return False
    return abs(x) <= D - dx and abs(y) <= D - dx

def verifier_places():
    bx = boites_occultantes()
    out = []
    for s in SPAWNS:
        x, y, z = s
        hs = hauteur_sol(x, y, bx, z + 0.5)
        out.append(("spawn", s, libre(x, y, z, bx) and abs(hs - z) < 0.01, hs))
    for b in BARILS:
        x, y = b
        ok = libre(x, y, 0, bx, 2.0, 0.05, 5.0) and hauteur_sol(x, y, bx, 0.5) == 0 and max(abs(x), abs(y)) <= D - 8
        ok = ok and all(math.hypot(x - s[0], y - s[1]) >= 8 for s in SPAWNS)
        out.append(("baril", b, ok, 0))
    return out

def distances_spawns():
    dmin = []
    for i, a in enumerate(SPAWNS):
        d = min(math.dist(a, b) for j, b in enumerate(SPAWNS) if j != i)
        dmin.append(d)
    return dmin

def accessibles():
    # carte des étages ATTEIGNABLES (grille de 1 stud) : on part du sable, on passe d'une case à la voisine si la
    # marche fait au plus 4,6 (saut 6,6 avec de la marge) et qu'on y tient debout ; les rampes sont des marches.
    # -> {(i, j, z)} ; i, j = case de 1 stud (x = -D + i + 0,5)
    if "acc" in _CACHE:
        return _CACHE["acc"]
    import numpy as np
    bx = boites_occultantes(8)
    N = 2 * D
    niv = {}
    for b in bx:
        if b[5] <= 0.01:
            continue
        i0, i1 = max(int(math.ceil(b[0] + D - 0.5)), 0), min(int(math.floor(b[1] + D - 0.5)), N - 1)
        j0, j1 = max(int(math.ceil(b[2] + D - 0.5)), 0), min(int(math.floor(b[3] + D - 0.5)), N - 1)
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                niv.setdefault((i, j), set()).add(round(b[5], 2))
    def debout(i, j, z):
        x, y = -D + i + 0.5, -D + j + 0.5
        return libre(x, y, z, bx, 0.45, 0.3, 5.0)
    vus = set()
    pile = [(i, j, 0.0) for i in range(N) for j in range(N) if debout(i, j, 0.0)]
    vus.update(pile)
    while pile:
        i, j, z = pile.pop()
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, c = i + di, j + dj
            if not (0 <= a < N and 0 <= c < N):
                continue
            for z2 in [0.0] + sorted(niv.get((a, c), ())):
                if (a, c, z2) in vus or z2 - z > 4.6:
                    continue
                if debout(a, c, z2):
                    vus.add((a, c, z2))
                    pile.append((a, c, z2))
    _CACHE["acc"] = vus
    return vus

def points_joueurs(pas=4.0):
    # positions où un joueur tient debout, à tous les étages ATTEIGNABLES (sable, sous la tour, promenade,
    # plateformes, dunes, rochers qu'on gravit). Pas les toits, les rambardes ni les blocs de 8 sans marche.
    acc = accessibles()
    bx = boites_occultantes()
    pts = []
    xs = [x for x in [-D + 2 + k * pas for k in range(int((2 * D - 3) // pas) + 1)] if x <= D - 2]
    for x in xs:
        for y in xs:
            i, j = int(x + D), int(y + D)
            niveaux = {0.0}
            for b in bx:
                if b[0] <= x <= b[1] and b[2] <= y <= b[3] and b[5] > 0.01:
                    niveaux.add(round(b[5], 2))
            for z in sorted(niveaux):
                if (i, j, z) in acc and libre(x, y, z, bx, 1.2, 0.45, 5.5):
                    pts.append((x, y, z))
    return pts

def vues(pas=4.0, seuil=90.0, h_a=3.0, h_b=3.0):
    # plus longues lignes de vue dégagées entre 2 joueurs. Par défaut poitrine (sol + 3) -> poitrine : une ligne qui
    # passe au-dessus d'un couvert à hauteur de poitrine n'est pas « dégagée » (on s'abrite derrière).
    # h_a = h_b = 4,5 : têtes (yeux -> yeux), pour info.
    import numpy as np
    bx = np.array(boites_occultantes(), dtype=np.float64)
    pts = np.array(points_joueurs(pas), dtype=np.float64)
    yeux = pts + np.array([0, 0, h_a])
    cibles = pts + np.array([0, 0, h_b])
    n = len(pts)
    I, J = np.triu_indices(n, 1)
    d = np.linalg.norm(pts[I, :2] - pts[J, :2], axis=1)
    m = d > seuil
    I, J, d = I[m], J[m], d[m]
    vis = np.ones(len(I), bool)
    lo = bx[:, [0, 2, 4]] - 0.05
    hi = bx[:, [1, 3, 5]] + 0.05
    for k0 in range(0, len(I), 4000):
        a = yeux[I[k0:k0 + 4000]][:, None, :]
        b = cibles[J[k0:k0 + 4000]][:, None, :]
        dv = b - a
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (lo[None] - a) / dv
            t2 = (hi[None] - a) / dv
        tmin = np.where(np.isnan(t1), -np.inf, np.minimum(t1, t2))
        tmax = np.where(np.isnan(t1), np.inf, np.maximum(t1, t2))
        # axes où le segment est parallèle : dedans ou dehors
        par = dv == 0
        dedans = (a >= lo[None]) & (a <= hi[None])
        tmin = np.where(par, np.where(dedans, -np.inf, np.inf), tmin)
        tmax = np.where(par, np.where(dedans, np.inf, -np.inf), tmax)
        ent = tmin.max(axis=2)
        sor = tmax.min(axis=2)
        coupe = (ent < sor) & (sor > 0.001) & (ent < 0.999)
        vis[k0:k0 + 4000] = ~coupe.any(axis=1)
    res = sorted([(float(d[k]), tuple(pts[I[k]]), tuple(pts[J[k]])) for k in np.nonzero(vis)[0]], reverse=True)
    return res

def passages_etroits():
    # trous de moins de 4 studs entre 2 collisions (ou une collision et l'enceinte) à hauteur du corps, là où il y a
    # un sol à ce niveau et que le trou n'est pas rempli par une 3e collision. Les rampes (on marche dessus) sont à part.
    bx = [s[1] for s in solides() if s[0] == "box"]
    tout = boites_occultantes(4)
    soucis = []
    bord = [(-D - 8, -D, -D - 8, D + 8, -10, 300), (D, D + 8, -D - 8, D + 8, -10, 300),
            (-D - 8, D + 8, -D - 8, -D, -10, 300), (-D - 8, D + 8, D, D + 8, -10, 300)]
    vus = set()
    for F in (0.0, 4.0, 8.0):
        obs = [b for b in bx + bord if b[4] < F + 5.5 and b[5] > F + 1.0]
        for i in range(len(obs)):
            A = obs[i]
            for j in range(i + 1, len(obs)):
                B = obs[j]
                dx = max(A[0] - B[1], B[0] - A[1])
                dy = max(A[2] - B[3], B[2] - A[3])
                if dx > 0 and dy > 0:
                    g = math.hypot(dx, dy)
                elif dx > 0:
                    g = dx
                elif dy > 0:
                    g = dy
                else:
                    continue
                if not (0.05 < g < 4.0):
                    continue
                # trou en diagonale (ou qui ne se voit que par un coin) : si l'un des 2 coins du « L » entre A et B
                # est plein, c'est un angle de pièce (on en ressort), pas un passage
                if (dx > 0 and dy > -0.5) or (dy > 0 and dx > -0.5):
                    xa_ = A[1] - 0.25 if A[1] <= B[0] + 0.5 else A[0] + 0.25
                    xb_ = B[1] - 0.25 if B[1] <= A[0] + 0.5 else B[0] + 0.25
                    ya_ = A[3] - 0.25 if A[3] <= B[2] + 0.5 else A[2] + 0.25
                    yb_ = B[3] - 0.25 if B[3] <= A[2] + 0.5 else B[2] + 0.25
                    zc = F + 3.0
                    if any(o[0] < cx_ < o[1] and o[2] < cy_ < o[3] and o[4] < zc < o[5]
                           for (cx_, cy_) in ((xa_, yb_), (xb_, ya_)) for o in obs):
                        continue
                # points du trou (milieu + 2 autres le long du recouvrement)
                tous = False      # recouvrement nul (2 pièces qui ne se touchent que par un coin / une arête) :
                                  # on teste les 2 côtés de l'arête, il faut que les 2 soient vides
                if dx > 0 and dy <= 0:
                    xm = (min(A[1], B[1]) + max(A[0], B[0])) / 2
                    ya, yb = max(A[2], B[2]), min(A[3], B[3])
                    if yb - ya < 0.5:
                        pts, tous = [(xm, ya - 0.3), (xm, ya + 0.3)], True
                    else:
                        pts = [(xm, ya + (yb - ya) * f) for f in (0.15, 0.5, 0.85)]
                elif dy > 0 and dx <= 0:
                    ym = (min(A[3], B[3]) + max(A[2], B[2])) / 2
                    xa, xb = max(A[0], B[0]), min(A[1], B[1])
                    if xb - xa < 0.5:
                        pts, tous = [(xa - 0.3, ym), (xa + 0.3, ym)], True
                    else:
                        pts = [(xa + (xb - xa) * f, ym) for f in (0.15, 0.5, 0.85)]
                else:
                    pts = [((min(A[1], B[1]) + max(A[0], B[0])) / 2, (min(A[3], B[3]) + max(A[2], B[2])) / 2)]
                if tous and any(o[0] < cx < o[1] and o[2] < cy < o[3] and o[4] < F + 3.0 < o[5]
                                for (cx, cy) in pts for o in tout):
                    continue
                trou = False
                for (cx, cy) in pts:
                    if abs(cx) >= D - 0.01 or abs(cy) >= D - 0.01:
                        continue
                    if abs(hauteur_sol(cx, cy, tout, F + 0.5) - F) > 0.01:
                        continue      # pas de sol à ce niveau ici
                    zc = F + 3.0
                    if any(o[0] < cx < o[1] and o[2] < cy < o[3] and o[4] < zc < o[5] for o in tout):
                        continue      # trou rempli par une autre collision
                    trou = (cx, cy)
                    break
                if trou:
                    cle = (F, round(trou[0]), round(trou[1]))
                    if cle in vus:
                        continue
                    vus.add(cle)
                    soucis.append((F, round(g, 2), (round(trou[0], 1), round(trou[1], 1)), A, B))
    return soucis

# ---------------------------------------------------------------------------------------------------------
# PNG sans dépendance (textures, plan brouillon) + plan brouillon vu de dessus (numpy, sans Blender)
# ---------------------------------------------------------------------------------------------------------
def ecrire_png(chemin, img):
    # img : tableau numpy (h, w, 3) uint8, ligne 0 = haut de l'image
    import zlib, struct
    h, w, _ = img.shape
    brut = b"".join(b"\x00" + img[r].tobytes() for r in range(h))
    def bloc(t, data):
        c = struct.pack(">I", len(data)) + t + data
        return c + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))

def plan_brouillon(chemin, lignes=()):
    import numpy as np
    S, L = 4, 170                      # 4 px par stud, de -170 à 170
    N = 2 * L * S
    img = np.zeros((N, N, 3), np.float32)
    img[:] = (40, 200, 210)            # mer
    def px(x, y):
        return int(round((x + L) * S)), int(round((L - y) * S))
    def rect(x0, x1, y0, y1, c, bord=None):
        a0, b1 = px(x0, y0)
        a1, b0 = px(x1, y1)
        a0, a1, b0, b1 = max(a0, 0), min(a1, N), max(b0, 0), min(b1, N)
        if a1 <= a0 or b1 <= b0:
            return
        img[b0:b1, a0:a1] = c
        if bord is not None:
            img[b0:b1, a0:a0 + 1] = bord; img[b0:b1, a1 - 1:a1] = bord
            img[b0:b0 + 1, a0:a1] = bord; img[b1 - 1:b1, a0:a1] = bord
    def teinte(fam, z, opt=None):
        if fam == "deco":
            c = PALETTE[CASE[(opt or {}).get("case", "blanc")]][1]
        else:
            c = COULEURS[fam]
        k = 0.62 + 0.38 * min(max(z, 0), 16) / 16
        return np.array(c, np.float32) * k
    rect(-D, D, -128, -104, (236, 210, 156))
    rect(-D, D, -D, D, np.array(COULEURS["sable"], np.float32) * 0.8)
    # tout ce qui se voit de dessus, trié par hauteur du dessus
    vus = []
    for m in MASSIFS:
        for (i, j), h in m["cells"].items():
            vus.append((h, (i * 4, i * 4 + 4, j * 4, j * 4 + 4), m["fam"], None, False))
    for p in PIECES:
        if id(p) in VISUEL or p[2] == "Sol":
            continue
        if p[0] == "box":
            for b in decouper(*p[3:9], p[9]):
                vus.append((b[5], b[:4], p[1], p[-1], False))
        else:
            vus.append((p[8], tuple(p[3:7]), p[1], p[-1], p[9] if p[0] == "rampe" else None))
    for d in DECOR:
        for c in d["cols"]:
            vus.append((c[5], c[:4], "deco", {"case": "gris"}, False))
    for (h, (x0, x1, y0, y1), fam, opt, haut) in sorted(vus, key=lambda v: v[0]):
        c = teinte(fam, h, opt)
        rect(x0, x1, y0, y1, c, bord=c * 0.6)
        if haut:
            e = 1.0
            if haut == "+x": rect(x1 - e, x1, y0, y1, c * 0.5)
            if haut == "-x": rect(x0, x0 + e, y0, y1, c * 0.5)
            if haut == "+y": rect(x0, x1, y1 - e, y1, c * 0.5)
            if haut == "-y": rect(x0, x1, y0, y0 + e, c * 0.5)
    # lignes de vue
    for (a, b) in lignes:
        n = int(math.dist(a[:2], b[:2]) * S) + 1
        for k in range(n + 1):
            t = k / max(n, 1)
            u, v = px(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            img[max(v - 1, 0):v + 2, max(u - 1, 0):u + 2] = (230, 30, 200)
    # grille de 8 studs (léger)
    for g in range(-L, L + 1, 8):
        u, _ = px(g, 0)
        img[:, u:u + 1] *= 0.93
        _, v = px(0, g)
        img[v:v + 1, :] *= 0.93
    for s in SPAWNS:
        u, v = px(s[0], s[1])
        img[v - 8:v + 9, u - 8:u + 9] = (20, 160, 40)
        img[v - 5:v + 6, u - 5:u + 6] = (60, 230, 80)
    for b in BARILS:
        u, v = px(b[0], b[1])
        img[v - 7:v + 8, u - 7:u + 8] = (200, 20, 20)
    ecrire_png(chemin, np.clip(img, 0, 255).astype(np.uint8))

def rapport_verifs(chemin=None, pas_vue=6.0):
    L = []
    pl = verifier_places()
    sp = [r for r in pl if r[0] == "spawn"]
    ba = [r for r in pl if r[0] == "baril"]
    L.append("SANDBAR — contrôles automatiques (map_sandbar.py --verifs)")
    L.append("arène %d x %d (demi = %d)" % (2 * D, 2 * D, D))
    L.append("")
    L.append("POINTS D'APPARITION : %d/%d libres (boîte 4 x 5,5 x 4 centrée à sol + 3,2, sol exact)" % (sum(r[2] for r in sp), len(sp)))
    dm = distances_spawns()
    for k, r in enumerate(sp):
        L.append("  %2d  (%6.1f, %6.1f, sol %4.1f)  %s  voisin le plus proche %.1f" % (k + 1, r[1][0], r[1][1], r[1][2], "libre" if r[2] else "BLOQUÉ", dm[k]))
    L.append("  distance mini entre 2 spawns : %.1f studs (exigé >= 25)" % min(dm))
    L.append("BARILS : %d/%d libres (4 x 5 x 4 au sol, >= 8 des spawns, pas contre l'enceinte)" % (sum(r[2] for r in ba), len(ba)))
    for r in ba:
        L.append("  (%6.1f, %6.1f)  %s" % (r[1][0], r[1][1], "libre" if r[2] else "BLOQUÉ"))
    ch = verifier_chevauchements()
    L.append("")
    L.append("CHEVAUCHEMENTS VISUELS (volumes superposés dans l'arène) : %d" % len(ch))
    for c in ch[:30]:
        L.append("  %s" % (c,))
    pe = passages_etroits()
    L.append("PASSAGES DE MOINS DE 4 STUDS (au sol, sur les dalles à 4 et à 8) : %d" % len(pe))
    for c in pe[:40]:
        L.append("  niveau %s : trou de %s au point %s entre %s et %s" % c)
    v = vues(pas_vue)
    vt = vues(pas_vue, 90.0, 4.5, 4.5)
    L.append("")
    if v:
        d, a, b = v[0]
        L.append("PLUS LONGUE LIGNE DE VUE DÉGAGÉE (poitrine sol + 3 -> poitrine sol + 3, joueurs partout où ils peuvent monter, pas %g) : %.1f studs" % (pas_vue, d))
        L.append("  de (%.0f, %.0f, sol %.0f) à (%.0f, %.0f, sol %.0f)" % (*a, *b))
        sol0 = [x for x in v if x[1][2] == 0 and x[2][2] == 0]
        if sol0:
            d0, a0, b0 = sol0[0]
            L.append("  au sol des deux côtés : %.1f studs, de (%.0f, %.0f) à (%.0f, %.0f)" % (d0, a0[0], a0[1], b0[0], b0[1]))
        L.append("  lignes de plus de 120 studs : %d" % sum(1 for x in v if x[0] > 120))
        if vt:
            L.append("  (pour info, têtes visibles par-dessus les couverts à hauteur de poitrine, yeux -> yeux : %.1f studs,"
                     " de (%.0f, %.0f, sol %.0f) à (%.0f, %.0f, sol %.0f))" % (vt[0][0], *vt[0][1], *vt[0][2]))
    else:
        L.append("PLUS LONGUE LIGNE DE VUE DÉGAGÉE : aucune au-delà de 90 studs")
    L.append("  (repère : GRIDLOCK passé au même calcul -> 224,9 studs, 22 920 lignes de plus de 120 studs)")
    L.append("")
    L.append("BUDGET")
    L.append("  collisions : %d (max 350)" % len(collisions()))
    if BILAN:
        gros = max(BILAN["pieces"], key=lambda t: t[1])
        L.append("  MeshParts : %d (max 60) ; triangles : %d (max 150 000) ; plus grosse pièce : %s, %d triangles (max 15 000)"
                 % (BILAN["meshparts"], BILAN["triangles"], gros[0], gros[1]))
        L.append("  triangles par pièce :")
        for nom, n in BILAN["pieces"]:
            L.append("    %-26s %6d" % (nom, n))
    txt = "\n".join(L)
    if chemin:
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(txt + "\n")
    return txt, v

# ---------------------------------------------------------------------------------------------------------
# CONSTRUCTION DANS BLENDER : une pièce = un maillage (booléens exacts pour les ouvertures), massifs maillés
# d'un seul tenant (champ de hauteur, aucun joint en T), décor généré ; tout est regroupé par « Famille_Zone »
# (= 1 MeshPart en jeu), UV en coordonnées monde (motifs raccord d'une pièce à l'autre), triangulé.
# ---------------------------------------------------------------------------------------------------------
from math import cos as _cos, sin as _sin, radians as _rad

def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def uv_case(nom):
    # centre de la case de la palette (atlas 4 x 4, case 0 en haut à gauche de l'image)
    k = CASE[nom]
    return ((k % 4 + 0.5) / 4, 1 - (k // 4 + 0.5) / 4)

def nom_groupe(fam, zone):
    return "%s_%s" % (fam.capitalize(), zone)

class Groupe:
    # un futur MeshPart : bmesh + UV ; soudure des sommets à la demande (massifs : arêtes partagées)
    def __init__(self, fam, zone):
        self.fam, self.zone = fam, zone
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.soudure = {}

    def sommet(self, co, souder):
        if not souder:
            return self.bm.verts.new(co)
        k = (round(co[0], 4), round(co[1], 4), round(co[2], 4))
        v = self.soudure.get(k)
        if v is None:
            v = self.bm.verts.new(k)
            self.soudure[k] = v
        return v

    def face(self, cos, uvs, souder=False):
        vs = [self.sommet(c, souder) for c in cos]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        for l, uv in zip(f.loops, uvs):
            l[self.uv].uv = uv
        return f

GROUPES = {}
def groupe(fam, zone):
    k = (fam, zone)
    if k not in GROUPES:
        GROUPES[k] = Groupe(fam, zone)
    return GROUPES[k]

def scene_et_collection():
    sc = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE)
    if bpy.context.window:
        bpy.context.window.scene = sc
    col = bpy.data.collections.get(COLL)
    if col is None:
        col = bpy.data.collections.new(COLL)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    return sc, col

def materiau(fam):
    nom = "Sandbar_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img = nt.nodes.new("ShaderNodeTexImage")
    chemin = os.path.join(TEX, IMAGE[fam] + ".png")
    if os.path.exists(chemin):
        img.image = bpy.data.images.load(chemin, check_existing=True)
        img.image.reload()
    if fam == "deco":
        img.interpolation = "Closest"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    c = COULEURS[fam]
    mix.inputs[7].default_value = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
    nt.links.new(img.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9 if fam != "eau" else 0.35
    for nom_s in ("Specular IOR Level", "Specular"):
        if nom_s in bsdf.inputs:
            bsdf.inputs[nom_s].default_value = 0.15 if fam != "eau" else 0.5
            break
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
    return m

# --- UV des pièces -----------------------------------------------------------------------------------------
def uv_point(fam, opt, typ, co, ax, axe_toit=None):
    # co = (x, y, z) ; ax = axe dominant de la normale de la face
    x, y, z = co
    if fam == "deco":
        return uv_case(opt.get("case", "blanc"))
    t = TUILE[fam]
    if fam in ("sable", "roche", "eau"):
        u, v = (x, y) if ax == 2 else ((y, z) if ax == 0 else (x, z))
    elif fam == "bois":
        # planches le long de l'axe « uv » (v = coordonnée le long de la planche) ; toit : dans le sens de la pente
        a = {"x": 0, "y": 1, "z": 2}[opt.get("uv", "x") if typ != "toit" else ("y" if axe_toit == "x" else "x")]
        if ax == a:
            autres = [i for i in range(3) if i != ax]
            u, v = co[autres[0]], co[autres[1]]
        else:
            u = co[3 - ax - a]
            v = co[a]
    else:
        # bardage peint : lames horizontales (v = hauteur) ; sur un toit, lames parallèles au faîtage
        if typ == "toit" and ax == 2:
            u, v = (x, y) if axe_toit == "x" else (y, x)
        elif ax == 2:
            u, v = x, y
        elif ax == 0:
            u, v = y, z
        else:
            u, v = x, z
    return (u / t, v / t)

def ajouter_maillage(me, fam, zone, opt, typ, axe_toit=None):
    g = groupe(fam, zone)
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        cos = [tuple(me.vertices[i].co) for i in poly.vertices]
        g.face(cos, [uv_point(fam, opt, typ, c, ax, axe_toit) for c in cos])

def bm_boite(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return [bm.faces.new([v[i] for i in f]) for f in F]

def bm_rampe(bm, x0, x1, y0, y1, zb, zh, haut, pied=0.0):
    # coin plein ; « pied » > 0 : le bas descend sous le sol (même pente au-dessus du sol, pas de fente au pied)
    zp = zb - pied
    if haut in ("+x", "-x"):
        xh = x1 if haut == "+x" else x0
        xb = x0 if haut == "+x" else x1
        P = [(xb, y0, zp), (xh, y0, zp), (xh, y0, zh), (xb, y1, zp), (xh, y1, zp), (xh, y1, zh), (xb, y0, zb), (xb, y1, zb)]
    else:
        yh = y1 if haut == "+y" else y0
        yb = y0 if haut == "+y" else y1
        P = [(x0, yb, zp), (x0, yh, zp), (x0, yh, zh), (x1, yb, zp), (x1, yh, zp), (x1, yh, zh), (x0, yb, zb), (x1, yb, zb)]
    if pied > 0:
        v = [bm.verts.new(p) for p in P]
        F = [(0, 1, 2, 6), (3, 7, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (6, 2, 5, 7), (0, 6, 7, 3)]
    else:
        v = [bm.verts.new(p) for p in P[:6]]
        F = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]
    out = []
    for f in F:
        try:
            out.append(bm.faces.new([v[i] for i in f]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=out)
    return out

def bm_toit(bm, x0, x1, y0, y1, zb, zh, axe):
    if axe == "x":
        ym = (y0 + y1) / 2
        P = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), (x0, ym, zh), (x1, ym, zh)]
        F = [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)]
    else:
        xm = (x0 + x1) / 2
        P = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb), (xm, y0, zh), (xm, y1, zh)]
        F = [(0, 3, 2, 1), (3, 0, 4, 5), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5)]
    v = [bm.verts.new(p) for p in P]
    out = [bm.faces.new([v[i] for i in f]) for f in F]
    bmesh.ops.recalc_face_normals(bm, faces=out)
    return out

def couvert(p):
    # 0,5 (ou la moitié de l'épaisseur de la dalle) si une autre boîte est posée pile sur p et le couvre entièrement :
    # p monte DANS la dalle (pas de fente de lumière à la jointure)
    _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s, _o = p
    if zone in ("Sol", "Plage"):
        return 0.0
    for q in PIECES:
        if q is p or q[0] != "box" or id(q) in VISUEL or abs(q[7] - z1) > 1e-6:
            continue
        if not (q[3] <= x0 and q[4] >= x1 and q[5] <= y0 and q[6] >= y1):
            continue
        if any(t[0] < x1 and t[1] > x0 and t[2] < y1 and t[3] > y0 and t[4] < z1 + 0.5 and t[5] > z1 for t in q[9]):
            continue
        if q[1] != fam and _bord_commun(p, q):
            return 0.0      # le tenon aurait une face commune avec le flanc de la dalle (scintillement) : joint à plat
        return min(0.5, (q[8] - q[7]) * 0.5)
    return 0.0

def _bord_commun(p, q):
    return any(abs(a - b) < 1e-6 for a, b in zip(p[3:7], q[3:7]))

def appui(p):
    # 0,5 (ou la moitié de l'épaisseur) si p est posé sur une autre boîte qui porte toute son emprise :
    # le pied de p descend DANS la dalle (même raison que couvert)
    _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s, _o = p
    for q in PIECES:
        if q is p or q[0] != "box" or id(q) in VISUEL or abs(q[8] - z0) > 1e-6:
            continue
        if q[3] <= x0 and q[4] >= x1 and q[5] <= y0 and q[6] >= y1:
            if q[1] != fam and _bord_commun(p, q):
                return 0.0
            return min(0.5, (q[8] - q[7]) * 0.5)
    return 0.0

def construire_pieces(col):
    objs, temps = [], []
    for p in PIECES:
        me = bpy.data.meshes.new("tmp")
        bm = bmesh.new()
        if p[0] == "box":
            _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s, _o = p
            if z0 == 0 and zone not in ("Sol", "Plage"):
                zb = -ENTERRE
            elif z0 > 0 and id(p) not in VISUEL:
                zb = z0 - appui(p)
            else:
                zb = z0
            zh = z1 + (couvert(p) if id(p) not in VISUEL else 0.0)
            bm_boite(bm, x0, x1, y0, y1, zb, zh)
            coupes = list(trous) + list(creux)
            axe_toit = None
        elif p[0] == "rampe":
            _, fam, zone, x0, x1, y0, y1, zb, zh, haut, _s, _o = p
            bm_rampe(bm, x0, x1, y0, y1, zb, zh, haut, pied=ENTERRE if zb == 0 else 0.0)
            coupes, axe_toit = [], None
        else:
            _, fam, zone, x0, x1, y0, y1, zb, zh, axe_toit, _s, _o = p
            bm_toit(bm, x0, x1, y0, y1, zb, zh, axe_toit)
            coupes = []
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("tmp_" + fam, me)
        col.objects.link(ob)
        for t in coupes:
            mc = bpy.data.meshes.new("coupe")
            bc = bmesh.new()
            bm_boite(bc, *t)
            bc.to_mesh(mc)
            bc.free()
            oc = bpy.data.objects.new("coupe", mc)
            col.objects.link(oc)
            oc.hide_render = True
            oc.hide_set(True)
            temps.append(oc)
            mod = ob.modifiers.new("trou", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "EXACT"
            mod.object = oc
        objs.append((p, ob, axe_toit))
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    for p, ob, axe_toit in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ajouter_maillage(me, p[1], p[2], p[-1], p[0], axe_toit)
        bpy.data.meshes.remove(me)
    for o in [ob for _, ob, _ in objs] + temps:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)

# --- massifs : champ de hauteur sur la grille de 4, maillé d'un seul tenant ----------------------------------
def mailler_massif(m):
    cells, bas, cap, fam, zone = m["cells"], m["bas"], m["cap"], m["fam"], m["zone"]
    g = groupe(fam, zone)
    gc = groupe("deco", zone) if cap else None
    t = TUILE[fam]
    herbe = uv_case("herbe")
    # hauteurs présentes sur chaque arête verticale (coin de case) : chaque face qui touche cette arête y met un
    # sommet -> aucun joint en T (pas de fente)
    Z = {}
    for (i, j), h in cells.items():
        zs = {bas, h} | ({h - cap} if cap else set())
        for c in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)):
            Z.setdefault(c, set()).update(zs)

    def uvm(co, ax):
        x, y, z = co
        u, v = (x, y) if ax == 2 else ((y, z) if ax == 0 else (x, z))
        return (u / t, v / t)

    def cote(grp, A, B, z0, z1, ax, normale, couleur=None):
        # face verticale de l'arête A -> B (coins), de z0 à z1, découpée aux hauteurs des 2 arêtes (fermeture éclair)
        LA = sorted(z for z in Z[A] if z0 - 1e-6 <= z <= z1 + 1e-6)
        LB = sorted(z for z in Z[B] if z0 - 1e-6 <= z <= z1 + 1e-6)
        PA = [(A[0] * 4, A[1] * 4, z) for z in LA]
        PB = [(B[0] * 4, B[1] * 4, z) for z in LB]
        i = j = 0
        tris = []
        while i < len(PA) - 1 or j < len(PB) - 1:
            if j >= len(PB) - 1 or (i < len(PA) - 1 and PA[i + 1][2] <= PB[j + 1][2]):
                tris.append((PA[i], PB[j], PA[i + 1]))
                i += 1
            else:
                tris.append((PA[i], PB[j], PB[j + 1]))
                j += 1
        for tri in tris:
            (ax_, ay_, az_), (bx_, by_, bz_), (cx_, cy_, cz_) = tri
            ux, uy, uz = bx_ - ax_, by_ - ay_, bz_ - az_
            vx, vy, vz = cx_ - ax_, cy_ - ay_, cz_ - az_
            nx, ny = uy * vz - uz * vy, uz * vx - ux * vz
            if nx * normale[0] + ny * normale[1] < 0:
                tri = (tri[0], tri[2], tri[1])
            uvs = [couleur] * 3 if couleur else [uvm(c, ax) for c in tri]
            grp.face(list(tri), uvs, souder=True)

    for (i, j), h in cells.items():
        x0, y0 = i * 4, j * 4
        coins = [(x0, y0), (x0 + 4, y0), (x0 + 4, y0 + 4), (x0, y0 + 4)]
        hr = h - cap if cap else h
        g.face([(x, y, hr) for (x, y) in coins], [uvm((x, y, hr), 2) for (x, y) in coins], souder=True)
        if cap:
            gc.face([(x, y, h) for (x, y) in coins], [herbe] * 4, souder=True)
        for (di, dj, A, B) in ((1, 0, (i + 1, j), (i + 1, j + 1)), (-1, 0, (i, j + 1), (i, j)),
                               (0, 1, (i + 1, j + 1), (i, j + 1)), (0, -1, (i, j), (i + 1, j))):
            hn = cells.get((i + di, j + dj))
            bas_face = bas if hn is None else max(hn, bas)
            if bas_face >= h - 1e-6:
                continue
            ax = 0 if di else 1
            if bas_face < hr - 1e-6:
                cote(g, A, B, bas_face, hr, ax, (di, dj))
            if cap:
                cote(gc, A, B, max(bas_face, hr), h, ax, (di, dj), couleur=herbe)

# --- décor généré (couleurs de la palette) -------------------------------------------------------------------
class Pinceau:
    # écrit des faces dans le groupe deco de la zone ; « tourne » = jumeau tourné de 180° autour du centre
    def __init__(self, zone, tourne=False):
        self.g = groupe("deco", zone)
        self.tourne = tourne

    def tr(self, co):
        x, y, z = co
        return (-x, -y, z) if self.tourne else (x, y, z)

    def face(self, cos, case):
        cs = [self.tr(c) for c in cos]
        self.g.face(cs, [uv_case(case)] * len(cs))

    def boite(self, x0, x1, y0, y1, z0, z1, case, dessous=False):
        P = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        F = [(4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)] + ([(0, 2, 3, 1)] if dessous else [])
        for f in F:
            self.face([P[i] for i in f], case)

def anneau(cx, cy, z, r, n, phase=0.0):
    return [(cx + r * _cos(phase + 2 * math.pi * k / n), cy + r * _sin(phase + 2 * math.pi * k / n), z) for k in range(n)]

def deco_palmier(pc, x, y, z, h, cap_deg, graine):
    import random
    R = random.Random(graine)
    n, seg = 6, 7
    lean = h * 0.22
    dx, dy = _cos(_rad(cap_deg)), _sin(_rad(cap_deg))

    def axe(t):
        return (x + dx * lean * t ** 1.7, y + dy * lean * t ** 1.7, z - 1.0 + (h + 1.0) * t)
    anneaux = []
    for k in range(seg + 1):
        t = k / seg
        cx, cy, cz = axe(t)
        anneaux.append(anneau(cx, cy, cz, 0.78 - 0.3 * t, n, 0.3))
    for k in range(seg):
        a, b = anneaux[k], anneaux[k + 1]
        case = "tronc" if k % 2 == 0 else "bois_clair"
        for q in range(n):
            pc.face([a[q], a[(q + 1) % n], b[(q + 1) % n], b[q]], case)
    top = axe(1.0)
    pc.face(anneaux[-1], "tronc")
    for k in range(3):                                   # noix de coco
        a = _rad(cap_deg + 120 * k + 40)
        cx, cy = top[0] + 0.7 * _cos(a), top[1] + 0.7 * _sin(a)
        pc.boite(cx - 0.4, cx + 0.4, cy - 0.4, cy + 0.4, top[2] - 1.3, top[2] - 0.5, "tronc", dessous=True)
    npalmes = 8                                          # palmes : bandes épaisses qui retombent
    for k in range(npalmes):
        a = _rad(k * 360 / npalmes + R.uniform(-12, 12))
        L = R.uniform(5.2, 6.6)
        ca, sa = _cos(a), _sin(a)
        prof = [(0.0, 0.2, 0.35), (0.35, 0.9, 0.9), (0.7, 0.2, 0.75), (1.0, -1.6, 0.12)]   # (avance, z, demi-largeur)
        pts_h, pts_b = [], []
        for (f, dz, w) in prof:
            px, py = top[0] + ca * L * f, top[1] + sa * L * f
            pz = top[2] + dz * (L / 6)
            l1 = (px - sa * w, py + ca * w, pz)
            l2 = (px + sa * w, py - ca * w, pz)
            pts_h.append((l1, l2))
            pts_b.append(((l1[0], l1[1], pz - 0.18), (l2[0], l2[1], pz - 0.18)))
        case = "feuille" if k % 2 == 0 else "feuille_claire"
        for s_ in range(len(prof) - 1):
            (a1, a2), (b1, b2) = pts_h[s_], pts_h[s_ + 1]
            (c1, c2), (d1, d2) = pts_b[s_], pts_b[s_ + 1]
            pc.face([a1, a2, b2, b1], case)
            pc.face([c1, d1, d2, c2], case)
            pc.face([a1, b1, d1, c1], case)
            pc.face([a2, c2, d2, b2], case)
        (e1, e2), (f1, f2) = pts_h[-1], pts_b[-1]
        pc.face([e1, f1, f2, e2], case)

def deco_parasol(pc, x, y, z, c1, c2, h=7.5, r=3.6, serv=None):
    pc.boite(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z - 1.0, z + h + 1.3, "blanc")
    n = 8
    bord = anneau(x, y, z + h, r, n, math.pi / 8)
    sommet, dessous = (x, y, z + h + 1.3), (x, y, z + h + 1.0)
    for k in range(n):
        case = c1 if k % 2 == 0 else c2
        pc.face([bord[k], bord[(k + 1) % n], sommet], case)
        pc.face([bord[(k + 1) % n], bord[k], dessous], case)
    if serv:                                             # serviette rayée posée à plat
        x0, x1, y0, y1, ca, cb = serv
        nb = 5
        for k in range(nb):
            c = ca if k % 2 == 0 else cb
            if (x1 - x0) >= (y1 - y0):
                pc.boite(x0 + (x1 - x0) * k / nb, x0 + (x1 - x0) * (k + 1) / nb, y0, y1, z, z + 0.08, c)
            else:
                pc.boite(x0, x1, y0 + (y1 - y0) * k / nb, y0 + (y1 - y0) * (k + 1) / nb, z, z + 0.08, c)

def deco_surf(pc, x0, x1, y0, y1):
    # râtelier (bois clair) + 4 planches appuyées contre la falaise (côté x1)
    pc.boite(x0, x1, y0, y1, -ENTERRE, 0.8, "bois_clair")
    couleurs = ["corail", "jaune", "turquoise", "blanc"]
    n = 4
    L, w, e = 7.4, 0.85, 0.3
    prof = [(0.0, 0.55), (0.6, w), (L - 1.6, w), (L - 0.6, 0.55), (L, 0.0)]
    xa, xb = x0 + 0.45, x1 - 0.35
    za, zb = -0.3, 7.0
    for k in range(n):
        yc = y0 + (y1 - y0) * (k + 0.5) / n

        def P(s_, t_, d):
            f = s_ / L
            return (xa + (xb - xa) * f + d * 0.95, yc + t_, za + (zb - za) * f - d * 0.3)
        haut = [P(s_, t_, 0) for (s_, t_) in prof] + [P(s_, -t_, 0) for (s_, t_) in reversed(prof[:-1])][1:]
        bas = [P(s_, t_, e) for (s_, t_) in prof] + [P(s_, -t_, e) for (s_, t_) in reversed(prof[:-1])][1:]
        c = couleurs[k]
        pc.face(list(reversed(haut)), c)
        pc.face(bas, c)
        m = len(haut)
        for q in range(m):
            pc.face([haut[q], haut[(q + 1) % m], bas[(q + 1) % m], bas[q]], c)

def coque(pc, x0, x1, yc, l, z0, zfac, couleurs=("turquoise", "blanc")):
    # coque de barque (section octogonale, proue qui se resserre en x1). zfac > 0 : retournée (quille en haut) ;
    # zfac < 0 : à l'endroit (z0 = plat-bord). La bande claire suit le plat-bord.
    sec = [(-1.0, 0.0), (1.0, 0.0), (1.0, 0.40), (1.0, 0.54), (0.64, 0.86), (0.2, 1.0), (-0.2, 1.0), (-0.64, 0.86),
           (-1.0, 0.54), (-1.0, 0.40)]
    bandes = {2: couleurs[1], 8: couleurs[1]}
    stations = [(0.0, 1.0, 1.0), (0.62, 1.0, 1.0), (0.84, 0.72, 0.92), (0.96, 0.32, 0.8), (1.0, 0.06, 0.74)]
    L = x1 - x0
    rings = []
    for (f, sy, sz) in stations:
        x = x0 + L * f
        rings.append([(x, yc + px * l * 0.5 * sy, z0 + pz * zfac * sz) for (px, pz) in sec])
    n = len(sec)
    inv = zfac < 0
    def F(lst, c):
        pc.face(list(reversed(lst)) if inv else lst, c)
    # Corrigé le 2026-12-11 (bug vu en jeu : près de la barque échouée, grande bande turquoise rayée de blanc, « coque
    # ouverte » : on voyait À TRAVERS la paroi proche et l'intérieur de la paroi d'en face). Les parois étaient écrites
    # [a[q], b[q], b[q+1], a[q+1]] : avec a -> b vers +x et la section qui tourne dans le sens direct (vue de +x),
    # la normale (x vers l'avant) ^ (tangente de la section) pointait vers l'INTÉRIEUR de la coque (paroi +y -> normale
    # -y). Roblox n'affiche qu'un côté des faces -> coque « retournée comme une chaussette ». Ordre inversé ci-dessous :
    # normales vers l'extérieur, comme les boîtes (Pinceau.boite). Les 2 bouts (rings[0] inversé, rings[-1]) étaient
    # déjà dans le bon sens. Vaut aussi pour la barque à flot (inv : F retourne tout, la section est retournée aussi).
    for k in range(len(stations) - 1):
        a, b = rings[k], rings[k + 1]
        for q in range(1, n):
            F([a[(q + 1) % n], b[(q + 1) % n], b[q], a[q]], bandes.get(q, couleurs[0]))
    F(list(reversed(rings[0])), couleurs[0])
    F(rings[-1], couleurs[0])
    if inv:
        # pont (dessus plat de la barque à flot). Corrigé le 2026-12-11 : il regardait vers le BAS (invisible d'en haut)
        # et n'était qu'un trapèze poupe -> proue, plus étroit que le plat-bord (à 0,62 de la longueur, 0,42 de la
        # largeur contre 1,0) : une fois les parois à l'endroit, on aurait vu la mer DANS la coque par les côtés.
        # Il suit maintenant tout le plat-bord (points 0 et 1 de chaque section, polygone convexe), sens direct vu
        # d'en haut -> normale +z. Écrit sans F (qui l'inverserait).
        pc.face([r[0] for r in rings] + [r[1] for r in reversed(rings)], "bois_clair")

def deco_chariot(pc, x0, x1, y0, y1):
    pc.boite(x0 + 0.4, x1 - 0.4, y0 + 0.6, y1 - 0.6, 1.0, 3.4, "rose", dessous=True)
    pc.boite(x0, x1, y0, y1, 3.4, 4.0, "blanc", dessous=True)
    for xr in (x0 + 1.5, x1 - 1.5):
        for (ya, yb) in ((y0, y0 + 0.5), (y1 - 0.5, y1)):
            a = anneau(0, 0, 0, 1.0, 8, math.pi / 8)
            P0 = [(xr + p[0], ya, 1.0 + p[1]) for p in a]
            P1 = [(xr + p[0], yb, 1.0 + p[1]) for p in a]
            pc.face(P0, "noir")
            pc.face(list(reversed(P1)), "noir")
            for q in range(8):
                pc.face([P0[q], P1[q], P1[(q + 1) % 8], P0[(q + 1) % 8]], "noir")

def deco_glaciere(pc, x0, x1, y0, y1, c):
    # glacière géante (couvert de poitrine : 4 de haut) : cuve colorée, couvercle blanc qui déborde de 0,15,
    # poignées grises sur les petits côtés
    pc.boite(x0, x1, y0, y1, -ENTERRE, 3.3, c)
    pc.boite(x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 3.3, 4.0, "blanc", dessous=True)
    if (x1 - x0) >= (y1 - y0):
        ym = (y0 + y1) / 2
        pc.boite(x0 - 0.3, x0, ym - 1.0, ym + 1.0, 2.3, 2.7, "gris", dessous=True)
        pc.boite(x1, x1 + 0.3, ym - 1.0, ym + 1.0, 2.3, 2.7, "gris", dessous=True)
    else:
        xm = (x0 + x1) / 2
        pc.boite(xm - 1.0, xm + 1.0, y0 - 0.3, y0, 2.3, 2.7, "gris", dessous=True)
        pc.boite(xm - 1.0, xm + 1.0, y1, y1 + 0.3, 2.3, 2.7, "gris", dessous=True)
    pc.boite(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 4.0, 4.12, "blanc")     # liseré du couvercle

def deco_cornet(pc, x, y, z):
    # enseigne du kiosque à glaces : cornet (gaufre) + boule rose + cerise, posé sur le toit
    n = 8
    pointe = (x, y, z)
    haut = anneau(x, y, z + 2.8, 1.25, n, math.pi / 8)
    for k in range(n):
        pc.face([pointe, haut[(k + 1) % n], haut[k]], "bois_clair" if k % 2 else "orange")
    pc.face(list(reversed(haut)), "bois_clair")
    # boule : 2 couronnes + pôles (octogone)
    zc, r = z + 3.7, 1.55
    eq = anneau(x, y, zc, r, n, math.pi / 8)
    bas_ = anneau(x, y, zc - r * 0.62, r * 0.82, n, math.pi / 8)
    hau = anneau(x, y, zc + r * 0.62, r * 0.82, n, math.pi / 8)
    som = (x, y, zc + r)
    for k in range(n):
        k2 = (k + 1) % n
        pc.face([bas_[k], bas_[k2], eq[k2], eq[k]], "rose")
        pc.face([eq[k], eq[k2], hau[k2], hau[k]], "rose")
        pc.face([hau[k], hau[k2], som], "rose")
    pc.face(list(reversed(bas_)), "rose")
    pc.boite(x - 0.3, x + 0.3, y - 0.3, y + 0.3, zc + r - 0.1, zc + r + 0.5, "rouge")

def deco_oyats(pc, rects, z, graine):
    import random
    R = random.Random(graine)
    for (x0, x1, y0, y1) in rects:
        y = y0 + 1.6
        while y < y1 - 1.2:
            x = x0 + 1.6 + R.uniform(0, 1.5)
            while x < x1 - 1.2:
                if R.random() < 0.75:
                    cx, cy = x + R.uniform(-0.6, 0.6), y + R.uniform(-0.6, 0.6)
                    h = R.uniform(1.2, 1.8)
                    for k in range(4):
                        a = _rad(R.uniform(0, 360))
                        dx, dy = _cos(a), _sin(a)
                        px, py = -dy * 0.22, dx * 0.22
                        b0 = (cx + px, cy + py, z - 0.05)
                        b1 = (cx - px, cy - py, z - 0.05)
                        tip = (cx + dx * h * 0.45, cy + dy * h * 0.45, z + h)
                        case = "feuille_claire" if k % 2 else "herbe"
                        pc.face([b0, b1, tip], case)
                        pc.face([b1, b0, tip], case)
                x += R.uniform(2.6, 3.6)
            y += R.uniform(2.6, 3.2)

def deco_serviette(pc, x0, x1, y0, y1, c1, c2):
    nb = 5
    for k in range(nb):
        c = c1 if k % 2 == 0 else c2
        if (x1 - x0) >= (y1 - y0):
            pc.boite(x0 + (x1 - x0) * k / nb, x0 + (x1 - x0) * (k + 1) / nb, y0, y1, 0.0, 0.08, c)
        else:
            pc.boite(x0, x1, y0 + (y1 - y0) * k / nb, y0 + (y1 - y0) * (k + 1) / nb, 0.0, 0.08, c)

def deco_drapeau(pc, x, y, z):
    # drapeau de baignade rouge et jaune au sommet du toit de la Vigie
    pc.boite(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z - 1.0, z + 6.0, "blanc")
    pc.boite(x + 0.15, x + 3.4, y - 0.08, y + 0.08, z + 4.8, z + 5.8, "rouge", dessous=True)
    pc.boite(x + 0.15, x + 3.4, y - 0.08, y + 0.08, z + 3.8, z + 4.8, "jaune", dessous=True)

def deco_bouees(pc, y, x0, x1, pas):
    k = 0
    x = x0
    while x <= x1:
        c = "rouge" if k % 2 == 0 else "blanc"
        r = 0.9
        zc = Z_MER + 0.3
        P = [(x + r, y, zc), (x - r, y, zc), (x, y + r, zc), (x, y - r, zc), (x, y, zc + r), (x, y, zc - r)]
        for (a, b, cc) in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)):
            pc.face([P[a], P[b], P[cc]], c)
        x += pas
        k += 1

def hauteur_massif(x, y):
    h = None
    c = (int(math.floor(x / 4)), int(math.floor(y / 4)))
    for m in MASSIFS:
        if c in m["cells"]:
            h = max(h if h is not None else -99, m["cells"][c])
    return h

def construire_decor():
    for d in DECOR:
        prm = d.get("orig", d["params"])
        pc = Pinceau(d["zone"], d.get("tourne", False))
        t = d["type"]
        if t == "palmier":
            z = hauteur_massif(prm["x"], prm["y"])
            z = prm.get("z", -0.5 if z is None else z)
            deco_palmier(pc, prm["x"], prm["y"], z, prm["h"], prm["cap"], prm["graine"])
        elif t == "parasol":
            deco_parasol(pc, prm["x"], prm["y"], prm.get("z", 0.0), prm["c1"], prm["c2"], serv=prm.get("serv"))
        elif t == "surf":
            deco_surf(pc, prm["x0"], prm["x1"], prm["y0"], prm["y1"])
        elif t == "barque":
            coque(pc, prm["x0"], prm["x1"], (prm["y0"] + prm["y1"]) / 2, prm["y1"] - prm["y0"], -ENTERRE, prm["h"] + ENTERRE)
        elif t == "barque_flot":
            coque(pc, prm["x0"], prm["x1"], (prm["y0"] + prm["y1"]) / 2, prm["y1"] - prm["y0"], Z_MER + 1.3, -2.0)
        elif t == "chariot":
            deco_chariot(pc, prm["x0"], prm["x1"], prm["y0"], prm["y1"])
        elif t == "glaciere":
            deco_glaciere(pc, prm["x0"], prm["x1"], prm["y0"], prm["y1"], prm["c"])
        elif t == "cornet":
            deco_cornet(pc, prm["x"], prm["y"], prm["z"])
        elif t == "oyats":
            deco_oyats(pc, prm["rects"], prm["z"], prm["graine"])
        elif t == "serviette":
            deco_serviette(pc, prm["x0"], prm["x1"], prm["y0"], prm["y1"], prm["c1"], prm["c2"])
        elif t == "drapeau":
            deco_drapeau(pc, prm["x"], prm["y"], prm["z"])
        elif t == "bouees":
            deco_bouees(pc, prm["y"], prm["x0"], prm["x1"], prm["pas"])

def construire_mer():
    # la mer tout autour de l'île (dalle mince : un MeshPart parfaitement plat est mal vu par l'import)
    g = groupe("eau", "Mer")
    X0, X1, Y0, Y1, ZB = -560, 560, -620, 420, Z_MER - 3
    t = TUILE["eau"]
    co = [(X0, Y0, Z_MER), (X1, Y0, Z_MER), (X1, Y1, Z_MER), (X0, Y1, Z_MER)]
    g.face(co, [(c[0] / t, c[1] / t) for c in co])
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        A, B = co[a], co[b]
        f = [(A[0], A[1], ZB), (B[0], B[1], ZB), B, A]
        g.face(f, [((c[0] + c[1]) / t, c[2] / t) for c in f])

def bm_marqueur(col, nom, pos):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    bm_boite(bm, pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nom, me)
    col.objects.link(ob)
    ob.hide_render = True
    return ob

BILAN = {}
def construire():
    GROUPES.clear()
    sc, col = scene_et_collection()
    mats = {f: materiau(f) for f in COULEURS}
    construire_pieces(col)
    for m in MASSIFS:
        mailler_massif(m)
    construire_decor()
    construire_mer()
    total, lignes = 0, []
    for (fam, zone), g in sorted(GROUPES.items(), key=lambda kv: nom_groupe(*kv[0])):
        bm = g.bm
        bm.normal_update()          # sans normales, les faces concaves (murs percés) sont mal triangulées
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
        nom = nom_groupe(fam, zone)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mats[fam])
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        n = len(me.polygons)
        total += n
        lignes.append((nom, n))
    for nom, pos in (("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)), ("Marqueur_Z", (0, 0, 50))):
        bm_marqueur(col, nom, pos)
    BILAN.clear()
    BILAN.update(meshparts=len(lignes), triangles=total, pieces=lignes, collisions=len(collisions()))
    for nom, n in lignes:
        print("%-26s %6d triangles%s" % (nom, n, "   <-- TROP (max 15 000)" if n > 15000 else ""))
    print("TOTAL", total, "triangles,", len(lignes), "MeshParts,", len(collisions()), "collisions")
    return sc

# --- lumière proposée pour la table CARTES d'ArenaServer (même format que GRIDLOCK / TOYBOX) ------------------
LUMIERE = {
    # plein midi tropical : soleil haut et chaud, ombres franches mais pas noires (le sable renvoie la lumière),
    # brume claire très légère, couleurs un peu poussées (cartoon). Ciel : celui de GRIDLOCK (bleu, nuages blancs).
    "surMesure": True, "heure": 13.4, "latitude": 28, "eclat": 2.2,
    "ambiance": [140, 150, 172], "dehors": [172, 184, 206],
    "shiftHaut": [255, 244, 226], "shiftBas": [120, 165, 185],
    "envDiff": 0.12, "envSpec": 0.0, "ombres": True, "ombre": 0.40,
    "densite": 0.08, "offset": 0.20, "atm": [190, 225, 245], "decay": [110, 170, 225],
    "brume": 0.10, "glare": 0.0, "saturation": 0.15, "contraste": 0.06, "luminosite": 0.0,
    "teinte": [255, 252, 244], "expo": 0.0, "nuages": 0.35, "nuagesCouleur": [255, 255, 255],
    "bloom": [0.05, 14, 1.95], "rayons": 0,
    "ciel": {"cote": "rbxassetid://85911128924353", "haut": "rbxassetid://83578194614529", "bas": "rbxassetid://79287996394018"},
}

def exporter(dossier):
    os.makedirs(dossier, exist_ok=True)
    donnees = {
        "collisions": collisions(),
        "spawns": [vers_roblox(x, y, z + 3.2) for (x, y, z) in SPAWNS],
        "barils": [vers_roblox(x, y, 0) for (x, y) in BARILS],
        "demi": D,
        "lumiere": LUMIERE,
    }
    with open(os.path.join(dossier, "sandbar_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees, f, separators=(",", ":"), ensure_ascii=False)
    col = bpy.data.collections[COLL]
    sc = bpy.data.scenes[SCENE]
    vl = sc.view_layers[0]
    vl.update()
    for o in sc.objects:
        if o is not None:
            o.select_set(False, view_layer=vl)
    for o in col.objects:
        o.hide_set(False, view_layer=vl)
        o.select_set(True, view_layer=vl)
    with bpy.context.temp_override(scene=sc, view_layer=vl):
        bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Sandbar.fbx"), use_selection=True,
                                 object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                                 axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)

# --- rendus (Eevee) : vues aériennes 3/4 + 6 vues à hauteur d'yeux (sol + 4,5, champ vertical 70°) -------------
VUES_OEIL = [
    # (nom, x, y, sol, regard x, regard y, regard z)
    ("oeil_1", -84, -84, 0, -40, -84, 4),     # carrefour des ruelles du village sud-ouest, vers la plage
    ("oeil_2", 24, -94, PROM, -40, -70, 2),   # sur la promenade sud, vers la plage, la barque et le village
    ("oeil_3", -44, 8, 0, 40, -4, 6),         # à l'ouest de la place : la Vigie, ses rampes, le rocher de l'est
    ("oeil_4", 0, -9, PL_H, -60, -90, 0),     # du haut de la Vigie vers la plage et le village (sud-ouest)
    ("oeil_5", 34, -60, 0, 96, -64, 2),       # les longues dunes du sud-est (oyats), la promenade à droite
    ("oeil_6", 78, 4, 8, -20, -20, 5),        # perchoir du rocher de l'est, vers la place et le rocher du sud-est
]

def preparer_rendu(sc):
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    try:
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.15
    w = bpy.data.worlds.get("Sandbar_ciel") or bpy.data.worlds.new("Sandbar_ciel")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (lin(200), lin(232), lin(250), 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (lin(70), lin(160), lin(240), 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w
    sol = bpy.data.objects.get("Sandbar_soleil")
    if sol is None:
        sol = bpy.data.objects.new("Sandbar_soleil", bpy.data.lights.new("Sandbar_soleil", "SUN"))
    if sol.name not in sc.collection.objects:
        sc.collection.objects.link(sol)
    sol.data.energy = 4.2
    sol.data.color = (1.0, 0.97, 0.9)
    sol.data.angle = _rad(2.0)
    sol.rotation_euler = (_rad(32), 0, _rad(28))
    cam = bpy.data.objects.get("Sandbar_camera")
    if cam is None:
        cam = bpy.data.objects.new("Sandbar_camera", bpy.data.cameras.new("Sandbar_camera"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start = 0.5
    cam.data.clip_end = 3000
    return cam

def viser(cam, pos, cible):
    from mathutils import Vector
    cam.location = pos
    d = Vector(cible) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def plan_rendu(dossier, lignes=()):
    # plan.png : vue de dessus orthographique (Eevee) + par-dessus : collisions (contours, couleur = hauteur),
    # spawns (points verts), barils (points rouges), plus longues lignes de vue (magenta). 4 px par stud, ±170.
    import numpy as np
    sc = bpy.data.scenes[SCENE]
    cam = preparer_rendu(sc)
    L, S = 170, 4
    N = 2 * L * S
    r = sc.render
    r.resolution_x = r.resolution_y = N
    r.resolution_percentage = 100
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2 * L
    cam.location = (0, 0, 400)
    cam.rotation_euler = (0, 0, 0)
    fond = os.path.join(dossier, "plan_fond.png")
    r.filepath = fond
    bpy.ops.render.render(write_still=True, scene=sc.name)
    cam.data.type = "PERSP"
    im = bpy.data.images.load(fond, check_existing=False)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(N, N, 4)[::-1].copy()     # ligne 0 = haut
    bpy.data.images.remove(im)
    os.remove(fond)
    def p2(x, y):
        return int(round((x + L) * S)), int(round((L - y) * S))
    def trait(img, x0, y0, x1, y1, c, e=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
        for k in range(n + 1):
            t = k / n
            u, v = p2(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
            img[max(v - e, 0):v + e + 1, max(u - e, 0):u + e + 1, :3] = c
    def couleur_h(h):
        t = min(max(h / 12.0, 0), 1)
        return np.array([0.15 + 0.85 * t, 0.15, 1.0 - 0.8 * t], np.float32)
    for sld in solides():
        b = sld[1]
        if max(abs(b[0]), abs(b[1]), abs(b[2]), abs(b[3])) > D + 30:
            continue
        c = couleur_h(b[5])
        x0, x1, y0, y1 = b[0], b[1], b[2], b[3]
        for (a0, b0, a1, b1) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            trait(px, a0, b0, a1, b1, c, 0)
    for (a_, b_) in lignes:
        trait(px, a_[0], a_[1], b_[0], b_[1], np.array([1.0, 0.1, 0.85], np.float32), 1)
    for (x, y, z) in SPAWNS:
        u, v = p2(x, y)
        px[v - 9:v + 10, u - 9:u + 10, :3] = (0.02, 0.25, 0.02)
        px[v - 6:v + 7, u - 6:u + 7, :3] = (0.1, 0.95, 0.2)
    for (x, y) in BARILS:
        u, v = p2(x, y)
        px[v - 8:v + 9, u - 8:u + 9, :3] = (0.25, 0.0, 0.0)
        px[v - 5:v + 6, u - 5:u + 6, :3] = (0.95, 0.05, 0.05)
    out = bpy.data.images.new("plan_sandbar", N, N, alpha=False)
    out.pixels = px[::-1].ravel().tolist()
    out.filepath_raw = os.path.join(dossier, "plan.png")
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    print("rendu", os.path.join(dossier, "plan.png"))

def rendus(dossier, seulement=None):
    sc = bpy.data.scenes[SCENE]
    cam = preparer_rendu(sc)
    os.makedirs(dossier, exist_ok=True)
    r = sc.render
    r.image_settings.file_format = "PNG"
    r.resolution_percentage = 100
    vues_ = []
    vues_.append(("aerien", (1600, 1000), (-190, -230, 175), (8, -6, -6), None))
    vues_.append(("aerien_2", (1600, 1000), (205, 215, 160), (-6, 6, -6), None))
    for (nom, x, y, z, tx, ty, tz) in VUES_OEIL:
        vues_.append((nom, (1280, 720), (x, y, z + 4.5), (tx, ty, tz), 70))
    if not seulement or "plan" in seulement:
        v = vues(6.0, 120.0)
        plan_rendu(dossier, [(a_, b_) for (d_, a_, b_) in v[:12]])
        cam.data.type = "PERSP"
    for (nom, res, pos, cible, fov) in vues_:
        if seulement and nom not in seulement:
            continue
        r.resolution_x, r.resolution_y = res
        if fov:
            cam.data.sensor_fit = "VERTICAL"
            cam.data.angle_y = _rad(fov)
        else:
            cam.data.sensor_fit = "AUTO"
            cam.data.lens = 26
        viser(cam, pos, cible)
        r.filepath = os.path.join(dossier, nom + ".png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print("rendu", r.filepath)


if bpy is None and __name__ == "__main__":
    if "--plan" in sys.argv:
        txt, v = rapport_verifs(None)
        print(txt)
        plan_brouillon(sys.argv[sys.argv.index("--plan") + 1], [(a, b) for (d, a, b) in v[:6]])

if bpy is not None and __name__ == "__main__":
    # blender -b --factory-startup -P map_sandbar.py -- [dossier] [--rendus] [--seulement aerien,oeil_1]
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    dossier = args[0] if args and not args[0].startswith("--") else DOSSIER
    construire()
    exporter(dossier)
    if "--verifs" in args:
        txt, _v = rapport_verifs(os.path.join(dossier, "verifs.txt"))
        print(txt)
    if "--rendus" in args:
        seul = args[args.index("--seulement") + 1].split(",") if "--seulement" in args else None
        rendus(os.path.join(dossier, "rendus"), seul)
