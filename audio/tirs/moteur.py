# -*- coding: utf-8 -*-
"""
SIX SHOTS : le moteur commun des tirs (synthèse numpy, aucun enregistrement).

Ce qui fait un coup de feu, et que chaque fonction d'ici reproduit :
  onde()    l'onde de choc de la bouche (Friedlander) : elle monte en moins de 0,1 ms, redescend en 0,3 à 6 ms et passe sous zéro ;
            plus le calibre est gros, plus elle est longue. C'est elle, très asymétrique, qui fait « réel ».
  gaz()     le souffle turbulent : un bruit découpé en bandes, chaque bande s'éteint à sa vitesse (les aigus d'abord) : il s'assombrit tout seul.
  masse()   le corps grave, qui chute en fréquence et sature un peu (ses harmoniques s'entendent aussi sur un téléphone).
  piece()   quelques réflexions franches, puis un champ diffus qui s'assombrit.
Le reste (modes, cordes, bulles, voix, grains...) sert aux signatures.

Les niveaux se donnent en dB PERÇUS : Piste(y, t, db) met d'abord la couche à force 1 (le plus fort RMS pondéré K sur 25 ms), donc
« -6 » veut dire la même chose pour un claquement et pour un grondement.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mesures import SR, N, pond_k, sonie300, rms_env, franchise, ICI  # noqa: E402,F401


def alea(*g):
    return np.random.default_rng([int(v) for v in g])


def T(d):
    return np.arange(N(d)) / SR


def _nf(n):
    return 1 << int(np.ceil(np.log2(n + 4096)))


def norm(x):
    return x / (np.abs(x).max() + 1e-12)


def convol(a, b):
    n = len(a) + len(b) - 1
    Nf = 1 << int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(a, Nf) * np.fft.rfft(b, Nf), Nf)[:n]


_BUT = {1: [], 2: [1.41421356], 3: [1.0], 4: [0.76536686, 1.84775907]}


def filtre(x, lo=None, hi=None, ordre=2):
    """Passe-bande CAUSAL (Butterworth) : rien n'arrive avant l'attaque."""
    n = len(x)
    Nf = _nf(n)
    f = np.fft.rfftfreq(Nf, 1 / SR)
    H = np.ones(len(f), complex) / (1 + (f / 19500.0) ** 16)
    for fc, haut in ((lo, True), (hi, False)):
        if not fc:
            continue
        s = -1j * (fc / np.maximum(f, 1e-3)) if haut else 1j * f / fc
        h = np.ones(len(f), complex)
        if ordre in (1, 3):
            h = h / (1 + s)
        for q in _BUT[ordre]:
            h = h / (s * s + q * s + 1)
        H = H * h
    return np.fft.irfft(np.fft.rfft(x, Nf) * H, Nf)[:n]


def interp_log(pts, f):
    pts = sorted(pts)
    return np.interp(np.log2(np.maximum(f, 1.0)), np.log2([p[0] for p in pts]), [p[1] for p in pts])


def courbe(t, pts, log=True):
    """Courbe passant par des points (temps, valeur) ; douce, en échelle logarithmique pour les fréquences."""
    tt, v = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
    k = np.clip(np.searchsorted(tt, t, "right") - 1, 0, len(tt) - 2)
    u = np.clip((t - tt[k]) / (tt[k + 1] - tt[k]), 0, 1)
    u = u * u * (3 - 2 * u)
    if log:
        return np.exp(np.log(v[k]) * (1 - u) + np.log(v[k + 1]) * u)
    return v[k] * (1 - u) + v[k + 1] * u


def fin(x, d=0.02):
    k = min(len(x), N(d))
    x = x.copy()
    if k > 0:
        x[len(x) - k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return x


def lent(r, n, hi, lo=0.0):
    """Modulation au hasard, douce (bruit très grave, écart-type 1)."""
    Nf = _nf(n)
    f = np.fft.rfftfreq(Nf, 1 / SR)
    X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * (f <= hi) * (f >= max(lo, 0.5))
    y = np.fft.irfft(X, Nf)[:n]
    return y / (y.std() + 1e-12)


# ============================================================ le coup de feu
def onde(tp, d=None, b=1.15, montee=0.00005, rebond=0.0):
    """Onde de choc : pic positif en `montee`, retour à zéro à `tp`, dépression plus longue. rebond : le sol la renvoie, adoucie."""
    d = d or min(0.12, tp * 14)
    t = T(d)
    p = (1 - t / tp) * np.exp(-b * t / tp) * np.clip(t / montee, 0, 1)
    if rebond:
        k = N(tp * 2.6 + 0.0012)
        p[k:] += rebond * filtre(p, None, 2600, 1)[:len(p) - k]
    return fin(p, d * 0.3)


def claque(r, tau=0.0015, lo=1200, hi=9500, d=0.05, brut=1.4, traine=0.40):
    """La déchirure de l'air : bruit large bande très court, fait de pointes (pas un souffle)."""
    n = N(d)
    x = r.standard_normal(n)
    x = np.sign(x) * np.abs(x) ** brut
    t = T(d)
    return fin(filtre(x * (np.exp(-t / tau) + traine * np.exp(-t / (5 * tau))) * (1 - np.exp(-(t / 0.00030) ** 2)), lo, hi), d * 0.3)


def gaz(r, d, niv, tau, ouv=None, queue=None, grain=1.25, clair=0.0):
    """Souffle turbulent : bandes d'une demi-octave. niv = [(Hz, dB)], tau = [(Hz, s)] extinction, ouv = [(Hz, s)] temps d'ouverture,
    queue = (part, facteur) : une deuxième extinction plus lente ; clair : dB par octave ajoutés au-dessus de 700 Hz (et aigus qui durent un peu plus)."""
    n = N(d)
    t = T(d)
    Nf = _nf(n)
    x = r.standard_normal(Nf)
    x = np.sign(x) * np.abs(x) ** grain
    X = np.fft.rfft(x)
    lf = np.log2(np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1.0))
    y = np.zeros(n)
    for c in np.log2(44.0) + np.arange(0, 8.6, 0.5):
        fc = 2 ** c
        g = interp_log(niv, fc) + clair * max(0.0, np.log2(fc / 700.0))
        if g < -38:
            continue
        b = np.fft.irfft(X * np.cos(np.clip((lf - c) / 0.5, -1, 1) * np.pi / 2) ** 2, Nf)[:n]
        b /= b.std() + 1e-12
        ta = interp_log(tau, fc) * (1 + 0.16 * clair * np.clip(np.log2(fc / 700.0), 0, 2))
        e = np.exp(-t / ta)
        if queue:
            e = (1 - queue[0]) * e + queue[0] * np.exp(-t / (ta * queue[1]))
        if ouv:
            o = max(float(interp_log(ouv, fc)), 2e-4)
            e *= 1 - np.exp(-(t / o) ** 1.6)
        y += b * e * 10 ** (g / 20)
    return fin(y * (1 - np.exp(-(t / 0.00045) ** 2)), min(0.03, d * 0.2))


def masse(f0, f1, tg, tau, d=None, sat=1.6, att=0.0006, tenue=0.0, asym=0.18):
    """Le poids : un grave qui chute de f0 à f1 (constante tg) et s'éteint en tau. sat : plus il y en a, plus on l'entend sur un petit haut-parleur."""
    d = d or min(1.0, tau * 7 + tenue)
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t / tg)
    e = (1 - np.exp(-t / att)) * np.exp(-np.maximum(t - tenue, 0) / tau)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * e
    if sat:
        s = (np.tanh(sat * (s + asym * e)) - np.tanh(sat * asym * e)) / np.tanh(sat)
    return fin(s, d * 0.15)


def detente(r, f=1200, tau=.016, d=.12, clair=1.5):
    """Le coup lui-même, court et dense, autour de f : ce que toutes les armes ont en commun, mais à la couleur de chacune."""
    return gaz(r, d, [(f / 14, -12), (f / 4, -2), (f, 0), (f * 2.6, -1), (f * 6, -9)], [(f / 12, tau * 2), (f, tau), (f * 6, tau * .5)], clair=clair, grain=1.45)


# ============================================================ matières
def modes(tab, d, r, contact=0.00018, jumeau=0.5, ecart=0.005, glisse=0.0, tg=0.04, monte=None, dec=1.0, h=1.0, fmax=8500, tire=0.006):
    """Un objet frappé : ses modes [(Hz, extinction s, poids)], chacun doublé d'un jumeau désaccordé (il frémit, il ne « bipe » pas).
    contact : durée du choc ; glisse : les modes partent plus haut (ou plus bas) et se posent ; monte : les aigus fleurissent après coup."""
    t = T(d)
    x = np.zeros(len(t))
    gl = 1 + glisse * np.exp(-t / tg)
    integ = np.cumsum(gl) / SR if glisse else t
    for f, ta, a in tab:
        f = f * h * (1 + r.uniform(-tire, tire))
        if f > fmax:
            continue
        e = np.exp(-t / (ta * dec))
        if monte:
            e = e * (1 - np.exp(-t / (monte * min(f / 1000.0, 3.0) + 1e-5)))
        x += a * e * np.sin(2 * np.pi * f * integ + r.uniform(-0.6, 0.6))
        if jumeau:
            x += jumeau * a * e * np.sin(2 * np.pi * f * (1 + ecart * r.uniform(0.5, 1.2) * r.choice([-1, 1])) * integ + r.uniform(-1.5, 1.5))
    m = N(0.004)
    tt = np.arange(m) / SR
    ex = np.exp(-tt / contact) * (0.6 + 0.8 * r.standard_normal(m))
    ex[0] += 1.5
    return fin(convol(x, ex)[:len(t)], d * 0.12)


def bruit_q(r, d, fc, q=2.0, grain=1.0, poids2=0.0):
    """Bruit étroit dont le centre suit la courbe fc (tableau), largeur constante en octaves (f/q). Aucun étalement dans le temps."""
    n = N(d)
    fc = np.broadcast_to(np.asarray(fc, float), (n,))
    fr = 2700.0
    u = np.cumsum(fc / fr)
    L = int(u[-1]) + 64
    Nf = _nf(L)
    x = r.standard_normal(Nf)
    x = np.sign(x) * np.abs(x) ** grain
    lf = np.log2(np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1.0) / fr)
    larg = 0.72 / q
    m = np.exp(-0.5 * (lf / larg) ** 2)
    if poids2:
        m += poids2 * np.exp(-0.5 * ((lf - 1.05) / (larg * 1.3)) ** 2)
    b = np.fft.irfft(np.fft.rfft(x) * m, Nf)
    b /= b.std() + 1e-12
    i = u.astype(int)
    w = u - i
    i = i + 2
    a0, a1, a2, a3 = b[i - 1], b[i], b[i + 1], b[i + 2]
    return a1 + 0.5 * w * (a2 - a0 + w * (2 * a0 - 5 * a1 + 4 * a2 - a3 + w * (3 * (a1 - a2) + a3 - a0)))


def corde(f, d, tau, r, pos=0.13, clair=1.0, inh=0.00018, tend=0.010, plectre=0.5, frise=0.0):
    """Corde pincée : partiels presque justes, éteints d'autant plus vite qu'ils sont hauts ; la hauteur part un peu haut et se pose.
    frise : la corde frôle le bois (les aigus reviennent, comme un shamisen)."""
    t = T(d)
    k = 1 + tend * np.exp(-t / 0.018)
    ph = 2 * np.pi * np.cumsum(k) / SR
    y = np.zeros(len(t))
    for n in range(1, int(min(40, 6500 / f)) + 1):
        fn = f * n * np.sqrt(1 + inh * n * n)
        a = abs(np.sin(np.pi * n * pos)) / n ** (1.25 / clair)
        ta = tau / (1 + (fn / (1500.0 * clair)) ** 1.3)
        e = np.exp(-t / ta)
        if frise:
            e = e + frise * (1 - np.exp(-t / 0.012)) * np.exp(-t / (0.35 * tau)) * np.exp(-((fn - 1900) / 1100.0) ** 2)
        y += a * e * np.sin(ph * fn + r.uniform(-0.4, 0.4))
    y = norm(y)
    if plectre:
        c = claque(r, 0.0011, 900, 5200, min(0.02, d))
        y[:len(c)] += plectre * norm(c)
    return fin(y * np.clip(t / 0.0002, 0, 1), d * 0.15)


def bulle(f0, r, monte=0.35):
    """Une bulle : elle chante f0 et monte un peu en crevant."""
    dd = 0.11 * f0 ** 0.9 + 0.0009 * f0 ** 1.5
    d = min(0.28, 6.5 / dd)
    t = T(d)
    f = f0 * (1 + monte * dd * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR + r.uniform(0, 6.28)) * np.exp(-dd * t) * (1 - np.exp(-t / 0.0004))


def grains(d, instants, fabrique):
    """Pose un petit son (et son gain) à chaque instant."""
    n = N(d)
    y = np.zeros(n)
    for i, t0 in enumerate(instants):
        g = fabrique(i, t0)
        a = N(t0)
        if a >= n or a < 0:
            continue
        m = min(len(g), n - a)
        y[a:a + m] += g[:m]
    return y


def tirage(r, n, a, b, prof=None):
    """n instants dans [a, b], plus serrés là où prof(u) est grand."""
    u = np.linspace(0, 1, 400)
    p = np.ones(400) if prof is None else np.maximum(prof(u), 1e-6)
    c = np.cumsum(p)
    c = (c - c[0]) / (c[-1] - c[0])
    return np.sort(a + (b - a) * np.interp(r.random(n), c, u))


def poisson(r, d, densite, puiss=1.6):
    """Impulsions au hasard (densite par seconde, tableau ou nombre), hauteurs très inégales."""
    n = N(d)
    lam = np.broadcast_to(np.asarray(densite, float), (n,)) / SR
    x = np.zeros(n)
    k = np.nonzero(r.random(n) < lam)[0]
    x[k] = r.exponential(1.0, len(k)) ** puiss * r.choice([-1, 1], len(k))
    return x


def resonne(x, tab):
    """Fait sonner des résonances [(Hz, extinction, poids)] par un signal quelconque."""
    d = min(len(x) / SR, 6 * max(t for _, t, _ in tab))
    t = T(d)
    ir = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / ta) for f, ta, a in tab)
    return convol(x, ir)[:len(x)]


def voix(r, d, f0, formants, souffle=0.5, rude=0.2, sub=0.0, pente=1.15, voise=1.0, fmax=5200):
    """Une gorge : f0 (courbe), formants = [(courbe Hz, largeur Hz, poids)]. rude : la voix racle ; sub : l'octave du dessous."""
    n = N(d)
    f0 = np.broadcast_to(f0, (n,)) * (1 + 0.012 * lent(r, n, 22))
    F = [(np.broadcast_to(np.asarray(fo, float), (n,)), lg, a) for fo, lg, a in formants]
    ph = 2 * np.pi * np.cumsum(f0) / SR
    y = np.zeros(n)
    if voise:
        for h in range(1, int(fmax / f0.min()) + 1):
            fh = h * f0
            g = sum(a / np.sqrt(1 + ((fh - fo) / (0.5 * lg)) ** 2) for fo, lg, a in F) + 0.02
            y += g * h ** -pente * np.sin(h * ph + r.uniform(0, 6.28)) * (fh < fmax)
            if sub:
                fs = (h - 0.5) * f0
                g = sum(a / np.sqrt(1 + ((fs - fo) / (0.5 * lg)) ** 2) for fo, lg, a in F)
                y += sub * g * h ** -pente * np.sin((h - 0.5) * ph + r.uniform(0, 6.28))
        y = y / (y.std() + 1e-12)
        if rude:
            y *= np.exp(rude * lent(r, n, 75, 18))
    s = np.zeros(n)
    for fo, lg, a in F:
        s += a * bruit_q(r, d, fo, np.clip(fo.mean() / (1.6 * lg), 0.9, 7))
    s = s / (s.std() + 1e-12) * ((0.55 + 0.45 * np.clip(np.sin(ph), -0.3, 1)) if voise else 1)
    return voise * y + souffle * s


def chirp_glace(r, f_haut, f_bas, tau_c, tau_e, d=0.09):
    """La glace épaisse qui se fend : les aigus courent plus vite que les graves dans la plaque, donc le choc s'étale en une chute très rapide."""
    t = T(d)
    f = np.maximum(f_haut / (1 + t / tau_c) ** 2, f_bas)
    y = np.zeros(len(t))
    for k, a in ((1.0, 1.0), (1.37, 0.6), (1.83, 0.4)):
        y += a * np.sin(2 * np.pi * np.cumsum(f * k) / SR + r.uniform(0, 6.28))
    return fin(y * np.exp(-t / tau_e) * (1 + 0.5 * lent(r, len(t), 400)), d * 0.3)


def peigne(x, ret, g=0.7):
    """Peigne résonant dont le retard (s) bouge : le souffle prend une couleur qui glisse (phase, tuyère)."""
    n = len(x)
    D = np.maximum(ret * SR, 6.0)
    y = np.zeros(n + 2)
    i = int(D.max()) + 2
    y[:i] = x[:i]
    b = int(D.min()) - 2
    while i < n:
        j = np.arange(i, min(n, i + b))
        u = j - D[j]
        k = u.astype(int)
        w = u - k
        y[j] = x[j] + g * (y[k] * (1 - w) + y[k + 1] * w)
        i += b
    return y[:n]


def sature(x, g=2.0, biais=0.0):
    """Saturation sans repliement (suréchantillonnée 4 fois)."""
    n = len(x)
    Nf = _nf(n)
    X = np.fft.rfft(x, Nf)
    Y = np.zeros(2 * Nf + 1, complex)
    Y[:len(X)] = X
    y = np.fft.irfft(Y, 4 * Nf) * 4
    y = np.tanh(g * y + biais) - np.tanh(biais)
    Z = np.fft.rfft(y)[:len(X)] / 4
    f = np.fft.rfftfreq(Nf, 1 / SR)
    return np.fft.irfft(Z / (1 + (f / 18500.0) ** 24), Nf)[:n] / np.tanh(g)


def piece(x, r, coups=(), diffus=None, tau=((100, .10), (1000, .09), (6000, .04)), pre=0.012, lo=150, hi=6000):
    """Le lieu : réflexions [(ms, dB, coupure Hz)] puis champ diffus (dB, par rapport au son direct)."""
    n = len(x)
    y = np.zeros(n)
    for ms, db, fc in coups:
        k = N(ms / 1000.0)
        if k < n:
            y[k:] += filtre(x, 60, fc, 2)[:n - k] * 10 ** (db / 20)
    if diffus is not None:
        d = min(n / SR, 5 * max(v for _, v in tau))
        ir = gaz(r, d, [(lo / 2, -14), (lo, 0), (hi, 0), (hi * 2, -18)], tau, ouv=[(50, 0.006), (12000, 0.004)], grain=1.0)
        ir = ir / np.sqrt((ir ** 2).sum())
        w = convol(x, ir)[:n]
        k = N(pre)
        y[k:] += w[:n - k] * 10 ** (diffus / 20)
    return x + y


def egaliser(x, grave, creux, clair):
    """Trois réglages doux et causals : étagère sous 150 Hz, cloche à 330 Hz (la boue), étagère au-dessus de 1,4 kHz (la présence)."""
    n = len(x)
    Nf = _nf(n)
    f = np.fft.rfftfreq(Nf, 1 / SR)
    s = 1j * f
    A = 10 ** (grave / 20)
    H = (s + 150 * A) / (s + 150)
    A = 10 ** (clair / 20)
    H = H * (A * s + 1400) / (s + 1400)
    A = 10 ** (creux / 40)
    q = s / 330
    H = H * (q * q + q * A * 0.9 + 1) / (q * q + q / A * 0.9 + 1)
    return np.fft.irfft(np.fft.rfft(x, Nf) * H, Nf)[:n]


# ============================================================ la piste et la finition
def force(y):
    return rms_env(pond_k(np.pad(y, (0, 2048))), 0.025).max() + 1e-12


# les couches qui sont L'ATTAQUE (moins de 6 ms après le départ) : la finition règle leur poids d'un seul bouton
CHOCS = ("onde", "claquement", "fouet", "retour du fouet", "bang", "déchirure", "dard", "éclair", "froid", "fente", "amorçage",
         "fer forgé", "dernière lumière", "coque", "piqûre", "premier coup", "silex")


class Piste:
    def __init__(self, d):
        self.choc = np.zeros(N(d))
        self.corps = np.zeros(N(d))
        self.lieu = None
        self.vise = (34, 28)                # couleur visée : % de l'énergie sous 180 Hz, % au-dessus de 1,4 kHz (300 premières ms)
        self.coup = 4.0                     # le coup (20 premières ms) domine tout ce qui suit d'autant de dB
        self.sonie = SONIE                  # les tirs pleins de silences visent 0,6 dB de moins (contrat : +-0,8) pour ne pas être écrasés
        self.creux = -3.5                   # dB à 330 Hz (la boue)
        self.couches = []

    def __call__(self, y, t=0.0, db=0.0, nom=""):
        a = N(t)
        m = min(len(y), len(self.corps) - a)
        if m > 0:
            z = y[:m] * (10 ** (db / 20) / force(y))
            if m < len(y):
                z = fin(z, min(0.03, m / SR))
            att = t < 0.006 and any(nom.startswith(c) for c in CHOCS)
            (self.choc if att else self.corps)[a:a + m] += z
            self.couches.append((nom, t, db, z, att))
        return self

    def sur(self, fn):
        """Le lieu (réflexions, salle) : s'applique à l'attaque et au corps, chacun de son côté (même hasard)."""
        self.lieu = fn
        return self


SONIE = -14.0          # LUFS sur 300 ms (Water Gun : -12,3, mais son jet dure plus longtemps qu'un coup sec : 1,7 dB de marge pour le punch)
CRETE = -1.0


def finir(p, sonie=None, pousse=5.0, avant=0.0095):
    """Même force pour tous, sans écraser. La saturation finale tourne autour de 5 dB (l'attaque s'arrondit un peu, comme à l'enregistrement
    d'un vrai tir) ; ce qu'on cherche, c'est surtout le POIDS DE L'ATTAQUE qui donne la bonne sonie.
    La crête finit toujours dans les 12 premières ms, à -1 dBFS.
    Trois réglages suivent ce que demande la Piste : `vise` (grave et clair), `coup` (les 20 premières ms dominent la suite), `sonie`.
    Renvoie (son, poids de l'attaque, saturation, étagère grave, étagère claire, appui du coup), tout en dB."""
    sonie = p.sonie if sonie is None else sonie

    def lieu(x):
        return filtre(p.lieu(x, alea(5, len(x))) if p.lieu else x, 32, 11500, 2)
    C0, B0 = lieu(p.choc), lieu(p.corps)
    n = len(B0)
    t = np.arange(n) / SR
    k = N(avant)
    m = N(0.003)
    w = np.hanning(2 * m + 1)
    w = w / w.sum()

    def parts(y):
        S = np.abs(np.fft.rfft(y[:N(0.3)], 32768)) ** 2
        f = np.fft.rfftfreq(32768, 1 / SR)
        return 100 * S[f < 180].sum() / S.sum(), 100 * S[f > 1400].sum() / S.sum()

    queue = [0.0]                                          # extinction ajoutée à la queue par le dernier rendu entier

    def rendre(a, g, court=False):
        """court : les 340 premières ms seulement (la sonie n'en regarde que 300), deux fois plus vite pendant la recherche."""
        m1 = N(.34) if court else None
        y = (C[:m1] * 10 ** (a / 20) + B[:m1]) * elan[:m1]
        y = y / (np.abs(y[:k]).max() + 1e-12)
        y = sature(y * 10 ** (g / 20), 1.0)
        tete = np.abs(y[:k]).max()
        e = np.abs(y)
        if e[k:].max() > 0.94 * tete:                      # ce qui dépasserait l'attaque plus tard est retenu doucement
            vue = np.lib.stride_tricks.sliding_window_view(np.pad(e, m), 2 * m + 1).max(1)
            q = np.minimum(1, 0.94 * tete / (vue + 1e-9))
            q[:k] = np.maximum(q[:k], 1)
            y = y * np.minimum(np.convolve(np.pad(q, m, mode="edge"), w, "valid"), 1)
        y = filtre(y, None, 10800, 3)
        y[:N(0.0001)] *= np.linspace(0, 1, N(0.0001))
        if not court:
            y = fin(y, 0.04)
        y = y / np.abs(y).max()
        i0 = N(0.43)                                       # la queue ne couvre jamais le tir suivant : 21 dB sous la crête à 0,43 s
        if court:
            y = y * np.exp(-queue[0] * np.maximum(t[:m1] - 0.16, 0))
            return y * 10 ** (CRETE / 20)
        queue[0] = 0.0
        if n > i0 and np.abs(y[i0:]).max() > 0.089:
            kmin, kmax = 0.0, 30.0
            u = np.maximum(t - 0.16, 0)
            for _ in range(9):
                km = 0.5 * (kmin + kmax)
                if np.abs(y[i0:] * np.exp(-km * u[i0:])).max() > 0.089:
                    kmin = km
                else:
                    kmax = km
            queue[0] = kmax
            y = y * np.exp(-kmax * u)
        return y * 10 ** (CRETE / 20)

    def reglage(v):
        """v > 0 : son trop maigre, l'attaque pèse moins et la saturation monte un peu ; v < 0 : trop épais, l'inverse."""
        return -v, pousse + (0.6 if v > 0 else 0.35) * v
    grave, clair, pousse_coup = -3.0, 3.0, 2.0
    for tour in range(3):                                  # couleur, puis force, trois fois : les deux réglages se répondent
        elan = 1 + (10 ** (pousse_coup / 20) - 1) * np.exp(-(t / .024) ** 2)
        C, B = egaliser(C0, grave, p.creux, clair), egaliser(B0, grave, p.creux, clair)
        lo, hi = -14.0, 20.0
        for _ in range(7 if tour < 2 else 11):
            mi = 0.5 * (lo + hi)
            if sonie300(rendre(*reglage(mi), court=True)) < sonie:
                lo = mi
            else:
                hi = mi
        a, g = reglage(0.5 * (lo + hi))
        if tour < 2:
            y = rendre(a, g)
            L, H = parts(y)
            pousse_coup = float(np.clip(pousse_coup + 1.25 * (p.coup - franchise(y)), 0, 15))
            dec = lambda v, c: 10 * np.log10((c / (100.0 - c)) / (max(v, .2) / (100.0 - min(v, 99.5))))
            grave = float(np.clip(grave + 0.9 * dec(L, p.vise[0]), -14, 5))
            clair = float(np.clip(clair + 0.9 * dec(H, p.vise[1]), -5, 13))
    return rendre(a, g), a, g, grave, clair, pousse_coup
