# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Dawnlotus")


def petale(bout, milieu, coeur, creux):
    """le dégradé peint de chaque pétale (bout vif, base pâle) relu avec d'autres couleurs"""
    return Mat(milieu).relire([(0, bout), (0.45, milieu), (0.85, coeur), (1, coeur)]).creux(creux, 0.45)


A.couleur("Moonrise", "Le lotus de minuit : pétales blancs et laque lilas pâle sous la pleine lune.",
    "Laque lilas nacrée, argent, pétales blancs à pointe indigo", "Bleu clair de lune",
    dict(Laque=Mat((190, 156, 222)).nuages((218, 194, 244), ech=26, seuil=0.55, flou=0.2, force=0.7, g=3).points((255, 255, 255), ech=7, rayon=0.17, densite=0.4, g=5, flou=0.2).grain(1).creux((118, 86, 160)).aretes((240, 226, 252), 0.5),
         Petale=petale((98, 84, 206), (232, 230, 255), (255, 254, 250), (96, 88, 180)), OrRose=metal((206, 214, 232), (250, 252, 255), (112, 120, 156)),
         Receptacle=metal((170, 182, 214), (226, 234, 250), (92, 102, 146)), Alveole=Mat((48, 56, 118)), Culot=metal((220, 226, 240)), Graine=Mat((196, 206, 236)), Perle=Mat((236, 242, 255)),
         Jade=Mat((70, 88, 178)).grain(1).creux((40, 48, 112)), Ame=Mat((70, 66, 104))),
    pastille=(198, 168, 230), corps=(190, 156, 222), crosse=(190, 156, 222), detail=(236, 240, 255), accent=(92, 140, 255),
    unis={"Coeur_": (84, 132, 255), "Goutte": dict(couleur=(196, 216, 255), transparence=0.35)}, effets=fx((146, 172, 255), (238, 244, 255), (56, 70, 136), (208, 220, 250)))

A.couleur("Marigold", "Collier de fête : fleurs de souci jaune d'or sur laque cinabre.",
    "Laque rouge cinabre, or jaune, pétales safran", "Jaune safran",
    dict(Laque=Mat((184, 48, 28)).nuages((212, 74, 36), ech=26, seuil=0.55, flou=0.2, force=0.7, g=3).grain(1).creux((98, 24, 24)).aretes((250, 142, 90), 0.5),
         Petale=petale((244, 116, 8), (255, 188, 24), (255, 238, 140), (190, 84, 10)), OrRose=metal((248, 198, 92), (255, 236, 168), (154, 98, 40)),
         Receptacle=metal((206, 130, 64), (246, 184, 112), (120, 66, 36)), Alveole=Mat((104, 40, 26)), Culot=metal((250, 206, 110)), Graine=Mat((250, 206, 96)), Perle=Mat((255, 228, 130)),
         Jade=Mat((112, 164, 62)).grain(1).creux((56, 94, 40)), Ame=Mat((70, 40, 34))),
    pastille=(255, 184, 28), corps=(184, 48, 28), crosse=(184, 48, 28), detail=(255, 188, 24), accent=(255, 176, 16),
    unis={"Coeur_": (255, 168, 10), "Goutte": dict(couleur=(255, 224, 150), transparence=0.35)}, effets=fx((255, 178, 48), (255, 246, 214), (140, 52, 22), (255, 216, 96)))

A.couleur("Nile", "Le lotus bleu des pharaons : ivoire, or et pétales couleur de lapis.",
    "Laque ivoire, or, pétales lapis, turquoise", "Turquoise d'Égypte",
    dict(Laque=Mat((242, 228, 196)).nuages((226, 204, 160), ech=24, seuil=0.56, flou=0.2, force=0.6, g=3).grain(1).creux((168, 134, 88)).aretes((255, 250, 232), 0.45),
         Petale=petale((48, 52, 196), (92, 112, 242), (214, 224, 255), (34, 40, 132)), OrRose=metal((240, 188, 88), (255, 230, 158), (148, 98, 42)),
         Receptacle=metal((226, 166, 74), (255, 214, 132), (136, 88, 40)), Alveole=Mat((30, 76, 140)), Culot=metal((246, 200, 104)), Graine=Mat((40, 176, 180)), Perle=Mat((120, 224, 226)),
         Jade=Mat((36, 172, 172)).grain(1).creux((18, 94, 108)), Ame=Mat((78, 62, 48))),
    pastille=(242, 228, 196), corps=(242, 228, 196), crosse=(242, 228, 196), detail=(104, 124, 240), accent=(0, 200, 214),
    unis={"Coeur_": (0, 192, 208), "Goutte": dict(couleur=(150, 232, 240), transparence=0.35)}, effets=fx((116, 146, 255), (255, 246, 224), (126, 88, 38), (70, 214, 220)))

A.couleur("Hibiscus", "Fleur des îles : pétales corail sur laque verte comme un lagon.",
    "Laque bleu canard, or pâle, pétales écarlate et corail", "Corail",
    dict(Laque=Mat((18, 132, 138)).nuages((40, 166, 164), ech=26, seuil=0.55, flou=0.2, force=0.7, g=3).grain(1).creux((12, 72, 84)).aretes((126, 220, 212), 0.5),
         Petale=petale((214, 16, 52), (255, 88, 72), (255, 190, 140), (150, 14, 48)), OrRose=metal((255, 220, 150), (255, 244, 210), (164, 118, 66)),
         Receptacle=metal((255, 196, 72), (255, 232, 150), (168, 104, 34)), Alveole=Mat((140, 26, 56)), Culot=metal((255, 220, 140)), Graine=Mat((255, 226, 120)), Perle=Mat((255, 200, 160)),
         Jade=Mat((92, 190, 84)).grain(1).creux((36, 110, 60)), Ame=Mat((30, 60, 66))),
    pastille=(255, 82, 72), corps=(18, 132, 138), crosse=(18, 132, 138), detail=(255, 88, 72), accent=(255, 70, 64),
    unis={"Coeur_": (255, 190, 20), "Goutte": dict(couleur=(150, 236, 226), transparence=0.35)}, effets=fx((255, 116, 96), (255, 244, 220), (18, 92, 98), (255, 206, 84)))
A.livrer()
