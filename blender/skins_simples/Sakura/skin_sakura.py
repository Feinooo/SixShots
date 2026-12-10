"""
SIX SHOTS — skin simple « Sakura » du Sheriff (2026-12-10) : nacre et cerisier en fleur.

  corps   = nacre blanc perle (ivoire très clair rosé) aux reflets irisés imités (rose / vert d'eau / lavande très
            pâles : bruit large + bandes de nacre + teinte qui change avec l'orientation des facettes), satinée ;
            branches de cerisier gravées brun-prune + fleurs à 5 pétales échancrés rose poudré, cœur or rose
            (motif numpy de motif_sakura.py, projeté sur 3 axes : flancs D/G, dessus, arrière ; barillet en 6 secteurs
            identiques pour que le motif soit le même après chaque rotation de 60°) ; AO léger dans les creux
  detail  = or rose poli          cuivre = or rose plus chaud, brossé          crosse = bois de cerisier sombre verni
  néons   = rose sakura doux      verre  = fumé rosé          couteau = garde or rose, manche cerisier, plaquettes nacre

En direct (Blender du user, via MCP) : construit l'aperçu dans la scène « Skin_Sakura ».
Headless : "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_sakura.py
           [-- rapide]      (rapide = bake + vue jeu seulement, sans les vitrines)
           [-- variantes]   (en plus : vues jeu de variantes néons / verre dans rendus/variantes/)
"""
import bpy
import json
import math
import os
import subprocess
import sys

ID = "Sakura"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Sakura"
MOTIF = os.path.join(D, "motif")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
C = {"__name__": "commun_skin"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)
srgb = C["srgb"]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
# nacre : max ~240 (pas de blanc cramé sur une map claire), teintes irisées un peu poussées (Roblox les ternit)
NACRE = {"ivoire": (237, 222, 212), "perle": (241, 232, 223), "rose": (244, 206, 214),
         "menthe": (210, 233, 219), "lavande": (225, 211, 240)}
BRANCHE = (56, 26, 38)                 # brun-prune de la gravure
PETALE = [(0.00, (172, 36, 92)), (0.30, (212, 84, 134)), (0.65, (230, 128, 164)), (1.00, (240, 166, 192))]
COEUR = (226, 158, 124)                # étamines or rose (métal)
OR_ROSE = (232, 164, 136)              # detail : or rose poli
OR_CHAUD = (214, 128, 92)              # cuivre : or rose plus chaud, brossé
BOIS = ((58, 20, 18), (104, 42, 32), (140, 64, 44))   # cerisier sombre : veine foncée / fond / veine claire
ROSE_NEON = (235, 110, 160)            # variante néons allumés rose sakura (canal fort <= 235, un canal <= 140)
# choix final : néons ÉTEINTS, incrustés en or rose (comparé sur la vue jeu : les néons roses allumés
# volaient la vedette aux fleurs et rendaient l'arme « bonbon » ; en or rose elle fait bijou)
ACCENT = OR_ROSE                       # = couleur des incrustations + compteur + poussière du finisher
NEON_MAT = (OR_ROSE, 1.0, 0.22)        # (couleur, metal, rugo) -> "neonMat": "Metal" dans la fiche
VERRE = (176, 128, 146)                # verre quartz rose (le fumé sombre faisait des trous gris dans le blanc)
TRANS_VERRE = 0.62

FICHE = {
    "id": ID, "nom": "Sakura", "prix": 3200, "niveau": 12,
    "corps": list(NACRE["ivoire"]), "matCorps": "SmoothPlastic",
    "crosse": list(BOIS[1]), "matCrosse": "Wood",
    "detail": list(OR_ROSE),
    "accent": list(ACCENT),
    "finisher": "Ragdoll",
    "textures": ID,
    "verre": list(VERRE), "transVerre": TRANS_VERRE,
    "couteau": {
        "garde": list(OR_ROSE), "matGarde": "Metal", "refletGarde": 0.15,
        "manche": [88, 36, 28], "matManche": "Wood",
        "stries": [64, 25, 21], "matStries": "Wood",
        "plaquettes": [238, 226, 220], "matPlaquettes": "Marble",
        "vis": list(OR_CHAUD), "matVis": "Metal",
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": None, "emissifForce": 0, "emissifTeinte": list(ACCENT)},
    "sa_lame": None,
}

# cadres de projection : DOIVENT être ceux de motif_sakura.py
YMIN, YMAX, ZMIN, ZMAX, XMIN, XMAX = -0.26, 0.10, -0.13, 0.11, -0.03, 0.03
BAR_CENTRE, BAR_Y = (0.0, -0.0185, 0.0465), (-0.043, 0.007)


# ------------------------------------------------------------------ PETIT OUTIL DE NŒUDS
class Arbre:
    def __init__(self, m):
        self.n, self.l = m.node_tree.nodes, m.node_tree.links
        self.x = -1600

    def node(self, typ, **kw):
        x = self.n.new(typ)
        for k, v in kw.items():
            setattr(x, k, v)
        x.location = (self.x, 0)
        self.x += 40
        return x

    def lier(self, a, dst):
        if a is None:
            return
        if isinstance(a, (int, float)):
            dst.default_value = a
        elif isinstance(a, tuple):
            dst.default_value = a if len(a) == 4 else srgb(a)
        else:
            self.l.new(a, dst)

    def math(self, op, a, b=0.0, c=None, clamp=False):
        x = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.lier(a, x.inputs[0])
        self.lier(b, x.inputs[1])
        if c is not None:
            self.lier(c, x.inputs[2])
        return x.outputs[0]

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def add(self, a, b):
        return self.math("ADD", a, b)

    def mad(self, a, b, c):
        return self.math("MULTIPLY_ADD", a, b, c)

    def _io(self, x, ident, sortie=False):
        coll = x.outputs if sortie else x.inputs
        return next(s for s in coll if s.identifier == ident)

    def mixc(self, fac, a, b):
        x = self.node("ShaderNodeMix", data_type="RGBA")
        x.clamp_factor = True
        self.lier(fac, self._io(x, "Factor_Float"))
        self.lier(a, self._io(x, "A_Color"))
        self.lier(b, self._io(x, "B_Color"))
        return self._io(x, "Result_Color", True)

    def multc(self, a, b):
        x = self.node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        self.lier(1.0, self._io(x, "Factor_Float"))
        self.lier(a, self._io(x, "A_Color"))
        self.lier(b, self._io(x, "B_Color"))
        return self._io(x, "Result_Color", True)

    def mixf(self, fac, a, b):
        x = self.node("ShaderNodeMix", data_type="FLOAT")
        x.clamp_factor = True
        self.lier(fac, self._io(x, "Factor_Float"))
        self.lier(a, self._io(x, "A_Float"))
        self.lier(b, self._io(x, "B_Float"))
        return self._io(x, "Result_Float", True)

    def vscale(self, v, s):
        x = self.node("ShaderNodeVectorMath", operation="SCALE")
        self.lier(v, x.inputs[0])
        self.lier(s, x.inputs["Scale"])
        return x.outputs[0]

    def vadd(self, a, b):
        x = self.node("ShaderNodeVectorMath", operation="ADD")
        self.lier(a, x.inputs[0])
        self.lier(b, x.inputs[1])
        return x.outputs[0]

    def rampe(self, fac, arrets, interp="LINEAR"):
        x = self.node("ShaderNodeValToRGB")
        cr = x.color_ramp
        cr.interpolation = interp
        while len(cr.elements) > len(arrets):
            cr.elements.remove(cr.elements[-1])
        while len(cr.elements) < len(arrets):
            cr.elements.new(0.5)
        for e, (pos, col) in zip(cr.elements, arrets):
            e.position = pos
            e.color = srgb(col)
        self.lier(fac, x.inputs[0])
        return x.outputs[0]

    def plage(self, v, a0, a1, b0=0.0, b1=1.0, clamp=True):
        x = self.node("ShaderNodeMapRange", clamp=clamp)
        self.lier(v, x.inputs["Value"])
        x.inputs["From Min"].default_value, x.inputs["From Max"].default_value = a0, a1
        x.inputs["To Min"].default_value, x.inputs["To Max"].default_value = b0, b1
        return x.outputs[0]

    def bruit(self, vec, echelle, detail=2.0, rugo=0.5, distorsion=0.0):
        x = self.node("ShaderNodeTexNoise")
        self.lier(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = echelle
        x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rugo
        x.inputs["Distortion"].default_value = distorsion
        return x.outputs["Fac"]

    def onde(self, vec, echelle, distorsion, direction="X", detail=2.0):
        x = self.node("ShaderNodeTexWave", wave_type="BANDS", bands_direction=direction)
        self.lier(vec, x.inputs["Vector"])
        x.inputs["Scale"].default_value = echelle
        x.inputs["Distortion"].default_value = distorsion
        x.inputs["Detail"].default_value = detail
        return x.outputs["Fac"]

    def image(self, fichier, vec, extension="CLIP"):
        x = self.node("ShaderNodeTexImage", interpolation="Linear", extension=extension)
        img = bpy.data.images.load(fichier, check_existing=True)
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
        x.image = img
        self.lier(vec, x.inputs["Vector"])
        return x.outputs["Color"], x.outputs["Alpha"]

    def sep(self, v):
        x = self.node("ShaderNodeSeparateXYZ")
        self.lier(v, x.inputs[0])
        return x.outputs[0], x.outputs[1], x.outputs[2]

    def comb(self, a, b, c=0.0):
        x = self.node("ShaderNodeCombineXYZ")
        self.lier(a, x.inputs[0])
        self.lier(b, x.inputs[1])
        self.lier(c, x.inputs[2])
        return x.outputs[0]


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def motif_projete(A, pos, nrm):
    """Échantillonne les 4 images du motif par projection (flanc D/G selon le signe de N.x, dessus, arrière),
    pondérées par l'orientation de la facette. Renvoie (couleur RGB = branche/pétale/ton, alpha = cœur)."""
    x, y, z = A.sep(pos)
    nx, ny, nz = A.sep(nrm)
    sy = 1.0 / (YMAX - YMIN)
    sz = 1.0 / (ZMAX - ZMIN)
    sx = 1.0 / (XMAX - XMIN)
    u_d = A.mad(y, -sy, YMAX * sy)
    u_g = A.mad(y, sy, -YMIN * sy)
    v_z = A.mad(z, sz, -ZMIN * sz)
    v_x = A.mad(x, -sx, XMAX * sx)            # (XMAX - x) / (XMAX - XMIN)
    imgs = {
        "D": A.image(os.path.join(MOTIF, ID + "_Motif_D.png"), A.comb(u_d, v_z)),
        "G": A.image(os.path.join(MOTIF, ID + "_Motif_G.png"), A.comb(u_g, v_z)),
        "H": A.image(os.path.join(MOTIF, ID + "_Motif_H.png"), A.comb(u_g, v_x)),
        "A": A.image(os.path.join(MOTIF, ID + "_Motif_A.png"), A.comb(v_x, v_z)),
    }
    # poids : |n|^6 normalisés (une facette = une projection, transitions courtes)
    ax = A.math("POWER", A.math("ABSOLUTE", nx), 6.0)
    ay = A.math("POWER", A.math("ABSOLUTE", ny), 6.0)
    az = A.math("POWER", A.math("ABSOLUTE", nz), 6.0)
    somme = A.add(A.add(ax, ay), A.add(az, 1e-6))
    wx, wy, wz = A.math("DIVIDE", ax, somme), A.math("DIVIDE", ay, somme), A.math("DIVIDE", az, somme)
    cote_d = A.math("LESS_THAN", nx, 0.0)
    k = {"D": A.mul(wx, cote_d), "G": A.mul(wx, A.math("SUBTRACT", 1.0, cote_d)),
         "H": A.mul(wz, A.math("GREATER_THAN", nz, 0.0)), "A": A.mul(wy, A.math("GREATER_THAN", ny, 0.0))}
    col, alp = None, None
    for v in ("D", "G", "H", "A"):
        c = A.vscale(imgs[v][0], k[v])
        a = A.mul(imgs[v][1], k[v])
        col = c if col is None else A.vadd(col, c)
        alp = a if alp is None else A.add(alp, a)
    return col, alp


def motif_barillet(A, pos, nrm):
    """1/6 de tour déroulé, répété : u = angle autour de l'axe du barillet / 60°, v = le long de l'axe."""
    x, y, z = A.sep(pos)
    nx, ny, nz = A.sep(nrm)
    phi = A.math("ARCTAN2", A.math("SUBTRACT", z, BAR_CENTRE[2]), A.math("SUBTRACT", x, BAR_CENTRE[0]))
    u = A.math("DIVIDE", phi, math.pi / 3.0)
    v = A.mad(y, 1.0 / (BAR_Y[1] - BAR_Y[0]), -BAR_Y[0] / (BAR_Y[1] - BAR_Y[0]))
    c, a = A.image(os.path.join(MOTIF, ID + "_Motif_B.png"), A.comb(u, v), extension="REPEAT")
    w = A.plage(A.math("ABSOLUTE", ny), 0.35, 0.6, 1.0, 0.0)        # seulement la surface cylindrique
    return A.vscale(c, w), A.mul(a, w)


def mat_corps(nom, barillet=False):
    m, n, l, b = C["nouveau_mat"](nom)
    A = Arbre(m)
    geo = A.node("ShaderNodeNewGeometry")
    pos, nrm = geo.outputs["Position"], geo.outputs["True Normal"]
    # --- nacre : teinte irisée = bruit large + orientation de la facette + fines bandes de nacre
    bruit = A.bruit(pos, 11.0, detail=2.0, rugo=0.45)
    nx, ny, nz = A.sep(nrm)
    orient = A.mad(A.add(A.add(A.mul(nx, 0.45), A.mul(ny, -0.30)), A.mul(nz, 0.75)), 0.5, 0.5)
    bandes = A.onde(pos, 30.0, 10.0, direction="DIAGONAL", detail=3.0)
    fac = A.add(A.add(A.mul(bruit, 0.6), A.mul(orient, 0.4)), A.mad(bandes, 0.24, -0.12))
    nacre = A.rampe(fac, [(0.30, NACRE["menthe"]), (0.42, NACRE["ivoire"]), (0.52, NACRE["perle"]),
                          (0.61, NACRE["rose"]), (0.76, NACRE["lavande"])])
    # AO léger : modelé dans les creux (sinon blanc plat sur une map claire)
    ao = A.node("ShaderNodeAmbientOcclusion", samples=16, only_local=True)
    ao.inputs["Distance"].default_value = 0.006
    ao_f = ao.outputs["AO"]
    nacre = A.multc(nacre, A.mixc(A.plage(ao_f, 0.25, 1.0), (196, 178, 182), (255, 255, 255)))
    # --- motif
    mc, heart = (motif_barillet if barillet else motif_projete)(A, pos, nrm)
    br, pe, ton = A.sep(mc)
    coul_pet = A.rampe(ton, PETALE)
    c = A.mixc(br, nacre, BRANCHE)
    c = A.mixc(pe, c, coul_pet)
    c = A.mixc(heart, c, COEUR)
    A.lier(c, b.inputs["Base Color"])
    # --- métal : seulement les étamines
    A.lier(A.math("MINIMUM", heart, 1.0), b.inputs["Metallic"])
    # --- rugosité : nacre satinée 0,24-0,34 (bruit + bandes), creux plus mats, gravure mate, pétales satinés
    rb = A.add(A.mad(A.bruit(pos, 60.0, 3.0, 0.6), 0.14, 0.22), A.mad(bandes, 0.05, 0.0))
    rb = A.add(rb, A.mul(A.math("SUBTRACT", 1.0, ao_f), 0.12))
    r = A.mixf(br, rb, 0.58)
    r = A.mixf(pe, r, 0.40)
    r = A.mixf(heart, r, 0.24)
    A.lier(r, b.inputs["Roughness"])
    # --- relief : gravure en creux, fleurs légèrement creusées, ondulation de nacre à peine visible
    h = A.add(A.add(A.mul(br, -1.0), A.mul(pe, -0.45)), A.mul(bandes, 0.04))
    bump = A.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.00035
    A.lier(h, bump.inputs["Height"])
    A.lier(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_or_rose(nom, couleur, rugo, brosse=False):
    m, n, l, b = C["nouveau_mat"](nom)
    A = Arbre(m)
    geo = A.node("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    if brosse:      # brossé le long du canon (Y) : stries fines
        mp = A.node("ShaderNodeMapping")
        A.lier(pos, mp.inputs["Vector"])
        mp.inputs["Scale"].default_value = (1.0, 0.03, 1.0)
        s = A.bruit(mp.outputs[0], 900.0, detail=4.0, rugo=0.6)
        var = A.bruit(pos, 40.0, 2.0)
    else:           # poli : très légères variations (micro-rayures)
        s = A.bruit(pos, 420.0, detail=3.0, rugo=0.55)
        var = A.bruit(pos, 25.0, 2.0)
    teinte = A.mixc(A.plage(var, 0.35, 0.65), tuple(int(v * 0.93) for v in couleur), couleur)
    teinte = A.mixc(A.plage(s, 0.3, 0.7, 0.0, 0.25 if brosse else 0.12), teinte, tuple(min(255, int(v * 1.06)) for v in couleur))
    A.lier(teinte, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    A.lier(A.mad(s, 0.16 if brosse else 0.08, rugo - (0.08 if brosse else 0.04)), b.inputs["Roughness"])
    return m


def mat_bois(nom):
    """cerisier sombre verni : veinage le long de la crosse (axe ~Z incliné), pores légers, vernis satiné"""
    m, n, l, b = C["nouveau_mat"](nom)
    A = Arbre(m)
    geo = A.node("ShaderNodeNewGeometry")
    mp = A.node("ShaderNodeMapping")
    A.lier(geo.outputs["Position"], mp.inputs["Vector"])
    mp.inputs["Rotation"].default_value = (math.radians(-14), 0.0, 0.0)   # suit l'inclinaison de la crosse
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.12)                  # veines étirées le long de la crosse
    v = mp.outputs[0]
    veine = A.onde(v, 8.0, 15.0, direction="Y", detail=5.0)          # figure ondulée, irrégulière
    grain = A.bruit(v, 70.0, detail=6.0, rugo=0.62, distorsion=0.4)   # fibres fines le long de la crosse
    tache = A.bruit(geo.outputs["Position"], 30.0, 2.0)
    f = A.add(A.mul(veine, 0.5), A.mul(grain, 0.5))
    c = A.rampe(f, [(0.22, BOIS[0]), (0.44, BOIS[1]), (0.60, BOIS[1]), (0.82, BOIS[2])])
    c = A.multc(c, A.mixc(A.plage(tache, 0.3, 0.7), (226, 214, 214), (255, 255, 255)))
    A.lier(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    A.lier(A.mad(grain, 0.12, 0.27), b.inputs["Roughness"])
    bump = A.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.00012
    A.lier(A.add(A.mul(veine, 0.6), A.mul(grain, 0.4)), bump.inputs["Height"])
    A.lier(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def construire(objs):
    mats = {
        "corps": mat_corps("SAK_Corps"),
        "detail": mat_or_rose("SAK_Detail", OR_ROSE, 0.20),
        "cuivre": mat_or_rose("SAK_Cuivre", OR_CHAUD, 0.32, brosse=True),
        "crosse": mat_bois("SAK_Crosse"),
        "interne": C["mat_uni"]("SAK_Interne", (74, 46, 58), 0.7, 0.38),
        "interne_clair": C["mat_uni"]("SAK_InterneClair", (230, 172, 148), 1.0, 0.25),
    }
    C["appliquer_zones"](objs, mats, accent=ACCENT, neon_mat=NEON_MAT, verre=VERRE, trans_verre=TRANS_VERRE)
    # barillet (tourne de 60° à chaque tir) : motif à 6 secteurs identiques
    m_bar = mat_corps("SAK_Corps_Barillet", barillet=True)
    for nom in ("Barillet_Cylinder", "Barillet_Cartouches"):
        o = objs.get(nom)
        if o:
            for slot in o.material_slots:
                if slot.material == mats["corps"]:
                    slot.material = m_bar
    return mats


def motif_present():
    return all(os.path.exists(os.path.join(MOTIF, "%s_Motif_%s.png" % (ID, v))) for v in "DGHAB")


def recadrer_vue_jeu(src, dst, boite=(560, 300, 980, 640), facteur=2):
    """agrandit la zone de l'arme dans la vue jeu (pixels du jeu, agrandis au plus proche) pour l'auto-critique"""
    import numpy as np
    img = bpy.data.images.load(src)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    x0, y0, x1, y1 = boite
    a = a[h - y1:h - y0, x0:x1]                         # lignes de Blender = du bas vers le haut
    a = a.repeat(facteur, axis=0).repeat(facteur, axis=1)
    out = bpy.data.images.new("SAK_zoom", a.shape[1], a.shape[0], alpha=False)
    out.pixels.foreach_set(a.ravel())
    out.filepath_raw = dst
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


def main():
    if not motif_present():
        if C["EN_DIRECT"]:
            raise RuntimeError("motif absent : lancer d'abord motif_sakura.py en headless")
        subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(D, "motif_sakura.py")], check=True)
    objs = C["preparer"](ID)
    construire(objs)
    if C["EN_DIRECT"]:
        C["montrer"](objs)
        return
    rendus = os.path.join(D, "rendus")
    os.makedirs(rendus, exist_ok=True)
    C["cuire"](objs, D, ID, res=1024)
    C["appliquer_cuit"](objs, D, ID)
    vj = os.path.join(rendus, "vue_jeu.png")
    C["rendu_vue_jeu"](objs, vj)
    recadrer_vue_jeu(vj, os.path.join(rendus, "vue_jeu_zoom.png"))
    if "variantes" in ARGS:
        vd = os.path.join(rendus, "variantes")
        for nom, kw in [("neon_rose_verre_fume_rose", dict(accent=ROSE_NEON, verre=(120, 74, 92))),
                        ("neon_rose_verre_quartz", dict(accent=ROSE_NEON, verre=VERRE)),
                        ("neon_eteint_verre_fume_rose", dict(accent=OR_ROSE, neon_mat=NEON_MAT, verre=(120, 74, 92)))]:
            C["appliquer_zones"](objs, {}, trans_verre=TRANS_VERRE, **kw)
            C["rendu_vue_jeu"](objs, os.path.join(vd, nom + ".png"))
            recadrer_vue_jeu(os.path.join(vd, nom + ".png"), os.path.join(vd, nom + "_zoom.png"))
        C["appliquer_zones"](objs, {}, accent=ACCENT, neon_mat=NEON_MAT, verre=VERRE, trans_verre=TRANS_VERRE)
    if "rapide" not in ARGS:
        k = C["charger_couteau"](FICHE["couteau"])
        C["rendu_vitrine"](objs, rendus, couteau_objs=k)
    if NEON_MAT:
        FICHE["neonMat"] = "Metal"
    import re
    texte = json.dumps(FICHE, indent=2, ensure_ascii=False)
    texte = re.sub(r"\[\s+([\d.,\s]+?)\s+\]", lambda m: "[" + ", ".join(m.group(1).replace(",", " ").split()) + "]", texte)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        f.write(texte + "\n")
    print("SAKURA OK")


main()
