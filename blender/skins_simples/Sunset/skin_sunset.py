"""Skin simple SUNSET : titane anodise, degrade de chauffe or -> cuivre -> magenta -> violet le long de l'arme.
En direct : apercu dans la scene Skin_Sunset. En headless : bake + rendus.
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P skin_sunset.py
"""
import os, json, bpy
P = r"C:\Users\User\Documents\SixShots\blender\skins_simples\commun_skin.py"
C = {"__name__": "commun_skin"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
ID = "Sunset"
D = r"C:\Users\User\Documents\SixShots\blender\skins_simples\Sunset"
srgb = C["srgb"]

# ---- palette (sRGB 0-255), un peu sur-saturee pour Roblox
OR = (255, 188, 52)
CUIVRE = (244, 108, 34)
MAGENTA = (226, 36, 140)
VIOLET = (128, 58, 206)
DETAIL = (150, 156, 166)
OR_CUIVRE = (240, 178, 60)
GUNMETAL = (60, 62, 72)
ACCENT = (235, 100, 74)

KNIFE = {"garde": (222, 34, 138), "matGarde": "Metal", "refletGarde": 0.15,
         "manche": (58, 60, 70), "matManche": "SmoothPlastic",
         "stries": (40, 42, 50), "matStries": "DiamondPlate"}

objs = C["preparer"](ID)

# bornes Y de l'arme (objet local = monde pour ces pieces)
ys = []
for b in C["ATLAS"]:
    if b in objs:
        ys += [v.co.y for v in objs[b].data.vertices]
YMIN, YMAX = min(ys), max(ys)


def coords_y(n, l):
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs[0])
    return tc, sp


# ---- CORPS : titane anodise, degrade le long de Y, brossage longitudinal sur la rugosite
m_corps, n, l, b = C["nouveau_mat"]("SUN_Corps")
tc, sp = coords_y(n, l)
mr = n.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = YMIN
mr.inputs["From Max"].default_value = YMAX
l.new(sp.outputs["Y"], mr.inputs["Value"])
ramp = n.new("ShaderNodeValToRGB")
ramp.color_ramp.interpolation = "LINEAR"
el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.0, srgb(VIOLET)
el[1].position, el[1].color = 0.96, srgb(OR)
for pos, col in ((0.26, VIOLET), (0.50, MAGENTA), (0.74, CUIVRE)):
    e = el.new(pos)
    e.color = srgb(col)
l.new(mr.outputs["Result"], ramp.inputs["Fac"])
l.new(ramp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Metallic"].default_value = 0.92
# brossage : bruit tres etire le long de Y
mp = n.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (900.0, 14.0, 900.0)
l.new(tc.outputs["Object"], mp.inputs["Vector"])
nz = n.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 1.0
nz.inputs["Detail"].default_value = 3.0
l.new(mp.outputs["Vector"], nz.inputs["Vector"])
rr = n.new("ShaderNodeMapRange")
rr.inputs["To Min"].default_value = 0.24
rr.inputs["To Max"].default_value = 0.42
l.new(nz.outputs["Fac"], rr.inputs["Value"])
l.new(rr.outputs["Result"], b.inputs["Roughness"])

# ---- DETAIL : titane gris brut satine
m_detail = C["mat_uni"]("SUN_Detail", DETAIL, 1.0, 0.3)
# ---- CUIVRE : or
m_cuivre = C["mat_uni"]("SUN_Cuivre", OR_CUIVRE, 1.0, 0.28)

# ---- CROSSE : gunmetal quadrille fin (relief)
m_crosse, n, l, b = C["nouveau_mat"]("SUN_Crosse")
b.inputs["Base Color"].default_value = srgb(GUNMETAL)
b.inputs["Metallic"].default_value = 0.8
b.inputs["Roughness"].default_value = 0.45
tc = n.new("ShaderNodeTexCoord")
mp = n.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0.0, 0.0, 0.7854)
l.new(tc.outputs["Object"], mp.inputs["Vector"])
ck = n.new("ShaderNodeTexChecker")
ck.inputs["Scale"].default_value = 260.0
l.new(mp.outputs["Vector"], ck.inputs["Vector"])
bp = n.new("ShaderNodeBump")
bp.inputs["Strength"].default_value = 0.6
bp.inputs["Distance"].default_value = 0.0006
l.new(ck.outputs["Fac"], bp.inputs["Height"])
l.new(bp.outputs["Normal"], b.inputs["Normal"])

C["appliquer_zones"](objs, {"corps": m_corps, "detail": m_detail, "cuivre": m_cuivre, "crosse": m_crosse},
                     accent=ACCENT, neon_mat=None, verre=(16, 26, 32))

if C["EN_DIRECT"]:
    C["montrer"](objs)
else:
    fiche = {
        "id": ID, "nom": "Sunset", "prix": 1800, "niveau": 9,
        "corps": list(CUIVRE), "matCorps": "Metal",
        "crosse": list(GUNMETAL), "matCrosse": "Metal",
        "detail": list(DETAIL),
        "accent": list(ACCENT),
        "finisher": "Ragdoll",
        "textures": ID,
        "couteau": {k: (list(v) if isinstance(v, tuple) else v) for k, v in KNIFE.items()},
        "sa_arme": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                    "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
                    "emissif": None, "emissifForce": 0, "emissifTeinte": list(ACCENT)},
        "sa_lame": None,
    }
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, indent=2, ensure_ascii=False)
    C["cuire"](objs, D, ID, res=1024)
    C["appliquer_cuit"](objs, D, ID)
    C["rendu_vue_jeu"](objs, os.path.join(D, "rendus", "vue_jeu.png"))
    k = C["charger_couteau"](KNIFE)
    C["rendu_vitrine"](objs, os.path.join(D, "rendus"), couteau_objs=k)
