"""
SIX SHOTS — Forge modulaire V2 des Sheriffs RARE (Tier 3 Bleu — Cinétiques & Lumineux, 2026-12-15).

Étend la mécanique vérifiée du contrat (8 repères standards + 2 repères cinétiques AxeMobile_G/D,
grue zéro-collision à 80°, 6 cartouches individuelles, visée ADS 3-points dégagée, shaders PBR
calibrés Roblox, UV/bake 1024, 5 rendus de contrôle dont la pose cinétique ouverte, export FBX)
avec 3 ensembles cinétiques mobiles + 5 ensembles Néon réactifs pilotés par ReplicatedStorage.AnimsRare :
  - Corps_Mobile_G / Corps_Mobile_Lueur_G  (aile / volet / arc gauche, charnière Marqueur_AxeMobile_G)
  - Corps_Mobile_D / Corps_Mobile_Lueur_D  (aile / volet / arc droit,  charnière Marqueur_AxeMobile_D)
  - Corps_Glissiere / Corps_Glissiere_Lueur (glissière supérieure cinétique de recul / refroidissement)
  - Corps_Lueur / Barillet_Lueur           (noyaux lumineux fixes et rotatifs)
"""
import os
import json
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
RACINE_RARE = r"C:\Users\User\Documents\SixShots\blender\skins_rare"

# =================================================================== COTES MÉCANIQUES VÉRIFIÉES
ZB = 0.060
ZC = 0.0465
YC = -0.0185
R_CYL = 0.0215
R_FL = 0.0176
CY0, CY1 = -0.0420, 0.0050
OFF_CH = 0.0135
R_CH = 0.0047
Y_BOUCHE = -0.2350

TOP = 0.0846
STRAP = 0.0695
FEN_BAS = 0.0235
DEMI = 0.0132
CHANF = 0.0034

ZM_BAS = 0.0512          # clearance garantie à 80° au-dessus de la tige d'éjection
ZM_HAUT = 0.0786
DEMI_M = 0.0088
CT_M = 0.0030

PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DET = Vector((0.0, -0.0075, 0.0155))
AXE_GRUE = Vector((0.0095, -0.0475, 0.0215))
AG = (AXE_GRUE.x, AXE_GRUE.z)
Y_GRUE0, Y_GRUE1 = -0.0535, -0.0430

VISEE_Z = 0.0942
Y_VISEE = 0.0150
Z_CRAN = 0.0924
Z_GUIDON = 0.0949
Z_POINTS = 0.0936

LUEURS = (
    "Corps_Lueur",
    "Barillet_Lueur",
    "Corps_Mobile_Lueur_G",
    "Corps_Mobile_Lueur_D",
    "Corps_Glissiere_Lueur",
)


class ForgeRare:
    """Contexte de construction autonome pour un skin RARE Tier 3 cinétique."""

    def __init__(self, id_skin, nom_affiche, dossier=None):
        self.id = id_skin
        self.nom = nom_affiche
        self.D = dossier or os.path.join(RACINE_RARE, id_skin)
        self.REN = os.path.join(self.D, "rendus")
        self.B = {"__name__": "commun_basique"}
        exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), self.B)
        self.EN_DIRECT = self.B["EN_DIRECT"]
        self.COLL = self.B["preparer"](id_skin)
        self.SCENE = self.B["SCENE"]
        self.VL = self.SCENE.view_layers[0]
        self.srgb = self.B["srgb"]
        self.MAT = {}
        self.PIECES = []
        self.COUPEURS = []

    def lin(self, c):
        return tuple(self.srgb(c))

    # --------------------------------------------------------------- SHADERS PBR (calibrés Roblox)
    def _entree(self, links, sock, x):
        if isinstance(x, (int, float, tuple)):
            sock.default_value = x
        else:
            links.new(x, sock)

    def _op(self, n, l, operation, a, b=None, clamp=False):
        m = n.new("ShaderNodeMath")
        m.operation = operation
        m.use_clamp = clamp
        self._entree(l, m.inputs[0], a)
        if b is not None:
            self._entree(l, m.inputs[1], b)
        return m.outputs[0]

    def _plage(self, n, l, val, a0, a1, b0, b1):
        m = n.new("ShaderNodeMapRange")
        m.clamp = True
        m.inputs["From Min"].default_value = a0
        m.inputs["From Max"].default_value = a1
        m.inputs["To Min"].default_value = b0
        m.inputs["To Max"].default_value = b1
        l.new(val, m.inputs["Value"])
        return m.outputs["Result"]

    def _mix(self, n, l, fac, a, b, typ="RGBA", blend="MIX"):
        m = n.new("ShaderNodeMix")
        m.data_type = typ
        if typ == "RGBA":
            m.blend_type = blend
        t = "RGBA" if typ == "RGBA" else "VALUE"
        ia = next(s for s in m.inputs if s.name == "A" and s.type == t)
        ib = next(s for s in m.inputs if s.name == "B" and s.type == t)
        fs = next(s for s in m.inputs if s.name == "Factor" and s.type == "VALUE")
        self._entree(l, fs, fac)
        self._entree(l, ia, a)
        self._entree(l, ib, b)
        return next(s for s in m.outputs if s.type == t)

    def _coords(self, n, l, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
        tc = n.new("ShaderNodeTexCoord")
        if scale == (1.0, 1.0, 1.0) and rot == (0.0, 0.0, 0.0):
            return tc.outputs["Object"]
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        mp.inputs["Rotation"].default_value = rot
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def _bruit(self, n, l, vec, echelle, detail=4.0, rugo=0.55):
        nz = n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def _aretes(self, n, l, rayon=0.0006, seuil=(0.985, 0.90)):
        bv = n.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = rayon
        geo = n.new("ShaderNodeNewGeometry")
        dot = n.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        l.new(bv.outputs["Normal"], dot.inputs[0])
        l.new(geo.outputs["True Normal"], dot.inputs[1])
        return self._plage(n, l, dot.outputs["Value"], seuil[0], seuil[1], 0.0, 1.0)

    def _ao(self, n, l, distance=0.004, mini=0.56):
        ao = n.new("ShaderNodeAmbientOcclusion")
        ao.only_local = True
        ao.samples = 16
        ao.inputs["Distance"].default_value = distance
        return self._plage(n, l, ao.outputs["AO"], 0.0, 1.0, mini, 1.0)

    def _bosse(self, n, l, hauteur, force, distance):
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = distance
        l.new(hauteur, bp.inputs["Height"])
        return bp.outputs["Normal"]

    def mat_metal_brosse(self, cle, base, clair, arete, ombre, metal=0.82, rug0=0.33, rug1=0.42,
                         scale=(900.0, 16.0, 900.0), forge_scale=55.0, forge_mix=0.30):
        m, n, l, b = self.B["nouveau_mat"](f"{self.id}_{cle}")
        m.diffuse_color = self.lin(base)
        vb = self._coords(n, l, scale=scale)
        v = self._coords(n, l)
        brosse = self._bruit(n, l, vb, 1.3, 5.0, 0.56)
        forge = self._bruit(n, l, v, forge_scale, 4.0, 0.6)
        ao = self._ao(n, l, 0.0042, 0.56)
        ar = self._op(n, l, "MULTIPLY", self._aretes(n, l, 0.0006), 0.80, clamp=True)
        c = self._mix(n, l, self._plage(n, l, brosse, 0.30, 0.70, 0.0, 1.0), self.lin(base), self.lin(clair))
        if forge_mix > 0:
            c = self._mix(n, l, self._plage(n, l, forge, 0.32, 0.68, 0.0, forge_mix), c, self.lin(ombre))
        c = self._mix(n, l, 1.0, c, ao, blend="MULTIPLY")
        c = self._mix(n, l, ar, c, self.lin(arete))
        l.new(c, b.inputs["Base Color"])
        l.new(self._mix(n, l, ar, metal, min(0.96, metal + 0.14), typ="FLOAT"), b.inputs["Metallic"])
        rug = self._plage(n, l, brosse, 0.28, 0.72, rug0, rug1)
        l.new(self._mix(n, l, ar, rug, max(0.26, rug0 - 0.06), typ="FLOAT"), b.inputs["Roughness"])
        l.new(self._bosse(n, l, brosse, 0.045, 0.00010), b.inputs["Normal"])
        self.MAT[cle] = m
        return m

    def mat_ceramique(self, cle, base, arete, ombre, rug0=0.38, rug1=0.47, motif="bruit", metal=0.14):
        """Céramique/alliage perlé ou peint satiné (propre, lisible, haut contraste sous Roblox)."""
        m, n, l, b = self.B["nouveau_mat"](f"{self.id}_{cle}")
        m.diffuse_color = self.lin(base)
        v = self._coords(n, l)
        nz = self._bruit(n, l, v, 240.0, 4.0)
        ao = self._ao(n, l, 0.0045, 0.58)
        ar = self._op(n, l, "MULTIPLY", self._aretes(n, l, 0.00065), 0.78, clamp=True)
        c = self._mix(n, l, self._plage(n, l, nz, 0.30, 0.70, 0.0, 0.32), self.lin(base), self.lin(ombre))
        if motif == "veine":
            wv = n.new("ShaderNodeTexWave")
            wv.wave_type = "BANDS"
            wv.inputs["Scale"].default_value = 42.0
            wv.inputs["Distortion"].default_value = 5.5
            wv.inputs["Detail"].default_value = 3.0
            l.new(v, wv.inputs["Vector"])
            c = self._mix(n, l, self._plage(n, l, wv.outputs["Fac"], 0.65, 0.92, 0.0, 0.42), c, self.lin(arete))
        c = self._mix(n, l, 1.0, c, ao, blend="MULTIPLY")
        c = self._mix(n, l, ar, c, self.lin(arete))
        l.new(c, b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = metal
        l.new(self._plage(n, l, nz, 0.30, 0.70, rug0, rug1), b.inputs["Roughness"])
        l.new(self._bosse(n, l, nz, 0.04, 0.00009), b.inputs["Normal"])
        self.MAT[cle] = m
        return m

    def mat_grip_motif(self, cle, base, arete, ombre, motif="losange"):
        """Grip haute définition : 'losange' | 'hexa' | 'carbone' | 'bois' | 'stries'."""
        m, n, l, b = self.B["nouveau_mat"](f"{self.id}_{cle}")
        m.diffuse_color = self.lin(base)
        v = self._coords(n, l)
        if motif == "hexa":
            vo = n.new("ShaderNodeTexVoronoi")
            vo.feature = "DISTANCE_TO_EDGE"
            vo.inputs["Scale"].default_value = 320.0
            vo.inputs["Randomness"].default_value = 0.12
            l.new(v, vo.inputs["Vector"])
            h = self._plage(n, l, vo.outputs["Distance"], 0.04, 0.22, 0.0, 1.0)
        elif motif == "carbone":
            v1 = self._coords(n, l, rot=(math.radians(45.0), 0.0, 0.0))
            v2 = self._coords(n, l, rot=(math.radians(-45.0), 0.0, 0.0))
            w1 = n.new("ShaderNodeTexWave")
            w1.wave_type = "BANDS"
            w1.inputs["Scale"].default_value = 220.0
            l.new(v1, w1.inputs["Vector"])
            w2 = n.new("ShaderNodeTexWave")
            w2.wave_type = "BANDS"
            w2.inputs["Scale"].default_value = 220.0
            l.new(v2, w2.inputs["Vector"])
            h = self._op(n, l, "MULTIPLY", w1.outputs["Fac"], w2.outputs["Fac"])
        elif motif == "bois":
            vb = self._coords(n, l, rot=(-0.14, 0.0, 0.0))
            wv = n.new("ShaderNodeTexWave")
            wv.wave_type = "BANDS"
            wv.inputs["Scale"].default_value = 130.0
            wv.inputs["Distortion"].default_value = 3.2
            wv.inputs["Detail"].default_value = 3.0
            l.new(vb, wv.inputs["Vector"])
            h = self._plage(n, l, wv.outputs["Fac"], 0.15, 0.85, 0.0, 1.0)
        elif motif == "stries":
            vs = self._coords(n, l, rot=(math.radians(15.0), 0.0, 0.0))
            wv = n.new("ShaderNodeTexWave")
            wv.wave_type = "BANDS"
            try:
                wv.bands_direction = "Z"
            except Exception:
                pass
            wv.inputs["Scale"].default_value = 140.0
            l.new(vs, wv.inputs["Vector"])
            h = self._plage(n, l, wv.outputs["Fac"], 0.2, 0.8, 0.0, 1.0)
        else:
            v1 = self._coords(n, l, rot=(math.radians(38.0), 0.0, 0.0))
            v2 = self._coords(n, l, rot=(math.radians(-52.0), 0.0, 0.0))
            w1 = n.new("ShaderNodeTexWave")
            w1.wave_type = "BANDS"
            w1.wave_profile = "SAW"
            w1.inputs["Scale"].default_value = 185.0
            l.new(v1, w1.inputs["Vector"])
            w2 = n.new("ShaderNodeTexWave")
            w2.wave_type = "BANDS"
            w2.wave_profile = "SAW"
            w2.inputs["Scale"].default_value = 185.0
            l.new(v2, w2.inputs["Vector"])
            p1 = self._op(n, l, "PINGPONG", w1.outputs["Fac"], 0.5)
            p2 = self._op(n, l, "PINGPONG", w2.outputs["Fac"], 0.5)
            h = self._plage(n, l, self._op(n, l, "MINIMUM", p1, p2), 0.0, 0.5, 0.0, 1.0)

        ao = self._ao(n, l, 0.004, 0.58)
        ar = self._op(n, l, "MULTIPLY", self._aretes(n, l, 0.0008), 0.72, clamp=True)
        c = self._mix(n, l, h, self.lin(ombre), self.lin(base))
        c = self._mix(n, l, 1.0, c, ao, blend="MULTIPLY")
        c = self._mix(n, l, ar, c, self.lin(arete))
        l.new(c, b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = 0.14 if motif == "carbone" else 0.0
        l.new(self._mix(n, l, h, 0.72, 0.52, typ="FLOAT"), b.inputs["Roughness"])
        l.new(self._bosse(n, l, h, 0.36, 0.00038), b.inputs["Normal"])
        self.MAT[cle] = m
        return m

    def mat_metal_simple(self, cle, couleur, rug=0.36):
        m, n, l, b = self.B["nouveau_mat"](f"{self.id}_{cle}")
        m.diffuse_color = self.lin(couleur)
        v = self._coords(n, l)
        ao = self._ao(n, l, 0.002, 0.68)
        l.new(self._mix(n, l, 1.0, self.lin(couleur), ao, blend="MULTIPLY"), b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = 1.0
        l.new(self._plage(n, l, self._bruit(n, l, v, 650.0, 3.0), 0.3, 0.7, rug - 0.03, rug + 0.04),
              b.inputs["Roughness"])
        self.MAT[cle] = m
        return m

    def mat_lueur(self, couleur, force=3.8):
        m, n, l, b = self.B["nouveau_mat"](f"{self.id}_Lueur")
        c = self.lin(couleur)
        m.diffuse_color = c
        b.inputs["Base Color"].default_value = c
        b.inputs["Metallic"].default_value = 0.0
        b.inputs["Roughness"].default_value = 0.2
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = force
        self.MAT["Lueur"] = m
        return m

    def mats_cartouches(self):
        self.mat_metal_simple("Laiton", (214, 172, 86), 0.35)
        self.mat_metal_simple("Amorce", (188, 186, 182), 0.35)
        self.mat_metal_simple("Cuivre", (204, 124, 84), 0.37)

    # --------------------------------------------------------------- GÉOMÉTRIE
    def obj_bm(self, nom, bm):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nom, me)
        self.COLL.objects.link(o)
        return o

    def piece(self, nom, construire, groupe, mats, biseau=0.0, segs=1, angle=32, lisse=True, angle_lisse=38):
        bm = bmesh.new()
        construire(bm)
        o = self.obj_bm(nom, bm)
        for m in mats:
            o.data.materials.append(self.MAT[m])
        me = o.data
        try:
            if lisse:
                me.shade_smooth()
                me.set_sharpness_by_angle(angle=math.radians(angle_lisse))
            else:
                me.shade_flat()
        except Exception:
            for p in me.polygons:
                p.use_smooth = lisse
        o["biseau"] = (biseau, segs, angle)
        self.PIECES.append((o, groupe))
        return o

    def couper(self, o, construire, idx=0):
        bm = bmesh.new()
        construire(bm)
        for f in bm.faces:
            f.material_index = idx
        c = self.obj_bm(o.name + "_coupe", bm)
        for m in o.data.materials:
            c.data.materials.append(m)
        c.display_type = "WIRE"
        c.hide_render = True
        md = o.modifiers.new("Coupe", "BOOLEAN")
        md.operation = "DIFFERENCE"
        try:
            md.solver = "EXACT"
        except TypeError:
            pass
        try:
            md.use_self = True
        except Exception:
            pass
        try:
            md.material_mode = "INDEX"
        except Exception:
            pass
        md.object = c
        if self.EN_DIRECT:
            c.hide_set(True)
        self.COUPEURS.append(c)

    # --------------------------------------------------------------- PIÈCES MÉCANIQUES COMMUNES
    def ajouter_grue_et_cartouches(self, mat_grue="Primary", mat_axe="Trim", mat_tige="Trim"):
        def _grue(bm):
            bm_prisme(bm, grue_poly(), Y_GRUE0, Y_GRUE1, axe="Y")
            bm_cyl(bm, 0.0042, Y_GRUE0, Y_GRUE1, AG, seg=12, axe="Y")

        self.piece("Grue_Bras", _grue, "Grue", [mat_grue], biseau=0.00035, segs=1, angle=35)
        self.piece("Grue_Axe", lambda bm: bm_cyl(bm, 0.0026, Y_GRUE0 - 0.0008, Y_GRUE0 + 0.0005, AG, seg=10, axe="Y"),
                   "Grue", [mat_axe], lisse=True)

        def _tige(bm):
            bm_cyl(bm, 0.0026, -0.0790, CY0 + 0.002, (0.0, ZC), seg=10, axe="Y")
            bm_cyl(bm, 0.0033, -0.0860, -0.0785, (0.0, ZC), seg=8, axe="Y", rot=math.radians(22.5))
            bm_cyl(bm, 0.0016, -0.0878, -0.0858, (0.0, ZC), seg=8, axe="Y", r2=0.0033, rot=math.radians(22.5))

        def _etoile(bm):
            pts = [trig(30.0 * i, 0.0076 if i % 2 == 0 else 0.0112) for i in range(12)]
            bm_prisme(bm, pts, CY1 - 0.0003, CY1 + 0.0005, axe="Y")
            bm_cyl(bm, 0.0030, CY1 + 0.0004, CY1 + 0.0009, (0.0, ZC), seg=10, axe="Y")

        self.piece("Barillet_Tige", _tige, "Barillet", [mat_tige], biseau=0.00025, segs=1, angle=32)
        self.piece("Barillet_Etoile", _etoile, "Barillet", [mat_tige], biseau=0.0002, segs=1, angle=32)

        self.piece("Culots", lambda bm: [bm_cyl(bm, 0.0050, CY1 - 0.0006, CY1 + 0.0007, trig(60.0 * k, OFF_CH), seg=8, axe="Y")
                                         for k in range(6)], "Barillet_Cartouches", ["Laiton"], biseau=0.0002, segs=1, angle=40)
        self.piece("Amorces", lambda bm: [bm_cyl(bm, 0.0017, CY1 + 0.0005, CY1 + 0.0010, trig(60.0 * k, OFF_CH), seg=8, axe="Y")
                                          for k in range(6)], "Barillet_Cartouches", ["Amorce"], lisse=False)
        self.piece("Balles", lambda bm: [bm_cyl(bm, 0.0015, CY0 + 0.0026, CY0 + 0.0080, trig(60.0 * k, OFF_CH), seg=8, axe="Y", r2=0.0042)
                                         for k in range(6)], "Barillet_Cartouches", ["Cuivre"], angle_lisse=50)

        canon_ar = self.piece("Canon_Arriere", lambda bm: bm_cyl(bm, 0.0062, -0.0530, -0.0424, (0.0, ZB), seg=12, axe="Y"),
                              "Corps_Canon", ["Dark"], biseau=0.00025, segs=1, angle=40)
        self.couper(canon_ar, lambda bm: bm_cyl(bm, 0.0044, -0.0445, -0.0400, (0.0, ZB), seg=10, axe="Y"))

    def ajouter_mire_ads(self, mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary",
                         style_hausse="aile", z_top_av=ZM_HAUT - 0.0022):
        """Hausse + guidon garantis 100% centrés en ADS avec 3 points lumineux dégagés."""
        zh = TOP - 0.0006
        if style_hausse == "carre":
            h_ar = [(-0.0074, zh), (0.0074, zh), (0.0074, 0.0958), (0.0060, 0.0972), (0.0021, 0.0972),
                    (0.0021, Z_CRAN), (-0.0021, Z_CRAN), (-0.0021, 0.0972), (-0.0060, 0.0972), (-0.0074, 0.0958)]
            h_av = [(-0.0070, zh), (0.0070, zh), (0.0070, 0.0890), (0.0058, 0.0902), (0.0021, 0.0902),
                    (0.0021, 0.0870), (-0.0021, 0.0870), (-0.0021, 0.0902), (-0.0058, 0.0902), (-0.0070, 0.0890)]
        elif style_hausse == "pointu":
            h_ar = [(-0.0088, zh), (0.0088, zh), (0.0106, 0.0942), (0.0058, 0.0978), (0.0021, 0.0968),
                    (0.0021, Z_CRAN), (-0.0021, Z_CRAN), (-0.0021, 0.0968), (-0.0058, 0.0978), (-0.0106, 0.0942)]
            h_av = [(-0.0072, zh), (0.0072, zh), (0.0082, 0.0888), (0.0050, 0.0906), (0.0021, 0.0900),
                    (0.0021, 0.0870), (-0.0021, 0.0870), (-0.0021, 0.0900), (-0.0050, 0.0906), (-0.0082, 0.0888)]
        else:
            h_ar = [(-0.0084, zh), (0.0084, zh), (0.0096, 0.0932), (0.0066, 0.0970), (0.0021, 0.0970),
                    (0.0021, Z_CRAN), (-0.0021, Z_CRAN), (-0.0021, 0.0970), (-0.0066, 0.0970), (-0.0096, 0.0932)]
            h_av = [(-0.0074, zh), (0.0074, zh), (0.0080, 0.0890), (0.0058, 0.0908), (0.0021, 0.0908),
                    (0.0021, 0.0870), (-0.0021, 0.0870), (-0.0021, 0.0908), (-0.0058, 0.0908), (-0.0080, 0.0890)]

        self.piece("Hausse", lambda bm: bm_loft(bm, [
            [(x, Y_VISEE, z) for x, z in h_ar],
            [(x, 0.0025, z) for x, z in h_av],
        ]), "Corps_Carcasse", [mat_hausse], biseau=0.0003, segs=1, angle=32)

        self.piece("Hausse_Lueur", lambda bm: [
            bm_boite(bm, (sx * 0.0044 - 0.00085, Y_VISEE - 0.0002, Z_POINTS - 0.00085),
                         (sx * 0.0044 + 0.00085, Y_VISEE + 0.00045, Z_POINTS + 0.00085))
            for sx in (1, -1)
        ], "Corps_Lueur", ["Lueur"], lisse=False)

        gb = [(-0.0054, z_top_av - 0.0014), (0.0054, z_top_av - 0.0014), (0.0054, 0.0825),
              (0.0036, 0.0846), (-0.0036, 0.0846), (-0.0054, 0.0825)]
        self.piece("Guidon_Base", lambda bm: bm_loft(bm, [
            [(x, -0.2040, z) for x, z in gb],
            [(x, -0.2225, z) for x, z in gb],
            [(x, -0.2280, z if z < z_top_av else z_top_av + (z - z_top_av) * 0.25) for x, z in gb],
        ]), "Corps_Canon", [mat_guidon_base], biseau=0.0003, segs=1, angle=32)

        self.piece("Guidon_Lame", lambda bm: bm_prisme(
            bm, [(-0.2070, 0.0840), (-0.2070, Z_GUIDON), (-0.2200, Z_GUIDON),
                 (-0.2240, 0.0908), (-0.2240, 0.0840)], -0.0015, 0.0015),
                   "Corps_Canon", [mat_guidon], biseau=0.00025, segs=1, angle=32)

        self.piece("Guidon_Lueur", lambda bm: bm_boite(
            bm, (-0.0010, -0.2208, Z_POINTS - 0.0009), (0.0010, -0.2066, Z_POINTS + 0.0009)),
                   "Corps_Lueur", ["Lueur"], lisse=False)

    def couper_carcasse_standard(self, carc):
        """Perce les logements mécaniques garantis sans collision dans la carcasse."""
        self.couper(carc, lambda bm: (
            bm_boite(bm, (-0.030, -0.0428, FEN_BAS), (0.030, 0.0064, STRAP)),
            bm_prisme(bm, grue_logement(), -0.0555, -0.0422, axe="Y"),
            bm_cyl(bm, 0.0046, -0.0555, -0.0422, AG, seg=12, axe="Y"),
            bm_boite(bm, (AG[0], -0.0555, AG[1]), (DEMI + 0.003, -0.0422, AG[1] + 0.0045)),
            bm_prisme(bm, [(-0.0042, 0.0420), (0.030, 0.0420), (0.030, 0.0545),
                           (0.0075, 0.0545), (0.0045, 0.0520), (-0.0042, 0.0520)],
                      -0.0560, -0.0470, axe="Y"),
            bm_boite(bm, (-0.0052, 0.0110, 0.0360), (0.0052, 0.0600, 0.1100)),
            bm_boite(bm, (-0.0036, -0.0155, -0.001), (0.0036, 0.0030, 0.0215)),
            bm_cyl(bm, 0.0012, 0.0052, 0.0095, (0.0, ZB), seg=8, axe="Y"),
        ), idx=0)

    def construire_barillet(self, style="standard", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark",
                            lueur_style="barre"):
        """Construit un barillet 6 coups percé + 6 cellules lumineuses Barillet_Lueur."""
        def sec_bar(y, cannele, r_ext=R_CYL):
            pts = []
            for k in range(6):
                f = 30.0 + 60.0 * k
                rf = R_FL if cannele else r_ext
                if style == "hex":
                    for a, r in ((f - 14.0, r_ext), (f - 4.0, rf), (f + 4.0, rf), (f + 14.0, r_ext),
                                 (f + 30.0, r_ext + 0.0002)):
                        pts.append((trig(a, r)[0], y, trig(a, r)[1]))
                else:
                    for a, r in ((f - 13.0, r_ext), (f - 5.5, rf), (f + 5.5, rf), (f + 13.0, r_ext),
                                 (f + 30.0, r_ext)):
                        pts.append((trig(a, r)[0], y, trig(a, r)[1]))
            return pts

        def _bar(bm):
            if style == "ouvert":
                bm_loft(bm, [
                    sec_bar(CY1, False, R_CYL - 0.0006),
                    sec_bar(CY1 - 0.0024, False, R_CYL),
                    sec_bar(CY1 - 0.0105, False, R_CYL),
                    sec_bar(CY1 - 0.0135, True, R_CYL),
                    sec_bar(CY0 + 0.0018, True, R_CYL),
                    sec_bar(CY0, True, R_CYL - 0.0010),
                ])
            else:
                bm_loft(bm, [
                    sec_bar(CY1, False, R_CYL - 0.0006),
                    sec_bar(CY1 - 0.0020, False, R_CYL),
                    sec_bar(CY1 - 0.0095, False, R_CYL),
                    sec_bar(CY1 - 0.0125, True, R_CYL),
                    sec_bar(CY0 + 0.0065, True, R_CYL),
                    sec_bar(CY0 + 0.0038, False, R_CYL),
                    sec_bar(CY0, False, R_CYL - 0.0012),
                ])
            for f in bm.faces:
                if len(f.verts) == 4:
                    rs = [math.hypot(v.co.x, v.co.z - ZC) for v in f.verts]
                    ys = [v.co.y for v in f.verts]
                    if min(rs) < R_CYL - 0.0008 and max(ys) < CY1 - 0.008 and min(ys) > CY0 + 0.002:
                        f.material_index = 2
                    elif max(ys) > CY1 - 0.0032 or (style != "ouvert" and min(ys) < CY0 + 0.0045):
                        f.material_index = 1

        def _encoche(bm, a_deg):
            M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(math.radians(a_deg), 4, "Y")
            bm_boite(bm, (-0.0012, CY1 - 0.0075, R_CYL - 0.0010), (0.0012, CY1 - 0.0040, R_CYL + 0.003), xform=M)

        bar = self.piece("Barillet", _bar, "Barillet", [mat_corps, mat_collier, mat_fond],
                         biseau=0.00035, segs=1, angle=32)
        self.couper(bar, lambda bm: [bm_cyl(bm, R_CH, CY0 - 0.003, CY1 + 0.003, trig(60.0 * k, OFF_CH), seg=10, axe="Y")
                                     for k in range(6)], idx=2)
        self.couper(bar, lambda bm: [_encoche(bm, 30.0 + 60.0 * k) for k in range(6)], idx=1)

        def _bl(bm):
            for k in range(6):
                a = math.radians(30.0 + 60.0 * k)
                M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(a, 4, "Y")
                if lueur_style == "double":
                    bm_boite(bm, (-0.0011, CY0 + 0.0080, R_FL - 0.0001), (0.0011, CY0 + 0.0175, R_FL + 0.0014), xform=M)
                    bm_boite(bm, (-0.0011, CY0 + 0.0215, R_FL - 0.0001), (0.0011, CY1 - 0.0150, R_FL + 0.0014), xform=M)
                elif lueur_style == "diamant":
                    pts = [(0.0, CY0 + 0.0085), (0.0018, YC - 0.0020), (0.0, CY1 - 0.0140), (-0.0018, YC - 0.0020)]
                    vs0 = [bm.verts.new(M @ Vector((x, y, R_FL - 0.0002))) for (x, y) in pts]
                    vs1 = [bm.verts.new(M @ Vector((x, y, R_FL + 0.0015))) for (x, y) in pts]
                    bm.faces.new(vs0)
                    bm.faces.new(list(reversed(vs1)))
                    for i in range(4):
                        j = (i + 1) % 4
                        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
                else:
                    bm_boite(bm, (-0.0012, CY0 + 0.0090, R_FL - 0.0001), (0.0012, CY1 - 0.0150, R_FL + 0.0014), xform=M)

        self.piece("Barillet_Lueur_Bars", _bl, "Barillet_Lueur", ["Lueur"], lisse=False)
        return bar

    # --------------------------------------------------------------- POSE CINÉTIQUE DE CONTRÔLE
    def poser_kinetique(self, objs, flare_deg=36.0, gliss_y=0.0095, gliss_z=0.0022, ecart_x=0.0018):
        """Ouvre les ailes/volets Corps_Mobile_G/D et recule Corps_Glissiere pour vérifier zéro collision."""
        sauve = {o.name: o.matrix_world.copy() for o in objs.values()}
        rad = math.radians(flare_deg)
        if "Marqueur_AxeMobile_G" in objs:
            hg = self.B["pos"](objs["Marqueur_AxeMobile_G"])
            mg = Matrix.Translation((ecart_x, 0.0, 0.0)) @ Matrix.Translation(hg) @ Matrix.Rotation(-rad, 4, "Y") @ Matrix.Translation(-hg)
            for nom in ("Corps_Mobile_G", "Corps_Mobile_Lueur_G"):
                if nom in objs:
                    objs[nom].matrix_world = mg @ objs[nom].matrix_world
        if "Marqueur_AxeMobile_D" in objs:
            hd = self.B["pos"](objs["Marqueur_AxeMobile_D"])
            md = Matrix.Translation((-ecart_x, 0.0, 0.0)) @ Matrix.Translation(hd) @ Matrix.Rotation(rad, 4, "Y") @ Matrix.Translation(-hd)
            for nom in ("Corps_Mobile_D", "Corps_Mobile_Lueur_D"):
                if nom in objs:
                    objs[nom].matrix_world = md @ objs[nom].matrix_world
        mt = Matrix.Translation((0.0, gliss_y, gliss_z))
        for nom in ("Corps_Glissiere", "Corps_Glissiere_Lueur"):
            if nom in objs:
                objs[nom].matrix_world = mt @ objs[nom].matrix_world

        def remettre():
            for o in objs.values():
                if o.name in sauve:
                    o.matrix_world = sauve[o.name]
        return remettre

    # --------------------------------------------------------------- FINALISATION & EXPORT
    def _ctx(self, **kw):
        base = dict(scene=self.SCENE, view_layer=self.VL)
        win = bpy.context.window
        if win is not None:
            base["window"] = win
            base["screen"] = win.screen
        base.update(kw)
        return bpy.context.temp_override(**base)

    def figer_et_marquer(self, axe_mobile=(0.0110, -0.1300, 0.0725)):
        for o, g in self.PIECES:
            b, s, a = o["biseau"]
            if b > 0:
                m = o.modifiers.new("Biseau", "BEVEL")
                m.width = b
                m.segments = int(s)
                m.limit_method = "ANGLE"
                m.angle_limit = math.radians(a)
                m.use_clamp_overlap = True
                try:
                    m.harden_normals = True
                except Exception:
                    pass
            if b > 0 or any(md.type == "BOOLEAN" for md in o.modifiers):
                w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
                w.keep_sharp = True
                w.weight = 50
            t = o.modifiers.new("Tri", "TRIANGULATE")
            t.min_vertices = 4
            try:
                t.keep_custom_normals = True
            except Exception:
                pass
        self.VL.update()
        deps = bpy.context.evaluated_depsgraph_get()
        groupes = {}
        for o, g in self.PIECES:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
            n = bpy.data.objects.new(g, me)
            self.COLL.objects.link(n)
            groupes.setdefault(g, []).append(n)
        for o, g in self.PIECES:
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.meshes.remove(me)
        for c in self.COUPEURS:
            me = c.data
            bpy.data.objects.remove(c, do_unlink=True)
            bpy.data.meshes.remove(me)
        for g, liste in groupes.items():
            if len(liste) > 1:
                with self._ctx(active_object=liste[0], object=liste[0], selected_objects=liste, selected_editable_objects=liste):
                    bpy.ops.object.join()
            j = liste[0]
            j.name = g
            j.data.name = g

        # 8 repères standards du contrat
        self.B["marqueur"]("Prise", tuple(PRISE))
        self.B["marqueur"]("Haut", (0.0, PRISE.y, 0.106))
        self.B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
        self.B["marqueur"]("Centre", (0.0, YC, ZC))
        self.B["marqueur"]("Visee", (0.0, Y_VISEE, VISEE_Z))
        self.B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
        self.B["marqueur"]("AxeDetente", tuple(AXE_DET))
        self.B["marqueur"]("AxeGrue", tuple(AXE_GRUE))
        # 2 repères cinétiques (charnières des volets/ailes mobiles gauche +X et droite -X)
        ax, ay, az = axe_mobile
        self.B["marqueur"]("AxeMobile_G", (abs(ax), ay, az))
        self.B["marqueur"]("AxeMobile_D", (-abs(ax), ay, az))
        return self.B["objets"]()

    def livrer(self, objs, meta, rendus_rapides=True):
        err = self.B["verifier"](objs)
        self.B["compter"](objs)
        if self.EN_DIRECT:
            self.B["montrer"]()
            return err
        if err:
            raise RuntimeError(f"[{self.id}] Vérification échouée : " + "; ".join(err))
        os.makedirs(self.REN, exist_ok=True)
        pbr = {k: o for k, o in objs.items() if o.type == "MESH" and not k.startswith("Marqueur") and k not in LUEURS}
        self.B["uv_atlas"](pbr, angle=55, marge=0.004)
        lueurs = {k: objs[k] for k in LUEURS if k in objs}
        if lueurs:
            self.B["uv_atlas"](lueurs, angle=66, marge=0.01)
        self.B["CS"]["cuire"](objs, self.D, self.id, res=1024, cibles=list(pbr.values()))
        m_cuit = self.B["CS"]["mat_cuit"]("SKR_Cuit_" + self.id, self.D, self.id)
        for o in pbr.values():
            o.data.materials.clear()
            o.data.materials.append(m_cuit)
        err_uv = self.B["verifier"](objs, uv=True)
        t = self.B["compter"](objs, afficher=False)
        lignes = [f"Sheriff RARE Tier 3 « {self.id} » — triangles par pièce"]
        for k, n in sorted(t.items(), key=lambda kv: -kv[1]):
            lignes.append(f"   {k:<26s} {n:6d}")
        lignes.append(f"   {'TOTAL':<26s} {sum(t.values()):6d}  (budget 4000-8500)")
        lignes.append(f"\nVERIFICATION : {len(err_uv)} erreur(s), {sum(t.values())} triangles")
        with open(os.path.join(self.D, "triangles.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n")

        # 5 rendus de contrôle (FPS hanche, ADS, vitrine fermé, recharge 80°, cinétique ouvert 32° + glissière)
        ech_jeu = 28 if rendus_rapides else 64
        ech_vit = 44 if rendus_rapides else 96
        self.B["rendu_jeu"](objs, os.path.join(self.REN, "vue_jeu.png"), mode="hanche", echantillons=ech_jeu)
        self.B["rendu_jeu"](objs, os.path.join(self.REN, "vue_ads.png"), mode="ads", echantillons=ech_jeu)
        self.B["rendu_vitrine"](objs, self.REN, plans=("hero",), echantillons=ech_vit)

        G = {"__name__": "studio"}
        exec(compile(open(self.B["STUDIO"], encoding="utf-8").read(), self.B["STUDIO"], "exec"), G)
        arme = [o for k, o in objs.items() if o.type == "MESH" and not k.startswith("Marqueur")]

        # Contrôle ouverture barillet 80°
        rem_ouv = self.B["poser"](objs, chien=0.42, ouverture=math.radians(80))
        G["studio"](cibles=[o.name for o in arme], ambiance="doux")
        G["rendre"](self.REN, plans=["hero"], echantillons=20, prefixe="meca_ouvert", resolution=(1280, 720))
        G["demonter"]()
        rem_ouv()

        # Contrôle cinétique : ailes ouvertes à 36° + écartement + glissière reculée 9,5 mm
        rem_ch = self.B["poser"](objs, chien=0.42)
        rem_kin = self.poser_kinetique(objs)
        G["studio"](cibles=[o.name for o in arme], ambiance="studio")
        G["rendre"](self.REN, plans=["hero"], echantillons=28, prefixe="meca_kinetique", resolution=(1280, 720))
        G["demonter"]()
        rem_kin()
        rem_ch()

        self.B["exporter_fbx"](objs, os.path.join(self.D, f"Sheriff_{self.id}.fbx"))
        fiche = {
            "id": self.id, "nom": self.nom, "prix": 1000, "niveau": 1, "famille": self.id,
            "profil": "Rare", "finisher": "Rare", "couteauBase": True, "rarete": "RARE",
            "modele": "SheriffMesh_" + self.id,
            "corps": list(meta["corps"]), "matCorps": meta.get("matCorps", "Metal"),
            "crosse": list(meta["crosse"]), "matCrosse": meta.get("matCrosse", "SmoothPlastic"),
            "detail": list(meta["detail"]), "accent": list(meta["lueur"]),
            "lueurs": [k for k in LUEURS if k in objs], "couleurLueur": list(meta["lueur"]),
            "textures": {
                "couleur": f"{self.id}_Couleur.png", "metal": f"{self.id}_Metal.png",
                "rugosite": f"{self.id}_Rugosite.png", "normale": f"{self.id}_Normale.png",
            },
        }
        with open(os.path.join(self.D, "fiche.json"), "w", encoding="utf-8") as f:
            json.dump(fiche, f, indent=2, ensure_ascii=False)
        print(f"TERMINE : {self.id} ({sum(t.values())} tris)")
        return err_uv


# =================================================================== PRIMITIVES BMESH
def bm_prisme(bm, pts, a0, a1, axe="X"):
    if a0 > a1:
        a0, a1 = a1, a0

    def P3(u, v, w):
        return Vector((w, u, v)) if axe == "X" else Vector((u, w, v)) if axe == "Y" else Vector((u, v, w))
    vs0 = [bm.verts.new(P3(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P3(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0, vs1


def bm_loft(bm, sections):
    anneaux = [[bm.verts.new(Vector(p)) for p in s] for s in sections]
    k = len(anneaux[0])
    for r0, r1 in zip(anneaux, anneaux[1:]):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(anneaux[0])))
    bm.faces.new(anneaux[-1])
    return anneaux


def bm_boite(bm, mini, maxi, xform=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (xform @ co) if xform else co
    return r["verts"]


def bm_cyl(bm, r1, y0, y1, centre, seg=12, axe="Y", rot=0.0, r2=None):
    if r2 is None:
        r2 = r1
    L = abs(y1 - y0)
    mid = (y0 + y1) / 2.0
    if y1 < y0:
        r1, r2 = r2, r1
    if axe == "Y":
        M = Matrix.Translation((centre[0], mid, centre[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    elif axe == "X":
        M = Matrix.Translation((mid, centre[0], centre[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    else:
        M = Matrix.Translation((centre[0], centre[1], mid)) @ Matrix.Rotation(rot, 4, "Z")
    return bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2,
                                 depth=L, matrix=M)["verts"]


def bm_vis_hex(bm, sx, x_surf, y, z, r=0.0016, h=0.0005):
    bm_cyl(bm, r, sx * (x_surf - 0.0003), sx * (x_surf + h), (y, z), seg=6, axe="X")


def sec8(y, w, zb, zt, cb, ct):
    return [Vector(p) for p in (
        (w, y, zb + cb), (w, y, zt - ct), (w - ct, y, zt), (-(w - ct), y, zt),
        (-w, y, zt - ct), (-w, y, zb + cb), (-(w - cb), y, zb), (w - cb, y, zb)
    )]


def octogone(a, y, zc=ZB):
    R = a / math.cos(math.radians(22.5))
    return [Vector((R * math.sin(math.radians(22.5 + 45 * k)), y, zc + R * math.cos(math.radians(22.5 + 45 * k))))
            for k in range(8)]


def trig(a_deg, r, zc=ZC):
    t = math.radians(a_deg)
    return r * math.sin(t), zc + r * math.cos(t)


def grue_poly():
    ax, az = AG
    rt, rtube = 0.0300, 0.0042
    xr, xl = -DEMI, DEMI
    pts = []
    for i in range(11):
        x = xr + (xl - xr) * i / 10.0
        pts.append((x, az + math.sqrt(max(0.0, rt * rt - (x - ax) ** 2))))
    pts.append((xl, az + 0.0038))
    for k in range(5):
        a = math.radians(80.0 + 20.0 * k)
        pts.append((ax + rtube * math.cos(a), az + rtube * math.sin(a)))
    pts.append((xr, 0.0250))
    return pts


def grue_logement():
    ax, az = AG
    rt, rtube = 0.0306, 0.0046
    xr, xl = -DEMI - 0.002, DEMI + 0.002
    pts = []
    for i in range(11):
        x = xr + (xl - xr) * i / 10.0
        pts.append((x, az + math.sqrt(max(0.0, rt * rt - (x - ax) ** 2))))
    pts.append((xl, az + 0.0044))
    for k in range(5):
        a = math.radians(80.0 + 20.0 * k)
        pts.append((ax + rtube * math.cos(a), az + rtube * math.sin(a)))
    pts.append((xr, 0.0242))
    return pts
