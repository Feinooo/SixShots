# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Reckoning")


def VEINES(z):
    """les veines d'or déjà peintes dans le marbre d'origine"""
    return doux(z.orig[:, 2] - 0.004, 0.012, 0.05)


def or_(c, vif, creux, lame=None, lame_vif=None):
    """toutes les pièces d'or changent de métal ; la lame peut avoir le sien"""
    m = lambda: metal(c, vif, creux)
    l = (lambda: metal(lame, lame_vif, creux)) if lame else m
    return dict(Or=m(), OrCorde=m(), OrPaupiere=m(), OrLame=l(), OrFil=l())


A.couleur("Grace", "Le jugement clément : marbre blanc de cathédrale, argent et bleu du ciel.",
    "Marbre de Carrare veiné, argent, cuir bleu ciel", "Bleu céleste",
    dict(MarbreNoir=Mat((240, 242, 248)).nuages((214, 222, 236), ech=20, seuil=0.55, flou=0.2, force=0.7, g=3).selon(VEINES, (118, 146, 204)).grain(0.4).creux((142, 152, 184)).aretes((255, 255, 255), 0.4),
         MarbreBlanc=Mat((226, 234, 248)).grain(1).creux((140, 156, 196)), Cire=Mat((36, 104, 222)).grain(1.2).creux((18, 52, 130)).aretes((140, 184, 255), 0.4),
         Cuir=Mat((112, 164, 226)).grain(1.6).creux((62, 96, 156)).aretes((178, 212, 250), 0.35), Ame=Mat((70, 78, 100)), Puits=Mat((66, 76, 104)),
         **or_((204, 212, 228), (250, 252, 255), (106, 114, 142), (226, 232, 244), (255, 255, 255))),
    pastille=(238, 241, 248), corps=(240, 242, 248), crosse=(112, 164, 226), detail=(204, 212, 228), accent=(40, 128, 255),
    unis={"Iris_": (30, 120, 255), "Lueur_": (30, 120, 255)}, effets=fx((126, 186, 255), (238, 246, 255), (62, 80, 122), (212, 220, 236)))

A.couleur("Liberty", "Une grande statue de cuivre verdie par la mer, torche allumée.",
    "Cuivre vert-de-gris, cuivre poli, pierre blonde, cuir bleu nuit", "Flamme de torche",
    dict(MarbreNoir=Mat((104, 184, 156)).nuages((146, 214, 188), ech=17, seuil=0.56, flou=0.16, force=0.8, g=3).nuages((66, 136, 122), ech=13, seuil=0.60, flou=0.12, force=0.75, g=7).selon(VEINES, (206, 116, 72)).grain(0.5).creux((42, 92, 88)).aretes((214, 132, 88), 0.55, casse=0.5),
         MarbreBlanc=Mat((240, 224, 188)).grain(1).creux((162, 134, 96)), Cire=Mat((246, 146, 34)).grain(1.2).creux((160, 78, 20)).aretes((255, 206, 130), 0.4),
         Cuir=Mat((36, 74, 92)).grain(1.6).creux((26, 48, 62)).aretes((86, 134, 152), 0.35), Ame=Mat((58, 62, 58)), Puits=Mat((52, 60, 56)),
         **or_((212, 120, 76), (255, 184, 140), (116, 60, 44))),
    pastille=(106, 186, 158), corps=(104, 184, 156), crosse=(36, 74, 92), detail=(212, 120, 76), accent=(255, 150, 24),
    unis={"Iris_": (255, 136, 14), "Lueur_": (255, 136, 14)}, effets=fx((255, 186, 84), (255, 244, 216), (44, 92, 82), (150, 214, 190)))

A.couleur("Wrath", "La colère du juge : marbre rouge sang, fer forgé et lame encore brûlante.",
    "Marbre rouge veiné de crème, fer sombre, lame rougie", "Rouge braise",
    dict(MarbreNoir=Mat((170, 34, 34)).nuages((122, 20, 30), ech=17, seuil=0.55, flou=0.16, force=0.85, g=3).veines((250, 216, 190), ech=24, larg=0.016, force=0.8, g=6, torsion=8, rare=0.42).selon(VEINES, (255, 170, 110)).grain(0.5).creux((72, 14, 24)).aretes((240, 120, 100), 0.4),
         MarbreBlanc=Mat((84, 72, 78)).grain(1.2).creux((50, 42, 48)).aretes((140, 124, 130), 0.4), Cire=Mat((255, 138, 30)).grain(1.2).creux((176, 64, 14)).aretes((255, 206, 120), 0.4),
         Cuir=Mat((84, 60, 62)).grain(1.6).creux((54, 38, 42)).aretes((142, 106, 106), 0.35), Ame=Mat((48, 40, 44)), Puits=Mat((52, 34, 34)),
         **{**or_((104, 98, 106), (190, 178, 184), (60, 54, 60)),
            "OrLame": metal((112, 104, 112), (196, 186, 190), (62, 56, 62)).degrade([(0, (255, 176, 60)), (0.25, (244, 92, 26)), (0.6, (150, 58, 48)), (1, (112, 100, 108))], a=-246, b=-90, bruite=0.10, ech=16, g=3),
            "OrFil": metal((170, 150, 150), (240, 220, 214)).degrade([(0, (255, 214, 110)), (0.3, (255, 124, 34)), (0.7, (196, 92, 66)), (1, (176, 156, 156))], a=-246, b=-90)}),
    pastille=(172, 34, 34), corps=(170, 34, 34), crosse=(84, 60, 62), detail=(104, 98, 106), accent=(255, 72, 8),
    unis={"Iris_": (255, 62, 4), "Lueur_": (255, 62, 4)}, effets=fx((255, 142, 64), (255, 232, 206), (98, 34, 30), (214, 176, 166)))

A.couleur("Imperial", "La pierre réservée aux empereurs : porphyre pourpre moucheté, or et ivoire.",
    "Porphyre pourpre moucheté, or jaune, ivoire, cuir crème", "Violet impérial",
    dict(MarbreNoir=Mat((112, 44, 112)).nuages((86, 32, 96), ech=17, seuil=0.55, flou=0.2, force=0.7, g=3).points((236, 190, 220), ech=5.0, rayon=0.24, densite=0.5, g=6, flou=0.3).selon(VEINES, (255, 214, 120)).grain(0.5).creux((56, 22, 62)).aretes((206, 136, 200), 0.4),
         MarbreBlanc=Mat((248, 236, 210)).grain(1).creux((172, 142, 104)), Cire=Mat((134, 48, 196)).grain(1.2).creux((74, 24, 116)).aretes((212, 156, 250), 0.4),
         Cuir=Mat((240, 224, 192)).grain(1.6).creux((168, 134, 98)).aretes((255, 246, 226), 0.35), Ame=Mat((62, 46, 62)), Puits=Mat((66, 42, 66)),
         **or_((246, 192, 82), (255, 234, 156), (154, 98, 38))),
    pastille=(118, 46, 118), corps=(112, 44, 112), crosse=(240, 224, 192), detail=(246, 192, 82), accent=(160, 56, 255),
    unis={"Iris_": (152, 44, 255), "Lueur_": (152, 44, 255)}, effets=fx((206, 150, 255), (250, 240, 255), (78, 38, 88), (255, 214, 120)))
A.livrer()
