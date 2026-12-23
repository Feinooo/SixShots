# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Requiem")
AME = "Ame_", "Barillet_Ame"

A.couleur("Boneyard", "Taillé dans un vieil ossuaire : os jauni, bronze moussu et feux follets.",
    "Os poli et fissuré, bronze verdi, cuir vert cimetière", "Vert feu follet",
    dict(FerSombre=Mat((228, 212, 178)).nuages((186, 158, 114), ech=16, seuil=0.55, flou=0.15, force=0.8, g=3).craquele((120, 92, 64), ech=17, larg=0.022, force=0.85, g=6, torsion=5, rare=0.47).grain(1.0).creux((116, 88, 62), 0.55).aretes((255, 248, 226), 0.45),
         FerRunes=Mat((70, 88, 66)).grain(1.2).creux((44, 56, 44)), AmeCanon=Mat((70, 58, 50)), Argent=metal((124, 128, 88), (186, 194, 146), (66, 72, 50)),
         Pointe=Mat((48, 214, 96)), Douille=metal((176, 142, 96), (220, 190, 144)), Amorce=metal((214, 186, 130)), Cuir=Mat((62, 84, 64)).grain(1.4).creux((42, 56, 44)).aretes((116, 144, 112), 0.35)),
    pastille=(226, 210, 176), corps=(228, 212, 178), crosse=(62, 84, 64), detail=(124, 128, 88), accent=(48, 240, 104),
    unis={k: (40, 232, 96) for k in AME}, effets=fx((34, 192, 88), (226, 255, 232), (54, 58, 44), (214, 196, 160)))

A.couleur("Vampire", "Le cercueil du comte : bois-de-rose laqué, argent brillant et doublure de velours.",
    "Laque bordeaux, argent poli, velours lie-de-vin", "Rouge rubis",
    dict(FerSombre=Mat((132, 20, 44)).nuages((92, 12, 38), ech=20, seuil=0.52, flou=0.2, force=0.8, g=3).grain(1.1).creux((58, 12, 30), 0.5).aretes((236, 96, 112), 0.5),
         FerRunes=Mat((74, 16, 34)).grain(1.2).creux((46, 14, 28)), AmeCanon=Mat((52, 34, 42)), Argent=metal((208, 212, 226), (250, 252, 255), (108, 104, 124)),
         Pointe=Mat((226, 14, 40)), Douille=metal((206, 204, 214), (244, 244, 250)), Amorce=metal((236, 200, 130)), Cuir=Mat((88, 24, 46)).grain(1.4).creux((56, 18, 34)).aretes((158, 60, 88), 0.35)),
    pastille=(134, 20, 46), corps=(132, 20, 44), crosse=(88, 24, 46), detail=(208, 212, 226), accent=(255, 16, 44),
    unis={k: (246, 10, 38) for k in AME}, effets=fx((255, 60, 80), (255, 222, 226), (70, 14, 32), (208, 212, 226)))

A.couleur("Banshee", "L'ange de pierre d'un cimetière sous la lune, usé par la pluie.",
    "Marbre bleu pâle veiné, étain sombre, cuir ardoise", "Bleu glacé",
    dict(FerSombre=Mat((156, 186, 222)).nuages((180, 204, 234), ech=26, seuil=0.52, flou=0.25, force=0.7, g=3).veines((98, 122, 168), ech=26, larg=0.016, force=0.85, g=11, torsion=9, rare=0.38, flou=0.8).veines((236, 244, 255), ech=20, larg=0.012, force=0.8, g=4, torsion=7, rare=0.42).grain(1.1).creux((74, 94, 136), 0.5).aretes((236, 246, 255), 0.5),
         FerRunes=Mat((74, 96, 140)).grain(1.2).creux((46, 58, 90)), AmeCanon=Mat((48, 56, 78)), Argent=metal((104, 116, 144), (176, 190, 220), (60, 68, 92)),
         Pointe=Mat((24, 130, 255)), Douille=metal((166, 180, 206), (220, 232, 250)), Amorce=metal((206, 214, 226)), Cuir=Mat((62, 76, 108)).grain(1.4).creux((42, 52, 76)).aretes((116, 134, 174), 0.35)),
    pastille=(156, 186, 222), corps=(156, 186, 222), crosse=(62, 76, 108), detail=(104, 116, 144), accent=(28, 140, 255),
    unis={k: (20, 130, 255) for k in AME}, effets=fx((40, 138, 246), (228, 244, 255), (44, 58, 96), (190, 208, 232)))

A.couleur("Candlelit", "Châsse d'or vieilli noircie par la fumée de mille cierges.",
    "Or ancien patiné, fer enfumé, cuir brun noir", "Flamme de cierge",
    dict(FerSombre=metal((206, 152, 66), (255, 220, 140), (78, 50, 32), ombre=0.9).selon(lambda z: (1 - doux(z.ao, 0.45, 0.85)) * doux(fbm(z.p / 9, 3, 3), 0.25, 0.6), (112, 74, 44), 0.7),
         FerRunes=Mat((94, 62, 42)).grain(1.2).creux((56, 38, 32)), AmeCanon=Mat((62, 48, 42)), Argent=metal((104, 92, 88), (184, 166, 150), (62, 52, 50)),
         Pointe=Mat((255, 132, 16)), Douille=metal((232, 180, 92), (255, 224, 150)), Amorce=metal((206, 120, 80)), Cuir=Mat((82, 58, 46)).grain(1.4).creux((52, 38, 34)).aretes((138, 104, 80), 0.35)),
    pastille=(206, 152, 66), corps=(206, 152, 66), crosse=(82, 58, 46), detail=(104, 92, 88), accent=(255, 128, 12),
    unis={k: (255, 120, 8) for k in AME}, effets=fx((236, 118, 14), (255, 240, 204), (72, 48, 34), (214, 164, 82)))
A.livrer()
