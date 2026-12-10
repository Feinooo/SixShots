"""
SIX SHOTS — skin simple « Jade » du Sheriff RGX (2026-12-10).

Jade impérial poli, façon objet d'art :
  corps  = céramique de jade vert impérial (profond -> émeraude), nuages laiteux, fines inclusions sombres
           (veinage en coordonnées MONDE : continu d'une pièce à l'autre), non métal, très lisse ;
  detail = or jaune brossé, filigrane de nuages gravé (normale + rugosité + patine dans les creux) ;
  cuivre = or rose poli ;
  crosse = laque noire profonde, écailles gravées discrètes, fin liseré or le long du bord du panneau ;
  néons  = jade lumineux doux (vert-turquoise), verre fumé vert sombre ;
  couteau assorti : garde or, manche laque noire, stries noir satiné, plaquettes jade (Marble), vis or rose.

Lancer :
  en direct (Blender du user, via MCP) : exec(...) de ce fichier -> aperçu dans la scène « Skin_Jade » ;
  en headless (bake + rendus + fiche.json) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_jade.py [-- vue]
    option « vue » : bake + vue jeu seulement (itérations rapides), sans vitrine ;
    option « sans_bake » : relit les cartes déjà cuites ; option « neon=or » : essai néons éteints en or
    (écrit rendus/vue_jeu_neon_or.png et NE réécrit PAS fiche.json).

Note : les objets du RGX ont chacun leur origine (rotation/échelle identité) : les coordonnées « Object »
auraient un saut à chaque pièce. Les motifs utilisent donc Geometry > Position (monde), continu partout.
Outil ajouté ici (absent de commun_skin.py) : masque_liseré() = masque calculé (numpy) dans l'UV de l'atlas,
à distance 3D constante du bord du panneau de crosse.
"""
import os
import sys
import json
import bpy

P = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
ID = "Jade"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Jade"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
srgb = C["srgb"]

# ------------------------------------------------------------------ PALETTE (sRGB 0-255)
# (teinte tirée vers le vert-jaune : le reflet du ciel sur ce vernis ajoute ~+35 de gris-bleu en jeu)
# (v4 : un cran plus profond, pour que le studio ne le rende pas « vert plastique »)
JADE_PROFOND = (1, 54, 22)
JADE_IMPERIAL = (3, 94, 40)
JADE_EMERAUDE = (10, 140, 60)
JADE_CLAIR = (56, 178, 100)
JADE_LAITEUX = (148, 216, 166)
JADE_INCLUSION = (3, 26, 13)
OR_JAUNE = (226, 172, 70)
OR_PATINE = (112, 72, 26)
OR_ROSE = (234, 154, 124)
LAQUE = (9, 11, 10)
LAQUE_ECAILLE = (30, 34, 32)
NEON_JADE = (36, 204, 150)
VERRE = (14, 42, 33)

FICHE = {
    "id": ID,
    "nom": "Jade",
    "prix": 4500, "niveau": 14,
    "corps": [12, 118, 56], "matCorps": "Marble",       # moyenne du jade cuit (13, 108, 49), un peu saturée
    "crosse": [12, 12, 14], "matCrosse": "SmoothPlastic",
    "detail": list(OR_JAUNE),
    "accent": list(NEON_JADE),
    "finisher": "Ragdoll",
    "textures": ID,
    "verre": list(VERRE), "transVerre": 0.62,
    "couteau": {
        "garde": list(OR_JAUNE), "matGarde": "Metal", "refletGarde": 0.12,
        "manche": [14, 14, 16], "matManche": "SmoothPlastic",
        "stries": [40, 40, 44], "matStries": "Metal",
        "plaquettes": [16, 136, 70], "matPlaquettes": "Marble",
        "vis": list(OR_ROSE), "matVis": "Metal",
    },
    "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                "emissif": None, "emissifForce": 0, "emissifTeinte": list(NEON_JADE)},
    "sa_lame": None,
}
# variante « néons éteints en or » (essai d'auto-critique) : -- neon=or
NEON_OR = "neon=or" in ARGS
if NEON_OR:
    FICHE["neonMat"] = "Metal"
    FICHE["accent"] = list(OR_JAUNE)
    FICHE["sa_arme"]["emissifTeinte"] = list(OR_JAUNE)


# ------------------------------------------------------------------ PETITS OUTILS DE NŒUDS
class G:
    """Raccourcis pour construire le graphe d'UN matériau (un seul Principled BSDF)."""

    def __init__(self, nom):
        self.m, self.n, self.l, self.b = C["nouveau_mat"](nom)
        self.x = -1400

    def node(self, typ, **props):
        nd = self.n.new(typ)
        nd.location = (self.x, 0)
        self.x += 60
        for k, v in props.items():
            setattr(nd, k, v)
        return nd

    def lier(self, src, dst):
        if isinstance(src, (int, float)):
            dst.default_value = src
        elif isinstance(src, tuple):
            dst.default_value = src
        else:
            self.l.new(src, dst)

    def pos(self):
        return self.node("ShaderNodeNewGeometry").outputs["Position"]

    def math(self, op, a, b=None, clamp=False):
        nd = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.lier(a, nd.inputs[0])
        if b is not None:
            self.lier(b, nd.inputs[1])
        return nd.outputs[0]

    def vmath(self, op, a, b=None, s=None):
        nd = self.node("ShaderNodeVectorMath", operation=op)
        self.lier(a, nd.inputs[0])
        if b is not None:
            self.lier(b, nd.inputs[1])
        if s is not None:
            nd.inputs["Scale"].default_value = s
        return nd.outputs[0]

    def bruit(self, vec, echelle, detail=2.0, rugo=0.5, lac=2.0, sortie="Fac"):
        nd = self.node("ShaderNodeTexNoise")
        self.lier(vec, nd.inputs["Vector"])
        nd.inputs["Scale"].default_value = echelle
        nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rugo
        nd.inputs["Lacunarity"].default_value = lac
        return nd.outputs[sortie]

    def voronoi_bord(self, vec, echelle, rnd=1.0):
        nd = self.node("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        self.lier(vec, nd.inputs["Vector"])
        nd.inputs["Scale"].default_value = echelle
        nd.inputs["Randomness"].default_value = rnd
        return nd.outputs["Distance"]

    def plage(self, v, a, b, c, d, clamp=True, interp="LINEAR"):
        nd = self.node("ShaderNodeMapRange", clamp=clamp, interpolation_type=interp)
        self.lier(v, nd.inputs["Value"])
        nd.inputs["From Min"].default_value = a
        nd.inputs["From Max"].default_value = b
        nd.inputs["To Min"].default_value = c
        nd.inputs["To Max"].default_value = d
        return nd.outputs["Result"]

    def rampe(self, v, arrets, interp="EASE"):
        nd = self.node("ShaderNodeValToRGB")
        self.lier(v, nd.inputs["Fac"])
        cr = nd.color_ramp
        cr.interpolation = interp
        while len(cr.elements) > len(arrets):
            cr.elements.remove(cr.elements[-1])
        while len(cr.elements) < len(arrets):
            cr.elements.new(0.5)
        for el, (p, c) in zip(cr.elements, arrets):
            el.position = p
            el.color = srgb(c)
        return nd.outputs["Color"]

    def melange(self, fac, a, b):
        """Mix couleur (ShaderNodeMix en RGBA) : sockets trouvés par type, pas par index."""
        nd = self.node("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
        nd.clamp_factor = True
        f = next(s for s in nd.inputs if s.name == "Factor" and s.type == "VALUE")
        sa = next(s for s in nd.inputs if s.name == "A" and s.type == "RGBA")
        sb = next(s for s in nd.inputs if s.name == "B" and s.type == "RGBA")
        self.lier(fac, f)
        self.lier(srgb(a) if isinstance(a, tuple) else a, sa)
        self.lier(srgb(b) if isinstance(b, tuple) else b, sb)
        return next(s for s in nd.outputs if s.type == "RGBA")

    def melf(self, fac, a, b):
        """Mix de deux valeurs (rugosité, métal…) : pas de conversion sRGB."""
        nd = self.node("ShaderNodeMix", data_type="FLOAT")
        nd.clamp_factor = True
        f = next(s for s in nd.inputs if s.name == "Factor" and s.type == "VALUE")
        sa = next(s for s in nd.inputs if s.name == "A" and s.type == "VALUE")
        sb = next(s for s in nd.inputs if s.name == "B" and s.type == "VALUE")
        self.lier(fac, f)
        self.lier(a, sa)
        self.lier(b, sb)
        return next(s for s in nd.outputs if s.type == "VALUE")

    def separer(self, vec):
        nd = self.node("ShaderNodeSeparateXYZ")
        self.lier(vec, nd.inputs[0])
        return nd.outputs

    def bosse(self, hauteur, force, distance):
        nd = self.node("ShaderNodeBump")
        nd.inputs["Strength"].default_value = force
        nd.inputs["Distance"].default_value = distance
        self.lier(hauteur, nd.inputs["Height"])
        self.l.new(nd.outputs["Normal"], self.b.inputs["Normal"])

    def sortie(self, couleur=None, metal=None, rugo=None):
        for nom, v in (("Base Color", couleur), ("Metallic", metal), ("Roughness", rugo)):
            if v is None:
                continue
            if isinstance(v, tuple):
                self.b.inputs[nom].default_value = srgb(v) if nom == "Base Color" else v
            elif isinstance(v, (int, float)):
                self.b.inputs[nom].default_value = v
            else:
                self.l.new(v, self.b.inputs[nom])


# ------------------------------------------------------------------ CORPS : JADE IMPÉRIAL
def mat_jade():
    g = G("JAD_Corps")
    p = g.pos()
    # double distorsion de domaine : nuages organiques, pas de « bruit de Perlin » visible
    w1 = g.vmath("SUBTRACT", g.bruit(p, 11.0, 2.5, 0.5, sortie="Color"), (0.5, 0.5, 0.5))
    p1 = g.vmath("ADD", p, g.vmath("SCALE", w1, s=0.05))
    w2 = g.vmath("SUBTRACT", g.bruit(p1, 23.0, 2.0, 0.5, sortie="Color"), (0.5, 0.5, 0.5))
    p2 = g.vmath("ADD", p1, g.vmath("SCALE", w2, s=0.018))
    nuage = g.bruit(p2, 16.0, 7.0, 0.6, 2.1)
    grand = g.bruit(p, 4.0, 1.5, 0.5)                  # grandes zones plus profondes / plus vives
    ton = g.math("ADD", nuage, g.math("MULTIPLY", g.math("SUBTRACT", grand, 0.5), 0.45))
    ton = g.plage(ton, 0.30, 0.74, 0.0, 1.0)
    couleur = g.rampe(ton, [(0.00, JADE_PROFOND), (0.38, JADE_IMPERIAL), (0.64, JADE_EMERAUDE),
                            (0.82, JADE_CLAIR), (0.95, JADE_LAITEUX), (1.00, JADE_LAITEUX)])
    # inclusions : arêtes de Voronoï distordues, seulement dans quelques zones (masque)
    p3 = g.vmath("ADD", p2, g.vmath("SCALE", w1, s=0.03))
    ve = g.plage(g.voronoi_bord(p3, 13.0), 0.0, 0.05, 1.0, 0.0, interp="SMOOTHSTEP")
    masque = g.plage(g.bruit(g.vmath("ADD", p, (3.1, 7.7, 1.3)), 6.0, 2.0), 0.50, 0.60, 0.0, 1.0)
    vf = g.plage(g.voronoi_bord(g.vmath("SCALE", p3, s=1.7), 19.0), 0.0, 0.035, 1.0, 0.0, interp="SMOOTHSTEP")
    masque2 = g.plage(g.bruit(g.vmath("ADD", p, (9.2, 1.4, 5.5)), 8.0, 2.0), 0.54, 0.62, 0.0, 1.0)
    veine = g.math("MAXIMUM", g.math("MULTIPLY", g.math("MULTIPLY", ve, masque), 0.85),
                   g.math("MULTIPLY", g.math("MULTIPLY", vf, masque2), 0.5))
    couleur = g.melange(veine, couleur, JADE_INCLUSION)
    # rugosité : poli (0,16), un peu plus doux dans les nuages laiteux (0,24), veines à peine plus mates
    rugo = g.math("ADD", g.plage(ton, 0.65, 1.0, 0.16, 0.24), g.math("MULTIPLY", veine, 0.07))
    g.sortie(couleur, 0.0, rugo)
    g.bosse(g.math("SUBTRACT", 1.0, veine), 0.06, 0.0002)  # veines à fleur, à peine perceptibles
    return g.m


# ------------------------------------------------------------------ DETAIL : OR JAUNE BROSSÉ + FILIGRANE
def mat_or_filigrane():
    g = G("JAD_Detail")
    p = g.pos()
    brosse = g.bruit(g.vmath("MULTIPLY", p, (900.0, 6.0, 900.0)), 1.2, 4.0, 0.55)
    rugo = g.plage(brosse, 0.30, 0.70, 0.24, 0.36)
    teinte = g.melange(g.plage(brosse, 0.3, 0.7, 0.0, 1.0), (206, 154, 60), OR_JAUNE)
    # filigrane de nuages : lignes de niveau d'un bruit doux (volutes), traits ~2,5 mm
    h = g.bruit(p, 30.0, 0.4, 0.4)                      # bruit très doux : volutes rondes, traits nets
    f = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("MULTIPLY", h, 12.0)), 0.5))
    creux = g.plage(f, 0.05, 0.11, 1.0, 0.0, interp="SMOOTHSTEP")
    couleur = g.melange(g.math("MULTIPLY", creux, 0.5), teinte, OR_PATINE)
    rugo = g.melf(creux, rugo, 0.5)                     # satiné dans les creux : gravure lisible sans taches
    g.sortie(couleur, 1.0, rugo)
    g.bosse(g.math("SUBTRACT", 1.0, creux), 0.4, 0.0003)
    return g.m


# ------------------------------------------------------------------ CUIVRE : OR ROSE POLI
def mat_or_rose():
    g = G("JAD_Cuivre")
    p = g.pos()
    nz = g.bruit(p, 60.0, 3.0, 0.5)
    g.sortie(g.melange(g.plage(nz, 0.35, 0.65, 0.0, 1.0), (214, 136, 108), OR_ROSE), 1.0,
             g.plage(nz, 0.3, 0.7, 0.13, 0.20))
    return g.m


# ------------------------------------------------------------------ CROSSE : LAQUE NOIRE, ÉCAILLES, LISERÉ OR
def masque_liseré(o, res=1024, retrait=0.0024, demi=0.0012, flou=0.0005):
    """Image (Non-Color) dans l'UV de l'atlas : 1 sur une bande à `retrait` m du bord du panneau RGX_Grip
    (distance 3D au bord, donc pas de couture), 0 ailleurs. Calculée avec numpy, gardée en mémoire."""
    import bmesh
    import numpy as np
    gi = {i for i, s in enumerate(o.material_slots) if s.material and C["base"](s.material.name) == "RGX_Grip"}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.faces.index_update()
    mw = o.matrix_world
    mr = mw.to_3x3()
    uvl = bm.loops.layers.uv.active
    # chaque panneau est une plaque fermée : on garde sa face EXTÉRIEURE (normale ±X vers le dehors)
    dessus = set()
    for f in bm.faces:
        if f.material_index in gi:
            c = mw @ f.calc_center_median()
            nrm = (mr @ f.normal).normalized()
            if nrm.x * (1.0 if c.x >= 0 else -1.0) > 0.9:
                dessus.add(f.index)
    seg = []
    for e in bm.edges:
        n = sum(1 for f in e.link_faces if f.index in dessus)
        if n == 1:
            seg.append((mw @ e.verts[0].co, mw @ e.verts[1].co))
    A = np.array([s[0] for s in seg])
    B = np.array([s[1] for s in seg])
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-12)
    meilleur = np.full((res, res), -1e9)
    dist = np.full((res, res), 1.0)
    for tri in bm.calc_loop_triangles():
        if tri[0].face.index not in dessus:
            continue
        uv = np.array([[lp[uvl].uv.x * res - 0.5, lp[uvl].uv.y * res - 0.5] for lp in tri])
        xyz = np.array([tuple(mw @ lp.vert.co) for lp in tri])
        x0, y0 = np.floor(uv.min(0)).astype(int) - 2
        x1, y1 = np.ceil(uv.max(0)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, res - 1), min(y1, res - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        (ax, ay), (bx, by), (cx, cy) = uv
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        b0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        b1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        b2 = 1.0 - b0 - b1
        score = np.minimum(np.minimum(b0, b1), b2)
        # dilatation ~1,5 px autour du triangle (filtrage bilinéaire au bord des îlots)
        tol = 1.5 / max(1e-6, np.sqrt(abs(den)))
        ok = (score > -tol) & (score > meilleur[gy, gx])
        if not ok.any():
            continue
        Pp = b0[ok, None] * xyz[0] + b1[ok, None] * xyz[1] + b2[ok, None] * xyz[2]
        t = np.clip(((Pp[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0.0, 1.0)
        proche = A[None] + t[..., None] * AB[None]
        d = np.sqrt(((Pp[:, None, :] - proche) ** 2).sum(2)).min(1)
        meilleur[gy[ok], gx[ok]] = score[ok]
        dist[gy[ok], gx[ok]] = d
    bm.free()
    x = np.clip((np.abs(dist - retrait) - (demi - flou)) / (2 * flou), 0.0, 1.0)
    m = 1.0 - x * x * (3 - 2 * x)
    img = bpy.data.images.get("JAD_Liseré")
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new("JAD_Liseré", res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    px = np.zeros((res, res, 4), dtype=np.float32)
    px[..., 0] = px[..., 1] = px[..., 2] = m
    px[..., 3] = 1.0
    img.pixels.foreach_set(px.ravel())
    img.update()
    print("  liseré : %d segments de bord, %d px dans le panneau, %d px de liseré"
          % (len(seg), int((meilleur > -1e8).sum()), int((m > 0.5).sum())))
    return img


def mat_laque(img_liseré):
    g = G("JAD_Crosse")
    p = g.pos()
    s = g.separer(p)
    # écailles (demi-cercles imbriqués, 10 mm) dans le plan Y/Z du flanc de la crosse
    k = 1.0 / 0.010
    u = g.math("MULTIPLY", s["Y"], k)
    v = g.math("MULTIPLY", s["Z"], 2.0 * k)
    rang = g.math("FLOOR", v)
    dec = g.math("MULTIPLY", g.math("FRACT", g.math("MULTIPLY", rang, 0.5)), 1.0)   # 0 ou 0,5
    fu = g.math("SUBTRACT", g.math("FRACT", g.math("ADD", u, dec)), 0.5)
    fv = g.math("MULTIPLY", g.math("FRACT", v), 0.5)
    dd = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", fu, fu), g.math("MULTIPLY", fv, fv)))
    trait = g.plage(g.math("ABSOLUTE", g.math("SUBTRACT", dd, 0.5)), 0.05, 0.11, 1.0, 0.0, interp="SMOOTHSTEP")
    ombre = g.plage(dd, 0.0, 0.5, 0.0, 1.0)                     # chaque écaille s'éclaircit vers son bord
    couleur = g.melange(g.math("MULTIPLY", ombre, 0.35), LAQUE, (18, 22, 20))
    couleur = g.melange(g.math("MULTIPLY", trait, 0.85), couleur, LAQUE_ECAILLE)
    rugo = g.math("ADD", g.plage(ombre, 0.0, 1.0, 0.08, 0.14), g.math("MULTIPLY", trait, 0.24))
    # liseré or (masque calculé dans l'UV)
    t = g.node("ShaderNodeTexImage")
    t.image = img_liseré
    t.interpolation = "Linear"
    lis = t.outputs["Color"]
    lis = g.math("MULTIPLY", g.separer(lis)[0], 1.0, clamp=True)
    trait = g.math("MULTIPLY", trait, g.math("SUBTRACT", 1.0, lis))
    couleur = g.melange(lis, couleur, OR_JAUNE)
    rugo = g.melf(lis, rugo, 0.24)
    g.sortie(couleur, lis, rugo)
    g.bosse(g.math("ADD", g.math("SUBTRACT", 1.0, g.math("MULTIPLY", trait, 0.6)), g.math("MULTIPLY", lis, 0.6)),
            0.4, 0.0004)
    return g.m


# ------------------------------------------------------------------ CONSTRUCTION
def construire():
    objs = C["preparer"](ID)
    img = masque_liseré(objs["Handle_Frame"])          # AVANT appliquer_zones (lit les matériaux RGX_Grip)
    mats = {
        "corps": mat_jade(),
        "detail": mat_or_filigrane(),
        "cuivre": mat_or_rose(),
        "crosse": mat_laque(img),
        "interne": C["mat_uni"]("JAD_Interne", (14, 16, 15), 0.0, 0.35),
        "interne_clair": C["mat_uni"]("JAD_InterneClair", OR_JAUNE, 1.0, 0.3),
    }
    neon = (OR_JAUNE, 1.0, 0.3) if NEON_OR else None
    C["appliquer_zones"](objs, mats, accent=NEON_JADE, neon_mat=neon, verre=VERRE, trans_verre=0.62)
    return objs


objs = construire()
if C["EN_DIRECT"]:
    C["montrer"](objs)
else:
    if not NEON_OR:
        with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as fh:
            json.dump(FICHE, fh, ensure_ascii=False, indent=2)
    if "sans_bake" not in ARGS or not os.path.exists(os.path.join(D, ID + "_Couleur.png")):
        C["cuire"](objs, D, ID, res=1024)
    C["appliquer_cuit"](objs, D, ID)
    nom_vue = "vue_jeu_neon_or.png" if NEON_OR else "vue_jeu.png"
    C["rendu_vue_jeu"](objs, os.path.join(D, "rendus", nom_vue))
    if "vue" not in ARGS:
        k = C["charger_couteau"](FICHE["couteau"])
        C["rendu_vitrine"](objs, os.path.join(D, "rendus"), couteau_objs=k)
    print("JADE OK")
