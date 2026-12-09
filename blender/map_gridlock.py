# MAP « GRIDLOCK » — Six Shots
# Famille visuelle des clips de référence (sol blanc-lavande quadrillé, structures bleues, caisses orange,
# croix à chaque intersection du quadrillage, plein jour très saturé), avec une architecture NOUVELLE :
#   - au centre « le Carrefour » : plateforme en croix sur piliers (on passe dessous), 2 rampes, parapets orange ;
#   - au nord et au sud deux pavillons bleus ouverts (portes, fenêtre, corniche orange), combat rapproché ;
#   - à l'est et à l'ouest deux remparts surélevés le long du mur d'enceinte (rampe à un bout) ;
#   - quartiers : bloc-tour à toit accessible, arche, enclos de murets, grands murs qui coupent les lignes de vue,
#     caisses à panneaux (simples, doubles, empilées en escalier).
# Symétrie : rotation de 180° autour du centre (partie équitable en match à mort).
#
# Unités : 1 unité Blender = 1 stud. Tout est posé sur une grille de 4 studs pour que les croix du quadrillage
# tombent sur les arêtes et les coins des blocs (comme dans la référence).
# Visuel : blocs biseautés (0,15 stud) fusionnés par famille et par zone, UV alignés sur le monde (texture de 8 studs).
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
BISEAU = 0.15
TUILE_TEX = 8.0   # une texture = 2 x 2 carreaux de 4 studs

# couleurs d'aperçu (Blender) = couleurs mesurées sur les clips ; dans Roblox elles sont réglées sur l'écran du jeu
COULEURS = {
    "sol":    (198, 216, 252),
    "mur":    (182, 202, 252),
    "bleu":   (50, 150, 249),
    "orange": (243, 133, 24),
}

# ---------------------------------------------------------------------------------------------------------
# PLAN (x, y = sol, z = haut)
#   ("box", fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, sym)
#   ("rampe", fam, zone, x0, x1, y0, y1, zbas, zhaut, cote_haut, sym)
# trous = ouvertures (portes, fenêtres) : creusées ET retirées des collisions.
# creux = décor seulement (panneaux en retrait des caisses) : pas dans les collisions.
# ---------------------------------------------------------------------------------------------------------
PIECES = []

def box(fam, zone, x0, x1, y0, y1, z0, z1, trous=None, creux=None, sym=True):
    PIECES.append(["box", fam, zone, x0, x1, y0, y1, z0, z1, trous or [], creux or [], sym])

def rampe(fam, zone, x0, x1, y0, y1, zb, zh, haut, sym=True):
    PIECES.append(["rampe", fam, zone, x0, x1, y0, y1, zb, zh, haut, sym])

CADRE, RETRAIT = 0.6, 0.14

def caisse(zone, x0, x1, y0, y1, z0, z1, sym=True):
    # caisse orange à panneaux : cadre de 0,6 stud, panneaux en retrait de 0,14 (4 côtés + dessus)
    c, r = CADRE, RETRAIT
    creux = [
        (x0 - 1, x0 + r, y0 + c, y1 - c, z0 + c, z1 - c), (x1 - r, x1 + 1, y0 + c, y1 - c, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 - 1, y0 + r, z0 + c, z1 - c), (x0 + c, x1 - c, y1 - r, y1 + 1, z0 + c, z1 - c),
        (x0 + c, x1 - c, y0 + c, y1 - c, z1 - r, z1 + 1),
    ]
    box("orange", zone, x0, x1, y0, y1, z0, z1, creux=creux, sym=sym)

def pile(zone, x0, x1, y0, y1, n=2, sym=True):
    for i in range(n):
        caisse(zone, x0, x1, y0, y1, 4 * i, 4 * i + 4, sym=sym)

def grand_mur(zone, x0, x1, y0, y1, h=12, sym=True):
    # grand mur bleu + chapeau qui déborde de 0,4 (ligne d'ombre sous le chapeau)
    box("bleu", zone, x0, x1, y0, y1, 0, h - 1, sym=sym)
    box("bleu", zone, x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, h - 1, h, sym=sym)

def muret(zone, x0, x1, y0, y1, h=4, sym=True):
    box("bleu", zone, x0, x1, y0, y1, 0, h, sym=sym)

D = 100      # face intérieure du mur d'enceinte (arène 200 x 200)
H_MUR = 28

# --- sol et enceinte (déjà complets : sym=False) ---
box("sol", "Sol", -D, D, -D, D, -2, 0, sym=False)
box("mur", "Enceinte", -D - 4, D + 4, D, D + 4, 0, H_MUR, sym=False)
box("mur", "Enceinte", -D - 4, D + 4, -D - 4, -D, 0, H_MUR, sym=False)
box("mur", "Enceinte", D, D + 4, -D, D, 0, H_MUR, sym=False)
box("mur", "Enceinte", -D - 4, -D, -D, D, 0, H_MUR, sym=False)
# couronnement bleu (déborde de 0,6 côté arène)
box("bleu", "Enceinte", -D - 4.5, D + 4.5, D - 0.6, D + 4.5, H_MUR, H_MUR + 1.2, sym=False)
box("bleu", "Enceinte", -D - 4.5, D + 4.5, -D - 4.5, -D + 0.6, H_MUR, H_MUR + 1.2, sym=False)
box("bleu", "Enceinte", D - 0.6, D + 4.5, -D + 0.6, D - 0.6, H_MUR, H_MUR + 1.2, sym=False)
box("bleu", "Enceinte", -D - 4.5, -D + 0.6, -D + 0.6, D - 0.6, H_MUR, H_MUR + 1.2, sym=False)
# plinthe bleue au pied de l'enceinte (1 stud)
box("bleu", "Enceinte", -D, D, D - 0.5, D, 0, 1, sym=False)
box("bleu", "Enceinte", -D, D, -D, -D + 0.5, 0, 1, sym=False)
box("bleu", "Enceinte", D - 0.5, D, -D + 0.5, D - 0.5, 0, 1, sym=False)
box("bleu", "Enceinte", -D, -D + 0.5, -D + 0.5, D - 0.5, 0, 1, sym=False)

# --- LE CARREFOUR (centre, déjà symétrique) ---
PONT_B, PONT_H = 6.5, 8.0
box("bleu", "Centre", -12, 12, -12, 12, PONT_B, PONT_H, sym=False)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("bleu", "Centre", *sorted((sx * 8, sx * 12)), *sorted((sy * 8, sy * 12)), 0, PONT_B, sym=False)
for sy in (-1, 1):
    box("bleu", "Centre", -4, 4, *sorted((sy * 12, sy * 28)), PONT_B, PONT_H, sym=False)
    for sx in (-1, 1):
        box("bleu", "Centre", *sorted((sx * 2, sx * 4)), *sorted((sy * 26, sy * 28)), 0, PONT_B, sym=False)
    box("orange", "Centre", -4, -3, *sorted((sy * 12, sy * 27)), PONT_H, PONT_H + 2.5, sym=False)
    box("orange", "Centre", 3, 4, *sorted((sy * 12, sy * 27)), PONT_H, PONT_H + 2.5, sym=False)
    box("orange", "Centre", -4, 4, *sorted((sy * 27, sy * 28)), PONT_H, PONT_H + 2.5, sym=False)
for sx in (-1, 1):
    rampe("bleu", "Centre", *sorted((sx * 12, sx * 36)), -4, 4, 0, PONT_H, "-x" if sx > 0 else "+x", sym=False)
for s in (-1, 1):
    for a0, a1 in ((-12, -4), (4, 12)):
        box("orange", "Centre", a0, a1, *sorted((s * 11, s * 12)), PONT_H, PONT_H + 2.5, sym=False)
        box("orange", "Centre", *sorted((s * 11, s * 12)), *sorted((a0 * 1.0, a1 * 1.0)), PONT_H, PONT_H + 2.5, sym=False)
box("orange", "Centre", -2, 2, -2, 2, PONT_H, PONT_H + 4, sym=False)       # borne centrale (couvert)

# --- PAVILLON NORD (le sud = rotation 180°) ---
YP0, YP1, XP, HP = 64, 84, 20, 12
box("bleu", "Pavillon", -XP, XP, YP0, YP0 + 2, 0, HP,
    trous=[(-14, -6, YP0 - 1, YP0 + 3, 0, 8), (6, 14, YP0 - 1, YP0 + 3, 0, 8), (-2, 2, YP0 - 1, YP0 + 3, 5, 8)])
box("bleu", "Pavillon", -XP, XP, YP1 - 2, YP1, 0, HP, trous=[(-4, 4, YP1 - 3, YP1 + 1, 0, 8)])
for sx in (-1, 1):
    x0, x1 = sorted((sx * (XP - 2), sx * XP))
    box("bleu", "Pavillon", x0, x1, YP0 + 2, YP1 - 2, 0, HP, trous=[(x0 - 1, x1 + 1, 70, 78, 0, 8)])
box("bleu", "Pavillon", -XP - 1, XP + 1, YP0 - 1, YP1 + 1, HP, HP + 1.5)
box("orange", "Pavillon", -XP - 1.5, XP + 1.5, YP0 - 1.5, YP0 - 0.5, HP + 1.5, HP + 2.3)
box("orange", "Pavillon", -XP - 1.5, XP + 1.5, YP1 + 0.5, YP1 + 1.5, HP + 1.5, HP + 2.3)
box("orange", "Pavillon", -XP - 1.5, -XP - 0.5, YP0 - 0.5, YP1 + 0.5, HP + 1.5, HP + 2.3)
box("orange", "Pavillon", XP + 0.5, XP + 1.5, YP0 - 0.5, YP1 + 0.5, HP + 1.5, HP + 2.3)
for d0, d1 in ((-14, -6), (6, 14)):
    box("orange", "Pavillon", d0 - 0.8, d0, YP0 - 0.4, YP0 + 2.4, 0, 8.8)
    box("orange", "Pavillon", d1, d1 + 0.8, YP0 - 0.4, YP0 + 2.4, 0, 8.8)
    box("orange", "Pavillon", d0, d1, YP0 - 0.4, YP0 + 2.4, 8, 8.8)
box("orange", "Pavillon", -2.6, 2.6, YP0 - 0.4, YP0 + 2.4, 4.4, 5.0)      # appui de fenêtre
caisse("Pavillon", -14, -10, 72, 76, 0, 4)
caisse("Pavillon", 8, 16, 74, 78, 0, 4)
muret("Pavillon", -4, 4, 73, 75)
caisse("Pavillon", 26, 30, 88, 92, 0, 4)                                    # ruelle derrière le pavillon
caisse("Pavillon", 30, 34, 88, 92, 0, 4)

# --- REMPART EST (l'ouest = rotation 180°) ---
box("bleu", "Rempart", 88, D, -36, 36, 0, 8)
rampe("bleu", "Rempart", 88, D, 36, 60, 0, 8, "-y")
box("orange", "Rempart", 88, 89, -36, -6, 8, 10.5)
box("orange", "Rempart", 88, 89, 6, 36, 8, 10.5)
box("orange", "Rempart", 89, D, -36, -35, 8, 10.5)
grand_mur("Est", 70, 74, 10, 26)
grand_mur("Est", 70, 74, -26, -10)
muret("Est", 44, 48, 12, 24)
caisse("Est", 52, 56, -16, -12, 0, 4)
caisse("Est", 78, 82, -2, 2, 0, 4)
caisse("Est", 56, 60, 4, 8, 0, 4)

# --- QUARTIER NORD-EST (sud-ouest = rotation 180°) : bloc-tour à toit accessible + enclos ---
box("bleu", "NE", 52, 68, 68, 80, 0, 8)                                     # bloc-tour
box("orange", "NE", 52, 68, 79, 80, 8, 10.5)
box("orange", "NE", 67, 68, 68, 79, 8, 10.5)
box("orange", "NE", 52, 53, 68, 79, 8, 10.5)
box("orange", "NE", 53, 56, 68, 69, 8, 10.5)
caisse("NE", 56, 60, 64, 68, 0, 4)                                          # marche vers le toit
caisse("NE", 60, 64, 60, 64, 0, 4)
muret("NE", 32, 48, 36, 40)                                                 # enclos en U
muret("NE", 32, 36, 40, 52)
muret("NE", 44, 48, 40, 46)
grand_mur("NE", 78, 82, 28, 48)
muret("NE", 58, 76, 48, 52)
muret("NE", 58, 62, 30, 40)
caisse("NE", 38, 42, 44, 48, 0, 4)
caisse("NE", 50, 54, 40, 44, 0, 4)
caisse("NE", 54, 58, 40, 44, 0, 4)
pile("NE", 68, 72, 34, 38)
caisse("NE", 72, 76, 34, 38, 0, 4)
caisse("NE", 84, 88, 64, 68, 0, 4)
box("bleu", "NE", 24, 32, 54, 60, 0, 6)                                     # bloc mi-hauteur

# --- QUARTIER NORD-OUEST (sud-est = rotation 180°) : arche + murets ---
box("bleu", "NO", -64, -60, 40, 44, 0, 10)                                  # arche : 2 piliers + linteau orange
box("bleu", "NO", -48, -44, 40, 44, 0, 10)
box("orange", "NO", -64.4, -43.6, 39.6, 44.4, 10, 12)
muret("NO", -80, -64, 52, 56)
muret("NO", -68, -64, 56, 68)
muret("NO", -44, -28, 28, 32)
muret("NO", -32, -28, 32, 40)
grand_mur("NO", -40, -36, 52, 70)
caisse("NO", -54, -50, 48, 52, 0, 4)
caisse("NO", -76, -72, 72, 76, 0, 4)
caisse("NO", -72, -68, 72, 76, 0, 4)
pile("NO", -84, -80, 84, 88)
caisse("NO", -80, -76, 84, 88, 0, 4)
caisse("NO", -30, -26, 76, 80, 0, 4)
box("bleu", "NO", -96, -88, 60, 68, 0, 6)
caisse("NO", -58, -54, 24, 28, 0, 4)

# --- NORD CENTRAL (entre le bras nord et le pavillon) ---
caisse("Nord", -10, -6, 40, 44, 0, 4)
caisse("Nord", 6, 10, 48, 52, 0, 4)
caisse("Nord", 10, 14, 48, 52, 0, 4)
muret("Nord", -24, -8, 54, 58)
box("bleu", "Nord", 20, 24, 32, 40, 0, 8)

# rotation de 180° : (x, y) -> (-x, -y)
def tourner(p):
    r6 = lambda t: (-t[1], -t[0], -t[3], -t[2], t[4], t[5])
    if p[0] == "box":
        _, fam, zone, x0, x1, y0, y1, z0, z1, trous, creux, s = p
        return ["box", fam, zone + "_S", -x1, -x0, -y1, -y0, z0, z1, [r6(t) for t in trous], [r6(t) for t in creux], False]
    _, fam, zone, x0, x1, y0, y1, zb, zh, haut, s = p
    inv = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y"}[haut]
    return ["rampe", fam, zone + "_S", -x1, -x0, -y1, -y0, zb, zh, inv, False]

PIECES += [tourner(p) for p in PIECES if p[-1]]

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
        bm_boite(bm, x0, x1, y0, y1, z0, z1)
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
    if fam != "sol":
        bev = ob.modifiers.new("biseau", "BEVEL")
        bev.width = BISEAU if not creux_seul(p) else 0.08
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(30)
        bev.use_clamp_overlap = True
        bev.harden_normals = True
    return ob, temps

def creux_seul(p):
    return p[0] == "box" and bool(p[10]) and not p[9]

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
