"""
SIX SHOTS — camo de Noël « Candy Cane » du Sheriff RGX (CHRISTMAS CRATE, 2026-12-11).

Sucre d'orge : l'arme entière est traitée comme UNE canne en sucre, tordue en crochet (le canon = la tige droite,
la crosse = le crochet). Les rayures suivent une hélice autour d'une ligne médiane coudée (tige droite le long du
canon, arc de cercle derrière le barillet, puis descente le long de la crosse) : elles sont continues d'une pièce à
l'autre, s'inclinent comme sur une vraie canne et s'étirent un peu à l'extérieur du coude.
  corps   = sucre blanc crème verni, large rayure rouge cerise + fin filet rouge (rythme épais / fin / grand blanc),
            léger voile rose contre les rayures, stries de sucre tiré (rugosité qui suit la torsion), rayures très
            légèrement en relief, AO léger dans les creux
  barillet = la même hélice autour de SON axe, à 6 départs : identique après chaque rotation de 60°
  detail  = argent satiné (chanfreins, chien, crêtes) ; cuivre = papier d'alu vert sapin (bobines, cartouches)
  crosse  = sucre cuit vert sapin verni, fins filets blancs qui continuent l'hélice
  néons   = vert sapin vif ; verre = sucre glace clair
Couteau assorti : rayures de sucre d'orge sur le plat de la lame (cartes CandyCane_Lame_*), garde rouge, manche
crème, stries rouges, plaquettes vert sapin, vis argent.
Ne copie pas le Hollyquill : ni or, ni houx, ni piquants, ni ampoules ; c'est un objet « bonbon », pas un ornement.

Contrat : docs/lobby/CONTRAT_CAMOS_NOEL.md + docs/skins_simples/CONTRAT.md ; outil commun : commun_skin.py
Headless :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_candycane.py [-- options]
  options : rapide     = bake + vue jeu (+ zoom) seulement
            sans_bake  = relit les cartes déjà cuites (rendus seulement)
            variantes  = vues jeu de variantes néons / verre dans rendus/variantes/
            profil     = (avec rapide) ajoute un rendu vitrine de profil rapide
En direct (Blender du user, via MCP) : construit l'aperçu dans la scène « Skin_CandyCane ».
"""
import json
import math
import os
import sys

import bpy

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)

ID = "CandyCane"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\CandyCane"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
L = C["srgb"]

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
SUCRE = (240, 235, 226)          # blanc crème (max ~240 : pas de blanc cramé sur GRIDLOCK)
SUCRE_2 = (236, 229, 218)        # nuances du sucre tiré
ROUGE = (206, 20, 42)            # rouge cerise des rayures (saturé : Roblox ternit)
ROUGE_2 = (186, 12, 34)          # rouge plus dense (stries)
VERT = (20, 118, 62)             # filet vert sapin
ARGENT = (186, 192, 202)         # detail : argent satiné
ARGENT_2 = (200, 205, 214)
ALU_VERT = (30, 132, 74)         # cuivre : papier d'alu vert sapin
SUCRE_VERT = (22, 112, 60)       # crosse : sucre cuit vert sapin
SUCRE_VERT_CLAIR = (44, 146, 84)
# néons vert sapin vif (v3) : en rouge, les LED se perdaient dans les rayures (tout l'arrière virait au rouge)
ACCENT = (36, 206, 116)          # canal fort <= 235, deux canaux <= 140
# verre « sucre glace » clair (v5) : le verre rouge teintait la mécanique verte en kaki et faisait de grosses
# taches rouges ; un verre sombre ferait des trous gris dans le blanc (leçon du Sakura)
VERRE = (214, 200, 196)
TRANS_VERRE = 0.62
NEON_MAT = None                  # néons allumés

FICHE = {
    "id": ID, "nom": "Candy Cane", "prix": 4000, "niveau": 1,
    "corps": list(SUCRE), "matCorps": "SmoothPlastic",
    "crosse": list(SUCRE_VERT), "matCrosse": "SmoothPlastic",
    "detail": list(ARGENT),
    "accent": list(ACCENT),
    "finisher": "Ragdoll",
    "textures": ID,
    "verre": list(VERRE), "transVerre": TRANS_VERRE,
    "couteau": {
        "garde": list(ROUGE), "matGarde": "SmoothPlastic", "refletGarde": 0.15,
        "manche": [236, 230, 220], "matManche": "SmoothPlastic",
        "stries": list(ROUGE_2), "matStries": "SmoothPlastic",
        "plaquettes": list(VERT), "matPlaquettes": "SmoothPlastic",
        "vis": list(ARGENT), "matVis": "Metal",
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": None, "emissifForce": 0, "emissifTeinte": list(ACCENT)},
    "sa_lame": {"couleur": ID + "_Lame_Couleur.png", "metal": ID + "_Lame_Metal.png",
                "rugosite": ID + "_Lame_Rugosite.png", "normale": ID + "_Lame_Normale.png"},
}

# ------------------------------------------------------------------ LA CANNE (ligne médiane coudée, plan Y-Z)
# tige : le long du canon (axe Y, z = ZA) ; crochet : le long de la crosse (droite par G0, direction DG, vers le bas)
# raccord : arc de rayon R dont le centre tombe dans le vide du pontet (sinon un « éventail » de rayures apparaîtrait
# sur le flanc de la carcasse).
ZA = 0.056
G0 = (0.037, -0.010)
_dg = (0.254, -0.968)
_n = math.hypot(*_dg)
DG = (_dg[0] / _n, _dg[1] / _n)
NG = (-DG[1], DG[0])                    # normale « extérieure » de la crosse (vers l'arrière / le haut)
_t = (ZA - G0[1]) / DG[1]
K = (G0[0] + DG[0] * _t, ZA)            # coin (intersection tige / crochet)
A_MAX = math.acos(DG[0])                # angle du coude (~75°)
R = 0.060
_tl = R * math.tan(A_MAX / 2.0)
T1 = (K[0] - _tl, ZA)                   # fin de la tige droite
OC = (T1[0], ZA - R)                    # centre du coude (dans le pontet)
T2 = (K[0] + _tl * DG[0], K[1] + _tl * DG[1])
L_ARC = R * A_MAX
A_BIS = A_MAX / 2.0 - math.pi           # bissectrice intérieure : séparation tige / crochet côté pontet
N_DEPARTS = 6                           # 6 rayures rouges autour : barillet identique après 60°
PAS = 0.038                             # pas des rayures le long de la canne (m)
BARILLET = (0.0, -0.0185, 0.0465)       # axe du barillet (Marqueur_Centre)
FONDU_CROSSE = 0.05                     # longueur (m) sur laquelle le raccord coude -> crosse s'efface


# ------------------------------------------------------------------ PETIT CONSTRUCTEUR DE NŒUDS
class Graphe:
    """Raccourcis pour brancher des nœuds sur les entrées d'UN Principled BSDF (règle du bake)."""

    def __init__(self, mat):
        self.n = mat.node_tree.nodes
        self.l = mat.node_tree.links
        self.k = 0

    def _new(self, typ):
        x = self.n.new(typ)
        x.location = (-2400 + 220 * (self.k // 14), 1200 - 150 * (self.k % 14))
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

    def add(self, *v):
        o = v[0]
        for w in v[1:]:
            o = self.math("ADD", o, w)
        return o

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def mr(self, v, a, b, c=0.0, d=1.0, interp="LINEAR", clamp=True):
        x = self._new("ShaderNodeMapRange")
        x.interpolation_type = interp
        x.clamp = clamp
        for ident, val in (("Value", v), ("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self.lien(val, self.ent(x, ident))
        return self.sor(x, "Result")

    def mix(self, f, a, b):
        x = self._new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.clamp_factor = True
        self.lien(f, self.ent(x, "Factor_Float"))
        self.lien(L(a) if isinstance(a, tuple) else a, self.ent(x, "A_Color"))
        self.lien(L(b) if isinstance(b, tuple) else b, self.ent(x, "B_Color"))
        return self.sor(x, "Result_Color")

    def multc(self, col, f):
        x = self._new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.blend_type = "MULTIPLY"
        self.lien(1.0, self.ent(x, "Factor_Float"))
        self.lien(col, self.ent(x, "A_Color"))
        self.lien(L(f) if isinstance(f, tuple) else f, self.ent(x, "B_Color"))
        return self.sor(x, "Result_Color")

    def mixf(self, f, a, b):
        x = self._new("ShaderNodeMix")
        x.data_type = "FLOAT"
        x.clamp_factor = True
        self.lien(f, self.ent(x, "Factor_Float"))
        self.lien(a, self.ent(x, "A_Float"))
        self.lien(b, self.ent(x, "B_Float"))
        return self.sor(x, "Result_Float")

    def noise(self, vec, scale, detail=2.0, rough=0.5, couleur=False, distortion=0.0):
        x = self._new("ShaderNodeTexNoise")
        x.noise_dimensions = "3D"
        self.lien(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough
        x.inputs["Distortion"].default_value = distortion
        return x.outputs["Color"] if couleur else x.outputs["Fac"]

    def noise1(self, w, scale, detail=2.0, rough=0.5):
        x = self._new("ShaderNodeTexNoise")
        x.noise_dimensions = "1D"
        self.lien(w, x.inputs["W"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough
        return x.outputs["Fac"]

    def vor(self, vec, scale, feature="F1", rand=1.0, sortie="Distance"):
        x = self._new("ShaderNodeTexVoronoi")
        x.voronoi_dimensions = "3D"
        x.feature = feature
        self.lien(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Randomness"].default_value = rand
        return x.outputs[sortie]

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

    def sat(self, col, s=1.1):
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

    def ao(self, dist=0.006, local=True):
        x = self._new("ShaderNodeAmbientOcclusion")
        x.samples = 16
        x.only_local = local
        x.inputs["Distance"].default_value = dist
        return x.outputs["AO"]

    def arete(self, geo, rayon=0.0010, net=(0.996, 0.95)):
        """masque d'arête vive (1 = arête) : normale « Bevel » de Cycles comparée à la vraie normale."""
        bv = self._new("ShaderNodeBevel")
        bv.samples = 16
        bv.inputs["Radius"].default_value = rayon
        d = self.vec("DOT_PRODUCT", bv.outputs["Normal"], geo.outputs["Normal"])
        return self.mr(d, net[0], net[1], 0.0, 1.0, "SMOOTHSTEP")

    def bande(self, g, centre, demi, flou=0.012):
        """1 dans la bande |g - centre| < demi (g = phase fractionnaire), bords adoucis."""
        d = self.math("ABSOLUTE", self.math("SUBTRACT", g, centre))
        return self.mr(d, demi - flou, demi + flou, 1.0, 0.0, "SMOOTHSTEP")


# ------------------------------------------------------------------ PHASE DES RAYURES
def phase_canne(g, pos):
    """Phase de l'hélice autour de la ligne médiane coudée. Renvoie (phi, s)."""
    x, y, z = g.sep(pos)
    ry = g.math("SUBTRACT", y, OC[0])
    rz = g.math("SUBTRACT", z, OC[1])
    alpha = g.math("ARCTAN2", ry, rz)                          # 0 au bout de la tige, A_MAX au début du crochet
    rho = g.math("SQRT", g.add(g.mul(ry, ry), g.mul(rz, rz)))
    # tige
    s1 = g.math("SUBTRACT", y, T1[0])
    h1 = g.math("SUBTRACT", z, ZA)
    # coude : longueur d'arc mesurée au rayon du point (rho * alpha) et pas sur la ligne médiane, sinon les
    # rayures s'étirent x2 à l'extérieur du coude (l'arrière de la carcasse, plein cadre en vue FPS)
    sa = g.mul(alpha, rho)
    ha = g.math("SUBTRACT", rho, R)
    # crochet
    dy = g.math("SUBTRACT", y, T2[0])
    dz = g.math("SUBTRACT", z, T2[1])
    d2 = g.add(g.mul(dy, DG[0]), g.mul(dz, DG[1]))
    h2 = g.add(g.mul(dy, NG[0]), g.mul(dz, NG[1]))
    # raccord avec le coude (où s = rho * A_MAX = L_ARC + h * A_MAX) : ce décalage s'éteint en descendant la crosse
    raccord = g.mul(g.mul(h2, A_MAX), g.mr(d2, 0.0, FONDU_CROSSE, 1.0, 0.0, "SMOOTHSTEP"))
    s2 = g.add(d2, L_ARC, raccord)
    # régions (par l'angle autour du centre du coude)
    in_arc = g.mul(g.math("GREATER_THAN", alpha, -1e-6), g.math("LESS_THAN", alpha, A_MAX))
    in_s1 = g.mul(g.math("LESS_THAN", alpha, 0.0), g.math("GREATER_THAN", alpha, A_BIS))
    in_s2 = g.math("SUBTRACT", g.math("SUBTRACT", 1.0, in_arc), in_s1)
    s = g.add(g.add(g.mul(s1, in_s1), g.mul(sa, in_arc)), g.mul(s2, in_s2))
    h = g.add(g.add(g.mul(h1, in_s1), g.mul(ha, in_arc)), g.mul(h2, in_s2))
    # section : canon haut et étroit (rapport 2), crosse presque ronde (1,1) ; transition le long du coude
    ah = g.mr(s, 0.0, L_ARC, 2.0, 1.1)
    theta = g.math("ARCTAN2", x, g.math("DIVIDE", h, ah))
    phi = g.add(g.mul(theta, N_DEPARTS / (2.0 * math.pi)), g.mul(s, 1.0 / PAS))
    return phi, s


def phase_barillet(g, pos):
    """Hélice autour de l'axe du barillet (vrai angle, 6 départs) : invariante par rotation de 60°."""
    x, y, z = g.sep(pos)
    theta = g.math("ARCTAN2", g.math("SUBTRACT", x, BARILLET[0]), g.math("SUBTRACT", z, BARILLET[2]))
    s = g.math("SUBTRACT", y, T1[0])
    phi = g.add(g.mul(theta, N_DEPARTS / (2.0 * math.pi)), g.mul(s, 1.0 / PAS))
    return phi, s


def rayures(g, phi):
    """masques (rouge, filet, stries) d'une période : large rayure rouge puis fin filet rouge (rythme classique
    du sucre d'orge : épais / fin / grand blanc). v2 : plus de filet vert sur le corps (trop chargé)."""
    f = g.math("FRACT", phi)
    rouge = g.bande(f, 0.22, 0.17, 0.010)
    filet = g.bande(f, 0.52, 0.045, 0.010)
    # sucre tiré : fines variations PARALLÈLES aux rayures (bruit 1D le long de la phase)
    stries = g.noise1(phi, 9.0, 3.0, 0.55)
    return rouge, filet, stries


def diffusion(g, phi):
    """léger voile rose dans le blanc, contre les rayures (le rouge « bave » un peu dans le sucre tiré)."""
    f = g.math("FRACT", phi)
    d = g.math("MAXIMUM", g.bande(f, 0.22, 0.22, 0.05), g.bande(f, 0.52, 0.09, 0.04))
    return g.mul(d, 0.38)


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def mat_corps(nom, barillet=False):
    m, n, l, b = C["nouveau_mat"](nom)
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]      # monde : continu d'une pièce à l'autre
    phi, s = (phase_barillet if barillet else phase_canne)(g, pos)
    rouge, filet, stries = rayures(g, phi)
    blanc = g.mix(g.mr(g.noise(pos, 26.0, 2.0, 0.5), 0.35, 0.7), SUCRE_2, SUCRE)
    blanc = g.mix(g.mr(stries, 0.3, 0.7, 0.0, 0.5), blanc, (232, 224, 212))
    rge = g.mix(g.mr(stries, 0.25, 0.75), ROUGE_2, ROUGE)
    blanc = g.mix(diffusion(g, phi), blanc, (240, 206, 206))
    col = g.mix(g.math("MAXIMUM", rouge, filet), blanc, rge)
    # AO léger : modelé dans les creux (sinon blanc plat en jeu)
    ao = g.ao(0.006)
    col = g.multc(col, g.mix(g.mr(ao, 0.25, 1.0), (186, 176, 172), (255, 255, 255)))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    # vernis brillant (pas miroir) : 0,17-0,26, stries de sucre tiré dans la rugosité
    rug = g.mr(stries, 0.2, 0.8, 0.17, 0.25)
    rug = g.add(rug, g.mul(g.math("SUBTRACT", 1.0, ao), 0.1))
    g.lien(rug, b.inputs["Roughness"])
    # relief : rayures rouges un peu bombées, stries très légères
    haut = g.add(g.mul(rouge, 0.6), g.mul(filet, 0.45), g.mul(stries, 0.12))
    g.lien(g.bump(haut, 0.32, 0.0003), b.inputs["Normal"])
    return m


def mat_detail():
    m, n, l, b = C["nouveau_mat"]("CC_Detail")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    var = g.noise(pos, 60.0, 2.0, 0.5)
    rayure = g.noise(g.vec("MULTIPLY", pos, (1.0, 0.05, 1.0)), 700.0, 3.0, 0.6)   # fines rayures de polissage
    col = g.mix(g.mr(var, 0.35, 0.7), ARGENT, ARGENT_2)
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.lien(g.add(g.mr(var, 0.3, 0.7, 0.28, 0.34), g.mr(rayure, 0.3, 0.7, -0.03, 0.03)), b.inputs["Roughness"])
    return m


def mat_cuivre():
    """papier d'alu vert sapin (comme l'emballage d'un bonbon) : métal froissé, reflets cassés."""
    m, n, l, b = C["nouveau_mat"]("CC_Cuivre")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    froisse = g.vor(pos, 900.0, "F1", 1.0)
    froisse = g.add(froisse, g.mul(g.noise(pos, 300.0, 3.0, 0.6), 0.6))
    col = g.mix(g.mr(froisse, 0.2, 1.1), ALU_VERT, (48, 160, 96))
    arete = g.arete(geo, 0.0008)
    col = g.mix(g.mul(arete, 0.5), col, (96, 196, 134))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.85
    g.lien(g.mr(froisse, 0.2, 1.1, 0.24, 0.36), b.inputs["Roughness"])
    g.lien(g.bump(froisse, 0.25, 0.0002), b.inputs["Normal"])
    return m


def mat_crosse():
    """sucre cuit vert sapin verni, parcouru de fins filets blancs qui continuent l'hélice du corps
    (v2 : le grain de sucre cristallisé faisait des taches de camouflage)."""
    m, n, l, b = C["nouveau_mat"]("CC_Crosse")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    phi, s = phase_canne(g, pos)
    f = g.math("FRACT", phi)
    filet = g.math("MAXIMUM", g.bande(f, 0.22, 0.05, 0.010), g.bande(f, 0.52, 0.03, 0.010))
    stries = g.noise1(phi, 9.0, 3.0, 0.55)
    nuage = g.noise(pos, 40.0, 3.0, 0.55)
    col = g.mix(g.mr(nuage, 0.35, 0.7), SUCRE_VERT, SUCRE_VERT_CLAIR)
    col = g.mix(g.mr(stries, 0.3, 0.7, 0.0, 0.4), col, (16, 96, 50))
    col = g.mix(filet, col, (226, 236, 226))
    ao = g.ao(0.006)
    col = g.multc(col, g.mix(g.mr(ao, 0.25, 1.0), (170, 170, 170), (255, 255, 255)))
    g.lien(g.sat(col, 1.12), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    g.lien(g.mr(stries, 0.2, 0.8, 0.18, 0.26), b.inputs["Roughness"])
    g.lien(g.bump(g.add(g.mul(filet, 0.5), g.mul(stries, 0.1)), 0.3, 0.0003), b.inputs["Normal"])
    return m


def mat_lame():
    """plat de la lame (Teinte_Lame, coordonnées Object : Z = le long de la lame 0,44 -> 2,26, Y = hauteur).
    Rayures diagonales rouge / blanc (épaisse + filet), motif valable lame retournée haut/bas."""
    m, n, l, b = C["nouveau_mat"]("CC_Lame")
    g = Graphe(m)
    tc = g._new("ShaderNodeTexCoord")
    x, y, z = g.sep(tc.outputs["Object"])
    phi = g.mul(g.add(z, g.mul(y, 0.9)), 1.0 / 0.26)
    rouge, filet, stries = rayures(g, phi)
    blanc = g.mix(g.mr(stries, 0.3, 0.7, 0.0, 0.5), SUCRE, (232, 224, 212))
    blanc = g.mix(diffusion(g, phi), blanc, (240, 206, 206))
    col = g.mix(g.math("MAXIMUM", rouge, filet), blanc, g.mix(g.mr(stries, 0.25, 0.75), ROUGE_2, ROUGE))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    g.lien(g.mr(stries, 0.2, 0.8, 0.16, 0.24), b.inputs["Roughness"])
    g.lien(g.bump(g.add(g.mul(rouge, 0.6), g.mul(filet, 0.45)), 0.25, 0.003), b.inputs["Normal"])
    return m


def construire(objs, accent=ACCENT, verre=VERRE, neon_mat=NEON_MAT):
    mats = {
        "corps": mat_corps("CC_Corps"),
        "detail": mat_detail(),
        "cuivre": mat_cuivre(),
        "crosse": mat_crosse(),
        "interne": C["mat_uni"]("CC_Interne", (112, 18, 32), 0.3, 0.4),
        "interne_clair": C["mat_uni"]("CC_InterneClair", (200, 204, 212), 1.0, 0.25),
    }
    C["appliquer_zones"](objs, mats, accent=accent, verre=verre, trans_verre=TRANS_VERRE, neon_mat=neon_mat)
    m_bar = mat_corps("CC_Corps_Barillet", barillet=True)
    for nom in ("Barillet_Cylinder", "Barillet_Cartouches"):
        o = objs.get(nom)
        if o:
            for slot in o.material_slots:
                if slot.material == mats["corps"]:
                    slot.material = m_bar
    return mats


# ------------------------------------------------------------------ OUTILS
def recharger(fichiers):
    """une image déjà chargée avant un bake garderait ses anciens pixels : on la relit."""
    for img in bpy.data.images:
        try:
            if img.filepath and os.path.normcase(bpy.path.abspath(img.filepath)) in fichiers:
                img.reload()
        except Exception:
            pass


def recadrer(src, dst, boite=(560, 300, 980, 640), facteur=2):
    """agrandit la zone de l'arme dans la vue jeu (pixels du jeu, au plus proche) pour l'auto-critique."""
    import numpy as np
    img = bpy.data.images.load(src)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    x0, y0, x1, y1 = boite
    a = a[h - y1:h - y0, x0:x1]
    a = a.repeat(facteur, axis=0).repeat(facteur, axis=1)
    out = bpy.data.images.new("CC_zoom", a.shape[1], a.shape[0], alpha=False)
    out.pixels.foreach_set(a.ravel())
    out.filepath_raw = dst
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


def lua_c3(c):
    return "Color3.fromRGB(%d, %d, %d)" % tuple(c)


def ecrire_lignes():
    """ligne SKINS (ArenaServer) + entrée CARTES (installer_skins_sa.lua), à coller par le pilote."""
    f = FICHE
    k = f["couteau"]
    morceaux = []
    for cle in ("garde", "manche", "stries", "plaquettes", "vis"):
        if cle in k:
            mc = "mat" + cle[0].upper() + cle[1:]
            s = "%s = %s, %s = \"%s\"" % (cle, lua_c3(k[cle]), mc, k[mc])
            if cle == "garde" and "refletGarde" in k:
                s += ", refletGarde = %s" % k["refletGarde"]
            morceaux.append(s)
    ligne = ("\t{ id = \"%s\", nom = \"%s\", prix = %d, niveau = %d, famille = \"RGX\", camo = true, provenance = \"noel\", "
             "corps = %s, matCorps = \"%s\", crosse = %s, matCrosse = \"%s\", detail = %s, accent = %s, "
             "finisher = \"Ragdoll\", textures = \"%s\", " % (
                 f["id"], f["nom"], f["prix"], f["niveau"], lua_c3(f["corps"]), f["matCorps"], lua_c3(f["crosse"]),
                 f["matCrosse"], lua_c3(f["detail"]), lua_c3(f["accent"]), f["textures"]))
    if f.get("neonMat"):
        ligne += "neonMat = \"%s\", " % f["neonMat"]
    if f.get("verre"):
        ligne += "verre = %s, transVerre = %s, " % (lua_c3(f["verre"]), f["transVerre"])
    ligne += "couteau = { %s } },\n" % ", ".join(morceaux)
    with open(os.path.join(D, "ligne_skins.lua"), "w", encoding="utf-8") as fh:
        fh.write("-- %s : ligne à ajouter dans la table SKINS d'ArenaServer.server.lua (camos RGX, triée par prix ;\n"
                 "-- provenance « noel » = CHRISTMAS CRATE ; prix = rareté EPIC, à confirmer par le user)\n" % f["nom"])
        fh.write(ligne)
    up = f["id"].upper()

    def ids(pref):
        return ("couleur = __ID_%s_COULEUR__, metal = __ID_%s_METAL__, rugo = __ID_%s_RUGOSITE__, "
                "normale = __ID_%s_NORMALE__" % (pref, pref, pref, pref))
    entree = "\t%s = {\n\t\tArme = { %s },\n" % (f["id"], ids(up))
    if f.get("sa_lame"):
        entree += "\t\tLame = { %s },\n" % ids(up + "_LAME")
    entree += "\t},\n"
    with open(os.path.join(D, "entree_installer.lua"), "w", encoding="utf-8") as fh:
        fh.write("-- %s : entrée à ajouter dans CARTES de blender/skins_simples/installer_skins_sa.lua\n"
                 "-- (__ID_..._COULEUR__ = ID d'image de %s_Couleur.png, etc. ; _LAME_ = cartes %s_Lame_*.png)\n"
                 % (f["nom"], f["id"], f["id"]))
        fh.write(entree)


def ecrire_fiche():
    import re
    texte = json.dumps(FICHE, indent=2, ensure_ascii=False)
    texte = re.sub(r"\[\s+([\d.,\s]+?)\s+\]", lambda mm: "[" + ", ".join(mm.group(1).replace(",", " ").split()) + "]", texte)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as fh:
        fh.write(texte + "\n")


def regler_couteau():
    """matières du couteau assorti telles que Roblox les rend (SmoothPlastic verni = sucre brillant)."""
    for nom, rugo in (("SKN_K_garde", 0.2), ("SKN_K_manche", 0.24), ("SKN_K_stries", 0.22), ("SKN_K_plaquettes", 0.24)):
        mk = bpy.data.materials.get(nom)
        if mk:
            C["bsdf"](mk).inputs["Roughness"].default_value = rugo


# ------------------------------------------------------------------ PROGRAMME
def main():
    objs = C["preparer"](ID)
    construire(objs)
    if C["EN_DIRECT"]:
        C["montrer"](objs)
        return
    rendus = os.path.join(D, "rendus")
    os.makedirs(rendus, exist_ok=True)
    ecrire_fiche()
    ecrire_lignes()
    if "sans_bake" not in ARGS or not os.path.exists(os.path.join(D, ID + "_Couleur.png")):
        faits = C["cuire"](objs, D, ID, res=1024)
        recharger({os.path.normcase(x) for x in faits})
    C["appliquer_cuit"](objs, D, ID)
    vj = os.path.join(rendus, "vue_jeu.png")
    C["rendu_vue_jeu"](objs, vj)
    recadrer(vj, os.path.join(rendus, "vue_jeu_zoom.png"))
    if "variantes" in ARGS:
        vd = os.path.join(rendus, "variantes")
        for nom, kw in [("neon_rouge", dict(accent=(232, 30, 60), verre=VERRE)),
                        ("verre_sucre_cuit_rouge", dict(accent=ACCENT, verre=(150, 20, 40))),
                        ("verre_cerise_clair", dict(accent=ACCENT, verre=(198, 52, 74))),
                        ("neon_eteint_argent", dict(accent=ARGENT, verre=VERRE, neon_mat=(ARGENT, 1.0, 0.3)))]:
            C["appliquer_zones"](objs, {}, trans_verre=TRANS_VERRE, **kw)
            C["rendu_vue_jeu"](objs, os.path.join(vd, nom + ".png"))
            recadrer(os.path.join(vd, nom + ".png"), os.path.join(vd, nom + "_zoom.png"))
        C["appliquer_zones"](objs, {}, accent=ACCENT, verre=VERRE, trans_verre=TRANS_VERRE, neon_mat=NEON_MAT)
    if "rapide" in ARGS:
        if "profil" in ARGS:
            C["rendu_vitrine"](objs, os.path.join(rendus, "essais"), plans=("profil", "hero"), echantillons=32, prefixe="essai")
        print("CANDYCANE : rapide fini")
        return
    k = C["charger_couteau"](FICHE["couteau"])
    teinte = next(o for o in k if o.type == "MESH" and C["base"](o.name) == "Teinte_Lame")
    if "sans_bake" not in ARGS or not os.path.exists(os.path.join(D, ID + "_Lame_Couleur.png")):
        teinte.data.materials.clear()
        teinte.data.materials.append(mat_lame())
        faits = C["cuire"](objs, D, ID + "_Lame", cibles=[teinte], taille=(1024, 256))
        recharger({os.path.normcase(x) for x in faits})
    teinte.data.materials.clear()
    teinte.data.materials.append(C["mat_cuit"]("CC_Lame_Cuite", D, ID + "_Lame"))
    regler_couteau()
    C["rendu_vitrine"](objs, rendus, couteau_objs=k)
    print("CANDYCANE : fini")


main()
