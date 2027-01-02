# -*- coding: utf-8 -*-
"""
SIX SHOTS : le tir de BLACKTHORN (EPIC), d'après docs/skins_v2/CONTRAT_TIRS.md. 100 % synthèse numpy, aucun enregistrement.

    PY="C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
    "$PY" -I -B audio/skins_v3/tir/tir_blackthorn.py             # fabrique Tir_Blackthorn.wav / .png, puis contrôle (MESURES.md)
    "$PY" -I -B audio/skins_v3/tir/tir_blackthorn.py --mesures   # contrôle seulement
    "$PY" -I -B audio/skins_v3/tir/tir_blackthorn.py --essai     # fabrique en mémoire, n'écrit rien, dit les voisins

Moteur et mesures : audio/tirs/moteur.py et mesures.py (lus, jamais modifiés). Comparé aux 46 tirs du jeu (44 de audio/tirs, SWITCHBACK, ANDROMEDA)
et au Water Gun.

LE SON : un gros calibre sec dans du bois (les plaquettes de micarta encaissent), la culasse lourde qui retombe (62 ms), puis LA DENT DE SCIE : la balle
a accroché le dos de la lame, cinq crans d'acier de plus en plus serrés (zzrrk), et c'est fini.
"""
import os
import sys
sys.dont_write_bytecode = True
import numpy as np

ICI_ = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(os.path.dirname(ICI_))
sys.path.insert(0, os.path.join(AUDIO, "tirs"))
import moteur as mo  # noqa: E402
import mesures as me  # noqa: E402
from moteur import (SR, N, T, Piste, alea, onde, claque, gaz, masse, detente, modes, bruit_q, piece, courbe, filtre, finir)  # noqa: E402

CULASSE = 0.062
CRANS = (0.128, 0.1455, 0.1615, 0.176, 0.189)                 # cinq dents : 17,5 puis 16, 14,5, 13 ms
MICARTA = [(318, .022, .8), (472, .020, 1.0), (705, .016, .95), (1046, .011, .75), (1530, .0070, .5), (2240, .0042, .3)]       # toile et résine : mat, dur, sans note
BLOC = [(163, .040, .8), (262, .036, 1.0), (418, .028, .9), (655, .020, .7), (1010, .013, .6), (1590, .0085, .5), (2480, .0050, .35)]
SCIE = [(1240, .0100, .8), (1810, .0085, 1.0), (2570, .0066, .85), (3480, .0044, .5), (4700, .0026, .25)]


def Blackthorn():
    r = alea(81, 1)
    p = Piste(0.66)
    p.vise = (36, 30)
    p.creux = -1.0
    p.sonie = -14.3
    p.coup = 4.5
    p(onde(0.0015, rebond=-0.3), 0, 1, "onde")
    p(claque(r, 0.0016, 800, 6000), 0, -2, "claquement sec")
    p(gaz(r, 0.16, [(70, -3), (200, 0), (700, 0), (1800, -3), (4500, -10)], [(70, .040), (400, .018), (2000, .010), (6000, .006)], clair=1.5), 0, -2, "gaz court")
    p(detente(r, 760, .013), 0, 1, "gaz")
    p(masse(150, 58, .014, .046, sat=2.2), 0, 1, "le gros calibre")
    p(modes(MICARTA, .14, r, contact=.00028, jumeau=.3, ecart=.012), .0003, 2, "les plaquettes encaissent")
    p(modes(MICARTA, .10, r, contact=.0004, jumeau=.3, ecart=.012, h=.84, dec=.8), .021, -6, "la crosse dans la paume")
    # la culasse lourde
    p(claque(r, .0007, 700, 5200, .010), CULASSE, -9, "culasse : contact")
    p(modes(BLOC, .22, r, contact=.00022, jumeau=.6, ecart=.012), CULASSE, 0, "culasse lourde")
    p(masse(205, 88, .010, .022, sat=1.4), CULASSE, -4, "culasse : le poids")
    # la dent de scie : chaque dent accroche (un raclement de 6 ms qui monte) et lâche (la lame répond)
    for i, t0 in enumerate(CRANS):
        h = 1 + .055 * i
        db = (-4, -3, -2.5, -2.5, -1)[i]
        d = .0105
        t = T(d)
        e = np.clip(t / .0075, 0, 1) ** 1.5 * np.clip((d - t) / .0010, 0, 1)
        p(bruit_q(r, d, courbe(t, [(0, 1150 * h), (d, 2300 * h)]), 1.6) * e, t0 - .0085, db - 4, "la dent accroche")
        p(modes(SCIE, .05 if i < 4 else .09, r, contact=.00010, jumeau=.5, ecart=.014, h=h, dec=.8 if i < 4 else 1.5), t0, db, "la dent lâche")
        p(modes(BLOC[2:5], .03, r, contact=.0003, h=1.3 * h, dec=.5), t0, db - 8, "le dos de la lame")
    return p.sur(lambda x, r: piece(x, r, [(9, -13, 2600), (15, -15, 2000), (23, -18, 1500)], -19, ((100, .035), (500, .045), (1500, .035), (6000, .012)), lo=260, hi=3000, pre=.008))


def bibliotheque():
    """Les tirs du jeu : 44 + SWITCHBACK + ANDROMEDA + Water Gun."""
    L = {}
    for f in sorted(os.listdir(os.path.join(AUDIO, "tirs"))):
        if f.startswith("Tir_") and f.endswith(".wav"):
            L[f[4:-4]] = os.path.join(AUDIO, "tirs", f)
    L["Switchback"] = os.path.join(AUDIO, "skins_v2", "switchback", "SS_Tir.wav")
    L["Andromeda"] = os.path.join(AUDIO, "skins_v2", "andromeda", "SA_Tir.wav")
    L["(Water Gun)"] = os.path.join(AUDIO, "watergun", "WG_Tir.wav")
    return L


def voisins(x):
    A = me.carte(x)
    D = {n: me.distance(A, me.carte(me.lire(f))) for n, f in bibliotheque().items()}
    return sorted(D.items(), key=lambda k: k[1])


def ecrire_mesures(x):
    m = me.mesurer(x)
    V = voisins(x)
    # la même matrice, pour situer : plus proche voisin de chacun des autres
    autres = {n: me.carte(me.lire(f)) for n, f in bibliotheque().items()}
    nn = {n: min(me.distance(a, b) for k, b in autres.items() if k != n) for n, a in autres.items()}
    a = mo.alea
    g = globals()
    g["alea"] = lambda *q: a(99, *q)
    refait = me.distance(me.carte(x), me.carte(finir(Blackthorn())[0]))
    g["alea"] = a
    fautes = [txt for cle, ok, txt in me.REGLES if not ok(m[cle])]
    if abs(m["sonie"] + 14.0) > .8:
        fautes.append("sonie à plus de 0,8 dB des autres")
    if m["debut"] > 1:
        fautes.append("blanc avant l'attaque")
    L = ["# Mesures : Tir_Blackthorn", "", "Écrit par `tir_blackthorn.py`, avec les mesures de `audio/tirs/mesures.py` (mêmes définitions, mêmes seuils). Jamais écouté.", "",
         "- Contrat : **%s**." % ("les dix règles passent" if not fautes else "en défaut : " + ", ".join(fautes)),
         "- Durée %.2f s, crête %.2f dBFS à %.1f ms, sonie (300 ms) %.1f LUFS (les autres : -14,6 à -14,0), sur téléphone %.1f." % (m["duree"], m["crete"], m["t_crete"], m["sonie"], m["telephone"]),
         "- Punch %.1f dB ; le coup domine la suite de %.1f dB ; 60-180 Hz à %.1f dB ; -20 dB à %.2f s ; 2,5-5 kHz tenu %.3f s ; au-dessus de 10 kHz %.0f dB ; note seule %.2f." % (
             m["facteur"], m["coup"], m["grave"], m["descente"], m["aigu_tenu"], m["sifflet"], m["note"]),
         "- Bandes (< 180, 180-600, 600-2 000, 2 000-6 000, > 6 000 Hz) : %s %%." % " ".join(map(str, m["bandes"])), "",
         "## Distance aux tirs du jeu", "",
         "Plus proche voisin : **%s, %.1f**. Repères : chacun des 46 autres a son voisin entre %.1f et %.1f (médiane %.1f) ; le même tir refait avec un autre hasard est à %.1f de lui-même." % (
             V[0][0], V[0][1], min(nn.values()), max(nn.values()), np.median(list(nn.values())), refait), "",
         "| Tir | Distance |", "|---|---|"] + ["| %s | %.1f |" % v for v in V]
    with open(os.path.join(ICI_, "MESURES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L[4:14]))
    print(", ".join("%s %.1f" % v for v in V[:6]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    wav = os.path.join(ICI_, "Tir_Blackthorn.wav")
    if "--mesures" in sys.argv:
        ecrire_mesures(me.lire(wav))
        sys.exit()
    y, att, sat, gr, cl, co = finir(Blackthorn())
    print("attaque %+.1f  saturation %+.1f  grave %+.1f  clair %+.1f  coup %+.1f dB" % (att, sat, gr, cl, co))
    if "--essai" in sys.argv:
        m = me.mesurer(y)
        print({k: (v if isinstance(v, list) else round(float(v), 3)) for k, v in m.items()})
        print("en défaut :", [txt for cle, ok, txt in me.REGLES if not ok(m[cle])])
        print(", ".join("%s %.1f" % v for v in voisins(y)[:8]))
        sys.exit()
    import tirs_sons
    from images import fiche
    tirs_sons.ecrire_wav(wav, y)
    fiche(y, wav[:-4] + ".png", "BLACKTHORN", "EPIC")
    ecrire_mesures(me.lire(wav))
