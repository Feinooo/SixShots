# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Kitsune")

A.couleur("Willow", "Vaisselle bleue et blanche peinte au pinceau, comme les vieilles assiettes au saule.",
    "Porcelaine blanche peinte au bleu de cobalt, argent, cuir blanc, soie bleue", "Feu follet bleu",
    dict(Porcelaine=Mat((240, 243, 248)).veines((40, 78, 184), ech=22, larg=0.036, force=1.0, g=5, torsion=8, rare=0.36, flou=0.7).points((44, 82, 188), ech=10, rayon=0.34, densite=0.28, g=8, flou=0.3).nuages((190, 208, 238), ech=20, seuil=0.60, flou=0.14, force=0.7, g=3).grain(0.8).creux((130, 150, 196)).aretes((255, 255, 255), 0.4),
         Vermillon=Mat((34, 70, 176)).nuages((74, 114, 216), ech=9, seuil=0.55, flou=0.2, force=0.8, g=2).grain(0.8).creux((20, 36, 104)).aretes((136, 168, 240), 0.45),
         Or=metal((206, 216, 232), (246, 250, 255), (110, 122, 154)), BronzeSombre=metal((120, 134, 170), (180, 194, 226)),
         Prune=Mat((226, 230, 240)).grain(1.4).creux((140, 156, 200)), Soie=Mat((40, 78, 184)).grain(1.6).creux((24, 44, 116)), Papier=Mat((244, 244, 240)).grain(1).creux((160, 170, 196))),
    pastille=(44, 80, 184), corps=(240, 243, 248), crosse=(226, 230, 240), detail=(34, 70, 176), accent=(56, 112, 255),
    unis={"*_Lueur": (48, 104, 255)}, effets=fx((102, 152, 255), (232, 240, 255), (32, 48, 116), (206, 216, 232)))

A.couleur("Lantern", "Nuit de fête : laque noire saupoudrée d'or, soie dorée et lanternes rouges allumées.",
    "Laque urushi noire à poudre d'or, or poli, soie dorée", "Orange lanterne",
    dict(Porcelaine=Mat((58, 44, 48)).nuages((80, 56, 54), ech=22, seuil=0.55, flou=0.2, force=0.7, g=3).points((250, 198, 96), ech=4.2, rayon=0.34, densite=0.42, g=5, flou=0.25).points((255, 222, 140), ech=8, rayon=0.24, densite=0.4, g=9, flou=0.2).grain(0.8).creux((40, 30, 36)).aretes((206, 150, 80), 0.6),
         Vermillon=Mat((178, 28, 32)).nuages((214, 58, 40), ech=9, seuil=0.55, flou=0.2, force=0.7, g=2).grain(0.8).creux((92, 16, 26)).aretes((246, 130, 90), 0.45),
         Or=metal((242, 194, 96), (255, 232, 166), (150, 98, 44)), BronzeSombre=metal((140, 104, 74), (200, 160, 116)),
         Prune=Mat((66, 40, 40)).grain(1.4).creux((44, 28, 30)), Soie=Mat((232, 176, 84)).grain(1.6).creux((142, 90, 40)), Papier=Mat((255, 218, 144)).grain(1).creux((206, 130, 60))),
    pastille=(62, 46, 48), corps=(58, 44, 48), crosse=(66, 40, 40), detail=(242, 194, 96), accent=(255, 116, 18),
    unis={"*_Lueur": (255, 110, 14)}, effets=fx((255, 142, 52), (255, 236, 196), (78, 34, 34), (242, 194, 96)))

A.couleur("Matcha", "Bol à thé japonais : vert matcha craquelé, crème et poignée de bambou.",
    "Céladon vert craquelé, crème, bambou, bronze doux", "Vert tendre",
    dict(Porcelaine=Mat((164, 194, 110)).degrade([(0, (122, 156, 74)), (0.5, (162, 194, 108)), (1, (196, 216, 146))], axe="z", a=15, b=90, bruite=0.12, ech=16, g=2).craquele((100, 130, 66), ech=9, larg=0.035, force=0.8, g=6, torsion=3).grain(0.8).creux((90, 112, 60), 0.6).aretes((226, 236, 190), 0.5),
         Vermillon=Mat((244, 236, 210)).nuages((222, 206, 168), ech=8, seuil=0.56, force=0.7, g=2).grain(0.8).creux((168, 150, 112)).aretes((255, 252, 240), 0.4),
         Or=metal((188, 144, 84), (232, 200, 146), (110, 78, 46)), BronzeSombre=metal((132, 110, 80), (188, 164, 124)),
         Prune=Mat((206, 172, 104)).grain(1.6).creux((132, 100, 56)), Soie=Mat((104, 134, 70)).grain(1.6).creux((62, 82, 44)), Papier=Mat((250, 244, 222)).grain(1).creux((180, 166, 124))),
    pastille=(160, 192, 104), corps=(164, 194, 110), crosse=(206, 172, 104), detail=(188, 144, 84), accent=(132, 232, 44),
    unis={"*_Lueur": (124, 226, 36)}, effets=fx((172, 240, 96), (244, 252, 214), (74, 96, 50), (222, 204, 156)))

A.couleur("Maple", "Le vrai pelage du renard : dos roux, ventre crème, pattes brunes, un soir d'automne.",
    "Porcelaine rousse et crème, laque brune, soie crème", "Jaune feuille d'or",
    dict(Porcelaine=Mat((230, 112, 38)).selon(lambda z: 1 - doux(z.p[:, 2] + (fbm(z.p / 11, 3, 5) - 0.5) * 16, 52, 57), (252, 236, 208)).nuages((246, 146, 62), ech=14, seuil=0.58, flou=0.14, force=0.5, g=3).grain(0.8).creux((156, 66, 30)).aretes((255, 206, 150), 0.5),
         Vermillon=Mat((104, 52, 38)).nuages((138, 72, 48), ech=9, seuil=0.55, flou=0.2, force=0.7, g=2).grain(0.8).creux((60, 30, 26)).aretes((190, 116, 80), 0.45),
         Or=metal((240, 188, 92), (255, 228, 160), (152, 98, 44)), BronzeSombre=metal((130, 88, 66), (190, 142, 112)),
         Prune=Mat((122, 58, 34)).grain(1.5).creux((74, 36, 26)), Soie=Mat((248, 226, 194)).grain(1.6).creux((176, 128, 86)), Papier=Mat((255, 246, 224)).grain(1).creux((200, 160, 110))),
    pastille=(230, 112, 38), corps=(230, 112, 38), crosse=(122, 58, 34), detail=(252, 236, 208), accent=(255, 196, 20),
    unis={"*_Lueur": (255, 190, 14)}, effets=fx((255, 204, 64), (255, 244, 208), (108, 48, 30), (236, 126, 52)))
A.livrer()
