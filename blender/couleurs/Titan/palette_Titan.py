# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Titan")
# fonte peinte (laque de carrosserie) au lieu de l'acier nu : UNE carte métal partagée par Rescue, Mecha et Locomotive
PEINT = dict(metal={"Fonte": 0.08}, nom_cartes="Titan_Peint")

A.couleur("Rescue", "Camion de pompiers : laque rouge, panneaux blancs et gyrophare bleu.",
    "Laque rouge de carrosserie, blanc, chrome", "Bleu gyrophare",
    dict(Fonte=Mat((206, 28, 30)).grain(1.0).creux((104, 14, 22)).aretes((255, 132, 116), 0.45, casse=0.4),
         Jaune=Mat((246, 246, 244)).rayures((206, 28, 30), 18, 0.44, (0, 1, 1), 1.0, flou=0.03).grain(1).creux((150, 150, 160)).aretes((255, 255, 255), 0.4),
         FonteSombre=metal((104, 108, 120), (172, 178, 192)), Chrome=metal((224, 230, 238), (252, 254, 255), (120, 126, 140)), Laiton=metal((244, 200, 96), (255, 230, 160)),
         Caoutchouc=Mat((58, 58, 66)).grain(1.6).creux((44, 44, 50)).aretes((108, 108, 120), 0.35)),
    pastille=(206, 28, 30), corps=(206, 28, 30), crosse=(58, 58, 66), detail=(246, 246, 244), accent=(24, 100, 255),
    unis={"*_Lueur": (20, 92, 255)}, effets=fx((88, 148, 255), (232, 240, 255), (96, 26, 30), (236, 62, 58)), **PEINT)

A.couleur("Mecha", "Pièce détachée d'un robot géant : blindage blanc, cobalt et une pointe de rouge.",
    "Blindage laqué blanc, panneaux cobalt, crosse et touches rouges", "Vert visière",
    dict(Fonte=Mat((238, 241, 247)).grain(1.0).creux((120, 130, 156)).aretes((255, 255, 255), 0.4),
         Jaune=Mat((28, 82, 210)).grain(1).creux((16, 42, 122)).aretes((130, 172, 255), 0.45),
         FonteSombre=metal((98, 106, 126), (168, 178, 202)), Chrome=metal((255, 206, 84), (255, 236, 160), (160, 110, 36)), Laiton=metal((226, 56, 52), (255, 140, 120)),
         Caoutchouc=Mat((172, 40, 44)).grain(1.6).creux((104, 26, 34)).aretes((236, 110, 104), 0.35)),
    pastille=(238, 241, 247), corps=(238, 241, 247), crosse=(172, 40, 44), detail=(28, 82, 210), accent=(40, 250, 112),
    unis={"*_Lueur": (32, 244, 104)}, effets=fx((92, 255, 150), (226, 255, 238), (44, 62, 108), (64, 118, 236)), **PEINT)

A.couleur("Locomotive", "Une vieille loco à vapeur : vert bouteille, filets crème, laiton astiqué.",
    "Laque vert bouteille, laiton poli, fer noir, cuir brun", "Orange chaudière",
    dict(Fonte=Mat((28, 94, 66)).nuages((36, 112, 78), ech=24, seuil=0.5, flou=0.2, force=0.6, g=3).grain(1.0).creux((16, 50, 40)).aretes((120, 190, 150), 0.4, casse=0.4),
         Jaune=Mat((244, 218, 158)).grain(1).creux((164, 122, 72)).aretes((255, 242, 210), 0.4),
         FonteSombre=metal((100, 94, 94), (166, 158, 154)), Chrome=metal((240, 184, 86), (255, 226, 152), (150, 96, 40)), Laiton=metal((214, 128, 84), (250, 184, 140)),
         Caoutchouc=Mat((112, 64, 42)).grain(1.6).creux((68, 40, 30)).aretes((170, 108, 76), 0.35)),
    pastille=(28, 94, 66), corps=(28, 94, 66), crosse=(112, 64, 42), detail=(240, 184, 86), accent=(255, 112, 16),
    unis={"*_Lueur": (255, 106, 12)}, effets=fx((255, 146, 54), (255, 236, 202), (34, 62, 50), (240, 184, 86)), **PEINT)

A.couleur("Big Rig", "Gros camion customisé : violet pailleté, nez en dégradé de coucher de soleil, chromes à perte de vue.",
    "Peinture candy en dégradé orange, rose et violet, chrome, blanc nacré", "Cyan néon",
    dict(Fonte=Mat((130, 50, 190)).degrade([(0, (255, 170, 60)), (0.28, (255, 104, 110)), (0.55, (222, 60, 176)), (0.85, (130, 50, 190)), (1, (130, 50, 190))], a=-232, b=-20).points((214, 160, 255), ech=2.6, rayon=0.26, densite=0.3, g=7, force=0.6).grain(1.0).creux((66, 24, 104)).aretes((226, 176, 255), 0.5),
         Jaune=Mat((240, 238, 248)).grain(1).creux((150, 140, 178)).aretes((255, 255, 255), 0.4),
         FonteSombre=metal((112, 92, 142), (182, 164, 214)), Chrome=metal((230, 234, 244), (255, 255, 255), (124, 126, 150)), Laiton=metal((255, 150, 190), (255, 206, 226)),
         Caoutchouc=Mat((66, 52, 84)).grain(1.6).creux((46, 38, 60)).aretes((118, 98, 146), 0.35)),
    pastille=(130, 50, 190), corps=(130, 50, 190), crosse=(66, 52, 84), detail=(230, 234, 244), accent=(0, 212, 255),
    unis={"*_Lueur": (0, 204, 255)}, effets=fx((64, 224, 255), (228, 250, 255), (70, 36, 106), (236, 120, 200)))
A.livrer()
