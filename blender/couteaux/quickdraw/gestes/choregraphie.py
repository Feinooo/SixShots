# -*- coding: utf-8 -*-
"""LES GESTES du QUICKDRAW (données) : lu par gestes.py, qui écrit AnimsQuickdraw.lua et contacts.json. Temps en secondes.
main = chemin de la main (studs : x droite, y haut, z vers l'oeil ; radians : tangage, lacet, roulis ; roulis + = la pointe descend).
chocs = [(instant, recul, force)] : la main encaisse. Chaque choc de la lame est à l'instant exact d'un son (contacts.json)."""
import json, os
from gestes import *
ICI = os.path.dirname(os.path.abspath(__file__))
SORT, RENTRE, ROULE = "quickdrawSort", "quickdrawRentre", "quickdrawRoule"
def clac(t, vol=1.0, h=1.0): return (round(t - SON_SORT, 4), SORT, vol, h)
def rentre(t, vol=1.0, h=1.0): return (round(t - SON_RENTRE, 4), RENTRE, vol, h)

def sortie():
    T, C = 0.85, 0.160
    return Geste(T,
        La=[(0, COURSE)] + lame_sort(C), Po=[(0, COURSE_P)] + pouce_sort(C),
        R=[(0, 0)] + mvt(.285, 0, .585, 360, .30, .40),
        main=[(0, .34, -1.45, .20, .10, .10, .85), (.05, .20, -.80, .12, .08, .06, .62), (.095, .05, -.16, .03, .03, .02, .16), (.130, .01, .03, 0, 0, 0, -.10), (.20, .01, .05, 0, 0, 0, -.05), (.30, 0, .04, .02, .02, .03, .04),
              (.43, -.05, .15, .10, 0, .06, -.05), (.545, -.005, .012, .01, 0, .01, .015), (.60, 0, 0, 0, 0, 0, 0), (T, 0, 0, 0, 0, 0, 0)],
        chocs=[(C - .012, RECUL_SORT, 1.0)],
        gauche=[(0, -.63, -2.16, 0, .25, 0, .30), (.40, -.63, -2.16, 0, .25, 0, .30, "vif"), (.62, 0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0)],
        sons=[clac(C), (.315, ROULE, 1, 1)],
        contacts=[(C, "CLAC : la lame se verrouille")],
        note="""SORTIE (0,85 s, on frappe dès 0,16 s) : il monte de la hanche, fermé, la pointe vers le bas ; le poignet le redresse et la lame
jaillit au bout du geste (CLAC 0,16), la main encaisse ; un tour sur sa longueur, toute la flamme passe ; au repos à 0,60.""")

def inspection():
    T, R1, C1, R2, C2, R3, C3 = 2.30, .140, .850, 1.530, 1.690, 1.830, 1.980
    return Geste(T,
        La=[(0, 0)] + lame_rentre(R1) + lame_sort(C1) + lame_rentre(R2) + lame_sort(C2) + lame_rentre(R3) + lame_sort(C3),
        Po=[(0, 0)] + pouce_rentre(R1) + pouce_sort(C1) + pouce_rentre(R2) + pouce_sort(C2) + pouce_rentre(R3) + pouce_sort(C3),
        Dos=[(0, 0), (.14, 0)] + mvt(.14, 0, .20, .80, .5, .5) + mvt(.67, .80, .73, 0, .5, .5),
        a=[(0, 0), (.16, 0)] + mvt(.165, 0, .68, -731, .25, .25) + mvt(.69, -731, .80, -720, .5, .5),
        R=[(0, 0)] + mvt(.98, 0, 1.21, 180, .4, .5) + [(1.27, 180)] + mvt(1.27, 180, 1.49, 360, .4, .5),
        main=[(0, 0, 0, 0, 0, 0, 0), (.10, -.01, .06, 0, 0, 0, .05), (.20, .10, .13, .02, 0, .03, .02), (.32, .15, .33, .02, 0, .04, -.03), (.48, .13, .40, .02, 0, .05, .02), (.62, .05, .36, .05, 0, .05, .04), (.78, -.09, .38, .12, 0, .05, -.04), (.92, -.20, .46, .30, 0, .04, -.10),
              (1.10, -.40, .56, .85, -.06, -.14, -.36), (1.28, -.42, .60, .92, -.02, .12, -.40), (1.46, -.38, .56, .84, 0, .02, -.30), (1.62, -.28, .47, .60, 0, .02, -.16), (1.76, -.20, .37, .42, 0, .02, -.08), (1.92, -.11, .23, .22, 0, .01, -.02),
              (2.14, -.01, .02, .02, 0, 0, .01), (T, 0, 0, 0, 0, 0, 0)],
        chocs=[(R1 - .012, RECUL_RENTRE, 1.0), (C1 - .012, RECUL_SORT, 1.15), (R2 - .012, RECUL_RENTRE, .9), (C2 - .012, RECUL_SORT, .75), (R3 - .012, RECUL_RENTRE, .9), (C3 - .012, RECUL_SORT, 1.0)],
        sons=[rentre(R1, .85), clac(C1, .85), rentre(R2, .85), clac(C2, .85), rentre(R3, .85), clac(C3, .85), (.98, ROULE, .85, 1)],
        contacts=[(R1, "clac de fermeture"), (C1, "CLAC : la lame se verrouille"), (R2, "clac de fermeture"), (C2, "CLAC : la lame se verrouille"), (R3, "clac de fermeture"), (C3, "CLAC : la lame se verrouille")],
        note="""INSPECTION (2,30 s) : on appuie, la lame rentre tout de suite (0,14) ; fermé, il fait deux tours autour du doigt comme un revolver de
western ; rattrapé, pointé, la lame jaillit (CLAC 0,85) ; il monte près de l'oeil et roule lentement, un flanc puis l'autre, toute la flamme
passe ; puis clic-clac, clic-clac, de plus en plus vite (1,53 1,69 1,83 1,98), et il se repose dans la main.""")

def attente_a():
    T, V = 1.20, .35
    r1, c1, r2, c2 = .200, .480, .680, .960
    return Geste(T,
        La=[(0, 0)] + lame_rentre(r1) + lame_sort(c1) + lame_rentre(r2) + lame_sort(c2), Po=[(0, 0)] + pouce_rentre(r1) + pouce_sort(c1) + pouce_rentre(r2) + pouce_sort(c2),
        main=[(0, 0, 0, 0, 0, 0, 0), (.14, .01, .03, 0, 0, 0, .03), (.40, -.02, .07, .01, 0, .02, -.03), (.62, -.01, .06, .01, 0, .02, .02), (.90, -.02, .05, 0, 0, .01, -.02), (1.12, 0, .005, 0, 0, 0, 0), (T, 0, 0, 0, 0, 0, 0)],
        chocs=[(r1 - .012, RECUL_RENTRE, .7), (c1 - .012, RECUL_SORT, .55), (r2 - .012, RECUL_RENTRE, .7), (c2 - .012, RECUL_SORT, .55)],
        sons=[rentre(r1, V), clac(c1, V), rentre(r2, V), clac(c2, V)],
        contacts=[(r1, "clac de fermeture"), (c1, "CLAC"), (r2, "clac de fermeture"), (c2, "CLAC")],
        note="ATTENTE A (1,20 s) : le tic du joueur nerveux, deux clic-clac du pouce, presque sans bouger la main.")
def attente_b():
    T = 1.00
    return Geste(T,
        R=[(0, 0)] + mvt(.14, 0, .62, -372, .35, .40) + mvt(.63, -372, .78, -360, .5, .5),
        main=[(0, 0, 0, 0, 0, 0, 0), (.14, .01, -.03, 0, 0, 0, .04), (.36, -.03, .09, .02, 0, .05, -.04), (.62, 0, .02, 0, 0, .01, .03), (.80, 0, -.012, 0, 0, 0, -.01), (T, 0, 0, 0, 0, 0, 0)],
        sons=[(.26, ROULE, .35, 1)], contacts=[],
        note="ATTENTE B (1,00 s) : il roule une fois entre les doigts, lame sortie ; la couleur défile.")

# ---- les coups : la main et les durées sont celles du Classic ; ici, seulement le couteau dans la main (secondes depuis le clic)
def coup_1():
    R, C = .530, .640
    return Geste(.78, La=[(0, 0)] + lame_rentre(R) + lame_sort(C), Po=[(0, 0)] + pouce_rentre(R) + pouce_sort(C),
        a=[(0, 0)] + mvt(.50, 0, .55, 13, .5, .5) + mvt(.56, 13, .625, -3, .5, .3) + mvt(.628, -3, .660, -11, .2, .8) + mvt(.660, -11, .765, 0, .4, .6),
        Re=[(0, 0)] + mvt(.622, 0, .655, .075, .2, .8) + mvt(.655, .075, .765, 0, .3, .7),
        sons=[(.187, "quickdrawSwish1", 1, 1), clac(C)], contacts=[(C, "CLAC : la lame se verrouille")],
        note="""COUP 1 : lame dehors et verrouillée jusqu'à 0,50 s, donc toute la fenêtre de touche, et encore quand le coup suivant peut partir (0,48).
Hors de l'écran elle rentre ; le manche revient seul et la lame jaillit sous les yeux (CLAC 0,64).""")
def coup_2():
    return Geste(.78, R=[(0, 0)] + mvt(.455, 0, .730, 360, .25, .35),
        a=[(0, 0)] + mvt(.52, 0, .58, 9, .5, .5) + mvt(.58, 9, .68, -5, .5, .5) + mvt(.68, -5, .765, 0, .5, .5),
        sons=[(.189, "quickdrawSwish2", 1, 1), (.48, ROULE, 1, 1)], contacts=[],
        note="COUP 2 : lame dehors tout le temps. Au retour, il finit un tour sur sa longueur et se pose, le flanc gravé face à l'oeil.")
def coupe():
    R, C = .560, .665
    return Geste(.80, La=[(0, 0)] + lame_rentre(R) + lame_sort(C), Po=[(0, 0)] + pouce_rentre(R) + pouce_sort(C),
        a=[(0, 0)] + mvt(.653, 0, .685, -8, .2, .8) + mvt(.685, -8, .788, 0, .4, .6), Re=[(0, 0)] + mvt(.647, 0, .680, .07, .2, .8) + mvt(.680, .07, .788, 0, .3, .7),
        sons=[clac(C, .5)], contacts=[(C, "CLAC")],
        note="""LA COUPE (0,30 s après le kill) : lame verrouillée pendant tout le trajet visible. Cachée par le bras, elle rentre ; il revient fermé et
elle rejaillit, comme on rengaine et redégaine (CLAC 0,665, à mi-volume : le kill reste devant).""")

def ecrire():
    g = dict(sortieQuickdraw=sortie(), inspectionQuickdraw=inspection(), attenteQuickdrawA=attente_a(), attenteQuickdrawB=attente_b())
    c = dict(coupQuickdraw1=coup_1(), coupQuickdraw2=coup_2(), coupeQuickdraw=coupe())
    o = [open(os.path.join(ICI, "entete.lua"), encoding="utf-8").read().rstrip(), "", "M.GESTES = {"]
    for n, x in g.items(): o += geste_lua(n, x)
    for n, x in c.items(): o += coup_lua(n, x)
    open(os.path.join(ICI, "AnimsQuickdraw.lua"), "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", "", "return M", ""]))
    lignes = ["  %s: %s" % (json.dumps(n), json.dumps({"contacts": [list(k) for k in x.contacts], "sons": [[t, s, v] for t, s, v, h in sorted(x.sons)]}, ensure_ascii=False)) for n, x in {**g, **c}.items()]
    open(os.path.join(ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(lignes) + "\n}\n")
    print("AnimsQuickdraw.lua et contacts.json ecrits")
