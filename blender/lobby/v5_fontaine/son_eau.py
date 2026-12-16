# Son d'eau FAIT MAISON de la fontaine du lobby v5 (agent FONTAINE, 2026-12-13) : synthèse pure (numpy), aucun
# enregistrement extérieur. Boucle sans couture de 16 s, mono 44,1 kHz 16 bits, douce (pic -6 dB).
#   - le « chhh » de la lame d'eau : bruit filtré (250 Hz - 5 kHz, pente rose), souffle lent ;
#   - le corps grave de l'eau qui tombe dans le bassin : bruit passe-bas (< 300 Hz), léger ;
#   - le babil : des milliers de petites bulles (sinus amorti dont la note monte un peu : bulle de Minnaert) ;
#   - quelques « plic » plus nets (gouttes) et de petites gerbes (arrivée des jets).
# Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I son_eau.py [fichier.wav]
import os, sys, struct
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "son", "fontaine_eau.wav")
SR = 44100
L = 16.0          # durée de la boucle (s)
X = 1.5           # fondu enchaîné du raccord (s)
N = int((L + X) * SR)
rng = np.random.default_rng(1213)


def filtre(sig, bas=None, haut=None, pente=0.0, douceur=0.15):
    """filtre en fréquence (FFT) : passe-haut 'bas' Hz, passe-bas 'haut' Hz (bords doux), pente en dB/octave"""
    F = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1.0 / SR)
    g = np.ones_like(f)
    if bas:
        g *= 1.0 / (1.0 + (bas / np.maximum(f, 1.0)) ** 4)
    if haut:
        g *= 1.0 / (1.0 + (np.maximum(f, 1.0) / haut) ** 4)
    if pente:
        g *= (np.maximum(f, 20.0) / 1000.0) ** (pente / 6.02)
    return np.fft.irfft(F * g, len(sig))


def lent(n, fmax):
    """courbe lente aléatoire (0..1) : bruit passe-bas très bas"""
    c = filtre(rng.standard_normal(n), haut=fmax)
    c = (c - c.min()) / (c.max() - c.min() + 1e-9)
    return c


def bulle(f0, tau, montee, amp):
    """une bulle : sinus amorti, la note monte (bulle de Minnaert qui remonte)"""
    n = int(tau * 6 * SR)
    t = np.arange(n) / SR
    f = f0 * (1.0 + montee * t / tau)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t / tau) * (1 - np.exp(-t / 0.0006))
    return amp * np.sin(phase) * env


def ajouter(sig, morceau, debut):
    fin = min(len(sig), debut + len(morceau))
    sig[debut:fin] += morceau[:fin - debut]


son = np.zeros(N)

# 1) le chhh de la lame (pente rose), qui respire doucement
chhh = filtre(rng.standard_normal(N), bas=250, haut=5200, pente=-3.0)
chhh /= np.abs(chhh).max()
son += chhh * (0.75 + 0.25 * lent(N, 1.2)) * 0.22

# 2) le corps grave
grave = filtre(rng.standard_normal(N), bas=60, haut=300)
grave /= np.abs(grave).max()
son += grave * (0.8 + 0.2 * lent(N, 0.8)) * 0.16

# 3) le babil : petites bulles (environ 170 par seconde), quelques-unes plus fortes
nb = int(170 * (L + X))
for _ in range(nb):
    f0 = float(np.exp(rng.uniform(np.log(650), np.log(3600))))
    tau = rng.uniform(0.0025, 0.009)
    amp = 0.012 * float(rng.pareto(2.6) + 0.4)
    ajouter(son, bulle(f0, tau, rng.uniform(0.05, 0.35), min(amp, 0.09)), int(rng.uniform(0, N - 1)))

# 4) les « plic » (gouttes nettes), environ 4 par seconde, doux
for _ in range(int(4 * (L + X))):
    f0 = float(np.exp(rng.uniform(np.log(900), np.log(2300))))
    ajouter(son, bulle(f0, rng.uniform(0.012, 0.03), rng.uniform(0.4, 0.9), rng.uniform(0.035, 0.07)),
            int(rng.uniform(0, N - 1)))

# 5) petites gerbes (arrivée des jets) : bruit aigu court, environ 2,5 par seconde
for _ in range(int(2.5 * (L + X))):
    n = int(rng.uniform(0.05, 0.12) * SR)
    t = np.arange(n) / SR
    g = filtre(rng.standard_normal(n), bas=1400, haut=7000) * np.exp(-t / rng.uniform(0.02, 0.05))
    g *= (1 - np.exp(-t / 0.002))
    ajouter(son, g / (np.abs(g).max() + 1e-9) * rng.uniform(0.03, 0.06), int(rng.uniform(0, N - 1)))

# douceur générale : on enlève le très aigu (son « doux », pas de sifflement)
son = filtre(son, bas=40, haut=7500)

# boucle sans couture : les X premières secondes = fondu entre la fin (après L) et le début
nL, nX = int(L * SR), int(X * SR)
th = np.linspace(0, np.pi / 2, nX)
boucle = son[:nL].copy()
boucle[:nX] = son[nL:nL + nX] * np.cos(th) + son[:nX] * np.sin(th)

boucle *= 0.5 / np.abs(boucle).max()         # pic à -6 dB
pcm = (np.clip(boucle, -1, 1) * 32767).astype("<i2")
os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
with open(SORTIE, "wb") as f:
    data = pcm.tobytes()
    f.write(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVE")
    f.write(b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, SR, SR * 2, 2, 16))
    f.write(b"data" + struct.pack("<I", len(data)) + data)
rms = float(np.sqrt(np.mean(boucle ** 2)))
print("écrit", SORTIE, "%.1f s" % L, "rms %.3f" % rms, "saut au raccord %.4f" % abs(boucle[-1] - boucle[0]))
