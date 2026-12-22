# -*- coding: utf-8 -*-
"""Vues et essais (hors livraison) : spectrogramme en fréquence log, essais de timbres seuls. python -I outils_vue.py <sortie.png> <expr|wav>..."""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("rk", os.path.join(ICI, "reckoning_sons.py"))
rk = importlib.util.module_from_spec(sp); sp.loader.exec_module(rk)
ws, bs, SR = rk.ws, rk.bs, rk.SR

def specto(x, L=1000, H=420, fmin=50, fmax=10000, fen=4096, dyn=70):
    """Spectrogramme log ; fenêtre longue sous 1 kHz, courte au-dessus."""
    n = len(x); f = fmin * (fmax / fmin) ** (np.arange(H) / (H - 1))
    img = np.zeros((H, L))
    for F, sel in ((4096, f < 700), (1024, f >= 700)):
        w = np.hanning(F); xp = np.concatenate([np.zeros(F // 2), x, np.zeros(F // 2)])
        for i in range(L):
            a = int(i * n / L); S = np.abs(np.fft.rfft(xp[a:a + F] * w)) / (F / 4)
            img[sel, i] = np.interp(f[sel], np.arange(len(S)) * SR / F, S)
    d = 20 * np.log10(img + 1e-9); d -= d.max(); v = np.clip(1 + d / dyn, 0, 1)[::-1]
    rgb = np.stack([np.clip(2.2 * v - 0.4, 0, 1), np.clip(2.2 * v - 1.0, 0, 1), np.clip(1.6 * v, 0, 1) * (1 - 0.6 * v)], -1) * 255
    for fr in (100, 200, 500, 1000, 2000, 5000):          # repères de fréquence
        y = H - 1 - int(round(np.log(fr / fmin) / np.log(fmax / fmin) * (H - 1))); rgb[y, ::12] = (90, 200, 90)
    for k in range(int(n / SR * 10) + 1):
        c = int(k * 0.1 * SR / n * L)
        if c < L: rgb[:6 if k % 5 else 14, c] = (255, 255, 255)
    return rgb

def planche(xs, chemin, L=1000, H=420, **k):
    lignes = []
    for x in xs:
        e = np.zeros((80, L, 3)); m = np.max(np.abs(x))
        for i, c in enumerate(np.array_split(np.abs(x) / m, L)):
            if len(c): e[80 - int(79 * c.max()) - 1:, i] = (90, 140, 200); e[80 - int(79 * np.sqrt(np.mean(c ** 2))) - 1:, i] = (220, 240, 255)
        lignes += [e, specto(x, L, H, **k), np.full((6, L, 3), 255.0)]
    ws.ecrire_png(chemin, np.concatenate(lignes))

if __name__ == "__main__":
    xs = []
    for a in sys.argv[2:]:
        x = bs.lire_wav(os.path.join(rk.AUDIO, a)) if a.endswith(".wav") else eval(a, vars(rk))
        xs.append(x)
    planche(xs, sys.argv[1])
