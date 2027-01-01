# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN : LES PREUVES. Charge le VRAI module dans la LuaJIT d'OBS, le joue dans la boucle de la vue en main, et vérifie le contrat.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I banc.py [dossier de geo.npz]      -> controle.txt
(les collisions, qui demandent les volumes : chocs.py, dans Blender)"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
import scenes
from scenes import jouer, machine, SCENES, SOUP, GARE
from lua import lire, MODULE, RACINE, FICHE
from maths import HANCHE, outil, S
T = sys.argv[1] if len(sys.argv) > 1 else None
LIGNES, RATE = [], [0]
def dit(s): LIGNES.append(s); print(s, flush=True)
def verifie(ok, quoi, detail=""):
    if not ok: RATE[0] += 1
    dit("  %s %s%s" % ("OK  " if ok else "RATÉ", quoi, (" : " + detail) if detail else "")); return ok
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
F = json.loads(lire(FICHE)); CT = json.loads(lire(os.path.join(RACINE, "audio", "bundles", "lasttrain", "contacts.json")))
m = machine()

dit("1. CHARGEMENT ET INTERFACE")
manque = m('local o = {} for _, n in ipairs({ "SONS", "son", "sonKill", "IMAGES", "TRAINEE", "GESTES", "SORTIE", "INSPECT", "ATTENTES", "offsets", "recharge", "nettoyer", "kill", "tir", "tirDistant", "chauffer" }) do if ANIMS[n] == nil then o[#o + 1] = n end end return table.concat(o, " ")')
verifie(manque == "", "le module se charge, l'interface est complète", manque)
P = open(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsPirate.lua"), encoding="utf-8").read(); src = lire(MODULE)
champs = lambda s: set(re.findall(r"^(?:function )?M\.(\w+)", s, re.M))
verifie(not (champs(P) - champs(src) - {"gabarits"}), "tout ce que le Pirate expose y est (« gabarits » : ses pièces d'or, rien à voir)", " ".join(sorted(champs(P) - champs(src) - {"gabarits"})))
noms = m('local o = {} for n in pairs(ANIMS.GESTES) do o[#o + 1] = n end table.sort(o) return table.concat(o, " ")').split()
verifie(all("SheriffLastTrain" in n for n in noms), "noms des gestes", " ".join(noms))
T10 = sorted(set(re.findall(r"Color3\.fromRGB\((\d+), (\d+), (\d+)\)", src)), key=lambda c: tuple(map(int, c)))
verifie(len(T10) <= 10, "%d teintes de référence (10 au plus)" % len(T10), " / ".join(",".join(c) for c in T10))
ids = json.load(open(os.path.join(RACINE, "docs", "bundles", "identifiants.json"), encoding="utf-8")); plat = json.dumps(ids)
sl = re.findall(r'rbxassetid://(\d+)"[^\n]*?-- (SL_\w+)', src) 
verifie(all(re.search(r'"%s"[^}]*?%s' % (n, i), plat) for i, n in sl if n != "SL_Kill_1"), "identifiants des sons = identifiants.json", "%d sons lus" % len(sl))
cles_ = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do local k, z = g.droite, 0 for i = 2, 7 do z = z + math.abs(k[#k][i]) end local z0 = 0 for i = 2, 7 do z0 = z0 + math.abs(k[1][i]) end o[#o + 1] = string.format(\'"%s":[%g,%g,%g,%g]\', n, k[1][1], k[#k][1], z0, z) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(all(v[3] == 0 and v[1] == 1 and v[0] == 0 and (v[2] == 0 or n.startswith("sortie")) for n, v in cles_.items()), "chaque piste part de 0 (sauf la sortie, qui monte d'en bas) et finit exactement à 0")

dit("2. CHAQUE SCÈNE, À QUATRE CADENCES D'IMAGE : fin du geste, retour exact, formules des bielles à CHAQUE image")
centre = {k: outil(v) for k, v in F["reperes"].items()}
R, L = .009 * S, .034 * S; A0 = dict(G=math.radians(-38), D=math.radians(52)); SIG = dict(G=-1, D=1)
def rotX(c, a):
    M = np.eye(4); cs, s = math.cos(a), math.sin(a); M[1:3, 1:3] = [[cs, -s], [s, cs]]; c = np.array(c); M[:3, 3] = c - M[:3, :3] @ c; return M
def attendu(t):
    """les formules de la fiche, réécrites ici : t = angle du train (rad, marche avant) -> pièce : transformation depuis la pose modelée (repère de l'outil)"""
    o = {}
    for c in "GD":
        a0, a = A0[c], A0[c] + t; x = SIG[c] * .0246 * S
        for i, k in ((1, 1), (2, 1), (3, 1.85227)): o["Roue_%s_%d" % (c, i)] = rotX(centre["AxeRoue_%s_%d" % (c, i)], -t * k)
        man = lambda a: np.array([0, R * math.sin(a), R * math.cos(a)])       # (Roblox : haut, arrière)
        d = np.eye(4); d[:3, 3] = man(a) - man(a0); o["Bielle_" + c] = d
        ax = centre["AxeRoue_%s_2" % c].copy(); ax[0] = x
        inc = lambda a: math.asin(R * math.sin(a) / L)
        o["BielleAv_" + c] = d @ rotX(ax + man(a0), inc(a0) - inc(a))
        gl = lambda a: R * math.cos(a) - math.sqrt(L * L - (R * math.sin(a)) ** 2)
        g = np.eye(4); g[2, 3] = gl(a) - gl(a0); o["Coulisse_" + c] = g
    return o
pire = {}; RESTE = {}
H0 = HANCHE
for nom in SCENES:
    if nom.startswith("repos"): continue
    for pas in ({"pas": 1 / 30}, {"pas": 1 / 60}, {"pas": 1 / 144}, {"pas": 1 / 60, "pasHasard": True, "graine": 11}):
        o, ev, duree, *_ = SCENES[nom]; im = jouer(scene=(o, ev, 2.9 if "kill" in nom else max(duree, 3.2) + 1.2), **pas); e = 0   # (à 3 kills et plus, un coup de piston part 3 s après)
        for i in im:
            W = M4(i["pieces"]["Corps_Carcasse"]); Wi = np.linalg.inv(W)
            for n, X in attendu(math.radians(i["roues"])).items(): e = max(e, abs((Wi @ M4(i["pieces"][n])) - X).max())
        f = im[-1]; W = M4(f["pieces"]["Corps_Carcasse"]); q = f["roues"] / 90
        chien = np.linalg.inv(W) @ M4(f["pieces"]["Chien"])
        ch = math.atan2(chien[2, 1], chien[1, 1]) - .42
        r = dict(roues=abs(q - round(q)), pose=abs(W - H0).max() if not o.get("ads") else 0, chien=abs(ch), rails=sum(k[0] == "+" for k in f["pieces"]), part=0 if o.get("serie", 0) + sum(x[1] == "kill" for x in ev) >= 3 else len(f["part"]))
        pire[nom] = max(pire.get(nom, 0), e)
        for k, v in r.items(): RESTE[k] = max(RESTE.get(k, 0), v)
        if max(r.values()) > 2e-3: dit("       %s %s : %s" % (nom, pas, r))
verifie(max(pire.values()) < 2e-4, "roues, bielles, coulisses = formules de la fiche, à chaque image de %d scènes x 4 cadences" % len(pire), "écart le plus grand %.1e stud" % max(pire.values()))
verifie(max(RESTE.values()) < 2e-3, "tout finit : roues sur un quart de tour, pose, levier, rails éteints, air net", ", ".join("%s %.1e" % x for x in RESTE.items()))
tabs, e = [], 0
def cherche(d):
    if isinstance(d, dict):
        for k, v in d.items():
            if k == "table_y_coulisse_m": tabs.append(v)
            else: cherche(v)
cherche(F)
tab = min(((dict(zip("GD", p)) if p[0]["0"] == -.153453 else dict(zip("DG", p))) for p in [tabs[:2]]), key=str)      # G : -0.153453 à 0 degré
for c in "GD":
    for d, y in (tab[c].items() if isinstance(tab[c], dict) else tab[c]):
        # la coulisse : axe du maneton avant projeté sur la glissière (y Blender = -z Roblox)
        a = A0[c] + math.radians(float(d)); z = .009 * math.cos(a) - math.sqrt(.034 ** 2 - (.009 * math.sin(a)) ** 2)
        lu = float(m("return string.format('%%.9g', ANIMS.formules.glissiere(%r))" % a)); e = max(e, abs(lu - z), abs((-.127 + lu) - y))
verifie(e < 2e-6, "glissière du module = table de la fiche", "écart le plus grand %.1e m" % e)

dit("3. PARTICULES : jamais à moins de 150 px du réticule (1080p), rien en visée, 20 au plus au repos")
def proches(im, sauf=("SheriffLastTrainTir",)):
    d, qui = 1e9, ""
    for i in im:
        foc = 540 / math.tan(math.radians(i["fov"] / 2))
        for p in i["part"]:
            if p["nom"] in sauf or p["alpha"] < .03: continue
            x, y, z = p["pos"]
            if z > -.1: continue
            # (le rond de fumée de la gare est une image pleine : même règle) ; .42 : la part visible du sprite
            r = (math.hypot(x, y) - p["taille"] * .42) * foc / -z
            if r < d: d, qui = r, "%s à %.2f s" % (p["nom"], i["t"])
    return d, qui
pire = (1e9, "")
for nom in SCENES:
    if nom.startswith("repos"): continue
    for g in (5, 6, 7): 
        im = scenes.particules([dict(i) for i in jouer(nom)], g); d = proches(im); pire = min(pire, (d[0], nom + ", " + d[1]))
verifie(pire[0] >= 150, "gestes et kills, hors éclat de la bouche", "%.0f px (%s)" % pire)
bouche = min((proches(jouer(n), ())[0], n) for n in ("tir_hanche",))
dit("       (éclat de la bouche, à la hanche : %.0f px ; il dure 0,3 s comme sur les autres Sheriffs)" % bouche[0])
n = {}
for k in range(6): n[k] = max(len(i["part"]) for i in jouer(scene=({"serie": k}, [], 14)))
verifie(max(n.values()) <= 20, "au repos, 14 s, par série", str(n))
im = jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.7, "tir"), (.7, "kill")], 1.9))
q = {p["nom"] for i in im for p in i["part"]}; verifie(q <= {"SheriffLastTrainTir"}, "en visée, tirs et kills : seulement l'éclat de la bouche", str(q))
im = jouer(scene=({"serie": 4}, [(0, "tir"), (0, "kill"), (.05, "ads", True)], 1))
reste = [(i["t"], p["nom"]) for i in im for p in i["part"] if p["nom"] != "SheriffLastTrainTir" and i["fov"] < 76]
verifie(not reste, "viser efface la vapeur déjà partie", str(reste[:3]))

dit("4. RIEN DE CRÉÉ PENDANT UN TIR")
c = json.loads(m('''
local function compte(evts, duree, t0, opt) local o, actif = {}, false
	MESURES.vivants = setmetatable({}, { __newindex = function(t, k, v) rawset(t, k, v) if actif then o[k._c] = (o[k._c] or 0) + 1 end end })
	JOUER(opt or {}, evts, duree, function(J, t, n) if t <= t0 then actif = t + 1 / 60 > t0 - 1e-6 end end)
	setmetatable(MESURES.vivants, nil)
	local s = {} for k, v in pairs(o) do s[#s + 1] = string.format('"%s":%d', k, v) end return "{" .. table.concat(s, ",") .. "}" end
return "[" .. table.concat({ compte({ { 0.5, "tir" }, { 0.85, "tir" }, { 1.2, "tir" } }, 2, 0.49), compte({ { 0.5, "tir" }, { 0.5, "kill" } }, 3, 0.49, { serie = 4 }), compte({ { 0.5, "inspect" }, { 5.5, "inspect" } }, 11, 5.49) }, ",") .. "]"'''))
for q, x in zip(("trois tirs", "tir et 5e kill", "seconde inspection"), c): verifie(set(x) <= {"Sound"}, q + " : aucune pièce, aucun émetteur", "créés : " + (", ".join("%d %s" % (v, k) for k, v in x.items()) or "rien") + " (sons : la banque commune d'OutilsPremium)")

dit("5. GESTE COUPÉ : repris en 0,12 s au plus ; INSPECTION RELANCÉE : pas de saut")
def vitesses(im, n0="Roue_G_1"):
    return None
pire = (0, "")
for t0 in [.1 + .11 * k for k in range(43)]:
    for act in ((t0, "ads", True), (t0, "recharge")):
        im = jouer(scene=({}, [(0, "inspect"), act], t0 + .4)); t_fin = t0
        for i in im:
            if i["t"] <= t0 + .36 and (abs(i["roues"] / 90 - round(i["roues"] / 90)) > 1e-3 or any(k[0] == "+" and v[-1] < .9 for k, v in i["pieces"].items())): t_fin = i["t"]
        pire = max(pire, (t_fin - t0, "%s à %.2f s" % (act[1], t0)))
verifie(pire[0] <= .121, "roues sur leur quart, rails éteints", "%.3f s (%s)" % pire)
def saut(im, a, b):
    """plus grand déplacement d'une image à l'autre (studs, sur l'arme) des pièces mobiles entre a et b"""
    d = 0; prec = None
    for i in im:
        if a <= i["t"] <= b:
            Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])); x = {n: (Wi @ M4(i["pieces"][n]))[:3] @ np.append(centre.get("Axe" + n, outil((0, -.12, .035))) + [0, .05, 0], 1) for n in ("Roue_G_1", "Bielle_G", "BielleAv_D", "Coulisse_D", "Chien")}
            if prec: d = max(d, max(np.abs(x[n] - prec[n]).max() for n in x))
            prec = x
    return d
normal = saut(jouer("inspection"), 0, 4.8); r = max(saut(jouer(scene=({}, [(0, "inspect"), (t, "inspect")], t + .5)), t - .05, t + .3) for t in (.9, 1.5, 2.0, 2.3, 3.5, 3.66, 4.2, 4.79))
verifie(r <= max(normal, .05) * 1.3, "V relancé à huit moments", "pas le plus grand %.3f stud (inspection seule : %.3f)" % (r, normal))

dit("6. CONTACTS : ce qu'on voit tombe sur les sons (15 ms au plus, à 240 images/s)")
def premier(im, f, t0=0): return next((i["t"] for i in im if i["t"] >= t0 - 1e-6 and f(i)), None)
E = {}
I = jouer(scene=({}, [(0, "inspect")], 4.9), pas=1 / 240); C = CT["SL_Inspect"]
ems = lambda im, nom: [e["t"] for i in im for e in i["em"] if e.get("nom") == nom and e["n"] > 0]
E["rails 0,50"] = premier(I, lambda i: any(k[0] == "+" for k in i["pieces"])) - C[0]
v = ems(I, "SheriffLastTrainVapeur")
for k in range(5): E["tchouf %d" % (k + 1)] = min((abs(x - C[1 + k]), x - C[1 + k]) for x in v)[1] if v else 9
E["frein 2,20"] = ems(I, "SheriffLastTrainFrein1")[0] - C[6]
E["roues arrêtées 2,60"] = premier(I, lambda i: abs(i["roues"] - I[-1]["roues"]) < 2, 1) - C[7]
lev = lambda i: math.atan2(*(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Chien"]))[[2, 1], [1, 1]])
E["levier à fond 3,65"] = premier(I, lambda i: lev(i) > .495, 3.5) - C[9]
j = ems(I, "SheriffLastTrainJet"); E["jet 3,70"] = (j[0] - C[10]) if j else 9
X = jouer(scene=({}, [(0, "attente", SOUP)], 1.9), pas=1 / 240); j = ems(X, "SheriffLastTrainJet"); E["pschit 0,90"] = (j[0] - CT["SL_Attente_Soupape"][0]) if j else 9
X = jouer(scene=({}, [(0, "attente", GARE)], 2.5), pas=1 / 240); j = ems(X, "SheriffLastTrainAnneau"); E["rond 0,40"] = (j[0] - CT["SL_Attente_Gare"][0]) if j else 9
E["cran arrière 1,20"] = min((i["roues"], i["t"]) for i in X)[1] - 1.200; E["cran avant 1,55"] = premier(X, lambda i: i["roues"] > -2, 1.35) - 1.550
X = jouer(scene=({}, [(0, "sortie")], 1), pas=1 / 240); j = ems(X, "SheriffLastTrainVapeur"); C = CT["SL_Sortie"]; E["sortie, bouffée 0,42"] = (j[0] - C[1]) if j else 9
E["sortie, levier 0,588"] = premier(X, lambda i: lev(i) > .415, .3) - C[2]; E["sortie, roues arrêtées 0,66"] = premier(X, lambda i: i["roues"] >= 538, .3) - C[3]
X = jouer(scene=({"balles": 0}, [(0, "recharge")], 2.1), pas=1 / 240); C = CT["SL_Recharge"]; j = ems(X, "SheriffLastTrainDouille")
for k in range(6): E["douille %d" % (k + 1)] = (j[k] - C[1 + k]) if len(j) > k else 9
j = ems(X, "SheriffLastTrainVapeur"); E["recharge, tchouf 1,42"], E["recharge, tchouf 1,60"] = [(j[k] - C[14 + k]) if len(j) > k else 9 for k in (0, 1)]
E["recharge, levier 1,80"] = premier(X, lambda i: lev(i) > .415, 1.5) - C[16]
for k, ms in ((3, (0, .205)), (4, (0, .105, .270)), (5, (0, .090, .234, .350))):
    X = jouer(scene=({"serie": k - 1}, [(0, "kill")], 1), pas=1 / 240); j = sorted(set(ems(X, "SheriffLastTrainVapeur") + ems(X, "SheriffLastTrainJet")))
    for q in ms: E["kill %d, %.3f" % (k, q)] = min((abs(x - q), x - q) for x in j)[1] if j else 9
rate = {k: round(1000 * v) for k, v in E.items() if abs(v) > .0151}
verifie(not rate, "%d contacts" % len(E), "le plus loin %.0f ms" % max(abs(1000 * v) for v in E.values()) if not rate else str(rate))

dit("7. LA SÉRIE MONTE (foyer, roues, vapeur)")
prec = None
for k in range(1, 6):
    X = jouer("kill_%d" % k); f = X[-1]; tour = (f["roues"] - X[0]["roues"]) / 360; feu = [round(255 * x) for x in jouer("repos_%d" % k)[30]["foyer"]]; puissance = (tour, feu[0] + feu[1], max(len(i["part"]) for i in X))
    dit("       kill %d : %.2f tours de roues, foyer au repos %s, %d particules au plus, reflet %.2f, lumière %.2f" % (k, tour, feu, puissance[2], f["reflet"], f["lum"]))
    if prec: verifie(puissance[0] > prec[0] and puissance[1] > prec[1] and puissance[2] >= prec[2], "le kill %d est plus fort que le %d" % (k, k - 1))
    prec = puissance
X = jouer(scene=({"serie": 5}, [(.1, "mort")], 1.8)); verifie(X[-1]["foyer"] == jouer("repos_0")[5]["foyer"], "mort : le foyer retombe", "éteint en %.2f s" % (premier(X, lambda i: i["foyer"] == X[-1]["foyer"]) - .1))
tourne = {k: max(i["roues"] for i in jouer(scene=({"serie": k}, [], 9))) for k in range(6)}; verifie(tourne[0] == tourne[1] == tourne[2] == 0, "au repos, les roues ne tournent pas en continu", "tours en 9 s : " + str({k: v / 360 for k, v in tourne.items()}))

if T:
    dit("8. LIGNE DE MIRE (volumes réels) : rien de mobile au-dessus de la mire, tirs rapides compris")
    d = np.load(os.path.join(T, "geo.npz")); mire = outil(F["reperes"]["Visee"])[1]; haut = (-999, "")
    im = jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.70, "tir"), (1.05, "tir"), (1.4, "tir")], 2.4), pas=1 / 120)
    V = {k[:-2]: np.c_[outil(d[k]), np.ones(len(d[k]))] for k in d.files if k.endswith("|v")}
    for i in im:
        Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
        for n in V:
            if n in ("Corps_Carcasse", "Canon", "Guidon") or not re.match("Roue|Biel|Coul|Chien|Detente|Lueur|Barillet|Grue", n): continue
            v = V[n] @ (Wi @ M4(i["pieces"][n]))[:3].T; v = v[abs(v[:, 0]) < .012 * S]
            if len(v): haut = max(haut, ((v[:, 1].max() - mire) / S * 1000, n))
    verifie(haut[0] <= -.5, "pièces mobiles sous la mire", "la plus haute : %s, %.1f mm sous la mire" % (haut[1], -haut[0]))
dit("\n%s" % ("TOUT PASSE" if not RATE[0] else "%d VÉRIFICATION(S) RATÉE(S)" % RATE[0]))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(LIGNES) + "\n")
