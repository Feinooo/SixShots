# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Obsidian")


def ROCHE(z):
    """la roche nue : sous l'arme et au pied du canon, là où le soufre n'a pas poussé (bord irrégulier)"""
    return 1 - doux((z.p[:, 2] - 47) / 22 + (fbm(z.p / 13, 3, 9) - 0.5) * 0.9, -0.05, 0.05)


A.couleur("Sulfur", "Croûte de soufre jaune d'un volcan où, la nuit, la lave brûle en bleu.",
    "Cristaux de soufre sur roche grise, acier bleui, caoutchouc bleu nuit", "Flamme bleue du soufre",
    dict(Basalte=Mat((232, 208, 56)).cellules([(232, 208, 56), (242, 222, 80), (220, 190, 44), (248, 232, 112)], ech=10, g=4).craquele((255, 250, 200), ech=10, larg=0.04, force=0.7, g=4)
            .selon(ROCHE, (92, 90, 88)).grain(1.2).creux((112, 84, 40)).aretes((255, 250, 196), 0.5, casse=0.5),
         Forge=metal((108, 106, 104), (176, 174, 166), (62, 60, 60)).nuages((206, 184, 70), ech=9, seuil=0.66, flou=0.06, force=0.7, g=3),
         Bronze=metal((96, 118, 178), (168, 190, 240), (54, 62, 104)), Laiton=metal((196, 204, 222), (232, 238, 250)),
         Grip=Mat((46, 62, 122)).grain(1.6).creux((32, 40, 80)).aretes((104, 128, 204), 0.35)),
    pastille=(230, 208, 62), corps=(230, 208, 62), crosse=(46, 62, 122), detail=(96, 118, 178), accent=(40, 100, 255),
    unis={"*_Lueur": (36, 92, 255)}, effets=fx((76, 132, 255), (250, 240, 160), (72, 64, 40), (174, 150, 34)))

A.couleur("Geode", "Une roche ordinaire dehors, un cœur de cristaux d'améthyste dedans.",
    "Facettes d'améthyste, agate rubanée claire, crosse de pierre brute, argent", "Magenta cristal",
    dict(Basalte=Mat((150, 98, 206)).cellules([(150, 96, 206), (120, 68, 184), (184, 136, 230), (134, 80, 196), (210, 176, 242)], ech=12, g=6)
            .craquele((232, 214, 250), ech=12, larg=0.075, force=0.95, g=6).nuages((92, 50, 150), ech=24, seuil=0.60, flou=0.12, force=0.6, g=3).grain(0.8).creux((62, 32, 104)).aretes((240, 224, 255), 0.5),
         Forge=Mat((206, 194, 182)).bandes([(0, (222, 212, 202)), (0.25, (176, 160, 156)), (0.45, (236, 230, 224)), (0.7, (188, 168, 188)), (1, (222, 212, 202))], periode=11, torsion=6, ech=16, g=4, direction=(0.3, 0.2, 1)).grain(0.8).creux((110, 94, 104)),
         Bronze=metal((210, 208, 224), (248, 248, 255), (124, 116, 146)), Laiton=metal((226, 206, 238), (250, 240, 255)),
         Grip=Mat((150, 138, 134)).nuages((118, 106, 106), ech=9, seuil=0.54, flou=0.14, force=0.7, g=4).grain(1.6).creux((88, 78, 82)).aretes((204, 194, 190), 0.35)),
    pastille=(150, 96, 206), corps=(150, 98, 206), crosse=(150, 138, 134), detail=(210, 208, 224), accent=(226, 56, 255),
    unis={"*_Lueur": (222, 48, 255)}, effets=fx((228, 104, 255), (246, 224, 255), (64, 38, 104), (164, 152, 142)))

A.couleur("Malachite", "Pierre verte aux cent anneaux, polie et sertie d'or.",
    "Malachite rubanée polie, or jaune, cuir vert bouteille", "Vert citron",
    dict(Basalte=Mat((24, 132, 92)).bandes([(0, (10, 92, 66)), (0.18, (34, 150, 104)), (0.32, (108, 210, 158)), (0.42, (20, 116, 82)), (0.62, (62, 182, 130)), (0.78, (12, 84, 62)), (1, (10, 92, 66))], periode=22, torsion=17, ech=38, g=4, direction=(0.4, 0.5, 1))
            .grain(0.8).creux((8, 52, 42)).aretes((150, 232, 190), 0.4),
         Forge=metal((44, 112, 88), (112, 190, 158), (22, 62, 52)), Bronze=metal((236, 188, 92), (255, 228, 156), (140, 94, 44)), Laiton=metal((244, 210, 128), (255, 236, 180)),
         Grip=Mat((40, 74, 60)).grain(1.6).creux((26, 48, 40)).aretes((84, 132, 108), 0.35)),
    pastille=(24, 146, 100), corps=(24, 132, 92), crosse=(40, 74, 60), detail=(236, 188, 92), accent=(176, 255, 36),
    unis={"*_Lueur": (164, 250, 28)}, effets=fx((132, 222, 36), (236, 255, 190), (14, 66, 50), (198, 148, 62)))

A.couleur("Ashfall", "Cendre blanche retombée sur la forge ; dessous, le feu rouge couve encore.",
    "Pierre de cendre blanche fissurée de rouge, fer noirci, crosse terre cuite", "Braise rouge vif",
    dict(Basalte=Mat((216, 212, 206)).nuages((170, 164, 162), ech=15, seuil=0.54, flou=0.14, force=0.9, g=4)
            .craquele((212, 48, 30), ech=17, larg=0.045, force=1.0, g=8, rare=0.46, torsion=3).grain(1.4).creux((96, 88, 90)).aretes((246, 244, 240), 0.5, casse=0.5),
         Forge=metal((150, 146, 148), (212, 208, 208), (86, 80, 84)), Bronze=metal((96, 92, 98), (162, 156, 162), (60, 52, 56)), Laiton=metal((196, 92, 70), (240, 150, 120)),
         Grip=Mat((130, 52, 44)).grain(1.6).creux((78, 32, 32)).aretes((196, 100, 84), 0.35)),
    pastille=(214, 210, 204), corps=(216, 212, 206), crosse=(130, 52, 44), detail=(96, 92, 98), accent=(255, 34, 24),
    unis={"*_Lueur": (255, 28, 20)}, effets=fx((255, 72, 48), (255, 226, 214), (66, 58, 60), (168, 162, 158)))
A.livrer()
