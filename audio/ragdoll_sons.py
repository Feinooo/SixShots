# -*- coding: utf-8 -*-
"""
SIX SHOTS — son du finisher « RAGDOLL » (skins simples) : la CHUTE DU CORPS au sol (bodyfall).
Fabriqué de zéro (synthèse numpy), avec les outils de audio/watergun_sons.py (comme audio/couteau_baril_sons.py).

Lancer avec le Python de Blender :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/ragdoll_sons.py
Sortie : audio/ragdoll/<nom>.wav (+ .png : enveloppe et spectrogramme pour vérifier).

Joué par ReplicatedStorage.FinisherRagdoll au moment où le torse touche le sol (pas à un moment fixe : c'est de la
vraie physique), en 2D avec une baisse de volume selon la distance (les sons 3D de Roblox sont trop étouffés de loin).
Voulu : sobre et réaliste, un corps qui tombe sur un sol dur : « frrt-BOUMF-tap » ; grave mais pas d'explosion, pas
de métal, pas d'os qui craquent (rien de gore).
"""
import importlib.util, os, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("watergun_sons", os.path.join(ICI, "watergun_sons.py"))
ws = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ws)
ws.rng = np.random.default_rng(20261210)

SR = ws.SR
T, piste, poser, bruit, bande, env = ws.T, ws.piste, ws.poser, ws.bruit, ws.bande, ws.env
coup_sourd, modes, reverb, mastering, souffle = ws.coup_sourd, ws.modes, ws.reverb, ws.mastering, ws.souffle

SORTIE = os.path.join(ICI, "ragdoll")
os.makedirs(SORTIE, exist_ok=True)


def impact_corps(force=1.0, grave=1.0):
    """Un corps (ou un membre) qui frappe le sol : thump grave arrondi + « pf » de tissu/chair, attaque douce."""
    d = 0.45
    out = piste(d)
    # le poids : sinus grave qui glisse (sol qui encaisse), attaque arrondie (pas de clic)
    t = T(0.4)
    f = 52 * grave + (105 * grave - 52 * grave) * np.exp(-t / 0.03)
    poids = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.085) * (1 - np.exp(-t / 0.004))
    poser(out, poids, 0, 0.95 * force)
    # le corps : bruit étouffé 150-900 Hz, très court (la « masse molle »)
    poser(out, bande(bruit(0.12), 140 * grave, 900 * grave, 0.25) * env(0.12, 0.003, 0.03), 0, 0.85 * force)
    # le tissu qui claque contre le sol, discret
    poser(out, bande(bruit(0.06), 1200, 5000, 0.3) * env(0.06, 0.001, 0.012), 0.002, 0.16 * force)
    # résonance du sol (bois / béton) : 2 modes graves amortis
    poser(out, modes([180 * grave, 310 * grave], [0.05, 0.03], 0.18 * force, 0.25, 0.003), 0.001)
    return out


def chute():
    d = 0.95
    out = piste(d)
    # le corps qui part : froissement de vêtements (montée courte)
    fr = souffle(0.14, 500, 4500, 0.10, 0.03, 1.0)
    poser(out, fr * (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 9, len(fr))))), 0.0, 0.12)
    t0 = 0.11
    poser(out, impact_corps(1.0, 1.0), t0)                 # le torse
    poser(out, impact_corps(0.42, 1.35), t0 + 0.085)       # un bras / la tête qui suit
    poser(out, impact_corps(0.26, 1.6), t0 + 0.19)         # une main / un pied, petit rebond
    # il glisse un peu et se pose : frottement court
    poser(out, bande(bruit(0.22), 600, 3500, 0.3) * env(0.22, 0.03, 0.06), t0 + 0.12, 0.05)
    out = reverb(out, 0.55, 0.10, 0.12, 200, 6000)
    return mastering(out, -1.0, 1.3, 0.12)


SONS = {"chute_corps": chute}

if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = SONS[nom]()
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        print("%-14s %.2f s  crête %.1f dBFS  RMS %.1f dBFS  RMS(150 ms) %.1f dBFS" % (nom, len(x) / SR, c, r, r150))
