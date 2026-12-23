# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Kraken")
# corps peint / minéral au lieu de métal patiné : UNE carte métal partagée par Coral, Shipwreck et Pearl
MINERAL = dict(metal={"Verdigris": 0.10}, nom_cartes="Kraken_Mineral")

A.couleur("Abyss", "Peau de calmar géant des grands fonds, semée de points qui luisent, colliers de nickel froid.",
    "Laque bleu-violet nacrée, nickel satiné, cuir de calmar violet", "Bleu-violet des abysses",
    dict(Verdigris=Mat((56, 66, 160)).degrade([(0, (44, 50, 128)), (0.45, (60, 68, 172)), (1, (112, 80, 204))], bruite=0.10, ech=40)
            .nuages((30, 34, 92), ech=16, seuil=0.60, flou=0.16, force=0.75, g=3)
            .points((150, 170, 255), ech=9, rayon=0.26, densite=0.6, g=4, force=1.0).grain(0.5).creux((28, 26, 66)).aretes((128, 132, 226), 0.55),
         Bronze=metal((184, 192, 206), (232, 238, 248), (92, 96, 122)), BronzeSombre=metal((108, 112, 142), (164, 170, 200)),
         Teck=Mat((54, 58, 98)).grain(1.4).creux((34, 34, 62)), Tentacule=Mat((116, 82, 176)).grain(1).points((206, 180, 255), ech=5, rayon=0.28, densite=0.6, force=0.8).creux((52, 40, 96))),
    pastille=(58, 62, 158), corps=(52, 62, 150), crosse=(54, 58, 98), detail=(184, 192, 206), accent=(96, 84, 255),
    unis={"*_Lueur": (92, 88, 255), "Corps_Hublot_Vitre": dict(couleur=(150, 156, 255), transparence=0.62)},
    effets=fx((160, 164, 255), (222, 224, 255), (34, 32, 92), (184, 192, 206)))

A.couleur("Coral", "Un récif de corail vivant a poussé sur le scaphandre ; ferrures couleur coquillage.",
    "Corail rose orangé poreux, laiton pâle coquille, bois flotté clair, liane bleu lagon", "Bleu lagon",
    dict(Verdigris=Mat((236, 104, 88)).nuages((255, 150, 116), ech=13, seuil=0.52, flou=0.14, force=0.9, g=5)
            .nuages((206, 66, 78), ech=9, seuil=0.64, flou=0.10, force=0.8, g=8)
            .points((255, 226, 198), ech=6.5, rayon=0.30, densite=0.5, g=2, force=0.9).grain(0.5).creux((150, 46, 62)).aretes((255, 196, 168), 0.5),
         Bronze=metal((255, 214, 150), (255, 240, 206), (188, 128, 88)), BronzeSombre=metal((196, 150, 124), (232, 196, 168)),
         Teck=Mat((222, 190, 154)).grain(1.6).creux((150, 108, 82)), Tentacule=Mat((36, 130, 176)).grain(1).points((150, 226, 236), ech=5, rayon=0.28, densite=0.6, force=0.8).creux((22, 76, 116))),
    pastille=(240, 114, 96), corps=(236, 104, 88), crosse=(222, 190, 154), detail=(255, 214, 150), accent=(16, 150, 255),
    unis={"*_Lueur": (16, 150, 255), "Corps_Hublot_Vitre": dict(couleur=(140, 210, 255), transparence=0.62)},
    effets=fx((40, 168, 255), (255, 214, 190), (128, 40, 58), (240, 118, 100)), **MINERAL)

A.couleur("Shipwreck", "Remonté d'une épave : rouille, bernacles, cordage, et la lanterne qui brûle encore.",
    "Acier rouillé, fer noirci, bois délavé, corde de chanvre", "Lanterne ambre",
    dict(Verdigris=Mat((158, 84, 44)).nuages((104, 54, 36), ech=15, seuil=0.50, flou=0.14, force=0.9, g=11)
            .nuages((214, 124, 52), ech=8, seuil=0.60, flou=0.10, force=0.85, g=12).nuages((74, 132, 122), ech=18, seuil=0.68, flou=0.06, force=0.75, g=13)
            .points((222, 214, 192), ech=6, rayon=0.30, densite=0.24, g=14, force=0.95).grain(0.8).creux((66, 38, 30)).aretes((198, 150, 116), 0.5, casse=0.7),
         Bronze=metal((122, 120, 122), (190, 186, 182), (72, 60, 56)).nuages((146, 84, 50), ech=9, seuil=0.62, flou=0.08, force=0.8, g=15), BronzeSombre=metal((92, 82, 78), (140, 126, 116)),
         Teck=Mat((140, 128, 110)).grain(2.0).nuages((96, 92, 82), ech=10, seuil=0.55, force=0.7).creux((74, 64, 54)), Tentacule=Mat((198, 166, 112)).grain(1.6).rayures((150, 116, 72), 3.2, 0.45, (0.3, 0.5, 1), 0.8, flou=0.2).creux((96, 72, 46))),
    pastille=(160, 86, 46), corps=(158, 84, 44), crosse=(140, 128, 110), detail=(104, 102, 104), accent=(255, 166, 36),
    unis={"*_Lueur": (255, 160, 32), "Corps_Hublot_Vitre": dict(couleur=(255, 214, 140), transparence=0.62)},
    effets=fx((255, 170, 48), (255, 232, 184), (74, 40, 28), (170, 96, 54)), **MINERAL)

NACRE = [(0, (250, 236, 240)), (0.2, (246, 206, 224)), (0.4, (214, 206, 246)), (0.6, (200, 234, 238)), (0.8, (240, 244, 222)), (1, (250, 236, 240))]
A.couleur("Pearl", "Taillé dans la nacre d'un coquillage géant, cerclé de cuivre rose.",
    "Nacre irisée, cuivre rose satiné, cuir rose fumé", "Rose perle",
    dict(Verdigris=Mat((244, 230, 238)).irise(NACRE, 1.0, ech=24, tours=1.3, g=21).veines((226, 184, 214), ech=20, larg=0.05, force=0.5, g=22).grain(0.4).creux((176, 140, 178)).aretes((255, 252, 250), 0.6),
         Bronze=metal((246, 180, 160), (255, 222, 208), (164, 96, 94)), BronzeSombre=metal((168, 112, 112), (210, 156, 150)),
         Teck=Mat((166, 112, 134)).grain(1.6).creux((98, 60, 84)), Tentacule=Mat((240, 214, 226)).grain(1).creux((160, 110, 140))),
    pastille=(238, 212, 230), corps=(244, 230, 238), crosse=(166, 112, 134), detail=(246, 180, 160), accent=(255, 92, 176),
    unis={"*_Lueur": (255, 84, 172), "Corps_Hublot_Vitre": dict(couleur=(255, 206, 232), transparence=0.62)},
    effets=fx((255, 104, 182), (255, 234, 246), (124, 66, 104), (226, 150, 128)), **MINERAL)
A.livrer()
