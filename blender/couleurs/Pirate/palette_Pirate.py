# -*- coding: utf-8 -*-
"""Les 4 couleurs du Sheriff CURSED TREASURE (id Pirate) : 4 navires, 4 matières (docs/pirate/DIRECTION_ARTISTIQUE.md §9).
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I palette_Pirate.py
Écrit seulement dans ce dossier : les 4 cartes 1024 et palettes_pirate.json (une entrée par ligne, format de docs/couleurs/palettes.json).
outils/_cache = matière, pièce, position et ombre de chaque texel, tirées du modèle livré ; si l'atlas change : outils/faire.sh refait tout
(outils/faire.sh peinture : seulement les cartes et la planche).
Les gravures et incrustations dorées (masque vert de Pirate_Masques.png) sont repeintes à part, sur chaque fond."""
import os, sys, json
sys.dont_write_bytecode = True
ICI_P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI_P, "outils"))
import outils_couleurs as OC
from outils_couleurs import *
SRC = "C:/Users/User/Documents/SixShots/blender/pirate/sheriff/Pirate_"


class Pirate(Arme):
    def __init__(self):
        super().__init__("Pirate")
        self.dos = ICI_P
        self.Q = self._red(lire(SRC + "Masques.png"), False)

    def extrait(self, masque):
        z = super().extrait(masque)
        z.mq = self.Q[masque]
        return z


A = Pirate()
AXE = np.array((0.0, 21.2, 41.4), np.float32)                                         # axe du chien : au coeur de la rose des vents et de la croix


def dorure(z):
    """gravures et incrustations d'or, telles que cuites"""
    return doux(z.mq[:, 1], 0.25, 0.75)


def croix(z):
    """le X du trésor, sur le flanc droit : deux coups de pinceau autour de l'axe du chien"""
    y, h = z.p[:, 1] - AXE[1], z.p[:, 2] - AXE[2]
    a, b = (y + h) / 2 ** 0.5, (y - h) / 2 ** 0.5
    L = 6.0
    d = np.minimum(np.hypot(np.maximum(np.abs(a) - L, 0), b * (1.0 + 0.05 * a)), np.hypot(a * (1.0 - 0.05 * b), np.maximum(np.abs(b) - L, 0)))
    d = d + (fbm(z.p / 2.2, 3, 41) - 0.5) * 1.3
    return (1 - doux(d, 0.95, 1.35)) * (z.n[:, 0] < -0.45)


def sillon(z):
    """creux noircis autour des motifs (yeux du crâne, fond des pièces, joints du bordé)"""
    return 1 - doux(z.orig[:, 0], 0.20, 0.36)


def ceinture(z):
    """la bande peinte entre les sabords, plus sombre que le bordé"""
    return (z.p[:, 1] < -57) * (z.p[:, 1] > -157) * doux(z.p[:, 2], 46.6, 47.4) * doux(np.abs(z.n[:, 0]), 0.6, 0.85)


def orne(mat, c, clair, ombre):
    """repose les gravures dans leur métal, avec leur ombre et leur reflet"""
    def f(z, o):
        w = dorure(z)[:, None]
        v = np.clip((z.orig[:, 0] - 0.46) / 0.30, 0, 1)
        return o * (1 - w) + rampe(v, [(0, ombre), (0.5, c), (1, clair)]) * w
    return mat._op(f)


def feu(eteint, allume, plein):
    return dict(eteint=list(eteint), allume=list(allume), plein_feu=list(plein))


def fabriquer(court, idee, matiere, lueur, zones, pastille, corps, crosse, detail, tresor, maudit, effets):
    unis = {"Lueur_Vitrail_": tresor["allume"], "Lueur_Sabord_": tresor["allume"], "Barillet_Halo_": tresor["allume"], "Lueur_Gravure_": maudit["allume"], "Chien_Silex": maudit["allume"]}
    f = A.couleur(court, idee, matiere, lueur, zones, pastille=pastille, corps=corps, crosse=crosse, detail=detail, accent=maudit["allume"], unis=unis, effets=effets)
    f["id"] = "Pirate_" + court.replace(" ", "_")                                      # ids du contrat : Pirate_Ghost_Ship...
    f["lumieres"] = dict(tresor, second=maudit["allume"], tresor=tresor, maudit=maudit)
    a = os.path.join(ICI_P, "Pirate_" + court.replace(" ", "") + "_Couleur.png")
    b = os.path.join(ICI_P, f["id"] + "_Couleur.png")
    if a != b:
        os.replace(a, b)
    f["textures"] = {"couleur": "blender/couleurs/Pirate/%s_Couleur.png" % f["id"]}


# ------------------------------------------------------------------ 1. GHOST SHIP : épave blanchie par le sel, argent terni, feu follet
BOIS, FER, ARG = (172, 170, 160), (78, 96, 118), (170, 180, 186)
def argent(c=ARG, v=(232, 242, 244), o=(62, 78, 88)):
    return Mat(c).nuages((116, 134, 142), 9, 0.56, 0.16, 0.55, 4, 3).grain(0.8).selon(sillon, (44, 56, 64), 0.85).creux(o, 0.6).aretes(v, 0.6)
def fer(g=0):
    return orne(Mat(FER).nuages((112, 134, 150), 16, 0.58, 0.14, 0.45, 4, 5 + g).nuages((58, 72, 92), 24, 0.62, 0.12, 0.5, 4, 9 + g).grain(0.9), ARG, (228, 240, 242), (70, 86, 96)).creux((36, 46, 62), 0.5).aretes((160, 184, 196), 0.55, casse=0.4)
def flotte(g=0):
    return orne(Mat(BOIS).fibres((128, 130, 124), 3.4, 0.56, 0.14, 0.62, 4 + g, 9).fibres((206, 204, 192), 2.2, 0.60, 0.10, 0.6, 12 + g, 10).grain(0.7).selon(sillon, (52, 60, 66), 0.8), (74, 96, 116), (128, 152, 168), (40, 52, 66)).creux((74, 82, 84), 0.55).aretes((222, 222, 210), 0.45)
T, M = feu((16, 52, 34), (64, 240, 128), (150, 255, 178)), feu((14, 56, 60), (128, 255, 206), (196, 255, 232))
fabriquer("Ghost Ship", "Une épave qui navigue encore : bois blanchi par le sel, argent terni, bronze vert-de-gris, feu follet aux fenêtres.",
          "Bois flotté gris, fonte bleu-gris, argent terni", "Vert spectral",
          {("Fonte", "FonteCoque", "FonteCanon"): fer(), ("Or", "OrFin", "OrRose", "OrCrane", "OrTorsade", "OrCulot", "OrCalotte"): argent(),
           ("Bronze", "BronzeBarillet"): orne(Mat((78, 128, 116)).nuages((120, 168, 150), 9, 0.54, 0.14, 0.75, 4, 21).nuages((92, 96, 88), 13, 0.60, 0.12, 0.6, 4, 27).grain(0.8), (198, 210, 214), (238, 246, 246), (70, 92, 92)).creux((36, 62, 62), 0.6).aretes((190, 214, 202), 0.55),
           ("BoisCrosse", "Bois"): flotte(), "BoisFut": flotte(3).selon(ceinture, (96, 112, 126), 0.55), "Ame": Mat((44, 50, 58)), "Laiton": metal((132, 140, 142), (214, 222, 222), (84, 92, 96)), "Plomb": Mat((104, 112, 120))},
          pastille=(150, 176, 172), corps=FER, crosse=BOIS, detail=ARG, tresor=T, maudit=M, effets=fx((72, 240, 136), (222, 255, 234), (22, 58, 48), (128, 255, 206)))

# ------------------------------------------------------------------ 2. BUCCANEER : laque rouge sang, fonte noire, or vif, rubis
LAQ, NOIR, ORV = (142, 14, 24), (50, 44, 50), (232, 172, 52)
def orvif():
    return Mat(ORV).nuages((206, 138, 36), 12, 0.58, 0.16, 0.5, 4, 3).grain(0.8).selon(sillon, (96, 34, 18), 0.85).creux((128, 58, 16), 0.55).aretes((255, 226, 132), 0.6)
def noire():
    return orne(Mat(NOIR).nuages((66, 56, 62), 18, 0.56, 0.16, 0.6, 4, 5).grain(0.8), ORV, (255, 226, 130), (150, 88, 26)).creux((30, 24, 30), 0.45).aretes((150, 128, 120), 0.5)
def laque(c=LAQ, g=0):
    return orne(Mat(c).nuages((178, 26, 32), 22, 0.56, 0.20, 0.55, 3, 6 + g).fibres((104, 8, 18), 3.0, 0.60, 0.12, 0.35, 7 + g, 9).grain(0.6).selon(sillon, (52, 6, 14), 0.8), ORV, (255, 226, 130), (150, 80, 26)).creux((68, 6, 16), 0.55).aretes((224, 72, 56), 0.45)
T, M = feu((66, 8, 18), (255, 34, 58), (255, 112, 112)), feu((70, 6, 24), (255, 22, 72), (255, 104, 128))
fabriquer("Buccaneer", "Le navire amiral du boucanier : laque rouge sang, fonte noire, or poli et rubis allumés.",
          "Laque rouge profond, fonte noire, or vif", "Rubis",
          {("Fonte", "FonteCoque", "FonteCanon"): noire(), ("Or", "OrFin", "OrRose", "OrCrane", "OrTorsade", "OrCulot", "OrCalotte"): orvif(),
           "BronzeBarillet": laque((158, 20, 28), 3), "Bronze": orne(Mat((106, 88, 88)).grain(0.8), ORV, (255, 226, 130), (150, 88, 26)).creux((74, 56, 60), 0.5).aretes((204, 176, 150), 0.55),
           ("BoisCrosse", "Bois"): laque(), "BoisFut": laque(LAQ, 5).selon(ceinture, (58, 40, 44), 0.75), "Ame": Mat((46, 40, 46)), "Laiton": metal((190, 134, 60), (244, 204, 120), (110, 70, 34)), "Plomb": Mat((104, 96, 102))},
          pastille=(158, 18, 28), corps=NOIR, crosse=LAQ, detail=ORV, tresor=T, maudit=M, effets=fx((255, 44, 66), (255, 226, 190), (72, 8, 20), (240, 178, 60)))

# ------------------------------------------------------------------ 3. OLD MAP : la carte au trésor elle-même, encre sépia, cire rouge
PARCH, ENCRE, LAIT, CIRE = (216, 186, 130), (84, 50, 28), (168, 124, 62), (206, 34, 26)
def parchemin(g=0):
    m = Mat(PARCH).nuages((190, 150, 92), 20, 0.56, 0.16, 0.7, 4, 5 + g).nuages((232, 208, 158), 13, 0.60, 0.14, 0.6, 4, 9 + g).points((158, 112, 62), 11, 0.26, 0.28, 13 + g, 0.4, 0.8).veines((160, 118, 70), 26, 0.012, 0.45, 17 + g, 6).grain(0.35)
    return m.selon(dorure, ENCRE, 0.94).selon(croix, CIRE).creux((116, 72, 36), 0.65).aretes((142, 96, 52), 0.42, casse=0.5)
def laiton():
    return Mat(LAIT).nuages((128, 90, 44), 10, 0.56, 0.16, 0.6, 4, 3).grain(0.85).selon(sillon, (66, 38, 20), 0.85).creux((84, 52, 24), 0.55).aretes((226, 186, 112), 0.55)
CUIR = (152, 92, 48)
def cuir(g=0):
    return Mat(CUIR).nuages((176, 114, 64), 14, 0.56, 0.18, 0.6, 4, 6 + g).grain(0.6).selon(sillon, (46, 26, 16), 0.8).selon(dorure, (84, 48, 26), 0.92).creux((86, 46, 24), 0.55).aretes((214, 156, 98), 0.5)
T, M = feu((74, 46, 18), (255, 164, 58), (255, 206, 128)), feu((78, 14, 12), (255, 46, 28), (255, 116, 84))
fabriquer("Old Map", "La carte au trésor elle-même : parchemin verni, encre sépia, et un X rouge à l'endroit du butin.",
          "Parchemin verni, encre sépia, laiton brun, cuir miel", "Rouge cire et bougie",
          {("Fonte", "FonteCoque", "FonteCanon"): parchemin(), ("Or", "OrFin", "OrRose", "OrCrane", "OrTorsade", "OrCulot", "OrCalotte"): laiton(),
           ("Bronze", "BronzeBarillet"): Mat((146, 104, 58)).nuages((116, 80, 42), 14, 0.56, 0.16, 0.55, 4, 11).grain(0.8).selon(dorure, (74, 44, 24), 0.9).creux((78, 48, 26), 0.55).aretes((214, 170, 104), 0.55),
           ("BoisCrosse", "Bois"): cuir(), "BoisFut": cuir(3).selon(ceinture, (204, 172, 116), 0.92).creux((62, 34, 20), 0.4), "Ame": Mat((58, 46, 40)), "Laiton": metal((156, 114, 60), (220, 180, 110), (92, 62, 32)), "Plomb": Mat((112, 100, 88))},
          pastille=(220, 190, 132), corps=PARCH, crosse=CUIR, detail=LAIT, tresor=T, maudit=M, effets=fx((255, 176, 84), (255, 238, 200), (92, 50, 26), (232, 48, 32)))

# ------------------------------------------------------------------ 4. PARROT : le perroquet du capitaine, émaux bleu roi, écarlate et jaune
BLEU, ECAR, JAUNE, VERTP = (20, 68, 190), (206, 28, 30), (250, 194, 34), (22, 150, 92)
def plumage(sens, l=7.0, h=6.0):
    """rangées de plumes qui se recouvrent comme des tuiles : renvoie f(zone) -> (d : 0 au coeur, 1 au bord ; ecart au rachis ; rang ; hasard)"""
    AX = np.array((0.50, -0.866), np.float32)                                          # la crosse descend vers la calotte (y, z)

    def f(z):
        x, y, zz = z.p[:, 0], z.p[:, 1], z.p[:, 2]
        if sens == "barillet":                                                         # enroulées autour de l'axe du barillet, pointes vers le tireur
            u, v = np.arctan2(x, zz - 46.5) * 21.0, -y
            pas = 2 * np.pi * 21.0 / round(2 * np.pi * 21.0 / l)
        elif sens == "crosse":
            t = y * -AX[1] + zz * AX[0]
            u, v, pas = np.where(np.abs(z.n[:, 0]) > 0.62, t, x + 3.0), -((y - 25) * AX[0] + zz * AX[1]), l
        else:                                                                          # carcasse : pointes vers l'arrière ; sur le tableau de poupe, vers le bas
            dos, haut = z.n[:, 1] > 0.72, np.abs(z.n[:, 2]) > 0.72
            u, v, pas = np.where(dos | haut, x, zz), np.where(dos, zz, -y), l
        a, b = u / pas, v / h
        def disque(j):
            o = 0.5 * np.mod(j, 2)
            c = np.round(a - o) + o
            return np.hypot((a - c) * 1.9, b - j), a - c, c
        j = np.ceil(b)
        d, e, c = disque(j)
        d2, e2, c2 = disque(j - 1)
        sous = d > 1
        d, e, c, j = np.where(sous, d2, d), np.where(sous, e2, e), np.where(sous, c2, c), np.where(sous, j - 1, j)
        q = np.sin(c * 127.1 + j * 311.7) * 43758.5453
        return np.clip(d, 0, 1.3), e, -j * h, q - np.floor(q)
    return f


def plumes(sens, stops, l=7.0, h=6.0, bord=0.55, v=(0.0, 100.0)):
    """stops = couleurs le long des rangs (0..1 sur v en mm) ; chaque plume a son liseré sombre, sa pointe claire, son rachis et sa nuance"""
    f = plumage(sens, l, h)

    def peint(z, o):
        d, e, rang, q = f(z)
        o = rampe(np.clip((rang - v[0]) / (v[1] - v[0]) + (q - 0.5) * 0.10, 0, 1), stops)
        o = o.copy()
        o[:, 0] += (q - 0.5) * 0.05 + 0.075 * doux(d, 0.35, 0.80) - 0.05 * (1 - doux(d, 0.0, 0.45))
        o[:, 0] += 0.06 * (1 - doux(np.abs(e), 0.02, 0.06)) * (d < 0.8)                  # rachis
        w = doux(d, 0.86, 0.95) * bord
        o[:, 0] *= 1 - 0.42 * w
        return o
    return Mat(stops[0][1])._op(peint)
def jaune():
    return Mat(JAUNE).nuages((240, 160, 20), 12, 0.58, 0.16, 0.5, 4, 3).grain(0.75).selon(sillon, (120, 44, 14), 0.85).creux((176, 90, 14), 0.5).aretes((255, 238, 140), 0.55)
def email(m, e=(110, 170, 255), o=(10, 28, 96)):
    return orne(m.grain(0.6), JAUNE, (255, 236, 130), (196, 116, 22)).creux(o, 0.5).aretes(e, 0.45)
CANON = Mat(BLEU).degrade([(0, BLEU), (0.45, (18, 84, 206)), (0.72, (8, 132, 196)), (1, (20, 168, 132))], bruite=0.05, ech=12, g=4)
T, M = feu((92, 40, 6), (255, 128, 16), (255, 184, 72)), feu((86, 80, 6), (238, 236, 30), (250, 250, 124))
fabriquer("Parrot", "Le perroquet du capitaine : émail bleu roi, bois écarlate dont les plumes virent au jaune puis au bleu, or jaune et un oeil citron.",
          "Émaux bleu roi et écarlate, or jaune", "Citron et orange",
          {("Fonte", "FonteCoque"): email(plumes("carcasse", [(0, BLEU), (1, BLEU)], 7.2, 6.4, bord=0.8)), "FonteCanon": email(CANON), ("Or", "OrFin", "OrRose", "OrCrane", "OrTorsade", "OrCulot", "OrCalotte"): jaune(),
           "BronzeBarillet": email(plumes("barillet", [(0, ECAR), (1, ECAR)], 7.4, 6.6), (255, 140, 100), (96, 8, 22)), "Bronze": Mat((34, 150, 96)).grain(0.7).creux((10, 84, 66), 0.5).aretes((150, 232, 170), 0.5),
           ("BoisCrosse", "Bois"): email(plumes("crosse", [(0, ECAR), (0.52, ECAR), (0.62, (244, 120, 26)), (0.72, (246, 184, 36)), (0.80, (60, 150, 110)), (0.88, (22, 84, 200)), (1, BLEU)], 7.0, 7.4, v=(0.0, 112.0)), (255, 170, 110), (90, 14, 30)), "BoisFut": email(Mat(ECAR).nuages((226, 50, 36), 16, 0.55, 0.2, 0.5, 3, 4), (255, 140, 100), (96, 8, 22)).selon(ceinture, (20, 60, 172), 0.92),
           "Ame": Mat((36, 40, 62)), "Laiton": metal((220, 160, 50), (255, 224, 130), (150, 90, 30)), "Plomb": Mat((104, 104, 116))},
          pastille=(24, 78, 204), corps=BLEU, crosse=ECAR, detail=JAUNE, tresor=T, maudit=M, effets=fx((255, 140, 30), (255, 246, 180), (16, 44, 128), (238, 236, 40)))

with open(os.path.join(ICI_P, "palettes_pirate.json"), "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in A.fiches) + "\n]\n")
print("palettes_pirate.json : %d couleurs" % len(A.fiches))
