# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Plasma")

A.couleur("Reactor", "Vieille centrale : émail vert d'hôpital écaillé, bobines de nickel, cœur d'uranium.",
    "Émail menthe usé, nickel, acier vert-de-gris", "Vert uranium",
    dict(Ceramique=Mat((152, 208, 182)).nuages((128, 186, 162), ech=20, seuil=0.55, flou=0.12, force=0.8, g=3).nuages((88, 92, 88), ech=8, seuil=0.745, flou=0.02, force=0.9, g=6).grain(0.8).creux((78, 118, 104)).aretes((108, 104, 98), 0.55, casse=0.8, g=2),
         Indigo=metal((94, 122, 116), (166, 198, 190), (50, 66, 64)), Cuivre=metal((216, 222, 220), (246, 252, 250), (112, 124, 122)), Douille=metal((214, 220, 206), (242, 248, 236)),
         Caoutchouc=Mat((62, 78, 72)).grain(1.6).creux((42, 52, 48)).aretes((112, 136, 126), 0.35)),
    pastille=(148, 206, 180), corps=(152, 208, 182), crosse=(62, 78, 72), detail=(216, 222, 220), accent=(76, 250, 24),
    unis={"*_Lueur": (70, 246, 18)}, effets=fx((84, 224, 40), (232, 255, 214), (44, 70, 58), (176, 214, 196)))

A.couleur("Bakelite", "Poste de radio des années 30 : bakélite marbrée, laiton et lampes qui chauffent.",
    "Bakélite brun-rouge marbrée, laiton brossé, cuir brun", "Orange lampe à tube",
    dict(Ceramique=Mat((142, 48, 26)).bandes([(0, (124, 38, 24)), (0.3, (164, 62, 30)), (0.45, (200, 98, 44)), (0.58, (152, 54, 28)), (0.8, (86, 28, 22)), (1, (124, 38, 24))], periode=26, torsion=16, ech=30, g=3, direction=(0.3, 0.6, 1)).grain(0.8).creux((58, 20, 18)).aretes((232, 140, 80), 0.45),
         Indigo=metal((198, 154, 82), (244, 208, 142), (112, 76, 42)), Cuivre=metal((108, 74, 58), (176, 132, 108), (62, 42, 36)), Douille=metal((232, 190, 110), (252, 224, 164)),
         Caoutchouc=Mat((78, 48, 38)).grain(1.6).creux((50, 32, 28)).aretes((132, 86, 66), 0.35)),
    pastille=(150, 54, 28), corps=(142, 48, 26), crosse=(78, 48, 38), detail=(198, 154, 82), accent=(255, 120, 18),
    unis={"*_Lueur": (255, 112, 14)}, effets=fx((255, 152, 56), (255, 234, 196), (84, 34, 24), (214, 168, 94)))

A.couleur("Bubblegum", "Un labo de bonbons : rose chewing-gum, vermicelles et métal menthe à l'eau.",
    "Céramique rose à vermicelles, métal turquoise, chrome blanc", "Turquoise acidulé",
    dict(Ceramique=Mat((255, 142, 186)).nuages((255, 172, 206), ech=18, seuil=0.5, flou=0.2, force=0.7, g=3).points((255, 252, 250), ech=6.5, rayon=0.27, densite=0.30, g=4, flou=0.12).points((96, 224, 222), ech=6.5, rayon=0.27, densite=0.30, g=8, flou=0.12).points((255, 224, 84), ech=6.5, rayon=0.27, densite=0.30, g=15, flou=0.12)
            .grain(0.8).creux((196, 76, 132)).aretes((255, 214, 230), 0.5),
         Indigo=metal((92, 212, 214), (190, 250, 246), (36, 118, 134)), Cuivre=metal((255, 236, 242), (255, 255, 255), (206, 140, 170)), Douille=metal((255, 212, 226), (255, 240, 246)),
         Caoutchouc=Mat((186, 62, 122)).grain(1.6).creux((126, 38, 84)).aretes((236, 124, 176), 0.35)),
    pastille=(255, 142, 186), corps=(255, 142, 186), crosse=(186, 62, 122), detail=(92, 212, 214), accent=(0, 208, 232),
    unis={"*_Lueur": (0, 200, 228)}, effets=fx((64, 224, 240), (255, 230, 242), (128, 40, 92), (255, 150, 192)))

A.couleur("Voltage", "Isolateur haute tension : cobalt émaillé frappé par la foudre, bobines jaune vif.",
    "Porcelaine émaillée bleu cobalt à éclairs, aluminium, bobines jaunes", "Jaune éclair",
    dict(Ceramique=Mat((30, 66, 184)).nuages((52, 96, 222), ech=20, seuil=0.52, flou=0.2, force=0.8, g=3).craquele((255, 232, 96), ech=36, larg=0.050, force=1.0, g=14, torsion=9, rare=0.36, flou=0.3).grain(0.8).creux((16, 32, 104)).aretes((130, 166, 250), 0.5),
         Indigo=metal((166, 176, 194), (226, 234, 248), (86, 94, 116)), Cuivre=metal((255, 210, 44), (255, 240, 150), (170, 112, 20)), Douille=metal((236, 226, 180), (252, 246, 216)),
         Caoutchouc=Mat((44, 52, 88)).grain(1.6).creux((32, 36, 62)).aretes((92, 106, 156), 0.35)),
    pastille=(30, 66, 184), corps=(30, 66, 184), crosse=(44, 52, 88), detail=(255, 210, 44), accent=(255, 222, 10),
    unis={"*_Lueur": (255, 216, 6)}, effets=fx((236, 188, 0), (255, 250, 206), (28, 44, 116), (92, 140, 255)))
A.livrer()
