# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Astral")

GEANTE = [(0, (244, 226, 194)), (0.16, (222, 170, 112)), (0.30, (250, 236, 208)), (0.44, (176, 92, 54)), (0.56, (232, 188, 134)), (0.70, (206, 138, 84)), (0.84, (246, 228, 198)), (1, (244, 226, 194))]
A.couleur("Jupiter", "Les bandes de la planète géante enroulées autour du canon, bronze sombre et cuir bleu gris comme ses pôles.",
    "Émail strié crème, ocre et sienne, bronze brun, cuir bleu ardoise", "Orange orage",
    dict(Email=Mat((232, 200, 150)).bandes(GEANTE, periode=25, torsion=5, ech=26, g=2, direction=(0.12, 0.22, 1)).grain(0.8).creux((116, 58, 38)).aretes((255, 244, 222), 0.4),
         Bleui=Mat((206, 140, 88)).bandes(GEANTE, periode=20, torsion=5, ech=20, g=5, direction=(0.3, 0.35, 1)).grain(0.8).creux((104, 52, 36)),
         Laiton=metal((158, 100, 66), (222, 166, 118), (84, 48, 36)), Acier=metal((226, 200, 160), (250, 232, 200)),
         Cuir=Mat((66, 98, 118)).nuages((98, 138, 154), ech=20, seuil=0.55, flou=0.2, force=0.5, g=3).grain(1.6).creux((38, 56, 74)).aretes((132, 170, 184), 0.4)),
    pastille=(222, 152, 90), corps=(232, 200, 150), crosse=(66, 98, 118), detail=(158, 100, 66), accent=(255, 120, 28),
    unis={"*_Lueur": (255, 116, 26)}, effets=fx((255, 146, 56), (255, 230, 190), (108, 50, 32), (214, 156, 102)))

A.couleur("Lunar", "Sol de Lune blanc cendré criblé de cratères, monture graphite, crosse lavande.",
    "Régolithe clair à cratères, graphite satiné, tissu lavande", "Lavande lunaire",
    dict(Email=Mat((212, 212, 216)).nuages((150, 150, 162), ech=30, seuil=0.54, flou=0.08, force=0.85, g=3)
            .points((246, 246, 250), ech=13, rayon=0.44, densite=0.6, g=6, flou=0.10, varie=0.5).points((112, 112, 126), ech=13, rayon=0.33, densite=0.6, g=6, flou=0.16, varie=0.5)
            .points((240, 240, 246), ech=6, rayon=0.40, densite=0.35, g=9, flou=0.14).points((118, 118, 132), ech=6, rayon=0.28, densite=0.35, g=9, flou=0.2)
            .grain(0.6).creux((84, 84, 100)).aretes((250, 250, 252), 0.5),
         Bleui=Mat((226, 226, 232)).nuages((156, 156, 170), ech=22, seuil=0.55, flou=0.08, g=4).points((250, 250, 252), ech=9, rayon=0.42, densite=0.55, g=7, flou=0.12).points((116, 116, 130), ech=9, rayon=0.31, densite=0.55, g=7, flou=0.18).grain(0.6).creux(),
         Laiton=metal((92, 94, 108), (176, 178, 194), (56, 56, 68)), Acier=metal((214, 220, 232), (244, 248, 255)),
         Cuir=Mat((120, 108, 180)).grain(1.6).creux((74, 66, 118)).aretes((176, 166, 226), 0.35)),
    pastille=(198, 198, 206), corps=(212, 212, 216), crosse=(120, 108, 180), detail=(92, 94, 108), accent=(134, 112, 255),
    unis={"*_Lueur": (128, 104, 255)}, effets=fx((158, 140, 255), (232, 230, 250), (62, 62, 82), (206, 206, 214)))

A.couleur("Aurora", "Rideaux d'aurore boréale verts et violets sur un ciel de sapin, laiton changé en argent.",
    "Émail translucide vert nuit à voiles lumineux, argent satiné, cuir bleu-vert", "Vert aurore",
    dict(Email=Mat((14, 74, 84)).nuages((104, 78, 206), ech=17, seuil=0.56, flou=0.16, force=0.95, g=3, etire=(1, 1.5, 0.45), torsion=5)
            .nuages((36, 206, 132), ech=15, seuil=0.53, flou=0.13, force=0.95, g=8, etire=(1, 1.7, 0.42), torsion=5)
            .nuages((176, 255, 206), ech=15, seuil=0.68, flou=0.08, force=0.8, g=8, etire=(1, 1.7, 0.42), torsion=5)
            .points((236, 255, 246), ech=5, rayon=0.16, densite=0.4, g=2).grain(0.6).creux((8, 40, 52)).aretes((150, 244, 208), 0.45),
         Bleui=Mat((20, 104, 104)).nuages((44, 214, 146), ech=12, seuil=0.55, flou=0.15, g=5, etire=(1, 1.6, 0.5)).grain(0.7).creux((14, 50, 60)),
         Laiton=metal((196, 212, 216), (240, 250, 252), (92, 116, 128)), Acier=metal((150, 200, 196), (214, 246, 240)),
         Cuir=Mat((26, 84, 90)).grain(1.5).creux((16, 46, 54)).aretes((72, 160, 150), 0.35)),
    pastille=(24, 172, 120), corps=(20, 128, 108), crosse=(26, 84, 90), detail=(196, 212, 216), accent=(48, 255, 132),
    unis={"*_Lueur": (44, 250, 128)}, effets=fx((80, 255, 156), (214, 255, 232), (26, 66, 96), (150, 128, 240)))

A.couleur("Zodiac", "Carte du ciel d'un vieux grimoire : constellations de cuivre sur émail lie-de-vin.",
    "Émail bordeaux étoilé, cuivre poli, cuir prune", "Rose étoile",
    dict(Email=Mat((122, 30, 72)).nuages((78, 18, 58), ech=22, seuil=0.52, flou=0.2, force=0.85, g=3)
            .craquele((240, 160, 112), ech=21, larg=0.045, force=1.0, g=11, rare=0.40).points((255, 214, 170), ech=7, rayon=0.30, densite=0.5, g=5, flou=0.2)
            .grain(0.8).creux((54, 14, 42)).aretes((206, 96, 132), 0.45),
         Bleui=Mat((146, 48, 86)).points((255, 206, 160), ech=5, rayon=0.24, densite=0.4, g=8, flou=0.2).grain(1).creux((66, 20, 50)),
         Laiton=metal((230, 138, 94), (255, 198, 160), (136, 66, 52)), Acier=metal((238, 200, 176), (255, 234, 218)),
         Cuir=Mat((84, 34, 62)).grain(1.6).creux((48, 20, 38)).aretes((140, 74, 104), 0.35)),
    pastille=(126, 30, 74), corps=(122, 30, 72), crosse=(84, 34, 62), detail=(230, 138, 94), accent=(255, 60, 120),
    unis={"*_Lueur": (255, 56, 116)}, effets=fx((255, 92, 144), (255, 220, 216), (86, 20, 58), (236, 152, 108)))
A.livrer()
