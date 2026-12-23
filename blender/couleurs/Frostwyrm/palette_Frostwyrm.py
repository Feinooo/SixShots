# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Frostwyrm")
# glace teintée, os et pelage au lieu de l'acier : UNE carte métal partagée par Orca, Sunrise et Mammoth
OS = dict(metal={"FerFjord": 0.08, "AcierGivre": 0.08}, nom_cartes="Frostwyrm_Mineral")

def ventre(z):
    """robe d'orque : dos noir, ventre blanc, bord net et ondulé, tache derrière l'oeil"""
    y, h = z.p[:, 1], z.p[:, 2]
    bord = 50 + 7 * np.sin(y / 21.0 + 0.6) + (fbm(z.p / 22, 2, 4) - 0.5) * 8 - np.clip(y - 20, 0, 60) * 0.5
    tache = 1 - doux(np.hypot((y + 82 + (h - 70) * 0.8) / 24, (h - 70) / 6.5), 0.94, 1.06)
    return np.maximum(1 - doux(h, bord - 0.7, bord + 0.7), tache) * (1 - doux(z.n[:, 1], 0.45, 0.6))          # tout ce qui regarde le tireur est noir


A.couleur("Orca", "Le roi des mers glacées : dos noir brillant, ventre blanc et cette tache derrière l'oeil.",
    "Laque noire et blanche, ivoire de neige, acier, cuir ardoise", "Vert boréal",
    dict(FerFjord=Mat((58, 62, 74)).nuages((74, 80, 96), ech=26, seuil=0.55, flou=0.2, force=0.6, g=3).selon(ventre, (242, 246, 252)).grain(0.8).creux((38, 40, 52), 0.4).aretes((150, 160, 182), 0.45),
         AcierGivre=Mat((240, 244, 250)).nuages((216, 226, 240), ech=16, seuil=0.55, flou=0.2, force=0.7, g=2).grain(0.8).creux((140, 152, 180)).aretes((255, 255, 255), 0.4), ArgentRune=metal((150, 158, 176), (214, 222, 238)),
         IvoireGivre=Mat((232, 238, 246)).grain(1).creux((134, 146, 174)).aretes((255, 255, 255), 0.4), CuirArctique=Mat((66, 72, 86)).grain(1.6).creux((46, 50, 60)).aretes((118, 128, 148), 0.35)),
    pastille=(66, 70, 84), corps=(58, 62, 74), crosse=(66, 72, 86), detail=(240, 244, 250), accent=(0, 232, 150),
    unis={"*_Lueur": (0, 222, 140)}, effets=fx((40, 236, 164), (232, 252, 244), (40, 48, 60), (222, 232, 244)), **OS)

A.couleur("Sunrise", "Le glacier au lever du soleil : pêche, rose et lilas dans la même glace.",
    "Glace teintée en dégradé pêche à lilas, neige rosée, cuir prune", "Rose de l'aube",
    dict(FerFjord=Mat((246, 150, 162)).degrade([(0, (150, 120, 206)), (0.35, (214, 128, 192)), (0.65, (250, 146, 152)), (1, (255, 200, 140))], bruite=0.12, ech=30, g=3).veines((255, 236, 230), ech=22, larg=0.030, force=0.7, g=6, rare=0.45).grain(0.8).creux(None, 0.45).aretes((255, 240, 236), 0.55),
         AcierGivre=Mat((255, 234, 228)).nuages((255, 208, 206), ech=16, seuil=0.55, flou=0.2, force=0.7, g=2).grain(0.8).creux((206, 144, 170)).aretes((255, 255, 252), 0.4), ArgentRune=metal((255, 214, 190), (255, 240, 228)),
         IvoireGivre=Mat((255, 222, 212)).grain(1).creux((206, 146, 160)).aretes((255, 248, 244), 0.4), CuirArctique=Mat((124, 70, 124)).grain(1.6).creux((78, 42, 84)).aretes((180, 116, 176), 0.35)),
    pastille=(250, 152, 158), corps=(246, 150, 162), crosse=(124, 70, 124), detail=(255, 234, 228), accent=(255, 70, 104),
    unis={"*_Lueur": (255, 62, 98)}, effets=fx((255, 128, 146), (255, 236, 230), (104, 66, 122), (255, 196, 160)), **OS)

A.couleur("Mammoth", "Un mammouth sorti du pergélisol : pelage brun, défenses d'ivoire jauni.",
    "Pelage laineux brun, ivoire fossile, cuir tanné", "Ambre fossile",
    dict(FerFjord=Mat((142, 92, 60)).fibres((106, 66, 46), ech=4, seuil=0.50, flou=0.2, force=0.85, g=4, long=9, torsion=5).fibres((174, 122, 80), ech=3.6, seuil=0.58, flou=0.16, force=0.7, g=9, long=9, torsion=5).grain(0.8).creux((62, 38, 32)).aretes((212, 160, 112), 0.35, casse=0.6),
         AcierGivre=Mat((248, 230, 190)).nuages((216, 180, 124), ech=12, seuil=0.56, flou=0.14, force=0.8, g=2, etire=(1.4, 0.4, 1.4)).veines((168, 124, 80), ech=15, larg=0.020, force=0.7, g=7, rare=0.52).grain(0.8).creux((156, 112, 72)).aretes((255, 248, 226), 0.4), ArgentRune=metal((206, 154, 88), (246, 208, 146)),
         IvoireGivre=Mat((240, 216, 168)).nuages((206, 168, 112), ech=11, seuil=0.56, flou=0.14, force=0.7, g=2).grain(1).creux((150, 108, 70)).aretes((255, 246, 220), 0.4), CuirArctique=Mat((94, 56, 40)).grain(1.6).creux((58, 36, 30)).aretes((150, 98, 72), 0.35)),
    pastille=(170, 126, 84), corps=(142, 92, 60), crosse=(94, 56, 40), detail=(248, 230, 190), accent=(255, 164, 32),
    unis={"*_Lueur": (255, 158, 26)}, effets=fx((255, 184, 84), (255, 242, 212), (80, 50, 40), (232, 204, 154)), **OS)

A.couleur("Viking", "Figure de proue d'un drakkar : fer peint rouge, crocs de fer forgé et chêne sculpté.",
    "Fer laqué rouge usé, fer forgé, chêne, clous dorés, cuir noir", "Bleu des fjords",
    dict(FerFjord=metal((186, 38, 34), (255, 150, 126), (96, 22, 24)).nuages((146, 26, 30), ech=20, seuil=0.55, flou=0.2, force=0.6, g=3).aretes((206, 198, 194), 0.6, casse=0.85, g=4),
         AcierGivre=metal((158, 158, 164), (224, 224, 228), (86, 84, 92)).nuages((126, 122, 126), ech=6, seuil=0.55, flou=0.2, force=0.6, g=6), ArgentRune=metal((250, 206, 120), (255, 234, 180)),
         IvoireGivre=Mat((168, 110, 64)).nuages((122, 74, 44), ech=7, seuil=0.52, flou=0.16, force=0.8, g=5, etire=(1.5, 1.5, 0.3)).grain(1).creux((80, 48, 34)).aretes((216, 158, 104), 0.4), CuirArctique=Mat((66, 54, 52)).grain(1.6).creux((46, 38, 38)).aretes((118, 98, 92), 0.35)),
    pastille=(190, 40, 34), corps=(186, 38, 34), crosse=(168, 110, 64), detail=(158, 158, 164), accent=(28, 130, 255),
    unis={"*_Lueur": (22, 122, 255)}, effets=fx((86, 168, 255), (230, 244, 255), (98, 34, 32), (240, 190, 100)))
A.livrer()
