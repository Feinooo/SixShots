# -*- coding: utf-8 -*-
"""
SIX SHOTS, mission COUTEAUX : boîte à outils des sons du MONARCH (WINGBEAT) et du QUICKDRAW.
Synthèse numpy seulement : aucun enregistrement, aucun son repris d'ailleurs. Importé par monarch_sons.py et par
../quickdraw/quickdraw_sons.py. Ne lit et n'écrit rien tout seul.

1. synthèse : contact métallique (choc de Hertz + rugosité -> modes amortis), souffles, ailes, lames de bois et verre
2. mastering : pièce courte, retrait des aigus, niveau par la sonie (jamais au-dessus de la crête demandée)
3. mesures : sonie (pondération K de la norme BS.1770, sans porte), attaques À L'AVEUGLE, bandes, silence
4. images : enveloppe en dB + spectrogramme en fréquence logarithmique, avec les instants demandés et mesurés
"""
import math, os, struct, wave, zlib
import numpy as np

SR = 44100


# ============================================================ BASE
def N(d):
    return int(round(d * SR))


def T(d):
    return np.arange(N(d)) / SR


def db(v):
    return 20 * np.log10(np.maximum(np.abs(v), 1e-9))


def lin(v):
    return 10 ** (v / 20)


def alea(graine):
    """Un hasard à soi par élément : refaire un seul son ne change pas les autres."""
    return np.random.default_rng(graine)


def norm(x):
    m = np.max(np.abs(x)) if len(x) else 0
    return x / m if m > 0 else x


def convol(a, b):
    n = len(a) + len(b) - 1
    M = 1 << int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(a, M) * np.fft.rfft(b, M), M)[:n]


def bande(x, lo=None, hi=None, pente=0.3):
    """Passe-bande doux, phase nulle. pente en octaves (large = aucun pré-écho audible)."""
    n = len(x)
    M = 1 << int(np.ceil(np.log2(2 * n + 2048)))
    f = np.maximum(np.fft.rfftfreq(M, 1 / SR), 1.0)
    lf = np.log2(f)
    m = np.ones_like(f)
    if lo:
        m /= 1 + np.exp(-(lf - np.log2(lo)) / pente)
    if hi:
        m /= 1 + np.exp((lf - np.log2(hi)) / pente)
    return np.fft.irfft(np.fft.rfft(x, M) * m, M)[:n]


def causal(x, lo=None, hi=None, ordre=2):
    """Passe-bande causal (sections du 2e ordre de Butterworth) : rien ne sort AVANT l'attaque. Pour les chocs."""
    y = x
    for _ in range(ordre // 2):
        if hi:
            y = biquad(y, *_rbj("lp", hi))
        if lo:
            y = biquad(y, *_rbj("hp", lo))
    return y


def _rbj(sorte, f, q=0.7071, gain=0.0):
    w = 2 * math.pi * f / SR
    c, s = math.cos(w), math.sin(w)
    al = s / (2 * q)
    if sorte == "lp":
        b = [(1 - c) / 2, 1 - c, (1 - c) / 2]
        a = [1 + al, -2 * c, 1 - al]
    elif sorte == "hp":
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        a = [1 + al, -2 * c, 1 - al]
    else:                                                       # "cloche"
        A = 10 ** (gain / 40)
        b = [1 + al * A, -2 * c, 1 - al * A]
        a = [1 + al / A, -2 * c, 1 - al / A]
    return [v / a[0] for v in b], [1.0, a[1] / a[0], a[2] / a[0]]


def biquad(x, b, a):
    """Filtre du 2e ordre par sa réponse impulsionnelle (numpy n'a pas lfilter ; assez longue pour nos fréquences)."""
    L = min(len(x) + 1, 8192)
    h = np.zeros(L)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(L):
        v = 1.0 if i == 0 else 0.0
        y = b[0] * v + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1, y2, y1 = x1, v, y1, y
        h[i] = y
    return convol(x, h)[:len(x)]


class Piste:
    """Une piste où l'on pose des couches. garde : nom de la couche -> signal seul (pour les bilans)."""

    def __init__(self, duree):
        self.x = np.zeros(N(duree))
        self.couches = []

    def poser(self, y, t=0.0, gain=1.0, nom=""):
        i = N(t)
        a = max(0, -i)
        i = max(i, 0)
        n = min(len(y) - a, len(self.x) - i)
        if n > 0:
            self.x[i:i + n] += gain * y[a:a + n]
            self.couches.append((nom, t, gain * np.max(np.abs(y[a:a + n])), gain ** 2 * np.sum(y[a:a + n] ** 2)))
        return self

    def bilan(self):
        tot = sum(c[3] for c in self.couches) + 1e-12
        pk = np.max(np.abs(self.x)) + 1e-12
        return "\n".join("      %-34s t=%.3f  crête %6.1f dB  énergie %5.1f %%" % (n, t, db(c / pk), 100 * e / tot)
                         for n, t, c, e in sorted(self.couches, key=lambda c: -c[3]))


# ============================================================ MÉTAL
def choc(d, duree_contact, rugosite, r, lo=None, hi=None):
    """La force du contact entre deux pièces : une bosse très courte (Hertz : sin^1,5) + un grain de bruit (les surfaces ne
    sont pas lisses). duree_contact : 0,08 ms = acier dur sur acier, vif ; 0,5 ms = contact mou, feutré."""
    x = np.zeros(N(d))
    k = max(3, N(duree_contact))
    x[:k] += np.sin(np.pi * (np.arange(k) + 0.5) / k) ** 1.5
    m = N(0.004)
    g = r.standard_normal(m) * np.exp(-np.arange(m) / SR / max(duree_contact * 1.6, 0.00018))
    x[:m] += rugosite * g
    return causal(x, lo, hi) if lo or hi else x


def modes(liste, d, r, hauteur=1.0, duree=1.0, frisson=0.0022, jumeau=0.45, fmax=9000.0):
    """Réponse de la pièce : (fréquence, constante de temps s, poids). Chaque mode a un jumeau à peine désaccordé, qui le fait
    frémir : c'est ce qui sépare une vraie pièce de métal d'un bip."""
    t = T(d)
    y = np.zeros_like(t)
    for f, tau, a in liste:
        f = f * hauteur * (1 + r.uniform(-0.003, 0.003))
        if f > fmax:
            continue
        tau = tau * duree
        y += a * np.sin(2 * np.pi * f * t + r.uniform(0, 0.6)) * np.exp(-t / tau)
        f2 = f * (1 + frisson * r.uniform(0.6, 1.4) * r.choice([-1, 1]))
        y += jumeau * a * np.sin(2 * np.pi * f2 * t + r.uniform(0, 6.28)) * np.exp(-t / (tau * r.uniform(0.7, 0.95)))
    return y


def nuee_modes(graine, n, lo, hi, tau, poids):
    """Les petits modes serrés d'une vraie pièce : ils remplissent entre les modes principaux et effacent l'effet « note »."""
    r = alea(graine)
    return [(float(f), float(tau * (2500 / f) ** 0.6 * r.uniform(0.7, 1.3)), float(poids * r.uniform(0.4, 1.0)))
            for f in np.exp(np.linspace(np.log(lo), np.log(hi), n) + r.uniform(-0.05, 0.05, n))]


def varier(liste, r, dB=1.0):
    """La même pièce, frappée un peu ailleurs : le poids de chaque mode bouge de dB au plus."""
    return [(f, tau, a * lin(r.uniform(-dB, dB))) for f, tau, a in liste]


def frappe(liste, d, r, contact=0.00012, rugosite=0.5, **k):
    """Un objet frappé : la force du contact excite ses modes. La raideur du contact règle seule la clarté, comme en vrai."""
    return norm(convol(choc(d, contact, rugosite, r), modes(liste, d, r, **k))[:N(d)])


def tic_bruit(r, lo, hi, tau, d=0.012):
    """La pointe d'attaque : un grain de bruit de moins d'une milliseconde. Causal : rien avant l'instant du contact."""
    y = r.standard_normal(N(d)) * np.exp(-T(d) / tau)
    return norm(causal(y, lo, hi))


def masse(f0, f1, tau, d=0.12, glisse=0.010):
    """Le poids : un grave très court dont la hauteur tombe. Démarre à zéro, donc sans clic."""
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t / glisse)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau)
    return norm(y)


def paume(r, d=0.10, tau=0.012, lo=90, hi=750):
    """Peau et chair qui reçoivent le manche : bruit grave, mou, sans hauteur."""
    t = T(d)
    y = r.standard_normal(len(t)) * (1 - np.exp(-t / 0.0011)) * np.exp(-t / tau)
    return norm(causal(y, lo, hi, 2))


# ============================================================ AIR
def cloche(n, pic, montee, chute):
    """Enveloppe d'un souffle : montée en sin², sommet à pic (s), chute exponentielle ; 0 au départ."""
    t = np.arange(n) / SR
    a = np.sin(0.5 * np.pi * np.clip((t - (pic - montee)) / montee, 0, 1)) ** 2
    return a * np.where(t > pic, np.exp(-(t - pic) / chute), 1.0)


def bruit_mobile(r, d, centre, largeur=1.0, pente=0.35, fen=1024, pas=256):
    """Bruit dont la bande bouge : centre(t) en Hz, largeur en octaves de part et d'autre."""
    n = N(d)
    w = np.hanning(fen)
    x = np.concatenate([np.zeros(fen), r.standard_normal(n), np.zeros(fen)])
    y, p = np.zeros_like(x), np.zeros_like(x)
    lf = np.log2(np.maximum(np.fft.rfftfreq(fen, 1 / SR), 1.0))
    for a in range(0, len(x) - fen, pas):
        c = np.log2(centre((a - fen / 2) / SR))
        m = 1 / (1 + np.exp(-(lf - c + largeur) / pente)) / (1 + np.exp((lf - c - largeur) / pente))
        y[a:a + fen] += np.fft.irfft(np.fft.rfft(x[a:a + fen] * w) * m, fen) * w
        p[a:a + fen] += w ** 2
    y = (y / np.maximum(p, 1e-3))[fen:fen + n]
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-12)


def lisse(e, fen):
    k = max(1, N(fen))
    return np.convolve(e, np.ones(k) / k, mode="same")


def regler_forme(x, forme, fen=0.012, tours=3):
    """Le bruit a des bosses au hasard : on le recale sur la forme voulue, sinon le sommet entendu se promène."""
    for _ in range(tours):
        e = np.sqrt(lisse(x ** 2, fen))
        g = np.clip(forme / (e / (np.max(e) + 1e-12) + 1e-3), 0, 5)
        x = x * lisse(g, 0.004)
    return norm(x)


def aile(r, d=0.09, pic=0.022, ampleur=1.0, soie=0.10):
    """Un battement d'aile : une petite bouffée d'air (180 à 1 000 Hz) et un soupçon de soie (2 à 5 kHz, 20 dB dessous)."""
    n = N(d)
    corps = bande(r.standard_normal(n), 170 / ampleur ** 0.3, 950 / ampleur ** 0.5, 0.35)
    y = regler_forme(corps, cloche(n, pic, pic * 0.95, d * 0.20))
    s = bande(r.standard_normal(n), 2000, 5000, 0.3)
    s = regler_forme(s, cloche(n, pic * 1.15, pic * 0.8, d * 0.16))
    fond = np.linspace(1, 0, n) ** 0.5
    return norm((y + soie * s) * fond)


def soie(r, d, pic, lo=2000, hi=5000, chute=None):
    """Froissement d'aile seul : bruit doux de 2 à 5 kHz, sans attaque."""
    n = N(d)
    y = regler_forme(bande(r.standard_normal(n), lo, hi, 0.3), cloche(n, pic, pic * 0.98, chute or (d - pic) * 0.35))
    return y * np.clip((n - np.arange(n)) / N(0.015), 0, 1)


# ============================================================ BOIS ET VERRE
NOTES = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    return 440.0 * 2 ** ((NOTES[nom[0]] + ("#" in nom) + 12 * (int(nom[-1]) - 4)) / 12)


def lame_bois_verre(f, d, r, tenue=1.0, verre=0.5, maillet=0.5):
    """Une lame posée sur ses noeuds, moitié bois, moitié verre. Bois : partiels accordés 1 / 4 / 9,2, qui s'éteignent vite.
    Verre : 1 / 2,76 / 5,40, plus fins et plus longs. Maillet de feutre : contact long, donc jamais dur."""
    t = T(d)
    k = (f / 660.0) ** -0.35                                       # les lames graves sonnent plus longtemps
    y = np.zeros_like(t)
    bois = ((1.0, 0.130, 1.0), (3.98, 0.042, 0.34), (9.2, 0.012, 0.10))
    vit = ((1.0008, 0.165, 0.60), (2.756, 0.110, 0.36), (5.404, 0.045, 0.12))
    for part, poids in ((bois, 1.0), (vit, verre)):
        for h, tau, a in part:
            if f * h < 8500:
                y += poids * a * np.sin(2 * np.pi * f * h * t) * np.exp(-t / (tau * tenue * k))
    y *= 1 - np.exp(-t / 0.0011)
    y += maillet * 0.20 * masse(330, 210, 0.008, d, 0.006)
    y += maillet * 0.11 * tic_bruit(r, 500, 3200, 0.0014, d)
    return norm(y)


# ============================================================ MASTERING
def salle(x, r, duree=0.30, tau=0.055, envoi=0.07, lo=300, hi=6500, retard=0.007):
    """Une toute petite pièce (l'arme est contre soi). envoi = énergie renvoyée par rapport au son sec."""
    n = N(duree)
    ir = bande(r.standard_normal(n) * np.exp(-T(duree) / tau), lo, hi, 0.4)
    ir[:N(retard)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
    return x + envoi * convol(x, ir)[:len(x)]


def arrondi(x, seuil=0.6):
    """Arrondit les pointes au-dessus du seuil (tangente hyperbolique) sans toucher au reste."""
    a = np.abs(x)
    haut = a > seuil
    y = x.copy()
    y[haut] = np.sign(x[haut]) * (seuil + (1 - seuil) * np.tanh((a[haut] - seuil) / (1 - seuil)))
    return y


def tasser(x, dB):
    """Rapproche le corps du son de sa pointe : les crêtes de la première milliseconde sont arrondies de dB au plus. Sans ça un
    choc de synthèse n'est qu'une aiguille : fort sur le papier, maigre à l'oreille."""
    return norm(arrondi(norm(x) * lin(dB), 0.45))


def finir(x, sonie_=None, fen=None, crete=-1.0, hi=9500, queue=0.020, pointes=0.0):
    """Continu retiré, aigus > hi adoucis, pointes arrondies de `pointes` dB au plus, puis le niveau : la sonie demandée (sur
    la fenêtre fen : None = fichier entier, sinon la plus forte fenêtre de fen s), sans dépasser la crête. Fondus aux bords."""
    y = biquad(x, *_rbj("hp", 32.0))
    y = bande(y, None, hi, 0.22)
    if pointes > 0:
        y = arrondi(norm(y) * lin(pointes) * 0.86, 0.6)
    y = norm(y)
    k = N(0.00015)
    y[:k] *= np.linspace(0, 1, k)
    q = N(queue)
    y[-q:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, q))
    y = norm(y)
    g = lin(crete)
    if sonie_ is not None:
        g = min(g, lin(sonie_ - (sonie(y) if fen is None else sonie_max(y, fen))))
    return y * g


# ============================================================ MESURES
def ponderation_k(x):
    """Filtre K exact de la norme UIT-R BS.1770, appliqué en fréquence (étagère +4 dB, puis passe-haut)."""
    M = 1 << int(np.ceil(np.log2(len(x) + 8192)))
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(M))
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / SR)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    H1 = ((Vh + Vb * K / Q + K * K) + 2 * (K * K - Vh) * z + (Vh - Vb * K / Q + K * K) * z ** 2) / a0
    H1 /= 1 + 2 * (K * K - 1) / a0 * z + (1 - K / Q + K * K) / a0 * z ** 2
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = math.tan(math.pi * f0 / SR)
    a0 = 1 + K / Q + K * K
    H2 = (1 - 2 * z + z ** 2) / (1 + 2 * (K * K - 1) / a0 * z + (1 - K / Q + K * K) / a0 * z ** 2)
    return np.fft.irfft(np.fft.rfft(x, M) * H1 * H2, M)[:len(x)]


def sonie(x):
    """Sonie du fichier entier, sans porte (LUFS si le son durait)."""
    return -0.691 + 10 * np.log10(np.mean(ponderation_k(x) ** 2) + 1e-12)


def sonie_max(x, fen=0.1):
    """La plus forte sonie sur une fenêtre de fen s : ce qu'on ressent d'un son bref, quelle que soit la longueur du fichier."""
    y = ponderation_k(np.concatenate([np.zeros(N(fen)), x, np.zeros(N(fen))])) ** 2
    c = np.concatenate([[0], np.cumsum(y)])
    n = N(fen)
    return -0.691 + 10 * np.log10(np.max(c[n:] - c[:-n]) / n + 1e-12)


def energie_k(x):
    """Énergie totale pondérée K, en dB (indépendante de la longueur du fichier) : la « dose » d'un son bref."""
    return -0.691 + 10 * np.log10(np.sum(ponderation_k(x) ** 2) / SR + 1e-12)


def spectre(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    return np.fft.rfftfreq(len(x), 1 / SR), X


def part(x, lo, hi):
    """Part d'énergie entre lo et hi, en %."""
    f, X = spectre(x)
    return 100 * X[(f >= lo) & (f < hi)].sum() / (X.sum() + 1e-15)


def niveau_bande(x, lo, hi, fen=0.05):
    """Le plus fort niveau (dBFS efficace sur fen s) dans une bande : la portée d'un son."""
    y = bande(np.concatenate([np.zeros(N(fen)), x, np.zeros(N(fen))]), lo, hi, 0.08) ** 2
    c = np.concatenate([[0], np.cumsum(y)])
    n = N(fen)
    return 10 * np.log10(np.max(c[n:] - c[:-n]) / n + 1e-12)


def centre(x):
    f, X = spectre(x)
    return (f * X).sum() / (X.sum() + 1e-15)


def duree_utile(x, seuil=-30):
    """Durée pendant laquelle l'enveloppe (5 ms) reste au-dessus de seuil dB sous son sommet, à partir du sommet."""
    e = np.sqrt(lisse(x ** 2, 0.005))
    i = int(np.argmax(e))
    k = np.nonzero(e[i:] > e[i] * lin(seuil))[0]
    return k[-1] / SR


def sifflement(x, lo=1500, hi=9000, fen=2048):
    """Une raie qui dépasse ses voisines ET qui dure = un sifflement. Renvoie (dépassement dB, fréquence, durée s) du pire cas :
    la raie doit rester à plus de 12 dB au-dessus de la médiane des bandes voisines, et à moins de 30 dB du sommet du son."""
    pas = 256
    w = np.hanning(fen)
    y = np.concatenate([np.zeros(fen), x, np.zeros(fen)])
    f = np.fft.rfftfreq(fen, 1 / SR)
    S = np.array([np.abs(np.fft.rfft(y[a:a + fen] * w)) for a in range(0, len(y) - fen, pas)]) + 1e-9
    D = 20 * np.log10(S)
    haut = D.max()
    pire = (0.0, 0.0, 0.0)
    for k in np.nonzero((f >= lo) & (f <= hi))[0]:
        v = np.concatenate([D[:, max(k - 24, 0):k - 3], D[:, k + 4:k + 25]], axis=1)
        dep = D[:, k] - np.median(v, axis=1)
        ok = (dep > 12) & (D[:, k] > haut - 30)
        n = m = 0
        for o in ok:
            n = n + 1 if o else 0
            m = max(m, n)
        duree = m * pas / SR
        if m and duree > pire[2]:
            pire = (float(np.max(dep[ok])), float(f[k]), duree)
    return pire


def enveloppe(x, lo=None, hi=None, fen=0.0012):
    y = bande(x, lo, hi, 0.2) if lo or hi else x
    return np.sqrt(lisse(y ** 2, fen))


def attaques(x, lo=None, hi=None, seuil_db=-34, monte_db=7.0, ecart=0.012):
    """Détecteur À L'AVEUGLE : il ne connaît pas les instants demandés. Une attaque = l'enveloppe (1,2 ms) monte d'au moins
    monte_db par rapport au plus fort de ce qui sonnait 2 à 8 ms avant, et atteint seuil_db sous le sommet du fichier. L'instant rendu est le
    moment où l'enveloppe passe la moitié (-6 dB) de ce premier sommet."""
    av = N(0.012)
    y = np.concatenate([np.zeros(av), x, np.zeros(N(0.01))])
    e = enveloppe(y, lo, hi) + 1e-7
    top = e.max()
    L, trou = N(0.006), N(0.002)                                 # (2 ms de trou : le temps que l'attaque elle-même monte)
    dv = np.lib.stride_tricks.sliding_window_view(e, L)
    avant = np.concatenate([np.full(L + trou, e[0]), dv.max(axis=1)])[:len(e)]
    r = db(e) - db(np.maximum(avant, top * lin(seuil_db - 12)))
    out, i = [], L + trou
    while i < len(e):
        if r[i] > monte_db and e[i] > top * lin(seuil_db):
            fin = min(i + N(0.004), len(e))
            j = i + int(np.argmax(e[i:fin]))
            k = i
            while k > 0 and e[k] > 0.5 * e[j]:
                k -= 1
            while k < j and e[k] < 0.5 * e[j]:
                k += 1
            out.append(((k - av) / SR, float(db(e[j] / top))))
            i = j + N(ecart)
        else:
            i += 1
    return out


def sommet(x, t0, t1, lo=200, hi=6000, fen=0.012):
    """Sommet d'un souffle dans une fenêtre : maximum de l'enveloppe lissée."""
    e = np.sqrt(lisse(bande(x, lo, hi, 0.15) ** 2, fen))
    a, b = max(N(t0), 0), min(N(t1), len(e))
    return (a + int(np.argmax(e[a:b]))) / SR


# ============================================================ FICHIERS
def lire(chemin):
    with wave.open(chemin, "rb") as w:
        assert w.getframerate() == SR and w.getnchannels() == 1 and w.getsampwidth() == 2, chemin
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32767


def ecrire(chemin, x):
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.round(np.clip(x, -1, 1) * 32767)).astype("<i2").tobytes())


# ---- images : police 3 x 5, assez pour des chiffres et quelques lettres
_G = {"0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7), "3": (7, 1, 7, 1, 7), "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7),
      "6": (7, 4, 7, 5, 7), "7": (7, 1, 2, 2, 2), "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 7), ".": (0, 0, 0, 0, 2), "-": (0, 0, 7, 0, 0),
      "k": (4, 5, 6, 5, 5), "s": (3, 4, 2, 1, 6), "d": (1, 1, 7, 5, 7), "B": (6, 5, 6, 5, 6), " ": (0, 0, 0, 0, 0), "+": (0, 2, 7, 2, 0)}


def _texte(img, x, y, s, coul, e=2):
    for c in s:
        for j, l in enumerate(_G.get(c, (0,) * 5)):
            for i in range(3):
                if l >> (2 - i) & 1:
                    img[y + j * e:y + (j + 1) * e, x + i * e:x + (i + 1) * e] = coul
        x += 4 * e


def _png(chemin, img):
    h, w, _ = img.shape
    brut = b"".join(b"\x00" + img[y].astype(np.uint8).tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(chemin, "wb") as fic:
        fic.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                  + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


_CARTE = np.array([(6, 6, 18), (34, 16, 74), (110, 28, 108), (188, 55, 84), (240, 112, 34), (250, 188, 60), (252, 252, 200)], float)


def image(x, chemin, demandes=(), L=1300, plancher=-75):
    """Haut : enveloppe en dB (0 à -60 dBFS), trait blanc = efficace 3 ms. Bas : spectrogramme 60 Hz à 16 kHz (échelle log),
    fenêtre courte au-dessus de 1 kHz, longue en dessous. Traits verts : instants demandés. Bande 2,5 à 5 kHz repérée à droite."""
    H1, H2, G = 170, 430, 58
    n = len(x)
    img = np.zeros((H1 + H2 + 22, G + L + 12, 3)) + (12, 12, 16)
    e = np.sqrt(lisse(x ** 2, 0.003))
    for i in range(L):
        a, b = i * n // L, max((i + 1) * n // L, i * n // L + 1)
        p, m = db(np.max(np.abs(x[a:b]))), db(np.max(e[a:b]))
        for v, c in ((p, (60, 90, 140)), (m, (210, 225, 245))):
            h = int(np.clip((v + 60) / 60, 0, 1) * (H1 - 12))
            if h > 0:
                img[H1 - h:H1, G + i] = c
    for v in (0, -20, -40):
        y = H1 - int((v + 60) / 60 * (H1 - 12))
        img[y, G:G + L] = (70, 70, 82)
        _texte(img, 6, max(y - 5, 0), "%d" % v, (150, 150, 165))
    fs = 60 * (16000 / 60) ** (np.arange(H2) / (H2 - 1))
    tot = np.full((H2, L), -120.0)
    for fen, sel in ((4096, fs < 1000), (1024, fs >= 1000)):
        w = np.hanning(fen)
        y = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen)])
        k = fs / (SR / fen)
        k0 = np.floor(k).astype(int)
        for i in range(L):
            a = i * n // L
            S = np.abs(np.fft.rfft(y[a:a + fen] * w)) / (w.sum() / 2)
            D = 20 * np.log10(S + 1e-9)
            v = D[k0] * (1 - (k - k0)) + D[k0 + 1] * (k - k0)
            tot[sel, i] = v[sel]
    haut = max(tot.max(), -60)
    v = np.clip((tot - haut - plancher) / -plancher, 0, 1)[::-1] * (len(_CARTE) - 1)
    a = np.minimum(v.astype(int), len(_CARTE) - 2)
    img[H1 + 2:H1 + 2 + H2, G:G + L] = _CARTE[a] + (_CARTE[a + 1] - _CARTE[a]) * (v - a)[..., None]
    for f, nom in ((100, "100"), (200, "200"), (500, "500"), (1000, "1k"), (2000, "2k"), (5000, "5k"), (8000, "8k")):
        y = H1 + 2 + H2 - 1 - int(np.log(f / 60) / np.log(16000 / 60) * (H2 - 1))
        img[y, G - 6:G] = (200, 200, 210)
        img[y, G:G + L:6] = (110, 110, 125)
        _texte(img, 6, y - 5, nom, (170, 170, 185))
    y0, y1 = (H1 + 2 + H2 - 1 - int(np.log(f / 60) / np.log(16000 / 60) * (H2 - 1)) for f in (5000, 2500))
    img[y0:y1, G + L + 2:G + L + 8] = (230, 80, 80)
    pas = 0.02 if n / SR < 0.5 else 0.1
    for k in range(int(n / SR / pas) + 1):
        i = G + int(k * pas * SR / n * L)
        if i < G + L:
            img[H1 + 2 + H2:H1 + 8 + H2, i] = (200, 200, 210)
            if k % (5 if pas < 0.1 else (2 if n / SR > 1.3 else 1)) == 0:
                _texte(img, min(i - 8, G + L - 30), H1 + 10 + H2, "%.2f" % (k * pas) if pas < 0.1 else "%.1f" % (k * pas), (170, 170, 185))
    for t in demandes:
        i = G + int(t * SR / n * L)
        if G <= i < G + L:
            img[:14, i:i + 2] = (90, 255, 120)
            img[14:H1 + 2 + H2:5, i] = (90, 255, 120)
    _png(chemin, img)


# ============================================================ SONS.md
DOUX = ("aile", "fremit", "sommet", "souffle", "lame")          # instants d'un SOMMET (souffle, aile) ; tout le reste est une attaque
AILES = ("aile", "fremit")                                      # leur corps est sous 700 Hz : on les mesure là, à l'abri des tintements


def mesurer_instants(x, table, bandes=((300, 9000), (1500, 9000))):
    """Compare chaque instant demandé à la mesure. Attaques : détecteur à l'aveugle (réglages identiques pour tous les fichiers),
    l'attaque trouvée la plus proche. Souffles et ailes : sommet de l'enveloppe. Rend [(clé, demandé, mesuré ou None, méthode)]."""
    trouve = sorted({round(t, 4) for b in bandes for t, _ in attaques(x, *b[:2], **({"ecart": b[2]} if len(b) > 2 else {}))})
    out = []
    for cle, v in table.items():
        if cle in ("silence", "ecailles"):
            continue
        for i, t in enumerate(v if isinstance(v, tuple) else (v,)):
            nom = cle + (" %d" % (i + 1) if isinstance(v, tuple) else "")
            if cle == "depart":                                 # le souffle commence : premier instant au-dessus de -50 dBFS
                out.append((nom, t, float(np.argmax(np.sqrt(lisse(x ** 2, 0.004)) > lin(-50))) / SR, "début"))
            elif cle == "tinte":                                # fondu dans l'air du roulé : on le cherche dans SA bande (ré 6)
                y = np.sqrt(lisse(bande(x, 1110, 1240, 0.05) ** 2, 0.004))
                a, b = N(t - 0.05), N(t + 0.05)
                out.append((nom, t, t - 0.05 + float(np.argmax(y[a:b] > 0.5 * y[a:b].max())) / SR, "bande"))
            elif cle.startswith(AILES):
                out.append((nom, t, sommet(x, t - 0.030, t + 0.030, 200, 700), "sommet"))
            elif cle.startswith(DOUX):
                out.append((nom, t, sommet(x, t - 0.045, t + 0.045, 200, 6000, 0.02), "sommet"))
            else:
                p = min(trouve, key=lambda u: abs(u - t)) if trouve else None
                out.append((nom, t, p if p is not None and abs(p - t) < 0.03 else None, "attaque"))
    ferme = np.zeros(len(x), bool)
    for t in trouve:
        ferme[max(N(t - 0.005), 0):N(t + 0.005)] = True
    return out, 100 * ferme.mean(), trouve


def tableau(noms, dossier, instants, volume, jeu, **k):
    """Les lignes de SONS.md, mesurées sur les .wav écrits. Rend (lignes, pire écart d'attaque ms, pire écart de sommet ms)."""
    L = ["| Fichier | Durée | Crête | RMS | Sonie (fichier) | Sonie (100 ms) | > 8 kHz | 2,5-5 kHz | Volume conseillé | Sonie en jeu |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    D, pa, ps, hasard = [], (0, ""), (0, ""), []
    for nom in noms:
        x = lire(os.path.join(dossier, nom + ".wav"))
        v, fen = volume(nom, x), jeu[nom][1]
        L.append("| `%s` | %.2f s | %.1f | %.1f | %.1f | %.1f | %.2f %% | %.0f %% | **%.2f** | %.1f%s |" % (
            nom, len(x) / SR, db(np.max(np.abs(x))), db(np.sqrt(np.mean(x ** 2))), sonie(x), sonie_max(x), part(x, 8000, SR / 2),
            part(x, 2500, 5000), v, sonie_max(x, fen) + db(v), " (400 ms)" if fen > 0.2 else ""))
        M, h, _ = mesurer_instants(x, instants[nom], **k)
        hasard.append(h)
        D.append("| `%s` | %s |" % (nom, " ; ".join("%s %.3f -> %s" % (c, t, "**%.3f**" % (abs(m) if abs(m) < 5e-4 else m) if m is not None else "non trouvé") for c, t, m, _ in M)))
        for c, t, m, sorte in M:
            e = abs(m - t) * 1000 if m is not None else 999
            if sorte == "attaque" and e > pa[0]:
                pa = (e, nom + " " + c)
            if sorte != "attaque" and e > ps[0]:
                ps = (e, nom + " " + c)
    return L, ["| Fichier | Instants : demandé -> mesuré (s) |", "|---|---|"] + D, pa, ps, float(np.mean(hasard))


# Le Classic tel qu'on l'entend en jeu (volumes, vitesses et coupes de la table SONS d'ArenaJeu, réglage des effets à 1), mesuré le
# 31/12/2026 avec les fonctions ci-dessus. coupSwish et la sortie sont des sons du Creator Store : ils ne sont pas dans le dépôt,
# leurs chiffres sont donc notés ici ; les autres se remesurent sur les fichiers de audio/couteau_baril et audio/hollyquill.
CLASSIC = [("coup dans l'air (coupSwish x0,45, vitesse 0,8)", -8.3, -18.7, -24.7, -18.8), ("sortie complète (6 sons mélangés)", -4.2, -17.6, -22.0, -21.4),
           ("kill commun (kill_couteau x1,5)", 2.5, -5.7, -10.1, -10.1), ("finisher commun (finisher_couteau x1,4)", 1.9, -6.5, -9.4, -10.7),
           ("Hollyquill : HQK_Sortie x1", -4.8, -15.1, -17.2, -17.5), ("Hollyquill : HQK_Swish_1 x1", -3.0, -14.5, -20.2, -13.4)]


def tableau_classic():
    return ["| Référence, telle qu'entendue en jeu | Crête | Sonie 100 ms | Sonie 400 ms | 200 Hz-6 kHz (50 ms) |", "|---|---|---|---|---|"] \
        + ["| %s | %.1f | %.1f | %.1f | %.1f |" % c for c in CLASSIC]


def tableau_swishs(noms, dossier, volume):
    L = ["| Coup dans l'air | Sonie 100 ms | Sonie 400 ms | 200 Hz-6 kHz | Sommet |", "|---|---|---|---|---|",
         "| Classic | %.1f | %.1f | %.1f | 0,070 s |" % CLASSIC[0][2:]]
    for n in noms:
        x = lire(os.path.join(dossier, n + ".wav"))
        y = x * volume(n, x)
        v = (sonie_max(y), sonie_max(y, .4), niveau_bande(y, 200, 6000))
        L.append("| `%s` | %.1f (%+.1f) | %.1f (%+.1f) | %.1f (%+.1f) | %.3f s |" % (
            n, v[0], v[0] - CLASSIC[0][2], v[1], v[1] - CLASSIC[0][3], v[2], v[2] - CLASSIC[0][4], sommet(x, 0, 0.2, 200, 6000, 0.02)))
    return L


ENTETE = """Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout ce qui suit est mesuré.
Écrit par le script à chaque lancement, à partir des .wav.

- **Sonie** : pondération K de la norme BS.1770, sans porte. « 100 ms » = la plus forte fenêtre de 100 ms : ce qu'on ressent d'un son bref.
- **Volume conseillé** : la valeur `volume` de la table SONS (le réglage des effets du joueur, 0,8 au départ, s'y multiplie comme partout).
- **Instants** : les attaques sont cherchées par un détecteur qui ne connaît PAS les instants demandés (mêmes réglages pour tous les
  fichiers). Un souffle, une aile ou un tintement n'ont pas d'attaque nette : c'est le sommet de l'enveloppe (ou l'entrée dans sa bande),
  cherché à 30 ou 50 ms autour de l'instant demandé, donc une mesure moins indépendante. En secondes depuis le début du fichier.
- **Images** : trait vert = instant demandé ; repère rouge à droite = 2,5 à 5 kHz, la zone qui fatigue l'oreille.""".split("\n")


# ============================================================ GESTES : une courbe d'angle -> des clics ; contacts.json
def _courbe(nom, u):
    """Les courbes du jeu (Couteaux.lua) : la courbe est celle du segment qui PART de la clé, « doux » par défaut."""
    return {"lin": u, "vif": 1 - (1 - u) ** 2, "lent": u * u}.get(nom, u * u * (3 - 2 * u))


def angle(cles, t):
    """Angle (degrés) aux instants t, à partir des clés du geste : (seconde, degrés [, courbe])."""
    t = np.asarray(t, float)
    y = np.full(t.shape, float(cles[-1][1]))
    y[t <= cles[0][0]] = cles[0][1]
    for a, b in zip(cles, cles[1:]):
        k = (t > a[0]) & (t <= b[0])
        y[k] = a[1] + (b[1] - a[1]) * _courbe(a[2] if len(a) > 2 else "doux", (t[k] - a[0]) / max(b[0] - a[0], 1e-6))
    return y


def crans(cles, pas=24.0, cale=0.5):
    """Le cliquet : un clic chaque fois que l'angle passe une dent. Les dents sont à (cale + k) x pas degrés : cale = 0,5 met le repos
    (0, 360, 720) au milieu d'un creux, donc un petit dépassement à l'arrêt ne clique pas. Rend [(instant, dent, sens, vitesse en degrés/s)]."""
    fs = 20000
    t = np.arange(int(cles[0][0] * fs), int(cles[-1][0] * fs) + 2) / fs
    y = angle(cles, t) / pas - cale
    c = np.floor(y)
    out = []
    for i in np.nonzero(np.diff(c))[0]:
        s = 1 if c[i + 1] > c[i] else -1
        d = max(c[i], c[i + 1])
        u = (d - y[i]) / (y[i + 1] - y[i])
        out.append((float(t[i] + u / fs), int(d), s, float(abs(y[i + 1] - y[i]) * pas * fs)))
    return out


def lire_contacts(chemin):
    """contacts.json d'un agent des gestes. Deux écritures acceptées pour un son : une liste [[seconde, "nom"], ...], ou un objet
    {"T": [[seconde, degrés, "courbe"], ...], "contacts": [[seconde, "nom"], ...]}. Rend (contacts par son, courbes T par son)."""
    import json
    if not os.path.exists(chemin):
        return {}, {}
    C, K, A = json.load(open(chemin, encoding="utf-8")), {}, {}
    for nom, v in C.items():
        if nom.startswith("_"):
            continue
        if isinstance(v, dict):
            K[nom] = [tuple(c[:2]) for c in v.get("contacts", [])]
            if v.get("T"):
                A[nom] = [tuple(c) for c in v["T"]]
        else:
            K[nom] = [tuple(c[:2]) for c in v]
    return K, A


def comparer_contacts(chemin, instants, tolerance=0.005):
    """Chaque contact de contacts.json doit avoir le sien dans la table INSTANTS. Rend des lignes de texte."""
    K, _ = lire_contacts(chemin)
    K = {n: v for n, v in K.items() if n in instants and v}
    if not K:
        return ["contacts.json n'existe pas encore (ou ne dit rien de ces sons) : instants de la direction artistique."]
    L, tot = [], 0
    for nom, liste in K.items():
        dits = [t for v in instants[nom].values() for t in (v if isinstance(v, tuple) else (v,))]
        for t, quoi in liste:
            tot += 1
            e = min(dits, key=lambda u: abs(u - t)) - t
            if abs(e) > tolerance:
                L.append("%s : « %s » à %.3f s, le plus proche chez nous est à %+.0f ms" % (nom, quoi, t, e * 1000))
    return ["contacts.json : %d contacts sur %d à %.0f ms près." % (tot - len(L), tot, tolerance * 1000)] + L


# ============================================================ AVEC LE KILL COMMUN
KILL_COMMUN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "couteau_baril", "kill_couteau.wav")
KILL_VOLUME, REGLAGE = 1.5, 0.8                       # table SONS d'ArenaJeu ; réglage des effets au départ


def additionner(*pistes):
    y = np.zeros(max(len(p) for p in pistes))
    for p in pistes:
        y[:len(p)] += p
    return y


def niveau(x, a, b, lo, hi):
    """Niveau efficace (dBFS) d'un son entre a et b secondes, dans une bande."""
    y = np.concatenate([x, np.zeros(max(N(b) - len(x), 0) + 1)])
    return 10 * np.log10(np.mean(bande(y, lo, hi, 0.06)[N(a):N(b)] ** 2) + 1e-12)


def volume_finisher(x, s400=-9.9, s100=-7.0):
    """Un finisher ne dépasse le finisher commun du couteau (-9,4 sur 400 ms, -6,5 sur 100 ms) ni en longueur, ni en pointe."""
    return float(np.floor(min(lin(s400 - sonie_max(x, .4)), lin(s100 - sonie_max(x))) * 100) / 100)


def acuite(x):
    """Acuité simplifiée (d'après DIN 45692) sur les 50 ms les plus forts : 1 = rond, 2 = clair, plus de 3 = perçant."""
    L = N(.05)
    x = np.pad(x, (0, L))
    a = max(int(np.argmax(lisse(ponderation_k(x) ** 2, .05))) - L // 2, 0)
    w = np.hanning(L)
    P = np.abs(np.fft.rfft(x[a:a + L] * w, 8192)) ** 2 / (np.sum(w ** 2) * L / 2)
    f = np.fft.rfftfreq(8192, 1 / SR)
    z = 13 * np.arctan(.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)
    Z = np.arange(0.5, 24, .5)
    E = np.array([P[(z >= k - .5) & (z < k + .5)].sum() for k in Z])
    S = np.maximum(10 ** ((10 * np.log10(E + 1e-15) + 60) / 10 * .23) - 1, 0)
    g = np.where(Z < 15.8, 1, .15 * np.exp(.42 * (Z - 15.8)) + .85)
    return float(.11 * np.sum(S * g * Z) / max(S.sum(), 1e-9))
