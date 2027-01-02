"""ANDROMEDA v3 : les figures, À LA VRAIE VITESSE (lu par gestes.py). Les numéros sont les images du relevé, pris sur la partie RALENTIE de la référence ;
minutage.py l'a recalée image par image sur la partie à vraie vitesse : le ralenti est à 35 %, donc UNE SECONDE RÉELLE = 85,7 images du relevé. Tout est écrit en images, les
instants en découlent (a = l'instant d'une image)."""
import numpy as np
VRAI = 30 / .35                                                  # images du relevé par seconde de jeu, à la vitesse de la référence
BAS = -2.35                                                      # main gauche sortie par le bas de l'écran
def reel(a, b, t0=0.0, v=1.0): return [(float(t0 + (f - a) / VRAI / v), float(f)) for f in np.linspace(a, b, 2 + int((b - a) // 12))]      # de l'image a à l'image b, v fois la vitesse de la référence
def tous(M, noms=None):
    R, D = M.Retranspose, {}; veut = lambda n: noms is None or n in noms
    def mettre(nom, f):
        if veut(nom): D[nom] = f()
    def quand(temps): T = M.Temps(temps); return lambda f: float(T.inverse(f))
    # ------------------------------------------------------------------ la sortie : images 9 à 72 (0,735 s dans la référence), un cinquième plus vive ; départ sec, calée à 0,50
    TS = [(0, 9), (.030, 13), (.155, 25), (.365, 48), (.50, 62), (.60, 72)]; s = quand(TS)
    mettre("sortieAndromeda", lambda: R(.60, "sortie", 6, 72, temps=TS, tenu=[(0, 0), (37, 0), (46, 1)], repos=[(0, 0), (40, 0), (58, 1)], fin=(s(52), s(63)), tenue=.02, poignet=.3, ferme=[(s(35.5), s(54))],
        note="SORTIE (0,60 s, on frappe dès 0,16 s) : la main jaillit du bas à droite, le karambit pend à l'index ; il part derrière, passe par-dessus (lame en haut à 0,16),\nretombe vers l'oeil : un tour complet autour du doigt en 0,36 s ; il se couche derrière le poignet et se cale à 0,50.",
        sons=[(0, "andromedaSortie")], etoiles=[(s(15), s(50))], gauche=[(0, BAS), (.10, BAS), (.19, BAS), (.25, -1.7), (.31, -.85), (.37, -.3), (.43, 0), (.52, 0), (.60, 0)]))
    # ------------------------------------------------------------------ l'inspection : images 10 à 291, d'un bout à l'autre à la vitesse de la référence (la pose y a déjà été coupée : 2,5 s -> 1,2 s)
    TI = [*reel(10, 291), (3.30, 291.5)]; i = quand(TI)
    VERS = [(9, 0, 0), (38, 0, 0), (48.5, -45, 5), (61.5, -45, -15), (69, -10, -75), (80, -10, -85), (102, -5, -55), (217, 0, -55), (227.6, 0, -75), (240, 0, -15), (251.5, 0, 0), (258.7, 0, -35), (263, 0, -35), (270.5, 0, 0)]
    def inspection(T=TI, duree=3.30, **p):
        q = quand(T); return R(duree, "inspection", 9, 291, temps=T, tenu=[(0, 1), (15, 1), (26, 0), (257, 0), (267, 1)], repos=[(0, 1), (9, 1), (26, 0), (262, 0), (284, 1)],
            zoom=[(0, 1), (14, 1), (34, 1.08), (46, 1.28), (78, 1.28), (108, .96), (206, .96), (226, 1.12), (258, 1.12), (286, 1)], vers=[(q(f) if f > T[0][1] else 0, x, y) for f, x, y in VERS if f <= T[-1][1]], **p)
    mettre("inspectionAndromeda", lambda: inspection(ferme=[(i(11.3), i(27)), (i(258.7), i(275))],
        note="INSPECTION (3,3 s, la vitesse de la référence) : la main plonge et s'ouvre, paume en l'air ; le karambit claque un tour autour du doigt (0,29 à 0,62) et tombe dans\nla paume ; elle le montre (0,9 à 2,2) ; la main se retourne, second tour (2,6 à 2,9), il se cale (3,06).",
        sons=[(0, "andromedaInspect")], etoiles=[(i(35), i(64)), (i(230), i(262))], scintille=[(1.10, 1), (1.32, 2), (1.54, 3), (1.76, 4)],
        gauche=[(0, 0), (.05, -.35), (.10, -1.2), (.15, -2.1), (.20, BAS), (.30, BAS), (1.0, BAS), (2.0, BAS), (i(256), BAS), (i(261), -2.1), (i(266), -1.35), (i(271), -.7), (i(276), -.25), (i(281), -.05), (i(286), 0), (3.30, 0)]))
    # ------------------------------------------------------------------ attente A : un vrai tour autour du doigt, vif (le début et le second tour de l'inspection, sans la paume)
    def attente_a():
        g = inspection(); d = .26 - i(232)
        return M.Suite(1.30, [(g, 0, 0, i(25)), (g, d, .26, 1.30)], ferme=[(i(11.3), i(27)), (d + i(258.7), d + i(275))], sons=[(0, "andromedaAttenteA")], etoiles=[(d + i(233), d + i(262))], scintille=[(.98, 1), (1.05, 3)],
            note="ATTENTE A (1,3 s) : la main s'ouvre d'un coup, le karambit claque un tour autour du doigt (0,28 à 0,60) et se cale (0,75) ; un reflet, c'est fini.")
    mettre("attenteAndromedaA", attente_a)
    # ------------------------------------------------------------------ attente B : un roulé du poignet
    def attente_b():
        E = M.S.unit(np.array(M.BRAS["vers"], float))            # l'axe de l'avant-bras (vers le coude)
        def f(t):
            a = M.courbe([(0, 0), (.10, -26), (.33, 78), (.43, 66), (.62, 72), (.80, 64), (1.02, -12), (1.14, 4), (1.25, 0)], t); u = M.courbe([(0, 0), (.10, -.25), (.33, 1.08), (.43, 1), (.80, 1), (1.02, -.10), (1.14, 0)], t)
            W = M.rot(E * np.radians(a)) @ M.rot(np.array([.16, .10, 0]) * u); P = M.P0 + np.array([-.12, .20, -.28]) * u; R_ = W @ M.R0; return P - R_ @ M.RHO0, R_, P, W
        return M.Libre(1.50, f, note="ATTENTE B (1,5 s) : un roulé du poignet ; un petit élan à l'envers, le karambit bascule d'un trait (0,10 à 0,33), la galaxie en pleine lumière, et il revient claquer\nà sa place (1,02).",
            sons=[(0, "andromedaAttenteB")], etoiles=[(.12, .36), (.82, 1.03)], scintille=[(.46, 3), (.54, 4), (.62, 2)])
    mettre("attenteAndromedaB", attente_b)
    # ------------------------------------------------------------------ les deux coups. Dans la référence (ralenti ôté) : 0,14 à 0,16 s pour traverser l'écran ; ils partent à l'image du clic
    T1 = [(0, 10), (.085, 17.7), (.150, 24), (.36, 52), (.64, 78), (.78, 78.01)]; c = quand(T1)
    def coup1(T=T1, duree=.78, vers=None, **p): return R(duree, "coup1", 9, 78, temps=T, tenu=[(0, 1)], repos=[(0, 0), (54, 0), (74, 1)], k=(.9, .85, 1.0), zoom=[(0, .88), (24, .88), (60, 1)], coup=True, vers=vers, **p)
    mettre("coupAndromeda1", lambda: coup1(fondu=.001, vers=[(0, 0, 90), (.025, 0, 0), (c(20), 0, 0), (c(24.4), 220, 20), (c(29), 420, 260), (c(40), 320, 260), (c(47), 120, 190), (c(52), 40, 110), (c(59.5), 0, 0)], epaule=(-3.5, -5.0, -1.2, .155, .20), brasFin=(.42, .62),
        sons=[(.045, "andromedaSwish1")], gauche=[(0, 0), (.03, BAS), (.32, BAS), (.38, -1.3), (.44, -.55), (.50, -.15), (.56, 0), (.78, 0)],
        note="COUP 1 : le troisième geste. Coupe franche : la main est déjà en bas à gauche, paume en l'air, lame devant ; elle traverse l'écran en 0,13 s (la lame au centre\nà 0,09 s), sort à droite, et revient par le bas, à sa place à 0,62 s."))
    T2 = [(0, 7), (.055, 13), (.140, 20), (.160, 22), (.205, 26), (.29, 36), (.40, 62), (.66, 96), (.78, 99)]; e = quand(T2)
    mettre("coupAndromeda2", lambda: R(.78, "coup2", 7, 99, temps=T2, tenu=[(0, 1)], repos=[(0, 1), (7, 1), (16, 0), (74, 0), (92, 1)], k=(.9, .85, 1.0),
        vers=[(0, 0, 0), (e(12.4), 0, 0), (e(20), -140, 0), (e(22.7), -140, 0), (e(28.8), 0, 0)], coup=True, fondu=.05, brasFin=(.44, .66), sons=[(.100, "andromedaSwish2")],
        gauche=[(0, 0), (.03, BAS), (.34, BAS), (.39, -1.9), (.44, -1.2), (.49, -.45), (.54, -.05), (.58, 0), (.78, 0)],
        note="COUP 2 : le quatrième geste. La main plonge, puis monte d'un trait, poing fermé, la lame dessous ; elle traverse le centre à 0,15 s, sort par le haut,\nredescend aussitôt et se recouche."))
    # ------------------------------------------------------------------ la coupe après un kill : le coup 1, puis le karambit revient en finissant un tour
    def coupe():
        A = coup1([(0, 9), (.085, 10.5), (.12, 13), (.235, 24), (.44, 52), (.72, 78)], vers=[(0, 0, 150), (.085, 0, 0)], brasFin=(.44, .64)); TB = [(0, 24), (.105, 36), (.17, 44), (.255, 54), (.315, 62), (.37, 72)]
        B = R(.37, "sortie", 22, 72, temps=TB, vers=[(0, 20, 0), (.15, 20, 0), (.24, 0, 0)], tenu=[(0, 0), (37, 0), (46, 1)], repos=[(0, 0), (40, 0), (58, 1)], fin=(.24, .32), tenue=.02, poignet=.3, ancre="fin"); d = .325
        return M.Suite(.80, [(A, 0, 0, .235), (B, d, .345, .80)], coup=True, visse=False, ferme=[(.225, .36), (d + .10, d + .26)], epaule=(-3.5, -5.0, -1.2, .19, .24), fondu=.09, entreeBas=dict(seuilX=-4, y=-4.2, t1=.045, t2=.075, fin=.13), brasFin=(.46, .66),
            sons=[(.130, "andromedaSwish1"), (.285, "andromedaTour")], etoiles=[(.345, .58)],
            note="COUPE (après un kill) : le même balayage de gauche à droite en 0,12 s (la lame au centre vers 0,17 s), puis le karambit revient en finissant un tour autour du doigt\n(0,34 à 0,58) et se cale à 0,62.")
    mettre("coupeAndromeda", coupe)
    return D
def contacts(M, D):
    """les instants forts, dans les mots de l'atelier des sons (les mêmes que la v2 : audio/skins_v2/andromeda/andromeda_sons.py : GESTES, DUREES, INSTANTS)"""
    f = lambda n: (lambda k, d=0.0: round(d + float(D[n].T.inverse(k)), 3)); s, i, c, e = f("sortieAndromeda"), f("inspectionAndromeda"), f("coupAndromeda1"), f("coupAndromeda2"); d = .26 - float(D["inspectionAndromeda"].T.inverse(232)); a = lambda k: i(k, d)
    return {"_": "Écrit par gestes.py (karambit v3, à la vraie vitesse). Secondes depuis le début du geste. tour / lent : début, fin, force ; air : sommet, force ; le reste : instant, force.",
        "GESTES": {"KA_Sortie": [["air", .03, .8], ["tour", s(13), s(48), 1.5], ["CALE", .50, 1.1], ["etoile", .56, .8]],
            "KA_Inspect": [["air", i(16), .7], ["air", i(31), .8], ["tour", i(35), i(63), 1.35], ["cale", i(67)], ["pose", i(84)], ["etoile", 1.10, .6], ["etoile", 1.32, .6], ["etoile", 1.54, .6], ["etoile", 1.76, .6], ["air", i(220), .8], ["tour", i(234), i(260), 1.5], ["CALE", i(272), 1.1], ["etoile", 3.17, .8]],
            "KA_Attente_A": [["air", .08, .8], ["tour", a(234), a(260), 1.3], ["CALE", a(272)], ["etoile", .98], ["etoile", 1.05]],
            "KA_Attente_B": [["air", .22, 1.0], ["cale", .33, .8], ["etoile", .46], ["etoile", .54], ["etoile", .62], ["air", .91, .9], ["CALE", 1.02]]},
        "DUREES": {"KA_Sortie": .60, "KA_Inspect": 3.30, "KA_Attente_A": 1.30, "KA_Attente_B": 1.50},
        "COUPS": {"coupAndromeda1": {"son": "KA_Swish_1", "lance": .045, "lame_au_centre": c(17.7), "traversee": [c(11), c(23)]}, "coupAndromeda2": {"son": "KA_Swish_2", "lance": .100, "lame_au_centre": .15, "traversee": [e(16), e(26)]},
            "coupeAndromeda": {"son": "KA_Swish_1", "lance": .130, "lame_au_centre": .175, "traversee": [.115, .235], "puis": "KA_Tour", "lance_tour": .285, "tour": [.335, .575], "cale": .635}},
        "SWISH": "KA_Swish_1 et 2 : le souffle doit être au sommet 0,045 s après le début du fichier (inchangé) et PLUS COURT qu'en v2 : la lame ne met que 0,12 à 0,14 s à traverser l'écran ; KA_Tour : tour de 0,05 à 0,29 s après le début du fichier, cale à 0,35 s"}
