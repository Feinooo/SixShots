# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA v3 : LES PREUVES. Charge le VRAI module dans la LuaJIT d'OBS, le joue dans la boucle de la vue en main, et vérifie le contrat.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B banc.py      -> controle.txt"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import scenes, maillage, bras
from scenes import jouer, machine, SCENES, TOUR, GRIFFE
from lua import lire, MODULE, RACINE, FICHE
from maths import HANCHE, outil, S
LIGNES, RATE = [], [0]
def dit(s): LIGNES.append(s); print(s, flush=True)
def verifie(ok, quoi, detail=""):
    if not ok: RATE[0] += 1
    dit("  %s %s%s" % ("OK  " if ok else "RATÉ", quoi, (" : " + detail) if detail else "")); return ok
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
F = json.loads(lire(FICHE)); ICI = os.path.dirname(os.path.abspath(__file__)); CT = json.loads(lire(os.path.join(ICI, "..", "contacts.json")))
AVANT = lire(os.path.join(RACINE, "docs", "skins_v2", "gestes", "andromeda", "AnimsSheriffAndromeda.lua"))
m = machine(); src = lire(MODULE)

dit("1. CHARGEMENT ET INTERFACE")
manque = m('local o = {} for _, n in ipairs({ "SONS", "son", "sonKill", "IMAGES", "TRAINEE", "GESTES", "SORTIE", "INSPECT", "ATTENTES", "offsets", "recharge", "nettoyer", "kill", "tir", "tirDistant", "chauffer" }) do if ANIMS[n] == nil then o[#o + 1] = n end end return table.concat(o, " ")')
verifie(manque == "", "le module se charge, l'interface est complète", manque)
champs = lambda s: set(re.findall(r"^(?:function )?M\.(\w+)", s, re.M)); P = lire(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsSheriffSwitchback.lua"))
verifie(not champs(P) - champs(src), "tout ce que SWITCHBACK expose y est", " ".join(sorted(champs(P) - champs(src))))
noms = m('local o = {} for n in pairs(ANIMS.GESTES) do o[#o + 1] = n end table.sort(o) return table.concat(o, " ")').split(); verifie(len(noms) == 4 and all("SheriffAndromeda" in n for n in noms), "noms des gestes", " ".join(noms))
T10 = sorted(set(re.findall(r"Color3\.fromRGB\((\d+), (\d+), (\d+)\)", src)), key=lambda c: tuple(map(int, c))); verifie(len(T10) <= 10, "%d teintes de référence (10 au plus)" % len(T10), " / ".join(",".join(c) for c in T10))
ids_ = lambda t: re.findall(r'rbxassetid://(\d+)"', t[t.index("M.SONS = {"):t.index("\n}\n", t.index("M.SONS = {"))]); verifie(len(ids_(src)) == 13 and len(set(ids_(src))) == 13 and "0" not in ids_(src), "treize sons, tous remplis", "repris de la v2 : %d" % len(set(ids_(src)) & set(ids_(AVANT))))
volt = lambda t: re.sub(r"attente\w+", "attente", re.search(r"local VOL = \{([^}]*)\}", t)[1]); verifie(volt(src) == volt(AVANT), "volumes : ceux de la v2")
reste = sorted(set(re.findall(r"\b\w*(?:[Gg]yro|GYRO|[Gg]alaxie_|[Pp]lanete|PLANETE|[Cc]roissant|[Cc]onstellation|[Nn]oeud)\w*|\bOR\b|\bAnneau_[12]\b", re.sub(r"--[^\n]*", "", src)))); verifie(not reste, "plus rien qui pilote les anciennes pièces (gyroscope, planètes, galaxies, croissant, or)", " ".join(reste))
cite = {n for n in re.findall(r'"((?:Corps_|Barillet|Griffe|Chien|Detente|Grue)\w*)"', src)} | set(re.findall(r"^\t(\w+) = \{ \[0\]", src, re.M)); verifie(all(any(p.startswith(n) for p in F["triangles"]) for n in cite), "toutes les pièces citées existent dans la fiche", " ".join(sorted(cite)))
cles_ = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do local k, z = g.droite, 0 for i = 2, 7 do z = z + math.abs(k[#k][i]) end local z0 = 0 for i = 2, 7 do z0 = z0 + math.abs(k[1][i]) end o[#o + 1] = string.format(\'"%s":[%g,%g,%g,%g]\', n, k[1][1], k[#k][1], z0, z) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(all(v[3] == 0 and v[1] == 1 and v[0] == 0 and (v[2] == 0 or n.startswith("sortie")) for n, v in cles_.items()), "chaque piste part de 0 (sauf la sortie, qui monte d'en bas) et finit exactement à 0")
def bloc(t, a, b): i = t.index(a); return re.sub(r"\s*--[^\n]*", "", t[i:t.index(b, i)])
verifie(bloc(src, "function M.recharge(p)", "\nend") == bloc(P, "function M.recharge(p)", "\nend"), "recharge : le même trajet de la main, au nombre près, que SWITCHBACK")
bl = json.loads(m('local g = ANIMS.GESTES[ANIMS.SORTIE] return string.format("[%.6g,%.6g,%.6g,%.6g]", g.duree, g.bloque, g.cale * g.duree, g.chien * g.duree)'))
verifie(abs(bl[0] - .6) < 1e-6 and bl[1] == .40 and "bloque = 0.40" in P, "sortie : 0,60 s, et le premier tir possible à 0,40 s comme les autres Sheriffs (équité)", "calée %.3f, chien %.3f" % (bl[2], bl[3]))

dit("2. LA GRIFFE ET LE TOUR, à chaque image, à quatre cadences")
rot = lambda a, c: (lambda R: np.vstack([np.c_[R, c - R @ c], [0, 0, 0, 1]]))(np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]))
AG, AA = outil(F["reperes"]["AxeGriffe"]), outil(F["reperes"]["AxeAnneau"]); pire, RESTE, vg, vt, maxg, hors = 0, {}, (0, ""), (0, ""), 0, 0
for nom in SCENES:
    if nom.startswith("repos"): continue
    for pas in ({"pas": 1 / 30}, {"pas": 1 / 60}, {"pas": 1 / 144}, {"pas": 1 / 60, "pasHasard": True, "graine": 11}):
        o, ev, duree, *_ = SCENES[nom]; im = jouer(scene=(o, ev, duree + 1.2), **pas); prec = None
        for i in im:
            W = M4(i["pieces"]["Corps_Carcasse"]); G_ = np.linalg.inv(W) @ M4(i["pieces"]["Griffe"]); pire = max(pire, np.abs(G_ - rot(-math.radians(i["griffe"]), AG)).max()); maxg = max(maxg, i["griffe"]); hors = min(hors, i["griffe"])
            for n in ("Corps_Canon", "Corps_Crosse", "Corps_Anneau", "Detente"): pire = max(pire, np.abs(np.linalg.inv(W) @ M4(i["pieces"][n]) - np.eye(4))[:3, :3 if n == "Detente" else 4].max() if n != "Detente" else 0)
            if prec is not None:
                dt = max(i["t"] - prec[0], 1e-6); vg = max(vg, (abs(i["griffe"] - prec[1]) / dt, "%s %.2f s" % (nom, i["t"]))); d = (i["tour"] - prec[2] + 180) % 360 - 180; vt = max(vt, (abs(d) / dt, "%s %.2f s" % (nom, i["t"])))
            prec = (i["t"], i["griffe"], i["tour"])
        f = im[-1]; W = M4(f["pieces"]["Corps_Carcasse"]); ch = np.linalg.inv(W) @ M4(f["pieces"]["Chien"])
        q = dict(pose=abs(W - HANCHE).max() if not o.get("ads") else 0, chien=abs(math.atan2(ch[2, 1], ch[1, 1]) - .42), ciel=abs(f["ciel"] - 1), griffe=f["griffe"], tour=abs(f["tour"]) + f["ecart"])
        for k, v in q.items(): RESTE[k] = max(RESTE.get(k, 0), v)
        if max(q.values()) > 2e-3: dit("       %s %s : %s" % (nom, pas, q))
verifie(pire < 1e-4, "la griffe tourne sur l'axe de la fiche ; le reste de l'arme tourne d'un bloc autour de l'anneau", "écart le plus grand %.1e stud" % pire)
verifie(0 <= hors and maxg <= 108, "la griffe reste dans sa course (100 degrés, 8 de rebond sur la butée)", "de %.1f à %.1f degrés" % (hors, maxg))
verifie(vt[0] < 2700, "le tour", "vitesse la plus grande %.0f degrés par seconde (%s) ; le karambit de la vidéo : 1 941" % vt); dit("       la griffe : %.0f degrés par seconde au plus (%s)" % vg)
verifie(max(RESTE.values()) < 2e-3, "tout finit à sa place", ", ".join("%s %.1e" % x for x in RESTE.items()))
G = maillage.charger()

dit("2 bis. VITESSE ET FLUIDITÉ à 60 images par seconde")
dit("       Saut : l'image où l'arme tourne (ou se déplace) 2,5 fois plus que l'image d'avant ET celle d'après. Mou : la plus longue plage sous 25 degrés/s et 40 px/s avant le retour au repos.")
bouts = np.c_[outil(np.array([(0, -.2355, .06), (0, .0516, -.0928), (0, .05, .075)])), np.ones(3)]
for nom in ("sortie", "inspection", "attente_tour", "attente_griffe"):
    im = [i for i in jouer(nom) if i["t"] >= -1e-6]; W = [M4(i["pieces"]["Corps_Carcasse"]) for i in im]; a = np.array([math.degrees(math.acos(np.clip((np.trace(x[:3, :3].T @ y[:3, :3]) - 1) / 2, -1, 1))) for x, y in zip(W, W[1:])])
    p = np.array([[(643.5 * c[0] / -min(c[2], -.3), 643.5 * c[1] / -min(c[2], -.3)) for c in (bouts @ w[:3].T)] for w in W]); vu = (np.abs(p[..., 1]) < 540).any(1); d = np.linalg.norm(np.diff(p, axis=0), axis=2).max(1) * (vu[1:] & vu[:-1])
    g = np.abs(np.diff([i["griffe"] for i in im])); saut = ["%.2f s : %.0f %s" % (im[k]["t"], v[k], u) for v, s_, u in ((a, 8, "degrés"), ) for k in range(1, len(v) - 1) if v[k] > s_ and v[k] > 2.5 * max(v[k - 1], v[k + 1])]
    lent = (a * 60 < 25) & (d * 60 < 40) & (g * 60 < 25); b = np.nonzero(~lent & (np.array([i["t"] for i in im[1:]]) > .03))[0]; fin = b.max(); c, mou = 0, (0, 0)
    for k in range(b.min(), fin): c = c + 1 if lent[k] else 0; mou = max(mou, (c, k))
    verifie(not saut and a.max() * 60 < 2700, nom, "%.0f degrés/s au plus (%.0f par image, à %.2f s) ; %s ; tenue la plus longue %.2f s (jusqu'à %.2f) ; immobile à partir de %.2f s ; hors de l'écran : %d image(s)" % (a.max() * 60, a.max(), im[int(a.argmax())]["t"], "aucun saut" if not saut else "SAUTS " + ", ".join(saut), mou[0] / 60, im[mou[1]]["t"], im[fin]["t"] + 1 / 60, (~vu).sum()))

dit("3. ÉTOILES : jamais à moins de 150 px du réticule (1080p), rien en visée, rien au repos")
def proches(im, sauf=("SheriffAndromedaTir",)):
    d, qui = 1e9, ""
    for i in im:
        foc = 540 / math.tan(math.radians(i["fov"] / 2))
        for p in i["part"]:
            if p["nom"] in sauf or p["alpha"] < .03: continue
            x, y, z = p["pos"]
            if z > -.1: continue
            r = (math.hypot(x, y) - p["taille"] * .5) * foc / -z
            if r < d: d, qui = r, "%s à %.2f s" % (p["nom"], i["t"])
    return d, qui
pire, nb = (1e9, ""), {}
for nom in SCENES:
    if nom.startswith("repos"): continue
    im = jouer(nom); d = proches(im); pire = min(pire, (d[0], nom + ", " + d[1])); nb[nom] = max(sum(p["nom"] != "SheriffAndromedaTir" for p in i["part"]) for i in im)
verifie(pire[0] >= 149, "gestes et kills, hors éclat de la bouche", "%.0f px (%s)" % pire); dit("       étoiles au plus par scène : " + ", ".join("%s %d" % x for x in nb.items()))
n = {k: max(len(i["part"]) for i in jouer(scene=({"serie": k}, [], 14))) for k in range(6)}; verifie(max(n.values()) == 0, "au repos, 14 s, par série : aucune (rien à calculer)", str(n))
im = jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.7, "tir"), (.7, "kill")], 1.9)); q = {p["nom"] for i in im for p in i["part"]}; verifie(q <= {"SheriffAndromedaTir"}, "en visée, tirs et kills : seulement l'éclat de la bouche", str(q))
im = jouer(scene=({"serie": 4}, [(0, "tir"), (0, "kill"), (.05, "ads", True)], 1)); reste = [(i["t"], p["nom"]) for i in im for p in i["part"] if p["nom"] != "SheriffAndromedaTir" and i["fov"] < 76]; verifie(not reste, "viser efface les étoiles déjà parties", str(reste[:3]))

dit("4. RIEN DE CRÉÉ PENDANT UN TIR")
c = json.loads(m('''
local function compte(evts, duree, t0, opt) local o, actif = {}, false
	MESURES.vivants = setmetatable({}, { __newindex = function(t, k, v) rawset(t, k, v) if actif then o[k._c] = (o[k._c] or 0) + 1 end end })
	JOUER(opt or {}, evts, duree, function(J, t, n) if t <= t0 then actif = t + 1 / 60 > t0 - 1e-6 end end)
	setmetatable(MESURES.vivants, nil)
	local s = {} for k, v in pairs(o) do s[#s + 1] = string.format('"%s":%d', k, v) end return "{" .. table.concat(s, ",") .. "}" end
return "[" .. table.concat({ compte({ { 0.5, "tir" }, { 0.85, "tir" }, { 1.2, "tir" } }, 2, 0.49), compte({ { 0.5, "tir" }, { 0.5, "kill" } }, 3, 0.49, { serie = 3 }), compte({ { 0.5, "tir" }, { 0.5, "kill" } }, 3, 0.49, { serie = 4 }), compte({ { 0.5, "inspect" } }, 6, 0.49) }, ",") .. "]"'''))
for q, x in zip(("trois tirs", "tir et 4e kill", "tir et 5e kill", "une inspection"), c): verifie(set(x) <= {"Sound"}, q + " : aucune pièce, aucun émetteur", "créés : " + (", ".join("%d %s" % (v, k) for k, v in x.items()) or "rien") + " (sons : la banque commune)")

dit("5. GESTE COUPÉ : repris en 0,12 s au plus ; INSPECTION RELANCÉE : pas de saut")
lev = lambda i: math.atan2(*(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Chien"]))[[2, 1], [1, 1]])
pire = (0, "")
for t0 in [.1 + .15 * k for k in range(32)]:
    for act in ((t0, "ads", True), (t0, "recharge")):
        im = jouer(scene=({}, [(0, "inspect"), act], t0 + .4)); tf = t0
        for i in im:
            if t0 < i["t"] <= t0 + .36 and act[1] == "ads" and any(p["nom"] != "SheriffAndromedaTir" for p in i["part"]): tf = i["t"]
        pire = max(pire, (tf - t0, "%s à %.2f s" % (act[1], t0)))
verifie(pire[0] <= .121, "on vise pendant l'inspection : plus une étoile", "%.3f s (%s)" % pire)
def secousse(im, a, b):
    """plus grand déplacement d'une image à l'autre (studs) de la bouche, du bout de la griffe, du chien : repère de la caméra"""
    d, prec, qui = 0, None, ""
    for i in im:
        if a <= i["t"] <= b:
            x = {n: (M4(i["pieces"][n])[:3] @ np.append(outil(np.array(p)), 1)) for n, p in (("Corps_Canon", (0, -.2355, .06)), ("Griffe", F["griffe"]["pointe"]), ("Chien", (0, .05, .075)), ("Barillet", (0, -.018, .067)))}
            if prec:
                for n in x:
                    e = np.linalg.norm(x[n] - prec[n])
                    if e > d: d, qui = e, "%s à %.2f s" % (n, i["t"])
            prec = x
    return d, qui
normal = secousse(jouer("inspection"), 0, 3.0); L = [secousse(jouer(scene=({}, [(0, "inspect"), (float(t), "inspect")], t + .5)), t - .05, t + .3) + ("relancée à %.2f" % t,) for t in np.arange(.06, 2.99, .06)]; r = max(L)
verifie(r[0] <= normal[0] * 1.6, "V relancé à %d moments" % len(L), "pas le plus grand %.2f stud (%s, %s) ; inspection seule : %.2f (%s) ; au-dessus de l'inspection seule : %d moment(s)" % (r + normal + (sum(x[0] > normal[0] * 1.05 for x in L),)))
for quoi, act in (("tir pendant l'attente du tour", "tir"), ("visée pendant l'inspection", "ads"), ("recharge pendant l'inspection", "recharge")):
    w_ = []
    for t0 in np.arange(.05, 1.0 if act == "tir" else 2.9, .05):
        im = jouer(scene=({}, [(0, "attente", TOUR) if act == "tir" else (0, "inspect"), (float(t0), act) + ((True,) if act == "ads" else ())], t0 + .5)); f = [i["t"] - t0 for i in im if i["t"] > t0 and (i["ecart"] > 1e-3 or abs((i["tour"] + 180) % 360 - 180) > .5 or (act == "ads" and i["griffe"] > .5))]; w_.append((max(f, default=0), t0))
    verifie(max(w_)[0] <= .18, quoi + " : le tour est rentré" + (", la griffe aussi" if act == "ads" else ""), "%.3f s au plus (coupé à %.2f)" % max(w_))

dit("6. CONTACTS : ce qu'on voit tombe sur les sons (15 ms au plus, à 240 images/s)")
E = {}; lev = lambda i: math.atan2(*(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Chien"]))[[2, 1], [1, 1]])
for nom, son in (("sortie", "SA_Sortie"), ("inspection", "SA_Inspect"), ("attente_tour", "SA_Attente_A"), ("attente_griffe", "SA_Attente_B")):
    o, ev, duree, *_ = SCENES[nom]; X = jouer(scene=(o, ev, duree), pas=1 / 240); X = [i for i in X if i["t"] >= 0]; T = np.array([i["t"] for i in X]); g = np.array([i["griffe"] for i in X]); to = np.array([abs(i["tour"]) for i in X]); y = np.array([M4(i["pieces"]["Corps_Carcasse"])[1, 3] for i in X]); ta = np.array([math.asin(M4(i["pieces"]["Corps_Carcasse"])[1, 2]) for i in X]); em_ = [e["t"] for i in X for e in i["em"] if e["n"] > 0 and e["nom"] == "SheriffAndromedaEtoile"]
    for l in CT["GESTES"][son]:
        mot, t0 = l[0], l[1]; n_ = "%s, %s %s" % (nom, mot, t0)
        if mot == "GRIFFE": k = np.nonzero((T > t0 - .1) & (g >= g[(T > t0 - .1) & (T < t0 + .12)].max() * .97))[0][0]; E[n_] = T[k] - t0
        elif mot == "griffe": k = np.nonzero((T > t0 - .1) & (g < 1))[0][0]; E[n_] = T[k] - t0
        elif mot == "tour": a = np.nonzero((T > t0 - .1) & (to > .01))[0][0]; b = np.nonzero((T > t0 + .1) & (to < .01))[0][0]; E[n_ + " part"] = T[a] - t0; E[n_ + " finit"] = T[b] - l[2]
        elif mot in ("cale", "CALE"): q = np.abs(T - t0) < .05; k = np.nonzero(q)[0][y[q].argmin()]; E[n_] = T[k] - t0 if 0 < y[q].argmin() < q.sum() - 1 else 9
        elif mot == "chien": E[n_] = T[np.nonzero([t > t0 - .2 and lev(i) > .415 for t, i in zip(T, X)])[0][0]] - t0
        elif mot == "etoile": E[n_] = min((x - t0 for x in em_), key=abs)
        elif mot == "crans":
            for c_, t1 in enumerate(t0): cr = np.array([i["crans"] for i in X]); E["%s, cran %d" % (nom, c_ + 1)] = T[np.nonzero((T > t1 - .06) & ((cr >= 60 * (c_ + 1) - 4) | ((c_ == 5) & (cr < 1))))[0][0]] - t1
X = jouer(scene=({"balles": 0}, [(0, "recharge")], 2.1), pas=1 / 240); sort = lambda i, k: np.linalg.norm((np.linalg.inv(M4(i["pieces"]["Barillet"])) @ M4(i["pieces"]["Barillet_Cartouche_%d" % k]))[:3, 3]) > 1e-3
rentre = sorted(max(b["t"] for a, b in zip(X, X[1:]) if sort(a, k) and not sort(b, k)) for k in range(1, 7)); part = sorted(next(i["t"] for i in X if sort(i, k)) for k in range(1, 7))
for k in range(6): E["cartouche %d en place" % (k + 1)] = rentre[k] - (.80 + .10 * k); E["douille %d" % (k + 1)] = part[k] - (.360, .402, .449, .497, .550, .600)[k]
E["recharge, la griffe claque"] = next(i["t"] for i in X if i["t"] > 1.42 and i["griffe"] < 1) - 1.499; E["recharge, chien"] = next(i["t"] for i in X if i["t"] > 1.5 and lev(i) > .415) - 1.80
rate = {k: round(1000 * v) for k, v in E.items() if abs(v) > .0151}; verifie(not rate, "%d contacts" % len(E), "le plus loin %.0f ms" % max(abs(1000 * v) for v in E.values()) if not rate else str(rate))

dit("7. LA SÉRIE MONTE : force des cartes émissives")
prec = None; PL = ("Griffe", "Corps_Canon", "Barillet", "Corps_Anneau"); forces = lambda i: np.array([i["sa"][n][0] for n in PL])
for k in range(6):
    X = np.array([forces(i) for i in jouer("repos_%d" % k)[20:]]); K = [i for i in jouer("kill_%d" % k)] if k else None; moy = X.mean(0)
    dit("       série %d : %s%s%s" % (k, ", ".join("%s %.2f" % x for x in zip(PL, moy)), " ; respire de %.2f à %.2f" % (X[:, 0].min(), X[:, 0].max()) if np.ptp(X[:, 0]) > .1 else "", " ; au kill : griffe ouverte à %.0f degrés, lueur jusqu'à %.2f" % (max(i["griffe"] for i in K), max(forces(i).max() for i in K)) if k else ""))
    if prec is not None: verifie(moy.sum() > prec.sum() + .15 and (np.ptp(X[:, 0]) > .3) == (k == 5), "%d est plus fort que %d" % (k, k - 1))
    prec = moy
X = jouer(scene=({"serie": 5}, [(.1, "mort")], 1.8)); verifie(abs(forces(X[-1]) - (.1, .1, .1, .05)).max() < .01, "mort : le ciel retombe", "éteint en %.2f s" % (next(i["t"] for i in X if forces(i).max() <= .101) - .1))
im = jouer(scene=({}, [(.1 + .4 * k, "tir") for k in range(6)], 2.9)); et = [sum(i["sa"]["Barillet_Cartouche_%d" % k][4] < .5 for k in range(1, 7)) for i in im]; vu = [next(i for i in range(len(im)) if im[i]["t"] > .1 + .4 * k + .35) for k in range(6)]; verifie([et[i] for i in vu] == [5, 4, 3, 2, 1, 0], "une cartouche de moins à chaque balle", "visibles après chaque tir : %s" % [et[i] for i in vu])

dit("8. LIGNE DE MIRE (volumes réels) : rien de mobile au-dessus de la mire, tirs rapides compris")
mire = outil(F["reperes"]["Visee"])[1]; haut = (-999, ""); V = {n: np.c_[outil(np.unique(G[n][0].reshape(-1, 3), axis=0) / 1000), np.ones(len(np.unique(G[n][0].reshape(-1, 3), axis=0)))] for n in G if re.match("Griffe|Chien|Detente|Barillet|Grue", n)}
im = jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.70, "tir"), (1.05, "tir"), (1.4, "tir")], 2.4), pas=1 / 120)
for i in im:
    Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
    for n in V: haut = max(haut, (((V[n] @ (Wi @ M4(i["pieces"][n]))[:3].T)[:, 1].max() - mire) / S * 1000, n))
    for n, q in i["pieces"].items():
        if n[0] == "+": haut = max(haut, (((Wi @ M4(q["cf"]))[1, 3] + q["t"][1] / 2 - mire) / S * 1000, n))
verifie(max(i["griffe"] for i in im) < .01, "en visée, kills compris : la griffe ne bouge pas")
verifie(haut[0] <= -.5, "pièces mobiles et lumières sous la mire", "la plus haute : %s, %.1f mm sous la mire" % (haut[1], -haut[0]))

dit("9. LE BRAS (boîte de 0,58 x 0,56) : points de l'arme DANS la boîte, à moins de 0,12 stud sous une face tournée vers l'oeil : on la VERRAIT entrer ; la crosse et l'anneau ont droit à la main")
for nom in ("sortie", "inspection", "attente_tour", "attente_griffe"):
    vus = [v for v in bras.scene(nom) if v[1] > 12]; verifie(len(vus) <= 3, nom, "on la verrait entrer : %s" % (", ".join("%.2f s (%d points, %s)" % v for v in vus) or "jamais"))
dit("\n%s" % ("TOUT PASSE" if not RATE[0] else "%d VÉRIFICATION(S) RATÉE(S)" % RATE[0]))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(LIGNES) + "\n")
