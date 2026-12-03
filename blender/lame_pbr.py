# SIX SHOTS — cartes PBR de la lame du couteau (SurfaceAppearance Roblox)
# Fait 4 images 1024x256 dans le même repère UV que « Teinte_Lame » (vue de côté, cf. couteau.py) :
#   lame_couleur.png    acier gris neutre, stries brossées, dos un poil plus sombre
#   lame_metal.png      tout en métal (blanc)
#   lame_rugosite.png   brossé : rugosité basse qui varie le long des stries -> reflets nets mais étirés
#   lame_normale.png    relief des stries (format OpenGL, Y+), très léger
# Lancé dans le Blender ouvert du user (exec) : met aussi les cartes sur le matériau SSK_Teinte pour l'aperçu.
import os
import bpy
import numpy as np

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(bpy.data.filepath)) if bpy.data.filepath else
                       r"C:\Users\User\Documents\SixShots\blender", "textures")
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\textures"
os.makedirs(DOSSIER, exist_ok=True)
TW, TH = 1024, 256
rng = np.random.default_rng(9)

# stries horizontales (le long de la lame), étirées
stries = rng.normal(0, 1, (TH, 1)) * 0.55 + rng.normal(0, 1, (TH, TW)) * 0.12
for _ in range(3):
    stries = (stries + np.roll(stries, 1, 1) + np.roll(stries, -1, 1) + np.roll(stries, 2, 1) + np.roll(stries, -2, 1)) / 5
stries = (stries - stries.mean()) / (stries.std() + 1e-6)
u = (np.arange(TW) + 0.5) / TW
v = (np.arange(TH) + 0.5) / TH
U, V = np.meshgrid(u, v)                 # ligne 0 = bas de l'image = tranchant (V=0)
dos = V                                   # 0 au tranchant, 1 au dos
voile = 0.5 + 0.5 * np.sin(U * 9.0 + V * 2.4)

gris = 0.74 + 0.025 * stries + 0.025 * voile - 0.05 * dos
couleur = np.repeat(np.clip(gris, 0, 1)[..., None], 3, 2) * np.array([0.985, 0.995, 1.0])
metal = np.ones((TH, TW))
rug = np.clip(0.16 + 0.05 * stries + 0.06 * dos + 0.02 * (1 - voile), 0.06, 0.4)

# normale : pente des stries dans le sens de la hauteur (v), quasi rien le long de la lame
h = stries * 0.5
dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
FORCE = 0.35
n = np.stack([-du * FORCE, -dv * FORCE, np.ones_like(h)], 2)
n /= np.linalg.norm(n, axis=2, keepdims=True)
normale = n * 0.5 + 0.5


def sauver(nom, rgb, non_couleur):
    if rgb.ndim == 2:
        rgb = np.repeat(rgb[..., None], 3, 2)
    img = bpy.data.images.get(nom) or bpy.data.images.new(nom, TW, TH)
    if tuple(img.size) != (TW, TH):
        img.scale(TW, TH)
    img.colorspace_settings.name = "Non-Color" if non_couleur else "sRGB"
    img.pixels.foreach_set(np.concatenate([rgb, np.ones((TH, TW, 1))], 2).astype(np.float32).ravel())
    img.filepath_raw = os.path.join(DOSSIER, nom + ".png")
    img.file_format = "PNG"
    img.save()
    return img


i_coul = sauver("lame_couleur", couleur, False)
i_metal = sauver("lame_metal", metal, True)
i_rug = sauver("lame_rugosite", rug, True)
i_norm = sauver("lame_normale", normale, True)

# aperçu dans Blender : les mêmes cartes sur le matériau de la lame
mat = bpy.data.materials.get("SSK_Teinte")
if mat:
    nt = mat.node_tree
    bsdf = next(nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED")
    for nd in [nd for nd in nt.nodes if nd.type in ("TEX_IMAGE", "NORMAL_MAP")]:
        nt.nodes.remove(nd)

    def tex(img, x, y):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        t.location = (x, y)
        return t

    nt.links.new(tex(i_coul, -600, 300).outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex(i_rug, -600, 0).outputs["Color"], bsdf.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.location = (-300, -300)
    nt.links.new(tex(i_norm, -600, -300).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 1.0
print("cartes PBR lame :", DOSSIER)
