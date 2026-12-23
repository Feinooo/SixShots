# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Wyrmfire")
# écailles d'or massif : UNE carte métal, pour Hoard seulement
OR = dict(metal={k: 0.92 for k in ("Obsidienne", "Obsidienne_Cou", "Obsidienne_Tete", "Tuile", "Tuile_Cou", "Ventre")}, nom_cartes="Wyrmfire_Or")


def lave(c, yeux):
    return {"Lave_": c, "Barillet_Lave": c, "Yeux": yeux}


def dragon(fond, vif, creux, tuile, tuile_vif, ventre, extra=lambda m: m):
    """grandes écailles (fond), petites tuiles claires, ventre ; le relief des écailles peintes est gardé et accentué"""
    f = lambda: extra(Mat(fond).grain(1.7)).creux(creux, 0.6).aretes(vif, 0.5)
    t = lambda: Mat(tuile).grain(1.5).creux(creux, 0.55).aretes(tuile_vif, 0.45)
    return dict(Obsidienne=f(), Obsidienne_Cou=f(), Obsidienne_Tete=f(), Tuile=t(), Tuile_Cou=t(), Ventre=Mat(ventre).grain(1.4).creux(creux, 0.4))


A.couleur("Jade", "Le dragon des rivières, taillé dans le jade et cerclé d'or.",
    "Écailles de jade poli, or, cuir vert forêt", "Feu vert émeraude",
    dict(**dragon((74, 160, 110), (188, 238, 196), (18, 74, 54), (150, 226, 132), (226, 252, 206), (238, 240, 176), lambda m: m.nuages((108, 192, 136), ech=18, seuil=0.55, flou=0.2, force=0.6, g=3)),
         Bronze=metal((242, 192, 90), (255, 232, 160), (150, 98, 40)), Laiton=metal((250, 206, 112)), Cuivre=metal((226, 160, 90)), Amorce=metal((214, 210, 190)), Acier=metal((146, 172, 162), (214, 232, 224), (78, 100, 92)),
         Cuir=Mat((32, 84, 64)).grain(1.5).creux((22, 52, 42)).aretes((84, 146, 118), 0.35), Os=Mat((252, 240, 208)).grain(1), Bouche=Mat((10, 150, 104)).grain(1), Ame=Mat((40, 54, 48))),
    pastille=(84, 172, 118), corps=(74, 160, 110), crosse=(32, 84, 64), detail=(242, 192, 90), accent=(0, 226, 136),
    unis=lave((0, 206, 120), (255, 204, 30)), effets=fx((40, 232, 150), (224, 255, 236), (10, 84, 58), (170, 250, 190)))

A.couleur("Thunder", "Il dort dans l'orage : écailles bleu nuit parcourues d'éclairs.",
    "Écailles bleu orage veinées d'éclairs, argent, cuir gris nuage", "Bleu foudre",
    dict(**dragon((52, 70, 146), (156, 182, 246), (24, 32, 78), (104, 136, 218), (200, 220, 255), (206, 218, 246), lambda m: m.veines((206, 236, 255), ech=30, larg=0.019, force=1.0, g=7, torsion=16, rare=0.28, flou=0.7).veines((120, 178, 255), ech=30, larg=0.055, force=0.5, g=7, torsion=16, rare=0.28, flou=0.9)),
         Bronze=metal((202, 212, 232), (246, 250, 255), (102, 112, 144)), Laiton=metal((222, 228, 242)), Cuivre=metal((160, 176, 210)), Amorce=metal((240, 220, 150)), Acier=metal((110, 124, 158), (180, 196, 228), (64, 72, 100)),
         Cuir=Mat((184, 192, 210)).nuages((142, 152, 178), ech=22, seuil=0.52, flou=0.2, force=0.8, g=4).grain(1.5).creux((104, 112, 140)).aretes((226, 232, 244), 0.35), Os=Mat((226, 236, 255)).grain(1), Bouche=Mat((24, 80, 190)).grain(1), Ame=Mat((44, 48, 68))),
    pastille=(60, 80, 164), corps=(52, 70, 146), crosse=(184, 192, 210), detail=(202, 212, 232), accent=(32, 128, 255),
    unis=lave((24, 116, 255), (120, 226, 255)), effets=fx((70, 156, 255), (226, 242, 255), (16, 44, 120), (164, 214, 255)))

A.couleur("Albino", "Le plus rare des dragons : blanc comme la craie, yeux rouges, souffle rose.",
    "Écailles ivoire à reflets roses, or rose, cuir vieux rose", "Feu magenta",
    dict(**dragon((240, 224, 214), (255, 255, 252), (206, 122, 138), (255, 244, 236), (255, 255, 255), (255, 190, 196), lambda m: m.nuages((250, 204, 204), ech=18, seuil=0.58, flou=0.2, force=0.6, g=3)),
         Bronze=metal((238, 170, 148), (255, 220, 204), (150, 90, 84)), Laiton=metal((250, 206, 186)), Cuivre=metal((230, 150, 140)), Amorce=metal((240, 226, 222)), Acier=metal((206, 196, 204), (250, 246, 250), (132, 116, 130)),
         Cuir=Mat((176, 82, 106)).grain(1.5).creux((112, 48, 70)).aretes((230, 144, 162), 0.35), Os=Mat((255, 224, 214)).grain(1), Bouche=Mat((206, 30, 90)).grain(1), Ame=Mat((86, 60, 68))),
    pastille=(244, 226, 218), corps=(240, 224, 214), crosse=(176, 82, 106), detail=(238, 170, 148), accent=(240, 24, 116),
    unis=lave((236, 16, 106), (255, 26, 40)), effets=fx((255, 84, 158), (255, 232, 240), (122, 16, 60), (255, 186, 196)))

A.couleur("Hoard", "À force de dormir sur son trésor, il est devenu l'or et les rubis.",
    "Écailles d'or massif, rubis incrustés, cuir bordeaux", "Rouge rubis",
    dict(**dragon((226, 166, 58), (255, 232, 150), (112, 62, 26), (255, 194, 66), (255, 236, 160), (255, 214, 116), lambda m: m.points((196, 10, 48), ech=13, rayon=0.27, densite=0.72, g=5, flou=0.08, varie=0.3).points((255, 120, 140), ech=13, rayon=0.09, densite=0.72, g=5, flou=0.4, varie=0.3)),
         Bronze=metal((144, 98, 62), (214, 160, 110), (88, 58, 40)), Laiton=metal((250, 206, 112)), Cuivre=metal((206, 60, 70)), Amorce=metal((240, 230, 200)), Acier=metal((120, 104, 98), (190, 172, 160), (74, 62, 58)),
         Cuir=Mat((112, 26, 44)).grain(1.5).creux((68, 18, 32)).aretes((180, 70, 88), 0.35), Os=Mat((255, 240, 206)).grain(1), Bouche=Mat((180, 16, 44)).grain(1), Ame=Mat((62, 44, 40))),
    pastille=(232, 174, 64), corps=(226, 166, 58), crosse=(112, 26, 44), detail=(206, 20, 56), accent=(255, 20, 64),
    unis=lave((226, 8, 50), (255, 28, 60)), effets=fx((255, 72, 96), (255, 240, 206), (116, 18, 34), (255, 206, 96)), **OR)
A.livrer()
