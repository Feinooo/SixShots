# -*- coding: utf-8 -*-
"""Images de contrôle des tirs (numpy seulement) : une fiche par son, planches, matrice."""
import struct
import zlib
import numpy as np
from mesures import SR, N

FOND = np.array([16, 18, 24.])
_PAL = np.array([[10, 12, 20], [38, 34, 84], [112, 44, 120], [206, 74, 84], [248, 156, 70], [255, 244, 190.]])


def palette(v):
    v = np.clip(v, 0, 1) * (len(_PAL) - 1)
    i = np.minimum(v.astype(int), len(_PAL) - 2)
    w = (v - i)[..., None]
    return _PAL[i] * (1 - w) + _PAL[i + 1] * w


# police 5 x 7 (colonnes, bit 0 en haut) : pas besoin de bibliothèque de texte
_POLICE = {c: [int(h[i:i + 2], 16) for i in range(0, 10, 2)] for c, h in {
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F",
    "I": "00417F4100", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906",
    "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463",
    "Y": "0708700807", "Z": "6151494543", "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10", "5": "2745454539",
    "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E", "-": "0808080808", ".": "0060600000", ",": "0050300000", ":": "0036360000",
    "(": "001C224100", ")": "0041221C00", "+": "08083E0808", "/": "2010080402", "%": "2313086462", "<": "0814224100", ">": "4122140800", "=": "1414141414", "_": "4040404040", " ": "0000000000", "#": "147F147F14",
}.items()}
_SANS = str.maketrans("ÀÂÉÈÊËÎÏÔÛÙÇ", "AAEEEEIIOUUC")


def texte(img, x, y, t, c=(230, 234, 244), k=1):
    """Écrit t, coin haut gauche en (x, y), lettres de 5k x 7k pixels."""
    x, y = int(x), int(y)
    for ch in t.upper().translate(_SANS):
        for i, col in enumerate(_POLICE.get(ch, _POLICE[" "])):
            for j in range(7):
                if col >> j & 1:
                    img[max(0, y + j * k):y + (j + 1) * k, max(0, x + i * k):x + (i + 1) * k] = c
        x += 6 * k
    return x


def ecrire(img, chemin):
    a = np.clip(img, 0, 255).astype(np.uint8)
    h, w, _ = a.shape
    brut = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def spectro(x, L, H, duree, fmin=45, fmax=14000, plage=66):
    """Spectrogramme à fréquences logarithmiques ; fenêtre courte dans l'aigu, longue dans le grave."""
    x = np.pad(x[:N(duree)], (4096, N(duree) + 8192))
    f = fmin * (fmax / fmin) ** (np.arange(H) / (H - 1))
    out = np.zeros((H, L))
    for fen, (a, b) in ((512, (1600, 1e9)), (1536, (320, 1600)), (4096, (0, 320))):
        m = np.nonzero((f >= a) & (f < b))[0]
        if len(m) == 0:
            continue
        w = np.hanning(fen)
        c = (4096 + np.arange(L) * duree * SR / L).astype(int)
        S = np.stack([x[k - fen // 2:k - fen // 2 + fen] * w for k in c])
        P = np.abs(np.fft.rfft(S, 8192)) / w.sum() * 2
        ff = np.fft.rfftfreq(8192, 1 / SR)
        for i in m:
            out[i] = P[:, int(round(f[i] / ff[1]))]
    d = 20 * np.log10(out + 1e-7) + np.linspace(0, 9, H)[:, None]
    return np.clip((d + plage) / (plage - 12), 0, 1)[::-1]


def onde_img(x, L, H, c1=(74, 120, 190), c2=(190, 222, 255)):
    im = np.tile(FOND, (H, L, 1))
    bords = np.linspace(0, len(x), L + 1).astype(int)
    for i in range(L):
        s = x[bords[i]:max(bords[i] + 1, bords[i + 1])]
        a, b = s.min(), s.max()
        r = np.sqrt(np.mean(s ** 2))
        y = lambda v: int((1 - np.clip(v, -1, 1)) * (H - 1) / 2)
        im[y(b):y(a) + 1, i] = c1
        im[y(r):y(-r) + 1, i] = c2
    return im


def fiche(x, chemin, nom, rarete):
    L, H1, H2 = 1000, 130, 300
    d = len(x) / SR
    haut = 26
    img = np.tile(FOND, (haut + H1 + 8 + H2, L, 1))
    zoom = 250
    img[haut:haut + H1, :L - zoom - 8] = onde_img(x, L - zoom - 8, H1)
    img[haut:haut + H1, L - zoom:] = onde_img(x[:N(.015)], zoom, H1, (210, 120, 60), (255, 210, 150))
    y0 = haut + H1 + 8
    img[y0:] = palette(spectro(x, L, H2, d))
    texte(img, 8, 6, "TIR_%s  %s  %.2f s" % (nom, rarete, d), k=2)
    texte(img, L - zoom + 4, 12, "les 15 premieres ms", (255, 200, 140))
    for k in range(1, int(d * 10) + 1):
        xk = int(k * .1 / d * L)
        if xk < L:
            img[y0:, xk] = img[y0:, xk] * .6 + 40
            texte(img, xk + 3, y0 + H2 - 9, "%d ms" % (k * 100), (170, 176, 190))
    for fr in (100, 300, 1000, 3000, 10000):
        y = y0 + int((1 - np.log(fr / 45) / np.log(14000 / 45)) * (H2 - 1))
        img[y, ::4] = (110, 116, 130)
        texte(img, 2, y - 9, "%d" % fr, (170, 176, 190))
    ecrire(img, chemin)


def planche(sons, chemin, colonnes=5, L=300, H=190, duree=.72):
    """Tous les spectrogrammes à la même échelle (0 à duree, 45 Hz à 14 kHz)."""
    lignes = -(-len(sons) // colonnes)
    C, R = L + 8, H + 22
    img = np.tile(FOND, (lignes * R, colonnes * C, 1))
    for i, (nom, x) in enumerate(sons):
        y, c = (i // colonnes) * R, (i % colonnes) * C
        img[y + 18:y + 18 + H, c:c + L] = palette(spectro(x, L, H, duree))
        for k in range(1, int(duree * 10) + 1):
            img[y + 18:y + 18 + H:3, c + int(k * .1 / duree * L)] = (120, 124, 138)
        texte(img, c + 2, y + 2, nom, k=2)
    ecrire(img, chemin)


def matrice(noms, D, chemin, repere, c=19):
    """Distances deux à deux : sombre = loin, clair = proche ; l'échelle part du « même tir, autre tirage au sort » (repere)."""
    n = len(noms)
    g, h = 86, 104
    img = np.tile(FOND, (h + n * c + 34, g + n * c + 10, 1))
    lo, hi = repere, max(14.0, float(np.percentile(D[D > 0], 90)))
    for i in range(n):
        texte(img, g - 6 * len(noms[i]) - 6, h + i * c + 6, noms[i])
        for k, ch in enumerate(noms[i]):                      # colonnes : le nom se lit de haut en bas
            texte(img, g + i * c + 7, h - 9 * len(noms[i]) - 2 + 9 * k, ch)
        for j in range(n):
            v = 1 - (D[i, j] - lo) / (hi - lo)
            coul = (44, 48, 60) if i == j else palette(np.array([v * .96]))[0]
            img[h + i * c:h + (i + 1) * c - 1, g + j * c:g + (j + 1) * c - 1] = coul
            if i != j:
                t = "%d" % round(D[i, j])
                texte(img, g + j * c + (c - 6 * len(t)) // 2, h + i * c + 6, t, (16, 18, 24) if v > .55 else (200, 206, 220))
    texte(img, 8, h + n * c + 12, "chiffre = distance (db). meme tir refait avec un autre hasard : %.1f. clair = proche, sombre = loin" % repere, (190, 196, 210))
    ecrire(img, chemin)
