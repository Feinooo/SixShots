# -*- coding: utf-8 -*-
"""Les 4 couleurs du Sheriff MOSQUITO : 4 vrais insectes, 4 matières.
Trois repères suivent l'anatomie du modèle : segments de l'abdomen (crosse), anneaux de la trompe (canon), plaques du thorax (dos)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Mosquito")
AXE_CROSSE = np.array((0, 0.2419, -0.9703), np.float32)
LUNULES = np.array((-22, -3, 19, 38, 56, 75, 92, 108, 128), np.float32)        # bagues d'argent mesurées sur l'abdomen (mm le long de la crosse)
ANNEAUX = np.array((-250, -204.5, -175.5, -145.5, -112.5, -79.0, -45), np.float32)   # anneaux du canon (y, mm)
_TH = np.array([(-30, 8.6), (-15, 9.6), (0, 11.0), (20, 13.6), (40, 15.6), (60, 16.6), (80, 16.4), (100, 15.2), (120, 13.6), (145, 12.4)], np.float32)
_TK = {5: 17.0, 4: 35.0, 3: 53.0, 2: 73.0, 1: 94.0}


def _part(v, S):
    i = np.clip(np.searchsorted(S, v) - 1, 0, len(S) - 2)
    return i, np.clip((v - S[i]) / (S[i + 1] - S[i]), 0, 1).astype(np.float32)


def segment(z):
    """(numéro, avancée 0..1) dans le segment de l'abdomen, du haut vers le bas de la crosse"""
    return _part(z.p @ AXE_CROSSE, LUNULES)


def tube(z):
    """(numéro, avancée 0..1) entre deux anneaux du canon, de la bouche vers le barillet"""
    return _part(z.p[:, 1], ANNEAUX)


def plaque(z):
    """(numéro 5..1, avancée 0..1) dans la plaque du thorax : 0 = sous la plaque du dessus, 1 = bord libre, contre la lumière"""
    x, y, h = z.p.T
    th = np.degrees(np.arctan2(y - 9.0, h - 34.0)); W = np.interp(th, _TH[:, 0], _TH[:, 1])
    p = np.arcsin(np.clip(np.abs(x) / W, 0, 1) ** 1.125)
    li = {k: _TK[k] + 27.0 * (1 - np.cos(p)) + 1.1 * np.sin(3.1 * p + 1.7 * k) for k in _TK}
    haut = -11 + 44 * (1 - np.cos(p))
    num = np.ones(len(x), int); f = np.zeros(len(x), np.float32)
    for k, a, b in ((5, haut, li[5]), (4, li[5], li[4]), (3, li[4], li[3]), (2, li[3], li[2]), (1, li[2], li[1])):
        m = th > a
        num[m] = k; f[m] = ((th - a) / np.maximum(b - a, 1))[m]
    return num, np.clip(f, 0, 1)


def suivre(mat, repere, stops, bruite=0.05, ech=10, g=0, force=1.0, courbe=None):
    """rampe le long d'un repère (segment, tube ou plaque)"""
    def f(z, o):
        t = repere(z)[1] + bruite * 2 * (fbm(z.p / ech, 3, g) - 0.5)
        if courbe:
            t = t + courbe(z)
        return o * (1 - force) + rampe(np.clip(t, 0, 1), stops) * force
    return mat._op(f)


def argent(z):
    """la bague ou l'écaille d'argent peinte dans la laque d'origine"""
    return doux(z.orig[:, 0], 0.52, 0.70)


def flanc(z):
    return doux(np.abs(z.n[:, 0]), 0.45, 0.85)


def dos(z):
    """1 = face tournée vers le tireur (crosse, thorax) ou vers le haut (canon)"""
    return doux(z.n[:, 1], 0.35, 0.75)


def unis(lum, membrane, transp, nervure, oeil):
    return {"Lueur_Thorax_": lum["allume"], "Lueur_Trompe_": lum["allume"], "Barillet_Serum_": lum["allume"], "Facette_": oeil,
            "Membrane_": dict(couleur=list(membrane), transparence=transp), "Nervure_": nervure}


def lumieres(eteint, allume, plein_feu, second):
    return dict(eteint=eteint, allume=allume, plein_feu=plein_feu, second=second)


# ------------------------------------------------------------------ 1. SCARAB : carapace de scarabée bijou, métal vivant qui vire du vert à l'or et au cuivre
VERT, SARCELLE, OR, CUIVRE, PRUNE = (0, 158, 92), (0, 98, 108), (150, 196, 48), (232, 112, 48), (96, 30, 92)
BIJOU = [(0, (0, 74, 96)), (0.16, SARCELLE), (0.44, VERT), (0.70, (52, 184, 76)), (0.82, OR), (0.91, CUIVRE), (1, (200, 84, 60))]
L = lumieres((58, 14, 84), (190, 44, 255), (216, 118, 255), (40, 200, 170))
A.couleur("Scarab", "Un scarabée bijou : une carapace qui vire du vert à l'or, puis au cuivre, segment par segment.",
    "Chitine irisée émeraude, or et cuivre, anneaux d'or rose", "Violet améthyste",
    {("Laque", "@Corps_Carcasse", "@Chien"): Mat((168, 84, 66)).irise([(0, (206, 112, 68)), (0.5, (150, 62, 78)), (1, (206, 112, 68))], 0.7, 26, 0.7, 3).grain(0.5).creux((70, 28, 62), 0.45).aretes((252, 196, 140), 0.45),
         **dict(Laque=suivre(Mat(VERT), tube, BIJOU, 0.05, 16, 3).grain(0.5).creux((0, 52, 56), 0.5).aretes((236, 220, 130), 0.45),
         LaqueCoque=Mat(VERT).irise([(0, SARCELLE), (0.40, VERT), (0.66, (30, 176, 82)), (0.84, (90, 190, 66)), (0.93, VERT), (1, SARCELLE)], 0.9, 52, 0.6, 5, (0.5, 0.4, 0.6)).grain(0.5).selon(argent, (240, 196, 120)).creux((0, 50, 56), 0.55).aretes((226, 220, 130), 0.4),
         LaquePlaque=suivre(Mat(VERT), plaque, BIJOU, 0.05, 9, 4).grain(0.5).creux((40, 24, 62), 0.45, 0.05, 0.4).aretes((250, 214, 140), 0.45),
         LaqueAbdomen=suivre(Mat(VERT), segment, BIJOU, 0.03, 12, 6).grain(0.4).selon(argent, (244, 200, 124)).creux((0, 50, 56), 0.5).aretes((236, 220, 130), 0.4),
         Argent=metal((240, 184, 128), (255, 226, 186), (150, 86, 60)), Acier=metal((52, 138, 124), (170, 226, 190), (24, 92, 88)), AcierPoli=metal((224, 168, 96), (255, 224, 160), (140, 84, 50)),
         Ame=Mat((48, 46, 58)), Grenat=Mat((172, 50, 226)))},
    pastille=(10, 152, 86), corps=(10, 146, 88), crosse=(20, 150, 90), detail=(240, 184, 128), accent=L["allume"],
    unis=unis(L, (96, 206, 160), 0.50, (226, 150, 84), (150, 58, 40)), lumieres=L,
    effets=fx((198, 70, 255), (240, 218, 255), (58, 18, 84), (40, 196, 150)))

# ------------------------------------------------------------------ 2. WASP : guêpe, jaune ciré et bandes noires nettes, pointes au milieu du dos
NOIR, JAUNE = (56, 48, 48), (255, 192, 10)
L = lumieres((80, 30, 6), (255, 104, 0), (255, 150, 34), (110, 170, 20))


def pointe(z):
    """sur le dos, la bande noire de la guêpe descend en pointe"""
    x = np.abs(z.p[:, 0]); return 0.30 * dos(z) * (1 - doux(x, 1.0, 8.0))


GUEPE = [(0, NOIR), (0.36, NOIR), (0.41, (190, 104, 12)), (0.46, JAUNE), (1, (255, 206, 44))]
A.couleur("Wasp", "Une guêpe : jaune ciré, bandes noires en pointe et dard prêt à piquer.",
    "Chitine jaune cirée à bandes noires, métal bruni", "Orange venin",
    dict(Laque=suivre(Mat(JAUNE), tube, [(0, (255, 206, 44)), (0.58, JAUNE), (0.63, (190, 104, 12)), (0.68, NOIR), (1, NOIR)], 0.02, 9, 3).grain(0.4).creux((150, 78, 8), 0.4).aretes((255, 232, 130), 0.35),
         LaqueCoque=Mat(JAUNE).selon(lambda z: (z.p[:, 2] < 25) * sum(doux(z.p[:, 1] + 0.42 * z.p[:, 2], a, a + 1.2) * (1 - doux(z.p[:, 1] + 0.42 * z.p[:, 2], a + 7, a + 8.2)) for a in (-26, -8, 10)) + (1 - doux(z.p[:, 1], -56, -53)), NOIR).grain(0.4).selon(argent, (255, 232, 150)).creux((120, 62, 10), 0.5).aretes((255, 232, 130), 0.4),
         LaquePlaque=suivre(Mat(JAUNE), plaque, [(0, NOIR), (0.24, NOIR), (0.30, (190, 104, 12)), (0.35, JAUNE), (0.58, (255, 206, 40)), (0.63, (190, 104, 12)), (0.68, NOIR), (1, NOIR)], 0.02, 8, 4).grain(0.4).creux((110, 56, 10), 0.4).aretes((255, 226, 120), 0.25),
         LaqueAbdomen=suivre(Mat(JAUNE), segment, GUEPE, 0.02, 9, 6, courbe=lambda z: -pointe(z)).grain(0.4).selon(argent, NOIR).creux((130, 66, 8), 0.35).aretes((255, 232, 130), 0.3),
         Argent=metal((98, 88, 86), (170, 150, 130), (88, 78, 78)), Acier=metal((112, 100, 96), (196, 172, 140), (88, 78, 78)), AcierPoli=metal((216, 168, 84), (255, 220, 140), (130, 88, 40)),
         Ame=Mat((50, 44, 44)), Grenat=Mat((236, 96, 10))),
    pastille=(255, 192, 10), corps=(255, 192, 10), crosse=(255, 192, 10), detail=(98, 88, 86), accent=L["allume"],
    unis=unis(L, (232, 152, 52), 0.50, (92, 54, 26), (96, 40, 20)), lumieres=L,
    effets=fx((255, 126, 14), (255, 236, 170), (88, 40, 8), (110, 170, 20)))

# ------------------------------------------------------------------ 3. DRAGONFLY : libellule, émail bleu électrique, joints nuit, ailes de verre
AZUR, NUIT, CIEL = (0, 124, 236), (34, 42, 92), (70, 196, 246)
L = lumieres((6, 66, 44), (16, 214, 120), (96, 240, 146), (84, 110, 255))
A.couleur("Dragonfly", "Une libellule au-dessus de l'eau : corps bleu électrique, joints bleu nuit et ailes de verre.",
    "Émail bleu irisé, joints bleu nuit, anneaux de nacre", "Vert menthe",
    {("Laque", "@Corps_Carcasse", "@Chien"): Mat((44, 60, 142)).grain(0.5).creux((28, 34, 84), 0.45).aretes((120, 196, 246), 0.55),
         **dict(Laque=suivre(Mat(AZUR), tube, [(0, NUIT), (0.16, NUIT), (0.26, (0, 92, 214)), (0.60, AZUR), (0.90, CIEL), (1, CIEL)], 0.05, 12, 3).irise([(0, (60, 70, 226)), (0.5, (0, 170, 232)), (1, (60, 70, 226))], 0.22, 24, 0.8, 7).grain(0.4).creux((16, 34, 98), 0.45).aretes((160, 230, 255), 0.45),
         LaqueCoque=Mat(AZUR).irise([(0, (0, 104, 226)), (0.4, (0, 146, 238)), (0.65, (44, 190, 236)), (0.85, (70, 84, 230)), (1, (0, 104, 226))], 0.8, 36, 0.7, 5).grain(0.5).selon(argent, (206, 246, 240)).creux(NUIT, 0.55).aretes((160, 230, 255), 0.45),
         LaquePlaque=suivre(Mat(AZUR), plaque, [(0, NUIT), (0.22, (20, 62, 168)), (0.55, AZUR), (1, CIEL)], 0.03, 8, 4).grain(0.4).creux(NUIT, 0.4, 0.05, 0.4).aretes((180, 238, 255), 0.4),
         LaqueAbdomen=suivre(Mat(AZUR), segment, [(0, CIEL), (0.45, AZUR), (0.72, (0, 92, 214)), (0.82, NUIT), (1, NUIT)], 0.04, 9, 6, courbe=lambda z: 0.5 * pointe(z)).grain(0.4).selon(argent, (206, 246, 240)).creux((16, 34, 98), 0.4).aretes((160, 230, 255), 0.35),
         Argent=metal((200, 236, 234), (244, 255, 252), (110, 160, 176)), Acier=metal((86, 104, 160), (170, 196, 240), (60, 70, 120)), AcierPoli=metal((168, 206, 224), (232, 250, 255), (90, 120, 160)),
         Ame=Mat((40, 44, 66)), Grenat=Mat((20, 200, 110)))},
    pastille=(0, 128, 238), corps=(0, 124, 236), crosse=(0, 112, 220), detail=(200, 236, 234), accent=L["allume"],
    unis=unis(L, (206, 238, 246), 0.62, (44, 60, 124), (12, 130, 92)), lumieres=L,
    effets=fx((40, 224, 134), (220, 255, 236), (10, 66, 58), (84, 120, 255)))

# ------------------------------------------------------------------ 4. ROSY MOTH : papillon de nuit rose et jaune, écailles poudrées, duvet
ROSE, CREME, FRAISE = (244, 104, 154), (255, 230, 128), (214, 52, 116)
L = lumieres((94, 8, 50), (255, 18, 118), (255, 98, 146), (236, 116, 52))
A.couleur("Rosy Moth", "Le papillon de nuit rose et jaune : duvet citron, écailles roses poudrées, ailes bonbon.",
    "Écailles roses poudrées, duvet jaune crème, or rose", "Fuchsia",
    dict(Laque=suivre(Mat(ROSE), tube, [(0, CREME), (0.20, (255, 212, 134)), (0.42, (250, 140, 150)), (0.75, ROSE), (1, FRAISE)], 0.10, 8, 3).grain(0.4).creux((150, 34, 88), 0.4).aretes((255, 214, 220), 0.4),
         LaqueCoque=Mat(CREME).fibres((246, 196, 96), 3.0, 0.52, 0.16, 0.7, 5, 6).selon(lambda z: 1 - doux(z.p[:, 1] + 9 * (fbm(z.p / 3.5, 3, 8) - 0.5), -50, -18), ROSE).grain(0.4).selon(argent, (255, 246, 226)).creux((206, 84, 96), 0.45).aretes((255, 248, 214), 0.4),
         LaquePlaque=suivre(Mat(CREME), plaque, [(0, (246, 176, 110)), (0.20, (255, 218, 116)), (0.62, CREME), (0.80, (250, 146, 152)), (1, ROSE)], 0.10, 4, 4).fibres((250, 206, 104), 2.6, 0.54, 0.16, 0.35, 9, 6).grain(0.4).creux((190, 60, 92), 0.4, 0.05, 0.4).aretes((255, 236, 206), 0.3),
         LaqueAbdomen=suivre(Mat(ROSE), segment, [(0, CREME), (0.30, (255, 214, 122)), (0.52, (250, 150, 146)), (0.72, ROSE), (1, (232, 78, 136))], 0.10, 5, 6).grain(0.4).selon(argent, (255, 248, 226)).creux((170, 44, 96), 0.35).aretes((255, 226, 214), 0.3),
         Argent=metal((255, 226, 206), (255, 248, 236), (190, 120, 120)), Acier=metal((214, 120, 142), (255, 200, 200), (146, 70, 98)), AcierPoli=metal((246, 190, 150), (255, 230, 200), (170, 100, 96)),
         Ame=Mat((78, 44, 62)), Grenat=Mat((240, 30, 110))),
    pastille=(244, 112, 158), corps=(244, 104, 154), crosse=(250, 160, 146), detail=(255, 230, 128), accent=L["allume"],
    unis=unis(L, (255, 122, 172), 0.44, (255, 224, 120), (112, 28, 70)), lumieres=L,
    effets=fx((255, 60, 138), (255, 234, 214), (96, 16, 56), (238, 122, 60)))
A.livrer()
