"""
SIX SHOTS — skin simple « Damascus » du Sheriff (2026-12-10).

Acier damas forgé, luxueux et artisanal :
  corps   = vrai motif damas (couches argent satiné / anthracite presque noir qui ondulent, se replient,
            « échelles » et yeux de forge), gravé à l'acide, continu d'une pièce à l'autre (coordonnées Object
            de Handle_Frame), bandes larges car l'atlas ne donne que ~0,9 texel/mm ;
  detail  = acier poli miroir légèrement bleui ; cuivre = laiton vieilli (patine dans les creux, arêtes claires) ;
  crosse  = ébène (brun-noir, veinage serré, vernis satiné) ; néons ÉTEINTS (incrustation laiton).
Couteau assorti : lame en damas (cartes Damascus_Lame_*), garde laiton, manche ébène.

Lancer :
  - en direct (Blender du user, via MCP) : exec de ce fichier -> aperçu dans la scène « Skin_Damascus » ;
  - headless (bake + rendus) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_damascus.py [-- jeu] [lame]
    (« jeu » = bake + vue jeu seulement, pour itérer vite ; sans argument = tout, vitrines comprises ;
     la lame n'est recuite que si ses cartes manquent, ou avec « lame » : « -- tout lame »)
"""
import json
import os
import sys
import math
import bpy

P = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
ID = "Damascus"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Damascus"
srgb = C["srgb"]

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = ARGS[0] if ARGS else "tout"

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
DAM_SOMBRE = (42, 42, 46)        # couche carbone gravée : anthracite presque noir
DAM_HALO = (74, 75, 80)          # bord gris des lignes claires
DAM_MOYEN = (128, 130, 136)      # une ligne claire sur deux : gris acier
DAM_CLAIR = (188, 191, 196)      # l'autre : nickel, argent satiné
DAM_CLAIR_CHAUD = (194, 189, 178)  # légère dérive paille de la forge
# v2 du corps (retour en jeu : l'anthracite sortait noir pur et l'argent faisait miroir du ciel -> « zèbre ») :
# fond gris acier, lignes fines peu contrastées ; c'est surtout le relief et la rugosité qui font lire les couches
CORPS_FOND = (100, 102, 108)     # acier gravé, gris moyen (plus de noir pur en jeu)
CORPS_HALO = (122, 124, 130)
CORPS_LIGNE_MOY = (154, 156, 162)
CORPS_LIGNE = (172, 175, 180)    # nickel satiné
CORPS_LIGNE_CHAUDE = (176, 171, 160)
ACIER_BLEUI = (150, 159, 177)    # detail : acier poli miroir légèrement bleui
ACIER_BLEUI_2 = (160, 167, 183)
LAITON = (152, 114, 56)          # cuivre : laiton vieilli
LAITON_PATINE = (54, 39, 20)     # patine sombre des creux
LAITON_ARETE = (218, 184, 112)   # arêtes frottées
EBENE = (33, 24, 20)             # crosse : ébène brun-noir
EBENE_CLAIR = (62, 44, 34)       # mèches plus claires
EBENE_VEINE = (13, 10, 8)        # veines serrées
ACCENT = (200, 160, 90)          # néons éteints = incrustation laiton chaud
VERRE = (30, 27, 24)             # verre fumé légèrement chaud

FICHE = {
    "id": ID,
    "nom": "Damascus",
    "prix": 6500,
    "niveau": 18,
    "corps": [128, 130, 136], "matCorps": "Metal",
    "crosse": list(EBENE), "matCrosse": "Wood",
    "detail": list(ACIER_BLEUI),
    "accent": list(ACCENT),
    "finisher": "Ragdoll",
    "textures": ID,
    "neonMat": "Metal",
    "verre": list(VERRE), "transVerre": 0.62,
    "couteau": {
        "garde": list(LAITON), "matGarde": "Metal", "refletGarde": 0.12,
        "manche": [38, 27, 22], "matManche": "Wood",
        "stries": [24, 17, 14], "matStries": "Wood",
        "plaquettes": list(ACIER_BLEUI), "matPlaquettes": "Metal",
        "vis": list(ACCENT), "matVis": "Metal",
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": None, "emissifForce": 0, "emissifTeinte": list(ACCENT)},
    "sa_lame": {"couleur": ID + "_Lame_Couleur.png", "metal": ID + "_Lame_Metal.png",
                "rugosite": ID + "_Lame_Rugosite.png", "normale": ID + "_Lame_Normale.png"},
}


# ------------------------------------------------------------------ PETITS OUTILS DE NŒUDS
class Arbre:
    """Raccourcis pour construire un arbre de nœuds lisible (un seul Principled BSDF par matériau)."""

    def __init__(self, nodes, links):
        self.n, self.l = nodes, links
        self.x = -1600

    def nd(self, typ, **props):
        nd = self.n.new(typ)
        nd.location = (self.x, 0)
        self.x += 40
        for k, v in props.items():
            setattr(nd, k, v)
        return nd

    def lier(self, src, dst):
        if isinstance(src, (int, float)):
            dst.default_value = src
        else:
            self.l.new(src, dst)

    def math(self, op, a, b=None, c=None, clamp=False):
        m = self.nd("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.lier(v, m.inputs[i])
        return m.outputs[0]

    def add(self, *vals):
        out = vals[0]
        for v in vals[1:]:
            out = self.math("ADD", out, v)
        return out

    def plage(self, v, a0, a1, b0, b1, interp="LINEAR", clamp=True):
        m = self.nd("ShaderNodeMapRange", interpolation_type=interp, clamp=clamp)
        self.lier(v, m.inputs["Value"])
        self.lier(a0, m.inputs["From Min"])     # nombres ou sockets (seuils variables)
        self.lier(a1, m.inputs["From Max"])
        self.lier(b0, m.inputs["To Min"])
        self.lier(b1, m.inputs["To Max"])
        return m.outputs["Result"]

    def bruit(self, vec, echelle, detail=2.0, rugo=0.5, distortion=0.0):
        t = self.nd("ShaderNodeTexNoise")
        try:
            t.noise_dimensions = "3D"
        except Exception:
            pass
        self.lier(vec, t.inputs["Vector"])
        t.inputs["Scale"].default_value = echelle
        t.inputs["Detail"].default_value = detail
        t.inputs["Roughness"].default_value = rugo
        t.inputs["Distortion"].default_value = distortion
        return t.outputs["Fac"]

    def centre(self, fac, ampl):
        """bruit 0..1 -> (fac - 0,5) * ampl."""
        return self.math("MULTIPLY", self.math("SUBTRACT", fac, 0.5), ampl)

    def dot(self, vec, axe):
        v = self.nd("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        self.lier(vec, v.inputs[0])
        v.inputs[1].default_value = axe
        return v.outputs["Value"]

    def rampe(self, fac, stops, interp="LINEAR"):
        """stops = [(position, (r,g,b) sRGB 0-255), ...]"""
        r = self.nd("ShaderNodeValToRGB")
        r.color_ramp.interpolation = interp
        el = r.color_ramp.elements
        while len(el) > 2:
            el.remove(el[-1])
        for i, (pos, col) in enumerate(stops):
            e = el[i] if i < 2 else el.new(pos)
            e.position = pos
            e.color = srgb(col)
        self.lier(fac, r.inputs["Fac"])
        return r.outputs["Color"]

    def mixc(self, fac, a, b):
        m = self.nd("ShaderNodeMix", data_type="RGBA")
        fi = next(s for s in m.inputs if s.name == "Factor" and s.type == "VALUE")
        ai = next(s for s in m.inputs if s.name == "A" and s.type == "RGBA")
        bi = next(s for s in m.inputs if s.name == "B" and s.type == "RGBA")
        self.lier(fac, fi)
        for sock, v in ((ai, a), (bi, b)):
            if isinstance(v, tuple):
                sock.default_value = srgb(v)
            else:
                self.l.new(v, sock)
        return next(s for s in m.outputs if s.type == "RGBA")

    def multc(self, col, fac):
        """couleur * facteur (gris) : Mix en mode MULTIPLY."""
        m = self.nd("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        fi = next(s for s in m.inputs if s.name == "Factor" and s.type == "VALUE")
        ai = next(s for s in m.inputs if s.name == "A" and s.type == "RGBA")
        bi = next(s for s in m.inputs if s.name == "B" and s.type == "RGBA")
        fi.default_value = 1.0
        self.l.new(col, ai)
        self.l.new(fac, bi)
        return next(s for s in m.outputs if s.type == "RGBA")

    def coord(self, objet=None):
        tc = self.nd("ShaderNodeTexCoord")
        if objet is not None:
            tc.object = objet
        return tc.outputs["Object"]

    def relief(self, hauteur, force, distance):
        b = self.nd("ShaderNodeBump")
        b.inputs["Strength"].default_value = force
        b.inputs["Distance"].default_value = distance
        self.lier(hauteur, b.inputs["Height"])
        return b.outputs["Normal"]


# ------------------------------------------------------------------ CHAMP DAMAS (commun arme / lame)
def champ_damas(A, vec, periode, axe_couches, axe_long, graine=0.0, etire=0.35, k_ech=0.8, k_yeux=2.6,
                k_w1=10.0, k_w2=2.2):
    """Renvoie (phi, ve) : phi = phase des couches (une couche claire à chaque entier), ve = coordonnées
    étirées (pour d'autres bruits). Les couches sont des feuillets empilés le long de axe_couches (elles
    « courent » dans le sens du canon), déformés par : une grande ondulation de forge assez forte pour replier
    les couches par endroits (courbes de niveau fermées), une ondulation moyenne, des « échelles » arrondies le
    long de axe_long, et des yeux de forge (anneaux concentriques autour de points aléatoires). Les bruits sont
    étirés (facteur etire) le long de axe_long : les ondulations filent dans le sens du canon."""
    Pp = periode
    vg = A.nd("ShaderNodeVectorMath", operation="ADD")
    A.lier(vec, vg.inputs[0])
    vg.inputs[1].default_value = (graine, graine * 0.7, graine * 1.3)
    v = vg.outputs[0]
    s = A.dot(v, axe_couches)
    t = A.dot(v, axe_long)
    # coordonnées étirées pour les bruits (écrasées le long de l'arme)
    ve = A.nd("ShaderNodeVectorMath", operation="MULTIPLY")
    A.lier(v, ve.inputs[0])
    ve.inputs[1].default_value = tuple(etire if abs(c) > 0.5 else 1.0 for c in axe_long)
    ve = ve.outputs[0]
    phi = A.math("DIVIDE", s, Pp)
    # 1) grande ondulation de forge (~7 périodes en travers, ~20 en long), ±1-3 couches : replis
    w1 = A.centre(A.bruit(ve, 1.0 / (7.0 * Pp), detail=3.0, rugo=0.5), k_w1)
    # 2) ondulation moyenne, ±0,3 couche
    w2 = A.centre(A.bruit(ve, 1.0 / (2.6 * Pp), detail=1.0, rugo=0.5), k_w2)
    # 3) échelles : vagues en chevron tous les ~7 périodes le long de l'arme, un peu irrégulières
    t_w = A.add(t, A.centre(A.bruit(ve, 1.0 / (6.0 * Pp), detail=1.0), 2.5 * Pp))
    sinus = A.math("ABSOLUTE", A.math("SINE", A.math("MULTIPLY", t_w, math.pi / (7.0 * Pp))))
    sinus = A.math("POWER", sinus, 1.5)   # crêtes arrondies (pas de chevrons pointus « pneu »)
    force_ech = A.plage(A.bruit(ve, 1.0 / (12.0 * Pp), detail=1.0), 0.35, 0.65, 0.4, 1.6)
    ech = A.math("MULTIPLY", A.math("SUBTRACT", 1.0, sinus), A.math("MULTIPLY", force_ech, k_ech))
    # 4) yeux de forge : anneaux concentriques (ovales, étirés le long) autour de points de Voronoi
    vo = A.nd("ShaderNodeTexVoronoi", feature="F1")
    try:
        vo.voronoi_dimensions = "3D"
    except Exception:
        pass
    A.lier(ve, vo.inputs["Vector"])
    vo.inputs["Scale"].default_value = 1.0 / (5.0 * Pp)
    vo.inputs["Randomness"].default_value = 0.9
    oeil = A.plage(vo.outputs["Distance"], 0.0, 0.48, 1.0, 0.0, interp="SMOOTHSTEP")
    garde = A.plage(vo.outputs["Color"], 0.38, 0.50, 0.0, 1.0)
    yeux = A.math("MULTIPLY", A.math("MULTIPLY", oeil, garde), k_yeux)
    return A.add(phi, w1, w2, ech, yeux), ve


def gravure_damas(A, phi, ve, Pp, sombre, halo, ligne_moy, ligne_vive, ligne_chaude, metal_s=0.68, rugo_s=0.50,
                  seuils=(0.58, 0.80), lisse=(0.10, 0.18), k_metal=(0.12, 0.22), k_ombre=0.06):
    """Phase -> aspect de l'acier gravé à l'acide. Signatures du damas lisibles malgré la faible résolution :
    lignes claires plus fines que le fond (30-45 %, largeur variable), halo gris autour, et une ligne sur deux
    vive (nickel) / l'autre gris moyen : effet feuilleté sans traits plus fins. Renvoie (couleur, metal, rugo, haut)."""
    onde = A.math("COSINE", A.math("MULTIPLY", phi, 2.0 * math.pi))
    band = A.plage(onde, -1.0, 1.0, 0.0, 1.0)                        # 1 au cœur d'une ligne claire
    # largeur variable des lignes claires : seuil 0,58 (45 %) .. 0,80 (30 %)
    seuil = A.plage(A.bruit(ve, 1.0 / (4.0 * Pp), detail=1.0, rugo=0.5), 0.35, 0.65, seuils[0], seuils[1])
    ligne = A.plage(band, seuil, A.math("ADD", seuil, 0.10), 0.0, 1.0, interp="SMOOTHSTEP")
    ombre = A.plage(band, A.math("SUBTRACT", seuil, 0.20), seuil, 0.0, 1.0)
    # une ligne sur deux : vive / moyenne (cos(pi*phi) = ±1 au cœur des lignes), un peu brouillé
    alt = A.plage(A.add(A.math("COSINE", A.math("MULTIPLY", phi, math.pi)),
                        A.centre(A.bruit(ve, 1.0 / (9.0 * Pp), detail=1.0), 1.6)), -0.45, 0.45, 0.0, 1.0)
    chaud = A.plage(A.bruit(ve, 1.0 / (14.0 * Pp), detail=1.0), 0.45, 0.65, 0.0, 1.0)
    vive = A.mixc(chaud, ligne_vive, ligne_chaude)
    c_ligne = A.mixc(alt, ligne_moy, vive)
    c = A.mixc(ombre, sombre, halo)
    c = A.mixc(ligne, c, c_ligne)
    metal = A.add(A.math("MULTIPLY", ombre, 0.06), A.math("MULTIPLY", ligne, A.plage(alt, 0, 1, k_metal[0], k_metal[1])), metal_s)
    rugo = A.math("SUBTRACT", rugo_s, A.add(A.math("MULTIPLY", ombre, k_ombre),
                                            A.math("MULTIPLY", ligne, A.plage(alt, 0, 1, lisse[0], lisse[1]))))
    haut = A.add(A.math("MULTIPLY", ombre, 0.4), A.math("MULTIPLY", ligne, 0.6))
    return c, metal, rugo, haut


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def mat_corps(repere):
    m, n, l, b = C["nouveau_mat"]("DAM_Corps")
    A = Arbre(n, l)
    vec = A.coord(repere)
    # période des couches : ~13 mm sur les flancs (axe incliné 0,62 X + 0,78 Z) : ~10 texels par paire,
    # lignes claires >= 3 texels (lisibles en vue FPS)
    # (replis, ondulation moyenne et yeux un peu calmés : à 0,65 px/mm en vue FPS, trop de replis = taches)
    Pp = 0.010
    phi, ve = champ_damas(A, vec, Pp, (0.62, 0.0, 0.78), (0.0, 1.0, 0.0), k_w1=7.5, k_w2=1.3, k_yeux=2.2)
    # v2 : lignes claires ~25-30 % de la surface ; rugosité fond ~0,48 / halo ~0,44 / lignes ~0,32-0,36 :
    # aucun des deux tons ne fait miroir du ciel ; métal 0,60 (fond) .. 0,82 (lignes)
    coul, metal, rugo, haut = gravure_damas(A, phi, ve, Pp, CORPS_FOND, CORPS_HALO, CORPS_LIGNE_MOY, CORPS_LIGNE,
                                            CORPS_LIGNE_CHAUDE, metal_s=0.60, rugo_s=0.48, seuils=(0.74, 0.80),
                                            lisse=(0.08, 0.12), k_metal=(0.10, 0.16), k_ombre=0.04)
    # calamine dans les creux (AO léger)
    ao = A.nd("ShaderNodeAmbientOcclusion", samples=24, only_local=False)
    ao.inputs["Distance"].default_value = 0.005
    coul = A.multc(coul, A.plage(ao.outputs["AO"], 0.2, 1.0, 0.72, 1.0))
    A.lier(coul, b.inputs["Base Color"])
    A.lier(metal, b.inputs["Metallic"])
    A.lier(A.add(rugo, A.centre(A.bruit(vec, 160.0, detail=3.0), 0.06)), b.inputs["Roughness"])
    # couches sombres creusées par l'acide : relief plus marqué en v2, c'est lui qui fait lire le damas
    A.lier(A.relief(haut, 0.6, 0.0006), b.inputs["Normal"])
    return m


def mat_detail(repere):
    m, n, l, b = C["nouveau_mat"]("DAM_Detail")
    A = Arbre(n, l)
    vec = A.coord(repere)
    var = A.bruit(vec, 70.0, detail=2.0)
    A.lier(A.mixc(A.plage(var, 0.35, 0.7, 0.0, 1.0), ACIER_BLEUI, ACIER_BLEUI_2), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    A.lier(A.plage(var, 0.3, 0.7, 0.13, 0.21), b.inputs["Roughness"])
    return m


def mat_cuivre(repere):
    m, n, l, b = C["nouveau_mat"]("DAM_Cuivre")
    A = Arbre(n, l)
    vec = A.coord(repere)
    ao = A.nd("ShaderNodeAmbientOcclusion", samples=32, only_local=False)
    ao.inputs["Distance"].default_value = 0.006
    creux = A.plage(ao.outputs["AO"], 0.35, 0.95, 1.0, 0.0, interp="SMOOTHSTEP")      # 1 = creux patiné
    bev = A.nd("ShaderNodeBevel", samples=8)
    bev.inputs["Radius"].default_value = 0.0007
    geo = A.nd("ShaderNodeNewGeometry")
    dp = A.nd("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    A.lier(bev.outputs["Normal"], dp.inputs[0])
    A.lier(geo.outputs["Normal"], dp.inputs[1])
    # 1 = arête frottée (seuil haut : les petites pièces très facettées ne doivent pas virer au clair partout)
    arete = A.plage(A.math("SUBTRACT", 1.0, dp.outputs["Value"]), 0.06, 0.25, 0.0, 0.75)
    taches = A.bruit(vec, 90.0, detail=3.0, rugo=0.6)          # taches de ~1 cm (lisibles sur l'atlas)
    patine = A.math("MAXIMUM", creux, A.plage(taches, 0.50, 0.70, 0.0, 0.6))
    c = A.mixc(patine, LAITON, LAITON_PATINE)
    c = A.mixc(arete, c, LAITON_ARETE)
    A.lier(c, b.inputs["Base Color"])
    A.lier(A.plage(patine, 0.0, 1.0, 1.0, 0.78), b.inputs["Metallic"])
    rg = A.plage(patine, 0.0, 1.0, 0.40, 0.66)
    rg = A.math("SUBTRACT", rg, A.math("MULTIPLY", arete, 0.14))
    A.lier(rg, b.inputs["Roughness"])
    return m


def mat_crosse(repere):
    m, n, l, b = C["nouveau_mat"]("DAM_Crosse")
    A = Arbre(n, l)
    vec = A.coord(repere)
    # axe de la crosse (ACP des faces de prise) : (y, z) = (-0.174, 0.985) ; travers = (0.985, 0.174)
    u = A.add(A.math("MULTIPLY", A.dot(vec, (0.0, 0.985, 0.174)), 0.8), A.math("MULTIPLY", A.dot(vec, (1.0, 0.0, 0.0)), 0.6))
    a = A.dot(vec, (0.0, -0.174, 0.985))
    cmb = A.nd("ShaderNodeCombineXYZ")
    A.lier(u, cmb.inputs[0])
    A.lier(A.math("MULTIPLY", a, 0.12), cmb.inputs[1])
    q = cmb.outputs[0]
    meches = A.bruit(q, 70.0, detail=4.0, rugo=0.55)          # mèches plus claires, étirées le long du bois
    fil = A.bruit(q, 260.0, detail=2.0, rugo=0.5)
    g = A.add(A.math("DIVIDE", u, 0.0046), A.centre(meches, 5.0), A.centre(fil, 1.2))
    veine = A.plage(A.math("COSINE", A.math("MULTIPLY", g, 2.0 * math.pi)), 0.45, 0.95, 0.0, 1.0, interp="SMOOTHSTEP")
    c = A.mixc(A.plage(meches, 0.5, 0.72, 0.0, 1.0), EBENE, EBENE_CLAIR)
    c = A.mixc(A.math("MULTIPLY", veine, 0.85), c, EBENE_VEINE)
    A.lier(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    A.lier(A.add(A.plage(veine, 0.0, 1.0, 0.30, 0.44), A.centre(fil, 0.06)), b.inputs["Roughness"])
    A.lier(A.relief(A.math("SUBTRACT", 1.0, veine), 0.25, 0.0003), b.inputs["Normal"])
    return m


def mat_lame():
    """Lame du couteau : damas dans les coordonnées Object de Teinte_Lame (Y local = hauteur, Z local = longueur).
    Motif symétrique haut/bas (aucun liseré d'un seul côté) : le jeu retourne la lame en V."""
    m, n, l, b = C["nouveau_mat"]("DAM_Lame")
    A = Arbre(n, l)
    vec = A.coord(None)
    # la lame a ~770 px par unité de hauteur : couches un peu plus serrées (~9 sur la hauteur, ~28 px chacune)
    Pp = 0.036
    phi, ve = champ_damas(A, vec, Pp, (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), graine=3.7, k_ech=1.0, k_yeux=2.4)
    coul, metal, rugo, haut = gravure_damas(A, phi, ve, Pp, (44, 44, 48), DAM_HALO, DAM_MOYEN, (196, 199, 204),
                                            DAM_CLAIR_CHAUD, metal_s=0.70, rugo_s=0.46)
    A.lier(coul, b.inputs["Base Color"])
    A.lier(metal, b.inputs["Metallic"])
    A.lier(rugo, b.inputs["Roughness"])
    A.lier(A.relief(haut, 0.3, 0.0002), b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ CONSTRUCTION
objs = C["preparer"](ID)
rep = objs["Handle_Frame"]   # même repère pour toutes les pièces : motif continu d'une pièce à l'autre
mats = {
    "corps": mat_corps(rep),
    "detail": mat_detail(rep),
    "cuivre": mat_cuivre(rep),
    "crosse": mat_crosse(rep),
    "interne": C["mat_uni"]("DAM_Interne", (58, 60, 66), 0.9, 0.42),
    "interne_clair": C["mat_uni"]("DAM_InterneClair", (190, 196, 206), 1.0, 0.16),
}
C["appliquer_zones"](objs, mats, accent=ACCENT, verre=VERRE, trans_verre=FICHE["transVerre"],
                     neon_mat=(ACCENT, 1.0, 0.35))
m_lame = mat_lame()

with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
    json.dump(FICHE, f, ensure_ascii=False, indent=2)


def teinte_de(k):
    return next(o for o in k if o.type == "MESH" and C["base"](o.name) == "Teinte_Lame")


if C["EN_DIRECT"]:
    # aperçu : le couteau assorti posé sous l'arme, lame procédurale
    k = C["charger_couteau"](FICHE["couteau"])
    t = teinte_de(k)
    t.data.materials.clear()
    t.data.materials.append(m_lame)
    C["montrer"](objs)
else:
    # 1) cartes de l'arme
    C["cuire"](objs, D, ID, res=1024)
    # 2) cartes de la lame (sur l'UV de Teinte_Lame), avec un couteau chargé pour l'occasion
    k = C["charger_couteau"](FICHE["couteau"])
    t = teinte_de(k)
    if "lame" in ARGS or not os.path.exists(os.path.join(D, ID + "_Lame_Couleur.png")):
        t.data.materials.clear()
        t.data.materials.append(m_lame)
        C["cuire"](objs, D, ID + "_Lame", cibles=[t], taille=(1024, 256))
    t.data.materials.clear()
    t.data.materials.append(C["mat_cuit"]("SKN_K_lame_cuit", D, ID + "_Lame"))
    # 3) contrôle « comme dans Roblox » : l'arme relit ses cartes cuites
    C["appliquer_cuit"](objs, D, ID)
    caches = [o for o in k if not o.hide_render]
    for o in caches:
        o.hide_render = True
    C["rendu_vue_jeu"](objs, os.path.join(D, "rendus", "vue_jeu.png"))
    for o in caches:
        o.hide_render = False
    if MODE == "tout":
        C["rendu_vitrine"](objs, os.path.join(D, "rendus"), couteau_objs=k)
    print("DAMASCUS FINI (%s)" % MODE)
