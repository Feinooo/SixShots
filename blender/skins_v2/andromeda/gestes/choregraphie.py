"""ANDROMEDA : les figures (lu par gestes.py). Les instants sont en secondes de jeu, les numéros sont les images de la référence (30 par seconde, releve/)."""
import numpy as np
BAS = -2.35                                                      # main gauche sortie par le bas de l'écran
def tous(M, noms=None):
    R, D = M.Retranspose, {}; veut = lambda n: noms is None or n in noms
    def mettre(nom, f):
        if veut(nom): D[nom] = f()
    # ------------------------------------------------------------------ la sortie : images 7 à 72 ; tout est à sa place à 0,60 s
    mettre("sortieAndromeda", lambda: R(0.85, "sortie", 6, 72, temps=[(0, 7), (.085, 14), (.205, 24), (.345, 36), (.42, 44), (.52, 54), (.60, 62), (.85, 72)],
        tenu=[(0, 0), (37, 0), (46, 1)], repos=[(0, 0), (40, 0), (58, 1)], fin=(.50, .60), tenue=.02, poignet=.3, ferme=[(.34, .52)],
        note="SORTIE (0,85 s, on frappe dès 0,16 s) : la main monte du bas à droite, le karambit pend à l'index ; il part derrière, passe par-dessus, retombe vers\nl'oeil (un tour complet autour du doigt), se couche derrière le poignet et se cale (0,52). Main au repos à 0,60 s.",
        sons=[(0, "andromedaSortie")], etoiles=[(.10, .48)], gauche=[(0, BAS), (.15, BAS), (.28, BAS), (.36, -1.7), (.44, -.85), (.52, -.3), (.60, 0), (.72, 0), (.85, 0)]))
    # ------------------------------------------------------------------ l'inspection : images 9 à 291 ; la pose tenue (90 à 210, quatre secondes) est resserrée
    inspection = lambda **p: R(6.45, "inspection", 9, 291, temps=[(0, 9), (.45, 22), (1.3, 47), (2.45, 84), (3.05, 120), (3.70, 205), (4.3, 226), (5.1, 250), (5.75, 269), (6.45, 291)],
        tenu=[(0, 1), (15, 1), (26, 0), (257, 0), (267, 1)], repos=[(0, 1), (9, 1), (26, 0), (262, 0), (284, 1)], zoom=[(0, 1), (14, 1), (34, 1.08), (46, 1.28), (78, 1.28), (108, .96), (206, .96), (226, 1.12), (258, 1.12), (286, 1)],
        vers=[(0, 0, 0), (1.0, 0, 0), (1.35, -45, 5), (1.8, -45, -15), (2.05, -10, -75), (2.35, -10, -85), (2.8, -5, -55), (4.0, 0, -55), (4.35, 0, -75), (4.75, 0, -15), (5.15, 0, 0), (5.4, 0, -35), (5.55, 0, -35), (5.8, 0, 0)], **p)
    mettre("inspectionAndromeda", lambda: inspection(ferme=[(.08, .62), (5.40, 5.95)],
        note="INSPECTION (6,45 s) : la main plonge et s'ouvre, paume en l'air ; le karambit fait un tour autour du doigt (1,0 à 1,9) et se couche dans la paume ; elle\nle montre (2,4 à 3,8) ; la main se retourne, second tour (4,5 à 5,5), il se cale (5,9).",
        sons=[(0, "andromedaInspect")], etoiles=[(.95, 1.90), (4.45, 5.50)], scintille=[(2.55, 1), (2.85, 2), (3.15, 3), (3.45, 4)],
        gauche=[(0, 0), (.13, -.35), (.26, -1.2), (.39, -2.1), (.52, BAS), (.65, BAS), (1.5, BAS), (2.5, BAS), (3.5, BAS), (4.5, BAS), (5.4, BAS), (5.53, -2.1), (5.66, -1.45), (5.79, -.9), (5.92, -.5), (6.05, -.22), (6.18, -.07), (6.31, 0), (6.45, 0)]))
    # ------------------------------------------------------------------ attente A : la planète fait le tour de l'anneau pendant que le couteau s'incline
    def attente_a():
        d = 2.30
        def f(t):
            a = M.courbe([(0, 0), (.45, 1), (1.65, 1), (2.15, 0)], t); b = M.courbe([(0, 0), (.6, 1), (1.3, .1), (1.9, 0)], t)
            W = M.rot(np.array([.08, -.24, .15]) * a + np.array([0, .05, .05]) * b); return M.G0 + np.array([-.02, .10, .16]) * a + np.array([0, .03, 0]) * b, W @ M.R0, None, W
        return M.Libre(d, f, note="ATTENTE A (2,3 s) : la main incline le couteau, l'anneau se présente ; la planète en fait deux fois le tour et se pose.",
            sons=[(0, "andromedaAttenteA")], pieces={"Planete": [(.25, 0, "lent"), (.60, 120, "lin"), (1.25, 585, "vif"), (1.85, 720, "lin")]})
    mettre("attenteAndromedaA", attente_a)
    # ------------------------------------------------------------------ attente B : un tour lent autour du doigt, puis les étoiles du manche scintillent
    def attente_b():
        g = inspection(); L = lambda f: g.T.inverse(f)
        # (le début et la fin de l'inspection, sans la paume : de l'image 27 à l'image 232, le couteau pend pareil)
        return M.Suite(3.00, [(g, 0, 0, L(26)), (g, 1.00 - L(232), 1.00, 3.00)], note="ATTENTE B (3 s) : la main plonge et s'ouvre, le karambit fait un tour tranquille autour du doigt et se recouche ; quatre étoiles scintillent\nl'une après l'autre, de l'anneau à la lame.",
            ferme=[(.08, .62), (1.0 + 5.40 - L(232), 1.0 + 5.95 - L(232))], sons=[(0, "andromedaAttenteB")], etoiles=[(1.05, 2.0)], scintille=[(2.42, 1), (2.53, 2), (2.64, 3), (2.75, 4)])
    mettre("attenteAndromedaB", attente_b)
    # ------------------------------------------------------------------ les deux coups (au ralenti environ deux fois dans la référence)
    def coup1(duree=0.78, temps=((0, 10), (.21, 24), (.50, 52), (.78, 78)), **p): return R(duree, "coup1", 9, 78, temps=temps, tenu=[(0, 1)], repos=[(0, 0), (54, 0), (74, 1)], k=(.9, .85, 1.0), zoom=[(0, .88), (24, .88), (60, 1)], coup=True, **p)
    mettre("coupAndromeda1", lambda: coup1(fondu=.001, vers=[(0, 0, 150), (.045, 0, 0), (.155, 0, 0), (.215, 220, 0), (.27, 380, 0), (.38, 380, 60), (.45, 160, 150), (.50, 60, 110), (.58, 0, 0)], epaule=(-3.5, -5.0, -1.2, .20, .26), sons=[(.08, "andromedaSwish1")], gauche=[(0, 0), (.03, BAS), (.46, BAS), (.52, -1.3), (.58, -.55), (.64, -.15), (.70, 0), (.78, 0)],
        note="COUP 1 : le troisième geste. Coupe franche : la main est déjà en bas à gauche, paume en l'air, lame devant ; elle traverse l'écran (la lame au centre\nà 0,12 s), sort à droite, et revient par le bas."))
    mettre("coupAndromeda2", lambda: R(0.78, "coup2", 7, 99, temps=[(0, 7), (.055, 13), (.115, 20), (.14, 22), (.20, 26), (.34, 36), (.48, 45), (.60, 66), (.78, 99)], tenu=[(0, 1)], repos=[(0, 1), (7, 1), (16, 0), (74, 0), (92, 1)],
        k=(.9, .85, 1.0), vers=[(0, 0, 0), (.05, 0, 0), (.115, -140, 0), (.15, -140, 0), (.24, 0, 0)], coup=True, fondu=.05, sons=[(.095, "andromedaSwish2")],
        gauche=[(0, 0), (.03, BAS), (.46, BAS), (.50, -1.9), (.54, -1.2), (.58, -.45), (.62, -.05), (.66, 0), (.78, 0)],
        note="COUP 2 : le quatrième geste. La main plonge, puis monte d'un trait, poing fermé, la lame dessous ; elle traverse le centre à 0,13 s, reste en haut,\nredescend et se recouche."))
    # ------------------------------------------------------------------ la coupe après un kill : le coup 1, puis le karambit revient en finissant un tour
    def coupe():
        A = coup1(0.78, ((0, 9), (.085, 10.5), (.13, 13), (.30, 24), (.52, 52), (.78, 78)), vers=[(0, 0, 150), (.085, 0, 0)]); B = R(0.40, "sortie", 22, 72, temps=[(0, 24), (.14, 36), (.215, 44), (.315, 54), (.36, 62), (.40, 72)], vers=[(0, 20, 0), (.2, 20, 0), (.3, 0, 0)], tenu=[(0, 0), (37, 0), (46, 1)], repos=[(0, 0), (40, 0), (58, 1)], fin=(.28, .38), tenue=.02, poignet=.3, ancre="fin")
        return M.Suite(0.80, [(A, 0, 0, .30), (B, .41, .43, .80)], coup=True, visse=False, ferme=[(.29, .47), (.53, .73)], epaule=(-3.5, -5.0, -1.2, .24, .30), fondu=.09, entreeBas=dict(seuilX=-4, y=-4.2, t1=.045, t2=.075, fin=.14), sons=[(.165, "andromedaSwish1"), (.38, "andromedaTour")], etoiles=[(.43, .72)],
            note="COUPE (après un kill) : le même balayage de gauche à droite (la lame au centre vers 0,18 s), puis le karambit revient en finissant un tour autour du doigt.")
    mettre("coupeAndromeda", coupe)
    return D
def contacts(M, D):
    """les instants forts, dans les mots de l'atelier des sons (audio/skins_v2/andromeda/andromeda_sons.py : GESTES, DUREES, INSTANTS)"""
    s, i, b = D["sortieAndromeda"].T, D["inspectionAndromeda"].T, D["attenteAndromedaB"]; f = lambda T, n: round(float(T.inverse(n)), 3); d = f(i, 232) - 1.0; b = lambda n: round(f(i, n) - d, 3)
    return {"_": "Écrit par gestes.py. Secondes depuis le début du geste. tour / lent : début, fin, force ; air : sommet, force ; le reste : instant, force.",
        "GESTES": {"KA_Sortie": [["air", .05, .6], ["tour", f(s, 15), f(s, 41), 1.35], ["CALE", f(s, 53)], ["etoile", .62]],
            "KA_Inspect": [["air", f(i, 16), .5], ["air", f(i, 31), .7], ["tour", f(i, 35), f(i, 63), 1.2], ["cale", f(i, 67)], ["pose", f(i, 84)], ["etoile", 2.55, .6], ["etoile", 2.85, .6], ["etoile", 3.15, .6], ["etoile", 3.45, .6], ["air", f(i, 220), .6], ["tour", f(i, 234), f(i, 260), 1.35], ["CALE", f(i, 272)], ["etoile", 6.05]],
            "KA_Attente_A": [["planete", .55, .75], ["planete", .95, .9], ["planete", 1.50]],
            "KA_Attente_B": [["air", .40, .5], ["lent", b(234), b(260), 1.0], ["or", b(272)], ["etoile", 2.42, 3.1], ["etoile", 2.53, 2.85], ["etoile", 2.64, 2.6], ["etoile", 2.75, 2.35]]},
        "DUREES": {"KA_Sortie": .85, "KA_Inspect": 6.45, "KA_Attente_A": 2.30, "KA_Attente_B": 3.00},
        "SWISH": {"KA_Swish_1": "lancé à 0,080 s ; la lame traverse le centre à 0,125 s (souffle au sommet 0,045 s après le début du fichier)", "KA_Swish_2": "lancé à 0,095 s ; la lame traverse le centre à 0,14 s, de bas en haut",
            "coupe": "KA_Swish_1 lancé à 0,165 s (lame au centre à 0,21 s), puis KA_Tour lancé à 0,38 s : le karambit finit un tour de 0,43 à 0,70 s et se cale à 0,76 s"}}
