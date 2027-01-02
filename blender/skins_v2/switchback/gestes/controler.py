"""SIX SHOTS, SWITCHBACK : contrôle chiffré des gestes, sur le VRAI AnimsSwitchback.lua rejoué par simuler.py (1/240 s sauf mention) et par le vrai code du jeu dans une LuaJIT.
  bash py.sh controler.py      -> controle.txt"""
import json, math, sys
import numpy as np
from choregraphie import *
import verif_moteur as V
mod = Z.Module(); G = mod.GESTES; L, alertes = [], []
def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1], flush=True)
def titre(t): dire(); dire(t); dire("-" * len(t))
def ok(c, texte):
    if not c: alertes.append(texte)
    return "OK" if c else "À VOIR"
NOM = {mod.SORTIE: "sortie", mod.INSPECTIONS[0]: "inspection", mod.ATTENTES[0]: "attente A", mod.ATTENTES[1]: "attente B", mod.COUPS[0]: "coup 1", mod.COUPS[1]: "coup 2", mod.COUPS[2]: "coupe"}
CH = dict(zip(NOM, ("sortie", "inspection", "attenteA", "attenteB", "coup1", "coup2"))); GE = [mod.SORTIE, *mod.INSPECTIONS, *mod.ATTENTES]; CO = mod.COUPS
evt = lambda n: [(0, "geste", n)] if n in GE else [(0, "coup", CO.index(n) + 1)] if CO.index(n) < 2 else [(0, "coupe")]
H = 1 / 240; jeu_ = {n: Z.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GE + CO}; Pt = Z.points_pleins(.035)
monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ Z.place(im, piece).T)[:, :3]
GR = {"lame": ["Teinte_Lame"], "manche libre": ["Corps_MancheA", "Corps_VisA"], "manche tenu": ["Corps_MancheB", "Corps_VisB"]}; TAN = math.tan(math.radians(40))
pts = lambda im, g: np.concatenate([monde(im, p, Pt[p]) for p in GR[g]])
def px(P, haut=1080, tan=TAN, asp=16 / 9): q, z = Z.ecran(P, tan, asp, haut); return q - [haut * asp / 2, haut / 2], z
dire("SWITCHBACK : contrôle des gestes, écrit par controler.py. Ne pas remplir à la main.")
titre("1. RIEN NE TRAVERSE LE POING NI L'AVANT-BRAS (bloc du bras droit, 0,96 x 0,93, jusqu'au coude ; compté : plus de 0,02 stud de profondeur, dans l'écran)")
dire("  au repos et pendant les coups, les deux manches sont dans le poing (c'est la prise du jeu) ; ils en sortent au début d'un geste (0,03 à 0,13 s) et y rentrent à la fin")
for n in GE:
    d = G[n]["duree"]; w0, w1 = {"sortie": (0, .42), "inspection": (.13, 3.22), "attente A": (.17, d - .46), "attente B": (.17, d - .46)}[NOM[n]]; r = {}
    for im in jeu_[n][::2]:
        for g in GR:
            if g != "lame" and not w0 <= im["t"] <= w1: continue
            P = pts(im, g); m, p = Z.dans_poing(P, im["brasD"]); q, z = px(P[m])
            if p > .02 and len(q) and ((z > .4) & (abs(q[:, 0]) < 960) & (abs(q[:, 1]) < 540)).any(): r.setdefault(g, []).append((p, im["t"]))
    dire("  %-11s %-7s %s" % (NOM[n], ok(not r or max(max(x)[0] for x in r.values()) < .07, "poing traversé : " + NOM[n]), " ; ".join("%s : %.0f ms, au pire %.2f stud à %.3f s" % (g, len(x) * H * 2000, *max(x)) for g, x in r.items()) or "rien"))
titre("2. HAUTEUR (90 % de l'écran) ET RÉTICULE (cercle de 40 px, écran de 1080)")
for n in GE:
    bas, ret, bra = [], 0, 0
    for im in jeu_[n][::4]:
        for g in ("lame", "manche libre"):
            q, z = px(pts(im, g)); q = q[z > .4]
            if len(q):
                bas.append(((q[:, 1].max() + 540) / 1080, im["t"], g)); 
        q = np.concatenate([px(pts(im, g))[0] for g in GR]); ret += np.hypot(*q.T).min() < 38
    dehors = sum(b[0] > .905 for b in bas if n != mod.SORTIE or b[1] > .10) / 2 / 60; b = max(x for x in bas if n != mod.SORTIE or x[1] > .10)
    dire("  %-11s %-7s lame et manche libre : au plus bas %.1f %% à %.2f s (%s), %.2f s sous 90,5 %% ; réticule touché %.2f s" % (NOM[n], ok(dehors < .03 and ret / 60 < .40, "cadrage : " + NOM[n]), b[0] * 100, b[1], b[2], dehors, ret / 60))
titre("3. LES COUPS : la lame au centre de l'écran (demandé : 0,10 à 0,16 s), la durée, la suite 1-2-1-2")
for n in CO[:2]:
    D = [(np.hypot(*px(monde(im, "Teinte_Lame", Pt["Teinte_Lame"]))[0].T).min(), im["t"]) for im in jeu_[n] if im["t"] < .25]; t = [x[1] for x in D if x[0] < 25]
    dire("  %-7s %-7s la lame touche le centre de %.3f à %.3f s (au plus près %.0f px à %.3f s)" % (NOM[n], ok(t and t[0] < .16 and t[-1] >= .10, "impact : " + NOM[n]), t[0] if t else 0, t[-1] if t else 0, *min(D)))
def sauts(ev, duree, debut=0):
    J = Z.jouer(mod, ev, duree)[0]; s = []
    for a, b in zip(J, J[1:]):
        p = [monde(im, "Teinte_Lame", np.array([[0, -2.30, .0158], [0, -.98, 0]])) for im in (a, b)]; q = [px(x)[0] for x in p]; vis = all((abs(x[0]) < [960, 540]).all() for x in q); s.append((np.linalg.norm(p[1] - p[0], axis=1).max() if vis else 0, b["t"]))
    return max(s)
solo = max(sauts(evt(n), .8)[0] for n in CO[:2]); ch = sauts([(.48 * i, "coup", i % 2 + 1) for i in range(6)], .48 * 5 + .8)
dire("  six coups à la suite (0,48 s) : plus grand pas d'une image %.2f stud à %.3f s (un coup seul : %.2f) : %s" % (*ch, solo, ok(ch[0] < solo * 1.25, "suite des coups")))
titre("4. FIN DES GESTES : tout à 0, la main au repos ; V pendant la sortie ; relance en rafale")
for n in GE:
    P = {k: c[-1][1] for k, c in G[n]["pieces"].items()}; but = [x for k in ("Lame", "MancheA") for x in G[n]["pieces"][k] if not -.01 <= x[1] <= 180.01]; d = np.array(G[n]["droite"][-1][1:7]); M = Z.poseCles(G[n]["droite"], 1)
    dire("  %-11s %-7s pièces %s ; main à %.4f stud, %.2f degré ; butées (0 à 180) %s" % (NOM[n], ok(not any(abs(v) > .01 for v in P.values()) and not but and np.abs(M - np.eye(4)).max() < .002, "fin : " + NOM[n]), "à 0" if not any(P.values()) else P, np.linalg.norm(M[:3, 3]), math.degrees(Z.rot_vers(M)[1]), "respectées" if not but else "DÉPASSÉES"))
im = [i for i in jeu_[mod.SORTIE] if abs(i["t"] - .6) < 1e-6][0]; d, a = np.linalg.norm(im["pD"][:3, 3]), math.degrees(Z.rot_vers(im["pD"])[1]); dire("  sortie à 0,60 s : main à %.3f stud et %.2f degré du repos, pièces à %.1f degré : %s" % (d, a, max(abs(im["val"]["Lame"]), abs(im["val"]["MancheA"])), ok(d < .02 and a < 2, "main à 0,60 s")))
for nom in ("sortie_V", "inspections_rafale", "inspection_coupee", "inspection_coupee_fin", "sortie_frappe_016", "coup_puis_coupe"):
    du, _, ev = Z.scenes(mod)[nom]; s = sauts(ev, du); dire("  %-22s plus grand pas d'une image (1/60 s) : %.2f stud à %.3f s" % (nom, *s))
titre("5. CONTACTS : les chocs des courbes face à contacts.json")
C = json.load(open(os.path.join(ICI, "contacts.json"), encoding="utf-8")); FIC = dict(zip(GE, ("KS_Sortie", "KS_Inspect", "KS_Attente_A", "KS_Attente_B")))
for n in GE:
    f = lambda im: np.array([im["val"]["Lame"], im["val"]["MancheA"]]); J = jeu_[n]; X = np.array([f(i) for i in J]); v = np.abs(np.diff(X, axis=0)) / H; chocs = [(J[i + 1]["t"], ("Lame", "MancheA")[k]) for k in (0, 1) for i in range(len(v) - 3) if v[i:i + 2, k].max() > 250 and v[i + 2:i + 4, k].max() < .35 * v[i:i + 2, k].max()]
    for t, nom in C[FIC[n]]:
        if nom.split(" ")[0] in ("tic", "clac", "CLAC"): e = min(abs(t - x[0]) for x in chocs); dire("  %-11s %-44s %.3f : arrêt net le plus proche à %.0f ms : %s" % (NOM[n], nom[:44], t, e * 1000, ok(e < .02, "contact %s %.3f" % (FIC[n], t)) if "quitte" not in nom and "décroche" not in nom and "repart" not in nom and nom != "tic" and nom != "tic 1" else "(départ)"))
titre("6. VITESSES (degrés par seconde, autour des axes) : celles de la vidéo")
for n in GE:
    v = {k: max(abs(b["val"][k] - a["val"][k]) / H for a, b in zip(jeu_[n], jeu_[n][1:])) for k in ("Lame", "MancheA")}; dire("  %-11s Lame %5.0f   MancheA %5.0f   (par image à 60 i/s : %.0f et %.0f degrés)" % (NOM[n], v["Lame"], v["MancheA"], v["Lame"] / 60, v["MancheA"] / 60))
titre("7. FIDÉLITÉ : le module face à la chorégraphie, et la chorégraphie face au relevé de la vidéo (écran de 1280 x 720)")
def reperes(T, Lg, B): Mi = T @ pivot((1, 0, 0), AM, B); return np.array([(T @ np.append(Z.POINTE, 1))[:3], (T @ np.append(MIL, 1))[:3], (Mi @ np.append(AM + np.array([0, 0, 1.35]), 1))[:3]])
for n in list(CH)[:6]:
    f = GESTES[CH[n]][0]; E = []
    for im in jeu_[n][::4]:
        T, Lg, B, g = f(im["t"]); v = im["val"]; W = im["W"] @ Z.ROT @ Z.tr([v.get("Ecart", 0), v.get("Hausse", 0), -v.get("Avance", 0)]) @ pivot((1, 0, 0), AL, v.get("Lame", 0)); a, za = px(reperes(T, Lg, B), 720); b, zb = px(reperes(W, 0, v.get("MancheA", 0)), 720)
        k = (za > .5) & (np.abs(a) < [640, 360]).all(1)
        if k.any(): E.append((np.linalg.norm(a - b, axis=1)[k].max(), im["t"]))
    E = np.array(E); dire("  %-11s %-7s pointe, pivots, bout du manche : écart moyen %.1f px, pire %.1f px à %.3f s" % (NOM[n], ok(E[:, 0].max() < 25 and E[:, 0].mean() < 4, "fidélité : " + NOM[n]), E[:, 0].mean(), *E[E[:, 0].argmax()]))
titre("8. AUTRES ÉCRANS : champ 60 à 100, téléphone 20:9 : lame ou manche libre coupés par le plan proche (0,4) ?")
for n in GE + CO[:2]: z = min(px(pts(im, g))[1].min() for im in jeu_[n][::4] for g in GR if (np.abs(px(pts(im, g))[0]) < [1200, 540]).all(1).any()); dire("  %-11s %-7s au plus près de l'œil : %.2f stud" % (NOM[n], ok(z > .42, "plan proche : " + NOM[n]), z))
titre("9. LES ARCS (vrai M.offsets, 60 images/s)")
lua = V.charger(Z); SC = [("sortie", evt(mod.SORTIE), .95, [], 0), ("inspection", evt(mod.INSPECTIONS[0]), 4.1, [], 3), ("coup 1", evt(CO[0]), .9, [], 0), *[("kill %d, coup %d" % (r, c), evt(CO[c - 1]), 1.0, [(.016, r)], r - 1) for r, c in ((1, 1), (3, 2), (5, 1), (5, 2))], ("coupe", evt(CO[2]), .9, [], 1)]
for nom, ev, du, k, se in SC:
    R = V.arcs(Z, mod, ev, du, kills=k, serie=se, lua=lua); mini = 1e9; tir = 0; fin = [r for r in R if r[1]]
    for t, l, *_ in R:
        for p, fo, _w in l:
            u = np.linspace(0, 1, 30)[:, None]; q = p[0] * (1 - u) ** 3 + 3 * p[1] * (1 - u) ** 2 * u + 3 * p[2] * (1 - u) * u * u + p[3] * u ** 3; q = q[q[:, 2] < -.4]
            if len(q): mini = min(mini, np.hypot(*px(q)[0].T).min())
    dire("  %-16s %-7s allumés de %.2f à %.2f s, %d faisceaux au plus ; au plus près du réticule %.0f px ; étincelles %d ; instances %d ; après le geste : %d écriture(s) par image" % (nom, ok(mini > 36 and R[-1][3] == R[-3][3], "arcs : " + nom), fin[0][0] if fin else 0, fin[-1][0] if fin else 0, max(len(r[1]) for r in R), mini, R[-1][2], R[-1][4], (R[-1][3] - R[-3][3]) / 2))
titre("10. LE VRAI CODE DU JEU (Couteaux.lua, poseCles, cadreBras dans une LuaJIT) FACE AU SIMULATEUR")
V.comparer(Z, mod, dire, ok)
dire(); dire("À VOIR : " + (" ; ".join(alertes) if alertes else "rien")); open(os.path.join(ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
