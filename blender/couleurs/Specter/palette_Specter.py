# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Specter")
# peinture mate de terrain au lieu du titane brossé : UNE carte métal partagée par les 4 couleurs
MAT = dict(metal={"Titane": 0.06}, nom_cartes="Specter_Mat")

A.couleur("Sandstorm", "Camouflage du désert, rayé par le vent de sable.",
    "Peinture mate sable rayée de brun, acier bronzé, carbone havane", "Orange brûlant",
    dict(Titane=Mat((218, 182, 128)).nuages((158, 116, 72), ech=11, seuil=0.55, flou=0.035, force=0.95, g=4, etire=(1, 0.45, 1.7), torsion=4).nuages((238, 214, 170), ech=11, seuil=0.60, flou=0.035, force=0.9, g=9, etire=(1, 0.45, 1.7), torsion=4)
            .grain(0.8).creux((112, 80, 52)).aretes((246, 228, 196), 0.45, casse=0.6),
         Carbone=Mat((126, 92, 60)).grain(1.6).creux((76, 54, 38)), AcierFroid=metal((116, 100, 88), (180, 160, 142), (68, 56, 50)), Douille=metal((222, 178, 104), (248, 216, 156))),
    pastille=(214, 178, 124), corps=(218, 182, 128), crosse=(126, 92, 60), detail=(116, 100, 88), accent=(255, 92, 16),
    unis={"*_Lueur": (255, 88, 14)}, effets=fx((255, 138, 58), (255, 236, 206), (82, 62, 46), (214, 178, 124)), **MAT)

A.couleur("Whiteout", "Camouflage de neige en éclats anguleux : on ne voit que ses viseurs bleus.",
    "Peinture mate blanche et grise à éclats, carbone ardoise", "Bleu électrique",
    dict(Titane=Mat((236, 240, 244)).cellules([(238, 242, 246), (238, 242, 246), (200, 210, 222), (150, 164, 184), (222, 230, 238)], ech=15, g=7, torsion=3).grain(0.8).creux((116, 128, 150)).aretes((255, 255, 255), 0.45),
         Carbone=Mat((92, 104, 124)).grain(1.5).creux((60, 68, 86)), AcierFroid=metal((140, 154, 176), (206, 218, 236), (80, 90, 110)), Douille=metal((212, 220, 232), (244, 248, 255))),
    pastille=(232, 237, 243), corps=(236, 240, 244), crosse=(92, 104, 124), detail=(140, 154, 176), accent=(28, 108, 255),
    unis={"*_Lueur": (24, 100, 255)}, effets=fx((90, 156, 255), (232, 242, 255), (52, 62, 84), (180, 192, 210)), **MAT)

CHAUD = [(0, (50, 34, 132)), (0.26, (132, 32, 160)), (0.50, (226, 46, 104)), (0.74, (255, 132, 32)), (1, (255, 226, 70))]
A.couleur("Thermal", "Vue par une caméra thermique : la crosse est froide, le canon est brûlant.",
    "Peinture mate dégradée violet, magenta, orange, jaune", "Jaune incandescent",
    dict(Titane=Mat((226, 46, 104)).degrade(CHAUD, bruite=0.12, ech=26, g=3).grain(0.8).creux(None, 0.45).aretes(None, 0.4),
         Carbone=Mat((90, 40, 150)).degrade([(0, (60, 40, 146)), (0.3, (120, 34, 150)), (0.55, (196, 40, 106)), (1, (240, 128, 36))], bruite=0.10, ech=26, g=3).grain(1.4).creux(None, 0.5),
         AcierFroid=Mat((255, 190, 90)).degrade([(0, (116, 88, 214)), (0.35, (214, 96, 190)), (0.6, (255, 128, 110)), (1, (255, 238, 150))], g=3).grain(1).creux(None, 0.4), Douille=metal((255, 224, 110), (255, 244, 180))),
    pastille=(232, 52, 100), corps=(226, 46, 104), crosse=(90, 40, 150), detail=(255, 140, 40), accent=(255, 214, 24),
    unis={"*_Lueur": (255, 208, 16)}, effets=fx((255, 206, 60), (255, 244, 190), (78, 36, 140), (236, 60, 104)), **MAT)

A.couleur("Ranger", "Camouflage de forêt peint à la main, laiton de fusil de chasse.",
    "Peinture mate olive, brun et sable, laiton vieilli", "Ambre",
    dict(Titane=Mat((112, 124, 70)).nuages((98, 68, 46), ech=16, seuil=0.555, flou=0.02, force=1.0, g=4).nuages((190, 172, 118), ech=14, seuil=0.64, flou=0.02, force=1.0, g=8).nuages((56, 72, 48), ech=15, seuil=0.61, flou=0.02, force=1.0, g=12)
            .grain(0.8).creux((48, 50, 36)).aretes((176, 180, 130), 0.4, casse=0.6),
         Carbone=Mat((78, 66, 50)).grain(1.5).creux((50, 42, 34)), AcierFroid=metal((180, 146, 82), (232, 202, 140), (102, 78, 44)), Douille=metal((222, 178, 96), (250, 218, 150))),
    pastille=(112, 124, 70), corps=(112, 124, 70), crosse=(78, 66, 50), detail=(180, 146, 82), accent=(255, 164, 16),
    unis={"*_Lueur": (255, 158, 12)}, effets=fx((255, 184, 60), (250, 240, 200), (52, 56, 38), (128, 140, 84)), **MAT)
A.livrer()
