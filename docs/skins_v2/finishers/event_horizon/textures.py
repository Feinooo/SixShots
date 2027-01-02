# -*- coding: utf-8 -*-
"""
SIX SHOTS : les images des deux finishers du couteau ANDROMEDA, peintes par le calcul (aucune source extérieure).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B textures.py [galaxie] [disque] [petites] [couleurs]
MW_Galaxie.png  1024  LA galaxie : noyau, deux bras en spirale logarithmique, poussières sombres sur leur bord intérieur, nébuleuses, étoiles de trois
                      tailles. En couleurs (rien à teinter). `bras(r)` ci-dessous dit où sont les bras : decors.py y sème les vraies étoiles.
EH_Disque.png   1024  le disque d'accrétion, vu de dessus : des filaments qui s'enroulent, or clair dedans, feu dehors. En couleurs.
EH_Lentille.png  512  ce que la gravité fait du disque, toujours face à la caméra : l'anneau de photons et l'arche au-dessus. En couleurs.
EH_Onde.png      512  l'anneau de lumière qui file à plat. Blanc, teinté par le code.
AN_Etoile.png    256  une étoile à quatre branches fines. Blanche.
AN_Semis.png     256  une pincée de poussière d'étoiles (13 étoiles nettes). Blanche.
MW_Trait.png     256  le trait de lumière. Blanc, symétrique dans les deux sens (on ne sait pas comment Roblox tourne l'image d'un Beam).
couleurs/MW_Galaxie_<Nom>.png, EH_Disque_<Nom>.png, EH_Lentille_<Nom>.png : les quatre couleurs à 10 Robux.
"""
import os
import struct
import sys
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
F = np.float32


def ecrire(nom, im):
    """im : rouge, vert, bleu, opacité, de 0 à 1 ; les bords doivent être vides"""
    im = np.clip(np.round(im * 255), 0, 255).astype(np.uint8)
    h, w = im.shape[:2]
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    b = max(im[0, :, 3].max(), im[-1, :, 3].max(), im[:, 0, 3].max(), im[:, -1, 3].max())
    assert b == 0 or nom == "MW_Trait.png", nom + " touche son bord"
    p = os.path.join(D, nom)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  %-34s %d x %d, opacité moyenne %.2f, %d Ko" % (nom, w, h, im[..., 3].mean() / 255, os.path.getsize(p) // 1024), flush=True)


def reduire(c, a, S, vide=None):
    """couleur et opacité dessinées S fois trop grand -> image finale (couleur pondérée par l'opacité, et prolongée sous le vide)"""
    n = a.shape[0] // S
    q = lambda M: M.reshape(n, S, n, S, *M.shape[2:]).mean((1, 3))
    A = q(a)
    C = q(c * a[..., None]) / np.maximum(A, 1e-4)[..., None]
    plein = (c * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6) if vide is None else vide
    C = np.where(A[..., None] > .004, C, plein)
    return np.concatenate([C, A[..., None]], 2)


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def melange(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def rvb(*c):
    return np.array(c, F) / 255


def bruit(u, v, graine, tour=0):
    """bruit de valeurs lissé, de 0 à 1 ; tour : période entière en v (pour un angle)"""
    rng = np.random.default_rng(graine)
    T = rng.random((256, 256)).astype(F)
    iu, iv = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = (u - iu).astype(F), (v - iv).astype(F)
    fu, fv = fu * fu * fu * (fu * (fu * 6 - 15) + 10), fv * fv * fv * (fv * (fv * 6 - 15) + 10)
    n = tour or 256
    a, b = iu & 255, (iu + 1) & 255
    c, d = iv % n & 255, (iv + 1) % n & 255
    return (T[a, c] * (1 - fu) + T[b, c] * fu) * (1 - fv) + (T[a, d] * (1 - fu) + T[b, d] * fu) * fv


def fbm(u, v, graine, n=4, tour=0, crete=False, rude=.5):
    s, k, t = 0, 1.0, 0
    for i in range(n):
        b = bruit(u * 2 ** i, v * 2 ** i, graine + i, tour * 2 ** i)
        s = s + k * (1 - np.abs(2 * b - 1) if crete else b)
        t += k
        k *= rude
    return s / t


def grille(N):
    g = ((np.arange(N) + .5) / N * 2 - 1).astype(F)
    X, Y = np.meshgrid(g, -g)
    return X, Y, np.hypot(X, Y), np.arctan2(Y, X)


# ---------------------------------------------------------------- LES BRAS (partagé avec decors.py)
PAS = np.tan(np.radians(19.0))      # l'ouverture des bras
R0 = .115                           # où ils quittent le noyau (1 = le bord de l'image)
R_BRAS = .90                        # où ils finissent


def angle_bras(r):
    """l'angle du bras n° 0 au rayon r (le n° 1 est en face). Il croît avec r : la galaxie tourne dans l'autre sens (bras à la traîne)"""
    return np.log(np.maximum(r, 1e-3) / R0) / PAS + .5


def phase(r, th):
    """écart au bras le plus proche, en radians (positif : du côté extérieur, à la traîne)"""
    return (th - angle_bras(r) + np.pi / 2) % np.pi - np.pi / 2


PALETTES = {  # ciel profond, ciel, bras, bras clair, poussière, nébuleuse, nébuleuse claire, noyau, coeur du noyau, étoiles
    "": dict(nuit=(8, 10, 30), ciel=(30, 38, 112), bras=(58, 92, 190), clair=(118, 182, 232), fin=(214, 232, 248), poussiere=(20, 12, 26), neb=(206, 62, 142), nebc=(244, 138, 168),
             noyau=(226, 160, 84), coeur=(255, 232, 190), or_=(212, 162, 74), feu=(232, 104, 24), braise=(168, 66, 20), or_c=(246, 212, 138)),
    "RedGiant": dict(nuit=(24, 8, 8), ciel=(72, 24, 20), bras=(196, 84, 34), clair=(238, 150, 72), fin=(255, 226, 190), poussiere=(22, 10, 10), neb=(206, 44, 40), nebc=(244, 120, 84),
                     noyau=(232, 138, 104), coeur=(255, 226, 206), or_=(214, 140, 112), feu=(214, 74, 30), braise=(120, 36, 22), or_c=(246, 200, 176)),
    "Pulsar": dict(nuit=(5, 8, 14), ciel=(14, 34, 50), bras=(34, 140, 176), clair=(140, 220, 236), fin=(236, 250, 255), poussiere=(8, 10, 14), neb=(66, 190, 214), nebc=(190, 238, 246),
                   noyau=(150, 214, 232), coeur=(244, 252, 255), or_=(178, 190, 204), feu=(40, 160, 196), braise=(22, 74, 98), or_c=(232, 242, 250)),
    "Stardust": dict(nuit=(26, 18, 48), ciel=(66, 50, 112), bras=(190, 104, 150), clair=(240, 176, 196), fin=(255, 240, 226), poussiere=(36, 20, 44), neb=(226, 150, 120), nebc=(252, 210, 180),
                     noyau=(240, 204, 160), coeur=(255, 244, 222), or_=(226, 196, 138), feu=(226, 132, 142), braise=(128, 70, 104), or_c=(250, 230, 190)),
    "Wormhole": dict(nuit=(4, 20, 20), ciel=(14, 62, 60), bras=(26, 156, 144), clair=(122, 226, 206), fin=(226, 252, 240), poussiere=(8, 18, 20), neb=(126, 62, 190), nebc=(184, 130, 234),
                     noyau=(196, 142, 84), coeur=(250, 232, 196), or_=(176, 120, 66), feu=(28, 150, 138), braise=(72, 44, 110), or_c=(228, 182, 120)),
}


def etoiles(N, pts, c, a):
    """dépose des étoiles nettes : (x, y, rayon, force, couleur, branches)"""
    for x, y, s, k, col, br in pts:
        R = s * (7 if br else 3.2)
        i0, i1 = int(max((x - R + 1) / 2 * N, 0)), int(min((x + R + 1) / 2 * N + 1, N))
        j0, j1 = int(max((1 - y - R) / 2 * N, 0)), int(min((1 - y + R) / 2 * N + 1, N))
        if i0 >= i1 or j0 >= j1:
            continue
        X = ((np.arange(i0, i1) + .5) / N * 2 - 1 - x)[None].astype(F)
        Y = (1 - (np.arange(j0, j1) + .5) / N * 2 - y)[:, None].astype(F)
        d = np.hypot(X, Y)
        f = np.exp(-(d / s) ** 2.4) + .22 * np.exp(-(d / (2.1 * s)) ** 2)
        if br:
            for u, v in ((X, Y), (Y, X)):
                f = np.maximum(f, .85 * np.exp(-(v / (.26 * s)) ** 2) * np.clip(1 - np.abs(u) / R, 0, 1) ** 1.6)
        f = np.clip(f * k, 0, 1)
        av = a[j0:j1, i0:i1]
        ap = 1 - (1 - av) * (1 - f)
        q = (f / np.maximum(ap, 1e-4))[..., None]                            # (posée PAR-DESSUS : elle garde sa couleur même sur le vide)
        c[j0:j1, i0:i1] = c[j0:j1, i0:i1] * (1 - q) + col * q
        a[j0:j1, i0:i1] = ap


def galaxie(nom=""):
    P = {k: rvb(*v) for k, v in PALETTES[nom].items()}
    N = 2048
    X, Y, r, th = grille(N)
    lr = np.log(np.maximum(r, .01))
    # le repère des bras : s le long du bras, q en travers. Le bruit y est étiré dans la longueur : des filaments, pas de la fumée
    enr = th - angle_bras(r)
    tour = enr / (2 * np.pi)
    ond = fbm(lr * 2.2 + 20, tour * 6, 3, 3, 6) - .5
    ps = phase(r, th + .95 * ond * lisse(r, .12, .5))
    fil = fbm(lr * 3.0 + 40, tour * 26, 11, 5, 26, rude=.58)                 # filaments fins, le long du bras
    gros = fbm(lr * 3.4 + 9, tour * 8, 23, 4, 8)                              # grumeaux
    plume = fbm(lr * 5 + 50, tour * 16 + lr * 7, 61, 4, 16, rude=.55)      # des plumes, de biais : elles sortent du bras
    larg = .40 + .20 * r + .22 * (gros - .5)
    bras = np.exp(-np.abs(ps / larg) ** 2.0)
    crete = np.exp(-np.abs((ps + .06) / (.34 * larg)) ** 1.7)
    radial = lisse(r, .06, .15) * (1 - lisse(r, R_BRAS - .24, R_BRAS + .06)) ** 1.1
    bout = np.clip(1.15 - .46 * lisse(r, .50, .95) * (1.5 - 1.2 * gros), 0, 1)
    # entre les deux grands bras, deux bras pâles et des plumes : un vrai disque, pas deux rubans
    ps4 = (ps + np.pi / 2 + .5) % np.pi - np.pi / 2
    pale = (np.exp(-np.abs(ps4 / .34) ** 2) * .50 + .42 * lisse(plume, .46, .74)) * lisse(r, .16, .30) * (1 - lisse(r, .48, .84))
    dens = bras * radial * bout * (.30 + 1.10 * fil + .35 * (plume - .5)) + .55 * pale * (.3 + fil)
    dens = np.clip(dens, 0, 1.2)
    vif = crete * radial * bout * lisse(fil + .30 * (plume - .5), .36, .74)
    # LES POUSSIÈRES : une bande sombre qui coupe le bras du côté intérieur, avec ses éperons, et des veines qui le traversent
    dec = ps - larg * .62
    epe = fbm(lr * 5, tour * 20 + lr * 9, 37, 4, 20, crete=True)
    pous = np.exp(-np.abs(dec / (.105 + .07 * gros)) ** 2.4) * lisse(epe, .34, .60) * lisse(r, .05, .11) * (1 - lisse(r, .66, .88))
    vein = lisse(fbm(lr * 5 + 70, tour * 15 + lr * 10, 51, 5, 15, crete=True, rude=.6), .72, .88) * np.clip(bras * 1.2, 0, 1) * lisse(r, .12, .2) * (1 - lisse(r, .6, .85))
    pous = np.clip(pous * 1.1 + .8 * vein, 0, 1)
    # LE NOYAU : un bulbe doré, un peu allongé (une petite barre d'où partent les deux bras)
    a0 = angle_bras(R0)
    bx, by = X * np.cos(a0) + Y * np.sin(a0), -X * np.sin(a0) + Y * np.cos(a0)
    rb = np.hypot(bx * .74, by * 1.12)
    bulbe = np.exp(-(rb / .125) ** 1.35)
    coeur = np.exp(-(rb / .050) ** 1.7)
    # --- la couleur
    c = np.broadcast_to(P["nuit"], (N, N, 3)).astype(F)
    c = melange(c, P["ciel"], .55 + .9 * dens)
    c = melange(c, P["bras"], 1.25 * dens)
    c = melange(c, P["clair"], 1.30 * np.clip(dens - .28, 0, 1) + .80 * vif)
    c = melange(c, P["fin"], .85 * np.clip(vif - .34, 0, 1) * 1.5)
    chaud = np.exp(-(r / .25) ** 2)                                         # près du noyau, les bras se réchauffent
    c = melange(c, P["noyau"], .75 * chaud * (.35 + dens))
    # LES NÉBULEUSES : des bouquets roses le long des bras, juste derrière les poussières
    rng = np.random.default_rng(77)
    nb = np.zeros((N, N), F)
    for i in range(34):
        rr = rng.uniform(.18, .70)
        t = angle_bras(rr) + (i % 2) * np.pi + rng.normal(-.10, .09)
        x, y, s = rr * np.cos(t), rr * np.sin(t), rng.uniform(.010, .026) * (1.25 - .5 * rr)
        nb = np.maximum(nb, rng.uniform(.55, 1) * np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / s ** 2) ** .8))
    nb *= .55 + .9 * fil
    c = melange(c, P["neb"], 1.1 * nb)
    c = melange(c, P["nebc"], 1.3 * np.clip(nb - .50, 0, 1))
    c = melange(c, P["poussiere"], .92 * pous)
    c = melange(c, P["noyau"], 1.05 * bulbe * (1 - .55 * pous))
    c = melange(c, P["coeur"], np.clip(1.15 * coeur + .35 * np.clip(bulbe - .55, 0, 1), 0, 1))
    # --- l'opacité : la silhouette, ce sont les BRAS (jamais un rond). Un peu de nuit autour d'eux, pour se détacher d'un ciel clair
    large = np.exp(-np.abs((ps + .10) / (larg * 1.9)) ** 2.4) * radial * bout
    fond = (1 - lisse(r, .30, .86)) * (.84 + .30 * (gros - .5))               # la nuit entre les bras, à travers laquelle on voit
    a = np.maximum(.42 * large, fond) + .72 * np.clip(dens * 1.5, 0, 1) + .35 * vif
    a = np.maximum(a, .84 * pous * np.clip(large * 1.3, 0, 1))
    a = np.maximum(a, .95 * np.clip(nb * 1.2, 0, 1))
    a = 1 - (1 - np.clip(a, 0, .94)) * (1 - .97 * np.clip(bulbe * 1.5, 0, 1)) * (1 - .22 * (1 - lisse(r, .10, .52)))
    a = np.clip((a - .03) / .97, 0, 1) * (1 - lisse(r, .90, .985))
    c = melange(c, P["clair"], 1 - lisse(a, .01, .09))                      # (sous le vide : une teinte claire, sinon les étoiles du bord ont un cerne gris)
    # LES ÉTOILES : trois tailles, serrées dans les bras
    E = []
    def tirer(n, s, k, br, etal, cols):
        while n > 0:
            rr = rng.uniform(.10, .93) ** .9
            t = angle_bras(rr) + rng.integers(2) * np.pi + rng.normal(0, etal)
            E.append((rr * np.cos(t), rr * np.sin(t), s * rng.uniform(.75, 1.3), k * rng.uniform(.6, 1) * (1 - .5 * lisse(rr, .7, .95)), P[cols[rng.integers(len(cols))]], br))
            n -= 1
    tirer(2600, .0017, .90, False, .42, ["fin", "fin", "clair", "coeur"])
    tirer(420, .0034, 1.0, False, .34, ["fin", "coeur", "fin", "nebc"])
    for i in range(520):                                                      # le bulbe est fait d'étoiles, lui aussi
        x, y = rng.normal(0, .085), rng.normal(0, .060)
        E.append((x * np.cos(a0) - y * np.sin(a0), x * np.sin(a0) + y * np.cos(a0), rng.uniform(.0015, .0034), rng.uniform(.5, .95), P["coeur"], False))
    tirer(40, .0062, 1.0, True, .24, ["fin", "coeur", "fin"])
    c = c.copy()
    etoiles(N, E, c, a)
    ecrire("MW_Galaxie.png" if not nom else "couleurs/MW_Galaxie_%s.png" % nom, reduire(c, a, 2, P["clair"]))


def disque(nom=""):
    """le disque d'accrétion. Le bord intérieur (r = 0,30) touche la bille ; tout s'enroule vers elle"""
    P = {k: rvb(*v) for k, v in PALETTES[nom].items()}
    N = 2048
    X, Y, r, th = grille(N)
    lr = np.log(np.maximum(r, .05))
    tour = (th - 2.1 * lr) / (2 * np.pi)                                      # (l'enroulement : il tourne comme la galaxie)
    lon = fbm(lr * 17 + 60, tour * 3, 5, 4, 3, rude=.62)                      # des sillons presque ronds
    fin = fbm(lr * 46 + 10, tour * 7, 15, 3, 7, rude=.6)
    bras = .5 + .5 * np.cos(2 * (th - 2.9 * lr) + 5 * (lon - .5))             # deux grandes vagues : on VOIT qu'il tourne
    k = np.clip((r - .30) / (.97 - .30), 0, 1)
    f = np.clip(.15 + 1.5 * (lon - .28) + .55 * (fin - .5), 0, 1)
    chaleur = np.clip(1.02 - 1.28 * k + .46 * (f - .5) + .26 * (bras - .5), 0, 1)
    c = melange(np.broadcast_to(P["braise"], (N, N, 3)).astype(F), P["feu"], lisse(chaleur, .0, .16))
    c = melange(c, P["or_"], lisse(chaleur, .38, .62))
    c = melange(c, P["or_c"], lisse(chaleur, .62, .84))
    c = melange(c, P["coeur"], lisse(chaleur, .86, 1.0))
    c *= (.60 + .52 * f)[..., None]
    bord = .80 + .15 * (bras - .5) + .16 * (lon - .5)                         # le bord dehors : des langues, pas un cercle
    a = lisse(r, .285, .305) * (1 - lisse(r, bord * .66, bord * 1.10)) * (.42 + 1.05 * f + .30 * (bras - .5))
    a = np.clip(a * 1.25, 0, .97)
    # un fil d'or net au plus près de la bille, et un sillon vide (on voit qu'il est fait d'anneaux)
    a *= 1 - .75 * np.exp(-((r - .455 - .012 * (lon - .5)) / .010) ** 2)
    fil = np.exp(-((r - .318) / .010) ** 2)
    c = melange(c, P["coeur"], fil)
    a = np.maximum(a, fil)
    rng = np.random.default_rng(4)
    E = []
    for i in range(240):
        rr, t = rng.uniform(.34, .90), rng.uniform(0, 2 * np.pi)
        E.append((rr * np.cos(t), rr * np.sin(t), rng.uniform(.0025, .0055), rng.uniform(.5, 1) * (1 - .6 * lisse(rr, .6, .9)), P["coeur" if i % 3 else "or_c"], False))
    etoiles(N, E, c, a)
    ecrire("EH_Disque.png" if not nom else "couleurs/EH_Disque_%s.png" % nom, reduire(np.clip(c, 0, 1), a, 2))


def lentille(nom=""):
    """la bille va jusqu'à r = 0,56. Autour : l'anneau de photons (un fil), et l'image du fond du disque, tordue par-dessus"""
    P = {k: rvb(*v) for k, v in PALETTES[nom].items()}
    N = 1536
    X, Y, r, th = grille(N)
    fil = np.exp(-np.abs((r - .585) / .016) ** 2.2)
    haut = np.clip(np.sin(th), 0, 1)
    ep = .020 + .150 * haut ** .8                                             # l'arche : épaisse en haut, rien sur les côtés
    u = (r - .605) / np.maximum(ep, 1e-3)
    strie = .55 + .6 * fbm(u * 3.2 + 30, th * 3 + 20, 9, 3)
    arche = np.where(u > 0, 1 - lisse(u, .55, 1.15), 0) * strie * lisse(haut, .02, .35)
    bas = np.clip(-np.sin(th), 0, 1)
    dessous = np.exp(-np.abs((r - .625) / (.012 + .030 * bas)) ** 2) * lisse(bas, .1, .6) * .6
    c = melange(np.broadcast_to(P["feu"], (N, N, 3)).astype(F), P["or_"], lisse(arche + dessous, .30, .70))
    c = melange(c, P["or_c"], lisse(arche, .40, .75))
    c = melange(c, P["coeur"], fil)
    lueur = .12 * np.exp(-((r - .58) / .10) ** 2) * (r > .56)
    a = 1 - (1 - .98 * fil) * (1 - .97 * np.clip(arche * 1.35, 0, 1)) * (1 - dessous) * (1 - lueur)
    a *= lisse(r, .535, .56) * (1 - lisse(r, .90, .98))
    ecrire("EH_Lentille.png" if not nom else "couleurs/EH_Lentille_%s.png" % nom, reduire(c, a, 3))


def blanche(nom, N, S, a, gris=None):
    c = np.ones((N * S, N * S, 3), F) * (1 if gris is None else gris[..., None])
    ecrire(nom, reduire(c, np.clip(a, 0, 1), S))


def petites():
    X, Y, r, th = grille(1536)
    u = np.abs(th)
    # l'onde : un fil net, et derrière lui une traîne de petits traits (elle a l'air de filer)
    t = np.clip((.93 - r) / .24, 0, 1)
    strie = lisse(fbm(r * 2.0, (th / (2 * np.pi) % 1) * 90, 8, 2, 90), .46, .70)
    a = np.exp(-np.abs((r - .93) / .014) ** 2.4) + (r < .93) * (1 - t) ** 2.4 * (.06 + .42 * strie) * (t < 1)
    blanche("EH_Onde.png", 512, 3, a * (1 - lisse(r, .965, .99)))
    X, Y, r, th = grille(1024)
    u, v = np.abs(X), np.abs(Y)
    br = lambda l, w, lo, ep: np.exp(-(w / (ep * np.clip(1 - l / lo, .02, 1) ** .8)) ** 2) * np.clip(1 - l / lo, 0, 1) ** .6
    d1, d2 = np.abs(X + Y) / 2 ** .5, np.abs(X - Y) / 2 ** .5
    a = np.maximum.reduce([br(v, u, .96, .046), br(u, v, .74, .046), .55 * br(d1, d2, .36, .034), .55 * br(d2, d1, .36, .034)])
    a = 1 - (1 - a) * (1 - np.exp(-(r / .150) ** 2.4)) * (1 - .15 * np.clip(1 - r / .46, 0, 1) ** 2)
    blanche("AN_Etoile.png", 256, 4, a * (1 - lisse(r, .93, .99)))
    rng = np.random.default_rng(21)
    pts = []
    while len(pts) < 13:
        p = rng.uniform(-.8, .8, 2)
        if np.hypot(*p) < .78 and all(np.hypot(*(p - q)) > .26 for q in pts):
            pts.append(p)
    a = np.zeros_like(r)
    for i, p in enumerate(pts):
        d = np.hypot(X - p[0], Y - p[1])
        s = .075 if i < 2 else .050 if i < 6 else .034
        a = np.maximum(a, np.exp(-(d / s) ** 2.6))
        if i < 2:
            for q, w in ((X - p[0], Y - p[1]), (Y - p[1], X - p[0])):
                a = np.maximum(a, .9 * np.exp(-(w / .016) ** 2) * np.clip(1 - np.abs(q) / .26, 0, 1) ** 1.4)
    blanche("AN_Semis.png", 256, 4, a * (1 - lisse(r, .90, .98)))
    # le trait : doux en travers, effilé aux deux bouts. L'image est la même tournée d'un quart de tour : Roblox peut la poser comme il veut
    w = lambda q: np.exp(-(q / .46) ** 2.2) * np.clip(1 - q ** 4, 0, 1)
    a = np.minimum(1.25 * w(v) * w(u), 1)
    blanche("MW_Trait.png", 256, 4, np.clip(a, 0, 1))


if __name__ == "__main__":
    quoi = sys.argv[1:] or ["galaxie", "disque", "petites", "couleurs"]
    if "galaxie" in quoi:
        galaxie()
    if "disque" in quoi:
        disque()
        lentille()
    if "petites" in quoi:
        petites()
    if "couleurs" in quoi:
        for n in PALETTES:
            if n:
                galaxie(n)
                disque(n)
                lentille(n)
    print("FINI")
