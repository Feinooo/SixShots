# -*- coding: utf-8 -*-
"""
SIX SHOTS — LOBBY v5, agent NOËL : le carillon doux qui sonne de temps en temps près du sapin.
Synthèse numpy FAITE MAISON : aucun enregistrement, rien d'un clip, d'un jeu ou d'un artiste. Outils : les modèles
physiques de audio/hollyquill/hollyquill_sons.py (cloches cristallines, grelots, paillettes), importés tels quels
(jamais modifiés ; rien n'est écrit dans audio/).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I blender/lobby/v5_noel/sons/noel_sons.py

Sortie (ici) : Noel_Clochettes.wav (44,1 kHz, 16 bits, mono, ~4 s) + Noel_Clochettes.png (enveloppe + spectrogramme).
Intention : moderne et feutré, pas « jingle » : un arpège de 4 petites cloches de verre en do majeur (sol, do, mi,
sol) qui monte doucement, un frémissement de grelots très bas derrière, une traîne de paillettes, un peu d'espace.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ICI))))
_spec = importlib.util.spec_from_file_location("hollyquill_sons", os.path.join(RACINE, "audio", "hollyquill",
                                                                                  "hollyquill_sons.py"))
hq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hq)
ws, bs = hq.ws, hq.bs
SR = hq.SR


def clochettes():
    d = 4.2
    out = ws.piste(d)
    # arpège montant de cloches de verre (sol5, do6, mi6, sol6), chaque note un peu plus douce, la dernière tenue
    notes = [("G5", 0.00, 0.85, 0.75), ("C6", 0.16, 0.80, 0.80), ("E6", 0.31, 0.72, 0.85), ("G6", 0.47, 0.78, 1.25)]
    for i, (nm, t, a, dec) in enumerate(notes):
        x = hq.cloche_cristal(hq.hz(nm), d=min(3.4, d - t), dec=dec, g=7100 + i, brillance=0.7, chaleur=0.18,
                              frappe=0.12)
        ws.poser(out, x, t, a)
    # l'octave du dessus, très bas, qui fait « briller » la dernière note
    ws.poser(out, hq.cloche_cristal(hq.hz("G7"), d=2.0, dec=0.5, g=7110, brillance=0.5, frappe=0.05), 0.48, 0.12)
    # frémissement de grelots (lointain, discret), deux petites secousses
    gr = hq.grelots(2.0, [(0.0, 0.55), (0.42, 0.35)], n=5, f_lo=2600.0, f_hi=3500.0, g=7120, longueur=0.8)
    ws.poser(out, ws.bande(gr, 1800, 7000), 0.05, 0.16)
    # traîne de paillettes accordées
    ws.poser(out, hq.paillettes(7130, 3.0, n=16, t_moy=0.55, t0=0.2, accorde=0.85, decroit=0.8), 0.45, 0.16)
    # un peu d'espace (réverbération courte, claire)
    out = ws.reverb(out, duree=1.6, tau=0.45, mix=0.22, lo=400, hi=7500, predelai=0.02)
    return bs.master(out, -3.0, 1.15, 0.35)


if __name__ == "__main__":
    x = clochettes()
    ws.ecrire_wav(os.path.join(ICI, "Noel_Clochettes.wav"), x)
    ws.image(x, os.path.join(ICI, "Noel_Clochettes.png"))
    c, r, r150 = ws.stats(x)
    print("Noel_Clochettes %.2f s crête %.1f RMS %.1f bords %.4f/%.4f" % (len(x) / SR, c, r, abs(x[0]), abs(x[-1])))
