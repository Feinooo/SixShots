# -*- coding: utf-8 -*-
"""Images de particules du DAWNLOTUS et du RECKONING sans leur couleur (pétale rose, feuille d'or, cire rouge, éclairs) : le jeu
les teinte pour les couleurs à 10 Robux (CouleursSkins.images). Lancer avec le Python de Blender : python -I particules_neutres.py"""
import os, sys, numpy as np, OpenImageIO as oi
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.join(ICI, "..")
LISTE = [("dawnlotus", "DL_Petale", "Dawnlotus", 0.66), ("dawnlotus", "DL_Eclair", "Dawnlotus", 0.45), ("reckoning", "RK_Feuille", "Reckoning", 0.55),
         ("reckoning", "RK_Cire", "Reckoning", 0.45), ("reckoning", "RK_Eclair", "Reckoning", 0.45)]
for dossier, nom, base, bas in LISTE:
    a = oi.ImageBuf(os.path.join(RACINE, dossier, "textures", nom + ".png")).get_pixels(oi.FLOAT)
    v = a[..., :3] @ np.array([0.30, 0.59, 0.11], dtype=np.float32); m = a[..., 3] > 0.3
    lo, hi = np.percentile(v[m], 4), np.percentile(v[m], 96)
    g = bas + (1 - bas) * np.clip((v - lo) / (hi - lo), 0, 1)
    b = np.dstack([g, g, g, a[..., 3]]).astype(np.float32)
    s = oi.ImageBuf(oi.ImageSpec(b.shape[1], b.shape[0], 4, oi.UINT8)); s.set_pixels(oi.ROI(), b)
    f = os.path.join(ICI, base, nom + "_Neutre.png"); s.write(f); print(f, os.path.getsize(f) // 1024, "Ko")
