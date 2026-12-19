# -*- coding: utf-8 -*-
"""
SIXSHOT REVOLVERS — sons de la CINÉMATIQUE DE FIN (le check des deux premiers). 2026-12-18, mission FIN DE PARTIE.
Faits ici, de zéro : synthèse numpy faite maison (outils du jeu : audio/lobby_sons.py et ce qu'il importe, lus tels
quels, jamais modifiés). Aucun enregistrement, aucun son repris d'un jeu ou d'un artiste.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I docs/fin_de_partie/cinematique/sons/cinematique_sons.py

Sortie (ce dossier) : FIN_Elan.wav, FIN_Check.wav, FIN_Cartes.wav, FIN_Pop.wav, FIN_Eclat.wav (44,1 kHz, 16 bits, mono, crête -1 dBFS)
+ mesures affichées (durée, crête, instant du pic). Ré majeur comme le lobby.
  - FIN_Elan   : le bras qui part (souffle qui monte), SOMMET à 0,400 s -> le client le lance 0,400 s avant le contact.
  - FIN_Check  : LA tape dans la main (claquement de peau : 3 micro-chocs en 10 ms + corps médium) + éclat de lumière
                 + paillettes et deux cloches (ré, la) qui s'éteignent ; CHOC à 0,000 s.
  - FIN_Cartes : les cartes de stats qui arrivent : arpège montant ré fa# la ré (glockenspiel + cloche), ~1 s.
  - FIN_Pop    : petit pop d'interface (une ligne du classement qui arrive).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, "..", "..", "..", ".."))
_spec = importlib.util.spec_from_file_location("lobby_sons", os.path.join(RACINE, "audio", "lobby_sons.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)
ws, bs, hq = ls.ws, ls.bs, ls.hq
SR = ls.SR
piste, poser, bande, env, bruit, norm, N = ls.piste, ls.poser, ls.bande, ls.env, ls.bruit, ls.norm, ls.N


def smack(g):
    """Deux paumes qui se rencontrent : 3 micro-chocs de bruit (700 Hz - 4,2 kHz) en 10 ms (la peau touche par
    endroits), un corps médium qui tombe (260 -> 140 Hz) et un tout petit air (les mains chassent l'air)."""
    ls.graine(g)
    d = 0.4
    out = piste(d)
    for t0, a, dec in ((0.0, 1.0, 0.030), (0.0042, 0.55, 0.022), (0.0095, 0.32, 0.018)):
        n = bande(bruit(0.16), 700, 4200, 0.2) * env(N(0.16), 0.0003, dec)
        poser(out, norm(n), t0, a)
    poser(out, norm(ws.coup_sourd(260, 140, 0.14, 0.035)), 0.0, 0.55)
    poser(out, norm(bande(bruit(0.08), 2500, 7000, 0.3) * env(N(0.08), 0.001, 0.012)), 0.0, 0.18)
    return norm(out)


def fin_elan():
    x = ls.souffle_bref(11, 0.55, 320.0, 2600.0, 900.0, 0.73, grave=0.15)
    x = ls.coupe(x, 0.43, 0.03)
    return ws.mastering(x * 0.6, -6.0)


def fin_check():
    d = 1.6
    out = piste(d)
    poser(out, smack(21), 0.0, 1.0)
    poser(out, ls.eclat_lumiere(22, 0.6, 0.8), 0.004, 0.30)
    poser(out, ls.paillettes(23, 1.5, n=24, t_moy=0.22, t0=0.03), 0.0, 0.42)
    poser(out, ls.note_cloche("D6", 1.4, 0.45, g=24), 0.012, 0.26)
    poser(out, ls.note_cloche("A6", 1.3, 0.40, g=25), 0.020, 0.18)
    out = ws.reverb(out, 0.6, 0.12, 0.12)
    return ws.mastering(out, -1.0, 1.4)


def fin_eclat():
    """(2026-12-19) Le check SANS la tape synthétique : éclat de lumière, paillettes et deux cloches. Joué en même
    temps que la vraie tape (« Hand Slap Claps 8 », Pro Sound Effects, Creator Store, sous licence)."""
    d = 1.6
    out = piste(d)
    poser(out, ls.eclat_lumiere(22, 0.6, 0.8), 0.004, 0.36)
    poser(out, ls.paillettes(23, 1.5, n=24, t_moy=0.22, t0=0.03), 0.0, 0.48)
    poser(out, ls.note_cloche("D6", 1.4, 0.45, g=24), 0.012, 0.30)
    poser(out, ls.note_cloche("A6", 1.3, 0.40, g=25), 0.020, 0.22)
    out = ws.reverb(out, 0.6, 0.12, 0.12)
    return ws.mastering(out, -3.0, 1.4)


def fin_cartes():
    x, _ = ls.montee_notes(31, ["D5", "F#5", "A5", "D6"], 0.0, 0.26, acc=0.9, d=1.1, dec=0.2, gain0=0.55, gain1=1.0)
    poser(x, ls.paillettes(32, 1.1, n=10, t_moy=0.2, t0=0.26), 0.0, 0.25)
    x = ws.reverb(x, 0.5, 0.12, 0.14)
    return ws.mastering(x * 0.8, -4.0, 1.2)


def fin_pop():
    return ws.mastering(ls.pop(41, 420.0, 1300.0, 0.12), -8.0, 1.2)


SONS = {"FIN_Elan": fin_elan, "FIN_Check": fin_check, "FIN_Cartes": fin_cartes, "FIN_Pop": fin_pop, "FIN_Eclat": fin_eclat}

if __name__ == "__main__":
    # sans argument : tous les sons ; sinon seulement ceux nommés (ex. FIN_Eclat)
    choisis = sys.argv[1:] or list(SONS)
    for nom, f in SONS.items():
        if nom not in choisis:
            continue
        x = f()
        ws.ecrire_wav(os.path.join(ICI, nom + ".wav"), x)
        e = np.convolve(np.abs(x), np.ones(N(0.01)) / N(0.01), mode="same")
        print("%-11s %.3f s  crête %5.1f dBFS  RMS %5.1f dBFS  pic à %.3f s  bords %.4f/%.4f"
              % (nom, len(x) / SR, 20 * np.log10(np.max(np.abs(x)) + 1e-12),
                 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12), np.argmax(e) / SR, abs(x[0]), abs(x[-1])))
