# SIX SHOTS — cartes PBR « inox brossé » qui se répètent (SurfaceAppearance du Sheriff)
#   inox_couleur.png   gris acier neutre, très légères stries
#   inox_rugosite.png  poli brossé : rugosité basse qui varie le long des stries (reflets nets mais étirés)
#   inox_normale.png   micro-relief des stries (format OpenGL, Y+)
# Le métal (MetalnessMap) réutilise l'image blanche déjà envoyée pour la lame.
# Brossage = sens U (horizontal) : sheriff.py met U le long du canon.
import os
import bpy
import numpy as np

DOSSIER = r"C:\Users\User\Documents\SixShots\blender\textures"
os.makedirs(DOSSIER, exist_ok=True)
T = 512
rng = np.random.default_rng(17)

def flou_u(a, n=4):
    for _ in range(n):
        a = (a + np.roll(a, 1, 1) + np.roll(a, -1, 1) + np.roll(a, 2, 1) + np.roll(a, -2, 1)) / 5
    return a

# stries : une valeur par ligne + bruit fin étiré le long de U (périodique : np.roll -> se répète sans couture)
stries = np.repeat(rng.normal(0, 1, (T, 1)), T, 1) * 0.6 + flou_u(rng.normal(0, 1, (T, T)), 6) * 0.9
stries = (stries - stries.mean()) / stries.std()
# taches douces (voile de polissage), périodiques
u = np.arange(T) / T
U, V = np.meshgrid(u, u)
voile = (np.sin(2 * np.pi * (U * 2 + V)) + np.sin(2 * np.pi * (V * 3 - U))) * 0.25 + 0.5

couleur = 0.70 + 0.022 * stries + 0.03 * (voile - 0.5)
rug = np.clip(0.17 + 0.05 * stries + 0.06 * (voile - 0.5), 0.07, 0.35)
h = stries * 0.5
dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
FORCE = 0.3
n = np.stack([-du * FORCE, -dv * FORCE, np.ones_like(h)], 2)
n /= np.linalg.norm(n, axis=2, keepdims=True)

def sauver(nom, a, non_couleur):
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    img = bpy.data.images.get(nom) or bpy.data.images.new(nom, T, T)
    img.colorspace_settings.name = "Non-Color" if non_couleur else "sRGB"
    img.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((T, T, 1))], 2).astype(np.float32).ravel())
    img.filepath_raw = os.path.join(DOSSIER, nom + ".png")
    img.file_format = "PNG"
    img.save()
    return img

sauver("inox_couleur", np.repeat(couleur[..., None], 3, 2) * np.array([0.985, 0.995, 1.0]), False)
sauver("inox_rugosite", rug, True)
sauver("inox_normale", n * 0.5 + 0.5, True)
print("cartes inox :", DOSSIER)
