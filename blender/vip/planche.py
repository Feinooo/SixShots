# -*- coding: utf-8 -*-
"""
Planche de contrôle des images VIP : le badge à 28, 40, 64 et 128 px sur fond clair, sombre et de couleur (à côté d'un
pseudo), et les icônes à 150 px rognées en cercle, comme Roblox les montre. La moitié basse agrandit x4 la ligne à 28 px.
  blender -b --factory-startup -P planche.py -- [dossier des images] [saison]      -> planche.png dans ce dossier
"""
import glob
import os
import struct
import sys
import tempfile
import zlib

import bpy
import numpy as np
import OpenImageIO as oiio

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ICI = os.path.abspath(ARGS[0]) if ARGS else os.path.dirname(os.path.abspath(__file__))
SAISON = ARGS[1] if len(ARGS) > 1 else "1"
POLICE = (sorted(glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions", "*", "content", "fonts",
                                        "Montserrat-Bold.ttf"))) or [""])[-1]
FONDS = [(236, 232, 224), (24, 27, 36), (86, 178, 232), (62, 142, 74)]


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def lire(nom):
    """octets bruts du PNG (alpha droit)"""
    c = oiio.ImageSpec()
    c["oiio:UnassociatedAlpha"] = 1
    e = oiio.ImageInput.open(os.path.join(ICI, nom), c)
    a = np.asarray(e.read_image(oiio.FLOAT), float)
    e.close()
    return a if a.shape[2] == 4 else np.concatenate([a, np.ones_like(a[..., :1])], axis=2)


def taille(img, n):
    """réduction par moyenne de surface (sRGB prémultiplié, comme une carte graphique) -> n x n prémultiplié"""
    h = img.shape[0]
    b = np.linspace(0, h, n + 1)
    P = np.zeros((n, h))
    for i in range(n):
        g = np.minimum(np.arange(1, h + 1), b[i + 1]) - np.maximum(np.arange(h), b[i])
        P[i] = np.clip(g, 0, None)
    P /= P.sum(1, keepdims=True)
    p = np.concatenate([img[..., :3] * img[..., 3:4], img[..., 3:4]], axis=2)
    return np.einsum("lk,ikc->ilc", P, np.einsum("ij,jkc->ikc", P, p))


def coller(toile, p, x, y):
    n, m = p.shape[:2]
    z = toile[y:y + n, x:x + m]
    z[...] = p[..., :3] + z * (1 - p[..., 3:4])


def masque_texte(corps, haut):
    """le texte rendu par Blender (blanc sur transparent), haut = hauteur de l'image en pixels"""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    d = bpy.data.curves.new("t", "FONT")
    d.body, d.size, d.align_x, d.align_y = corps, 1.0, "LEFT", "CENTER"
    if POLICE:
        d.font = bpy.data.fonts.load(POLICE)
    m = bpy.data.materials.new("t")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 1
    d.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("t", d))
    c = bpy.data.cameras.new("c")
    c.type, c.ortho_scale = "ORTHO", 8.0
    k = bpy.data.objects.new("c", c)
    k.location = (4.0, 0, 5)
    sc.collection.objects.link(k)
    sc.camera = k
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 32, False
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = haut * 6, haut
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    f = os.path.join(tempfile.gettempdir(), "vip_planche_tmp.png")
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
    a = np.asarray(oiio.ImageBuf(f).get_pixels(oiio.FLOAT), float)[..., 3:4]
    os.remove(f)
    return a


def ecrire(toile, m, x, y, coul):
    h, w = m.shape[:2]
    z = toile[y:y + h, x:x + w]
    m = m[:, :z.shape[1]]
    z[...] = z * (1 - m) + np.array(coul, float) / 255 * m


def png(chemin, img):
    h, w, _ = img.shape
    o = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    brut = b"".join(b"\x00" + o[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))


PSEUDO = masque_texte("Player_One", 34)
badge = lire("Badge_VIP_Saison%s.png" % SAISON)
LC, HC = 400, 190
T = np.zeros((2 * HC + 190 + 170, 2 * LC, 3)) + np.array((52, 55, 64)) / 255
for i, f in enumerate(FONDS):
    x0, y0 = (i % 2) * LC, (i // 2) * HC
    T[y0:y0 + HC, x0:x0 + LC] = np.array(f) / 255
    encre = (30, 32, 42) if i == 0 else (255, 246, 226)
    for n, x, y in ((128, 14, 30), (64, 156, 30), (40, 236, 42), (28, 156, 122)):
        coller(T, taille(badge, n), x0 + x, y0 + y)
    ecrire(T, PSEUDO, x0 + 190, y0 + 119, encre)
# les icônes, rognées en cercle à 150 px
x = 20
for nom in ("Icone_VIP_Saison%s.png" % SAISON, "Icone_Luck_2X_Forever.png"):
    if not os.path.exists(os.path.join(ICI, nom)):
        continue
    p = taille(lire(nom), 150)
    v = np.arange(150) + 0.5 - 75
    masque = np.clip(75.5 - np.hypot(*np.meshgrid(v, v)), 0, 1)[..., None]
    coller(T, p, x, 2 * HC + 20)
    coller(T, np.concatenate([p[..., :3] * masque, masque], axis=2), x + 170, 2 * HC + 20)
    x += 380
# loupe x4 de la taille 28 px
for i, f in enumerate(FONDS):
    y0 = 2 * HC + 190
    T[y0:, i * 200:(i + 1) * 200] = np.array(f) / 255
    z = np.zeros((28, 28, 3)) + np.array(f) / 255
    coller(z, taille(badge, 28), 0, 0)
    T[y0 + 29:y0 + 141, i * 200 + 44:i * 200 + 156] = np.kron(z, np.ones((4, 4, 1)))
png(os.path.join(ICI, "planche.png"), T)
print("ECRIT planche.png")
