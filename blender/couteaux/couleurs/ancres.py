# -*- coding: utf-8 -*-
"""Les teintes repères des modules d'effets des trois couteaux, avec leur rôle : à coller dans la table ANCRES de CouleursSkins.lua.
python -I -B ancres.py : écrit docs/couteaux/couleurs/ANCRES.lua. (rôle « a|b » : a pour l'arme en main, b pour le finisher)"""
import os

ANCRES = {
    # FinisherMonarch : vitraux, lumière et traînée ; voile sur la victime ; croissants d'air (« clair » : jugé en jeu, un croissant rouge en travers
    # de la victime faisait penser à un coup de lame) ; écailles (de « second » à « sombre »)
    "Monarch": [(235, 118, 20, "principal"), (235, 166, 84, "clair"), (235, 132, 40, "clair"), (235, 104, 14, "second"), (150, 52, 8, "sombre")],
    # FinisherBigCatch : la ligne de pêche et la boucle ; leur bord foncé ; les ronds et les gouttes d'eau
    "BigCatch": [(150, 220, 150, "principal"), (58, 128, 84, "sombre"), (120, 205, 165, "second")],
    # AnimsLastTrain : le foyer (froid, 3 kills, 5 kills ; les paliers entre deux suivent), les bouffées ; FinisherLastTrain : les volumes, les arêtes et
    # les rails, les roues et les lanternes, le fanal et les fenêtres, les ronds de vapeur
    "LastTrain": [(70, 16, 6, "eteint"), (204, 70, 16, "allume"), (235, 128, 34, "plein_feu"), (246, 249, 255, "vapeur"), (200, 90, 20, "allume|principal"),
                  (200, 54, 15, "allume|second"), (200, 118, 44, "plein_feu|clair"), (70, 84, 110, "volume"), (206, 212, 222, "fumee")],
}
NOTES = {"Monarch": "FinisherMonarch : ORANGE (vitraux, lumière, traînée), AMBRE (voile), AIR (croissants d'air), ECAILLE et BRUNE (écailles)",
         "BigCatch": "FinisherBigCatch : LIGNE (la ligne et la boucle), OMBRE (leur bord foncé), EAU (ronds et gouttes)",
         "LastTrain": "AnimsLastTrain : FEU (le foyer), vapeur ; FinisherLastTrain : ORANGE, BRAISE, AMBRE, NUIT, VAPEUR ; teintes dans p.lumieres"}


def lignes():
    o = []
    for b, L in ANCRES.items():
        o.append("\t-- (%s)" % NOTES[b])
        l = "\t%s = { " % b
        for i, a in enumerate(L):
            t = '{ %d, %d, %d, "%s" }' % a + (", " if i < len(L) - 1 else "")
            if len(l) + len(t) > 136:
                o.append(l.rstrip())
                l = "\t\t"
            l += t
        o.append(l + " },")
    return o


if __name__ == "__main__":
    s = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "docs", "couteaux", "couleurs", "ANCRES.lua"))
    open(s, "w", encoding="utf-8", newline="\n").write("-- À COLLER dans la table ANCRES de src/ReplicatedStorage/CouleursSkins.lua (fabriqué par blender/couteaux/couleurs/ancres.py)\n"
                                                         + "\n".join(lignes()) + "\n")
    print(open(s, encoding="utf-8").read())
