"""
SIX SHOTS — camo des CAISSES « Void » du Sheriff RGX (LEGENDARY, 2026-12-11).

Un morceau de ciel profond pris dans l'arme : on regarde À TRAVERS le revolver, dans l'espace.
  corps   = cosmos sous vernis : nébuleuse violette (bruit 3D en coordonnées monde, continu d'une pièce à l'autre)
            qui glisse du violet profond au magenta et au bleu-violet, filaments sombres de poussière, et un champ
            d'ÉTOILES (motif_void.py, tuile de 80 mm projetée sur 3 plans) : petites étoiles, quelques-unes avec un
            halo, trois grosses avec des aigrettes. Étoiles et cœur des nuées BRILLENT (carte émissive)
  detail  = chrome violet irisé (glisse violet / magenta / bleu selon l'orientation) ; ses arêtes vives luisent
            faiblement : la silhouette de l'arme se découpe en violet
  cuivre  = métal violet sombre ; les bobines du canon brillent en violet
  crosse  = vide presque noir (jamais noir pur) avec de rares étoiles
  néons   = violet de la ligne actuelle ; verre violet profond
Rareté LEGENDARY : le seul camo des caisses qui « ouvre une fenêtre ». Différent de l'Obsidian Ember (fissures de
lave orange sur pierre violette) : ici, ni fissure ni pierre, de la profondeur et des étoiles.

Contrat : docs/skins_simples/CONTRAT.md ; outil commun : commun_skin.py (non modifié)
Headless :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_void.py [-- options]
  options : rapide = bake + vues jeu seulement ; sans_bake = relit les cartes cuites ; variantes = néons / verre
"""
import json
import math
import os
import subprocess
import sys

import bpy

ID = "Void"
NOM = "Void"
RARETE = "LEGENDARY"
PRIX, NIVEAU = 8000, 20
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Void"
LIGNE_ACTUELLE = '\t{ id = "Void",        nom = "Void",        prix = 8000,  niveau = 20, famille = "RGX", camo = true, corps = Color3.fromRGB(46, 22, 78),    matCorps = "Glass",  crosse = Color3.fromRGB(16, 8, 26),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(190, 110, 255), accent = Color3.fromRGB(190, 110, 255) },'
LIGNE_COULEURS = {"corps": (46, 22, 78), "matCorps": "Glass", "crosse": (16, 8, 26), "matCrosse": "SmoothPlastic",
                  "detail": (190, 110, 255)}
MOTIF = os.path.join(D, "motif", "Void_Etoiles.png")
TUILE = 0.080

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
# v3 : plus de contraste (espace profond / nuées lumineuses) : la v2 faisait un « marbre violet » à pois
NEBULEUSE = [(0.00, (26, 14, 56)), (0.36, (44, 22, 92)), (0.56, (88, 40, 156)), (0.72, (150, 66, 204)),
             (0.88, (212, 124, 240)), (1.00, (240, 196, 252))]
MAGENTA = (198, 56, 172)         # v4 : zones magenta et bleues plus franches (la v3 était toute violette)
BLEU = (58, 96, 210)
POUSSIERE = (22, 12, 40)         # filaments sombres (jamais noir pur)
ETOILE_FROIDE = (236, 234, 255)
ETOILE_CHAUDE = (255, 196, 240)
# v3 : chrome plus profond (le lilas pâle des arêtes délavait l'arme entière)
CHROME = [(0.0, (92, 62, 200)), (0.45, (140, 88, 232)), (0.75, (170, 92, 224)), (1.0, (90, 110, 230))]   # v5 : moins rose
VIOLET_SOMBRE = (76, 50, 118)
VIDE = (30, 18, 48)              # crosse (ligne : 16,8,26)
ACCENT = (190, 110, 255)         # accent de la ligne actuelle, gardé tel quel
AJOUT_ACCENT = False
VERRE = (64, 34, 110)
TRANS_VERRE = 0.62
NEON_MAT = None
NEON_MAT_ROBLOX = None
EMISSIF = True
EMIS_TEINTE = (200, 150, 255)
EMIS_FORCE = 2.2
VARIANTES = [
    ("neon_violet_sur", dict(accent=(176, 92, 235), verre=VERRE, neon_mat=None)),
    ("verre_fume_origine", dict(accent=ACCENT, verre=None, neon_mat=None)),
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


def motif_present():
    if not os.path.exists(MOTIF):
        subprocess.run([PY, "-I", os.path.join(D, "motif_void.py")], check=True)


def ciel(g, pos):
    """nébuleuse + poussière (bruits 3D monde). Renvoie (couleur, densité 0..1)."""
    q = g.vec("ADD", pos, g.vec("SCALE", g.vec("SUBTRACT", g.noise(pos, 9.0, 3.0, 0.55, couleur=True), (0.5, 0.5, 0.5)), scale=0.05))
    dens = g.mr(g.noise(q, 8.0, 6.0, 0.66, distortion=0.5), 0.36, 0.76, 0.0, 1.0)     # v2 : nuées 2x plus grandes
    col = g.rampe(dens, NEBULEUSE)
    teinte = g.noise(g.vec("ADD", pos, (1.3, 0.7, 0.2)), 5.0, 2.0, 0.5)
    col = g.mix(g.mul(g.mr(teinte, 0.54, 0.66, 0.0, 1.0), g.mr(dens, 0.15, 0.6, 0.0, 0.85)), col, MAGENTA)
    col = g.mix(g.mul(g.mr(teinte, 0.46, 0.34, 0.0, 1.0), g.mr(dens, 0.15, 0.6, 0.0, 0.8)), col, BLEU)
    # filaments de poussière : crêtes d'un bruit (|n - 0,5| petit)
    nf = g.noise(g.vec("ADD", q, (0.4, 0.9, 0.1)), 14.0, 4.0, 0.6, distortion=0.8)
    fil = g.mr(g.math("ABSOLUTE", g.sub(nf, 0.5)), 0.0, 0.045, 0.75, 0.0, "SMOOTHSTEP")
    col = g.mix(g.mul(fil, g.mr(dens, 0.1, 0.6, 0.4, 1.0)), col, POUSSIERE)
    dens = g.mul(dens, g.math("SUBTRACT", 1.0, g.mul(fil, 0.8)))
    return col, dens


# ------------------------------------------------------------------ MATÉRIAUX DES ZONES
def mat_corps():
    m, n, l, b = C["nouveau_mat"]("VOI_Corps")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    col, dens = ciel(g, pos)
    ce, temp, w = g.triplan(MOTIF, pos, geo.outputs["True Normal"], TUILE, 10.0)
    coeur, halo, aigr = g.sepc(ce)
    lum = g.math("MINIMUM", g.add(coeur, g.mul(halo, 0.45), g.mul(aigr, 0.85)), 1.0)
    etoile = g.mix(temp, ETOILE_FROIDE, ETOILE_CHAUDE)
    col = g.mix(lum, col, etoile)
    g.lien(g.sat(col, 1.08), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    # v5 : vernis satiné (0,13-0,19 renvoyait la lumière en gris et effaçait le ciel sur les grands flancs)
    g.lien(g.mr(g.noise(pos, 200.0, 2.0, 0.5), 0.3, 0.7, 0.27, 0.33), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    nuee = g.mul(g.mr(dens, 0.5, 1.0, 0.0, 1.0, "SMOOTHSTEP"), 0.6)       # v2-v3 : le cœur des nuées luit plus
    g.lien(g.math("MINIMUM", g.add(lum, nuee), 1.0), b.inputs["Emission Strength"])
    return m


def mat_detail():
    m, n, l, b = C["nouveau_mat"]("VOI_Detail")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    nx, ny, nz = g.sep(geo.outputs["Normal"])
    orient = g.add(g.mul(nx, 0.35), g.mul(ny, -0.3), g.mul(nz, 0.45), g.mul(g.noise(pos, 20.0, 2.0, 0.5), 0.5), 0.1)
    col = g.rampe(orient, CHROME)
    arete = g.arete(geo, 0.0010, (0.997, 0.95))
    col = g.mix(g.mul(arete, 0.45), col, (196, 156, 255))
    g.lien(g.sat(col, 1.08), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.lien(g.mr(g.noise(pos, 400.0, 2.0, 0.6), 0.3, 0.7, 0.15, 0.22), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.mul(arete, 0.35), b.inputs["Emission Strength"])
    return m


def mat_cuivre():
    m, n, l, b = C["nouveau_mat"]("VOI_Cuivre")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    x, y, z = g.sep(pos)
    var = g.noise(pos, 60.0, 2.0, 0.5)
    col = g.mix(g.mr(var, 0.3, 0.7), VIOLET_SOMBRE, (100, 66, 150))
    bobine = g.mr(y, -0.06, -0.075, 0.0, 1.0)
    col = g.mix(g.mul(bobine, 0.7), col, (206, 150, 255))
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.lien(g.mr(var, 0.3, 0.7, 0.22, 0.30), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.mul(bobine, 0.9), b.inputs["Emission Strength"])
    return m


def mat_crosse():
    m, n, l, b = C["nouveau_mat"]("VOI_Crosse")
    g = Graphe(m)
    geo = g.geo()
    pos = geo.outputs["Position"]
    nue = g.noise(pos, 14.0, 4.0, 0.6)
    col = g.mix(g.mr(nue, 0.4, 0.75, 0.0, 0.7), VIDE, (64, 30, 104))
    ce, temp, w = g.triplan(MOTIF, g.vec("ADD", pos, (0.031, 0.017, 0.043)), geo.outputs["True Normal"], TUILE, 10.0)
    coeur, halo, aigr = g.sepc(ce)
    lum = g.math("MINIMUM", g.add(g.mul(coeur, 0.8), g.mul(halo, 0.3)), 1.0)
    col = g.mix(lum, col, ETOILE_FROIDE)
    g.lien(col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    g.lien(g.mr(g.noise(pos, 200.0, 2.0, 0.5), 0.3, 0.7, 0.16, 0.24), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = L(EMIS_TEINTE)
    g.lien(g.mul(lum, 0.8), b.inputs["Emission Strength"])
    return m


def construire(objs, accent=ACCENT, verre=VERRE, neon_mat=NEON_MAT):
    motif_present()
    mats = {
        "corps": mat_corps(),
        "detail": mat_detail(),
        "cuivre": mat_cuivre(),
        "crosse": mat_crosse(),
        "interne": C["mat_uni"]("VOI_Interne", (48, 30, 76), 0.6, 0.35),
        "interne_clair": C["mat_uni"]("VOI_InterneClair", (196, 160, 240), 1.0, 0.2),
    }
    C["appliquer_zones"](objs, mats, accent=accent, verre=verre or (16, 26, 32), trans_verre=TRANS_VERRE, neon_mat=neon_mat)
    return mats


main()
