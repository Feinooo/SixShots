# -*- coding: utf-8 -*-
"""
SIX SHOTS, skins v2 : boîte à outils des sons de SWITCHBACK et d'ANDROMEDA (couteau + Sheriff). Synthèse numpy seulement : aucun
enregistrement. Importée par switchback_sons.py (ici) et par ../andromeda/andromeda_sons.py. Ne lit et n'écrit rien toute seule.

La base (métal, air, mesures, images) vient de audio/couteaux/monarch/outils_sons.py, recopiée ici pour que ces deux skins ne dépendent pas
d'un bundle retiré du jeu. À la fin du fichier, ce qui est neuf : le coup de feu, les grandes salles, le mastering, la distance entre deux sons.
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
    for _ in range(max(ordre // 2, 1)):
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


_FILTRES = {}


def biquad(x, b, a):
    """Filtre du 2e ordre par sa réponse impulsionnelle (numpy n'a pas lfilter ; assez longue pour nos fréquences)."""
    L, cle = 8192, (tuple(b), tuple(a))
    if cle not in _FILTRES:
        h = np.zeros(L)
        x1 = x2 = y1 = y2 = 0.0
        for i in range(L):
            v = 1.0 if i == 0 else 0.0
            y = b[0] * v + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
            x2, x1, y2, y1 = x1, v, y1, y
            h[i] = y
        _FILTRES[cle] = h
    return convol(x, _FILTRES[cle][:len(x) + 1])[:len(x)]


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


# ============================================================ NOTES
NOTES = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    """« Eb5 », « A4 », « F#6 »."""
    return 440.0 * 2 ** ((NOTES[nom[0]] + nom.count("#") - nom.count("b") + 12 * (int(nom[-1]) - 4)) / 12)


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


# ============================================================ NEUF : LE COUP DE FEU
def etages(r, d, L):
    """Un bruit d'explosion : chaque bande s'éteint à SA vitesse (les aigus d'abord). L = [(bas, haut, constante de temps s, poids[, montée s])].
    L'enveloppe est posée après le filtre : rien ne bave avant l'instant 0."""
    t = T(d)
    y = np.zeros(len(t))
    for lo, hi, tau, a, *m in L:
        b = causal(r.standard_normal(len(t) + N(0.05)), lo, hi, 3)[N(0.05):]
        y += a * b / (np.sqrt(np.mean(b ** 2)) + 1e-12) * np.exp(-t / tau) * (1 - np.exp(-t / (m[0] if m else 0.00006)))
    return y


def onde_de_choc(l=0.0006, d=0.012, hi=8000):
    """Le front d'un coup de feu : une dent de scie de moins d'une milliseconde (pression, puis creux)."""
    t = T(d)
    x = np.where(t < l, 1 - 2 * t / l, 0.0) - 0.35 * np.exp(-t / (3 * l)) * (t >= l)
    return norm(causal(x, 60, hi))


def plongeon(f0, f1, duree, tau, d, chaleur=0.0, att=0.0008, courbe=1.0):
    """Un grave qui plonge de f0 à f1 en `duree` s puis s'éteint (tau). chaleur : harmoniques (ce qu'un téléphone peut rendre)."""
    t = T(d)
    u = np.clip(t / duree, 0, 1) ** courbe
    f = f0 * (f1 / f0) ** u
    y = np.sin(2 * np.pi * np.cumsum(f) / SR)
    if chaleur:
        y = np.tanh((1 + 4 * chaleur) * (y + 0.22 * chaleur)) - np.tanh((1 + 4 * chaleur) * 0.22 * chaleur)
    return norm(y * np.exp(-np.maximum(t - 0.3 * duree, 0) / tau) * (1 - np.exp(-t / att)))


# ============================================================ NEUF : LES LIEUX
def lieu(r, duree, bandes, att=0.004, retard=0.008, notes=(), tau_notes=0.3, part_notes=0.0):
    """Réponse d'un lieu. bandes : [(bas, haut, constante de temps, poids)] : les aigus meurent avant les graves. att : le lieu « fleurit » au lieu de
    claquer. notes : résonances accordées qui teintent la queue (un ciel de verre). Énergie 1."""
    n, t = N(duree), T(duree)
    ir = np.zeros(n)
    for lo, hi, tau, a in bandes:
        ir += a * bande(r.standard_normal(n), lo, hi, 0.35) * np.exp(-t / tau)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
    if notes:
        y = np.zeros(n)
        for f in notes:
            for _ in range(3):
                y += r.uniform(0.5, 1.0) * np.sin(2 * np.pi * f * (1 + r.uniform(-.0025, .0025)) * t + r.uniform(0, 6.28)) * np.exp(-t / (tau_notes * r.uniform(0.7, 1.2)))
        ir = ir * (1 - part_notes) + part_notes * y / (np.sqrt(np.sum(y ** 2)) + 1e-12)
    ir *= (1 - np.exp(-t / att)) * np.clip((duree - t) / (0.25 * duree), 0, 1)
    ir = np.concatenate([np.zeros(N(retard)), ir])
    return ir / (np.sqrt(np.sum(ir ** 2)) + 1e-12)


def dans(x, ir, envoi):
    """Le son dans ce lieu : le son sec, plus `envoi` x le lieu. Même longueur que x."""
    return x + envoi * convol(x, ir)[:len(x)]


# ============================================================ NEUF : LE NIVEAU
def limiteur(x, avance=0.0012, relache=0.045):
    """Le gain baisse juste avant chaque crête, puis remonte en 45 ms : pas de craquement."""
    L = max(N(avance), 1)
    a = np.concatenate([np.abs(x), np.zeros(L)])
    pk = np.lib.stride_tricks.sliding_window_view(a, L + 1).max(axis=1)[:len(x)]
    k, g, cur = math.exp(-1.0 / (relache * SR)), np.empty(len(x)), 1.0
    for i, v in enumerate(np.minimum(1.0, 1.0 / (pk + 1e-12)).tolist()):
        cur = v if v < cur else v + (cur - v) * k
        g[i] = cur
    g = np.convolve(np.concatenate([np.full(L, g[0]), g, np.full(L, g[-1])]), np.ones(L) / L, mode="same")
    return x * g[L:L + len(x)]


def debut(x, s):
    n = N(s)
    return np.pad(x, (0, max(0, n - len(x))))[:n]


MESURES = {"sonie": sonie, "s300": lambda x: sonie(debut(x, .3)), "s400": lambda x: sonie(debut(x, .4)), "m100": sonie_max, "m400": lambda x: sonie_max(x, .4)}


def maitre(x, mesure, valeur, crete=-1.0, pousse=8.0, pointes=3.0, hi=9500, queue=0.03, hp=32.0, limite=True, clair=0.0):
    """Le mastering : continu et infragraves retirés, aigus > hi adoucis, `clair` dB de présence, pointes arrondies ; puis le niveau demandé (mesure = une clé de MESURES).
    S'il manque du niveau, on pousse (pousse dB au plus) dans un limiteur ou, limite=False, dans une courbe douce (un coup de feu sature, il ne respire
    pas) ; s'il y en a trop, on baisse. Rend (son, dB poussés)."""
    y = bande(biquad(x, *_rbj("hp", hp)), None, hi, 0.22)
    if clair:                                                         # étagère douce au-dessus de 2,2 kHz
        M_ = 1 << int(np.ceil(np.log2(2 * len(y))))
        y = np.fft.irfft(np.fft.rfft(y, M_) * (1 + (lin(clair) - 1) / (1 + (2200 / np.maximum(np.fft.rfftfreq(M_, 1 / SR), 1)) ** 3)), M_)[:len(y)]
    y = norm(arrondi(norm(y) * lin(pointes), 0.55)) if pointes > 0 else norm(y)
    q, k = N(queue), N(0.00015)
    y[-q:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, q))

    def essai(g):
        z = y if g <= 0 else norm(bande(arrondi(limiteur(y * lin(g)) * 0.98, 0.7) if limite else arrondi(y * lin(g), 0.30), None, hi, 0.22))
        z = z.copy()
        z[:k] *= np.linspace(0, 1, k)
        z[-q:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, q)) if g > 0 else 1
        return norm(z) * lin(crete)
    M = MESURES[mesure]
    z = essai(0)
    if valeur is None:
        return z, 0.0
    if M(z) >= valeur:
        return z * lin(valeur - M(z)), 0.0
    bas, haut = 0.0, pousse
    if M(essai(haut)) < valeur:
        return essai(haut), haut
    for _ in range(9):
        mi = 0.5 * (bas + haut)
        bas, haut = (mi, haut) if M(essai(mi)) < valeur else (bas, mi)
    return essai(haut), haut


# ============================================================ NEUF : SE RESSEMBLENT-ILS ?
def carte(x, d=0.5):
    """Énergie par bande de Bark (24) et par tranche de temps (fine au début), en dB, à sonie s300 égale, plancher à -42 dB du sommet."""
    x = debut(x, d)
    x = x * lin(-12.0 - sonie(debut(x, .3)))
    bords = np.concatenate([np.arange(0, .10, .010), np.arange(.10, .20, .020), np.arange(.20, d + 1e-6, .050)])
    fen = 1024
    xp = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen)])
    w = np.hanning(fen)
    f = np.fft.rfftfreq(fen, 1 / SR)
    z = 13 * np.arctan(.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)
    pas = N(.0025)
    S = np.array([np.abs(np.fft.rfft(xp[a:a + fen] * w)) ** 2 for a in range(0, len(x), pas)])
    B = np.array([S[:, (z >= k) & (z < k + 1)].sum(1) for k in range(24)])
    tt = np.arange(B.shape[1]) * pas / SR
    C = np.array([B[:, (tt >= a) & (tt < b)].mean(1) for a, b in zip(bords[:-1], bords[1:])]).T
    D = 10 * np.log10(C + 1e-12)
    return np.maximum(D, D.max() - 42)


def distance(a, b, glisse=2):
    """Écart moyen (dB efficaces) entre deux cartes ; le plus petit en glissant l'une de ±2 Bark : ce qui reste n'est pas qu'une affaire de hauteur."""
    def e(k):
        u = a[max(k, 0):24 + min(k, 0)]
        v = b[max(-k, 0):24 + min(-k, 0)]
        return float(np.sqrt(np.mean((u - v) ** 2)))
    return e(0), min(e(k) for k in range(-glisse, glisse + 1))


# ============================================================ NEUF : L'ATELIER (fabriquer, mesurer, écrire les fiches)
def pas_couverts(x, seuil=-24.0):
    """La plus longue durée d'affilée où la bande des pas (100-500 Hz, efficace 50 ms) dépasse `seuil` dBFS."""
    y = 10 * np.log10(lisse(bande(x, 100, 500, 0.12) ** 2, 0.05) + 1e-12)
    b = np.flatnonzero(np.diff(np.concatenate([[0], (y > seuil).astype(int), [0]])))
    return max(b[1::2] - b[::2]) / SR if len(b) else 0.0


def raie_tenue(x, lo=300, hi=5000, seuil=10.0, sous=26.0):
    """Le test « casserole » et « bip » : la plus longue durée pendant laquelle UNE raie dépasse de `seuil` dB tout le reste du spectre réuni (hors ±1/6
    d'octave), à moins de `sous` dB du sommet du son. Rend (durée s, fréquence)."""
    fen, pas = 2048, 256
    w = np.hanning(fen)
    y = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen)])
    f = np.fft.rfftfreq(fen, 1 / SR)
    k = (f >= lo) & (f <= hi)
    S = np.array([np.abs(np.fft.rfft(y[a:a + fen] * w)) ** 2 for a in range(0, len(x), pas)])[:, k]
    f = f[k]
    haut = S.sum(1).max()
    m = n = 0
    fr, prec = 0.0, 0.0
    for s in S:
        i = int(np.argmax(s))
        pres = (f > f[i] / 1.122) & (f < f[i] * 1.122)
        a, b = s[pres].sum(), s[~pres].sum()
        ok = a > b * 10 ** (seuil / 10) and a > haut * 10 ** (-sous / 10)
        n = n + 1 if ok and (n == 0 or abs(f[i] / prec - 1) < .03) else int(ok)
        prec = f[i]
        if n > m:
            m, fr = n, f[i]
    return m * pas / SR, float(fr)


def debut_zone(x, a, b, bd):
    e = np.sqrt(lisse(bande(x, *bd, 0.15) ** 2, 0.015))
    i0, i1 = max(N(a - .05), 0), min(N(b + .05), len(x))
    s = e[i0:i1]
    k = np.nonzero(s > s.max() * lin(-14))[0]
    return i0 / SR + k[0] / SR, i0 / SR + int(np.argmax(s)) / SR, i0 / SR + k[-1] / SR


def mesurer(x, table):
    """[(sorte, clé, demandé, mesuré)] : « A » attaque trouvée à l'aveugle (la plus proche) ; « S » (clé en s_) sommet d'un souffle ; « Z » (clé en z_)
    zone : (début, sommet, fin) ; les clés en p_ sont posées mais pas mesurables seules (couvertes par plus fort qu'elles)."""
    bandes = ((300, 9000), (1500, 9000), (70, 500))
    T_ = sorted({round(t, 4) for b in bandes for t, _ in attaques(x, *b)})
    out = []
    for cle, v in table.items():
        if cle.startswith("z_"):
            out.append(("Z", cle[2:], v, debut_zone(x, *v, (200, 7000))))
            continue
        if cle.startswith("silence"):
            a, b = v
            out.append(("0", cle, v, float(np.abs(x[N(a) + 1:N(b) - 1]).max())))
            continue
        vs = v if isinstance(v, (tuple, list)) else (v,)
        for i, t in enumerate(vs):
            nom = cle[2:] if cle[:2] in ("s_", "p_") else cle
            nom += " %d" % (i + 1) if len(vs) > 1 else ""
            if cle.startswith("s_"):
                out.append(("S", nom, t, sommet(x, t - .045, t + .045, 200, 7000, 0.02)))
            elif cle.startswith("p_"):
                out.append(("P", nom, t, None))
            else:
                m = min(T_, key=lambda u: abs(u - t)) if T_ else None
                out.append(("A", nom, t, abs(m) if m is not None and abs(m - t) < .030 else None))
    hasard = np.zeros(len(x), bool)
    for t in T_:
        hasard[max(N(t - .010), 0):N(t + .010)] = True
    return out, 100 * hasard.mean()


def chiffres(x):
    return dict(duree=len(x) / SR, crete=db(np.abs(x).max()), rms=db(np.sqrt(np.mean(x ** 2))), sonie=sonie(x), m100=sonie_max(x), m400=sonie_max(x, .4), centre=centre(x), grave=part(x, 0, 200),
                fatigue=part(x, 2500, 5000), haut=part(x, 8000, SR / 2), pas=pas_couverts(x), acuite=acuite(x), raie=raie_tenue(x))


class Atelier:
    """Un skin : SONS (nom -> fonction qui rend une Piste), DUREES, INSTANTS, NIVEAUX (nom -> arguments de `maitre`, plus `jeu` = (mesure, valeur) pour les
    sons du couteau : le volume conseillé s'en déduit), DITS (nom -> une phrase). fiches(atelier) écrit ce qui est propre au skin."""

    def __init__(self, ici, sons, durees, instants, niveaux, dits, titre, entete=(), fiches=None, finir_=None):
        self.ici, self.sons, self.durees, self.instants, self.niveaux, self.dits = ici, sons, durees, instants, niveaux, dits
        self.titre, self.entete, self.fiches, self.finir_ = titre, entete, fiches, finir_

    def chemin(self, nom, ext=".wav"):
        return os.path.join(self.ici, nom + ext)

    def volume(self, nom, x):
        j = self.niveaux[nom].get("jeu")
        if not j:
            return None
        return j[2] if len(j) > 2 else float(np.round(lin(j[1] - MESURES[j[0]](x)), 2))

    def fabriquer(self, nom, couches=False):
        p = self.sons[nom]()
        k = {a: b for a, b in self.niveaux[nom].items() if a not in ("jeu", "ref")}
        x = p.x
        trous = [v for c, v in self.instants[nom].items() if c.startswith("silence")]
        for a, b in trous:                                            # le son s'éteint en 25 ms avant le silence, et repart d'un coup
            x[N(a) - N(.025):N(a)] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, N(.025)))
            x[N(a):N(b)] = 0.0
        x, g = maitre(x, k.pop("mesure", "sonie"), k.pop("valeur", None), **k)
        for a, b in trous:
            x[N(a):N(b)] = 0.0
        assert len(x) == N(self.durees[nom]), (nom, len(x) / SR)
        ecrire(self.chemin(nom), x)
        x = lire(self.chemin(nom))
        ts = []
        for c, v in self.instants[nom].items():
            ts += list(v) if isinstance(v, (tuple, list)) else [v]
        image(x, self.chemin(nom, ".png"), ts)
        c = chiffres(x)
        L = ["%-20s %.2f s crête %5.1f sonie %6.1f m100 %6.1f m400 %6.1f centre %4d <200 %2.0f%% 2,5-5k %2.0f%% >8k %.2f%% pas %.2f acuité %.2f raie %.2f s à %d Hz, poussé %.1f dB%s" % (
            nom, c["duree"], c["crete"], c["sonie"], c["m100"], c["m400"], c["centre"], c["grave"], c["fatigue"], c["haut"], c["pas"], c["acuite"], *c["raie"], g,
            "" if self.volume(nom, x) is None else ", volume %.2f" % self.volume(nom, x))]
        M, _ = mesurer(x, self.instants[nom])
        L.append("      " + "  ".join("%s %s%s" % (n, "%.3f" % t if not isinstance(t, (tuple, list)) else "%.2f-%.2f" % tuple(t),
                                                   {"A": lambda: ">" + ("%.3f" % m if m is not None else "RIEN") + ("" if m is not None and abs(m - t) <= .010 else " !!"),
                                                    "S": lambda: ">%.3f" % m + ("" if abs(m - t) <= .020 else " !!"), "P": lambda: " (posé)", "Z": lambda: ">%.2f/%.2f/%.2f" % m,
                                                    "0": lambda: " max %.5f" % m}[s]()) for s, n, t, m in M))
        if couches:
            L.append(p.bilan())
        return "\n".join(L)

    def fiche(self):
        import json
        noms = [n for n in self.sons if os.path.exists(self.chemin(n))]
        X = {n: lire(self.chemin(n)) for n in noms}
        C = {n: chiffres(X[n]) for n in noms}
        M, H = {}, []
        for n in noms:
            M[n], h = mesurer(X[n], self.instants[n])
            H.append(h)
        att = [(n, c, t, m) for n in noms for s, c, t, m in M[n] if s == "A"]
        som = [(n, c, t, m) for n in noms for s, c, t, m in M[n] if s == "S"]
        rate = [a for a in att if a[3] is None or abs(a[3] - a[2]) > .010]
        pire = max((a for a in att if a[3] is not None), key=lambda a: abs(a[3] - a[2]))
        L = ["# " + self.titre, "",
             "Mono, 44,1 kHz, 16 bits, 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré, par le script, dans les .wav finis.", ""] + list(self.entete) + [
             "- **Sonie** : pondération K de la norme BS.1770, sans porte. m100, m400 = la plus forte fenêtre de 100 ou 400 ms.",
             "- **Mesuré** : attaque trouvée par un détecteur qui ne connaît pas les instants demandés (mêmes réglages partout), la plus proche ; pour un souffle, le sommet de son enveloppe.",
             "- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS. **Raie** : la plus longue durée où une seule note domine tout le reste de 10 dB (le test",
             "  « casserole »). **Acuité** : 1 rond, 2 clair, 3 perçant.",
             "- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.", "",
             "**Moments** : %d attaques sur %d à ±10 ms, pire écart %.0f ms (%s, %s) ; %d sommets de souffle sur %d à ±20 ms. Un instant tiré au hasard tomberait juste dans %.0f %% des cas." % (
                 len(att) - len(rate), len(att), 1000 * abs(pire[3] - pire[2]), pire[0], pire[1], sum(abs(s[3] - s[2]) <= .020 for s in som), len(som), np.mean(H)),
             ] + ["- Pas retrouvé seul : `%s`, %s à %.3f s." % a[:3] for a in rate] + ["", "## Niveaux", "",
             "| Fichier | Durée | Crête | Sonie | m100 | m400 | Centre | < 200 Hz | 2,5-5 kHz | > 8 kHz | Pas | Raie | Acuité | Volume conseillé |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for n in noms:
            c, v = C[n], self.volume(n, X[n])
            L.append("| `%s` | %.2f s | %.1f | %.1f | %.1f | %.1f | %d Hz | %.0f %% | %.0f %% | %.1f %% | %.2f s | %.2f s | %.2f | %s |" % (
                n, c["duree"], c["crete"], c["sonie"], c["m100"], c["m400"], c["centre"], c["grave"], c["fatigue"], c["haut"], c["pas"], c["raie"][0], c["acuite"],
                "**%.2f**" % v if v is not None else "voir plus bas"))
        if self.fiches:
            L += [""] + self.fiches(self, X, C)
        L += ["", "## Moments", ""]
        for n in noms:
            L += ["### %s" % n, "", self.dits.get(n, ""), ""]
            for s, c, t, m in M[n]:
                c = c.replace("_", " ")
                if s == "A":
                    L.append("- %s : %.3f -> %s" % (c, t, "**%.3f** s (%+.0f ms)" % (m, 1000 * (m - t)) if m is not None else "pas retrouvé seul"))
                elif s == "S":
                    L.append("- %s (souffle, sommet) : %.3f -> **%.3f** s" % (c, t, m))
                elif s == "P":
                    L.append("- %s : posé à %.3f s (sous plus fort que lui)" % (c, t))
                elif s == "Z":
                    L.append("- %s : %.2f à %.2f s -> %.2f à %.2f, sommet %.2f" % (c, *t, m[0], m[2], m[1]))
                else:
                    L.append("- silence : %.2f à %.2f s, plus fort échantillon %g" % (*t, m))
            L.append("")
        with open(os.path.join(self.ici, "SONS.md"), "w", encoding="utf-8", newline="\n") as fic:
            fic.write("\n".join(L).rstrip() + "\n")
        # contacts.json : les instants forts mesurés (à défaut, demandés), en clair : [seconde, nom]
        J = {n: [[round(m if s in "AS" and m is not None else t, 3), c] for s, c, t, m in M[n] if s in "ASP"] + [[round(t[0], 3), c + " (début)"] for s, c, t, m in M[n] if s == "Z"] for n in noms}
        with open(os.path.join(self.ici, "contacts.json"), "w", encoding="utf-8", newline="\n") as fic:
            fic.write("{\n" + ",\n".join('  "%s": %s' % (n, json.dumps(sorted(v), ensure_ascii=False)) for n, v in J.items()) + "\n}\n")
        return L[L.index("## Niveaux") - 2 - len(rate):L.index("## Niveaux")]

    def lancer(self, args, script):
        import subprocess, sys, time
        sys.stdout.reconfigure(encoding="utf-8")
        noms, t0 = [a for a in args if a in self.sons], time.time()
        inconnus = [a for a in args if not a.startswith("--") and a not in self.sons]
        assert not inconnus, "sons inconnus : %s" % inconnus
        if not noms and "--md" not in args:                            # tout : sept à la fois, un processus par son
            reste, encours = list(self.sons), []
            while reste or encours:
                while reste and len(encours) < 7:
                    n = reste.pop(0)
                    encours.append((n, subprocess.Popen([sys.executable, "-I", "-B", script, n, "--sans-md"] + [a for a in args if a == "--couches"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)))
                n, q = encours.pop(0)
                print(q.communicate()[0].decode("utf-8", "replace").rstrip(), flush=True)
                assert q.returncode == 0, n
        for n in noms:
            print(self.fabriquer(n, "--couches" in args), flush=True)
        if "--sans-md" not in args:
            print("\n".join(self.fiche()))
            print("(%.1f s)" % (time.time() - t0))
