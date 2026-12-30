# SIX SHOTS - textures de l'ouverture des caisses v6 (2026-12-30) : blanches sur fond transparent, teintees en jeu.
# uv run --with numpy --with pillow python textures_ouverture.py [dossier]
import sys, os, numpy as np
from PIL import Image, ImageFilter
out = sys.argv[1] if len(sys.argv) > 1 else "."
SS = 2
def grille(n):
    a = (np.arange(n) + .5) / n * 2 - 1
    x, y = np.meshgrid(a, a); return x, y, np.hypot(x, y), np.arctan2(y, x)
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def sauver(nom, alpha, n, lum=None):
    al = np.clip(alpha, 0, 1)
    im = np.zeros(al.shape + (4,), np.uint8); l = 255 if lum is None else np.clip(lum * 255, 0, 255).astype(np.uint8)
    im[..., 0] = im[..., 1] = im[..., 2] = l; im[..., 3] = (al * 255 + .5).astype(np.uint8)
    Image.fromarray(im, "RGBA").resize((n, n), Image.LANCZOS).save(os.path.join(out, nom + ".png"), optimize=True); print(nom)
rng = np.random.default_rng(6)
# 1. soleil : 12 grands rayons + 12 fins, bords doux, centre plein, s'eteint avant le bord
n = 1024; x, y, r, t = grille(n * SS)
def rayons(k, larg, dec=0):
    d = np.abs(((t + dec) * k / (2 * np.pi)) % 1 - .5) * 2      # 1 = axe du rayon
    d = 1 - d; return 1 - sm(larg - .16, larg + .16, d)
a = .62 * rayons(12, .42) + .30 * rayons(12, .22, np.pi / 12)
fond = (1 - sm(.30, .98, r)) ** 1.15; coeur = np.exp(-(r / .20) ** 2)
sauver("ov6_soleil", (a * fond) * sm(.02, .16, r) + .55 * coeur, n)
# 2. halo : lueur ronde tres douce
n = 512; x, y, r, t = grille(n * SS)
sauver("ov6_halo", (.62 * np.exp(-(r / .36) ** 2) + .38 * np.exp(-(r / .16) ** 2)) * (1 - sm(.75, 1, r)), n)
# 3. onde : anneau net dehors, trainee douce dedans
g = np.where(r < .86, np.exp(-((r - .86) / .17) ** 2) * .55 + np.exp(-((r - .86) / .035) ** 2) * .6, np.exp(-((r - .86) / .03) ** 2) * 1.15)
sauver("ov6_onde", g * (1 - sm(.93, 1, r)), n)
# 4. vitesse : lignes de vitesse (manga) vers le centre
n = 1024; x, y, r, t = grille(n * SS); a = np.zeros_like(r)
for i in range(74):
    c = -np.pi + (i + rng.uniform(.1, .9)) / 74 * 2 * np.pi; w = rng.uniform(.006, .021); r0 = rng.uniform(.42, .72); f = rng.uniform(.45, 1)
    d = np.abs((t - c + np.pi) % (2 * np.pi) - np.pi); lw = w * sm(r0, 1.25, r) + 1e-4
    a = np.maximum(a, f * (1 - sm(lw * .55, lw, d)) * sm(r0, r0 + .28, r))
sauver("ov6_vitesse", a, n)
# 5. etoile : scintillement a 4 branches fines + coeur
n = 256; x, y, r, t = grille(n * SS)
br = lambda u, v: np.exp(-(np.abs(v) / (.012 + .05 * (1 - np.clip(np.abs(u), 0, 1)) ** 3)) ** 1.6) * (1 - sm(.15, .98, np.abs(u))) ** 1.3
u, v = (x + y) / 2 ** .5, (x - y) / 2 ** .5
sauver("ov6_etoile", np.clip(br(x, y) + br(y, x) + .35 * (br(u * 1.9, v * 1.9) + br(v * 1.9, u * 1.9)) * (r < .55) + np.exp(-(r / .11) ** 2) + .25 * np.exp(-(r / .33) ** 2), 0, 1), n)
