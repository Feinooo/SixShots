# -*- coding: utf-8 -*-
"""SIX SHOTS, camouflages du Classic : LES PLANCHES.   python -I 4_planches.py huit | quatre | comparaison | soleil   (rendus lus dans _cache/rendus)"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planches_outils import *
R = os.path.join(CACHE, "rendus")
HUIT = [("OilSlick", "OIL SLICK", "acier noir poli, film arc-en-ciel de l'essence sur l'eau"), ("Dazzle", "DAZZLE", "camouflage géométrique des navires d'il y a cent ans"),
        ("Doodle", "DOODLE", "page de cahier gribouillée ; le manche est un crayon"), ("Wildflower", "WILDFLOWER", "fleurs des champs pressées sous un vernis bleu nuit"),
        ("Stickers", "STICKER BOMB", "acier brossé couvert d'autocollants en vinyle"), ("Denim", "DENIM", "jean brut, surpiqûres orange, cuir, rivets de cuivre"),
        ("Sunburst", "SUNBURST", "érable flammé verni comme une guitare électrique"), ("Bandana", "BANDANA", "foulard de cow-boy, motif cachemire")]
FOND = (0.086, 0.090, 0.110)


def huit():
    CW, CH, M, T = 1190, 440, 24, 96; P = np.zeros((T + 4 * (CH + M) + M, 2 * CW + 3 * M, 3), np.float32) + np.array(FOND, np.float32)
    ecrire_texte(P, "LES 8 IDÉES POUR LE CLASSIC", M, 56, 38, police="noir"); ecrire_texte(P, "à gauche : gros plan x 2,2   ·   à droite : la vraie taille à l'écran (1080p), au soleil puis à l'ombre", M + 2, 84, 20, (0.66, 0.69, 0.76), "texte")
    for i, (n, nom, idee) in enumerate(HUIT):
        x, y = M + (i % 2) * (CW + M), T + (i // 2) * (CH + M) + 8; b = os.path.join(R, "idee_" + n); boite(P, x, y, CW, CH, (0.13, 0.135, 0.16), 14)
        l = ecrire_texte(P, nom, x + 18, y + 38, 28, (1, 0.86, 0.30), "noir"); ecrire_texte(P, idee, x + 18 + l, y + 37, 19, (0.82, 0.84, 0.88), "texte")
        g = comme_en_jeu(b + "_gros_soleil.png", "soleil", True); poser(P, reech(g, 790, 369), x + 16, y + 56)
        for k, lum in enumerate(("soleil", "ombre")):
            poser(P, comme_en_jeu(b + "_jeu_%s.png" % lum, lum)[98:278, 64:420], x + 820, y + 56 + k * 189)
    ecrire(P, os.path.join(ICI, "planche_8.png"))


QUATRE = [("OilSlick", "OIL SLICK", "acier noir poli, film arc-en-ciel de l'essence sur l'eau", (20, 220, 200)), ("Dazzle", "DAZZLE", "peinture des navires d'il y a cent ans, usée jusqu'à l'acier", (255, 98, 78)),
          ("Doodle", "DOODLE", "une page de cahier gribouillée, un crayon pour manche", (255, 214, 40)), ("Wildflower", "WILDFLOWER", "fleurs des champs sous un vernis bleu nuit, ferrures de laiton", (98, 140, 255))]


def decoupe(f, marge=6):
    """rendu à fond transparent, recadré sur le couteau : image prémultipliée + alpha"""
    c, a = rgba(f); y, x = np.nonzero(a > 0.02); s = np.s_[max(y.min() - marge, 0):y.max() + marge, max(x.min() - marge, 0):x.max() + marge]; return np.dstack([c * a[..., None], a])[s]


def coller(P, q, x, y, w, ombre=0.0):
    """pose un couteau découpé, largeur w ; renvoie sa hauteur"""
    h = int(q.shape[0] * w / q.shape[1]); q = reech(q, w, h)
    if ombre:
        m = np.zeros((h + 120, w + 120), np.float32); m[60:60 + h, 60:60 + w] = q[..., 3]; m = flouter(m, 14) * ombre; X, Y = x - 60 + 10, y - 60 + 26
        X0, Y0, X1, Y1 = max(X, 0), max(Y, 0), min(X + w + 120, P.shape[1]), min(Y + h + 120, P.shape[0]); P[Y0:Y1, X0:X1] *= 1 - m[Y0 - Y:Y1 - Y, X0 - X:X1 - X, None]
    z = P[y:y + h, x:x + w]; z[:] = z * (1 - q[..., 3:4]) + q[..., :3]; return h


def quatre():
    CW, CH, M, T = 1230, 800, 26, 100; P = np.zeros((T + 2 * (CH + M) + 6, 2 * CW + 3 * M, 3), np.float32) + np.array(FOND, np.float32)
    ecrire_texte(P, "LES 4 CAMOUFLAGES DU CLASSIC", M, 60, 40, police="noir"); ecrire_texte(P, "en bas : la vraie taille à l'écran (1080p), au soleil et à l'ombre, puis l'autre face", M + 2, 88, 20, (0.66, 0.69, 0.76), "texte")
    for i, (n, nom, idee, c) in enumerate(QUATRE):
        x, y = M + (i % 2) * (CW + M), T + (i // 2) * (CH + M) + 6; c = np.array(c, np.float32) / 255; b = os.path.join(R, "K_" + n)
        yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); g = np.exp(-(((xx - CW * .5) / (CW * .42)) ** 2 + ((yy - 330) / 260) ** 2)); f = np.array((0.105, 0.11, 0.135), np.float32) + g[..., None] * (c * 0.30 + 0.05)
        poser(P, f, x, y); P[y:y + 6, x:x + CW] = c
        ecrire_texte(P, nom, x + 28, y + 62, 44, c * 0.85 + 0.15, "noir"); ecrire_texte(P, idee, x + 30, y + 94, 21, (0.84, 0.86, 0.90), "texte")
        q = decoupe(b + "_hero.png"); w = 1130; h = int(q.shape[0] * w / q.shape[1])
        if h > 440:
            w = int(w * 440 / h); h = 440
        coller(P, q, x + (CW - w) // 2, y + 110 + (440 - h) // 2, w, 0.55)
        for k, lum in enumerate(("soleil", "ombre")):
            poser(P, comme_en_jeu(b + "_jeu_%s.png" % lum, lum)[88:278, 60:420], x + 24 + k * 376, y + CH - 214)
        q = decoupe(b + "_profil_g.png"); coller(P, q, x + 796, y + CH - 170, 410, 0.4)
    ecrire(P, os.path.join(ICI, "planche_4.png"))


def comparaison():
    M, W, H = 22, 520, 300; P = np.zeros((1440, 5 * (W - 100) + 6 * M, 3), np.float32) + np.array(FOND, np.float32)
    l = ecrire_texte(P, "À CÔTÉ DU CLASSIC GRATUIT", M, 50, 32, police="noir"); ecrire_texte(P, "vraie taille à l'écran (1080p), au soleil puis à l'ombre", M + l + 10, 48, 20, (0.66, 0.69, 0.76), "texte"); cw = W - 100
    for i, (n, nom) in enumerate([("classic", "CLASSIC (gratuit)")] + [("K_" + q[0], q[1]) for q in QUATRE]):
        x = M + i * (cw + M); ecrire_texte(P, nom, x, 92, 24, (1, 0.86, 0.30), "gras")
        for k, lum in enumerate(("soleil", "ombre")):
            poser(P, comme_en_jeu(os.path.join(R, "%s_jeu_%s.png" % (n, lum)), lum)[80:290, 40:40 + cw], x, 106 + k * 220)
    y = 600; l = ecrire_texte(P, "À CÔTÉ DES ARMES HAUT DE GAMME", M, y, 32, police="noir"); ecrire_texte(P, "même morceau d'écran pour les quatre, réduit à 58 % ; même soleil, même ombre", M + l + 10, y - 2, 20, (0.66, 0.69, 0.76), "texte")
    cw = (P.shape[1] - 5 * M) // 4; L0 = int(cw / 0.58); h = 370; H0 = int(h / 0.58)
    for i, (n, nom, v) in enumerate([("RGX", "RGX", "arme"), ("Mosquito", "MOSQUITO", "arme"), ("KrakenPearl", "KRAKEN PEARL", "arme"), ("large_OilSlick", "OIL SLICK", "jeu")]):
        x = M + i * (cw + M); ecrire_texte(P, nom, x, y + 42, 24, (1, 0.86, 0.30), "gras")
        for k, lum in enumerate(("soleil", "ombre")):
            im = comme_en_jeu(os.path.join(R, "%s_%s_%s.png" % (n, v, lum)), lum, coin=(700, 300)); poser(P, reech(im[im.shape[0] - H0:, 60:60 + L0], cw, h), x, y + 56 + k * (h + 12))
    ecrire(P, os.path.join(ICI, "comparaison.png"))


def soleil():
    """l'épreuve du plein soleil de GRIDLOCK : la texture seule, puis avec la copie blanche Eclat_Lame que le jeu pose sur la lame"""
    M, W, H, T = 22, 700, 300, 118; P = np.zeros((T + 4 * (H + 40) + 10, 2 * W + 3 * M, 3), np.float32) + np.array(FOND, np.float32)
    ecrire_texte(P, "PLEIN SOLEIL, COMME SUR GRIDLOCK", M, 50, 32, police="noir")
    for j, (p, t) in enumerate((("nu_", "la texture seule"), ("voile_", "avec la copie blanche Eclat_Lame du jeu (opacité estimée)"))):
        x = M + j * (W + M); ecrire_texte(P, t, x, 92, 22, (1, 0.86, 0.30), "gras")
        for i, (n, nom, _, _) in enumerate(QUATRE):
            y = T + i * (H + 40); im = comme_en_jeu(os.path.join(R, p + n + "_jeu_grid.png"), "grid"); poser(P, reech(im[122:272, 55:405], W, H), x, y); ecrire_texte(P, nom, x, y + H + 24, 20, (0.8, 0.82, 0.88), "texte")
    ecrire(P, os.path.join(ICI, "plein_soleil.png"))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
