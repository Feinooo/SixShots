# MAP « VERTEX » — Six Shots (5e map)
# MÊME DA que GRIDLOCK (sol blanc-lavande quadrillé, croix à chaque intersection, structures bleues, accents orange,
# caisses en bois peint, enceinte lavande d'un seul bloc, arêtes nettes, tout sur la grille de 4 studs, plein jour) :
# mêmes textures (fichiers identiques, mêmes IDs en ligne), mêmes familles, mêmes couleurs. Architecture NOUVELLE.
# (le plan est décrit en détail plus bas, section PLAN)
#
# Méthode = celle de map_gridlock.py : plan en boîtes et rampes sur la grille de 4 studs, visuel fusionné par
# famille et par secteur (UV alignés sur le monde, texture de 8 studs), collisions exactes en JSON. Pièges des
# « filets blancs » : pieds ENTERRÉS dans le sol, pièces couvertes qui montent de 0,5 dans la dalle du dessus
# (couvert()), aucune face superposée (verifier_chevauchements()), cadres affleurants + tenon caché.
#
# Symétrie : rotation de 90° autour du centre (4 secteurs identiques N / O / S / E) : on dessine le côté NORD, le
# coin NORD-EST et le bastion NORD-EST, le script en fait 4 copies tournées.
#
# Dans le Blender du user :  G = {"__name__": "vertex"}; exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
#                            G["construire"]() ; G["exporter"](dossier)
# En arrière-plan :           blender -b --factory-startup -P map_vertex.py -- <dossier_sortie>
# Sans Blender (plan seul) :  python -I vertex_verifs.py  (exécute ce fichier avec __name__ = "plan")
import json, math, os, sys

try:
    import bpy, bmesh
except ImportError:          # contrôles automatiques hors Blender
    bpy = bmesh = None

SCENE = "Map_Vertex"
COLL = "Vertex"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\maps\vertex"
TEX = os.path.join(DOSSIER, "textures")
BISEAU_CAISSE = 0.06
ENTERRE = 1.0     # profondeur du pied enterré des pièces posées sur un sol (visuel seulement)
TUILE_TEX = 8.0   # une texture quadrillée = 2 x 2 carreaux de 4 studs
TUILE_CAISSE = 4.0

# couleurs d'aperçu (Blender) = celles de GRIDLOCK (mesurées sur les clips) ; en jeu : teintes de l'installeur
COULEURS = {
    "sol":    (198, 216, 252),
    "mur":    (182, 202, 252),
    "bleu":   (50, 150, 249),
    "orange": (243, 133, 24),
    "caisse": (255, 255, 255),
}
# fichiers de texture = ceux de GRIDLOCK (copiés tels quels par vertex_textures.py)
FICHIER_TEX = {f: "Gridlock_%s.png" % f for f in COULEURS}

# ---------------------------------------------------------------------------------------------------------
# PIÈCES (x, y = sol, z = haut ; 1 unité = 1 stud)
#   box   : b = (x0, x1, y0, y1, z0, z1), trous (visuel + collision), creux (visuel seulement),
#           trous_col (collision seulement), coupes (polyèdres convexes retirés du visuel seulement)
#   rampe : b = (x0, x1, y0, y1, zbas, zhaut), haut = côté haut ("+x", "-x", "+y", "-y")
#   visuel=True : pas de collision (tenons cachés) ; colli=True : collision seulement (pas de visuel)
# ---------------------------------------------------------------------------------------------------------
PIECES = []

def box(fam, b, trous=(), creux=(), trous_col=(), coupes=(), sym=True, visuel=False, colli=False, enterre=True):
    PIECES.append({"t": "box", "fam": fam, "b": tuple(b), "trous": list(trous), "creux": list(creux),
                   "trous_col": list(trous_col), "coupes": [list(c) for c in coupes], "sym": sym,
                   "visuel": visuel, "colli": colli, "enterre": enterre})

def rampe(fam, b, haut, sym=True, colli=False):
    PIECES.append({"t": "rampe", "fam": fam, "b": tuple(b), "haut": haut, "trous": [], "creux": [],
                   "trous_col": [], "coupes": [], "sym": sym, "visuel": False, "colli": colli})

CADRE, RETRAIT = 0.6, 0.14

def caisse(x0, y0, z0=0, sym=True):
    # caisse en bois 4 x 4 x 4 (comme GRIDLOCK) : cadre de 0,6, panneaux en retrait de 0,14 (4 côtés + dessus)
    x1, y1, z1 = x0 + 4, y0 + 4, z0 + 4
    assert x0 % 4 == 0 and y0 % 4 == 0 and z0 % 4 == 0, "caisse hors grille"
    c, r = CADRE, RETRAIT
    creux = [
        (x0 - 1, x0 + r, y0 + c, y1 - c, z0 + c, z1 - c), (x1 - r, x1 + 1, y0 + c, y1 - c, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 - 1, y0 + r, z0 + c, z1 - c), (x0 + c, x1 - c, y1 - r, y1 + 1, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 + c, y1 - c, z1 - r, z1 + 1),
    ]
    box("caisse", (x0, x1, y0, y1, z0, z1), creux=creux, sym=sym)

def pile(x0, y0, n=2, z0=0, sym=True):
    for i in range(n):
        caisse(x0, y0, z0 + 4 * i, sym=sym)

def bloc(x0, x1, y0, y1, h, z0=0, fam="bleu", **k):
    box(fam, (x0, x1, y0, y1, z0, z0 + h), **k)

# --- ouvertures encadrées (reprises de GRIDLOCK v3) : cadre orange AFFLEURANT (dans le plan des faces du mur),
# trou du mur = extérieur du cadre, tenon orange caché au milieu de l'épaisseur qui ferme la jointure (filet blanc)
TENON = 0.1
def ouverture(axe, a0, a1, p0, p1, z0, z1, c=0.8):
    porte = z0 <= 0
    t = TENON
    zb = -3 if porte else z0 - c
    zc = 0 if porte else z0 - c
    zv = -3 if porte else z0
    ztb = 0 if porte else zc - t
    ztv = -3 if porte else zc + t
    def oriente(a_0, a_1, p_0, p_1, z_0, z_1):
        return (a_0, a_1, p_0, p_1, z_0, z_1) if axe == "y" else (p_0, p_1, a_0, a_1, z_0, z_1)
    trou_mur = oriente(a0 - c, a1 + c, p0 - 1, p1 + 1, zb, z1 + c)
    cadre = oriente(a0 - c, a1 + c, p0, p1, zc, z1 + c)
    vide = oriente(a0, a1, p0 - 1, p1 + 1, zv, z1)
    m = (p1 - p0) * 0.25
    tenon = oriente(a0 - c - t, a1 + c + t, p0 + m, p1 - m, ztb, z1 + c + t)
    vide_tenon = oriente(a0 - c + t, a1 + c - t, p0 + m - 1, p1 - m + 1, ztv, z1 + c - t)
    return (trou_mur, cadre, vide, tenon, vide_tenon)

def mur_ouvert(fam, b, ouvertures, autres_trous=(), sym=True):
    trous = list(autres_trous)
    for (tm, cadre, vide, tenon, vide_tenon) in ouvertures:
        trous.append(tm)
        box("orange", cadre, trous=[vide], sym=sym)
        box("orange", tenon, trous=[vide_tenon], sym=sym, visuel=True)
    box(fam, b, trous=trous, sym=sym)

def garde_corps(x0, x1, y0, y1, z, cotes, ouverts=(), h=2.5, sym=True):
    # garde-corps orange d'un seul tenant (1 stud d'épaisseur) sur les côtés listés d'une plateforme
    # cotes : sous-ensemble de "-x", "+x", "-y", "+y" ; ouverts : passages (x0, x1, y0, y1) coupés dans le garde-corps
    ix0 = x0 + (1 if "-x" in cotes else -1)
    ix1 = x1 - (1 if "+x" in cotes else -1)
    iy0 = y0 + (1 if "-y" in cotes else -1)
    iy1 = y1 - (1 if "+y" in cotes else -1)
    trous = [(ix0, ix1, iy0, iy1, z - 1, z + h + 1)] + [(a, b, c, d, z - 1, z + h + 1) for (a, b, c, d) in ouverts]
    box("orange", (x0, x1, y0, y1, z, z + h), trous=trous, sym=sym)

# =========================================================================================================
# PLAN (version allégée : beaucoup de sol blanc, couverts de 4 et blocs de 8 ; symétrie à 90° ET par miroir)
#   - au centre, la FOSSE (48 x 48, 4 sous le sol) = petite arène ouverte : le Sommet (8 x 8, couronne orange à 16,
#     repère vu de partout) et 4 couverts bas en L ; 4 rampes taillées dans la dalle ; garde-corps orange bas (2,5)
#     sur le bord, ouverts devant chaque rampe ;
#   - devant chaque sortie de la fosse, la PORTE : deux murets de 4 (on tire par-dessus) ;
#   - sur les diagonales, 4 BASTIONS : plateforme de 16 x 16 à 8, marche de 4 en L côté extérieur, garde-corps côté
#     fosse ; un mur de 8 de chaque côté ;
#   - au milieu de chaque côté, le GRADIN : bloc de 8 sur un socle de 4, balcon orange face à la fosse ; deux murets de
#     4 à ses côtés ; derrière, une poche d'apparition fermée par deux murs de 8 contre l'enceinte ;
#   - dans chaque coin, une TOUR : 16 x 16 à 8, marche de 4 en L, garde-corps ; quelques paires de caisses.
# =========================================================================================================
D = 104      # face intérieure de l'enceinte (arène 208 x 208)
H_MUR = 28    # comme GRIDLOCK
FOND = -4     # fond de la fosse
F = 24        # demi-côté de la fosse (48 x 48)
EP = 6        # épaisseur de la dalle du sol (la fosse et ses rampes y sont TAILLÉES : un seul mesh, aucun joint)
SOLS = (0, FOND)

# --- 4 rampes taillées dans la dalle (côté nord : x -4..4, de la fosse y = F à y = F + 12) ---
TR = (-4, 4, F, F + 12)

def rot_pt(x, y, k):
    for _ in range(k % 4):
        x, y = -y, x
    return x, y

def rot_b(b, k):
    x0, x1, y0, y1 = b[:4]
    for _ in range(k % 4):
        x0, x1, y0, y1 = -y1, -y0, x0, x1
    return (x0, x1, y0, y1) + tuple(b[4:])

ROT_HAUT = {"+x": "+y", "+y": "-x", "-x": "-y", "-y": "+x"}
def rot_haut(h, k):
    for _ in range(k % 4):
        h = ROT_HAUT[h]
    return h

def prisme_rampe(x0, x1, ybas, yhaut, zb, zh):
    # volume AU-DESSUS d'une rampe taillée (montée vers +y, de (ybas, zb) à (yhaut, zh)) : coupe visuelle de la dalle
    pts = []
    for x in (x0, x1):
        pts += [(x, ybas - 1, zb), (x, ybas, zb), (x, yhaut, zh), (x, yhaut, zh + 1), (x, ybas - 1, zh + 1)]
    return pts

coupes, trous_col = [], []
for k in range(4):
    coupes.append([rot_pt(x, y, k) + (z,) for (x, y, z) in prisme_rampe(TR[0], TR[1], TR[2], TR[3], FOND, 0)])
    trous_col.append(rot_b(TR + (FOND, 1), k))
    rampe("sol", rot_b(TR + (FOND, 0), k), rot_haut("+y", k), sym=False, colli=True)
L = F + 4     # bord extérieur de la bordure bleue de la fosse
box("sol", (-D, D, -D, D, -EP, 0), trous=[(-L, L, -L, L, FOND, 1)], trous_col=trous_col, coupes=coupes, sym=False)
# bordure de la fosse : anneau bleu de 4 studs, du fond (pied enterré) jusqu'au ras du sol (dessus AFFLEURANT) ;
# les rampes la traversent (même coupe que la dalle)
box("bleu", (-L, L, -L, L, FOND, 0), trous=[(-F, F, -F, F, FOND - 2, 1)], trous_col=trous_col, coupes=coupes, sym=False)

# --- enceinte : UN SEUL bloc lavande (anneau), comme GRIDLOCK ---
box("mur", (-D - 4, D + 4, -D - 4, D + 4, 0, H_MUR), trous=[(-D, D, -D, D, -3, H_MUR + 1)], sym=False)

# --- LA FOSSE : petite arène ouverte. Le Sommet (repère vu de partout) + 4 couverts bas en L ---
bloc(-4, 4, -4, 4, 16, z0=FOND, sym=False)                        # le Sommet : bleu de -4 à 12 ...
bloc(-4, 4, -4, 4, 4, z0=12, fam="orange", sym=False)              # ... couronne orange de 12 à 16 (affleurante)
# couverts en L dans les coins de la fosse : 4 de haut (dessus au ras du sol), on tire par-dessus
box("bleu", (12, 20, 12, 20, FOND, 0), trous=[(11, 16, 11, 16, FOND - 2, 1)])
# garde-corps bas (2,5) au bord de la fosse, du coin jusqu'à 8 studs de la rampe ; sa face intérieure prolonge la
# paroi de la fosse (affleurant) ; posé sur la bordure bleue (pas de pied enterré : il doublerait la paroi)
box("orange", (8, F + 1, 8, F + 1, 0, 2.5), trous=[(7, F, 7, F, -1, 3.5)], enterre=False)

# --- BASTION NORD-EST (sur la diagonale) : plateforme de 16 x 16 à 8, marche de 4 en L côté extérieur,
# garde-corps orange côté fosse ---
bloc(36, 52, 36, 52, 8)
box("bleu", (44, 56, 44, 56, 0, 4), trous=[(43, 52, 43, 52, -3, 5)])
box("orange", (36, 52, 36, 52, 8, 10.5), trous=[(37, 53, 37, 53, 7, 11.5)])

# --- CÔTÉ NORD : le Gradin = bloc de 8 (24 x 12) sur un socle de 4 (40 x 20), balcon orange face à la fosse ---
bloc(-12, 12, 64, 76, 8)
box("bleu", (-20, 20, 60, 80, 0, 4), trous=[(-12, 12, 64, 76, -3, 5)])
box("orange", (-12, 12, 64, 65, 8, 10.5))

# --- COIN NORD-EST : tour de 16 x 16 à 8, marche de 4 en L côté intérieur, garde-corps en L au coin ---
bloc(88, D, 88, D, 8)
box("bleu", (80, D, 80, D, 0, 4), trous=[(88, D + 1, 88, D + 1, -3, 5)])
box("orange", (88, 96, 88, 96, 8, 10.5), trous=[(89, 97, 89, 97, 7, 11.5)])

# --- portes de la fosse : deux murets de 4 (on tire par-dessus) de part et d'autre de chaque sortie de rampe ---
for _sx in (-1, 1):
    bloc(*sorted((12 * _sx, 32 * _sx)), 40, 44, 4)

# --- couverts du côté nord (symétriques gauche / droite) ---
for _sx in (-1, 1):
    bloc(*sorted((44 * _sx, 48 * _sx)), 80, D, 8)                  # murs de 8 contre l'enceinte : abritent l'arrière
    bloc(*sorted((72 * _sx, 76 * _sx)), 44, 60, 4)                  # murets de 4 de part et d'autre de chaque bastion
    bloc(*sorted((24 * _sx, 36 * _sx)), 64, 68, 4)                  # murets de 4 de chaque côté du Gradin
caisse(56, 80); caisse(60, 80)                                      # caisses devant la poche d'apparition est
caisse(-64, 64); caisse(-60, 64)                                    # caisses entre bastion et Gradin, côté ouest

# --- 4 copies tournées ---
_base = list(PIECES)
for p in _base:
    if not p["sym"]:
        continue
    for k in (1, 2, 3):
        q = dict(p)
        q["b"] = rot_b(p["b"], k)
        for cle in ("trous", "creux", "trous_col"):
            q[cle] = [rot_b(t, k) for t in p[cle]]
        q["coupes"] = [[rot_pt(x, y, k) + (z,) for (x, y, z) in c] for c in p["coupes"]]
        if p["t"] == "rampe":
            q["haut"] = rot_haut(p["haut"], k)
        q["sym"] = False
        PIECES.append(q)

# points d'apparition (x, y, hauteur du sol) : 4 dessinés + leurs 3 rotations = 16
SPAWNS0 = [(68, 68, 0), (0, 92, 0), (64, 96, 0), (-64, 96, 0)]
SPAWNS = [rot_pt(x, y, k) + (z,) for k in range(4) for (x, y, z) in SPAWNS0]
# barils explosifs (x, y, hauteur du sol) : 1 dessiné + 3 rotations = 4
BARILS0 = [(26, 50, 0)]
BARILS = [rot_pt(x, y, k) + (z,) for k in range(4) for (x, y, z) in BARILS0]

# vues de contrôle à hauteur d'yeux (rendus/oeil_N.png) : (x, y, sol, vise_x, vise_y, sol visé, légende)
VUES_OEIL = [
    (0, 56, 0, 0, 0, 0, "porte nord : les deux murets, la rampe taillée, la fosse et le Sommet, bastions de part et d'autre"),
    (-18, -2, FOND, 20, 20, FOND, "dans la fosse : couverts bas en L, garde-corps du bord, Sommet, rampe et porte est"),
    (44, 44, 8, -20, -20, 0, "sur le bastion nord-est : garde-corps, fosse en contrebas, portes, bastion sud-ouest en face"),
    (0, 70, 8, 0, 0, 0, "sur le balcon du Gradin nord : la fosse et le Sommet, les portes, le Gradin sud au fond"),
    (96, 96, 8, 40, 40, 0, "sur la tour d'angle nord-est : poche d'apparition, caisses, bastion et murs de 8"),
    (-80, 76, 0, 20, 20, 0, "au sol, côté nord-ouest : caisses, mur de 8, bastion avec sa marche, murets du Gradin"),
]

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

# ---------------------------------------------------------------------------------------------------------
# COLLISIONS : boîtes exactes (un bloc troué est découpé en rectangles pleins) + rampes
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
    # [(fam, "box", (x0..z1)) | (fam, "rampe", (x0..zh), haut)] : exactement ce qui part dans le JSON
    out = []
    for p in PIECES:
        if p["visuel"]:
            continue
        if p["t"] == "box":
            for c in decouper(*p["b"], p["trous"] + p["trous_col"]):
                out.append((p["fam"], "box", c, None))
        else:
            out.append((p["fam"], "rampe", p["b"], p["haut"]))
    return out

def vers_roblox(x, y, z):
    # FBX -Z avant / Y haut : Blender (x, y, z) -> Roblox (x, z, -y)  (vérifié avec les marqueurs à l'import)
    return [round(x, 3) + 0.0, round(z, 3) + 0.0, round(-y, 3) + 0.0]

def collisions():
    out = []
    for fam, t, b, haut in solides_collision():
        x0, x1, y0, y1, z0, z1 = b
        e = {"t": t, "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
             "s": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "fam": fam}
        if t == "rampe":
            e["haut"] = haut
        out.append(e)
    return out

def verifier_chevauchements():
    # deux pièces visibles qui se chevauchent en volume = faces superposées (scintillement en jeu) : liste vide attendue
    solides = []
    for i, p in enumerate(PIECES):
        if p["colli"]:
            continue
        if p["t"] == "box":
            solides += [(i, p["fam"], b) for b in decouper(*p["b"], p["trous"] + p["trous_col"])]
        else:
            solides.append((i, p["fam"], p["b"]))
    soucis = []
    E = 0.15        # les incrustations voulues (tenons de 0,1 dans les murs) ne comptent pas
    for a in range(len(solides)):
        ia, fa, A = solides[a]
        for b in range(a + 1, len(solides)):
            ib, fb, B = solides[b]
            if ia == ib:
                continue
            if all(min(A[k + 1], B[k + 1]) - max(A[k], B[k]) > E for k in (0, 2, 4)):
                soucis.append((fa, A, fb, B))
    return soucis

def couvert(p):
    # 0,5 si une autre boîte est posée pile sur le dessus de p et recouvre toute sa surface (sans trou au-dessus)
    x0, x1, y0, y1, z0, z1 = p["b"]
    if p["fam"] in ("sol", "caisse"):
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
            # boîte du dessus AFFLEURANTE sur un côté (couronne de même section) : monter dedans superposerait les
            # faces de côté (scintillement) => pas de surépaisseur ; la jointure est fermée par un tenon caché
            return 0.0
        return min(0.5, (c1 - c0) * 0.5)
    return 0.0

def tenons_de_jointure():
    # couronne posée pile sur un bloc de même section (Sommet, poteaux) : tenon caché de la couleur du bloc, en
    # retrait de 0,1 sur les côtés et de 0,1 dans chaque pièce => si la jointure s'ouvre d'un cheveu en jeu (sommets
    # des MeshParts arrondis), on voit du bleu, jamais un filet blanc
    for p in list(PIECES):
        if p["t"] != "box" or p["fam"] in ("sol", "caisse") or p["visuel"] or p["colli"]:
            continue
        x0, x1, y0, y1, z0, z1 = p["b"]
        for q in PIECES:
            if q is p or q["t"] != "box" or q["fam"] == "caisse" or q["visuel"] or q["colli"] or abs(q["b"][4] - z1) > 1e-6:
                continue
            a0, a1, b0, b1 = q["b"][:4]
            if a0 <= x0 and a1 >= x1 and b0 <= y0 and b1 >= y1 and (a0 == x0 or a1 == x1 or b0 == y0 or b1 == y1) \
                    and not q["trous"]:
                box(p["fam"], (x0 + TENON, x1 - TENON, y0 + TENON, y1 - TENON, z1 - TENON, z1 + TENON), sym=False, visuel=True)

tenons_de_jointure()

def bas_visuel(p):
    # pied enterré de 1 stud dans le sol (sauf sol et caisses, dont la texture est calée sur la caisse entière)
    z0 = p["b"][4]
    if p["t"] == "box" and z0 in SOLS and p["fam"] not in ("sol", "caisse") and not p["visuel"] and p.get("enterre", True):
        return z0 - ENTERRE
    return z0

def zone_de(p):
    x0, x1, y0, y1 = p["b"][:4]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if p["fam"] in ("sol", "mur") or max(abs(cx), abs(cy)) < 6:
        return "Centre"
    # secteur (côté N / O / S / E + son coin de droite) : celui dont la rotation ramène la pièce au côté nord
    a = math.degrees(math.atan2(cy, cx))
    a = (a - 45 + 360 + 1e-6) % 360       # 0..90 = secteur N (côté nord + coin NE), 90..180 = O, ...
    return ("N", "O", "S", "E")[int(a // 90)]

# ---------------------------------------------------------------------------------------------------------
# CONSTRUCTION DANS BLENDER
# ---------------------------------------------------------------------------------------------------------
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
        bpy.data.objects.remove(o, do_unlink=True)
    return sc, col

def materiau(fam):
    nom = "Vertex_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img = nt.nodes.new("ShaderNodeTexImage")
    chemin = os.path.join(TEX, FICHIER_TEX[fam])
    if os.path.exists(chemin):
        img.image = bpy.data.images.load(chemin, check_existing=True)
        img.image.reload()
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    c = COULEURS[fam]
    lin = lambda v: (v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4
    mix.inputs[7].default_value = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
    nt.links.new(img.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    chemin_n = os.path.join(TEX, FICHIER_TEX[fam].replace(".png", "_normal.png"))
    if os.path.exists(chemin_n):
        imn = nt.nodes.new("ShaderNodeTexImage")
        imn.image = bpy.data.images.load(chemin_n, check_existing=True)
        imn.image.reload()
        imn.image.colorspace_settings.is_data = True
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(imn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def bm_boite(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F_ = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return [bm.faces.new([v[i] for i in f]) for f in F_]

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

def objet_coupe(col, bm_fill):
    mc = bpy.data.meshes.new("coupe")
    bc = bmesh.new()
    bm_fill(bc)
    bc.to_mesh(mc)
    bc.free()
    oc = bpy.data.objects.new("coupe", mc)
    col.objects.link(oc)
    oc.hide_render = True
    oc.hide_set(True)
    return oc

def objet_piece(p, col):
    me = bpy.data.meshes.new("tmp")
    bm = bmesh.new()
    x0, x1, y0, y1, z0, z1 = p["b"]
    if p["t"] == "box":
        bm_boite(bm, x0, x1, y0, y1, bas_visuel(p), z1 + couvert(p))
    else:
        bm_rampe(bm, x0, x1, y0, y1, z0, z1, p["haut"])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("tmp_" + p["fam"], me)
    col.objects.link(ob)
    temps = []
    for t in p["trous"] + p["creux"]:
        temps.append(objet_coupe(col, lambda bc, t=t: bm_boite(bc, *t)))
    for pts in p["coupes"]:
        def remplir(bc, pts=pts):
            vs = [bc.verts.new(q) for q in pts]
            bmesh.ops.convex_hull(bc, input=vs)
        temps.append(objet_coupe(col, remplir))
    for oc in temps:
        mod = ob.modifiers.new("trou", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = oc
    if p["fam"] == "caisse":
        bev = ob.modifiers.new("biseau", "BEVEL")
        bev.width = BISEAU_CAISSE
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(30)
        bev.use_clamp_overlap = True
        bev.harden_normals = True
    return ob, temps

def uv_caisse(me):
    # chaque face de caisse reçoit UNE variante entière de l'atlas bois (2 x 2), tournée de 0 ou 90° (comme GRIDLOCK)
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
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
    bm.to_mesh(me)
    bm.free()

def uv_monde(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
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
    mats = {f: materiau(f) for f in COULEURS}
    objs, temps_tous = [], []
    for p in PIECES:
        if p["colli"]:
            continue
        ob, temps = objet_piece(p, col)
        objs.append((p, ob))
        temps_tous += temps
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    groupes = {}
    for p, ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        groupes.setdefault("%s_%s" % (p["fam"].capitalize(), zone_de(p)), []).append((p["fam"], me))
    for o in [ob for _, ob in objs] + temps_tous:
        bpy.data.objects.remove(o, do_unlink=True)
    TRIANGLES.clear()
    for cle, lst in sorted(groupes.items()):
        bm = bmesh.new()
        for fam, me in lst:
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(cle)
        bm.to_mesh(me)
        bm.free()
        if lst[0][0] == "caisse":
            uv_caisse(me)
        else:
            uv_monde(me)
        me.materials.append(mats[lst[0][0]])
        ob = bpy.data.objects.new(cle, me)
        col.objects.link(ob)
        TRIANGLES[cle] = len(me.polygons)
        print("%-22s %6d triangles%s" % (cle, len(me.polygons), "   <-- TROP (max 15 000)" if len(me.polygons) > 15000 else ""))
    for nom, pos in (("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)), ("Marqueur_Z", (0, 0, 50))):
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        bm_boite(bm, pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        ob.hide_render = True
    print("TOTAL", sum(TRIANGLES.values()), "triangles,", len(TRIANGLES), "MeshParts,", len(PIECES), "pièces,",
          len(collisions()), "collisions")
    print("chevauchements :", verifier_chevauchements() or "aucun")
    return sc

def exporter(dossier):
    os.makedirs(dossier, exist_ok=True)
    donnees = {
        "collisions": collisions(),
        "spawns": [vers_roblox(x, y, z + 3.2) for (x, y, z) in SPAWNS],
        "barils": [vers_roblox(x, y, z) for (x, y, z) in BARILS],
        "demi": D,
        "lumiere": LUMIERE,
    }
    with open(os.path.join(dossier, "vertex_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees, f, separators=(",", ":"), ensure_ascii=False)
    col = bpy.data.collections[COLL]
    vl = bpy.context.view_layer
    vl.update()           # les objets temporaires des booléens viennent d'être supprimés : liste à rafraîchir
    for o in list(vl.objects):
        if o is not None:
            o.select_set(False)
    for o in col.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Vertex.fbx"), use_selection=True,
                             object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)

if __name__ == "__main__":
    construire()
    if "--" in sys.argv:
        exporter(sys.argv[sys.argv.index("--") + 1])
