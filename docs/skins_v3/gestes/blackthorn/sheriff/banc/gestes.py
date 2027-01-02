# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BLACKTHORN : LA CHORÉGRAPHIE de la main (inspection, attentes), les moments de la baïonnette, et ../contacts.json. Écrit dans
../AnimsSheriffBlackthorn.lua, entre les repères « écrit par gestes.py ». Chaque geste = des poses tenues, reliées au plus court (rotation en quaternions, départ
vif, arrivée freinée) + des secousses posées aux temps du son : le poignet lance la baïonnette (0,08 s avant) et encaisse chaque « clac ».
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B gestes.py"""
import json, math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import Angles
MODULE = os.path.join(ICI, "..", "AnimsSheriffBlackthorn.lua"); CONTACTS = os.path.join(ICI, "..", "contacts.json")
OUVERTE = 185.6
V = lambda *v: np.array(v, float)
seg = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
doux = lambda u: u * u * (3 - 2 * u)
def pic(x, m, d):                                    # monte en m s, redescend en d s
    return 0 if x <= 0 else 1 - (1 - x / m) ** 3 if x < m else 1 - doux(min(1, (x - m) / d))
# ------------------------------------------------------------------ rotations
def quat(R):
    t = np.trace(R[:3, :3]); q = np.zeros(4)
    if t > 0: s = math.sqrt(t + 1) * 2; q[:] = .25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s
    else:
        i = int(np.argmax(np.diag(R[:3, :3]))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(1 + R[i, i] - R[j, j] - R[k, k]) * 2
        q[0] = (R[k, j] - R[j, k]) / s; q[1 + i] = .25 * s; q[1 + j] = (R[j, i] + R[i, j]) / s; q[1 + k] = (R[k, i] + R[i, k]) / s
    return q
def mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def slerp(a, b, u):
    c = float(a @ b)
    if c < 0: b, c = -b, -c
    if c > .9999: return a + (b - a) * u
    h = math.acos(c); return (math.sin((1 - u) * h) * a + math.sin(u * h) * b) / math.sin(h)
def euler(R):                                        # CFrame.Angles(x, y, z) = Rx Ry Rz
    return V(math.atan2(-R[1, 2], R[2, 2]), math.asin(max(-1, min(1, R[0, 2]))), math.atan2(-R[0, 1], R[0, 0]))
COURBE = {"vif": lambda u: 1 - (1 - u) ** 2.2, "tenu": doux, "franc": lambda u: doux(u ** .78), "lent": lambda u: u * u}   # franc : départ vif, arrivée freinée
def suivre(L, t):
    """L = [(t, x, y, z, rx, ry, rz[, courbe vers la suivante])] -> position, quaternion"""
    if t <= L[0][0]: k = L[0]; return V(*k[1:4]), quat(Angles(*k[4:7]))
    for a, b in zip(L, L[1:]):
        if t <= b[0]:
            u = COURBE[a[7] if len(a) > 7 else "franc"]((t - a[0]) / (b[0] - a[0])); return V(*a[1:4]) + (V(*b[1:4]) - V(*a[1:4])) * u, slerp(quat(Angles(*a[4:7])), quat(Angles(*b[4:7])), u)
    k = L[-1]; return V(*k[1:4]), quat(Angles(*k[4:7]))
def pose(L, t, plus):
    """plus = secousses (x, y, z, rx, ry, rz), repère de l'écran (droite, haut, vers soi)"""
    p, q = suivre(L, t); return np.concatenate([p + plus[:3], euler(Angles(*plus[3:])[:3, :3] @ mat(q))])
LANCE, CHOC = V(0, .034, .012, .085, 0, -.055), V(0, -.045, .014, -.070, 0, .024)      # le poignet lance la lame ; la lame tape sa butée
# ------------------------------------------------------------------ INSPECTION (2,80 s)
I_DUREE = 2.8
PROFIL = (-.20, .16, -.20, .02, 1.02, .10)            # le flanc gauche : la grande lame couchée en travers de l'écran, pointe à gauche, comme le Bowie
ECRAN = lambda penche, *a: tuple(euler(Angles(0, 0, math.radians(penche))[:3, :3] @ Angles(*a)[:3, :3]))      # une pose, tournée dans le plan de l'écran
DRESSE0, DRESSE1 = (-.30, .02, .16, *ECRAN(-68, -.10, 1.08, .10)), (-.32, .06, .20, *ECRAN(-74, .34, 1.02, .10))  # debout comme un couteau qu'on regarde, puis un quart de poignet : les deux fils à la lumière
DOS = (-.50, .66, .34, -.15, -1.10, -.20)             # tout près, l'autre flanc : les dents, le barillet en gros, la crosse
TRAVERS = (-.34, .12, -.26, .10, .74, -.06)           # fouettée d'un flanc à l'autre : la lame se recouche
I_LAMES = ((.270, .375, .440, OUVERTE), (2.030, 2.180, 2.260, 0))
I_BARILLET = (1.580, 1.625, 1.680, 1.750, 1.840, 1.960)
I_LUM, I_LUML = (.480, .720), (1.020, 1.260)
I_POSES = [
    (0.00, 0, 0, 0, 0, 0, 0),
    (0.28, *PROFIL), (0.70, *PROFIL),
    (0.98, *DRESSE0), (1.30, *DRESSE1, "franc"),
    (1.57, *DOS), (1.99, *DOS),
    (2.20, *TRAVERS), (2.27, *TRAVERS),
    (2.50, 0, -.016, .014, -.030, 0, 0, "vif"),       # calée dans la paume
    (2.62, 0, .004, 0, .006, 0, 0, "tenu"),
    (2.80, 0, 0, 0, 0, 0, 0)]
def inspection(t):
    v = V(0, 0, 0, 0, 0, 0)
    for lance, clac, k in ((.270, .440, 1.0), (2.05, 2.260, 1.3)): v = v + k * (LANCE * pic(t - lance, .06, .11) + CHOC * pic(t - clac, .03, .15))
    v = v + V(0, -.030, .010, -.045, 0, .010) * pic(t - 2.490, .03, .14)               # dans la paume
    for i, m in enumerate(I_BARILLET): v = v + V(0, -.007, .006, -.012, 0, .020) * pic(t - m + .012, .018, .06) * (.7 + .1 * i)
    return pose(I_POSES, t, v)
# ------------------------------------------------------------------ ATTENTE A (1,20 s) : un tour autour de l'index ; l'élan ouvre la baïonnette, la paume la recouche
A_DUREE = 1.2
A_BAS = (.10, -.10, -.02, .04, .02, -.06)
A_TOUR = (.200, .400, .600)                           # part, sommet de la vitesse, arrêt net dans la paume
A_LAMES = ((.300, .400, .470, OUVERTE), (.620, .710, .770, 0))
A_POSES = [(0.00, 0, 0, 0, 0, 0, 0), (0.20, *A_BAS), (0.66, *A_BAS), (0.96, 0, -.006, .004, -.008, 0, 0, "tenu"), (1.20, 0, 0, 0, 0, 0, 0)]
def attente_a(t):
    v = .9 * LANCE * pic(t - .17, .06, .12) + 1.1 * CHOC * pic(t - .595, .025, .14) + .8 * CHOC * pic(t - .770, .025, .13)
    return pose(A_POSES, t, v)
# ------------------------------------------------------------------ ATTENTE B (1,20 s) : la baïonnette s'ouvre cran par cran, comme un pouce sur des dents de scie, et claque fermée
B_DUREE = 1.2
B_CRANS = (.240, .330, .420, .510)
B_LAMES = ((.780, .880, .940, 0),)
B_LUML = (.540, .760)
B_COTE = (.46, -.26, -.04, .08, .46, .02)
B_POSES = [(0.00, 0, 0, 0, 0, 0, 0), (0.22, *B_COTE), (0.76, *B_COTE), (0.94, .24, -.24, -.03, .02, .20, 0), (1.20, 0, 0, 0, 0, 0, 0, "tenu")]
def attente_b(t):
    v = V(0, 0, 0, 0, 0, 0)
    for i, m in enumerate(B_CRANS): s = 1 if i % 2 == 0 else -1; v = v + V(0, -.012, .004, -.022, 0, .022 * s) * pic(t - m, .02, .08)
    return pose(B_POSES, t, v + .3 * LANCE * pic(t - .76, .06, .11) + CHOC * pic(t - .940, .025, .14))

PAS = 1 / 60
TEXTE = (("inspectionSheriffBlackthorn", inspection, I_DUREE, """	-- INSPECTION (V, 2,80 s), main droite SEULE, les moments du Bowie : couchée de profil, pointe à gauche, la baïonnette s'ouvre d'un coup (0,44), la
	-- lumière file sur le grand biseau ; debout comme un couteau, la lumière file sur la petite lame (1,02) ; tout près, l'autre flanc, le pouce lance le
	-- barillet : six crans (1,58 -> 1,96) ; fouettée, la baïonnette se recouche (2,26) ; dans la paume (2,50)""", "		barillet = { debut = 0, fin = 1, tours = 0 }, -- (les six crans : INSP.barillet)"),
         ("attenteSheriffBlackthornA", attente_a, A_DUREE, "	-- ATTENTE A (1,20 s) : un tour autour de l'index (0,20 -> 0,60, ATT_A.tour) ; l'élan ouvre la baïonnette (0,47), elle se recouche dans la paume (0,77)", "		bloque = 0, annulable = true,"),
         ("attenteSheriffBlackthornB", attente_b, B_DUREE, "	-- ATTENTE B (1,20 s) : la baïonnette s'ouvre cran par cran (0,24, 0,33, 0,42, 0,51), comme un pouce sur des dents de scie, et claque fermée (0,94)", "		bloque = 0, annulable = true,"))
N = lambda x: ("%.4f" % x).rstrip("0").rstrip(".").replace("-0", "-0") if abs(x) > 5e-5 else "0"
def table():
    L = []
    for nom, f, duree, com, opt in TEXTE:
        n = round(duree / PAS); K = [(i / n, *f(i * duree / n)) for i in range(n + 1)]; K = [list(k) for k in K]
        for i in range(1, len(K)):                                                      # (des angles continus : jamais un tour de plus d'une clé à la suivante)
            for j in (4, 5, 6): K[i][j] += 2 * math.pi * round((K[i - 1][j] - K[i][j]) / (2 * math.pi))
        K[0][1:] = [0] * 6; K[-1][1:] = [0] * 6
        L += [com, "	%s = {" % nom, "		duree = %s," % N(duree), opt, "		droite = {"]
        cles = ["{ %s }," % ", ".join(N(x) for x in k) for k in K]
        L += ["			" + " ".join(cles[i:i + 3]) for i in range(0, len(cles), 3)] + ["		},", "	},"]
    return "\n".join(L)
lua = lambda L: "{ " + ", ".join("OUVERTE" if x == OUVERTE else "%.3f" % x if x else "0" for x in L) + " }"
def moments():
    lames = lambda L: "{ " + ", ".join(lua(x) for x in L) + " }"
    clacs = lambda L, k: "{ " + ", ".join("{ %.3f, %d }" % (x[2], n) for x, n in zip(L, k)) + " }"
    return "\n".join([
        "-- lumiere : elle file sur le grand biseau du canon ; lumiereLame : sur le fil de la baïonnette ; barillet : ses six crans",
        "local INSP = { duree = %.1f, lumiere = %s, lumiereLame = %s, barillet = %s,\n	lames = %s, clacs = %s }" % (I_DUREE, lua(I_LUM), lua(I_LUML), lua(I_BARILLET), lames(I_LAMES), clacs(I_LAMES, (4, 5))),
        "-- le tour autour de l'index, arrêté net dans la paume ; son plan est penché : le canon passe à côté du poignet, jamais dedans",
        "local ATT_A = { tour = { part = %.3f, sommet = %.3f, fin = %.3f, penche = %d }, lames = %s, clacs = %s }" % (*A_TOUR, A_PENCHE, lames(A_LAMES), clacs(A_LAMES, (3, 3))),
        "local ATT_B = { crans = %s, lumiereLame = %s, lames = %s, clacs = %s }" % (lua(B_CRANS), lua(B_LUML), lames(B_LAMES), clacs(B_LAMES, (4,)))])
A_PENCHE = -45
def entre(s, a, b, t): i, j = s.index(a), s.index(b); return s[:i] + a + "\n" + t + "\n" + s[j:]
def ecrire():
    s = open(MODULE, encoding="utf-8").read()
    s = entre(s, "--<INSP écrit par gestes.py>", "--</INSP>", moments()); i = s.index("	--<GESTES écrit par gestes.py>"); j = s.index("	--</GESTES>")
    open(MODULE, "w", encoding="utf-8", newline="\n").write(s[:i] + "	--<GESTES écrit par gestes.py>\n" + table() + "\n" + s[j:])
# ------------------------------------------------------------------ CONTACTS : tout ce que le son doit frapper (secondes depuis le début du geste)
import re
def lu(nom):                                          # les moments de la sortie, de la recharge et des kills sont écrits à la main dans le module
    s = open(MODULE, encoding="utf-8").read(); l = re.search(r"^local %s = \{(.*?)^(?=local |--)" % nom, s, re.S | re.M).group(1).replace("OUVERTE", str(OUVERTE)); return re.sub(r"--[^\n]*", "", l)
nbs = lambda t: [float(x) for x in re.findall(r"-?\d+\.?\d*", t)]
def contacts():
    clac = lambda s: nbs(re.search(r"clacs = \{(.*)\}", s).group(1))[::2]
    so, re_ = clac(lu("SORTIE")), clac(lu("RTEMPS")); R = lu("RTEMPS"); v = lambda s, k: float(re.search(k + r" = ([\d.]+)", s).group(1)); D = nbs(lu("DOUILLES"))
    M_, C_, FO = nbs(lu("MEULE")), nbs(lu("REFERME")), lu("FORGE")
    G = {
        "ST_Sortie": [["air", .24, .7], ["LAME", so[0], .8], ["CALE", .40, 1.1], ["lame", so[1], .9], ["chien", v(lu("SORTIE"), "chien"), .5]],
        "ST_Recharge": [["loquet", .10, .9], ["douilles", D, .5], ["cartouches", [round(v(R, "cartouche") + i * v(R, "pas"), 3) for i in range(6)], .7], ["FERME", v(R, "ferme"), 1.1], ["LAME", re_[0], .8], ["lame", re_[1], .9], ["chien", v(R, "chien"), .6]],
        "ST_Inspect": [["air", .15, .5], ["LAME", I_LAMES[0][2], 1.0], ["fil", *I_LUM, .5], ["air", .83, .7], ["fil", *I_LUML, .6], ["air", 1.43, .8], ["crans", list(I_BARILLET), .6], ["air", 2.10, 1.0], ["lame", I_LAMES[1][2], 1.1], ["CALE", 2.50, 1.0]],
        "ST_Attente_A": [["air", A_TOUR[0], .4], ["tour", A_TOUR[0], A_TOUR[2], 1.0], ["LAME", A_LAMES[0][2], .7], ["CALE", A_TOUR[2], .9], ["lame", A_LAMES[1][2], .8]],
        "ST_Attente_B": [["dent", x, .5 + .12 * i] for i, x in enumerate(B_CRANS)] + [["fil", *B_LUML, .4], ["lame", B_LAMES[0][2], .9]],
    }
    return {"_": "Écrit par banc/gestes.py. Secondes depuis le début du geste (recharge : sur 2,00 s). LAME : la baïonnette claque OUVERTE sur sa butée ; lame : elle se recouche dans sa fente ; CALE : l'arme bloquée dans la paume ; dent : un cran du cliquet ; fil : [début, fin, force], la lumière file sur un biseau (un souffle d'acier, à peine) ; tour : [début, fin, force], un tour autour de l'index. Gros calibre, acier épais, micarta : des sons secs et lourds, aucun tintement fin (comme KT_*).",
            "GESTES": G, "DUREES": {"ST_Sortie": .60, "ST_Recharge": 2.0, "ST_Inspect": I_DUREE, "ST_Attente_A": A_DUREE, "ST_Attente_B": B_DUREE, "ST_Tir_Meca": .20, "ST_Vide": .32},
            "TIR": {"ST_Tir": "joué par TirsSkins au clic (docs/skins_v2/CONTRAT_TIRS.md)", "ST_Tir_Meca": "par-dessus, au clic : le barillet et le chien ; la baïonnette saute et retombe dans sa fente à 0,055 s (un petit clac sourd). En visée elle ne bouge pas : ce clac doit rester discret", "ST_Vide": "clic à vide à 0 s, puis la baïonnette frémit de 0,05 à 0,25 s (court bourdon d'acier)"},
            "KILLS": {"_": "ST_Kill_1 à 5, lancés au kill, par-dessus ST_Tir. La meule court de 0 à « etincelles », la baïonnette tombe (0,00 à 0,075 s) et se recouche : CLAC", "etincelles": dict(zip("12345", M_)), "CLAC": dict(zip("12345", C_)),
                      "forge": "à 5 et plus : les deux biseaux rougissent pendant %.1f s dès le kill (souffle de forge)" % sum(v(FO, k) for k in ("monte", "tient", "descend"))}}
def json_court(o): return re.sub(r"\[\s+([^\[\]]*?)\s+\]", lambda m: "[" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "]", json.dumps(o, ensure_ascii=False, indent=1))
if __name__ == "__main__":
    ecrire(); open(CONTACTS, "w", encoding="utf-8", newline="\n").write(json_court(contacts()) + "\n"); print("écrit")
