"""LES GESTES du LAST TRAIN (données) : lu par gestes.py, qui écrit AnimsLastTrain.lua et contacts.json. Temps en secondes.
P = Paume, T = Roulis, R = roues : voir gestes.py. main = (t, x droite, y haut, z vers l'œil [studs], tangage [+ : le dos vient vers l'œil], lacet [+ : la pointe
vient vers l'œil], roulis [+ : la pointe descend] [radians]). vapeur = (t, taille 1 petite, 2 moyenne, 3 grosse)."""
import json, os, re
from gestes import mvt, rebond, piste, Geste

def sortie():
    T = 0.85
    return Geste(T, calme=(.50, .60),
        P=[(0, -40, "doux"), (.13, -52)] + mvt(.13, -52, .36, 7, 1.0) + rebond(.36, 7, -4, .20, 0),
        R=[(0, 0), (.16, 0, "vif"), (.62, 360)],
        main=[(0, .60, -1.85, .20, .10, 0, 0), (.15, .54, -.62, .10, .05, 0, -.04), (.25, .40, -.42, .04, .02, 0, -.04), (.36, .01, .03, 0, 0, 0, 0), (.415, -.02, -.12, .02, 0, 0, .01), (.57, 0, 0, 0, 0, 0, 0), (T, 0, 0, 0, 0, 0, 0)],
        sons=[(0, "lastTrainSortie")], vapeur=[(.38, 2)], fichier="LT_Sortie",
        contacts=[(.04, "cuir et metal"), (.20, "grincement"), (.36, "CHOC"), (.38, "bouffee"), (.62, "cliquet (les roues s'arretent)")],
        note="""SORTIE (0,85 s, on frappe dès 0,16 s), « le levier d'aiguillage » : la main monte, pointe en l'air ; la lame bascule de tout son poids et tape
(0,36), la main s'enfonce, un rebond ; les roues font un tour et s'arrêtent (0,62).""")

def inspection():
    T = 2.60; tch = [.50, .78, 1.00, 1.16]; fin = [.76, .98, 1.15, 1.30]
    R = [(0, 0), (.50, 0)]
    for i, (a, b) in enumerate(zip(tch, fin)): R += [(a, 180 * i, "vif" if i < 3 else "lin"), (b, 180 * (i + 1))]
    R += [(2.05, 720, "vif"), (2.42, 810)]
    P = mvt(0, 0, .16, 4, .5, .5) + mvt(.16, 4, .43, -8, .5, .5); base = -8                    # (il pèse avant de monter)
    for a, b, n in zip(tch, fin, (4, 4.5, 5, 6)):                                             # à chaque bouffée : le nez se lève d'un coup, puis retombe
        P += [(a, base)] + mvt(a, base, a + (b - a) * .3, base - n, .2, .8) + (mvt(a + (b - a) * .3, base - n, b, base, .6, .3) if b < 1.3 else [])
    P += mvt(1.205, base - 6, 1.30, -1, .7) + rebond(1.30, -1, -5, .15, -7)
    P += mvt(1.46, -7, 1.56, -3, .5, .5) + mvt(1.56, -3, 1.86, -25, .4, .6) + mvt(1.86, -25, 2.05, 7, 1.0) + rebond(2.05, 7, -4, .24, 0)
    X0, Y0, Z0, RX, RY = .42, .43, 1.15, .58, .24                                            # de trois quarts : le rail sur le dessus, l'avant de la machine, le poing derrière
    M = [(0, 0, 0, 0, 0, 0, 0), (.13, .03, -.10, .06, .02, 0, 0), (.42, X0, Y0, Z0, RX, RY, 0)]
    for a, b, d, y in zip(tch, fin, (.14, .17, .21, .26), (0, .01, .02, .03)):                # il pousse vers la pointe, puis la main le retient
        M += [(a, X0 + .02, Y0 + y, Z0, RX, RY, 0), (a + (b - a) * .32, X0 - d, Y0 + y + .03, Z0 + .02, RX, RY, 0)]
    M += [(1.31, X0 - .40, Y0 + .04, Z0 + .02, RX - .04, RY, .02), (1.46, X0 + .02, Y0, Z0, RX - .10, RY, 0), (1.57, X0 + .05, Y0 - .06, Z0 - .08, .26, .10, 0),
          (1.80, X0 + .04, Y0 - .06, Z0 - .20, -.06, 0, 0), (1.88, X0 + .02, Y0 - .04, Z0 - .28, -.08, 0, 0), (2.05, .02, .03, .04, 0, 0, 0), (2.11, -.02, -.15, .02, 0, 0, .012), (2.33, 0, 0, 0, 0, 0, 0), (T, 0, 0, 0, 0, 0, 0)]
    return Geste(T, calme=(2.40, 2.58), hz=3.6, P=P, R=R, main=M,
        T=[(0, 0), (1.50, 0)] + mvt(1.50, 0, 1.78, 180, .45, .55) + mvt(1.82, 180, 2.03, 360, .7, .2),
        sons=[(0, "lastTrainInspect")], vapeur=[(.50, 2), (.78, 2), (1.00, 2), (1.16, 2), (1.30, 3)], fichier="LT_Inspect",
        contacts=[(.50, "tchouf 1"), (.78, "tchouf 2"), (1.00, "tchouf 3"), (1.16, "tchouf 4"), (1.30, "frein"), (1.65, "tintement"), (2.05, "CHOC")],
        note="""INSPECTION (2,60 s), « LE DÉPART » : on approche trois kilos d'acier de l'œil, la lame se couche et montre son rail ; quatre bouffées de plus en
plus serrées, un demi-tour de roue à chaque fois (0,50 0,78 1,00 1,16), et chaque bouffée tire le couteau vers sa pointe ; le frein (1,30),
tout part en avant ; la lame se retourne, monte, retombe de tout son poids et tape (2,05) ; les roues finissent sur leur élan.""")

def attente_a():
    T = 1.40
    return Geste(T, hz=3.0,
        P=mvt(0, 0, .40, 6, .5, .5) + mvt(.40, 6, .78, -5, .5, .5) + mvt(.78, -5, 1.02, 1.5, .6, .4) + mvt(1.02, 1.5, 1.24, 0, .5, .5),
        R=mvt(0.06, 0, .46, -90, .5, .5) + mvt(.50, -90, 1.06, 0, .4, .6),
        main=[(0,) + (0,) * 6, (.36, .02, -.10, .02, 0, 0, 0), (.74, .01, .09, .03, .05, 0, 0), (1.02, 0, -.025, 0, 0, 0, 0), (1.26,) + (0,) * 6, (T,) + (0,) * 6],
        note="ATTENTE A (1,40 s) : la main soupèse le couteau ; les roues reculent d'un quart de tour, puis reviennent.")
def attente_b():
    T = 1.20; P = [(0, 0), (.40, 0, "vif")]
    for i in range(6): P.append((.415 + i * .034, (1.5 if i % 2 == 0 else -1.2) * (1 - i / 7), "doux"))
    return Geste(T, hz=5.0, P=P + [(.66, 0)],
        main=[(0,) + (0,) * 6, (.30, 0, -.03, 0, 0, 0, 0), (.44, .01, .03, .01, .02, 0, 0), (.80,) + (0,) * 6, (T,) + (0,) * 6],
        sons=[(.40, "lastTrainTchouf", .6)], vapeur=[(.40, 1)], fichier="LT_Tchouf", contacts=[(0, "bouffee")],
        note="ATTENTE B (1,20 s) : la pression s'échappe, une petite bouffée (0,40) ; la lame tremble.")

# ---- les coups : la main et les durées sont celles du Classic ; ici, seulement le couteau dans la main (moments en secondes depuis le clic)
def coup_1():
    return Geste(0.78, roule=[(0, 180), (.27, 180, "doux"), (.45, 0)],
        flip=[(0, 0), (.24, 0)] + mvt(.24, 0, .44, -26, .5, .5) + [(.55, -26)] + mvt(.55, -26, .70, 4, 1.0) + [(.70, 4, "vif"), (.735, -2, "doux"), (.78, 0)],
        sons=[(.187, "lastTrainSwish1", 1, 1)],
        note="""COUP 1 : le demi-tour (le tranchant doit mener la coupe) se fait dans l'image du clic, celle où le couteau saute de sa place au bord de
l'écran : on ne le voit jamais. Il se défait hors de l'écran. Au retour la pointe arrive haute et retombe (0,70).""")
def coup_2():
    return Geste(0.78, R=[(0, 0), (.56, 0, "vif"), (.76, 180)],
        flip=[(0, 0), (.50, 0)] + mvt(.50, 0, .56, 5, .5, .5) + mvt(.56, 5, .69, -3, .5, .5) + mvt(.69, -3, .77, 0, .5, .5),
        sons=[(.189, "lastTrainSwish2", 1, 1), (.56, "lastTrainTchouf", 1, 1)], vapeur=[(.56, 2)],
        note="COUP 2 : le tranchant, déjà en bas, mène de lui-même. Au retour, un demi-tour de roue et une bouffée (0,56).")
def coupe():
    return Geste(0.80, flip=[(0, 0), (.50, 0)] + mvt(.50, 0, .60, -8, .5, .5) + mvt(.60, -8, .72, 3, .8) + [(.72, 3, "vif"), (.76, 0)],
        note="""LA COUPE (0,30 s après le kill) : rien ne bouge pendant le trajet. Les roues tournent déjà (le coup de fouet du kill) et les bouffées du kill
sortent au retour : tout ça est dans l'état vivant (M.offsets).""")

def ecrire(G):
    g = dict(sortieLastTrain=sortie(), inspectionLastTrain=inspection(), attenteLastTrainA=attente_a(), attenteLastTrainB=attente_b())
    c = dict(coupLastTrain1=coup_1(), coupLastTrain2=coup_2(), coupeLastTrain=coupe())
    tete = open(os.path.join(G.ICI, "entete.lua"), encoding="utf-8").read().rstrip(); jeu = os.path.join(G.ICI, *[".."] * 4, "src", "ReplicatedStorage", "AnimsLastTrain.lua")
    ids = dict((n, i) for i, n in re.findall(r'"(rbxassetid://\d+)".*?-- (LT_\w+)\.wav', open(jeu, encoding="utf-8").read())) if os.path.exists(jeu) else {}   # (les sons déjà envoyés ne se perdent pas)
    tete = re.sub(r'"rbxassetid://0"(.*?-- (LT_\w+)\.wav)', lambda m: '"%s"%s' % (ids.get(m[2], "rbxassetid://0"), m[1]), tete)
    o = [tete, "", "M.GESTES = {"]
    for n, x in g.items(): o += G.geste_lua(n, x)
    for n, x in c.items(): o += G.coup_lua(n, x)
    open(os.path.join(G.ICI, "AnimsLastTrain.lua"), "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", "", "return M", ""]))
    C = {x.fichier: x.contacts for x in [*g.values(), *c.values()] if x.fichier and x.fichier != "LT_Tchouf"}
    C["LT_Swish_1"] = [(.04, "sommet (joue a 0,187 s du coup 1)")]; C["LT_Swish_2"] = [(.04, "sommet (joue a 0,189 s du coup 2)")]
    for i in (1, 2, 3): C["LT_Tchouf_%d" % i] = [(0, "bouffee (coup 2 : 0,560 s ; attente B : 0,400 s)")]
    open(os.path.join(G.ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join("  %s: %s" % (json.dumps(k), json.dumps([list(x) for x in v], ensure_ascii=False)) for k, v in C.items()) + "\n}\n")
    print("AnimsLastTrain.lua et contacts.json ecrits")
