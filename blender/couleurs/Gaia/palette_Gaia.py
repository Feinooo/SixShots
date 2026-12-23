# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from outils_couleurs import *
A = Arme("Gaia")
ROUGE = "Neon_", "Barillet_Neon", "Chien_Neon"


def cristal(c):
    return {k: c for k in ROUGE}


def mousse(a, b):
    """la mousse descend du dessus de l'arme en coulant dans le fil de l'écorce, et reprend au pied de la crosse"""
    def w(z):
        n = fbm(z.p * np.array((1.3, 1.3, 0.45), np.float32) / 7, 4, 5) - 0.5
        return doux(np.maximum((z.p[:, 2] - 62) / 16, (-88 - z.p[:, 2]) / 16) + n * 1.5 + z.n[:, 2] * 0.12, a, b)
    return w


A.couleur("Grove", "La forêt a repris l'arme : écorce brune, mousse épaisse et sève verte.",
    "Écorce brune, mousse, bronze vieilli", "Vert sève",
    dict(Ivoire=Mat((134, 90, 56)).fibres((86, 58, 40), ech=5.5, seuil=0.52, force=0.95, g=4).fibres((178, 128, 82), ech=5, seuil=0.60, flou=0.16, force=0.7, g=9).selon(mousse(0.0, 0.06), (66, 92, 40)).selon(mousse(0.08, 0.40), (104, 136, 50)).selon(mousse(0.45, 1.05), (150, 180, 76)).grain(1.0).creux((54, 38, 28), 0.5).aretes((196, 160, 108), 0.3, casse=0.8),
         Acier=metal((104, 98, 80), (166, 158, 130)).nuages((92, 124, 58), ech=9, seuil=0.60, flou=0.06, force=0.7, g=8), Grip=Mat((84, 58, 40)).grain(1.4).creux((52, 38, 30)), OrRose=metal((206, 158, 88), (246, 212, 146), (112, 80, 46))),
    pastille=(112, 146, 54), corps=(108, 122, 54), crosse=(84, 58, 40), detail=(206, 158, 88), accent=(104, 244, 24),
    unis=cristal((96, 238, 16)), effets=fx((100, 212, 30), (238, 255, 208), (56, 66, 34), (206, 158, 88)))

A.couleur("Amber", "Pin doré d'où perle une résine de miel, bagues d'or.",
    "Pin verni couleur miel, or jaune, cuir chocolat", "Ambre miel",
    dict(Ivoire=Mat((178, 112, 56)).fibres((132, 74, 38), ech=6, seuil=0.52, force=0.9, g=4, long=10).fibres((220, 156, 84), ech=5.5, seuil=0.60, flou=0.18, force=0.8, g=9, long=10).grain(0.9).creux((78, 42, 26), 0.5).aretes((248, 198, 128), 0.4),
         Acier=metal((116, 92, 78), (180, 150, 128)), Grip=Mat((76, 50, 40)).grain(1.4).creux((46, 34, 30)), OrRose=metal((250, 194, 88), (255, 232, 160), (156, 100, 40))),
    pastille=(182, 114, 56), corps=(178, 112, 56), crosse=(76, 50, 40), detail=(250, 194, 88), accent=(255, 156, 0),
    unis=cristal((255, 148, 0)), effets=fx((255, 180, 50), (255, 240, 200), (74, 42, 30), (250, 194, 88)))

A.couleur("Lagoon", "Bois flotté blanchi par le sel, cuivre verdi et cristaux de lagon.",
    "Bois flotté gris bleu, cuivre oxydé, cuir bleu pétrole", "Turquoise profond",
    dict(Ivoire=Mat((158, 190, 192)).fibres((104, 148, 156), ech=5.5, seuil=0.53, force=0.85, g=4, long=11).fibres((206, 226, 222), ech=5, seuil=0.60, flou=0.18, force=0.8, g=9, long=11).grain(1.0).creux((48, 80, 92), 0.5).aretes((236, 246, 242), 0.45),
         Acier=metal((92, 116, 128), (152, 184, 196)), Grip=Mat((34, 88, 100)).grain(1.4).creux((26, 54, 64)), OrRose=metal((94, 196, 176), (178, 240, 222), (150, 88, 62), ombre=0.8)),
    pastille=(120, 180, 184), corps=(158, 190, 192), crosse=(34, 88, 100), detail=(94, 196, 176), accent=(0, 206, 214),
    unis=cristal((0, 196, 208)), effets=fx((44, 224, 228), (222, 252, 250), (30, 74, 86), (214, 152, 112)))

A.couleur("Orchid", "Amarante, le bois violet des tropiques, et des cristaux roses comme une orchidée.",
    "Bois violet satiné, or blanc rosé, cuir aubergine", "Rose orchidée",
    dict(Ivoire=Mat((178, 92, 178)).fibres((138, 62, 150), ech=5.5, seuil=0.53, force=0.85, g=4, long=11).fibres((216, 142, 206), ech=5, seuil=0.61, flou=0.18, force=0.75, g=9, long=11).grain(0.9).creux((78, 34, 92), 0.5).aretes((246, 206, 240), 0.45),
         Acier=metal((124, 106, 140), (188, 170, 208)), Grip=Mat((84, 48, 96)).grain(1.4).creux((54, 34, 64)), OrRose=metal((255, 226, 230), (255, 248, 248), (170, 116, 140))),
    pastille=(180, 94, 180), corps=(178, 92, 178), crosse=(84, 48, 96), detail=(255, 226, 230), accent=(255, 48, 176),
    unis=cristal((255, 40, 170)), effets=fx((255, 100, 196), (255, 230, 246), (88, 42, 100), (240, 206, 222)))
A.livrer()
