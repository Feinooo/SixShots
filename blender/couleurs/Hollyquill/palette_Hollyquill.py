# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
S = Arme("Hollyquill"); K = Arme("HollyquillCouteau")
# pain d'épices : biscuit mat et glaçage, pas une laque métallisée (UNE carte métal, pour Gingerbread seulement)
BISCUIT = dict(metal={k: 0.06 for k in ("Laque_Canon", "Laque", "Laque_Carcasse", "Ruban")}, nom_cartes="Hollyquill_Biscuit")


def neige(a, b, force=1.0):
    """la neige posée : dessus de l'arme, bord irrégulier"""
    return lambda z: doux(z.n[:, 2] * 0.9 + (fbm(z.p / 8, 3, 12) - 0.5) * 0.9, a, b) * force


def laque(c, clair, creux, filet, blanc, vif, plus=lambda m: m):
    """laque de la base : son filigrane (or) et son givre peints à la main sont gardés, dans d'autres matières"""
    return plus(Mat(c).nuages(clair, ech=26, seuil=0.54, flou=0.2, force=0.6, g=3)).grain(0.5).creux(creux, 0.55).aretes(vif, 0.4).selon(givre, blanc, 0.9).selon(dore, filet)


def laques(f):
    return dict(Laque_Canon=f(), Laque=f(), Laque_Carcasse=f())


def piquants(*c):
    return Mat(c[1]).relire([(i / (len(c) - 1.0), x) for i, x in enumerate(c)])


def ampoules(a, b, c):
    return {"Ampoule_1": a, "Ampoule_4": a, "Ampoule_2": b, "Ampoule_5": b, "Ampoule_3": c, "Ampoule_6": c}


# ---------------------------------------------------------------- 1. nuit de Noël
f = lambda: laque((30, 48, 124), (52, 78, 172), (16, 24, 70), (226, 232, 246), (236, 244, 255), (130, 160, 236),
                  lambda m: m.points((250, 246, 214), ech=9, rayon=0.17, densite=0.42, g=5, flou=0.25).selon(neige(0.62, 0.86), (240, 246, 255)))
S.couleur("Silent Night", "La nuit de Noël : ciel étoilé, neige sur le canon, givre d'argent et bougies aux fenêtres.",
    "Laque bleu nuit étoilée, neige, argent, crosse bleu sapin", "Guirlande or, bleu et glace",
    dict(**laques(f), Or=metal((208, 216, 234), (252, 253, 255), (108, 118, 152)), AcierGivre=metal((236, 240, 250), (255, 255, 255), (150, 160, 190)),
         Laiton=metal((226, 232, 244)), Amorce=metal((250, 214, 130)), Pointe=Mat((70, 130, 255)), Ame=Mat((50, 54, 78)),
         Ruban=laque((44, 40, 116), (86, 74, 176), (20, 22, 66), (226, 232, 246), (236, 244, 255), (150, 160, 236),
                     lambda m: m.degrade([(0, (92, 78, 190)), (0.45, (52, 50, 140)), (1, (28, 38, 104))], axe="z", a=-90, b=40, bruite=0.08, g=3).points((255, 250, 220), ech=6, rayon=0.24, densite=0.85, g=9, flou=0.2)),
         Vert_Crosse=laque((24, 74, 96), (36, 98, 120), (14, 40, 58), (206, 216, 236), (232, 242, 255), (96, 156, 178)),
         Fil=Mat((60, 76, 120)), Houx=Mat((56, 128, 124)).grain(1).creux((26, 66, 74)).selon(givre, (230, 242, 255)), Baie=Mat((250, 196, 70)).grain(1), Calice=Mat((66, 62, 74)),
         Piquant=piquants((28, 40, 104), (84, 122, 220), (240, 246, 255))),
    pastille=(34, 54, 138), corps=(30, 48, 124), crosse=(24, 74, 96), detail=(208, 216, 234), accent=(255, 190, 56),
    unis=ampoules((255, 180, 40), (40, 110, 255), (30, 196, 255)), effets=fx((150, 184, 255), (246, 250, 255), (40, 52, 104), (255, 208, 96)))
K.couleur("Silent Night", "La nuit de Noël : ciel étoilé, givre d'argent.", "Acier bleui givré, argent", "",
    dict(LamePolie=metal((212, 224, 246), (250, 252, 255)), LameGivre=Mat((92, 122, 204)).relire([(0, (24, 46, 158)), (0.35, (44, 76, 196)), (0.7, (120, 156, 240)), (1, (232, 240, 255))]).aretes((236, 244, 255), 0.5),
         OrCisele=metal((206, 214, 232), (250, 252, 255), (96, 106, 140)), Or=metal((208, 216, 234), (252, 253, 255), (96, 106, 140)), Sapin=Mat((24, 40, 100)).grain(0.8), Piquant=piquants((26, 38, 98), (74, 108, 208), (214, 228, 255)),
         Ruban=Mat((190, 204, 234)).grain(0.8).creux((104, 118, 160)).selon(dore, (240, 246, 255)), Houx=Mat((52, 124, 124)).grain(0.8).selon(dore, (226, 234, 250)), Baie=Mat((250, 196, 70)).grain(0.8)),
    pastille=(34, 54, 138), corps=(92, 122, 204), crosse=(26, 38, 98), detail=(208, 216, 234), accent=(255, 190, 56), unis={}, effets=fx((150, 184, 255), (246, 250, 255), (40, 52, 104), (255, 208, 96)))

# ---------------------------------------------------------------- 2. pain d'épices
f = lambda: laque((186, 110, 54), (208, 134, 72), (104, 54, 28), (255, 250, 240), (255, 252, 246), (232, 168, 108),
                  lambda m: m.points((132, 72, 36), ech=3.4, rayon=0.30, densite=0.35, g=5, flou=0.4, force=0.7).points((234, 172, 104), ech=4.2, rayon=0.24, densite=0.3, g=8, flou=0.4, force=0.7))
sucre = lambda: Mat((255, 248, 240)).rayures((214, 26, 44), 11, 0.5, (0.25, 0.6, 1), 1.0, flou=0.06).grain(0.4).creux((160, 60, 60), 0.4)
S.couleur("Gingerbread", "Tout droit sorti du four : biscuit au gingembre, glaçage blanc, chocolat et sucre d'orge.",
    "Pain d'épices, glaçage royal, chocolat, sucre d'orge", "Guirlande de bonbons",
    dict(**laques(f), Or=metal((172, 104, 66), (240, 176, 126), (88, 50, 36)), AcierGivre=metal((255, 236, 214), (255, 252, 244), (170, 130, 104)),
         Laiton=metal((236, 176, 96)), Amorce=metal((255, 236, 214)), Pointe=Mat((226, 30, 48)), Ame=Mat((66, 44, 36)), Ruban=sucre(),
         Vert_Crosse=laque((104, 58, 38), (128, 74, 48), (56, 32, 26), (255, 248, 236), (255, 250, 242), (176, 114, 80)),
         Fil=Mat((96, 54, 36)), Houx=Mat((62, 160, 70)).grain(1).creux((28, 88, 42)).selon(givre, (255, 250, 242)), Baie=Mat((232, 30, 50)).grain(1), Calice=Mat((90, 54, 40)),
         Piquant=piquants((92, 48, 32), (204, 118, 62), (255, 250, 242))),
    pastille=(188, 112, 56), corps=(186, 110, 54), crosse=(104, 58, 38), detail=(255, 250, 240), accent=(255, 70, 120),
    unis=ampoules((255, 40, 96), (0, 206, 150), (255, 186, 20)), effets=fx((255, 186, 104), (255, 248, 236), (92, 52, 34), (255, 96, 116)), **BISCUIT)
K.couleur("Gingerbread", "Biscuit au gingembre, glaçage et sucre d'orge.", "Caramel, glaçage, chocolat", "",
    dict(LamePolie=metal((255, 214, 150), (255, 244, 214)), LameGivre=Mat((204, 128, 70)).relire([(0, (170, 84, 28)), (0.35, (200, 108, 42)), (0.7, (236, 176, 112)), (1, (255, 250, 240))]).aretes((255, 244, 224), 0.5),
         OrCisele=metal((176, 108, 70), (240, 178, 130), (88, 50, 36)), Or=metal((172, 104, 66), (240, 176, 126), (88, 50, 36)), Sapin=Mat((92, 52, 36)).grain(0.8), Piquant=piquants((96, 50, 34), (206, 122, 66), (255, 246, 232)),
         Ruban=sucre(), Houx=Mat((62, 160, 70)).grain(0.8).selon(dore, (255, 250, 240)), Baie=Mat((232, 30, 50)).grain(0.8)),
    pastille=(188, 112, 56), corps=(204, 128, 70), crosse=(96, 50, 34), detail=(255, 250, 240), accent=(255, 70, 120), unis={}, effets=fx((255, 186, 104), (255, 248, 236), (92, 52, 34), (255, 96, 116)))

# ---------------------------------------------------------------- 3. la fée Dragée
f = lambda: laque((126, 42, 140), (164, 70, 176), (62, 20, 78), (255, 206, 196), (255, 232, 246), (226, 148, 226),
                  lambda m: m.points((255, 214, 240), ech=5.0, rayon=0.17, densite=0.4, g=5, flou=0.3))
S.couleur("Sugarplum", "La fée des bonbons : prune pailletée de sucre, or rose et ruban de satin.",
    "Laque prune à paillettes de sucre, or rose, satin rose", "Guirlande rose, violet et or",
    dict(**laques(f), Or=metal((246, 180, 164), (255, 228, 220), (150, 88, 92)), AcierGivre=metal((246, 226, 246), (255, 255, 255), (160, 124, 170)),
         Laiton=metal((255, 208, 190)), Amorce=metal((255, 236, 226)), Pointe=Mat((255, 80, 160)), Ame=Mat((70, 42, 74)),
         Ruban=laque((250, 128, 182), (255, 164, 206), (170, 58, 116), (255, 232, 220), (255, 244, 250), (255, 206, 230),
                     lambda m: m.rayures((255, 204, 226), 17, 0.42, (0.25, 0.6, 1), 1.0, flou=0.05).rayures((206, 84, 176), 17, 0.08, (0.25, 0.6, 1), 1.0, flou=0.05, phase=0.5)),
         Vert_Crosse=laque((232, 104, 160), (246, 136, 182), (146, 44, 96), (255, 226, 214), (255, 240, 248), (255, 190, 218)),
         Fil=Mat((140, 70, 130)), Houx=Mat((110, 196, 160)).grain(1).creux((48, 112, 100)).selon(givre, (255, 244, 250)), Baie=Mat((170, 60, 220)).grain(1), Calice=Mat((96, 56, 90)),
         Piquant=piquants((92, 28, 108), (226, 110, 196), (255, 240, 250))),
    pastille=(132, 46, 146), corps=(126, 42, 140), crosse=(232, 104, 160), detail=(246, 180, 164), accent=(255, 64, 160),
    unis=ampoules((255, 40, 150), (150, 50, 255), (255, 176, 40)), effets=fx((255, 156, 212), (255, 244, 252), (92, 36, 96), (255, 206, 130)))
K.couleur("Sugarplum", "Prune, sucre et or rose.", "Acier rose givré, or rose", "",
    dict(LamePolie=metal((255, 222, 236), (255, 250, 255)), LameGivre=Mat((206, 104, 190)).relire([(0, (134, 26, 156)), (0.35, (186, 52, 178)), (0.7, (244, 146, 214)), (1, (255, 236, 248))]).aretes((255, 240, 250), 0.5),
         OrCisele=metal((246, 180, 164), (255, 228, 220), (140, 80, 90)), Or=metal((246, 180, 164), (255, 228, 220), (140, 80, 90)), Sapin=Mat((92, 30, 104)).grain(0.8), Piquant=piquants((98, 30, 114), (222, 104, 190), (255, 230, 246)),
         Ruban=Mat((250, 128, 182)).grain(0.8).creux((170, 58, 116)).selon(dore, (255, 232, 220)), Houx=Mat((110, 196, 160)).grain(0.8).selon(dore, (255, 220, 208)), Baie=Mat((170, 60, 220)).grain(0.8)),
    pastille=(132, 46, 146), corps=(206, 104, 190), crosse=(98, 30, 114), detail=(246, 180, 164), accent=(255, 64, 160), unis={}, effets=fx((255, 156, 212), (255, 244, 252), (92, 36, 96), (255, 206, 130)))

# ---------------------------------------------------------------- 4. première neige
f = lambda: laque((238, 242, 250), (222, 232, 248), (112, 140, 200), (92, 142, 224), (255, 255, 255), (255, 255, 255),
                  lambda m: m.irise([(0, (238, 242, 250)), (0.35, (190, 222, 254)), (0.6, (252, 246, 250)), (0.8, (220, 212, 252)), (1, (238, 242, 250))], 0.7, ech=30, tours=1.2, g=5))
S.couleur("First Snow", "Le premier matin blanc : neige nacrée, givre d'argent, un ruban rouge et des baies.",
    "Laque blanche nacrée, argent, crosse bleu glace, ruban rouge", "Guirlande bleu glace et rouge",
    dict(**laques(f), Or=metal((204, 218, 240), (250, 253, 255), (112, 130, 168)), AcierGivre=metal((232, 240, 252), (255, 255, 255), (146, 164, 200)),
         Laiton=metal((222, 232, 248)), Amorce=metal((240, 244, 250)), Pointe=Mat((70, 170, 255)), Ame=Mat((78, 88, 112)),
         Ruban=laque((206, 26, 46), (228, 48, 62), (112, 14, 32), (232, 240, 252), (250, 252, 255), (250, 130, 140),
                     lambda m: m.points((255, 246, 246), ech=6.5, rayon=0.28, densite=0.85, g=9, flou=0.15)),
         Vert_Crosse=laque((132, 176, 226), (164, 202, 242), (70, 104, 160), (244, 248, 255), (252, 254, 255), (214, 232, 252)),
         Fil=Mat((150, 166, 196)), Houx=Mat((52, 130, 84)).grain(1).creux((26, 72, 52)).selon(givre, (244, 250, 255)), Baie=Mat((226, 24, 44)).grain(1), Calice=Mat((92, 76, 72)),
         Piquant=piquants((94, 134, 204), (196, 218, 248), (252, 254, 255))),
    pastille=(236, 241, 250), corps=(238, 242, 250), crosse=(132, 176, 226), detail=(206, 26, 46), accent=(48, 176, 255),
    unis=ampoules((30, 160, 255), (255, 40, 60), (0, 210, 240)), effets=fx((140, 206, 255), (246, 250, 255), (56, 76, 116), (255, 92, 106)))
K.couleur("First Snow", "Neige nacrée, givre, ruban rouge.", "Acier blanc givré, argent", "",
    dict(LamePolie=metal((226, 236, 250), (255, 255, 255)), LameGivre=Mat((222, 234, 250)).relire([(0, (112, 166, 236)), (0.35, (160, 202, 250)), (0.7, (222, 236, 255)), (1, (255, 255, 255))]).aretes((255, 255, 255), 0.5),
         OrCisele=metal((204, 218, 240), (250, 253, 255), (100, 118, 156)), Or=metal((204, 218, 240), (250, 253, 255), (100, 118, 156)), Sapin=Mat((92, 128, 186)).grain(0.8), Piquant=piquants((104, 142, 208), (196, 216, 246), (252, 254, 255)),
         Ruban=Mat((206, 26, 46)).grain(0.8).creux((112, 14, 32)).selon(dore, (240, 246, 255)), Houx=Mat((52, 130, 84)).grain(0.8).selon(dore, (232, 240, 252)), Baie=Mat((226, 24, 44)).grain(0.8)),
    pastille=(236, 241, 250), corps=(222, 234, 250), crosse=(104, 142, 208), detail=(206, 26, 46), accent=(48, 176, 255), unis={}, effets=fx((140, 206, 255), (246, 250, 255), (56, 76, 116), (255, 92, 106)))
S.livrer(); K.livrer()
