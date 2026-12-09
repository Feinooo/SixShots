# MAP « GRIDLOCK » — Six Shots
# Famille visuelle des clips de référence (sol blanc-lavande quadrillé, structures bleues, blocs orange,
# croix à chaque intersection du quadrillage, plein jour très saturé), avec une architecture NOUVELLE :
#   - au centre « le Carrefour » : plateforme en croix sur piliers (on passe dessous), 2 rampes, garde-corps orange ;
#   - au nord et au sud deux pavillons bleus ouverts (portes et fenêtre encadrées, corniche orange), combat rapproché ;
#   - à l'est et à l'ouest deux remparts surélevés le long du mur d'enceinte (rampe à un bout) ;
#   - quartiers : bloc-tour à toit accessible, arche, coins de murets, grands murs qui coupent les lignes de vue,
#     îlots de caisses en bois peint (simples, empilées en escalier).
# Symétrie : rotation de 180° autour du centre (partie équitable en match à mort).
#
# v2 (2026-12-09, retours du user) : moins d'obstacles (îlots voulus au lieu de caisses éparpillées), enceinte d'un
# seul bloc lavande du sol au sommet (plus de plinthe ni de couronnement bleus), arêtes NETTES comme la référence
# (les biseaux étalaient les croix du quadrillage sur les arêtes), aucune face superposée (cadres, garde-corps,
# corniche et tablier d'un seul tenant), caisses = famille à part avec texture bois peint + relief.
#
# Unités : 1 unité Blender = 1 stud. Tout est posé sur une grille de 4 studs pour que les croix du quadrillage
# tombent sur les arêtes et les coins des blocs (comme dans la référence : croix coupées en T sur les bords).
# Visuel : blocs fusionnés par famille et par zone, UV alignés sur le monde (texture de 8 studs) ; caisses : une
# face = une variante de l'atlas bois (4 variantes, tournées au hasard), petit biseau de 0,06.
# Collisions : liste exacte de boîtes / coins (JSON) -> pièces invisibles côté Roblox (les creux décoratifs n'y sont pas).
#
# Dans le Blender du user :  G = {"__name__": "gridlock"}; exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
#                            G["construire"]() ; G["exporter"](dossier)
# En arrière-plan :           blender -b --factory-startup -P map_gridlock.py -- <dossier_sortie>
import bpy, bmesh, json, math, os, sys

SCENE = "Map_Gridlock"
COLL = "Gridlock"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\gridlock"
TEX = os.path.join(DOSSIER, "textures")
BISEAU_CAISSE = 0.06
ENTERRE = 1.0     # profondeur du pied enterré des pièces posées au sol (visuel seulement)
TUILE_TEX = 8.0   # une texture quadrillée = 2 x 2 carreaux de 4 studs
TUILE_CAISSE = 4.0

# couleurs d'aperçu (Blender) = couleurs mesurées sur les clips ; dans Roblox elles sont réglées sur l'écran du jeu.
# caisse : blanc, la couleur est dans la texture (bois peint orange + clous acier).
COULEURS = {
    "sol":    (198, 216, 252),
    "mur":    (182, 202, 252),
    "bleu":   (50, 150, 249),
    "orange": (243, 133, 24),
    "caisse": (255, 255, 255),
}

# ---------------------------------------------------------------------------------------------------------
# PLAN (x, y = sol, z = haut)
#   ("box", fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, sym)
#   ("rampe", fam, zone, x0, x1, y0, y1, zbas, zhaut, cote_haut, sym)
# trous = ouvertures (portes, fenêtres) : creusées ET retirées des collisions.
# creux = décor seulement (panneaux en retrait des caisses) : pas dans les collisions.
# ---------------------------------------------------------------------------------------------------------
PIECES = []
VISUEL = set()   # id() des pièces purement visuelles (tenons cachés) : ni collision, ni « couvert »

def box(fam, zone, x0, x1, y0, y1, z0, z1, trous=None, creux=None, sym=True, visuel=False):
    p = ["box", fam, zone, x0, x1, y0, y1, z0, z1, trous or [], creux or [], sym]
    PIECES.append(p)
    if visuel:
        VISUEL.add(id(p))

def rampe(fam, zone, x0, x1, y0, y1, zb, zh, haut, sym=True):
    PIECES.append(["rampe", fam, zone, x0, x1, y0, y1, zb, zh, haut, sym])

CADRE, RETRAIT = 0.6, 0.14

def caisse(zone, x0, x1, y0, y1, z0, z1, sym=True):
    # caisse en bois (4 x 4 x 4) : cadre de 0,6 stud, panneaux en retrait de 0,14 (4 côtés + dessus) ;
    # la texture bois a son cadre exactement à 0,6 / 4 = 0,15 de la face
    assert (x1 - x0, y1 - y0, z1 - z0) == (4, 4, 4) and x0 % 4 == 0 and y0 % 4 == 0 and z0 % 4 == 0, "caisse hors grille"
    c, r = CADRE, RETRAIT
    creux = [
        (x0 - 1, x0 + r, y0 + c, y1 - c, z0 + c, z1 - c), (x1 - r, x1 + 1, y0 + c, y1 - c, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 - 1, y0 + r, z0 + c, z1 - c), (x0 + c, x1 - c, y1 - r, y1 + 1, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 + c, y1 - c, z1 - r, z1 + 1),
    ]
    box("caisse", zone, x0, x1, y0, y1, z0, z1, creux=creux, sym=sym)

def pile(zone, x0, x1, y0, y1, n=2, sym=True):
    for i in range(n):
        caisse(zone, x0, x1, y0, y1, 4 * i, 4 * i + 4, sym=sym)

def grand_mur(zone, x0, x1, y0, y1, h=12, sym=True):
    # v3 (2026-12-10, clip du user) : UN bloc d'un seul tenant. Le chapeau qui débordait de 0,4 se voyait comme un
    # décalage en haut du mur ; maintenant toutes les faces sont dans le même plan, le haut tombe sur la grille.
    box("bleu", zone, x0, x1, y0, y1, 0, h, sym=sym)

def muret(zone, x0, x1, y0, y1, h=4, sym=True):
    box("bleu", zone, x0, x1, y0, y1, 0, h, sym=sym)

D = 100      # face intérieure du mur d'enceinte (arène 200 x 200)
H_MUR = 28   # multiple de 4 : les croix du haut du mur tombent pile sur l'arête (coupées en T, comme la référence)

# --- sol et enceinte (déjà complets : sym=False) ---
box("sol", "Sol", -D, D, -D, D, -2, 0, sym=False)
# ENCEINTE = UN SEUL bloc lavande (anneau) du sol jusqu'en haut : même matière, même texture, même finition sur
# tout le périmètre, coins compris (plus de plinthe ni de couronnement bleus).
box("mur", "Enceinte", -D - 4, D + 4, -D - 4, D + 4, 0, H_MUR, trous=[(-D, D, -D, D, -3, H_MUR + 1)], sym=False)

# --- LE CARREFOUR (centre, déjà symétrique) ---
PONT_B, PONT_H = 6.5, 8.0
# tablier en croix d'un seul tenant (plateforme 24 x 24 + 2 bras) : pas de joint entre plateforme et bras
box("bleu", "Centre", -12, 12, -28, 28, PONT_B, PONT_H, sym=False,
    trous=[(-13, -4, 12, 29, 0, 9), (4, 13, 12, 29, 0, 9), (-13, -4, -29, -12, 0, 9), (4, 13, -29, -12, 0, 9)])
for sx in (-1, 1):
    for sy in (-1, 1):
        box("bleu", "Centre", *sorted((sx * 8, sx * 12)), *sorted((sy * 8, sy * 12)), 0, PONT_B, sym=False)
for sy in (-1, 1):
    for sx in (-1, 1):
        box("bleu", "Centre", *sorted((sx * 2, sx * 4)), *sorted((sy * 26, sy * 28)), 0, PONT_B, sym=False)
    # garde-corps du bras : un seul « U » (2 côtés + bout), sans chevauchement
    box("orange", "Centre", -4, 4, *sorted((sy * 11, sy * 28)), PONT_H, PONT_H + 2.5, sym=False,
        trous=[(-3, 3, *sorted((sy * 10, sy * 27)), PONT_H - 1, PONT_H + 3.5)])
for sx in (-1, 1):
    rampe("bleu", "Centre", *sorted((sx * 12, sx * 36)), -4, 4, 0, PONT_H, "-x" if sx > 0 else "+x", sym=False)
# garde-corps des 4 coins de la plateforme : un « L » chacun (avant : 2 boîtes qui se chevauchaient au coin)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("orange", "Centre", *sorted((sx * 4, sx * 12)), *sorted((sy * 4, sy * 12)), PONT_H, PONT_H + 2.5, sym=False,
            trous=[(*sorted((sx * 3, sx * 11)), *sorted((sy * 3, sy * 11)), PONT_H - 1, PONT_H + 3.5)])
box("orange", "Centre", -2, 2, -2, 2, PONT_H, PONT_H + 4, sym=False)       # borne centrale (couvert)

# --- ouvertures encadrées. v3 (2026-12-10, clip du user) : le cadre orange est AFFLEURANT, ses faces avant et
# arrière sont dans le plan des faces du mur (avant : il dépassait de 0,4 de chaque côté = petit décalage visible).
# Le trou du mur = exactement l'extérieur du cadre (arêtes communes, aucune face superposée). Pour que le soleil ne
# passe pas par la jointure (fente plus fine qu'un pixel -> filet blanc), un « tenon » orange caché au milieu de
# l'épaisseur du mur déborde de 0,1 sous la jointure, tout autour du cadre (invisible : il est dans le mur et le cadre).
TENON = 0.1
def ouverture(axe, a0, a1, p0, p1, z0, z1, c=0.8):
    # axe "y" : mur perpendiculaire à Y (épaisseur p0..p1 en Y, ouverture a0..a1 en X) ; axe "x" : l'inverse.
    # Porte (z0 <= 0) : le cadre part du sol, pas d'appui. Fenêtre : appui sous l'ouverture.
    porte = z0 <= 0
    t = TENON
    zb = -3 if porte else z0 - c          # bas du trou dans le mur (sous le pied enterré du mur)
    zc = 0 if porte else z0 - c           # bas du cadre
    zv = -3 if porte else z0              # bas du vide du cadre
    ztb = 0 if porte else zc - t          # bas du tenon
    ztv = -3 if porte else zc + t         # bas du vide du tenon
    def oriente(a_0, a_1, p_0, p_1, z_0, z_1):
        return (a_0, a_1, p_0, p_1, z_0, z_1) if axe == "y" else (p_0, p_1, a_0, a_1, z_0, z_1)
    trou_mur = oriente(a0 - c, a1 + c, p0 - 1, p1 + 1, zb, z1 + c)
    cadre = oriente(a0 - c, a1 + c, p0, p1, zc, z1 + c)
    vide = oriente(a0, a1, p0 - 1, p1 + 1, zv, z1)
    m = (p1 - p0) * 0.25                  # le tenon reste à 1/4 de l'épaisseur de chaque face du mur
    tenon = oriente(a0 - c - t, a1 + c + t, p0 + m, p1 - m, ztb, z1 + c + t)
    vide_tenon = oriente(a0 - c + t, a1 + c - t, p0 + m - 1, p1 - m + 1, ztv, z1 + c - t)
    return (trou_mur, cadre, vide, tenon, vide_tenon)

def mur_ouvert(fam, zone, x0, x1, y0, y1, z0, z1, ouvertures, autres_trous=()):
    trous = list(autres_trous)
    for (tm, cadre, vide, tenon, vide_tenon) in ouvertures:
        trous.append(tm)
        box("orange", zone, *cadre, trous=[vide])
        box("orange", zone, *tenon, trous=[vide_tenon], visuel=True)
    box(fam, zone, x0, x1, y0, y1, z0, z1, trous=trous)

# --- PAVILLON NORD (le sud = rotation 180°) ---
YP0, YP1, XP, HP = 64, 84, 20, 12
# les 4 murs = UN seul anneau (aucun joint d'angle) : 2 portes + fenêtre devant, 1 porte derrière, 1 ouverture par côté
mur_ouvert("bleu", "Pavillon", -XP, XP, YP0, YP1, 0, HP - 1, [
    ouverture("y", -14, -6, YP0, YP0 + 2, 0, 8), ouverture("y", 6, 14, YP0, YP0 + 2, 0, 8),
    ouverture("y", -2, 2, YP0, YP0 + 2, 5, 8), ouverture("y", -4, 4, YP1 - 2, YP1, 0, 8),
    ouverture("x", 70, 78, -XP, -XP + 2, 0, 8), ouverture("x", 70, 78, XP - 2, XP, 0, 8)],
    autres_trous=[(-XP + 2, XP - 2, YP0 + 2, YP1 - 2, -3, HP + 1)])
# v3 (2026-12-10, clip du user) : toit et corniche AFFLEURANTS (avant : le toit débordait de 1 et la corniche de 1,5,
# deux marches visibles sous le rebord). Les murs montent jusqu'à HP - 1, le toit d'un stud les recouvre (même
# emprise) : la façade bleue est d'un seul plan jusqu'à HP, et la corniche orange commence PILE sur la ligne du
# quadrillage (HP = 12, multiple de 4) au lieu d'une ligne de grille 1,5 stud en dessous.
box("bleu", "Pavillon", -XP, XP, YP0, YP1, HP - 1, HP)                           # toit (plafond à HP - 1)
# corniche orange : un seul anneau de 1 stud de large, dans le plan des murs
box("orange", "Pavillon", -XP, XP, YP0, YP1, HP, HP + 2,
    trous=[(-XP + 1, XP - 1, YP0 + 1, YP1 - 1, HP - 1, HP + 3)])
muret("Pavillon", -4, 4, 73, 75)
caisse("Pavillon", -12, -8, 72, 76, 0, 4)
caisse("Pavillon", 24, 28, 88, 92, 0, 4)                                    # ruelle derrière le pavillon
caisse("Pavillon", 28, 32, 88, 92, 0, 4)

# --- REMPART EST (l'ouest = rotation 180°) ---
box("bleu", "Rempart", 88, D, -36, 36, 0, 8)
rampe("bleu", "Rempart", 88, D, 36, 60, 0, 8, "-y")
box("orange", "Rempart", 88, D, -36, -6, 8, 10.5, trous=[(89, D + 1, -35, -5, 7, 11.5)])   # L d'un seul tenant
box("orange", "Rempart", 88, 89, 6, 36, 8, 10.5)
grand_mur("Est", 70, 74, 10, 26)
grand_mur("Est", 70, 74, -26, -10)
# place Est : un seul îlot de couvert (caisse + pile en escalier) au lieu de 3 caisses isolées et d'un muret
caisse("Est", 52, 56, -4, 0, 0, 4)
pile("Est", 56, 60, -4, 0)

# --- QUARTIER NORD-EST (sud-ouest = rotation 180°) : bloc-tour à toit accessible ---
box("bleu", "NE", 52, 68, 68, 80, 0, 8)                                     # bloc-tour
box("orange", "NE", 52, 68, 68, 80, 8, 10.5,                                # garde-corps d'un seul tenant
    trous=[(53, 67, 69, 79, 7, 11.5), (56, 67, 67, 70, 7, 11.5)])
caisse("NE", 56, 60, 64, 68, 0, 4)                                          # marches vers le toit
caisse("NE", 60, 64, 60, 64, 0, 4)
box("bleu", "NE", 32, 48, 36, 48, 0, 4, trous=[(36, 49, 40, 49, -3, 5)])  # coin en L d'un seul tenant (l'enclos en U était fermé)
muret("NE", 60, 72, 48, 52)
pile("NE", 68, 72, 32, 36)                                                  # escalier de caisses
caisse("NE", 72, 76, 32, 36, 0, 4)
box("bleu", "NE", 24, 32, 54, 60, 0, 6)                                     # bloc mi-hauteur

# --- QUARTIER NORD-OUEST (sud-est = rotation 180°) : arche + murets ---
# arche : 2 piliers + linteau orange. v3 (2026-12-10) : linteau AFFLEURANT (il débordait de 0,4 partout) et posé
# sur la ligne du quadrillage (8) ; passage de 8 studs de haut sous le linteau.
box("bleu", "NO", -64, -60, 40, 44, 0, 8)
box("bleu", "NO", -48, -44, 40, 44, 0, 8)
box("orange", "NO", -64, -44, 40, 44, 8, 12)
box("bleu", "NO", -80, -64, 52, 68, 0, 4, trous=[(-81, -68, 56, 69, -3, 5)])  # coins en L d'un seul tenant
box("bleu", "NO", -44, -28, 28, 40, 0, 4, trous=[(-45, -32, 32, 41, -3, 5)])
grand_mur("NO", -40, -36, 52, 70)
pile("NO", -84, -80, 84, 88)
caisse("NO", -80, -76, 84, 88, 0, 4)
caisse("NO", -32, -28, 76, 80, 0, 4)
box("bleu", "NO", -100, -92, 60, 68, 0, 6)                                  # contre le mur (plus de fente de 4 studs)

# --- NORD CENTRAL (entre le bras nord et le pavillon) ---
caisse("Nord", 4, 8, 48, 52, 0, 4)
caisse("Nord", 8, 12, 48, 52, 0, 4)
muret("Nord", -24, -8, 54, 58)

# rotation de 180° : (x, y) -> (-x, -y)
def tourner(p):
    r6 = lambda t: (-t[1], -t[0], -t[3], -t[2], t[4], t[5])
    if p[0] == "box":
        _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, s = p
        return ["box", fam, zone + "_S", -x1, -x0, -y1, -y0, z0, z1, [r6(t) for t in trous], [r6(t) for t in creux], False]
    _, fam, zone, x0, x1, y0, y1, zb, zh, haut, s = p
    inv = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y"}[haut]
    return ["rampe", fam, zone + "_S", -x1, -x0, -y1, -y0, zb, zh, inv, False]

_tournees = []
for p in PIECES:
    if p[-1]:
        q = tourner(p)
        _tournees.append(q)
        if id(p) in VISUEL:
            VISUEL.add(id(q))
PIECES += _tournees

# points d'apparition (x, y, hauteur du sol) : 8 dessinés + leur rotation de 180° = 16
SPAWNS = [(-14, 80, 0), (14, 69, 0), (-44, 92, 0), (92, 92, 0), (60, 74, 8), (95, -24, 8), (-76, 36, 0), (41, 50, 0)]
SPAWNS += [(-x, -y, z) for (x, y, z) in SPAWNS]
# barils explosifs (x, y) : construits par le serveur (modèle BarilExplosif comme sur Port Cargo)
BARILS = [(30, -8), (64, 55), (-20, 47)]
BARILS += [(-x, -y) for (x, y) in BARILS]

# ---------------------------------------------------------------------------------------------------------
# COLLISIONS : boîtes exactes (un bloc troué est découpé en rectangles pleins)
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

def vers_roblox(x, y, z):
    # FBX -Z avant / Y haut : Blender (x, y, z) -> Roblox (x, z, -y)  (vérifié avec les marqueurs à l'import)
    return [round(x, 3), round(z, 3), round(-y, 3)]

def collisions():
    out = []
    for p in PIECES:
        if id(p) in VISUEL:
            continue
        if p[0] == "box":
            _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s = p
            for (a0, a1, b0, b1, c0, c1) in decouper(x0, x1, y0, y1, z0, z1, trous):
                out.append({"t": "box", "c": vers_roblox((a0 + a1) / 2, (b0 + b1) / 2, (c0 + c1) / 2),
                            "s": [round(a1 - a0, 3), round(c1 - c0, 3), round(b1 - b0, 3)], "fam": fam})
        else:
            _, fam, zone, x0, x1, y0, y1, zb, zh, haut, _s = p
            out.append({"t": "rampe", "c": vers_roblox((x0 + x1) / 2, (y0 + y1) / 2, (zb + zh) / 2),
                        "s": [round(x1 - x0, 3), round(zh - zb, 3), round(y1 - y0, 3)], "haut": haut, "fam": fam})
    return out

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
    nom = "Gridlock_" + fam
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    img = nt.nodes.new("ShaderNodeTexImage")
    chemin = os.path.join(TEX, "Gridlock_%s.png" % fam)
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
    chemin_n = os.path.join(TEX, "Gridlock_%s_normal.png" % fam)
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
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return [bm.faces.new([v[i] for i in f]) for f in F]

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

def objet_piece(p, col):
    me = bpy.data.meshes.new("tmp")
    bm = bmesh.new()
    if p[0] == "box":
        _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s = p
        # visuel seulement : tout ce qui est posé au sol descend de 1 stud SOUS le sol (le sol fait 2 d'épaisseur).
        # Sinon la lumière passe sous le pied des murs (fente plus fine qu'un pixel) : liseré clair au pied des
        # murs à l'ombre et entre le sol et l'enceinte. Les collisions restent à z = 0.
        # Sauf les caisses : leur texture est calée sur la caisse de 4 x 4 x 4 (planche du bas entière).
        # et une pièce entièrement couverte par une dalle (mur sous le toit, piliers sous le tablier ou le linteau,
        # corps d'un grand mur sous son chapeau) monte de 0,5 DANS la dalle : même raison (fente de lumière).
        bm_boite(bm, x0, x1, y0, y1, -ENTERRE if (z0 == 0 and fam not in ("sol", "caisse")) else z0, z1 + couvert(p))
        coupes = trous + creux
    else:
        _, fam, zone, x0, x1, y0, y1, zb, zh, haut, _s = p
        coupes = []
        bm_rampe(bm, x0, x1, y0, y1, zb, zh, haut)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("tmp_" + fam, me)
    col.objects.link(ob)
    temps = []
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
    if fam == "caisse":
        # seules les caisses gardent un petit biseau (planches) ; le quadrillage reste à arêtes nettes
        bev = ob.modifiers.new("biseau", "BEVEL")
        bev.width = BISEAU_CAISSE
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(30)
        bev.use_clamp_overlap = True
        bev.harden_normals = True
    return ob, temps

def couvert(p):
    # 0,5 si une autre boîte est posée pile sur le dessus de p et recouvre toute sa surface (sans trou au-dessus)
    _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, _s = p
    if fam in ("sol", "caisse"):
        return 0.0
    for q in PIECES:
        if q is p or q[0] != "box" or q[1] == "caisse" or id(q) in VISUEL or abs(q[7] - z1) > 1e-6:
            continue
        if not (q[3] <= x0 and q[4] >= x1 and q[5] <= y0 and q[6] >= y1):
            continue
        if any(t[0] < x1 and t[1] > x0 and t[2] < y1 and t[3] > y0 and t[4] < z1 + 0.5 and t[5] > z1 for t in q[9]):
            continue
        return min(0.5, (q[8] - q[7]) * 0.5)
    return 0.0

def uv_caisse(me):
    # chaque face de caisse reçoit UNE variante entière de l'atlas bois (2 x 2), tournée de 0 ou 90° :
    # la caisse est retrouvée en reculant de 0,5 stud depuis le centre de la face (caisses sur la grille de 4)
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
            # marge de 0,4 % pour que les mipmaps ne bavent pas sur la variante voisine
            l[uv].uv = (((k % 2) + 0.004 + a * 0.992) * 0.5, ((k // 2) + 0.004 + b * 0.992) * 0.5)
    bm.to_mesh(me)
    bm.free()

def verifier_chevauchements():
    # deux pièces qui se chevauchent en volume = faces superposées (scintillement en jeu) : la liste doit être vide
    solides = []
    for i, p in enumerate(PIECES):
        if p[0] == "box":
            solides += [(i, p[1], p[2], b) for b in decouper(*p[3:9], p[9])]
        else:
            solides.append((i, p[1], p[2], tuple(p[3:9])))
    soucis = []
    E = 0.15        # les incrustations voulues (cadres de 0,1 dans les murs) ne comptent pas
    for a in range(len(solides)):
        ia, fa, za, A = solides[a]
        for b in range(a + 1, len(solides)):
            ib, fb, zb, B = solides[b]
            if ia == ib:
                continue
            if all(min(A[k + 1], B[k + 1]) - max(A[k], B[k]) > E for k in (0, 2, 4)):
                soucis.append((fa, za, A, fb, zb, B))
    return soucis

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

def construire():
    sc, col = scene_et_collection()
    mats = {f: materiau(f) for f in COULEURS}
    objs, temps_tous = [], []
    for p in PIECES:
        ob, temps = objet_piece(p, col)
        objs.append((p, ob))
        temps_tous += temps
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    groupes = {}
    for p, ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        groupes.setdefault("%s_%s" % (p[1].capitalize(), p[2]), []).append((p[1], me))
    for o in [ob for _, ob in objs] + temps_tous:
        bpy.data.objects.remove(o, do_unlink=True)
    total = 0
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
        n = len(me.polygons)
        total += n
        print("%-22s %6d triangles%s" % (cle, n, "   <-- TROP (max 10 000)" if n > 10000 else ""))
    for nom, pos in (("Marqueur_Origine", (0, 0, 0)), ("Marqueur_X", (100, 0, 0)), ("Marqueur_Y", (0, 100, 0)), ("Marqueur_Z", (0, 0, 50))):
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        bm_boite(bm, pos[0] - 0.5, pos[0] + 0.5, pos[1] - 0.5, pos[1] + 0.5, pos[2] - 0.5, pos[2] + 0.5)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        ob.hide_render = True
    print("TOTAL", total, "triangles,", len(PIECES), "pièces,", len(collisions()), "boîtes de collision")
    print("chevauchements :", verifier_chevauchements() or "aucun", "| places :", verifier_places() or "OK")
    return sc

def verifier_places():
    # un point d'apparition / un baril ne doit être dans aucune boîte (marge 1,5 stud autour du perso / baril)
    soucis = []
    boites = []
    for p in PIECES:
        if p[0] == "box":
            boites += decouper(*p[3:9], p[9])
        else:
            boites.append(tuple(p[3:9]))
    def libre(x, y, z, m):
        for (a0, a1, b0, b1, c0, c1) in boites:
            if a0 - m < x < a1 + m and b0 - m < y < b1 + m and c0 < z + 5 and c1 > z + 0.2:
                return False
        return True
    for s in SPAWNS:
        if not libre(*s, 1.5):
            soucis.append(("spawn", s))
    for b in BARILS:
        if not libre(b[0], b[1], 0, 1.8):
            soucis.append(("baril", b))
    return soucis

def exporter(dossier):
    os.makedirs(dossier, exist_ok=True)
    donnees = {
        "collisions": collisions(),
        "spawns": [vers_roblox(x, y, z + 3.2) for (x, y, z) in SPAWNS],
        "barils": [vers_roblox(x, y, 0) for (x, y) in BARILS],
        "demi": D,
    }
    with open(os.path.join(dossier, "gridlock_donnees.json"), "w", encoding="utf-8") as f:
        json.dump(donnees, f, separators=(",", ":"))
    col = bpy.data.collections[COLL]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in col.objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(dossier, "Map_Gridlock.fbx"), use_selection=True,
                             object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", path_mode="STRIP", mesh_smooth_type="FACE")
    print("exporté dans", dossier)

if __name__ == "__main__":
    construire()
    if "--" in sys.argv:
        exporter(sys.argv[sys.argv.index("--") + 1])
