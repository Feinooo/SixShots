"""BLACKTHORN : les figures (lu par gestes.py). Les instants sont en secondes de jeu, les numéros sont les images de la référence (60 par seconde, releve/)."""
import numpy as np
BAS = -2.35                                                      # main gauche sortie par le bas de l'écran
def tous(M, noms=None):
    R, D = M.Retranspose, {}; veut = lambda n: noms is None or n in noms
    def mettre(nom, f):
        if veut(nom): D[nom] = f()
    # ------------------------------------------------------------------ la sortie : images 154 à 198, à la vitesse de la référence
    mettre("sortieBlackthorn", lambda: R(0.67, "sortie", 155, 248, temps=[(0, 154), (.50, 184), (.60, 191), (.67, 198)], tenu=[(0, 0), (168, 0), (176, 1)], repos=[(0, 0), (176, 0), (192, 1)], pris=[(0, 1), (168, 1)],
        vers=[(0, 0, 220), (.07, 0, 0)], zoom=[(0, .72), (178, .72), (195, 1)], fin=(.57, .67), tenue=.03, sons=[(0, "blackthornSortie")], gauche=[(0, BAS), (.06, -2.0), (.14, -1.3), (.24, -.7), (.34, -.3), (.44, -.08), (.52, 0), (.67, 0)],
        note="SORTIE (0,67 s, on frappe dès 0,16 s) : la main monte du bas à droite, couteau la tête en bas, manche en l'air ; la paume se retourne (0,22),\nla lame jaillit en haut à gauche (0,29) et se couche. Main au repos à 0,67 s."))
    # ------------------------------------------------------------------ l'inspection : images 256 à 480, puis 717 à 764 (chaque pose une fois)
    mettre("inspectionBlackthorn", lambda: R(3.0, "inspection", 250, 569, temps=[(0, 256), (.70, 299), (1.22, 341), (1.50, 402), (1.95, 449), (2.20, 480), (2.23, 486), (3.0, 533)], tenu=[(0, 1), (266, 1), (272, 0), (517, 0), (525, 1)], repos=[(0, 1), (257, 1), (269, 0), (516, 0), (531, 1)],
        pris=[(0, 0), (294, 0), (304, 1), (490, 1), (498, 0)], fin=(2.86, 3.0), zoom=[(0, 1), (258, 1), (290, .66), (335, .56), (486, .56), (505, .66), (531, 1)], marge=.05, vers=[(0, 0, 0), (.3, 0, 0), (.75, 120, 60), (1.5, 190, 60), (2.3, 170, 90), (2.66, 135, 105), (2.90, 0, 0)],
        sons=[(0, "blackthornInspect")], gauche=[(0, 0), (.10, -.35), (.20, -1.2), (.30, -2.0), (.40, BAS), (1.2, BAS), (2.0, BAS), (2.50, BAS), (2.60, -1.9), (2.70, -1.1), (2.80, -.4), (2.90, -.06), (3.0, 0)],
        note="INSPECTION (3,0 s) : la lame se lève, pivote et passe en prise inversée (0,35) ; le plat se couche le long de l'avant-bras (pose A, 1,2 à 1,5) ;\nla main monte et montre le fil (pose B, 1,95 à 2,2) ; le manche se redresse, le couteau repivote (2,5) et se recale (2,85)."))
    # ------------------------------------------------------------------ attente A : la lame fait un tour dans la paume et retombe
    def attente_a():
        u = M.R0[:, 0]
        def f(t):
            y = M.courbe([(0, 0), (.16, -.07), (.33, .27), (.60, .03), (.70, -.06), (.88, 0)], t); a = M.courbe([(0, 0), (.16, -.25), (.33, 1), (.58, .55), (.70, -.18), (.92, 0)], t)
            tour = M.courbe([(0, 0), (.20, 0)], t) if t < .20 else 360 * (1 - (1 - min((t - .20) / .46, 1)) ** 1.7); tour += M.courbe([(.64, 0), (.72, 9), (.84, -3), (.94, 0)], t)
            return M.tenir((-.03 * a, y, .10 * a), M.rot(np.array([.12, 0, -.40]) * a), M.rot(u * np.radians(tour)))
        return M.Libre(1.20, f, sons=[(0, "blackthornAttenteA")], note="ATTENTE A (1,2 s) : d'un coup de poignet, la lame fait un tour complet dans la paume (0,20 à 0,66) et retombe.")
    mettre("attenteBlackthornA", attente_a)
    # ------------------------------------------------------------------ attente B : le pouce essaie les dents
    CRANS = (.40, .52, .64, .76)
    def attente_b():
        u = M.R0[:, 0]
        def f(t):
            a = M.courbe([(0, 0), (.30, 1), (.90, 1), (1.18, 0)], t); g = sum(M.courbe([(c, 0), (c + .035, 1)], t) for c in CRANS) * .045; g *= 1 - M.courbe([(.90, 0), (1.06, 1)], t)
            k = sum(np.exp(-(t - c) / .022) * np.sin((t - c) * 75) if t > c else 0 for c in CRANS)
            return M.tenir(np.array([-.16, .20, .30]) * a + np.array([0, .012, 0]) * k, M.rot(np.array([.04, .10, -.26]) * a + np.array([0, 0, .05]) * k) @ M.rot(u * np.radians(40) * a), None, g)
        return M.Libre(1.30, f, sons=[(0, "blackthornAttenteB")], note="ATTENTE B (1,3 s) : la main tourne les dents vers l'oeil ; quatre crans, le pouce passe d'une dent à l'autre (0,40 à 0,80) ; retour.")
    mettre("attenteBlackthornB", attente_b); D_CRANS[:] = CRANS
    # ------------------------------------------------------------------ les deux coups, à la vitesse de la référence
    def coup1(duree=0.78, **p):
        return R(duree, "coup1", 870, 932, temps=[(0, 868), (.20, 880), (.24, 884), (.40, 912), (.46, 918), (.62, 930), (.78, 934)], tenu=[(0, 1)], repos=[(0, 0), (914, 0), (930, 1)], k=(.9, .9, 1.0), coup=True,
            **{**dict(vers=[(0, 430, -150), (.033, 110, 0), (.15, 110, 0), (.20, 30, 0), (.25, 0, 260), (.38, 0, 260), (.46, 0, 0)]), **p})
    GAUCHE = [(0, 0), (.03, BAS), (.46, BAS), (.52, -1.3), (.58, -.55), (.64, -.15), (.70, 0), (.78, 0)]
    mettre("coupBlackthorn1", lambda: coup1(fondu=.001, sons=[(.03, "blackthornSwish1")], gauche=GAUCHE,
        note="COUP 1 : coupe franche ; la lame entre en haut à droite, le fil devant, traverse le centre à 0,10 s et sort en bas à gauche (0,19) ; elle revient par le bas."))
    mettre("coupBlackthorn2", lambda: R(0.78, "coup2", 1014, 1072, temps=[(0, 1010), (.067, 1014), (.133, 1018), (.20, 1023), (.25, 1028), (.38, 1037), (.42, 1044), (.50, 1057), (.66, 1070), (.78, 1076)], tenu=[(0, 1)], repos=[(0, 0), (1050, 0), (1070, 1)], k=(.9, .9, 1.0), coup=True, fondu=.001,
        vers=[(0, -200, 260), (.05, 0, 0), (.13, 150, -10), (.28, 150, -10), (.36, 60, 0), (.40, 0, 240), (.48, 0, 240), (.535, 0, 0)], zoom=[(1010, .76), (1037, .76), (1060, 1)], incline=[(0, 0, 0, 0), (.06, 0, 0, 0), (.13, 10, 0, 0), (.26, 10, 0, 0), (.36, 0, 0, 0)], avance=[(0, .32), (.36, .32), (.42, 0)], visse=False, sons=[(.05, "blackthornSwish2")], gauche=GAUCHE,
        note="COUP 2 : coupe franche ; la pointe surgit en bas à gauche, le poing pousse droit devant (0,13), reste planté (0,25), sort en bas à droite (0,37) ;\nla pointe revient la première, par le bas."))
    # ------------------------------------------------------------------ la coupe après un kill : le coup 1, puis la fin de la sortie (la lame jaillit)
    def coupe():
        A = coup1(0.80); B = R(0.46, "sortie", 155, 248, temps=[(0, 161), (.17, 171), (.33, 184), (.40, 191), (.46, 198)], tenu=[(0, 0), (168, 0), (176, 1)], repos=[(0, 0), (176, 0), (192, 1)], pris=[(0, 1), (168, 1)], vers=[(0, 0, 260), (.07, 0, 0)], zoom=[(0, .72), (178, .72), (195, 1)], fin=(.38, .46), tenue=.03)
        return M.Suite(0.80, [(A, 0, 0, .24), (B, .32, .33, .80)], coup=True, visse=False, fondu=.001, brasFin=(.24, .31), sons=[(.03, "blackthornSwish1"), (.34, "blackthornCoupe")], gauche=GAUCHE[:-1] + [(.80, 0)],
            note="COUPE (après un kill) : le même passage que le coup 1, puis le couteau remonte manche en l'air, la paume se retourne et la lame jaillit (0,49).")
    mettre("coupeBlackthorn", coupe)
    return D
D_CRANS = []
def contacts(M, D):
    """les instants forts, pour l'atelier des sons. Secondes depuis le début du geste (ou depuis le clic pour un coup)"""
    s, i = D["sortieBlackthorn"].T, D["inspectionBlackthorn"].T; f = lambda T, n: round(float(T.inverse(n)), 3); vu = lambda n: f(i, n - 231)
    return {"_": "Écrit par gestes.py. [nature, instant, force] ; air : le sommet du souffle ; tour : [début, fin, force] ; CALE : le couteau bloqué dans le poing. Lame d'acier épaisse, manche en micarta : des sons secs et lourds, aucun tintement fin.",
        "GESTES": {
            "KT_Sortie": [["air", f(s, 158), .6], ["paume", f(s, 166), .5], ["air", f(s, 171), 1.0], ["lame", f(s, 172), 1.0], ["CALE", f(s, 177), 1.0], ["pose", .60, .35]],
            "KT_Inspect": [["air", f(i, 270), .8], ["tour", f(i, 268), f(i, 283), .9], ["paume", f(i, 292), .5], ["CALE", f(i, 302), .9], ["pose", f(i, 338), .5], ["glisse", f(i, 404), f(i, 448), .4], ["fil", f(i, 440), .7], ["paume", vu(724), .4], ["tour", vu(733), vu(750), 1.0], ["air", vu(744), .9], ["CALE", vu(754), 1.0], ["pose", 2.90, .35]],
            "KT_Attente_A": [["poignet", .18, .5], ["tour", .20, .66, .9], ["CALE", .68, .9]], "KT_Attente_B": [["pose", .28, .3], *[["dent", c, round(.6 + .1 * k, 2)] for k, c in enumerate(D_CRANS)], ["pose", 1.12, .3]],
            "KT_Coupe": [["air", .05, .5], ["air", .16, 1.0], ["lame", .17, 1.0], ["CALE", .26, 1.0]]},
        "DUREES": {"KT_Sortie": .67, "KT_Inspect": 3.0, "KT_Attente_A": 1.2, "KT_Attente_B": 1.3, "KT_Coupe": .46},
        "SWISH": {"KT_Swish_1": "lancé à 0,03 s ; la lame entre en haut à droite à 0,02 s, traverse le centre à 0,10 s, sort à gauche à 0,17 s : souffle court et lourd, sommet 0,06 s après le début du fichier",
            "KT_Swish_2": "lancé à 0,05 s ; coup d'estoc : la pointe surgit à 0,04 s, le poing s'arrête à 0,13 s (sommet 0,06 s après le début du fichier, puis un arrêt sec à 0,08 s)", "KT_Coupe": "lancé à 0,34 s après le clic, par-dessus la fin de KT_Swish_1 : la lame jaillit à 0,50 s, se cale à 0,60 s"},
        "KILLS": {"_": "KT_Kill_1 à KT_Kill_5 : la meule. Lancés au kill ; pendant une coupe, les étincelles courent de 0,46 s à 0,46 + durée. Sinon tout de suite", "etincelles": {"1": .24, "2": .30, "3": .37, "4": .45, "5": .55}, "forge": "à 5 : le biseau rougit pendant 1,0 s dès le début des étincelles"}}
