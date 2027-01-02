# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff SWITCHBACK : LES PREUVES. Charge le VRAI module dans la LuaJIT d'OBS, le joue dans la boucle de la vue en main, et vérifie le contrat.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B banc.py      -> controle.txt      (les collisions : chocs.py)"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
import scenes
from scenes import jouer, machine, SCENES, ATA, ATB
from lua import lire, MODULE, RACINE, FICHE
from maths import HANCHE, outil, S
from rendu import T_POS, G as GEO, PIECES
LIGNES, RATE = [], [0]
def dit(s): LIGNES.append(s); print(s.encode("ascii", "replace").decode(), flush=True)
def verifie(ok, quoi, detail=""):
    if not ok: RATE[0] += 1
    dit("  %s %s%s" % ("OK  " if ok else "RATÉ", quoi, (" : " + detail) if detail else "")); return ok
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
F = json.loads(lire(FICHE)); CT = json.loads(lire(os.path.join(RACINE, "audio", "skins_v2", "switchback", "contacts.json")))
SRC = lire(MODULE); BOUCHE = "SheriffSwitchbackTir"
VIDE = 'ACTIONS.vide = function(J, t) ANIMS.son("vide", 0.8) J.vue.chien = 0 end'
m = machine(); m(VIDE)
volumes = {n: np.unique(T_POS[GEO["piece"] == i].reshape(-1, 3).round(4), axis=0) for i, n in enumerate(PIECES)}
mod = lambda a: a - 360 * math.floor(a / 360 + .5)                # un tour complet = le repos

dit("1. CHARGEMENT ET INTERFACE")
manque = m('local o = {} for _, n in ipairs({ "SONS", "son", "sonKill", "IMAGES", "TRAINEE", "GESTES", "SORTIE", "INSPECT", "ATTENTES", "offsets", "recharge", "nettoyer", "kill", "tir", "tirDistant", "chauffer" }) do if ANIMS[n] == nil then o[#o + 1] = n end end return table.concat(o, " ")')
verifie(manque == "", "le module se charge, l'interface est complète", manque)
P = lire(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsPirate.lua")); champs = lambda s: set(re.findall(r"^(?:function )?M\.(\w+)", s, re.M))
verifie(not (champs(P) - champs(SRC) - {"gabarits"}), "tout ce que le Pirate expose y est (« gabarits » : ses pièces d'or, rien à voir)", " ".join(sorted(champs(P) - champs(SRC) - {"gabarits"})))
noms = m('local o = {} for n in pairs(ANIMS.GESTES) do o[#o + 1] = n end table.sort(o) return table.concat(o, " ")').split()
verifie(all("SheriffSwitchback" in n for n in noms), "noms des gestes", " ".join(noms))
mains = m('local o = {} for n, g in pairs(ANIMS.GESTES) do if g.gauche then o[#o + 1] = n end end return table.concat(o, " ")'); verifie(mains == "", "main droite seule", mains)
T10 = sorted(set(re.findall(r"Color3\.fromRGB\((\d+), (\d+), (\d+)\)", SRC)), key=lambda c: tuple(map(int, c)))
verifie(len(T10) <= 10, "%d teintes de référence (10 au plus)" % len(T10), " / ".join(",".join(c) for c in T10))
ids = json.loads(lire(os.path.join(RACINE, "docs", "skins_v2", "identifiants.json"))).get("sons", {})
sl = [(i, n) for i, n in re.findall(r'rbxassetid://(\d+)"[,\s]*-- (SS_\w+)', SRC) if n != "SS_Tir"]
verifie(len(sl) == 12 and all(str(ids.get(n)) == i for i, n in sl), "identifiants des sons = identifiants.json", "%d sons" % len(sl) + "".join(" ; %s faux" % n for i, n in sl if str(ids.get(n)) != i))
cles_ = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do local k, z = g.droite, 0 for i = 2, 7 do z = z + math.abs(k[#k][i]) end local z0 = 0 for i = 2, 7 do z0 = z0 + math.abs(k[1][i]) end o[#o + 1] = string.format(\'"%s":[%g,%g,%g,%g]\', n, k[1][1], k[#k][1], z0, z) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(all(v[3] == 0 and v[1] == 1 and v[0] == 0 and (v[2] == 0 or n.startswith("sortie")) for n, v in cles_.items()), "chaque piste part de 0 (sauf la sortie, qui monte d'en bas) et finit exactement à 0")
def piste(mo, g): return m('local o = {} for _, k in ipairs(require(%s).GESTES["%s"].droite) do for i = 1, 7 do o[#o + 1] = k[i] end end return table.concat(o, " ")' % (mo, g))
LT = lire(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsSheriffLastTrain.lua"))
bloc = lambda s, a, b: re.sub(r"\s*--[^\n]*|\s+", " ", s[s.index(a):s.index(b, s.index(a))]).strip()
verifie(bloc(SRC, "function M.recharge(p)", "\nend") == bloc(LT, "function M.recharge(p)", "\nend"), "recharge : la main et le barillet font mot pour mot ceux du LAST TRAIN")
nb = lambda s: [float(x) for x in re.findall(r"-?\d+\.?\d*", bloc(s, "droite = {", "camera = {"))]
a_, b_ = nb(SRC[SRC.index("sortieSheriffSwitchback = {"):]), nb(LT[LT.index("sortieSheriffLastTrain = {"):]); verifie(a_ == b_, "sortie : la main fait le même trajet que celle du LAST TRAIN")

dit("2. CHAQUE SCÈNE, À QUATRE CADENCES D'IMAGE : fin du geste, retour exact, bras bien sur leur axe à CHAQUE image")
axe = {c: outil(F["reperes"]["AxeManche_" + c]) for c in "GD"}; pire, RESTE, n_im = 0, {}, 0
CADENCES = ({"pas": 1 / 30}, {"pas": 1 / 60}, {"pas": 1 / 144}, {"pas": 1 / 60, "pasHasard": True, "graine": 11})
for nom in SCENES:
    if nom.startswith("repos"): continue
    for pas in CADENCES:
        o, ev, duree, *_ = SCENES[nom]; im = jouer(scene=(o, ev, max(duree, .9) + .6), **pas); n_im += len(im)
        for i in im:
            Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
            for c, a in (("G", i["g"]), ("D", i["d"])):
                X = Wi @ M4(i["pieces"]["Manche_" + c]); r = math.radians(-a); R = np.eye(4); R[1:3, 1:3] = [[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]; R[:3, 3] = axe[c] - R[:3, :3] @ axe[c]
                pire = max(pire, abs(X - R).max())
        f = im[-1]; W = M4(f["pieces"]["Corps_Carcasse"]); ch = np.linalg.inv(W) @ M4(f["pieces"]["Chien"])
        r = dict(bras=abs(mod(f["g"])) + abs(mod(f["d"])), pose=abs(W - HANCHE).max() if not o.get("ads") else 0, chien=abs(math.atan2(ch[2, 1], ch[1, 1]) - .42), arcs=len(f["faisceaux"]), particules=len(f["part"]))
        for k, v in r.items(): RESTE[k] = max(RESTE.get(k, 0), v)
        if max(r.values()) > 4e-3: dit("       %s %s : %s" % (nom, pas, r))
verifie(pire < 2e-5, "les deux bras tournent autour de leur vis, %d images" % n_im, "écart le plus grand %.1e stud" % pire)
verifie(RESTE["bras"] == 0 and max(RESTE.values()) < 4e-3, "tout finit : bras à 0 exactement, pose, chien, arcs éteints, air net", ", ".join("%s %.1e" % x for x in RESTE.items()))
im0 = [jouer(scene=({"serie": k}, [], 12)) for k in (0, 5)]; verifie(all(not i["faisceaux"] and not i["part"] and i["g"] == i["d"] == 0 for I in im0 for i in I), "au repos 12 s (série 0 et 5) : aucun arc, aucune particule, bras immobiles")

dit("3. LE RÉTICULE : particules à 150 px au moins (1080p), arcs à 60 px au moins, rien des deux en visée")
def prof(i): return 540 / math.tan(math.radians(i["fov"] / 2))
def proches(im, sauf=(BOUCHE,)):
    d, qui = 1e9, ""
    for i in im:
        for p in i["part"]:
            if p["nom"] in sauf or p["alpha"] < .03: continue
            x, y, z = p["pos"]
            if z > -.1: continue
            r = (math.hypot(x, y) - p["taille"] * .42) * prof(i) / -z
            if r < d: d, qui = r, "%s à %.2f s" % (p["nom"], i["t"])
    return d, qui
def arcs(im):
    """le point visible (plus de 5 %) d'un faisceau le plus proche du réticule"""
    d, qui = 1e9, ""; u = np.linspace(0, 1, 25)[:, None]
    for i in im:
        for f in i["faisceaux"]:
            a, b = np.array(f["p0"]), np.array(f["p1"]); a1, b1 = a + np.array(f["x0"]) * f["c0"], b - np.array(f["x1"]) * f["c1"]
            Q = a * (1 - u) ** 3 + a1 * 3 * (1 - u) ** 2 * u + b1 * 3 * (1 - u) * u * u + b * u ** 3; tr = np.array(f["tr"]); k = 1 - np.interp(u[:, 0], tr[:, 0], tr[:, 1]) > .05
            if k.any(): q = np.hypot(Q[k, 0], Q[k, 1]) * prof(i) / -Q[k, 2]; d, qui = min((d, qui), (q.min(), "faisceau %d à %.2f s" % (f["i"], i["t"])))
    return d, qui
pP, pA = (1e9, ""), (1e9, "")
for nom in SCENES:
    if nom.startswith("repos"): continue
    I = jouer(nom, pas=1 / 120); a = arcs(I); pA = min(pA, (a[0], nom + ", " + a[1]))
    for g in (5, 6, 7): d = proches(scenes.particules([dict(i) for i in jouer(nom)], g)); pP = min(pP, (d[0], nom + ", " + d[1]))
verifie(pP[0] >= 150, "particules des gestes et des kills, hors éclat de la bouche", "%.0f px (%s)" % pP)
verifie(pA[0] >= 60, "arcs, éventail, reflet", "%.0f px (%s)" % pA)
dit("       (éclat de la bouche, à la hanche : %.0f px ; il dure 0,3 s, comme sur les autres Sheriffs)" % proches(jouer("tir_hanche"), ())[0])
RAFALE = [(0, "tir"), (0, "kill"), (.35, "tir"), (.70, "tir"), (.70, "kill"), (1.05, "tir"), (1.4, "tir"), (1.4, "kill")]
im = jouer(scene=({"serie": 4, "ads": True}, RAFALE, 2.4), pas=1 / 120); q = {p["nom"] for i in im for p in i["part"]}
verifie(q <= {BOUCHE} and not any(i["faisceaux"] for i in im), "en visée, rafale et trois kills : seulement l'éclat de la bouche, aucun arc", str(q))
im = jouer(scene=({"serie": 4}, [(0, "tir"), (0, "kill"), (.05, "ads", True)], 1), pas=1 / 120); der = max([i["t"] for i in im if i["faisceaux"]] or [0])
verifie(der <= .05 + .035, "viser éteint les arcs déjà partis", "plus rien %.0f ms après" % (1000 * (der - .05)))

dit("4. EN VISÉE (volumes réels) : les bras restent entre -10 et +10 degrés, rien de mobile au-dessus de la mire, tirs rapides compris")
im = jouer(scene=({"serie": 4, "ads": True}, RAFALE, 2.4), pas=1 / 120); A = max(max(abs(i["g"]), abs(i["d"])) for i in im); verifie(A <= 10, "angle des bras", "%.1f degrés au plus" % A)
mire = outil(F["reperes"]["Visee"])[1]; haut = (-999, "")
for i in im:
    Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
    for n, v in volumes.items():
        if not re.match("Manche|Chien|Detente|Barillet|Grue", n): continue
        y = (v @ (Wi @ M4(i["pieces"][n]))[:3, :3].T + (Wi @ M4(i["pieces"][n]))[:3, 3])[:, 1].max(); haut = max(haut, ((y - mire) / S * 1000, n))
verifie(haut[0] <= -.5, "pièces mobiles sous la mire", "la plus haute : %s, %.1f mm sous la mire" % (haut[1], -haut[0]))
im = jouer(scene=({"balles": 0, "ads": True}, [(.1, "vide"), (.6, "vide")], 1.2), pas=1 / 120); A = max(max(abs(i["g"]), abs(i["d"])) for i in im); verifie(0 < A <= 10 and im[-1]["d"] == 0, "tir à vide en visée", "%.1f degrés au plus" % A)

dit("5. RIEN DE CRÉÉ PENDANT UN TIR, UN KILL, UNE INSPECTION")
c = json.loads(m('''
local function compte(evts, duree, t0, opt) local o, actif = {}, false
	MESURES.vivants = setmetatable({}, { __newindex = function(t, k, v) rawset(t, k, v) if actif then o[k._c] = (o[k._c] or 0) + 1 end end })
	JOUER(opt or {}, evts, duree, function(J, t, n) if t <= t0 then actif = t + 1 / 60 > t0 - 1e-6 end end)
	setmetatable(MESURES.vivants, nil)
	local s = {} for k, v in pairs(o) do s[#s + 1] = string.format('"%s":%d', k, v) end return "{" .. table.concat(s, ",") .. "}" end
return "[" .. table.concat({ compte({ { 0.5, "tir" }, { 0.85, "tir" }, { 1.2, "tir" } }, 2, 0.49), compte({ { 0.5, "tir" }, { 0.5, "kill" } }, 3, 0.49, { serie = 4 }), compte({ { 0.5, "inspect" } }, 6, 0.49), compte({ { 0.5, "recharge" } }, 3, 0.49, { balles = 0 }) }, ",") .. "]"'''))
for q, x in zip(("trois tirs", "tir et 5e kill", "inspection", "recharge"), c): verifie(set(x) <= {"Sound"}, q + " : aucune pièce, aucun faisceau, aucun émetteur", "créés : " + (", ".join("%d %s" % (v, k) for k, v in x.items()) or "rien") + " (sons : la banque commune d'OutilsPremium)")

dit("6. GESTE COUPÉ : repris en 0,12 s au plus ; INSPECTION RELANCÉE : pas de saut")
pas = 1 / 120; rR = jouer(scene=({}, [(0, "recharge")], 2.1), pas=pas); pire = {}
def lu(im, t, c): k = min(im, key=lambda i: abs(i["t"] - t)); return k[c]
for t0 in [round(.1 + .11 * k, 3) for k in range(39)]:
    for act in ("ads", "recharge", "tir"):
        im = jouer(scene=({}, [(0, "inspect"), (t0, act, True) if act == "ads" else (t0, act)], t0 + .4), pas=pas); fin = t0
        t1 = min(i["t"] for i in im if i["t"] >= t0 - 1e-6)                   # (l'image où le nouveau geste commence vraiment)
        for i in im:
            if i["t"] < t1: continue
            for c in "gd":
                but = lu(rR, i["t"] - t1, c) if act == "recharge" else 0; tol = 14 if act == "tir" else 1.5     # (après un tir, le « clac » du tir, 13 degrés au plus, est normal)
                if abs(mod(i[c] - but)) > tol: fin = i["t"]
        pire[act] = max(pire.get(act, (0, 0)), (fin - t1 + pas, t0))
verifie(max(v[0] for v in pire.values()) <= .12, "les deux bras reviennent", ", ".join("%s %.3f s" % (k, v[0]) for k, v in pire.items()))
def saut(im, a, b):
    """plus grand déplacement d'une image à l'autre (studs, à l'écran de la vue) du bout des bras, de la bouche et de la crosse, entre a et b"""
    pts = [("Manche_G", outil(F["bouts"]["Manche_G"])), ("Manche_D", outil(F["bouts"]["Manche_D"])), ("Corps_Canon", outil(F["reperes"]["Bout"])), ("Chien", outil((0, .05, .07)))]; prec, d = None, 0
    for i in im:
        if a <= i["t"] <= b:
            x = np.array([(M4(i["pieces"][n]) @ np.append(p, 1))[:3] for n, p in pts])
            if prec is not None: d = max(d, np.linalg.norm(x - prec, axis=1).max())
            prec = x
    return d
normal = saut(jouer("inspection"), 0, 4.5); r = [(saut(jouer(scene=({}, [(0, "inspect"), (t, "inspect")], t + .5)), t - .03, t + .3), t) for t in (.3, .6, .66, .72, .9, .95, 1.5, 2.1, 2.2, 2.26, 2.35, 2.5, 3.0, 3.45, 3.6, 3.68, 4.1, 4.39)]
def part(t):
    """la plus grande part du retour (0,08 s, le fondu du jeu) faite en UNE image : 1 = un saut"""
    im = [i for i in jouer(scene=({}, [(0, "inspect"), (t, "inspect")], t + .2), pas=1 / 120) if t - .01 < i["t"] < t + .10]; p = np.array([(M4(i["pieces"]["Corps_Canon"]) @ np.append(outil(F["reperes"]["Bout"]), 1))[:3] for i in im]); d = np.linalg.norm(np.diff(p, axis=0), axis=1); return d.max() / max(.15, d.sum())
q_ = max((part(t), t) for _, t in r)
verifie(q_[0] < .35, "V relancé à %d moments" % len(r), "l'arme revient en fondu, %.0f %% du chemin au plus en une image de 1/120 s (à %.2f s) ; pas le plus grand %.2f stud, %.2f pendant un flip normal" % (100 * q_[0], q_[1], max(r)[0], normal))
def ecarts(t):
    im = [i for i in jouer(scene=({}, [(0, "inspect"), (t, "inspect")], t + .3), pas=1 / 120) if t - .02 < i["t"] < t + .25]; return max(abs(mod(b[c] - a[c])) for a, b in zip(im, im[1:]) for c in "gd")
e_ = max((ecarts(t), t) for _, t in r); n_ = max(abs(b[c] - a[c]) for I in [jouer("inspection", pas=1 / 120)] for a, b in zip(I, I[1:]) for c in "gd")
verifie(e_[0] <= n_ * 1.3, "... et les bras aussi", "%.0f degrés par image au plus (%.0f pendant un flip normal)" % (e_[0], n_))

dit("7. INSPECTION ET AUTRES GESTES : jamais le canon dans l'axe de l'oeil, jamais l'arme dans l'avant-bras")
canon = volumes["Corps_Canon"][volumes["Corps_Canon"][:, 2] < -.45]; dB, dO = (9, ""), (180, "")
for nom in ("sortie", "recharge", "inspection", "attente_a", "attente_b", "kill_5"):
    for i in jouer(nom):
        if i["t"] < 0: continue
        Bi = np.linalg.inv(M4(i["bras"]))
        for n, v in (("Corps_Canon", canon), ("Manche_G", volumes["Manche_G"]), ("Manche_D", volumes["Manche_D"]), ("Barillet", volumes["Barillet"])):
            X = Bi @ M4(i["pieces"][n]); q = v @ X[:3, :3].T + X[:3, 3]; d = np.maximum(np.maximum(abs(q[:, 0]) - .288, abs(q[:, 1]) - .279), np.maximum(-q[:, 2], q[:, 2] - 4.8)).min(); dB = min(dB, (float(d), "%s, %s à %.2f s" % (n, nom, i["t"])))
        W = M4(i["pieces"]["Corps_Canon"]); o = (W @ np.append(outil(F["reperes"]["Bout"]), 1))[:3]; a = math.degrees(math.acos(np.clip((W[:3, :3] @ [0, 0, -1.]) @ -o / np.linalg.norm(o), -1, 1))); dO = min(dO, (a, "%s à %.2f s" % (nom, i["t"])))
verifie(dB[0] > .1, "le plus près de l'avant-bras", "%.2f stud (%s)" % dB); verifie(dO[0] > 20, "angle entre le canon et l'oeil", "%.0f degrés au moins (%s)" % dO)

dit("8. CONTACTS : ce qu'on voit tombe sur les sons (15 ms au plus, à 240 images/s)")
H = 1 / 240; E = {}
def t0_(q, mot): return next(a for a, b in CT[q] if b == mot)
def premier(im, f, d=0): return next((i["t"] for i in im if i["t"] >= d - 1e-6 and f(i)), 9)
def clac(im, c, cible, d):
    """le choc : l'image où le bras, arrivé contre l'arme (à moins de 6 degrés), repart en sens inverse"""
    return next((a["t"] for a, b in zip(im, im[1:]) if a["t"] >= d and abs(a[c] - cible) < 6 and abs(b[c] - cible) >= abs(a[c] - cible)), 9)
def arc(im, c, a, b): v = [(abs(y[c] - x[c]), (x["t"] + y["t"]) / 2) for x, y in zip(im, im[1:]) if a <= x["t"] <= b]; return max(v)[1]
premier_ = lambda im, d: next(i for i in im if i["t"] >= d)
ems = lambda im, nom: [e["t"] for i in im for e in i["em"] if e.get("nom") == nom and e["n"] > 0]
lev = lambda i: math.atan2(*(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Chien"]))[[2, 1], [1, 1]])
def bar(i): X = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Barillet"]); return math.degrees(math.atan2(X[1, 0], X[0, 0]))
X = jouer(scene=({}, [(0, "sortie")], 1), pas=H)
E["sortie, arc"] = arc(X, "g", .1, .39) - t0_("SS_Sortie", "arc"); E["sortie, CLAC gauche"] = clac(X, "g", -360, .3) - t0_("SS_Sortie", "CLAC"); E["sortie, CLAC droit"] = clac(X, "d", -360, .3) - t0_("SS_Sortie", "CLAC"); E["sortie, chien"] = premier(X, lambda i: lev(i) > .415, .4) - t0_("SS_Sortie", "chien")
E["sortie, étincelle"] = ems(X, "SheriffSwitchbackClac")[0] - t0_("SS_Sortie", "CLAC")
X = jouer(scene=({}, [(0, "inspect")], 4.5), pas=H); q = "SS_Inspect"
E["inspection, arc1"] = arc(X, "g", .5, .77) - t0_(q, "arc1"); E["inspection, clac1"] = clac(X, "g", -360, .7) - t0_(q, "clac1"); E["inspection, arc2"] = arc(X, "d", .8, 1.05) - t0_(q, "arc2"); E["inspection, clac2"] = clac(X, "d", -360, .9) - t0_(q, "clac2")
E["inspection, CLAC gauche"] = clac(X, "g", -720, 3.5) - t0_(q, "CLAC"); E["inspection, CLAC droit"] = clac(X, "d", -720, 3.5) - t0_(q, "CLAC"); E["inspection, arc3"] = arc(X, "g", 3.4, 3.73) - t0_(q, "arc3")
E["inspection, lumière (entière)"] = premier(X, lambda i: any(f["i"] == 14 and min(b for _, b in f["tr"]) < .3 for f in i["faisceaux"]), 1.3) - t0_(q, "lumiere")
W0 = lambda i: M4(i["pieces"]["Corps_Carcasse"])[:3, :3]; v = [(np.arccos(np.clip((np.trace(W0(a).T @ W0(b)) - 1) / 2, -1, 1)), (a["t"] + b["t"]) / 2) for a, b in zip(X, X[1:]) if 2 < a["t"] < 2.54]; E["inspection, tour (le plus vite)"] = max(v)[1] - t0_(q, "tour")
M_ = lambda i: (np.linalg.inv(M4(i["bras"])) @ M4(i["pieces"]["Corps_Carcasse"]))[:3, :3]; fin_ = M_(premier_(X, 2.58)); E["inspection, paume"] = premier(X, lambda i: np.trace(M_(i).T @ fin_) > 1 + 2 * math.cos(math.radians(4)), 2.4) - t0_(q, "paume")
b0 = bar(X[0])
for k in range(6):
    but = 60 * (k + 1); E["inspection, cran %d" % (k + 1)] = premier(X, lambda i: mod(bar(i) - b0 - but) > -7, t0_(q, "crans %d" % (k + 1)) - .04) - t0_(q, "crans %d" % (k + 1))
X = jouer(scene=({}, [(0, "attente", ATA)], 1.9), pas=H); E["attente A, arc"] = arc(X, "g", .4, .85) - t0_("SS_Attente_A", "arc"); E["attente A, clac"] = clac(X, "g", -360, .7) - t0_("SS_Attente_A", "clac"); E["attente A, tic2"] = clac(X, "g", -360, 1.30) - t0_("SS_Attente_A", "tic2")
E["attente A, part au tic"] = premier(X, lambda i: abs(i["g"]) > .01, .2) - t0_("SS_Attente_A", "tic")
X = jouer(scene=({}, [(0, "attente", ATB)], 1.8), pas=H)
for k, c in enumerate("gdgd"): q = t0_("SS_Attente_B", "tics %d" % (k + 1)); E["attente B, tic %d" % (k + 1)] = clac(X, c, 0, q - .05) - q
E["attente B, la lame chante"] = premier(X, lambda i: any(f["i"] == 14 for f in i["faisceaux"]), .9) - t0_("SS_Attente_B", "chante")
X = jouer(scene=({"balles": 0}, [(0, "recharge")], 2.1), pas=H); q = "SS_Recharge"; d = ems(X, "SheriffSwitchbackDouille")
E["recharge, loquet"] = premier(X, lambda i: abs(i["g"]) > .01, .05) - t0_(q, "loquet")
for k in range(6):
    E["recharge, douille %d" % (k + 1)] = d[k] - t0_(q, "douilles %d" % (k + 1)) if len(d) > k else 9
    def au_fond(i, k=k): return sum(np.linalg.norm((np.linalg.inv(M4(i["pieces"]["Barillet"])) @ M4(i["pieces"]["Barillet_Cartouche_%d" % j]))[:3, 3]) < .002 and i["cart"][j - 1] < .5 for j in range(1, 7)) >= k + 1
    E["recharge, cartouche %d" % (k + 1)] = premier(X, au_fond, .7) - t0_(q, "cartouches %d" % (k + 1))
E["recharge, arc"] = arc(X, "g", 1.38, 1.55) - t0_(q, "arc"); E["recharge, clac gauche"] = clac(X, "g", 360, 1.5) - t0_(q, "clac"); E["recharge, clac droit"] = clac(X, "d", 360, 1.5) - t0_(q, "clac"); E["recharge, chien"] = premier(X, lambda i: lev(i) > .415, 1.6) - t0_(q, "chien")
X = jouer(scene=({}, [(0, "tir")], .6), pas=H); E["tir, clac1"] = premier(X, lambda i: i["g"] < 1, .02) - t0_("SS_Tir", "clac1"); E["tir, clac2"] = premier(X, lambda i: i["d"] < 1, .05) - t0_("SS_Tir", "clac2")
X = jouer(scene=({"balles": 0}, [(0, "vide")], .6), pas=H); E["à vide, frisson"] = premier(X, lambda i: abs(i["d"]) > .3, .01) - t0_("SS_Vide", "frisson")
for k in range(1, 6):
    X = jouer(scene=({"serie": k - 1}, [(0, "kill")], 1), pas=H); q = "SS_Kill_%d" % k; L = [a for a, b in CT[q] if b != "CLAC"]; vus = [premier(X, lambda i: any(f["i"] == 7 + j for f in i["faisceaux"])) for j in range(7)]; vus = [x for x in vus if x < 9]
    verifie(len(vus) == len(L), "kill %d : %d trait%s, un par note du son" % (k, len(vus), "s" * (len(vus) > 1)))
    for j, (a, b) in enumerate(zip(vus, L)): E["kill %d, trait %d" % (k, j + 1)] = a - b
    if k == 5: E["kill 5, CLAC"] = clac(X, "g", 0, .15) - t0_(q, "CLAC"); E["kill 5, CLAC droit"] = clac(X, "d", -360, .15) - t0_(q, "CLAC")
rate = {k: round(1000 * v) for k, v in E.items() if abs(v) > .0151}
verifie(not rate, "%d contacts" % len(E), "le plus loin %.0f ms (%s)" % max((abs(1000 * v), k) for k, v in E.items()) if not rate else str(rate))

dit("9. LA SÉRIE MONTE (traits, longueur, tenue de l'éventail, force de l'arc)")
prec = None
for k in range(1, 6):
    X = jouer("kill_%d" % k, pas=1 / 120); tr = max(sum(7 <= f["i"] <= 13 for f in i["faisceaux"]) for i in X); al = lambda f: 1 - min(b for _, b in f["tr"])
    surface = sum(al(f) * f["w1"] * np.linalg.norm(np.array(f["p0"]) - f["p1"]) for i in X for f in i["faisceaux"] if 7 <= f["i"] <= 13) / 120; D = max([al(f) for i in X for f in i["faisceaux"] if 4 <= f["i"] <= 6] or [0]); dure = max(i["t"] for i in X if i["faisceaux"]); q = (tr, surface, D, dure)
    dit("       kill %d : %d traits, lumière %.4f, arc du bras droit %.2f, visible %.2f s, %d particules au plus" % (k, tr, surface, D, dure, max(len(i["part"]) for i in X)))
    if prec: verifie(all(a > b for a, b in zip(q, prec)), "le kill %d est plus fort que le %d" % (k, k - 1))
    prec = q
X = jouer("kill_5"); verifie(jouer(scene=({"serie": 8}, [(0, "tir"), (0, "kill")], .6))[20]["faisceaux"] == jouer(scene=({"serie": 4}, [(0, "tir"), (0, "kill")], .6))[20]["faisceaux"], "9e kill = 5e kill, rien de spécial en plus (LEGENDARY)")

dit("10. SONS : le tir du skin, la détonation de secours, les bruits de secours")
def sons(source, absent, ev, duree, opt="{}"):
    global m
    scenes.LUA = None; m = machine(source); m(VIDE); m("TIR_ABSENT, MESURES.tirs = %s, 0 task.delay = function(_, f, ...) f(...) end" % ("true" if absent else "false"))
    r = json.loads(m('JOUER(%s, { %s }, %g) local o = {} for i, s in ipairs(MESURES.sons) do o[i] = string.format(\'["%%s",%%.4f,%%.4f]\', s.id, s.t - 100, s.volume) end return "[" .. table.concat(o, ",") .. "]"' % (opt, ev, duree))); return r, int(float(m("return MESURES.tirs")))
DET, MECA = "128598607431847", str(ids.get("SS_Tir_Meca"))
r, n = sons(SRC, False, '{ 0, "tir" }', .5); verifie(n == 1 and not any(DET in x[0] for x in r) and any(MECA in x[0] for x in r), "TirsSkins joue SS_Tir : pas de détonation commune, la mécanique par-dessus", "%d son(s)" % len(r))
r, n = sons(SRC, True, '{ 0, "tir" }', .5); d = [x for x in r if DET in x[0]]; verifie(len(d) == 1 and abs(d[0][2] - 2.4) < .01 and d[0][1] < .02, "TirsSkins ne répond pas : la détonation commune part, à 3,0", "volume %.2f avec les effets à 0,8" % (d[0][2] if d else 0))
ZERO = re.sub(r'rbxassetid://\d+(",?\s*-- SS_)', r'rbxassetid://0\1', SRC); r, n = sons(ZERO, True, '{ 0, "sortie" }, { 1, "inspect" }, { 6, "recharge" }, { 8.5, "tir" }, { 9, "kill" }', 10); verifie(len(r) > 12, "identifiants à 0 : rien ne casse, des bruits du jeu à la place", "%d bruits" % len(r))
r, n = sons(SRC, False, ", ".join('{ %g, "kill" }' % (.5 * k) for k in range(7)), 4); v = [x[2] for x in r]; verifie(len(v) == 7 and max(v) - min(v) < 1e-3, "même volume pour les kills 1 à 7", "%.3f" % v[0])
scenes.LUA = None
dit("\n%s" % ("TOUT PASSE" if not RATE[0] else "%d VÉRIFICATION(S) RATÉE(S)" % RATE[0]))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(LIGNES) + "\n")
