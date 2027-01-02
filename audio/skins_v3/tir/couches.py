# -*- coding: utf-8 -*-
"""SIX SHOTS : le tir BLACKTHORN reste-t-il lisible sous une vraie détonation ? Écrit reglages_tir.json.
   python.exe -I -B audio/skins_v3/tir/couches.py
La vraie détonation (Creator Store) ne peut pas être chargée ici : on met à sa place un coup de feu FABRIQUÉ, gaz qui s'éteint lentement (le cas sévère),
à la même crête que dans le jeu (réglage en dB sous la crête du son maison). On mesure de combien chaque contact dépasse ce qui le précède (1-6 kHz)."""
import json, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.join(os.path.dirname(os.path.dirname(ICI)), "tirs")]
import tir_blackthorn as tb
import moteur as mo, mesures as me

SR = 44100
REGLAGE = {"Blackthorn": {"coup": -6, "matiere": None, "finC": 0.22}}


def faux_coup(tau, d=.9):
    r = np.random.default_rng(7)
    n = int(d * SR)
    t = np.arange(n) / SR
    b = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    b *= 1 / (1 + (f / 1400) ** 2) ** .5 * (f > 60)
    y = np.fft.irfft(b, n) * np.exp(-t / tau)
    return y / np.abs(y).max()


def fondu(y, fin):
    """Comme le jeu (TirsSkins.lua) : plein, puis un fondu en sinus sur le dernier tiers."""
    if not fin:
        return y
    t = np.arange(len(y)) / SR
    return y * np.cos(np.pi / 2 * np.clip((t - .66 * fin) / (.34 * fin), 0, 1))


def saillie(x, t0):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X = np.fft.rfft(x)
    X[(f < 1000) | (f > 6000)] = 0
    e = np.fft.irfft(X, len(x)) ** 2
    c = np.cumsum(np.concatenate([[0], e]))
    k = int(.002 * SR)
    m = np.sqrt((c[k:] - c[:-k]) / k)                                 # niveau sur 2 ms
    i = int(t0 * SR)
    return 20 * np.log10(m[i - k // 2:i + k].max() / m[i - int(.013 * SR):i - k].min())          # le contact, contre le creux des 13 ms d'avant


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    x = me.lire(os.path.join(ICI, "Tir_Blackthorn.wav"))
    quand = [("culasse", tb.CULASSE)] + [("dent %d" % (i + 1), t) for i, t in enumerate(tb.CRANS)]
    print("seul                         :", "  ".join("%s %+.0f" % (k, saillie(x, t)) for k, t in quand))
    for tau in (.06, .10):
        for dbc in (-4, -6, -8):
            for fin in (None, .30, .22, .12):
                c = fondu(faux_coup(tau), fin) * np.abs(x).max() * 10 ** (dbc / 20)
                n = max(len(x), len(c))
                y = np.pad(x, (0, n - len(x))) + np.pad(c, (0, n - len(c)))
                print("gaz %.2f s, %d dB, finC %-5s :" % (tau, dbc, fin), "  ".join("%s %+.0f" % (k, saillie(y, t)) for k, t in quand), " crête %.2f" % np.abs(y).max())
    with open(os.path.join(ICI, "reglages_tir.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(REGLAGE, f, indent=1)
        f.write("\n")
