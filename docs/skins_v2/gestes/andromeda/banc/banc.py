# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA : LES PREUVES. Charge le VRAI module dans la LuaJIT d'OBS, le joue dans la boucle de la vue en main, et vérifie le contrat.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B banc.py      -> controle.txt"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import scenes, maillage
from scenes import jouer, machine, SCENES, RONDE, ALIGN
from lua import lire, MODULE, RACINE, FICHE
from maths import HANCHE, outil, S
LIGNES, RATE = [], [0]
def dit(s): LIGNES.append(s); print(s, flush=True)
def verifie(ok, quoi, detail=""):
    if not ok: RATE[0] += 1
    dit("  %s %s%s" % ("OK  " if ok else "RATÉ", quoi, (" : " + detail) if detail else "")); return ok
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
F = json.loads(lire(FICHE)); CT = {k: dict((n, t) for t, n in v) for k, v in json.loads(lire(os.path.join(RACINE, "audio", "skins_v2", "andromeda", "contacts.json"))).items()}
m = machine(); src = lire(MODULE)

dit("1. CHARGEMENT ET INTERFACE")
manque = m('local o = {} for _, n in ipairs({ "SONS", "son", "sonKill", "IMAGES", "TRAINEE", "GESTES", "SORTIE", "INSPECT", "ATTENTES", "offsets", "recharge", "nettoyer", "kill", "tir", "tirDistant", "chauffer" }) do if ANIMS[n] == nil then o[#o + 1] = n end end return table.concat(o, " ")')
verifie(manque == "", "le module se charge, l'interface est complète", manque)
champs = lambda s: set(re.findall(r"^(?:function )?M\.(\w+)", s, re.M)); P = lire(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsSheriffLastTrain.lua"))
verifie(not champs(P) - champs(src), "tout ce que le LAST TRAIN expose y est", " ".join(sorted(champs(P) - champs(src))))
noms = m('local o = {} for n in pairs(ANIMS.GESTES) do o[#o + 1] = n end table.sort(o) return table.concat(o, " ")').split(); verifie(len(noms) == 4 and all("SheriffAndromeda" in n for n in noms), "noms des gestes", " ".join(noms))
T10 = sorted(set(re.findall(r"Color3\.fromRGB\((\d+), (\d+), (\d+)\)", src)), key=lambda c: tuple(map(int, c))); verifie(len(T10) <= 10, "%d teintes de référence (10 au plus)" % len(T10), " / ".join(",".join(c) for c in T10))
ids = json.loads(lire(os.path.join(RACINE, "docs", "skins_v2", "identifiants.json")))["sons"]; dans = dict(re.findall(r'(SA_\w+)[^\n]*', "") or []); dans = {n: i for i, n in re.findall(r'rbxassetid://(\d+)",? *-- (SA_\w+)', src)}; k_ = re.search(r"kills = \{([^}]*)\}", src)[1]
dans.update({"SA_Kill_%d" % (i + 1): x for i, x in enumerate(re.findall(r"rbxassetid://(\d+)", k_))}); faux = [n for n, i in dans.items() if str(ids.get(n)) != i]; verifie(len(dans) == 12 and not faux, "identifiants des sons = docs/skins_v2/identifiants.json", "%d sons%s" % (len(dans), (", faux : " + " ".join(faux)) if faux else ""))
cles_ = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do local k, z = g.droite, 0 for i = 2, 7 do z = z + math.abs(k[#k][i]) end local z0 = 0 for i = 2, 7 do z0 = z0 + math.abs(k[1][i]) end o[#o + 1] = string.format(\'"%s":[%g,%g,%g,%g]\', n, k[1][1], k[#k][1], z0, z) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(all(v[3] == 0 and v[1] == 1 and v[0] == 0 and (v[2] == 0 or n.startswith("sortie")) for n, v in cles_.items()), "chaque piste part de 0 (sauf la sortie, qui monte d'en bas) et finit exactement à 0")
def bloc(t, a, b): i = t.index(a); return re.sub(r"\s*--[^\n]*", "", t[i:t.index(b, i)])
verifie(bloc(src, "function M.recharge(p)", "\nend") == bloc(P, "function M.recharge(p)", "\nend"), "recharge : le même trajet de la main, au nombre près, que le LAST TRAIN")
so = lambda t: re.sub(r"\s", "", bloc(t, "duree = 0.85", "\n\t},")); verifie(so(src) == so(P), "sortie : mêmes durées, mêmes clés que le LAST TRAIN")

dit("2. LE GYROSCOPE ET LA GALAXIE, à chaque image, à quatre cadences")
B = lambda q: np.array([-q[0], q[2], q[1]]) / np.linalg.norm(q)
piv = {p["pieces"][0]: p for p in F["pivots"]}; AX = [B(piv[n]["axe"]) for n in ("Anneau_1", "Anneau_2", "Planete")]; C0 = outil(F["reperes"]["AxePlanete"])
def tour(c, u, d):
    a = math.radians(d); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(4); R[:3, :3] += math.sin(a) * K + (1 - math.cos(a)) * K @ K; R[:3, 3] = c - R[:3, :3] @ c; return R
pire, RESTE, saut, sens = 0, {}, 0, 0
for nom in SCENES:
    if nom.startswith("repos"): continue
    for pas in ({"pas": 1 / 30}, {"pas": 1 / 60}, {"pas": 1 / 144}, {"pas": 1 / 60, "pasHasard": True, "graine": 11}):
        o, ev, duree, *_ = SCENES[nom]; im = jouer(scene=(o, ev, duree + 1.2), **pas); prec = None
        for i in im:
            Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])); X = {n: Wi @ M4(i["pieces"][n]) for n in ("Anneau_1", "Anneau_2", "Planete", "Galaxie_G", "Galaxie_D")}
            for n in ("Anneau_1", "Anneau_2", "Planete"): pire = max(pire, np.abs((X[n] @ np.append(C0, 1))[:3] - C0).max())        # le centre ne bouge pas d'un cheveu
            for k, n in enumerate(("Anneau_1", "Anneau_2")): pire = max(pire, np.abs(X[n][:3, :3] @ AX[k] - AX[k]).max())              # chacun tourne sur SON axe
            for n, s_ in (("Galaxie_G", 1), ("Galaxie_D", -1)): pire = max(pire, np.abs(X[n] - tour(outil(F["reperes"]["Axe" + n]), B(piv[n]["axe"]), s_ * i["galaxie"])).max())
            if prec is not None:
                dt = i["t"] - prec[0]; d = max(abs(i["gyro"][k] - prec[1][k]) for k in range(3)); saut = max(saut, d / max(dt, 1e-6))
            prec = (i["t"], i["gyro"])
        f = im[-1]; W = M4(f["pieces"]["Corps_Carcasse"]); ch = np.linalg.inv(W) @ M4(f["pieces"]["Chien"])
        r = dict(pose=abs(W - HANCHE).max() if not o.get("ads") else 0, chien=abs(math.atan2(ch[2, 1], ch[1, 1]) - .42), ciel=abs(f["ciel"] - 1))
        for k, v in r.items(): RESTE[k] = max(RESTE.get(k, 0), v)
        if max(r.values()) > 2e-3: dit("       %s %s : %s" % (nom, pas, r))
verifie(pire < 1e-4, "anneaux, planète, galaxies : chacun sur son axe de la fiche, centre fixe", "écart le plus grand %.1e stud" % pire)
verifie(saut < 2600, "jamais un saut d'angle", "vitesse la plus grande %.0f degrés par seconde" % saut)
verifie(max(RESTE.values()) < 2e-3, "tout finit : pose, chien, ciel", ", ".join("%s %.1e" % x for x in RESTE.items()))
G = maillage.charger(); cg = np.array([0, -112, 32.7]); ray = {n: np.linalg.norm(G[n][0].reshape(-1, 3) - cg, axis=1) for n in ("Planete", "Anneau_1", "Anneau_2")}
def plus_pres(n):                                       # distance du centre à chaque face des pièces fixes (points serrés)
    P = G[n][0]; q = [P.reshape(-1, 3)]; a = np.linspace(0, 1, 9)
    for u in a:
        for v in a:
            if u + v <= 1: q.append(P[:, 0] + (P[:, 1] - P[:, 0]) * u + (P[:, 2] - P[:, 0]) * v)
    return np.linalg.norm(np.concatenate(q) - cg, axis=1).min()
libre = min(plus_pres(n) for n in ("Corps_Canon", "Corps_Croissant", "Corps_Carcasse", "Barillet", "Grue"))
verifie(ray["Planete"].max() < ray["Anneau_1"].min() and ray["Anneau_1"].max() < ray["Anneau_2"].min() and ray["Anneau_2"].max() < libre, "rien ne se touche, quels que soient les angles", "planète %.1f mm, anneau 1 %.1f à %.1f, anneau 2 %.1f à %.1f, pièces fixes à %.1f" % (ray["Planete"].max(), ray["Anneau_1"].min(), ray["Anneau_1"].max(), ray["Anneau_2"].min(), ray["Anneau_2"].max(), libre))

dit("3. ÉTOILES : jamais à moins de 150 px du réticule (1080p), rien en visée, 20 au plus au repos")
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
n = {k: max(len(i["part"]) for i in jouer(scene=({"serie": k}, [], 14))) for k in range(6)}; verifie(max(n.values()) <= 20 and max(n[k] for k in range(5)) == 0 and 0 < n[5] <= 6, "au repos, 14 s, par série", str(n))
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
    """plus grand déplacement d'une image à l'autre (studs, sur l'arme) du bord des pièces du ciel"""
    d, prec, qui = 0, None, ""
    for i in im:
        if a <= i["t"] <= b:
            Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])); x = {n: (Wi @ M4(i["pieces"][n]))[:3] @ np.append(outil(np.array(p) / 1000), 1) for n, p in (("Anneau_1", (0, -112, 46)), ("Anneau_2", (0, -112, 49.5)), ("Planete", (9, -112, 32.7)), ("Galaxie_G", (12, 26.6, 57)), ("Chien", (0, 50, 80)), ("Barillet", (0, -18, 67)))}
            if prec:
                for n in x:
                    e = np.abs(x[n] - prec[n]).max()
                    if e > d: d, qui = e, "%s à %.2f s" % (n, i["t"])
            prec = x
    return d, qui
normal = secousse(jouer("inspection"), 0, 4.8); r = max(secousse(jouer(scene=({}, [(0, "inspect"), (t, "inspect")], t + .5)), t - .05, t + .3) + ("relancée à %.2f" % t,) for t in (.3, .6, .9, 1.3, 1.5, 2.0, 2.36, 2.9, 3.5, 3.7, 4.2, 4.79))
verifie(r[0] <= normal[0] * 1.1, "V relancé à douze moments", "pas le plus grand %.3f stud (%s, %s) ; inspection seule : %.3f (%s)" % (r + normal))
im = jouer(scene=({}, [(0, "attente", RONDE), (.5, "tir")], 1.5)); verifie(max(abs(x) for x in im[-1]["gyro"][3:]) < 400, "tir pendant une attente : les anneaux reprennent leur élan")

dit("6. CONTACTS : ce qu'on voit tombe sur les sons (15 ms au plus, à 240 images/s)")
E = {}
AL = json.loads(m("local a = ANIMS.formules.aligne return string.format('[%.9g,%.9g]', a[1], a[2])")); cale = lambda i, k: abs((i["gyro"][k] - AL[k] + 90) % 180 - 90) < .05 and abs(i["gyro"][3 + k]) < 1
def arret(im, k, t, large=.12): return min((i["t"] for i in im if abs(i["t"] - t) < large and cale(i, k)), default=9)
flash = lambda im, t: max((i for i in im[1:] if abs(i["t"] - t) < .05), key=lambda i: i["eclat"] - im[im.index(i) - 1]["eclat"])["t"]
ems = lambda im: [(e["t"], e["nom"]) for i in im for e in i["em"] if e["n"] > 0 and e["nom"] == "SheriffAndromedaEtoile"]
pres = lambda L, t: min((abs(x - t), x - t) for x, _ in L)[1] if L else 9
X = jouer(scene=({}, [(0, "sortie")], 1), pas=1 / 240); C = CT["SA_Sortie"]; E["sortie, anneaux calés"] = max(arret(X, k, C["CALE"]) for k in (0, 1)) - C["CALE"]; E["sortie, ciel"] = flash(X, C["CALE"]) - C["CALE"]; E["sortie, chien"] = next(i["t"] for i in X if i["t"] > .3 and lev(i) > .415) - C["chien"]
E["sortie, anneaux partent"] = next(b["t"] for a, b in zip(X, X[1:]) if b["t"] > .01 and b["gyro"][0] - a["gyro"][0] > 1) - C["anneaux (début)"]
X = jouer(scene=({}, [(0, "inspect")], 4.9), pas=1 / 240); C = CT["SA_Inspect"]; E["inspection, anneaux calés"] = max(arret(X, k, C["cale1"]) for k in (0, 1)) - C["cale1"]; L = ems(X)
for k in range(1, 5): E["inspection, étoile %d" % k] = pres(L, C["etoiles %d" % k])
E["inspection, galaxie"] = pres(L, C["galaxie"])
em_pl = lambda i: [i["sa"]["Barillet_Planete_%d" % k][0] for k in range(1, 7)]
for k in range(1, 7):
    t0 = C["planetes %d" % k]; E["inspection, planète %d" % k] = next((b["t"] for a, b in zip(X, X[1:]) if abs(b["t"] - t0) < .03 and max(np.subtract(em_pl(b), em_pl(a))) > .5), 9) - t0
ang = lambda i: math.degrees(math.acos(np.clip((np.linalg.inv(HANCHE) @ M4(i["pieces"]["Corps_Carcasse"]))[1, 1], -1, 1))); E["inspection, milieu du tour"] = max((i for i in X if 3.45 < i["t"] < 3.93), key=ang)["t"] - C["tour"]
bas = lambda a, b: min((i for i in X if a < i["t"] < b), key=lambda i: M4(i["pieces"]["Corps_Carcasse"])[1, 3])["t"]; E["inspection, calée"] = bas(4.1, 4.35) - C["CALE"]
X = jouer(scene=({}, [(0, "attente", RONDE)], 2.5), pas=1 / 240); C = CT["SA_Attente_A"]
for k in range(1, 4): t0 = C["passes %d" % k]; E["ronde, passe %d" % k] = max((i for i in X if abs(i["t"] - t0) < .17), key=lambda i: abs(i["gyro"][3]))["t"] - t0
E["ronde, calée"] = max(arret(X, k, C["cale"]) for k in (0, 1)) - C["cale"]
X = jouer(scene=({}, [(0, "attente", ALIGN)], 2.1), pas=1 / 240); C = CT["SA_Attente_B"]; E["alignement, or 1"] = arret(X, 0, C["or1"]) - C["or1"]; E["alignement, or 2"] = arret(X, 1, C["or2"]) - C["or2"]; L = ems(X); E["alignement, éclat 1"] = pres(L, C["or1"]); E["alignement, éclat 2"] = pres(L, C["or2"])
X = jouer(scene=({"balles": 0}, [(0, "recharge")], 2.1), pas=1 / 240); C = CT["SA_Recharge"]
sort = lambda i, k: np.linalg.norm((np.linalg.inv(M4(i["pieces"]["Barillet"])) @ M4(i["pieces"]["Barillet_Cartouche_%d" % k]))[:3, 3]) > 1e-3
part = sorted(next(i["t"] for i in X if sort(i, k)) for k in range(1, 7)); rentre = sorted(max(b["t"] for a, b in zip(X, X[1:]) if sort(a, k) and not sort(b, k)) for k in range(1, 7))
allume = sorted(next(b["t"] for a, b in zip(X, X[1:]) if b["t"] > .75 and b["sa"]["Barillet_Planete_%d" % k][0] - a["sa"]["Barillet_Planete_%d" % k][0] > .5) for k in range(1, 7))
for k in range(6): E["douille %d" % (k + 1)] = part[k] - C["douilles %d" % (k + 1)]; E["planète %d en place" % (k + 1)] = rentre[k] - C["planetes %d" % (k + 1)]; E["planète %d allumée" % (k + 1)] = allume[k] - C["planetes %d" % (k + 1)]
E["recharge, anneaux calés"] = max(arret(X, k, C["FERME"]) for k in (0, 1)) - C["FERME"]; E["recharge, ciel"] = flash(X, C["ciel"]) - C["ciel"]; E["recharge, chien"] = next(i["t"] for i in X if i["t"] > 1.5 and lev(i) > .415) - C["chien"]
for k in range(2, 6):
    C = CT["SA_Kill_%d" % k]; X = jouer(scene=({"serie": k - 1}, [(0, "kill")], 1), pas=1 / 240)
    for n_, t0 in C.items():
        if "note" in n_ or n_ == "GALAXIE": E["kill %d, %s" % (k, n_)] = flash(X, t0) - t0
        if "constellation" in n_: E["kill 4, " + n_] = next(i["t"] for i in X if sum(q.startswith("+SheriffAndromedaNoeud") for q in i["pieces"]) > {1: 0, 2: 6, 3: 12, 4: 18}[int(n_[-1])] - (int(n_[-1]) > 1)) - t0
rate = {k: round(1000 * v) for k, v in E.items() if abs(v) > .0151}; verifie(not rate, "%d contacts" % len(E), "le plus loin %.0f ms" % max(abs(1000 * v) for v in E.values()) if not rate else str(rate))

dit("7. LA SÉRIE MONTE")
prec = None
for k in range(6):
    X = jouer("repos_%d" % k)[30]; K = jouer("kill_%d" % k) if k else None; f = X["sa"]; v = X["gyro"]
    p = (f["Galaxie_G"][0] * f["Galaxie_G"][1] + f["Corps_Croissant"][0] + f["Corps_Carcasse"][0] + sum(q.startswith("+") for q in X["pieces"]) / 20, abs(v[3]), (max(len([q for q in i["part"] if q["nom"] != "SheriffAndromedaTir"]) for i in K) if k else 0))
    dit("       série %d : hanche %.2f (clarté %.2f), croissant %.2f, canon %.2f, carcasse %.2f, planète %.2f, %d pièces de lumière, anneau à %.0f degrés/s, galaxie %.0f ; kill : %d étoiles au plus" % (k, *f["Galaxie_G"][:2], f["Corps_Croissant"][0], f["Corps_Canon"][0], f["Corps_Carcasse"][0], f["Planete"][0], sum(q.startswith("+") for q in X["pieces"]), v[3], (X["galaxie"] - jouer("repos_%d" % k)[29]["galaxie"]) * 60, p[2]))
    if prec: verifie(p[0] > prec[0] and p[1] > prec[1] and p[2] > prec[2], "%d est plus fort que %d" % (k, k - 1))
    prec = p
X = jouer(scene=({"serie": 5}, [(.1, "mort")], 1.8)); verifie(X[-1]["sa"]["Galaxie_G"][0] == .2 and not any(q.startswith("+") for q in X[-1]["pieces"]), "mort : le ciel retombe", "éteint en %.2f s" % (next(i["t"] for i in X if i["sa"]["Galaxie_G"][0] <= .2 and not any(q.startswith("+") for q in i["pieces"])) - .1))
im = jouer(scene=({}, [(.1 + .4 * k, "tir") for k in range(6)], 2.9)); et = [sum(i["sa"]["Barillet_Planete_%d" % k][0] > .2 for k in range(1, 7)) for i in im]; vu = [next(i for i in range(len(im)) if im[i]["t"] > .1 + .4 * k + .35) for k in range(6)]; verifie([et[i] for i in vu] == [5, 4, 3, 2, 1, 0], "une planète s'éteint à chaque balle", "allumées après chaque tir : %s" % [et[i] for i in vu])

dit("8. LIGNE DE MIRE (volumes réels) : rien de mobile au-dessus de la mire, tirs rapides compris")
mire = outil(F["reperes"]["Visee"])[1]; haut = (-999, ""); V = {n: np.c_[outil(np.unique(G[n][0].reshape(-1, 3), axis=0) / 1000), np.ones(len(np.unique(G[n][0].reshape(-1, 3), axis=0)))] for n in G if re.match("Anneau|Planete|Galaxie|Chien|Detente|Barillet|Grue", n)}
im = jouer(scene=({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill"), (.35, "tir"), (.70, "tir"), (1.05, "tir"), (1.4, "tir")], 2.4), pas=1 / 120)
for i in im:
    Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
    for n in V: haut = max(haut, (((V[n] @ (Wi @ M4(i["pieces"][n]))[:3].T)[:, 1].max() - mire) / S * 1000, n))
    for n, q in i["pieces"].items():
        if n[0] == "+": haut = max(haut, (((Wi @ M4(q["cf"]))[1, 3] + q["t"][1] / 2 - mire) / S * 1000, n))
verifie(haut[0] <= -.5, "pièces mobiles et lumières sous la mire", "la plus haute : %s, %.1f mm sous la mire" % (haut[1], -haut[0]))

dit("9. LE BRAS pendant l'inspection et les attentes (points serrés du maillage dans la boîte du bras, à plus de 0,35 stud de la main)")
Q = {n: np.c_[outil(np.concatenate([G[n][0].reshape(-1, 3), G[n][0].mean(1)]) / 1000), np.ones(len(G[n][0]) * 4)] for n in G if not n.startswith(("Corps_Crosse", "Barillet_"))}
for nom in ("inspection", "attente_ronde", "attente_alignement"):
    t_, pro = [], 0
    for i in jouer(nom):
        A = np.linalg.inv(M4(i["bras"])); x = np.concatenate([Q[n] @ (A @ M4(i["pieces"][n]))[:3].T for n in Q]); d = np.minimum(.288 - abs(x[:, 0]), .279 - abs(x[:, 1])); d = d[(x[:, 2] > .35) & (d > .02)]
        if len(d): t_.append(i["t"]); pro = max(pro, d.max())
    dit("       %s : %d image(s) sur %d où l'arme touche l'avant-bras%s" % (nom, len(t_), len(jouer(nom)), ", de %.2f à %.2f s, %.2f stud au plus" % (min(t_), max(t_), pro) if t_ else ""))
dit("\n%s" % ("TOUT PASSE" if not RATE[0] else "%d VÉRIFICATION(S) RATÉE(S)" % RATE[0]))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(LIGNES) + "\n")
