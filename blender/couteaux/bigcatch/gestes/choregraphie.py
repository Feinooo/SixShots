"""LES GESTES du BIG CATCH (données) : lu par gestes.py, qui écrit AnimsBigCatch.lua et contacts.json. Temps en secondes.
T = Tour (degrés, + = la lame descend), D = Doigt (0 dans la paume, 1 sur le doigt), B = Bascule (0 à 1 ; sans rien : comme D)."""
import json, os, re
from gestes import mvt, rebond, piste, lancer, Geste
GAUCHE = [(0, -.63, -2.16, 0, .25, 0, .30), (.40, -.63, -2.16, 0, .25, 0, .30, "vif"), (.62, 0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0)]   # le bras gauche : celui du Classic

def sortie():
    T = 0.85
    return Geste(T, pose=.60, souplesse=60, reaction=1.5,
        T=lancer(0, -450, .40, 0, g=150) + rebond(.40, 0, 8, .07, 2),
        D=[(0, 1), (.385, 1)] + mvt(.385, 1, .49, 0, .8) + rebond(.49, 0, .06, .05),
        envie=[(0, 1.0, -2.3, .1), (.13, .55, -.45, 0), (.30, .40, -.30, 0), (.40, .14, -.06, 0), (.445, .10, -.08, 0), (.49, .02, -.02, 0), (.53, -.02, -.045, 0), (.59, 0, 0, 0), (T, 0, 0, 0)],
        libre=[(0, 1), (.08, 1), (.13, 0), (T, 0)],
        poignet=[(0, .10, .10, .15), (.20, .02, 0, .05), (.39, -.03, 0, -.05), (.435, .03, 0, .06), (.49, -.02, 0, -.01), (.53, .015, 0, .015), (.59, 0, 0, 0), (T, 0, 0, 0)],
        dur=[(0, 2.2), (.36, 2.2), (.42, 5), (.49, 6.5)], gauche=GAUCHE,
        sons=[(0, "bigCatchSortie")], fichiers=("BC_Sortie", "BC_Sortie_b"), contacts=[(.40, "arret"), (.49, "choc mat")],
        note="""SORTIE (0,85 s, on frappe dès 0,16 s) : il monte déjà lancé autour de son anneau ; la lame ralentit en passant par-dessus la main,
retombe de tout son poids et s'arrête net (0,40) ; la paume se referme (0,49).""")

def inspection():
    T = 2.20
    return Geste(T, souplesse=250, reaction=1.4,
        T=mvt(0, 0, .09, -14, .5, .5) + lancer(.09, -14, .80, 720, v0=0, g=135, frein=1.2, couple=[(.09, 1), (.58, 1), (.70, .45), (.80, .3)]) + rebond(.80, 720, 7, .06, 2) + [(.90, 720)]
          + mvt(.90, 720, .97, 734, .5, .5) + lancer(.97, 734, 1.60, 0, v0=0, g=180, frein=2, couple=[(.97, 1), (1.10, 1), (1.14, 0)]) + rebond(1.60, 0, -9, .08, 2),
        D=mvt(0, 0, .10, 1, .5, .5) + [(.735, 1)] + mvt(.735, 1, .80, 0, .7) + [(.90, 0)] + mvt(.90, 0, 1.00, 1, .5, .5) + [(1.61, 1)] + mvt(1.61, 1, 1.72, 0, .8) + rebond(1.72, 0, .06, .05),
        envie=[(0, 0, 0, 0), (.10, .58, -.42, 0), (.60, .55, -.35, 0), (.80, .12, -.06, 0), (.84, .10, -.16, 0), (.92, .10, -.03, 0), (1.05, .50, -.35, 0), (1.45, .55, -.35, 0), (1.60, .15, -.08, 0), (1.65, .12, -.16, 0), (1.72, .04, -.04, 0),
               (1.78, .02, -.06, 0), (1.93, -.05, .20, .15), (2.10, 0, -.02, 0), (T, 0, 0, 0)],
        poignet=[(0, 0, 0, 0), (.09, .05, 0, -.05), (.40, 0, 0, .03), (.80, -.05, .08, -.05), (.86, 0, .20, .03), (.92, .04, .05, .06), (1.05, 0, 0, 0), (1.60, .04, 0, .05), (1.66, -.02, 0, -.04), (1.74, 0, -.05, .02), (1.90, .06, .52, .10), (1.97, .05, .46, .06), (2.12, -.02, -.07, -.03), (T, 0, 0, 0)],
        dur=[(0, 4), (.12, 1.8), (.76, 1.8), (.81, 5), (.95, 5), (1.05, 1.8), (1.56, 1.8), (1.61, 4), (1.72, 6)],
        sons=[(0, "bigCatchInspect")], fichiers=("BC_Inspect",), contacts=[(.80, "arret"), (1.60, "arret"), (1.72, "choc mat")],
        note="""INSPECTION, « LE MOULINET » (2,20 s, une seule) : on remonte la ligne. Deux tours de plus en plus vite (la lame hésite en haut du premier),
CLAC dans la paume (0,80), les écailles brillent ; il repart à l'envers d'un coup de poignet, s'essouffle, hésite en haut du dernier tour, retombe
(1,60), la paume se referme (1,72) et la main présente le poisson, points rouges face au joueur.""")

def attente_a():
    T = 1.30
    return Geste(T, souplesse=300, reaction=1.4,
        T=[(0, 0), (.06, 0)] + mvt(.06, 0, .30, 48, .5, .5) + mvt(.30, 48, .53, 6, .5, .5) + mvt(.53, 6, .76, 44, .5, .5) + mvt(.76, 44, 1.02, 0, .5, .35) + rebond(1.02, 0, -4, .09),
        D=mvt(0, 0, .16, 1, .5, .5) + [(.94, 1)] + mvt(.94, 1, 1.07, 0, .5, .3),
        envie=[(0, 0, 0, 0), (.22, .10, .10, 0), (.45, .24, .12, 0), (.68, .10, .16, 0), (.88, .12, .08, 0), (1.10, 0, 0, 0), (T, 0, 0, 0)],
        poignet=[(0, 0, 0, 0), (.18, 0, .20, 0), (.41, 0, -.12, .02), (.64, 0, .22, 0), (.86, 0, -.07, .02), (1.10, 0, 0, 0), (T, 0, 0, 0)],
        dur=[(0, 2.5), (.9, 2.5), (1.05, 5)], fichiers=("BC_AttenteA",), sons=[(0, "bigCatchAttenteA")],
        note="ATTENTE A (1,30 s) : IL NAGE. Pendu à son anneau, il ondule deux fois sur place : la tête tourne d'abord (poignet), la queue suit (Tour).")
def attente_b():
    T = 1.50
    return Geste(T, souplesse=400, reaction=1.4,
        T=mvt(0, 0, .16, -10, .5, .5) + lancer(.16, -10, 1.18, 360, v0=0, g=70, frein=.5, couple=[(.16, 1), (.42, 1), (.56, 0)]) + rebond(1.18, 360, 7, .09, 2),
        D=mvt(0, 0, .16, 1, .5, .5) + [(1.10, 1)] + mvt(1.10, 1, 1.22, 0, .6),
        envie=[(0, 0, 0, 0), (.24, .45, -.30, 0), (.90, .45, -.30, 0), (1.18, .06, -.02, 0), (1.24, .03, -.09, 0), (1.36, 0, 0, 0), (T, 0, 0, 0)],
        poignet=[(0, 0, 0, 0), (.16, 0, 0, -.05), (.40, 0, .04, .05), (.80, 0, .06, 0), (1.14, 0, 0, -.03), (1.22, 0, .05, .03), (1.40, 0, 0, 0), (T, 0, 0, 0)],
        dur=[(0, 2.5), (1.05, 2.5), (1.2, 5)], fichiers=("BC_AttenteB",), sons=[(0, "bigCatchAttenteB")], contacts=[(1.18, "pose")],
        note="ATTENTE B (1,50 s) : LE POIDS. Un seul grand tour : on le pousse, il monte de plus en plus lentement, tient presque en équilibre tout en haut, puis tombe dans la main (1,18).")

# LES COUPS (secondes depuis le clic). La main suit la piste du Classic (le moteur). flip et roule : les angles qui gardent la griffe à moins de
# 30 pixels de la lame du Classic ET le plat face au joueur (cherchés image par image, voir le journal, décision n° 3).
# Le retour : l'anneau est passé au doigt pendant que la main est hors de l'écran ; la lame remonte par-dessus et retombe dans la paume.
def coup_1():
    return Geste(0.78, flip=[(0, 0), (.03, 9, "lin"), (.10, 9, "doux"), (.19, 5, "doux"), (.34, 0)], roule=[(0, 0), (.10, 0, "lent"), (.19, -26, "doux"), (.34, 0)],
        T=[(0, 0), (.21, 0, "lent"), (.29, 60), (.42, 165), (.475, 192)] + lancer(.475, 192, .645, 360, g=130) + rebond(.645, 360, 8, .06, 2),
        D=[(0, 0)] + mvt(.19, 0, .27, .85, .5, .5) + [(.555, .85)] + mvt(.555, .85, .65, 0, .5) + rebond(.65, 0, .06, .05),
        sons=[(.187, "bigCatchSwish1")], note="""COUP 1 : la griffe passe sur la trajectoire du Classic, le plat vers le joueur. Hors de l'écran, elle part sur le doigt ;
au retour elle bascule par-dessus la main, tombe (0,645) et la paume se referme (0,65).""")
def coup_2():
    return Geste(0.78, flip=[(0, -9), (.44, -9, "doux"), (.52, 0)], roule=[(0, -40), (.12, -36), (.21, -38, "doux"), (.31, -58), (.42, -56, "doux"), (.52, 0)],
        T=[(0, 0), (.415, 0)] + mvt(.415, 0, .51, -118, .35, .5) + lancer(.51, -118, .645, 0, v0=0, g=120, couple=[(.51, 1), (.64, .6)]) + rebond(.645, 0, 8, .06, 2),
        D=[(0, 0)] + mvt(.42, 0, .50, .85, .5, .5) + [(.555, .85)] + mvt(.555, .85, .65, 0, .5) + rebond(.65, 0, .06, .05),
        sons=[(.189, "bigCatchSwish2")], note="""COUP 2 : le revers. L'élan du balayage lance la lame en l'air (derrière le bras, 0,44) ; elle retombe (0,645) et la paume se referme (0,65).""")
def coupe():
    return Geste(0.80, flip=[(0, 0), (.04, -8), (.21, -6, "doux"), (.30, 0)], roule=[(0, 0), (.04, 40), (.13, 40, "doux"), (.22, 20, "doux"), (.31, 82), (.60, 82, "doux"), (.72, 0)],
        T=[(0, 0), (.186, 0, "lent"), (.239, -28), (.323, -172, "vif"), (.375, -217, "doux"), (.42, -196, "doux"), (.46, -203)] + lancer(.46, -203, .69, 0, v0=0, g=40, couple=[(.46, 1), (.53, 1), (.58, .2), (.69, .1)]) + rebond(.69, 0, 8, .06, 1),
        D=[(0, 0)] + mvt(.11, 0, .18, .8, .5, .5) + [(.31, .8)] + mvt(.31, .8, .40, .6, .5, .5) + [(.61, .6)] + mvt(.61, .6, .71, 0, .5) + rebond(.71, 0, .06, .05),
        note="""LA COUPE (0,30 s après le kill) : la griffe passe, puis FERRE : elle part d'un demi-tour sur le doigt, le poignet roule, et elle se dresse en hameçon, de face (0,35 à 0,48),
pendant que la victime est suspendue ; elle retombe (0,69) et la paume se referme (0,71).""")

def ecrire(G, seuls=()):
    g = dict(sortieBigCatch=sortie(), inspectionBigCatch=inspection(), attenteBigCatchA=attente_a(), attenteBigCatchB=attente_b())
    c = dict(coupBigCatch1=coup_1(), coupBigCatch2=coup_2(), coupeBigCatch=coupe())
    tete = open(os.path.join(G.ICI, "entete.lua"), encoding="utf-8").read().rstrip(); jeu = os.path.join(G.ICI, *[".."] * 4, "src", "ReplicatedStorage", "AnimsBigCatch.lua")
    # (les sons déjà envoyés ne se perdent pas : l'id suit le nom du fichier .wav écrit au bout de la ligne)
    ids = dict((m[1], m[0]) for m in re.findall(r'id = "(rbxassetid://[1-9]\d*)".*?-- (\w+)\.wav', open(jeu, encoding="utf-8").read())) if os.path.exists(jeu) else {}
    tete = re.sub(r'(id = ")[^"]*(".*?-- (\w+)\.wav)', lambda m: m[1] + ids.get(m[3], "rbxassetid://0") + m[2], tete)
    A = G.AXES; tete = tete.replace("@DOIGT@", G.vec(A["doigt"])).replace("@BASCULE@", G.vec(A["bascule"])).replace("@PIECES@", ", ".join('"%s"' % n for n in G.noms_pieces()))
    o = [tete, "", "M.GESTES = {"]
    for n, x in g.items(): o += G.geste_lua(n, x)
    for n, x in c.items(): o += G.coup_lua(n, x)
    open(os.path.join(G.ICI, "AnimsBigCatch.lua"), "w", encoding="utf-8", newline="\n").write("\n".join(o + ["}", "", "return M", ""]))
    # contacts.json : les contacts, et les clés du tour (degrés) que le moulinet doit suivre (écriture acceptée par audio/couteaux/bigcatch/bigcatch_sons.py)
    lignes = ['  %s: {"T": %s,\n    "contacts": %s}' % (json.dumps(f), json.dumps([[round(a, 4), round(b, 2), k] for a, b, k in x.T]), json.dumps([list(k) for k in x.contacts], ensure_ascii=False)) for x in g.values() for f in x.fichiers]
    open(os.path.join(G.ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(lignes) + "\n}\n")
    print("AnimsBigCatch.lua et contacts.json ecrits")
