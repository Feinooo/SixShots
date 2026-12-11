"""
SIX SHOTS — camo de Noël « Frostbite » du Sheriff RGX (CHRISTMAS CRATE, 2026-12-11).

Une arme prise par le gel : de l'acier bleu glacier aux reflets nacrés, que le givre « mord » en remontant depuis la
bouche du canon (et un peu depuis le talon de la crosse). Le givre pousse en AIGUILLES CRISTALLINES couchées le long
du canon (Voronoi monde étiré, ~8 x 16 mm), deux tons de glace d'un cristal à l'autre, fines fissures bleues entre
eux ; quelques cristaux isolés prennent en avance sur le front, et le FRONT du gel (les cristaux qui viennent juste
de prendre) luit doucement en bleu glace (carte émissive). Pas de fougères de givre ni de flocon dessiné (ça, c'est
le Hollyquill) : ici la glace est géométrique, minérale.
  corps   = acier bleu glacier nacré (teinte qui glisse bleu / lavande légère / bleu-vert selon l'orientation),
            brossé le long du canon ; givre en aiguilles depuis la bouche, front lumineux ; gelée blanche éparse
            sur les faces tournées vers le haut
  detail  = acier argent glacé (chanfreins, chien, crêtes), même givre que le corps près de la bouche
  cuivre  = acier cobalt trempé ; les bobines du canon (dans les fentes) luisent en bleu glace (carte émissive)
  crosse  = bloc de glace de glacier bleu profond, longues fractures blanches et bulles prises dans la glace
  néons   = bleu glace ; verre = glace claire bleutée
Couteau assorti : lame en acier glacier que le givre mord depuis les deux tranchants et vers la pointe (cartes
Frostbite_Lame_*, symétrique haut/bas), garde acier givré, manche glace bleu profond, stries givre, plaquettes glace
claire, vis argent.

Contrat : docs/lobby/CONTRAT_CAMOS_NOEL.md + docs/skins_simples/CONTRAT.md ; outil commun : commun_skin.py
Headless :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_frostbite.py [-- options]
  options : rapide     = bake + vue jeu (+ zoom) seulement
            sans_bake  = relit les cartes déjà cuites (rendus seulement)
            variantes  = vues jeu de variantes néons / verre dans rendus/variantes/
            profil     = (avec rapide) ajoute des rendus vitrine rapides dans rendus/essais/
En direct (Blender du user, via MCP) : construit l'aperçu dans la scène « Skin_Frostbite ».
"""
import json
import math
import os
import sys

import bpy

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)

ID = "Frostbite"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Frostbite"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
L = C["srgb"]

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
# acier glacier (v2 : plus bleu, moins lavande) ; canal fort >= ~170 et métal 0,7 : un métal sombre sort noir en jeu
# v5 : moins violet (la vue jeu tirait sur le cobalt), reflets nacrés bleu / lavande légère / bleu-vert
ACIER = [(0.00, (58, 116, 178)), (0.34, (84, 146, 206)), (0.64, (106, 134, 206)), (1.00, (58, 158, 184))]
ACIER_HALO = (150, 186, 220)     # voile de givre sur l'acier, juste avant que les cristaux ne prennent
GIVRE = (170, 202, 232)          # cristaux de givre : deux tons bien séparés d'un cristal à l'autre (v4 : sinon
GIVRE_2 = (226, 236, 244)        # le givre se lisait comme une peinture blanche unie)
FISSURE = (92, 142, 200)         # fine fissure entre deux cristaux
GIVRE_LISERE = (236, 242, 246)   # liseré entre cristaux (fin)
FRONT = (124, 198, 240)          # cristaux du front du gel (luisent doucement, liseré plus fort : carte émissive)
RIME = (172, 196, 224)           # detail : acier argent glacé (v2 : plus de blanc pur, l'arme sortait délavée)
RIME_2 = (190, 210, 232)
COBALT = (50, 98, 186)           # cuivre : acier cobalt trempé
GLACE = (26, 72, 130)            # crosse : glace de glacier bleu profond
GLACE_2 = (44, 104, 164)
GLACE_FRACTURE = (170, 210, 236)
ACCENT = (64, 178, 235)          # néons bleu glace : canal fort <= 235, un canal <= 140
EMIS_TEINTE = (70, 186, 235)
EMIS_FORCE = 1.5
VERRE = (120, 170, 205)          # glace claire bleutée (un verre sombre ferait des trous gris)
TRANS_VERRE = 0.62
NEON_MAT = None

FICHE = {
    "id": ID, "nom": "Frostbite", "prix": 9500, "niveau": 1,
    "corps": [84, 146, 206], "matCorps": "Metal",
    "crosse": list(GLACE), "matCrosse": "Ice",
    "detail": list(RIME),
    "accent": list(ACCENT),
    "finisher": "Ragdoll",
    "textures": ID,
    "verre": list(VERRE), "transVerre": TRANS_VERRE,
    "couteau": {
        "garde": list(RIME), "matGarde": "Metal", "refletGarde": 0.12,
        "manche": [30, 76, 132], "matManche": "Ice",
        "stries": [204, 224, 240], "matStries": "Ice",
        "plaquettes": [86, 176, 226], "matPlaquettes": "Glass",
        "vis": [184, 204, 224], "matVis": "Metal",
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": ID + "_Emissif.png", "emissifForce": EMIS_FORCE, "emissifTeinte": list(EMIS_TEINTE)},
    "sa_lame": {"couleur": ID + "_Lame_Couleur.png", "metal": ID + "_Lame_Metal.png",
                "rugosite": ID + "_Lame_Rugosite.png", "normale": ID + "_Lame_Normale.png"},
}

# givre : cristaux en AIGUILLES couchées le long du canon (le givre « pousse face au vent », vers la bouche) :
# Voronoi monde étiré x2 le long de Y, échelle 120 -> ~8 mm de large, ~16 mm de long ; front du gel en dents de scie
E_PLAQUE = 120.0
ETIRE_Y = 0.5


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

    def vor_node(self, vec, scale, feature="F1", rand=1.0, dim="3D"):
        x = self._new("ShaderNodeTexVoronoi")
        x.voronoi_dimensions = dim
        x.feature = feature
        self.lien(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = scale
        x.inputs["Randomness"].default_value = rand
        return x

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
        for e, (p, coul) in zip(el, arrets):
            e.position = p
            e.color = L(coul)
        return x.outputs["Color"]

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


# ------------------------------------------------------------------ LE GIVRE EN PLAQUES (commun arme / lame)
def plaques(g, vec, echelle, champ, rand=0.85, liseré=0.10, avance=0.0):
    """Mosaïque de plaques de glace. champ = envie de geler (0..1+) ; une plaque gèle si sa valeur au hasard est
    sous le champ. Renvoie dict : gel (0/1 adouci), front (cristaux qui viennent de prendre), lisere (bord des plaques
    gelées), r2 (2e valeur au hasard), facette (hauteur plane inclinée au hasard par plaque, pour la normale)."""
    v1 = g.vor_node(vec, echelle, "F1", rand)
    v2 = g.vor_node(vec, echelle, "DISTANCE_TO_EDGE", rand)
    cr, cg, cb = g.sep(v1.outputs["Color"])
    # quelques cristaux isolés gèlent en avance sur le front (1 sur 7 environ)
    pousse = g.mul(g.math("GREATER_THAN", cg, 0.86), avance)
    marge = g.math("SUBTRACT", g.add(champ, pousse), cr)   # > 0 : la plaque est gelée
    gel = g.mr(marge, -0.004, 0.004, 0.0, 1.0)
    front = g.mul(gel, g.mr(marge, 0.0, 0.10, 1.0, 0.0, "SMOOTHSTEP"))
    lisere = g.mul(gel, g.mr(v2.outputs["Distance"], 0.0, liseré, 1.0, 0.0, "SMOOTHSTEP"))
    fissure = g.mul(gel, g.mr(v2.outputs["Distance"], 0.0, 0.06, 1.0, 0.0, "SMOOTHSTEP"))
    # facette : plan incliné au hasard dans chaque plaque (position relative au germe . direction au hasard)
    rel = g.vec("SUBTRACT", vec, g.vec("SCALE", v1.outputs["Position"], scale=1.0 / echelle))
    dirx = g.vec("SUBTRACT", v1.outputs["Color"], (0.5, 0.5, 0.5))
    facette = g.mul(g.vec("DOT_PRODUCT", rel, dirx), echelle)
    return {"gel": gel, "front": front, "lisere": lisere, "fissure": fissure, "r2": cg, "r3": cb, "marge": marge,
            "facette": facette}


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def champ_gel(g, geo, pos, bords=False):
    """envie de geler (0..1+) : depuis la bouche du canon, un peu depuis le talon de la crosse, et en GELÉE BLANCHE sur
    les faces tournées vers le haut (v5 : la vue FPS voit surtout le dessus et l'arrière ; sans ça elle ne montrait
    que de l'acier bleu). (v3 : le givre sur toutes les arêtes et dans les creux faisait des taches de « camouflage
    neige » ; les arêtes claires du detail suffisent. Option bords=True gardée pour essai.)"""
    x, y, z = g.sep(pos)
    nx, ny, nz = g.sep(geo.outputs["Normal"])
    bouche = g.mr(y, -0.03, -0.24, 0.0, 1.0, "SMOOTHSTEP")
    talon = g.mr(z, -0.085, -0.12, 0.0, 0.6)
    dessus = g.mul(g.mr(nz, 0.45, 0.9, 0.0, 1.0, "SMOOTHSTEP"), g.mr(g.noise(pos, 7.0, 2.0, 0.5), 0.35, 0.65, 0.25, 0.75))
    champ = g.add(g.math("MAXIMUM", g.math("MAXIMUM", bouche, talon), dessus),
                  g.mul(g.math("SUBTRACT", g.noise(pos, 12.0, 2.0, 0.5), 0.5), 0.4), -0.1)
    if bords:
        bord = g.arete(geo, 0.004, (0.9995, 0.975))
        creux = g.mr(g.ao(0.008, local=True), 0.55, 0.95, 1.0, 0.0)
        champ = g.add(champ, g.mul(bord, 0.42), g.mul(creux, 0.3))
    return champ


def mat_corps():
    m, n, l, b = C["nouveau_mat"]("FB_Corps")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]          # monde : continu d'une pièce à l'autre
    nx, ny, nz = g.sep(geo.outputs["Normal"])
    champ = champ_gel(g, geo, pos)
    q = g.vec("MULTIPLY", pos, (1.0, ETIRE_Y, 1.0))
    P = plaques(g, q, E_PLAQUE, champ, rand=0.9, liseré=0.18, avance=0.3)
    # acier glacier nacré : bruit large + orientation de la facette (la teinte glisse bleu / lavande / bleu-vert)
    orient = g.add(g.mul(nx, 0.35), g.mul(ny, -0.25), g.mul(nz, 0.6))
    fac = g.add(g.mul(g.noise(pos, 9.0, 2.0, 0.45), 0.55), g.mul(orient, 0.35), 0.1)
    acier = g.rampe(fac, ACIER)
    brosse = g.noise(g.vec("MULTIPLY", pos, (1.0, 0.04, 1.0)), 650.0, 3.0, 0.6)
    acier = g.mix(g.mr(brosse, 0.3, 0.7, 0.0, 0.3), acier, (118, 160, 210))
    # voile de givre sur l'acier quand le gel approche (continu)
    voile = g.mr(champ, -0.15, 0.35, 0.0, 0.45, "SMOOTHSTEP")
    acier = g.mix(voile, acier, ACIER_HALO)
    # cristaux : teinte par cristal, liseré clair ; ceux du front un peu bleutés
    givre = g.mix(g.mr(P["r2"], 0.15, 0.85, 0.0, 1.0, "SMOOTHSTEP"), GIVRE, GIVRE_2)
    givre = g.mix(g.mul(P["front"], 0.85), givre, FRONT)
    givre = g.mix(g.mul(P["lisere"], 0.8), givre, GIVRE_LISERE)
    givre = g.mix(P["fissure"], givre, FISSURE)
    col = g.mix(P["gel"], acier, givre)
    ao = g.ao(0.006)
    col = g.multc(col, g.mix(g.mr(ao, 0.25, 1.0), (150, 160, 180), (255, 255, 255)))
    g.lien(g.sat(col, 1.12), b.inputs["Base Color"])
    g.lien(g.mixf(P["gel"], 0.7, 0.0), b.inputs["Metallic"])
    rug_acier = g.add(g.mr(brosse, 0.3, 0.7, 0.28, 0.36), g.mul(voile, 0.12))
    rug_givre = g.mixf(P["lisere"], g.mr(P["r3"], 0.0, 1.0, 0.5, 0.66), 0.36)
    g.lien(g.mixf(P["gel"], rug_acier, rug_givre), b.inputs["Roughness"])
    # émissif : le liseré des cristaux du front (contour bleu glace qui avance) + un souffle dans ces cristaux
    emis = g.mul(P["front"], g.add(g.mul(P["lisere"], 0.8), 0.3))
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.math("MINIMUM", emis, 1.0), b.inputs["Emission Strength"])
    # relief : cristaux en surépaisseur, facettes inclinées au hasard, liseré en creux
    haut = g.add(g.mul(P["gel"], 0.5), g.mul(g.mul(P["facette"], P["gel"]), 0.7), g.mul(P["fissure"], -0.5))
    g.lien(g.bump(haut, 0.7, 0.0004), b.inputs["Normal"])
    return m


def mat_detail():
    """acier argent glacé (chanfreins, chien, crêtes) ; le givre le prend vers la bouche du canon."""
    m, n, l, b = C["nouveau_mat"]("FB_Detail")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    champ = champ_gel(g, geo, pos, bords=False)
    q = g.vec("MULTIPLY", pos, (1.0, ETIRE_Y, 1.0))
    P = plaques(g, q, E_PLAQUE, champ, rand=0.9, liseré=0.18, avance=0.3)
    var = g.noise(pos, 50.0, 2.0, 0.5)
    rayure = g.noise(g.vec("MULTIPLY", pos, (1.0, 0.05, 1.0)), 700.0, 3.0, 0.6)
    acier = g.mix(g.mr(var, 0.35, 0.7), RIME, RIME_2)
    givre = g.mix(g.mr(P["r2"], 0.15, 0.85, 0.0, 1.0, "SMOOTHSTEP"), GIVRE, GIVRE_2)
    givre = g.mix(g.mul(P["front"], 0.85), givre, FRONT)
    givre = g.mix(g.mul(P["lisere"], 0.8), givre, GIVRE_LISERE)
    givre = g.mix(P["fissure"], givre, FISSURE)
    col = g.mix(P["gel"], acier, givre)
    g.lien(g.sat(col, 1.08), b.inputs["Base Color"])
    g.lien(g.mixf(P["gel"], 0.9, 0.0), b.inputs["Metallic"])
    rug = g.add(g.mr(var, 0.3, 0.7, 0.30, 0.36), g.mr(rayure, 0.3, 0.7, -0.03, 0.03))
    g.lien(g.mixf(P["gel"], rug, g.mr(P["r3"], 0.0, 1.0, 0.5, 0.64)), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.math("MINIMUM", g.mul(P["front"], g.add(g.mul(P["lisere"], 0.8), 0.3)), 1.0), b.inputs["Emission Strength"])
    haut = g.add(g.mul(P["gel"], 0.5), g.mul(g.mul(P["facette"], P["gel"]), 0.7), g.mul(P["fissure"], -0.5))
    g.lien(g.bump(haut, 0.7, 0.0004), b.inputs["Normal"])
    return m


def mat_cuivre():
    """acier cobalt trempé ; les bobines du canon (Y < -0,07, dans les fentes) luisent en bleu glace."""
    m, n, l, b = C["nouveau_mat"]("FB_Cuivre")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    x, y, z = g.sep(pos)
    var = g.noise(pos, 80.0, 2.0, 0.5)
    col = g.mix(g.mr(var, 0.3, 0.7), COBALT, (70, 124, 206))
    arete = g.arete(geo, 0.0008)
    col = g.mix(g.mul(arete, 0.55), col, (150, 186, 230))
    bobine = g.mr(y, -0.06, -0.075, 0.0, 1.0)
    col = g.mix(g.mul(bobine, 0.6), col, (120, 206, 240))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.95
    g.lien(g.mr(var, 0.3, 0.7, 0.26, 0.34), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.mul(bobine, 0.85), b.inputs["Emission Strength"])
    return m


def mat_crosse():
    """bloc de glace de glacier : bleu profond verni, longs plans de fracture blancs (droits par morceaux),
    une 2e couche de fractures plus pâles « en profondeur », bulles prises dans la glace."""
    m, n, l, b = C["nouveau_mat"]("FB_Crosse")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    x, y, z = g.sep(pos)
    prof = g.add(g.mr(z, 0.0, -0.11, 0.0, 0.6), g.mul(g.math("SUBTRACT", g.noise(pos, 25.0, 3.0, 0.55), 0.5), 0.8))
    col = g.mix(g.mr(prof, 0.0, 1.0), GLACE_2, GLACE)
    # fractures : arêtes d'un Voronoi peu tordu et étiré le long de la crosse (longs plans de glace fendue)
    q = g.vec("MULTIPLY", pos, (1.0, 1.0, 0.45))
    pd = g.vec("ADD", q, g.vec("SCALE", g.vec("SUBTRACT", g.noise(q, 22.0, 2.0, 0.5, couleur=True), (0.5, 0.5, 0.5)), scale=0.006))
    vf = g.vor_node(pd, 38.0, "DISTANCE_TO_EDGE", 1.0)
    fracture = g.mr(vf.outputs["Distance"], 0.0, 0.035, 1.0, 0.0, "SMOOTHSTEP")
    halo = g.mr(vf.outputs["Distance"], 0.0, 0.14, 0.4, 0.0)
    vf2 = g.vor_node(g.vec("ADD", pd, (0.21, 0.37, 0.11)), 70.0, "DISTANCE_TO_EDGE", 1.0)
    fracture2 = g.mul(g.mr(vf2.outputs["Distance"], 0.0, 0.04, 1.0, 0.0, "SMOOTHSTEP"), 0.4)
    col = g.mix(halo, col, (58, 128, 186))
    col = g.mix(fracture2, col, (110, 170, 214))
    col = g.mix(g.mul(fracture, 0.85), col, GLACE_FRACTURE)
    # bulles : petits points clairs épars
    vb = g.vor_node(g.vec("ADD", pos, (0.13, 0.41, 0.27)), 380.0, "F1", 1.0)
    bulle = g.mul(g.mr(vb.outputs["Distance"], 0.16, 0.08, 0.0, 1.0), g.mr(g.noise(pos, 45.0, 2.0, 0.5), 0.52, 0.62))
    col = g.mix(bulle, col, (196, 224, 242))
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    g.lien(g.add(g.mr(g.noise(pos, 70.0, 2.0, 0.5), 0.3, 0.7, 0.10, 0.16), g.mul(fracture, 0.2)), b.inputs["Roughness"])
    g.lien(g.bump(g.math("SUBTRACT", 1.0, fracture), 0.25, 0.0003), b.inputs["Normal"])
    return m


def mat_lame():
    """plat de la lame (Teinte_Lame, coordonnées Object : Z = le long de la lame 0,44 -> 2,26, Y = hauteur ±0,16,
    X = épaisseur). Acier glacier, le givre mord depuis LES DEUX tranchants (|Y|) et vers la pointe : symétrique
    haut/bas, valable lame retournée."""
    m, n, l, b = C["nouveau_mat"]("FB_Lame")
    g = Graphe(m)
    tc = g._new("ShaderNodeTexCoord")
    x, y, z = g.sep(tc.outputs["Object"])
    q = g.comb(g.mul(x, 0.0), y, z)                    # même motif sur les deux faces
    bords = g.mr(g.math("ABSOLUTE", y), 0.04, 0.15, 0.0, 0.9, "SMOOTHSTEP")
    pointe = g.mr(z, 1.3, 2.25, 0.0, 0.5)
    champ = g.add(bords, pointe, g.mul(g.math("SUBTRACT", g.noise(q, 3.0, 2.0, 0.5), 0.5), 0.6))
    # aiguilles couchées le long de la lame (Z), comme sur l'arme ; quelques cristaux isolés en avant du front
    qe = g.vec("MULTIPLY", q, (1.0, 1.0, 0.5))
    P = plaques(g, qe, 18.0, champ, liseré=0.16, avance=0.3)
    stries = g.noise(g.comb(g.mul(y, 30.0), 0.0, z), 3.0, 3.0, 0.5)
    acier = g.mix(g.mr(stries, 0.3, 0.7), (128, 160, 196), (152, 178, 210))
    acier = g.mix(g.mr(g.noise(q, 2.0, 2.0, 0.5), 0.45, 0.7, 0.0, 0.5), acier, (140, 140, 196))
    voile = g.mr(champ, 0.15, 0.55, 0.0, 0.5, "SMOOTHSTEP")
    acier = g.mix(voile, acier, ACIER_HALO)
    givre = g.mix(g.mr(P["r2"], 0.15, 0.85, 0.0, 1.0, "SMOOTHSTEP"), GIVRE, GIVRE_2)
    givre = g.mix(g.mul(P["front"], 0.85), givre, FRONT)
    givre = g.mix(g.mul(P["lisere"], 0.8), givre, GIVRE_LISERE)
    givre = g.mix(P["fissure"], givre, FISSURE)
    col = g.mix(P["gel"], acier, givre)
    g.lien(g.sat(col, 1.1), b.inputs["Base Color"])
    g.lien(g.mixf(P["gel"], 0.82, 0.0), b.inputs["Metallic"])
    rug = g.mixf(P["gel"], g.add(g.mr(stries, 0.3, 0.7, 0.26, 0.34), g.mul(voile, 0.1)),
                 g.mixf(P["lisere"], g.mr(P["r3"], 0.0, 1.0, 0.48, 0.62), 0.38))
    g.lien(rug, b.inputs["Roughness"])
    haut = g.add(g.mul(P["gel"], 0.5), g.mul(g.mul(P["facette"], P["gel"]), 0.7), g.mul(P["fissure"], -0.5))
    g.lien(g.bump(haut, 0.6, 0.004), b.inputs["Normal"])
    return m


def construire(objs, accent=ACCENT, verre=VERRE, neon_mat=NEON_MAT):
    mats = {
        "corps": mat_corps(),
        "detail": mat_detail(),
        "cuivre": mat_cuivre(),
        "crosse": mat_crosse(),
        "interne": C["mat_uni"]("FB_Interne", (44, 60, 90), 0.7, 0.4),
        "interne_clair": C["mat_uni"]("FB_InterneClair", (186, 208, 228), 1.0, 0.25),
    }
    C["appliquer_zones"](objs, mats, accent=accent, verre=verre, trans_verre=TRANS_VERRE, neon_mat=neon_mat)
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
    out = bpy.data.images.new("FB_zoom", a.shape[1], a.shape[0], alpha=False)
    out.pixels.foreach_set(a.ravel())
    out.filepath_raw = dst
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


def stats_emissif():
    """part de l'atlas qui brille (contrôle : quelques % seulement)."""
    import numpy as np
    f = os.path.join(D, ID + "_Emissif.png")
    if not os.path.exists(f):
        return
    img = bpy.data.images.load(f)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, 0]
    bpy.data.images.remove(img)
    print("  émissif : %.1f %% > 0,5 ; max %.2f" % (100.0 * (a > 0.5).mean(), a.max()))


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
                 "-- provenance « noel » = CHRISTMAS CRATE ; prix = rareté LEGENDARY, à confirmer par le user)\n" % f["nom"])
        fh.write(ligne)
    up = f["id"].upper()

    def ids(pref):
        return ("couleur = __ID_%s_COULEUR__, metal = __ID_%s_METAL__, rugo = __ID_%s_RUGOSITE__, "
                "normale = __ID_%s_NORMALE__" % (pref, pref, pref, pref))
    sa = f["sa_arme"]
    entree = "\t%s = {\n\t\tArme = { %s" % (f["id"], ids(up))
    if sa.get("emissif"):
        entree += (",\n\t\t\temissif = __ID_%s_EMISSIF__, force = %s, teinte = %s" % (up, sa["emissifForce"], lua_c3(sa["emissifTeinte"])))
    entree += " },\n"
    if f.get("sa_lame"):
        entree += "\t\tLame = { %s },\n" % ids(up + "_LAME")
    entree += "\t},\n"
    with open(os.path.join(D, "entree_installer.lua"), "w", encoding="utf-8") as fh:
        fh.write("-- %s : entrée à ajouter dans CARTES de blender/skins_simples/installer_skins_sa.lua\n"
                 "-- (__ID_..._COULEUR__ = ID d'image de %s_Couleur.png, etc. ; _EMISSIF_ = %s_Emissif.png ;\n"
                 "--  _LAME_ = cartes %s_Lame_*.png)\n" % (f["nom"], f["id"], f["id"], f["id"]))
        fh.write(entree)


def ecrire_fiche():
    import re
    texte = json.dumps(FICHE, indent=2, ensure_ascii=False)
    texte = re.sub(r"\[\s+([\d.,\s]+?)\s+\]", lambda mm: "[" + ", ".join(mm.group(1).replace(",", " ").split()) + "]", texte)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as fh:
        fh.write(texte + "\n")


def regler_couteau():
    """matières du couteau telles que Roblox les rend (l'outil commun ne connaît pas Ice)."""
    for nom, metal, rugo in (("SKN_K_manche", 0.0, 0.14), ("SKN_K_stries", 0.0, 0.55), ("SKN_K_plaquettes", 0.0, 0.08)):
        mk = bpy.data.materials.get(nom)
        if mk:
            C["bsdf"](mk).inputs["Metallic"].default_value = metal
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
        faits = C["cuire"](objs, D, ID, res=1024, emissif=True)
        recharger({os.path.normcase(x) for x in faits})
    stats_emissif()
    C["appliquer_cuit"](objs, D, ID, emissif_couleur=EMIS_TEINTE, emissif_force=EMIS_FORCE)
    vj = os.path.join(rendus, "vue_jeu.png")
    C["rendu_vue_jeu"](objs, vj)
    recadrer(vj, os.path.join(rendus, "vue_jeu_zoom.png"))
    if "variantes" in ARGS:
        vd = os.path.join(rendus, "variantes")
        for nom, kw in [("verre_fume_bleu", dict(accent=ACCENT, verre=(20, 40, 62))),
                        ("neon_blanc_bleu", dict(accent=(150, 206, 235), verre=VERRE)),
                        ("neon_eteint_givre", dict(accent=RIME, verre=VERRE, neon_mat=(RIME, 0.6, 0.4)))]:
            C["appliquer_zones"](objs, {}, trans_verre=TRANS_VERRE, **kw)
            C["rendu_vue_jeu"](objs, os.path.join(vd, nom + ".png"))
            recadrer(os.path.join(vd, nom + ".png"), os.path.join(vd, nom + "_zoom.png"))
        C["appliquer_zones"](objs, {}, accent=ACCENT, verre=VERRE, trans_verre=TRANS_VERRE, neon_mat=NEON_MAT)
    if "rapide" in ARGS:
        if "profil" in ARGS:
            C["rendu_vitrine"](objs, os.path.join(rendus, "essais"), plans=("profil", "hero"), echantillons=32, prefixe="essai")
        print("FROSTBITE : rapide fini")
        return
    k = C["charger_couteau"](FICHE["couteau"])
    teinte = next(o for o in k if o.type == "MESH" and C["base"](o.name) == "Teinte_Lame")
    if "sans_bake" not in ARGS or not os.path.exists(os.path.join(D, ID + "_Lame_Couleur.png")):
        teinte.data.materials.clear()
        teinte.data.materials.append(mat_lame())
        faits = C["cuire"](objs, D, ID + "_Lame", cibles=[teinte], taille=(1024, 256))
        recharger({os.path.normcase(x) for x in faits})
    teinte.data.materials.clear()
    teinte.data.materials.append(C["mat_cuit"]("FB_Lame_Cuite", D, ID + "_Lame"))
    regler_couteau()
    C["rendu_vitrine"](objs, rendus, couteau_objs=k)
    print("FROSTBITE : fini")


main()
