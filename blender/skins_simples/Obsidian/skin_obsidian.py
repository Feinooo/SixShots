"""
SIX SHOTS — skin simple « Obsidian Ember » du Sheriff (2026-12-10).

Obsidienne volcanique qui couve encore : verre volcanique noir très brillant aux reflets violet / bleu nuit,
parcouru de fissures de braise orange (plus denses vers la bouche du canon, presque absentes vers la crosse),
fer noirci martelé, cuivre brûlé (teinte de chauffe), crosse en basalte mat granuleux, néons braise.
Contrat : docs/skins_simples/CONTRAT.md — outil commun : blender/skins_simples/commun_skin.py

En direct (Blender du user, via MCP) : construit l'aperçu dans la scène « Skin_Obsidian ».
Headless (bake + rendus) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_obsidian.py
  options après « -- » : sans_vitrine (bake + vue jeu seulement), sans_couteau (pas de lame ni vitrine couteau)
"""
import json
import os
import sys

import bpy

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)

ID = "Obsidian"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Obsidian"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
OBSI_NOIR = (13, 11, 21)        # fond du verre volcanique (un peu violet, jamais 0)
OBSI_VIOLET = (52, 30, 82)      # bandes de coulée violacées
OBSI_NUIT = (20, 29, 60)        # nappes bleu nuit
OBSI_ARETE = (84, 66, 120)      # arêtes qui accrochent la lumière (lisibilité en jeu)
BRAISE_BORD = (138, 22, 7)      # halo rouge sombre autour des fissures
BRAISE_ROUGE = (178, 34, 8)     # fissure, bord du cœur
BRAISE_COEUR = (236, 92, 20)    # cœur orange chaud (la carte émissive fait briller : pas trop clair ici)
FER_SOMBRE = (74, 71, 81)       # creux du martelage
FER_CLAIR = (92, 88, 99)        # bosses du martelage
FER_ARETE = (146, 142, 152)     # arêtes usées, plus claires (le détail est fait d'arêtes : rester sombre)
FER_CHAUFFE = (86, 80, 120)     # fer bleui par la chaleur vers la bouche
BASALTE_SOMBRE = (34, 33, 37)
BASALTE_CLAIR = (68, 66, 71)
BASALTE_CRISTAL = (118, 113, 110)  # petits cristaux clairs (feldspath)
BASALTE_PORE = (20, 19, 22)
ACCENT = (235, 86, 18)          # néons braise : canal fort <= 235, deux canaux <= 140 (ne brûle pas en blanc)
EMIS_TEINTE = (230, 62, 12)     # x force 1,6 -> ~(255, 99, 19) : reste orange, pas jaune
EMIS_FORCE = 1.6
VERRE = (30, 18, 36)            # verre fumé violet-noir

FICHE = {
    "id": ID,
    "nom": "Obsidian Ember",
    "prix": 9000, "niveau": 21,
    "corps": [36, 27, 50], "matCorps": "SmoothPlastic",
    "crosse": [50, 49, 53], "matCrosse": "Basalt",
    "detail": [104, 100, 110],
    "accent": list(ACCENT),
    "finisher": "Ragdoll",
    "textures": ID,
    "verre": list(VERRE), "transVerre": 0.62,
    "couteau": {
        "garde": [100, 96, 104], "matGarde": "Metal", "refletGarde": 0.12,
        "manche": [54, 52, 57], "matManche": "Basalt",
        "stries": [42, 41, 45], "matStries": "Slate",
        "plaquettes": [40, 29, 58], "matPlaquettes": "SmoothPlastic",
        "vis": [188, 110, 72], "matVis": "Metal"
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": ID + "_Emissif.png", "emissifForce": EMIS_FORCE, "emissifTeinte": list(EMIS_TEINTE)},
    "sa_lame": {"couleur": ID + "_Lame_Couleur.png", "metal": ID + "_Lame_Metal.png",
                "rugosite": ID + "_Lame_Rugosite.png", "normale": ID + "_Lame_Normale.png"},
}

L = C["srgb"]  # sRGB 0-255 -> linéaire RGBA


# ------------------------------------------------------------------ PETIT CONSTRUCTEUR DE NŒUDS
class Graphe:
    """Raccourcis pour brancher des nœuds sur les entrées d'UN Principled BSDF (règle du bake)."""

    def __init__(self, mat):
        self.n = mat.node_tree.nodes
        self.l = mat.node_tree.links
        self.k = 0

    def _new(self, typ):
        x = self.n.new(typ)
        x.location = (-1800 + 220 * (self.k // 12), 900 - 150 * (self.k % 12))
        self.k += 1
        return x

    def lien(self, a, sock):
        if a is None:
            return
        if isinstance(a, bpy.types.NodeSocket):
            self.l.new(a, sock)
        else:
            sock.default_value = a

    @staticmethod
    def ent(node, ident):
        return next(s for s in node.inputs if s.identifier == ident)

    @staticmethod
    def sor(node, ident):
        return next(s for s in node.outputs if s.identifier == ident)

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        x = self._new("ShaderNodeMath")
        x.operation = op
        x.use_clamp = clamp
        self.lien(a, x.inputs[0])
        self.lien(b, x.inputs[1])
        self.lien(c, x.inputs[2])
        return x.outputs[0]

    def mr(self, v, a, b, c=0.0, d=1.0, interp="LINEAR", clamp=True):
        x = self._new("ShaderNodeMapRange")
        x.interpolation_type = interp
        x.clamp = clamp
        for ident, val in (("Value", v), ("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self.lien(val, self.ent(x, ident))
        return self.sor(x, "Result")

    def mix(self, f, a, b):
        """mélange de couleurs (a, b = sockets ou couleurs sRGB 0-255)."""
        x = self._new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.clamp_factor = True
        self.lien(f, self.ent(x, "Factor_Float"))
        self.lien(L(a) if isinstance(a, tuple) else a, self.ent(x, "A_Color"))
        self.lien(L(b) if isinstance(b, tuple) else b, self.ent(x, "B_Color"))
        return self.sor(x, "Result_Color")

    def mixf(self, f, a, b):
        x = self._new("ShaderNodeMix")
        x.data_type = "FLOAT"
        x.clamp_factor = True
        self.lien(f, self.ent(x, "Factor_Float"))
        self.lien(a, self.ent(x, "A_Float"))
        self.lien(b, self.ent(x, "B_Float"))
        return self.sor(x, "Result_Float")

    def noise(self, vec, scale, detail=2.0, rough=0.5, couleur=False, dim="3D", distortion=0.0):
        x = self._new("ShaderNodeTexNoise")
        x.noise_dimensions = dim
        self.lien(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough
        x.inputs["Distortion"].default_value = distortion
        return x.outputs["Color"] if couleur else x.outputs["Fac"]

    def vor(self, vec, scale, feature="DISTANCE_TO_EDGE", rand=1.0, dim="3D"):
        x = self._new("ShaderNodeTexVoronoi")
        x.voronoi_dimensions = dim
        x.feature = feature
        self.lien(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Randomness"].default_value = rand
        return x.outputs["Distance"]

    def vec(self, op, a, b=None, scale=None):
        x = self._new("ShaderNodeVectorMath")
        x.operation = op
        self.lien(a, x.inputs[0])
        if b is not None:
            self.lien(b, x.inputs[1])
        if scale is not None:
            self.lien(scale, self.ent(x, "Scale"))
        return x.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else x.outputs["Vector"]

    def sep(self, v):
        x = self._new("ShaderNodeSeparateXYZ")
        self.lien(v, x.inputs[0])
        return x.outputs["X"], x.outputs["Y"], x.outputs["Z"]

    def comb(self, a, b, c):
        x = self._new("ShaderNodeCombineXYZ")
        self.lien(a, x.inputs["X"])
        self.lien(b, x.inputs["Y"])
        self.lien(c, x.inputs["Z"])
        return x.outputs[0]

    def rampe(self, f, arrets):
        x = self._new("ShaderNodeValToRGB")
        self.lien(f, x.inputs["Fac"])
        el = x.color_ramp.elements
        while len(el) > len(arrets):
            el.remove(el[-1])
        while len(el) < len(arrets):
            el.new(0.5)
        for e, (pos, coul) in zip(el, arrets):
            e.position = pos
            e.color = L(coul)
        return x.outputs["Color"]

    def sat(self, col, s=1.12):
        x = self._new("ShaderNodeHueSaturation")
        x.inputs["Saturation"].default_value = s
        self.lien(col, x.inputs["Color"])
        return x.outputs["Color"]

    def bump(self, h, force, dist, normale=None):
        x = self._new("ShaderNodeBump")
        x.inputs["Strength"].default_value = force
        x.inputs["Distance"].default_value = dist
        self.lien(h, x.inputs["Height"])
        self.lien(normale, x.inputs["Normal"])
        return x.outputs["Normal"]

    def geo(self):
        return self._new("ShaderNodeNewGeometry")

    def arete(self, geo, rayon=0.0012, net=(0.996, 0.95)):
        """masque d'arête (1 = arête vive) : écart entre la normale « Bevel » (Cycles) et la normale réelle."""
        bv = self._new("ShaderNodeBevel")
        bv.samples = 16
        bv.inputs["Radius"].default_value = rayon
        d = self.vec("DOT_PRODUCT", bv.outputs["Normal"], geo.outputs["Normal"])
        return self.mr(d, net[0], net[1], 0.0, 1.0, "SMOOTHSTEP")

    def chaleur(self, pos):
        """1 vers la bouche du canon (Y négatif), ~0,35 sur le barillet, 0 vers la crosse (bas, arrière)."""
        x, y, z = self.sep(pos)
        hy = self.mr(y, 0.08, -0.19, 0.0, 1.0, "SMOOTHSTEP")
        hz = self.mr(z, -0.07, 0.03, 0.3, 1.0)
        h = self.math("MULTIPLY", hy, hz)
        bruit = self.math("SUBTRACT", self.noise(pos, 16.0, 3.0, 0.55), 0.5)
        return self.math("MULTIPLY_ADD", bruit, 0.35, h, clamp=True)


def fissure(g, d, demi_mm, echelle, largeur):
    """profil d'une faille : 1 sur l'arête du Voronoi, 0 à demi_mm (millimètres, x largeur 0-1+)."""
    w = g.math("MULTIPLY", largeur, demi_mm / 1000.0 * echelle)
    r = g.math("DIVIDE", d, w)
    return g.mr(r, 0.0, 1.0, 1.0, 0.0, "SMOOTHSTEP")


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def mat_corps():
    m, n, l, b = C["nouveau_mat"]("OBS_Corps")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]  # position monde : continue d'une pièce à l'autre (même repère que le RGX)
    chaleur = g.chaleur(pos)
    # coordonnées tordues : failles irrégulières, cassées
    d1 = g.vec("SCALE", g.vec("SUBTRACT", g.noise(pos, 50.0, 3.0, 0.6, couleur=True), (0.5, 0.5, 0.5)), scale=0.007)
    d2 = g.vec("SCALE", g.vec("SUBTRACT", g.noise(pos, 240.0, 2.0, 0.6, couleur=True), (0.5, 0.5, 0.5)), scale=0.0012)
    pd = g.vec("ADD", g.vec("ADD", pos, d1), d2)
    largeur = g.mr(chaleur, 0.0, 1.0, 0.55, 1.15)
    # 1) grandes failles (cellules ~33 mm, ~2 mm de large : lisibles en vue FPS), partout où il fait chaud
    E1, E2 = 30.0, 105.0
    v1 = g.vor(pd, E1)
    c1 = fissure(g, v1, 0.85, E1, largeur)
    h1 = fissure(g, v1, 2.6, E1, largeur)
    n1 = g.noise(pos, 22.0, 2.0, 0.5)
    g1 = g.math("MULTIPLY", g.math("SUBTRACT", g.math("MULTIPLY", chaleur, 1.35), n1), 8.0, clamp=True)
    # 2) fines failles (cellules ~9,5 mm), seulement vers la bouche
    v2 = g.vor(g.vec("ADD", pd, (0.37, 0.11, 0.73)), E2)
    c2 = fissure(g, v2, 0.24, E2, largeur)
    h2 = fissure(g, v2, 0.75, E2, largeur)
    n2 = g.noise(g.vec("ADD", pos, (1.3, 0.2, 0.5)), 30.0, 2.0, 0.5)
    g2 = g.math("MULTIPLY", g.math("SUBTRACT", g.math("MULTIPLY_ADD", chaleur, 1.25, -0.45), n2), 6.0, clamp=True)
    coeur = g.math("MAXIMUM", g.math("MULTIPLY", c1, g1), g.math("MULTIPLY", g.math("MULTIPLY", c2, g2), 0.85))
    halo = g.math("MAXIMUM", g.math("MULTIPLY", h1, g1), g.math("MULTIPLY", g.math("MULTIPLY", h2, g2), 0.8))
    halo = g.math("POWER", halo, 1.6)
    # intensité qui varie le long des failles + plus chaud vers la bouche
    iv = g.mr(g.noise(pos, 70.0, 2.0, 0.5), 0.3, 0.7, 0.65, 1.0)
    emis = g.math("MULTIPLY", g.math("MULTIPLY", coeur, iv), g.mr(chaleur, 0.0, 1.0, 0.7, 1.0), clamp=True)
    # verre volcanique : bandes de coulée violacées + nappes bleu nuit
    onde = g._new("ShaderNodeTexWave")
    g.lien(pos, onde.inputs["Vector"])
    onde.inputs["Scale"].default_value = 22.0
    onde.inputs["Distortion"].default_value = 7.0
    onde.inputs["Detail"].default_value = 3.0
    onde.inputs["Detail Roughness"].default_value = 0.6
    col = g.mix(g.mr(onde.outputs["Fac"], 0.35, 1.0, 0.0, 0.62), OBSI_NOIR, OBSI_VIOLET)
    col = g.mix(g.mr(g.noise(pos, 9.0, 3.0, 0.5), 0.48, 0.68, 0.0, 0.6), col, OBSI_NUIT)
    arete = g.arete(geo)
    col = g.mix(g.math("MULTIPLY", arete, 0.55), col, OBSI_ARETE)
    # braise : halo rouge sombre puis cœur orange
    col = g.mix(halo, col, BRAISE_BORD)
    braise = g.mix(g.math("POWER", coeur, 2.0), BRAISE_ROUGE, BRAISE_COEUR)
    col = g.mix(coeur, col, braise)
    g.lien(g.sat(col, 1.12), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    rug = g.mr(g.noise(pos, 35.0, 2.0, 0.5), 0.3, 0.7, 0.10, 0.17)
    rug = g.mixf(halo, rug, 0.45)
    g.lien(rug, b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(BRAISE_COEUR)
    g.lien(emis, b.inputs["Emission Strength"])
    # relief : failles en creux
    haut = g.math("SUBTRACT", 1.0, g.math("MULTIPLY_ADD", coeur, 0.4, g.math("MULTIPLY", halo, 0.6)))
    g.lien(g.bump(haut, 0.75, 0.0005), b.inputs["Normal"])
    return m


def mat_detail():
    m, n, l, b = C["nouveau_mat"]("OBS_Detail")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    chaleur = g.chaleur(pos)
    # martelage : cuvettes de ~2,6 mm (Voronoi F1) + petites frappes
    pd = g.vec("ADD", pos, g.vec("SCALE", g.noise(pos, 90.0, 2.0, 0.5, couleur=True), scale=0.0015))
    f1 = g.vor(pd, 520.0, "F1")
    f2 = g.vor(g.vec("ADD", pd, (0.2, 0.5, 0.1)), 1150.0, "F1")
    frappe = g.math("MULTIPLY_ADD", f2, 0.35, f1)
    bosse = g.mr(frappe, 0.15, 0.75, 0.0, 1.0)
    col = g.mix(bosse, FER_SOMBRE, FER_CLAIR)
    col = g.mix(g.mr(g.noise(pos, 28.0, 3.0, 0.55), 0.45, 0.7, 0.0, 0.3), col, (60, 56, 66))  # taches de calamine
    col = g.mix(g.math("MULTIPLY", chaleur, 0.45), col, FER_CHAUFFE)
    arete = g.arete(geo, 0.0010)
    col = g.mix(g.math("MULTIPLY", arete, 0.6), col, FER_ARETE)
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    g.lien(g.mixf(arete, 0.9, 0.97), b.inputs["Metallic"])
    rug = g.mr(bosse, 0.0, 1.0, 0.36, 0.24)
    rug = g.mixf(arete, rug, 0.2)
    g.lien(rug, b.inputs["Roughness"])
    g.lien(g.bump(g.math("POWER", frappe, 0.7), 0.42, 0.0003), b.inputs["Normal"])
    return m


def mat_cuivre():
    m, n, l, b = C["nouveau_mat"]("OBS_Cuivre")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    chaleur = g.chaleur(pos)
    # teinte de chauffe : paille -> bronze -> violet -> bleu en allant vers la bouche, un peu nuageuse
    t = g.math("MULTIPLY_ADD", g.math("SUBTRACT", g.noise(pos, 26.0, 3.0, 0.5), 0.5), 0.55,
               g.math("MULTIPLY_ADD", chaleur, 0.62, 0.2), clamp=True)
    col = g.rampe(t, [(0.00, (206, 112, 64)), (0.28, (224, 160, 88)), (0.45, (184, 86, 66)),
                      (0.60, (142, 70, 144)), (0.78, (68, 94, 192)), (1.00, (96, 128, 206))])
    arete = g.arete(geo, 0.0008)
    col = g.mix(g.math("MULTIPLY", arete, 0.5), col, (232, 154, 112))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.lien(g.mr(g.noise(pos, 60.0, 2.0, 0.5), 0.3, 0.7, 0.22, 0.34), b.inputs["Roughness"])
    return m


def mat_crosse():
    m, n, l, b = C["nouveau_mat"]("OBS_Crosse")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    grain = g.noise(pos, 700.0, 6.0, 0.65)
    col = g.mix(g.mr(grain, 0.35, 0.65), BASALTE_SOMBRE, BASALTE_CLAIR)
    col = g.mix(g.mr(g.noise(pos, 55.0, 3.0, 0.5), 0.4, 0.65, 0.0, 0.35), col, (28, 27, 31))
    # cristaux clairs (feldspath) épars
    vc = g.vor(pos, 420.0, "F1")
    cristal = g.math("MULTIPLY", g.mr(vc, 0.22, 0.12), g.mr(g.noise(pos, 140.0, 2.0, 0.5), 0.47, 0.6))
    col = g.mix(cristal, col, BASALTE_CRISTAL)
    # pores (vésicules) sombres
    vp = g.vor(g.vec("ADD", pos, (0.31, 0.77, 0.19)), 300.0, "F1")
    pore = g.math("MULTIPLY", g.mr(vp, 0.17, 0.09), g.mr(g.noise(g.vec("ADD", pos, (2.0, 1.0, 0.0)), 120.0, 2.0, 0.5), 0.5, 0.62))
    col = g.mix(pore, col, BASALTE_PORE)
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    rug = g.mr(grain, 0.3, 0.7, 0.80, 0.92)
    rug = g.mixf(cristal, rug, 0.5)
    g.lien(rug, b.inputs["Roughness"])
    haut = g.math("SUBTRACT", grain, g.math("MULTIPLY", pore, 0.6))
    g.lien(g.bump(haut, 0.5, 0.0003), b.inputs["Normal"])
    return m


def mat_interne():
    return C["mat_uni"]("OBS_Interne", (40, 38, 44), 0.6, 0.5)


def mat_interne_clair():
    """canon interne : acier rougi qui couve (lueur au fond du canon)."""
    m, n, l, b = C["nouveau_mat"]("OBS_InterneClair")
    b.inputs["Base Color"].default_value = L((150, 40, 12))
    b.inputs["Metallic"].default_value = 0.3
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Emission Color"].default_value = L(BRAISE_COEUR)
    b.inputs["Emission Strength"].default_value = 0.75
    return m


def mat_lame():
    """plat de la lame (Teinte_Lame, UV 1024x256) : acier sombre forgé + quelques fissures de braise.
    Coordonnées Object de Teinte_Lame : Z = le long de la lame (0,44 garde -> 2,26 pointe), Y = hauteur,
    X = épaisseur (ignorée : les deux faces ont le même motif ; motif valable lame retournée haut/bas)."""
    m, n, l, b = C["nouveau_mat"]("OBS_Lame")
    g = Graphe(m)
    tc = g._new("ShaderNodeTexCoord")
    x, y, z = g.sep(tc.outputs["Object"])
    q = g.comb(z, y, 0.0)
    qd = g.vec("ADD", q, g.vec("SCALE", g.vec("SUBTRACT", g.noise(q, 6.0, 3.0, 0.6, couleur=True), (0.5, 0.5, 0.5)), scale=0.06))
    qd = g.vec("ADD", qd, g.vec("SCALE", g.vec("SUBTRACT", g.noise(q, 30.0, 2.0, 0.6, couleur=True), (0.5, 0.5, 0.5)), scale=0.01))
    E = 5.5
    v = g.vor(qd, E, dim="2D")
    chaud = g.mr(z, 0.6, 2.1, 0.42, 1.0)  # un peu plus de failles vers la pointe
    gate = g.math("MULTIPLY", g.math("SUBTRACT", g.math("MULTIPLY", chaud, 1.0), g.noise(q, 3.5, 2.0, 0.5)), 7.0, clamp=True)

    def prof(demi):
        r = g.math("DIVIDE", v, demi * E)
        return g.mr(r, 0.0, 1.0, 1.0, 0.0, "SMOOTHSTEP")
    coeur = g.math("MULTIPLY", prof(0.0075), gate)
    halo = g.math("POWER", g.math("MULTIPLY", prof(0.022), gate), 1.6)
    # acier sombre : stries de forge le long de la lame + nuages
    stries = g.noise(g.comb(z, g.math("MULTIPLY", y, 30.0), 0.0), 2.5, 3.0, 0.5)
    col = g.mix(g.mr(stries, 0.35, 0.65), (70, 68, 79), (96, 93, 104))
    col = g.mix(g.mr(g.noise(q, 2.0, 3.0, 0.5), 0.45, 0.7, 0.0, 0.6), col, (50, 46, 64))
    col = g.mix(halo, col, (112, 20, 8))
    col = g.mix(coeur, col, g.mix(g.math("POWER", coeur, 2.0), BRAISE_ROUGE, (246, 100, 26)))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    g.lien(g.mixf(halo, 0.72, 0.0), b.inputs["Metallic"])
    rug = g.mr(stries, 0.3, 0.7, 0.28, 0.40)
    g.lien(g.mixf(halo, rug, 0.6), b.inputs["Roughness"])
    haut = g.math("SUBTRACT", 1.0, g.math("MULTIPLY_ADD", coeur, 0.4, g.math("MULTIPLY", halo, 0.6)))
    g.lien(g.bump(haut, 0.5, 0.004), b.inputs["Normal"])
    return m


def recharger(fichiers):
    """une image déjà chargée avant un bake garderait ses anciens pixels : on la relit."""
    for img in bpy.data.images:
        try:
            if img.filepath and os.path.normcase(bpy.path.abspath(img.filepath)) in fichiers:
                img.reload()
        except Exception:
            pass


# ------------------------------------------------------------------ PROGRAMME
objs = C["preparer"](ID)
mats = {"corps": mat_corps(), "detail": mat_detail(), "cuivre": mat_cuivre(), "crosse": mat_crosse(),
        "interne": mat_interne(), "interne_clair": mat_interne_clair()}
C["appliquer_zones"](objs, mats, accent=ACCENT, neon_mat=None, verre=VERRE, trans_verre=FICHE["transVerre"])

if C["EN_DIRECT"]:
    C["montrer"](objs)
else:
    os.makedirs(os.path.join(D, "rendus"), exist_ok=True)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(FICHE, f, indent=2, ensure_ascii=False)
    faits = C["cuire"](objs, D, ID, res=1024, emissif=True)
    recharger({os.path.normcase(x) for x in faits})
    C["appliquer_cuit"](objs, D, ID, emissif_couleur=EMIS_TEINTE, emissif_force=EMIS_FORCE)
    C["rendu_vue_jeu"](objs, os.path.join(D, "rendus", "vue_jeu.png"))
    if "sans_couteau" not in ARGS:
        k = C["charger_couteau"](FICHE["couteau"])
        teinte = next(o for o in k if o.type == "MESH" and C["base"](o.name) == "Teinte_Lame")
        teinte.data.materials.clear()
        teinte.data.materials.append(mat_lame())
        faits = C["cuire"](objs, D, ID + "_Lame", cibles=[teinte], taille=(1024, 256))
        recharger({os.path.normcase(x) for x in faits})
        teinte.data.materials.clear()
        teinte.data.materials.append(C["mat_cuit"]("OBS_Lame_Cuite", D, ID + "_Lame"))
        # Roblox : Basalt / Slate sont des matières mates (l'outil commun ne connaît pas Basalt)
        for nom, rugo in (("SKN_K_manche", 0.85), ("SKN_K_stries", 0.8)):
            mk = bpy.data.materials.get(nom)
            if mk:
                C["bsdf"](mk).inputs["Roughness"].default_value = rugo
        mp = bpy.data.materials.get("SKN_K_plaquettes")
        if mp:
            C["bsdf"](mp).inputs["Roughness"].default_value = 0.2  # obsidienne polie
        if "sans_vitrine" not in ARGS:
            C["rendu_vitrine"](objs, os.path.join(D, "rendus"), couteau_objs=k)
    print("OBSIDIAN : fini")
