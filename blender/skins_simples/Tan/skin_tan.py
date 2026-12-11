"""
SIX SHOTS — camo des CAISSES « Desert Tan » du Sheriff RGX (UNCOMMON, 2026-12-11).

Une arme de service passée au revêtement céramique sable (type « cerakote ») : propre, sobre, crédible.
  corps   = revêtement céramique sable mat-satiné, grain de poudre fin, léger modelé dans les creux ; sur les arêtes
            les plus exposées, la peinture est usée jusqu'à l'acier (fin liseré gris clair, discret)
  detail  = acier phosphaté gris anthracite (chanfreins, chien, crêtes, grue, pontet), arêtes un peu polies
  cuivre  = laiton terni (bobines, cartouches, détente, vis)
  crosse  = caoutchouc coyote pointillé (grip « stippling » : petits creux serrés)
  néons   = ambre (lampe de désert) ; verre fumé d'origine
Rien de brillant, rien de dessiné : c'est la rareté UNCOMMON.

Contrat : docs/skins_simples/CONTRAT.md ; outil commun : commun_skin.py (non modifié)
Headless :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_tan.py [-- options]
  options : rapide = bake + vues jeu seulement ; sans_bake = relit les cartes cuites ; variantes = néons / verre
En direct (Blender du user, via MCP) : construit l'aperçu dans la scène « Skin_Tan ».
"""
import json
import math
import os
import sys

import bpy

ID = "Tan"
NOM = "Desert Tan"
RARETE = "UNCOMMON"
PRIX, NIVEAU = 300, 1
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Tan"
# ligne actuelle d'ArenaServer.server.lua, À L'IDENTIQUE (on n'y ajoute que textures / accent / verre)
LIGNE_ACTUELLE = '\t{ id = "Tan",    nom = "Desert Tan", prix = 300,  niveau = 1,  famille = "RGX", camo = true, corps = Color3.fromRGB(196, 170, 128), matCorps = "Metal",  crosse = Color3.fromRGB(70, 58, 44),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(60, 60, 62) },'
LIGNE_COULEURS = {"corps": (196, 170, 128), "matCorps": "Metal", "crosse": (70, 58, 44), "matCrosse": "SmoothPlastic",
                  "detail": (60, 60, 62)}

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
SABLE = (204, 174, 126)          # revêtement (un peu plus saturé que la ligne : Roblox ternit)
SABLE_CLAIR = (214, 186, 140)
SABLE_OMBRE = (150, 124, 88)     # modelé dans les creux
ACIER_USE = (116, 114, 108)      # acier mis à nu sur les arêtes (v2 : plus sombre, le liseré sortait blanc)
PHOSPHATE = (78, 78, 81)         # detail : acier phosphaté (un métal sombre sort noir : base > 70, métal 0,65)
PHOSPHATE_2 = (92, 91, 92)
LAITON = (178, 146, 88)
COYOTE = (88, 73, 54)            # crosse (la ligne dit 70,58,44 : un poil plus clair pour rester lisible)
COYOTE_2 = (104, 88, 66)
ACCENT = (232, 146, 44)          # néons ambre : canal fort <= 235, un canal <= 140
AJOUT_ACCENT = True              # la ligne actuelle n'a pas d'accent (néons verts du RGX d'origine)
VERRE = None                     # verre fumé d'origine
TRANS_VERRE = 0.62
NEON_MAT = None
NEON_MAT_ROBLOX = None
EMISSIF = False
EMIS_TEINTE = ACCENT
EMIS_FORCE = 0
VARIANTES = [
    ("neon_sable", dict(accent=(214, 170, 96), verre=None, neon_mat=None)),
    ("neon_vert_tritium", dict(accent=(110, 220, 96), verre=None, neon_mat=None)),
    ("neon_eteint", dict(accent=PHOSPHATE, verre=None, neon_mat=(PHOSPHATE, 0.65, 0.5))),
]

# >>> BLOC COMMUN des camos des caisses (identique dans les 7 scripts) >>>
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), C)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
L = C["srgb"]
PY = r"C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe"


class Graphe:
    """Raccourcis pour brancher des nœuds sur les entrées d'UN Principled BSDF (règle du bake)."""

    def __init__(self, mat):
        self.n = mat.node_tree.nodes
        self.l = mat.node_tree.links
        self.k = 0

    def _new(self, typ):
        x = self.n.new(typ)
        x.location = (-2600 + 220 * (self.k // 16), 1400 - 150 * (self.k % 16))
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

    def sub(self, a, b):
        return self.math("SUBTRACT", a, b)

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

    def sepc(self, c):
        x = self._new("ShaderNodeSeparateColor")
        self.lien(c, x.inputs[0])
        return x.outputs[0], x.outputs[1], x.outputs[2]

    def comb(self, a, b, c=0.0):
        x = self._new("ShaderNodeCombineXYZ")
        self.lien(a, x.inputs["X"])
        self.lien(b, x.inputs["Y"])
        self.lien(c, x.inputs["Z"])
        return x.outputs[0]

    def rampe(self, f, arrets, interp="LINEAR"):
        x = self._new("ShaderNodeValToRGB")
        x.color_ramp.interpolation = interp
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

    def sat(self, col, s=1.1, v=1.0):
        x = self._new("ShaderNodeHueSaturation")
        x.inputs["Saturation"].default_value = s
        x.inputs["Value"].default_value = v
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

    def image(self, fichier, vec, extension="REPEAT"):
        x = self._new("ShaderNodeTexImage")
        x.interpolation = "Linear"
        x.extension = extension
        img = bpy.data.images.load(fichier, check_existing=True)
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
        x.image = img
        self.lien(vec, x.inputs["Vector"])
        return x.outputs["Color"], x.outputs["Alpha"]

    def poids3(self, nrm, puissance=8.0):
        """poids des 3 projections (flanc = |nx|, dessus = |nz|, avant = |ny|), normalisés."""
        nx, ny, nz = self.sep(nrm)
        ax = self.math("POWER", self.math("ABSOLUTE", nx), puissance)
        ay = self.math("POWER", self.math("ABSOLUTE", ny), puissance)
        az = self.math("POWER", self.math("ABSOLUTE", nz), puissance)
        s = self.add(ax, ay, az, 1e-6)
        return self.math("DIVIDE", ax, s), self.math("DIVIDE", az, s), self.math("DIVIDE", ay, s)

    def triplan(self, fichier, pos, nrm, tuile, puissance=8.0, decale=(0.0, 0.0, 0.0)):
        """motif TUILABLE (image en REPEAT) projeté en coordonnées monde sur 3 plans : flancs (U = Y le long du
        canon, V = Z), dessus/dessous (U = Y, V = X), avant/arrière (U = X, V = Z). Continu d'une pièce à l'autre.
        Renvoie (couleur RGB, alpha, (poids flanc, dessus, avant))."""
        x, y, z = self.sep(self.vec("ADD", pos, decale))
        s = 1.0 / tuile
        ys, zs, xs = self.mul(y, s), self.mul(z, s), self.mul(x, s)
        wf, wd, wa = self.poids3(nrm, puissance)
        col, alp = None, None
        for uv, w in ((self.comb(ys, zs), wf), (self.comb(ys, xs), wd), (self.comb(xs, zs), wa)):
            c, a = self.image(fichier, uv)
            c = self.vec("SCALE", c, scale=w)
            a = self.mul(a, w)
            col = c if col is None else self.vec("ADD", col, c)
            alp = a if alp is None else self.add(alp, a)
        return col, alp, (wf, wd, wa)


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
    out = bpy.data.images.new("CAMO_zoom", a.shape[1], a.shape[0], alpha=False)
    out.pixels.foreach_set(a.ravel())
    out.filepath_raw = dst
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)


def stats_emissif():
    """part de l'atlas qui brille (contrôle)."""
    import numpy as np
    f = os.path.join(D, ID + "_Emissif.png")
    if not os.path.exists(f):
        return
    img = bpy.data.images.load(f)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, 0]
    bpy.data.images.remove(img)
    print("  émissif : %.1f %% > 0,5 ; %.1f %% > 0,1 ; max %.2f" % (100.0 * (a > 0.5).mean(), 100.0 * (a > 0.1).mean(), a.max()))


def lua_c3(c):
    return "Color3.fromRGB(%d, %d, %d)" % tuple(c)


def ecrire_lignes():
    """ligne SKINS (= la ligne actuelle d'ArenaServer À L'IDENTIQUE + textures, accent, neonMat, verre) et entrée
    CARTES d'installer_skins_sa.lua, à coller par le pilote."""
    assert LIGNE_ACTUELLE.rstrip().endswith("},")
    corps = LIGNE_ACTUELLE.rstrip()[:-2].rstrip()
    ajout = []
    if AJOUT_ACCENT:
        ajout.append("accent = %s" % lua_c3(ACCENT))
    ajout.append("textures = \"%s\"" % ID)
    if NEON_MAT_ROBLOX:
        ajout.append("neonMat = \"%s\"" % NEON_MAT_ROBLOX)
    if VERRE:
        ajout.append("verre = %s, transVerre = %s" % (lua_c3(VERRE), TRANS_VERRE))
    ligne = corps + ", " + ", ".join(ajout) + " },\n"
    with open(os.path.join(D, "ligne_skins.lua"), "w", encoding="utf-8") as fh:
        fh.write("-- %s : REMPLACE la ligne « %s » de la table SKINS d'ArenaServer.server.lua (camo RGX des caisses, %s).\n"
                 "-- Tout le début est la ligne actuelle à l'identique ; ajouté : %s.\n"
                 "-- Pas de finisher (il garde le sien), pas de profil, pas de couteau : le couteau ne change pas.\n"
                 % (NOM, ID, RARETE, ", ".join(a.split(" =")[0] for a in ajout)))
        fh.write(ligne)
    up = ID.upper()
    entree = ("\t%s = {\n\t\tArme = { couleur = __ID_%s_COULEUR__, metal = __ID_%s_METAL__, rugo = __ID_%s_RUGOSITE__, "
              "normale = __ID_%s_NORMALE__" % (ID, up, up, up, up))
    if EMISSIF:
        entree += ",\n\t\t\temissif = __ID_%s_EMISSIF__, force = %s, teinte = %s" % (up, EMIS_FORCE, lua_c3(EMIS_TEINTE))
    entree += " },\n\t},\n"
    with open(os.path.join(D, "entree_installer.lua"), "w", encoding="utf-8") as fh:
        fh.write("-- %s : entrée à ajouter dans CARTES de blender/skins_simples/installer_skins_sa.lua\n"
                 "-- (__ID_%s_COULEUR__ = ID d'image de %s_Couleur.png, etc.%s ; pas de Lame : le couteau ne change pas)\n"
                 % (NOM, up, ID, (" ; _EMISSIF_ = %s_Emissif.png" % ID) if EMISSIF else ""))
        fh.write(entree)


def ecrire_fiche():
    import re
    f = {"id": ID, "nom": NOM, "rarete_caisse": RARETE, "prix": PRIX, "niveau": NIVEAU, "famille": "RGX", "camo": True,
         "corps": list(LIGNE_COULEURS["corps"]), "matCorps": LIGNE_COULEURS["matCorps"],
         "crosse": list(LIGNE_COULEURS["crosse"]), "matCrosse": LIGNE_COULEURS["matCrosse"],
         "detail": list(LIGNE_COULEURS["detail"]), "accent": list(ACCENT),
         "finisher": None, "textures": ID}
    if NEON_MAT_ROBLOX:
        f["neonMat"] = NEON_MAT_ROBLOX
    if VERRE:
        f["verre"] = list(VERRE)
        f["transVerre"] = TRANS_VERRE
    f["couteau"] = None
    f["sa_arme"] = {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png",
                    "normale": ID + "_Normale.png", "emissif": (ID + "_Emissif.png") if EMISSIF else None,
                    "emissifForce": EMIS_FORCE if EMISSIF else 0, "emissifTeinte": list(EMIS_TEINTE if EMISSIF else ACCENT)}
    f["sa_lame"] = None
    texte = json.dumps(f, indent=2, ensure_ascii=False)
    texte = re.sub(r"\[\s+([\d.,\s]+?)\s+\]", lambda mm: "[" + ", ".join(mm.group(1).replace(",", " ").split()) + "]", texte)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as fh:
        fh.write(texte + "\n")


def vue_sombre(objs, fichier):
    """même vue jeu, sous un ciel sombre (map sombre) : copie de rendu_vue_jeu avec une lumière plus basse
    (commun_skin.py n'est pas modifié : on relit son texte et on change 2 valeurs dans une copie)."""
    src = open(P_COMMUN, encoding="utf-8").read()
    src = src.replace("bg.inputs[0].default_value = (0.42, 0.55, 0.78, 1.0)", "bg.inputs[0].default_value = (0.10, 0.11, 0.15, 1.0)")
    src = src.replace("soleil.energy = 3.2", "soleil.energy = 1.7")
    C2 = {"__name__": "commun_skin_sombre"}
    exec(compile(src, P_COMMUN, "exec"), C2)
    C2["SCENE"], C2["COLL"] = C["SCENE"], C["COLL"]
    C2["rendu_vue_jeu"](objs, fichier)


def appliquer_variante(objs, accent, verre, neon_mat):
    C["appliquer_zones"](objs, {}, accent=accent, verre=verre or (16, 26, 32), trans_verre=TRANS_VERRE, neon_mat=neon_mat)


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
    if not EMISSIF and os.path.exists(os.path.join(D, ID + "_Emissif.png")):
        os.remove(os.path.join(D, ID + "_Emissif.png"))
    if "sans_bake" not in ARGS or not os.path.exists(os.path.join(D, ID + "_Couleur.png")):
        faits = C["cuire"](objs, D, ID, res=1024, emissif=EMISSIF)
        recharger({os.path.normcase(x) for x in faits})
    stats_emissif()
    if EMISSIF:
        C["appliquer_cuit"](objs, D, ID, emissif_couleur=EMIS_TEINTE, emissif_force=EMIS_FORCE)
    else:
        C["appliquer_cuit"](objs, D, ID)
    vj = os.path.join(rendus, "vue_jeu.png")
    C["rendu_vue_jeu"](objs, vj)
    recadrer(vj, os.path.join(rendus, "vue_jeu_zoom.png"))
    vs = os.path.join(rendus, "vue_jeu_sombre.png")
    vue_sombre(objs, vs)
    recadrer(vs, os.path.join(rendus, "vue_jeu_sombre_zoom.png"))
    if "variantes" in ARGS:
        vd = os.path.join(rendus, "variantes")
        for nom, kw in VARIANTES:
            appliquer_variante(objs, **kw)
            C["rendu_vue_jeu"](objs, os.path.join(vd, nom + ".png"))
            recadrer(os.path.join(vd, nom + ".png"), os.path.join(vd, nom + "_zoom.png"))
        appliquer_variante(objs, ACCENT, VERRE, NEON_MAT)
    if "rapide" in ARGS:
        print("%s : rapide fini" % ID.upper())
        return
    # vitrine : l'arme seule (le couteau de ces camos ne change pas)
    C["rendu_vitrine"](objs, rendus)
    print("%s : fini" % ID.upper())
# <<< FIN DU BLOC COMMUN <<<


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def mat_corps():
    m, n, l, b = C["nouveau_mat"]("TAN_Corps")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    # teinte : grandes nuances très douces (le revêtement n'est jamais parfaitement uni)
    nuance = g.noise(pos, 14.0, 2.0, 0.5)
    col = g.mix(g.mr(nuance, 0.35, 0.65, 0.0, 1.0), SABLE, SABLE_CLAIR)
    # grain de poudre : bruit fin (rugosité + un soupçon de couleur)
    grain = g.noise(pos, 900.0, 2.0, 0.6)
    col = g.mix(g.mr(grain, 0.3, 0.7, 0.0, 0.12), col, SABLE_OMBRE)
    # modelé dans les creux
    ao = g.ao(0.007)
    col = g.mix(g.mr(ao, 0.2, 0.95, 0.75, 0.0), col, SABLE_OMBRE)
    # usure : arêtes vives, cassée par un bruit (seulement par endroits)
    arete = g.arete(geo, 0.0016, (0.997, 0.94))
    casse = g.mr(g.noise(pos, 60.0, 3.0, 0.6), 0.52, 0.66, 0.0, 1.0)
    use = g.mr(g.mul(arete, casse), 0.25, 0.6, 0.0, 1.0, "SMOOTHSTEP")
    col = g.mix(use, col, ACIER_USE)
    g.lien(g.sat(col, 1.08), b.inputs["Base Color"])
    g.lien(g.mixf(use, 0.0, 0.7), b.inputs["Metallic"])
    rug = g.add(g.mr(grain, 0.3, 0.7, 0.52, 0.62), g.mr(ao, 0.3, 0.9, 0.08, 0.0))
    g.lien(g.mixf(use, rug, 0.42), b.inputs["Roughness"])
    g.lien(g.bump(g.add(g.mul(grain, 0.6), g.mul(use, -0.4)), 0.12, 0.0003), b.inputs["Normal"])
    return m


def mat_detail():
    m, n, l, b = C["nouveau_mat"]("TAN_Detail")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    var = g.noise(pos, 40.0, 2.0, 0.5)
    col = g.mix(g.mr(var, 0.35, 0.65), PHOSPHATE, PHOSPHATE_2)
    arete = g.arete(geo, 0.0012, (0.997, 0.95))
    col = g.mix(g.mul(arete, 0.55), col, (134, 134, 136))
    g.lien(col, b.inputs["Base Color"])
    g.lien(g.mixf(arete, 0.5, 0.8), b.inputs["Metallic"])   # v2 : 0,65 -> 0,5 (il bleuissait)
    g.lien(g.mixf(arete, g.mr(g.noise(pos, 500.0, 2.0, 0.6), 0.3, 0.7, 0.50, 0.60), 0.36), b.inputs["Roughness"])
    return m


def mat_cuivre():
    m, n, l, b = C["nouveau_mat"]("TAN_Cuivre")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    var = g.noise(pos, 70.0, 2.0, 0.5)
    col = g.mix(g.mr(var, 0.3, 0.7), LAITON, (150, 118, 70))
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.lien(g.mr(var, 0.3, 0.7, 0.34, 0.44), b.inputs["Roughness"])
    return m


def mat_crosse():
    """caoutchouc coyote pointillé : petits creux (Voronoi ~2,5 mm) serrés."""
    m, n, l, b = C["nouveau_mat"]("TAN_Crosse")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    v = g.vor_node(pos, 380.0, "F1", 1.0)
    creux = g.mr(v.outputs["Distance"], 0.0, 0.42, 1.0, 0.0, "SMOOTHSTEP")
    var = g.noise(pos, 30.0, 2.0, 0.5)
    col = g.mix(g.mr(var, 0.35, 0.65), COYOTE, COYOTE_2)
    col = g.mix(g.mul(creux, 0.55), col, (56, 46, 34))
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    g.lien(g.mixf(creux, 0.72, 0.86), b.inputs["Roughness"])
    g.lien(g.bump(g.math("SUBTRACT", 1.0, creux), 0.5, 0.0004), b.inputs["Normal"])
    return m


def construire(objs, accent=ACCENT, verre=VERRE, neon_mat=NEON_MAT):
    mats = {
        "corps": mat_corps(),
        "detail": mat_detail(),
        "cuivre": mat_cuivre(),
        "crosse": mat_crosse(),
        "interne": C["mat_uni"]("TAN_Interne", (62, 60, 58), 0.6, 0.5),
        "interne_clair": C["mat_uni"]("TAN_InterneClair", (150, 150, 152), 1.0, 0.3),
    }
    C["appliquer_zones"](objs, mats, accent=accent, verre=verre or (16, 26, 32), trans_verre=TRANS_VERRE, neon_mat=neon_mat)
    return mats


main()
