# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("WaterGun")


def unis(lueur, crete, verre, ressort=(200, 208, 220)):
    return {"Flux_": lueur, "Lueur_": lueur, "Crete_Splash": crete, "Reservoir_Verre": dict(couleur=list(verre), transparence=0.72), "Ressort": ressort}


def eau(sombre, moyen, clair):
    """couleurs de sommet de l'eau : la clarté d'origine (0 = fond, 1 = surface) relue sur cette rampe"""
    return dict(pieces="Eau_", rampe=[[0.0, list(sombre)], [0.35, list(moyen)], [1.0, list(clair)]])


A.couleur("Lemonade", "Citronnade glacée d'été : jaune citron, blanc crème et feuilles vertes.",
    "Plastique jaune citron et crème, touches vert feuille", "Jaune citron",
    dict(Ocean=Mat((255, 206, 28)).grain(1).creux((206, 130, 10), 0.35), Blanc=Mat((255, 250, 230)).grain(1).creux((226, 200, 140), 0.3), Marine=Mat((242, 146, 30)).grain(1).creux((168, 88, 18), 0.35),
         Corail=Mat((98, 180, 56)).grain(1).creux((52, 112, 36), 0.35), Cuve=Mat((232, 220, 180)).grain(1), Gris=metal((206, 200, 180)), Chrome=metal((236, 232, 214)), Sombre=Mat((92, 74, 40))),
    pastille=(255, 208, 30), corps=(255, 206, 28), crosse=(242, 146, 30), detail=(98, 180, 56), accent=(255, 226, 20),
    unis=unis((255, 220, 10), (255, 214, 36), (255, 250, 206)), sommets=eau((236, 170, 0), (255, 214, 30), (255, 250, 180)),
    effets=fx((255, 222, 60), (255, 252, 214), (158, 98, 0), (120, 200, 70)))

A.couleur("Watermelon", "Une tranche de pastèque : écorce rayée, chair rose et pépins.",
    "Plastique vert rayé, rose pastèque à pépins, liseré blanc", "Rose pastèque",
    dict(Ocean=Mat((70, 172, 78)).rayures((24, 106, 54), 17, 0.42, (0, 1, 0.12), 1.0, flou=0.10, torsion=0.9, ech=13, g=3).grain(1).creux((18, 74, 40), 0.35),
         Blanc=Mat((252, 88, 106)).points((58, 34, 36), ech=11, rayon=0.20, densite=0.55, g=4, flou=0.12, varie=0.15).grain(1).creux((190, 40, 70), 0.35), Marine=Mat((30, 98, 54)).grain(1).creux((20, 62, 38), 0.35),
         Corail=Mat((236, 250, 210)).grain(1).creux((150, 190, 130), 0.35), Cuve=Mat((226, 240, 206)).grain(1), Gris=metal((206, 214, 200)), Chrome=metal((232, 240, 226)), Sombre=Mat((52, 60, 46))),
    pastille=(70, 172, 78), corps=(70, 172, 78), crosse=(30, 98, 54), detail=(252, 88, 106), accent=(255, 48, 92),
    unis=unis((255, 44, 88), (252, 88, 106), (255, 224, 226)), sommets=eau((206, 20, 60), (255, 70, 104), (255, 190, 196)),
    effets=fx((255, 104, 128), (255, 232, 232), (190, 30, 66), (84, 190, 92)))

A.couleur("Slime", "Du slime vert fluo dégouline sur un pistolet violet : un vrai jouet de savant fou.",
    "Plastique violet, coulures de slime vert, caoutchouc nuit", "Vert slime",
    dict(Ocean=Mat((116, 58, 190)).grain(1).creux((60, 26, 116), 0.35),
         Blanc=Mat((82, 60, 122)).selon(lambda z: doux((z.p[:, 2] - 66) / 15 + (fbm(z.p * np.array((1.6, 1.6, 0.16), np.float32) / 7, 3, 4) - 0.5) * 3.2, -0.06, 0.06), (124, 232, 34)).selon(lambda z: doux((z.p[:, 2] - 76) / 15 + (fbm(z.p * np.array((1.6, 1.6, 0.16), np.float32) / 7, 3, 4) - 0.5) * 2.2, 0.0, 0.5), (176, 250, 90)).grain(1).creux((46, 30, 78), 0.35),
         Marine=Mat((66, 52, 96)).grain(1).creux((46, 36, 66), 0.35), Corail=Mat((130, 236, 36)).grain(1).creux((64, 150, 20), 0.35), Cuve=Mat((104, 84, 146)).grain(1), Gris=metal((150, 140, 176)), Chrome=metal((206, 198, 226)), Sombre=Mat((54, 44, 72))),
    pastille=(116, 58, 190), corps=(116, 58, 190), crosse=(66, 52, 96), detail=(130, 236, 36), accent=(98, 246, 10),
    unis=unis((92, 240, 6), (118, 236, 26), (222, 255, 196)), sommets=eau((44, 160, 0), (110, 236, 20), (214, 255, 140)),
    effets=fx((136, 250, 60), (232, 255, 200), (56, 140, 20), (146, 88, 220)))

A.couleur("Lava", "Rempli de lave : roche craquelée, coulée incandescente et réservoir en fusion.",
    "Roche volcanique craquelée, dégradé orange en fusion", "Orange lave",
    dict(Ocean=Mat((92, 78, 80)).craquele((255, 116, 20), ech=24, larg=0.050, force=1.0, g=6, torsion=5, flou=0.4).grain(1).creux((52, 44, 48), 0.35),
         Blanc=Mat((236, 78, 20)).degrade([(0, (196, 34, 18)), (0.5, (242, 92, 20)), (1, (255, 186, 44))], axe="z", a=48, b=84, bruite=0.10, ech=26, g=4).craquele((255, 226, 110), ech=26, larg=0.030, force=0.7, g=8, torsion=6, rare=0.44).grain(1).creux((150, 26, 16), 0.35),
         Marine=Mat((68, 58, 62)).grain(1).creux((48, 40, 44), 0.35), Corail=Mat((255, 180, 36)).grain(1).creux((206, 96, 16), 0.35), Cuve=Mat((112, 96, 96)).grain(1), Gris=metal((140, 130, 130)), Chrome=metal((196, 186, 184)), Sombre=Mat((54, 48, 50))),
    pastille=(240, 88, 20), corps=(92, 78, 80), crosse=(68, 58, 62), detail=(236, 78, 20), accent=(255, 88, 4),
    unis=unis((255, 82, 0), (255, 104, 12), (255, 226, 190)), sommets=eau((186, 26, 0), (255, 96, 6), (255, 214, 90)),
    effets=fx((255, 124, 34), (255, 236, 186), (176, 36, 6), (255, 190, 60)))
A.livrer()
