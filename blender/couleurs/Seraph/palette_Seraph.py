# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Seraph")

A.couleur("Cameo", "Un camée ancien : biscuit bleu poudre et reliefs blancs.",
    "Biscuit de porcelaine bleu poudre, argent blanc, camée ivoire", "Bleu ciel",
    dict(Porcelaine=Mat((124, 158, 210)).nuages((144, 176, 222), ech=26, seuil=0.5, flou=0.2, force=0.6, g=3).grain(0.8).creux((66, 90, 146), 0.6).aretes((226, 236, 250), 0.55),
         Or=metal((236, 240, 248), (255, 255, 255), (140, 156, 190), usure=0.4), Saphir=Mat((250, 244, 232)).nuages((232, 220, 202), ech=9, seuil=0.55, force=0.6, g=2).grain(0.8).creux((176, 160, 146)),
         AcierChaud=metal((196, 208, 226), (236, 242, 252)), GripIvoire=Mat((92, 124, 182)).grain(1.6).creux((58, 80, 128))),
    pastille=(124, 158, 210), corps=(124, 158, 210), crosse=(124, 158, 210), detail=(236, 240, 248), accent=(84, 168, 255),
    unis={"*_Lueur": (76, 160, 255), "Corps_Plume_Lueur": (76, 160, 255)}, effets=fx((150, 204, 255), (236, 244, 255), (70, 96, 156), (240, 238, 230)))

VERRES = [(204, 36, 54), (246, 170, 36), (24, 152, 116), (34, 98, 206), (128, 58, 178), (246, 226, 176), (226, 96, 36), (20, 160, 190)]
A.couleur("Mosaic", "Un vitrail de cathédrale : verres de couleur sertis de plomb.",
    "Verre teinté multicolore, plomb patiné", "Lumière orange de vitrail",
    dict(Porcelaine=Mat((204, 36, 54)).cellules(VERRES, ech=12, g=5).nuages((255, 246, 224), ech=10, seuil=0.66, flou=0.14, force=0.35, g=9).craquele((66, 68, 80), ech=12, larg=0.085, force=1.0, g=5, flou=0.3).grain(0.8).creux((44, 40, 56), 0.5),
         Or=metal((124, 128, 146), (200, 204, 220), (72, 72, 88)), Saphir=Mat((255, 186, 52)).nuages((255, 226, 130), ech=7, seuil=0.5, g=2).grain(1).creux((170, 86, 30)),
         AcierChaud=metal((150, 152, 168), (210, 212, 226)), GripIvoire=Mat((78, 78, 94)).grain(1.6).creux((54, 52, 66))),
    pastille=(240, 150, 40), corps=(204, 36, 54), crosse=(34, 98, 206), detail=(124, 128, 146), accent=(255, 132, 24),
    unis={"*_Lueur": (255, 126, 20), "Corps_Plume_Lueur": (255, 126, 20)}, effets=fx((255, 170, 60), (255, 238, 200), (70, 62, 110), (60, 170, 200)))

A.couleur("Eden", "Céladon craquelé couleur de jardin, or ancien et pommes rouges.",
    "Porcelaine céladon craquelée, or ancien, émail rouge pomme", "Vert jeune feuille",
    dict(Porcelaine=Mat((150, 198, 154)).nuages((180, 218, 172), ech=22, seuil=0.52, flou=0.18, force=0.8, g=3).craquele((98, 150, 110), ech=8, larg=0.035, force=0.75, g=6, torsion=3).grain(0.8).creux((74, 118, 88), 0.6).aretes((226, 242, 218), 0.5),
         Or=metal((206, 152, 70), (248, 208, 132), (118, 78, 40)), Saphir=Mat((204, 40, 46)).nuages((236, 92, 60), ech=8, seuil=0.58, force=0.8, g=2).grain(0.8).creux((110, 20, 30)),
         AcierChaud=metal((214, 190, 146), (244, 226, 190)), GripIvoire=Mat((108, 150, 112)).grain(1.6).creux((68, 100, 76))),
    pastille=(150, 198, 154), corps=(150, 198, 154), crosse=(150, 198, 154), detail=(206, 152, 70), accent=(124, 232, 52),
    unis={"*_Lueur": (118, 226, 44), "Corps_Plume_Lueur": (118, 226, 44)}, effets=fx((176, 240, 110), (238, 252, 214), (66, 104, 76), (212, 164, 84)))

A.couleur("Fallen", "L'ange déchu : porcelaine fumée qui se fend sur des braises, plumes d'argent terni.",
    "Porcelaine noire fumée, argent terni, émail rubis", "Rouge rubis",
    dict(Porcelaine=Mat((78, 66, 82)).nuages((56, 46, 64), ech=20, seuil=0.5, flou=0.18, force=0.9, g=3).craquele((226, 44, 52), ech=20, larg=0.034, force=1.0, g=9, rare=0.47, torsion=4).grain(0.8).creux((44, 34, 48), 0.6).aretes((156, 138, 164), 0.55),
         Or=metal((178, 176, 194), (232, 230, 244), (92, 84, 106)), Saphir=Mat((190, 22, 46)).nuages((240, 64, 70), ech=8, seuil=0.6, force=0.8, g=2).grain(0.8).creux((92, 12, 32)),
         AcierChaud=metal((132, 122, 140), (190, 182, 200)), GripIvoire=Mat((66, 54, 68)).grain(1.6).creux((46, 36, 48))),
    pastille=(84, 70, 88), corps=(78, 66, 82), crosse=(78, 66, 82), detail=(178, 176, 194), accent=(255, 30, 54),
    unis={"*_Lueur": (255, 26, 50), "Corps_Plume_Lueur": (255, 26, 50)}, effets=fx((255, 132, 130), (255, 214, 214), (72, 42, 60), (178, 176, 194)))
A.livrer()
