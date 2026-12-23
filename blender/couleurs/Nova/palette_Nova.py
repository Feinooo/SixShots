# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Nova")
ARC = [(0, (255, 170, 206)), (0.17, (255, 212, 150)), (0.34, (250, 250, 170)), (0.50, (150, 240, 196)), (0.67, (130, 206, 255)), (0.84, (196, 160, 255)), (1, (255, 170, 206))]


def anneau(z):
    """distance à l'anneau orbital : la matière s'y échauffe"""
    return np.exp(-(((z.p[:, 1] + 172) / 34) ** 2)) * (0.65 + 0.7 * fbm(z.p * np.array((1, 0.35, 1.2), np.float32) / 9, 3, 4))


A.couleur("Rocket", "Fusée d'un vieux film : chrome miroir, nez orange en flammes, cuir rouge.",
    "Chrome satiné à flammes peintes, orange brûlé, cuir rouge brique", "Bleu réacteur",
    dict(VioletAero=metal((206, 214, 228), (250, 252, 255), (110, 116, 138)).flammes((226, 52, 24), -236, 10, ech=17, g=6, decal=0.16, zmin=36).flammes((255, 132, 24), -236, -10, ech=17, g=6, decal=0.09, zmin=36).flammes((255, 224, 80), -236, -50, ech=17, g=6, decal=0.02, zmin=36),
         Platine=metal((255, 132, 52), (255, 206, 150), (160, 60, 24)), IndigoSombre=metal((112, 118, 138), (184, 190, 210)), LaitonSolaire=metal((248, 206, 120), (255, 236, 180)),
         VeloursIndigo=Mat((156, 44, 30)).grain(1.6).creux((92, 26, 24)).aretes((214, 96, 70), 0.35)),
    pastille=(244, 108, 34), corps=(206, 214, 228), crosse=(156, 44, 30), detail=(255, 132, 52), accent=(24, 144, 255),
    unis={"*_Lueur": (18, 136, 255)}, effets=fx((92, 182, 255), (232, 244, 255), (184, 66, 34), (255, 140, 60)))

A.couleur("Retro", "Soucoupe volante des années 50 : tôle turquoise, crème et skaï corail.",
    "Aluminium anodisé turquoise, nickel crème, chrome, skaï corail", "Corail néon",
    dict(VioletAero=Mat((88, 206, 196)).nuages((112, 220, 208), ech=30, seuil=0.5, flou=0.25, force=0.6, g=3).grain(0.8).creux((34, 120, 122)).aretes((214, 250, 242), 0.55),
         Platine=metal((232, 238, 244), (255, 255, 255), (126, 138, 150)), IndigoSombre=Mat((250, 236, 206)).grain(1).creux((176, 146, 108)).aretes((255, 252, 240), 0.4), LaitonSolaire=metal((248, 206, 130), (255, 236, 186)),
         VeloursIndigo=Mat((238, 96, 82)).grain(1.6).creux((160, 50, 50)).aretes((255, 156, 136), 0.35)),
    pastille=(88, 206, 196), corps=(88, 206, 196), crosse=(238, 96, 82), detail=(250, 236, 206), accent=(255, 84, 60),
    unis={"*_Lueur": (255, 76, 52)}, effets=fx((255, 126, 104), (255, 238, 224), (30, 104, 108), (120, 220, 210)))

A.couleur("Prism", "Un arc-en-ciel enfermé dans du métal : la couleur change à chaque angle.",
    "Métal holographique irisé, platine, velours lilas", "Bleu laser",
    dict(VioletAero=Mat((210, 214, 250)).irise(ARC, 1.0, ech=34, tours=1.5, g=5).grain(0.8).creux((130, 116, 190), 0.45).aretes((255, 255, 255), 0.55),
         Platine=metal((240, 242, 252), (255, 255, 255), (146, 146, 186)), IndigoSombre=Mat((180, 160, 240)).irise(ARC, 0.6, ech=22, tours=1.5, g=9).grain(1).creux((92, 80, 150)), LaitonSolaire=metal((255, 220, 236), (255, 244, 250)),
         VeloursIndigo=Mat((158, 142, 218)).grain(1.6).creux((98, 86, 150)).aretes((206, 194, 246), 0.35)),
    pastille=(190, 216, 255), corps=(210, 214, 250), crosse=(158, 142, 218), detail=(240, 242, 252), accent=(0, 176, 255),
    unis={"*_Lueur": (0, 168, 255)}, effets=fx((72, 200, 255), (246, 240, 255), (92, 80, 160), (255, 176, 214)))

A.couleur("Black Hole", "Autour de l'anneau, la lumière tombe dans un trou noir et chauffe à blanc.",
    "Métal graphite piqué d'étoiles, or incandescent, velours sombre", "Orange disque d'accrétion",
    dict(VioletAero=metal((94, 92, 112), (156, 152, 180), (56, 52, 68)).points((240, 236, 255), ech=8, rayon=0.17, densite=0.5, g=3, flou=0.2).selon(lambda z: doux(anneau(z), 0.10, 0.45), (206, 70, 14)).selon(lambda z: doux(anneau(z), 0.35, 0.75), (255, 160, 36)).selon(lambda z: doux(anneau(z), 0.75, 1.05), (255, 238, 180)),
         Platine=metal((255, 184, 84), (255, 232, 170), (156, 84, 30)), IndigoSombre=metal((104, 98, 122), (164, 156, 186)), LaitonSolaire=metal((255, 212, 130), (255, 238, 190)),
         VeloursIndigo=Mat((62, 56, 74)).grain(1.6).creux((44, 40, 54)).aretes((112, 102, 130), 0.35)),
    pastille=(78, 74, 94), corps=(94, 92, 112), crosse=(62, 56, 74), detail=(255, 184, 84), accent=(255, 116, 8),
    unis={"*_Lueur": (255, 110, 6)}, effets=fx((255, 150, 48), (255, 240, 206), (172, 78, 26), (255, 196, 104)))
A.livrer()
