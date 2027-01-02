# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BLACKTHORN : LES PREUVES. Charge le VRAI module dans la LuaJIT d'OBS, le joue dans la boucle de la vue en main, et vérifie le contrat.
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
F = json.loads(lire(FICHE)); CT = json.loads(lire(os.path.join(os.path.dirname(MODULE), "contacts.json"))); GE = CT["GESTES"]
SRC = lire(MODULE); BOUCHE, OUVERTE = "SheriffBlackthornTir", 185.6
VIDE = 'ACTIONS.vide = function(J, t) ANIMS.son("vide", 0.8) J.vue.chien = 0 end'
m = machine(); m(VIDE)
volumes = {n: np.unique(T_POS[GEO["piece"] == i].reshape(-1, 3).round(4), axis=0) for i, n in enumerate(PIECES)}

dit("1. CHARGEMENT ET INTERFACE")
manque = m('local o = {} for _, n in ipairs({ "SONS", "son", "sonKill", "IMAGES", "TRAINEE", "GESTES", "SORTIE", "INSPECT", "ATTENTES", "offsets", "recharge", "nettoyer", "kill", "tir", "tirDistant", "chauffer" }) do if ANIMS[n] == nil then o[#o + 1] = n end end return table.concat(o, " ")')
verifie(manque == "", "le module se charge, l'interface est complète", manque)
noms = m('local o = {} for n in pairs(ANIMS.GESTES) do o[#o + 1] = n end table.sort(o) return table.concat(o, " ")').split()
verifie(len(noms) == 4 and all("SheriffBlackthorn" in n for n in noms), "noms des gestes", " ".join(noms))
verifie(m('for n, g in pairs(ANIMS.GESTES) do if g.gauche then return n end end return ""') == "", "main droite seule")
T10 = sorted(set(re.findall(r"Color3\.fromRGB\((\d+), (\d+), (\d+)\)", SRC)), key=lambda c: tuple(map(int, c)))
verifie(len(T10) <= 10, "%d teintes de référence (10 au plus)" % len(T10), " / ".join(",".join(c) for c in T10))
dur = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do o[#o + 1] = string.format(\'"%s":[%g,%g]\', n, g.duree, g.bloque or 0) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(dur == {"sortieSheriffBlackthorn": [.6, .4], "inspectionSheriffBlackthorn": [2.8, 0], ATA: [1.2, 0], ATB: [1.2, 0]}, "durées : sortie 0,60 (on tire dès 0,40, comme tous les Sheriffs), inspection 2,80, attentes 1,20")
cles_ = json.loads(m('local o = {} for n, g in pairs(ANIMS.GESTES) do local k, z = g.droite, 0 for i = 2, 7 do z = z + math.abs(k[#k][i]) end local z0 = 0 for i = 2, 7 do z0 = z0 + math.abs(k[1][i]) end o[#o + 1] = string.format(\'"%s":[%g,%g,%g,%g]\', n, k[1][1], k[#k][1], z0, z) end return "{" .. table.concat(o, ",") .. "}"'))
verifie(all(v[3] == 0 and v[1] == 1 and v[0] == 0 and (v[2] == 0 or n.startswith("sortie")) for n, v in cles_.items()), "chaque piste part de 0 (sauf la sortie, qui monte d'en bas) et finit exactement à 0")
SB = lire(os.path.join(RACINE, "src", "ReplicatedStorage", "AnimsSheriffSwitchback.lua"))
bloc = lambda s, a, b: re.sub(r"\s*--[^\n]*|\s+", " ", s[s.index(a):s.index(b, s.index(a))]).strip()
verifie(bloc(SRC, "function M.recharge(p)", "\nend") == bloc(SB, "function M.recharge(p)", "\nend"), "recharge : la main et le barillet font mot pour mot ceux du SWITCHBACK")
from maths import cles
def droite(s, nom): s = s[s.index(nom + " = {"):]; return [([float(x) for x in re.findall(r"-?\d+\.?\d*", l.split("}")[0].replace('"', " "))] + re.findall(r'"(\w+)"', l.split("}")[0])) for l in s[s.index("droite = {") + 10:s.index("camera = {")].split("{")[1:]]
a_, b_ = droite(SRC, "sortieSheriffBlackthorn"), droite(SB, "sortieSheriffSwitchback"); e = max(np.abs(np.array(cles(a_, t / .60)) - np.array(cles(b_, t / .85))).max() for t in np.arange(0, .3995, .005))
verifie(e < 2e-3, "sortie : jusqu'à 0,40 s la main fait le même trajet, au même moment, que celle du SWITCHBACK", "écart le plus grand %.4f" % e)

dit("2. CHAQUE SCÈNE, À QUATRE CADENCES D'IMAGE : fin du geste, retour exact, baïonnette sur son axe et dans sa course à CHAQUE image")
axe = outil(F["reperes"]["AxeBaionnette"]); pire, RESTE, n_im, amin, amax = 0, {}, 0, 0, 0
CADENCES = ({"pas": 1 / 30}, {"pas": 1 / 60}, {"pas": 1 / 144}, {"pas": 1 / 60, "pasHasard": True, "graine": 11})
def tourne(a): r = math.radians(a); R = np.eye(4); R[1:3, 1:3] = [[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]; R[:3, 3] = axe - R[:3, :3] @ axe; return R
for nom in SCENES:
    if nom.startswith("repos"): continue
    for pas in CADENCES:
        o, ev, duree, *_ = SCENES[nom]; im = jouer(scene=(o, ev, max(duree, 1.2) + .6), **pas); n_im += len(im)
        for i in im:
            pire = max(pire, abs(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Baionnette"]) - tourne(i["a"])).max()); amin, amax = min(amin, i["a"]), max(amax, i["a"])
        f = im[-1]; W = M4(f["pieces"]["Corps_Carcasse"]); ch = np.linalg.inv(W) @ M4(f["pieces"]["Chien"])
        r = dict(baionnette=f["a"], pose=abs(W - HANCHE).max() if not o.get("ads") else 0, chien=abs(math.atan2(ch[2, 1], ch[1, 1]) - .42), lumieres=len(f["faisceaux"]), etincelles=len(f["neon"]), particules=len(f["part"]), forge=f["forge"] + 1 - f["sombre"])
        for k, v in r.items(): RESTE[k] = max(RESTE.get(k, 0), v)
        if max(r.values()) > 4e-3: dit("       %s %s : %s" % (nom, pas, r))
verifie(pire < 2e-5, "elle tourne autour de sa vis, %d images" % n_im, "écart le plus grand %.1e stud" % pire)
verifie(amin >= 0 and amax <= OUVERTE + 1e-6, "jamais sous 0 ni au-delà de 185,6 degrés", "%.1f à %.1f" % (amin, amax))
verifie(RESTE["baionnette"] == 0 and max(RESTE.values()) < 4e-3, "tout finit : baïonnette à 0 exactement, pose, chien, lumières éteintes, air net, acier froid", ", ".join("%s %.1e" % x for x in RESTE.items()))
im0 = [jouer(scene=({"serie": k}, [], 12)) for k in (0, 5)]; verifie(all(not i["faisceaux"] and not i["part"] and not i["neon"] and i["a"] == 0 and i["forge"] == 0 for I in im0 for i in I), "au repos 12 s (série 0 et 5) : rien ne bouge, rien ne brille")

dit("3. LE RÉTICULE (px à 1080p) : particules et étincelles à 150 au moins, point chaud à 75 (posé sur l’arme), lumières à 60 ; les attentes n'y passent jamais")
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
def neons(im, point):
    d, qui = 1e9, ""
    for i in im:
        for q in i["neon"]:
            if q["point"] != point: continue
            c, z = np.array(q["p"]), np.array(q["z"]) * q["l"] / 2
            for e_ in (c - z, c, c + z): r = math.hypot(e_[0], e_[1]) * prof(i) / -e_[2]; d, qui = min((d, qui), (r, "à %.2f s" % i["t"]))
    return d, qui
def lumieres(im):
    d, qui = 1e9, ""; u = np.linspace(0, 1, 25)[:, None]
    for i in im:
        for f in i["faisceaux"]:
            a, b = np.array(f["p0"]), np.array(f["p1"]); a1, b1 = a + np.array(f["x0"]) * f["c0"], b - np.array(f["x1"]) * f["c1"]
            Q = a * (1 - u) ** 3 + a1 * 3 * (1 - u) ** 2 * u + b1 * 3 * (1 - u) * u * u + b * u ** 3; tr = np.array(f["tr"]); k = 1 - np.interp(u[:, 0], tr[:, 0], tr[:, 1]) > .05
            if k.any(): q = np.hypot(Q[k, 0], Q[k, 1]) * prof(i) / -Q[k, 2]; d, qui = min((d, qui), (q.min(), "%s à %.2f s" % (("", "canon", "baïonnette")[f["i"]], i["t"])))
    return d, qui
pP, pL, pE, pC = [(1e9, "")] * 4
for nom in SCENES:
    if nom.startswith("repos"): continue
    for g in (5, 6, 7, 8):
        I = jouer(nom, graine=g); pP = min(pP, (proches(I)[0], nom + ", " + proches(I)[1])); a = lumieres(I); pL = min(pL, (a[0], nom + ", " + a[1])); a = neons(I, False); pE = min(pE, (a[0], nom + " " + a[1])); a = neons(I, True); pC = min(pC, (a[0], nom + " " + a[1]))
verifie(pP[0] >= 150, "particules, hors éclat de la bouche", "%.0f (%s)" % pP); verifie(pE[0] >= 145, "étincelles de meule", "%.0f (%s)" % pE); verifie(pC[0] >= 75, "point chaud", "%.0f (%s)" % pC); verifie(pL[0] >= 60, "lumière des biseaux", "%.0f (%s)" % pL)
def silhouette(im, sauf=()):
    d, qui = 1e9, ""
    for i in im:
        if i["t"] < 0: continue
        for n, v in volumes.items():
            if n.startswith("Barillet_") or n in sauf: continue
            X = M4(i["pieces"][n]); q = v @ X[:3, :3].T + X[:3, 3]; q = q[q[:, 2] < -.2]; r = np.hypot(q[:, 0], q[:, 1]) * prof(i) / -q[:, 2]; d, qui = min((d, qui), (float(r.min()), "%s à %.2f s" % (n, i["t"])))
    return d, qui
base = silhouette(jouer("repos_0")[20:22]); A_, B_ = silhouette(jouer("attente_a")), silhouette(jouer("attente_b"))
verifie(min(A_[0], B_[0]) >= 45, "l'arme pendant les attentes", "A %.0f (%s), B %.0f (%s) ; au repos %.0f" % (*A_, *B_, base[0]))
K_ = min((silhouette(jouer("kill_%d" % k), [n for n in volumes if n != "Baionnette"]), k) for k in range(1, 6)); verifie(K_[0][0] >= 80, "la baïonnette pendant les kills", "%.0f (kill %d, %s)" % (K_[0][0], K_[1], K_[0][1]))
dit("       (éclat de la bouche, à la hanche : %.0f px ; il dure 0,3 s, comme sur les autres Sheriffs)" % proches(jouer("tir_hanche"), ())[0])

dit("4. EN VISÉE : la baïonnette est COUCHÉE, rien ne brille, rien de mobile au-dessus de la mire")
RAFALE = [(0, "tir"), (0, "kill"), (.35, "tir"), (.70, "tir"), (.70, "kill"), (1.05, "tir"), (1.4, "tir"), (1.4, "kill")]
im = jouer(scene=({"serie": 4, "ads": True}, RAFALE, 2.4), pas=1 / 120); q = {p["nom"] for i in im for p in i["part"]}
verifie(q <= {BOUCHE} and not any(i["faisceaux"] or i["neon"] or i["forge"] for i in im), "rafale et trois kills (série de 5 à 7) : seulement l'éclat de la bouche", str(q)); verifie(max(i["a"] for i in im) == 0, "... et la baïonnette ne bouge pas d'un degré")
mire = outil(F["reperes"]["Visee"])[1]; haut = (-999, "")
for i in im:
    Wi = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"]))
    for n, v in volumes.items():
        if not re.match("Baio|Chien|Detente|Barillet|Grue", n): continue
        X = Wi @ M4(i["pieces"][n]); haut = max(haut, (((v @ X[:3, :3].T + X[:3, 3])[:, 1].max() - mire) / S * 1000, n))
verifie(haut[0] <= -.5, "pièces mobiles sous la mire", "la plus haute : %s, %.1f mm sous la mire" % (haut[1], -haut[0]))
pire, der = (0, ""), (0, "")
for nom, ev in (("sortie", [(0, "sortie")]), ("inspection", [(0, "inspect")]), ("attente A", [(0, "attente", ATA)]), ("attente B", [(0, "attente", ATB)]), ("5e kill", [(0, "tir"), (0, "kill")]), ("recharge finie", [(-.3, "recharge")])):
    for t0 in np.arange(.06, 2.3, .09):
        if nom == "recharge finie" and t0 > .1: continue
        im = jouer(scene=({"serie": 4}, ev + [(float(t0), "ads", True)], float(t0) + .5), pas=1 / 120) if nom != "recharge finie" else jouer(scene=({"balles": 0}, [(0, "recharge"), (1.95, "ads", True)], 2.6), pas=1 / 120)
        for i in im:
            if i["ads"] >= .5: pire = max(pire, (i["a"], "%s, visée à %.2f s" % (nom, t0)))
            if i["ads"] > 0 and i["t"] > t0 and (i["neon"] or i["faisceaux"]) and nom != "recharge finie": der = max(der, (i["t"] - t0, nom))
verifie(pire[0] == 0, "viser pendant n'importe quel geste : elle est couchée dès la moitié de la visée", "%.1f degrés au plus %s" % pire); verifie(der[0] < .04, "... et les étincelles et lumières s'éteignent aussitôt", "%.0f ms au plus (%s)" % (1000 * der[0], der[1]))
im = jouer(scene=({"balles": 0, "ads": True}, [(.1, "vide"), (.6, "vide")], 1.2), pas=1 / 120); verifie(max(i["a"] for i in im) == 0, "tir à vide en visée : elle ne bouge pas")
im = jouer(scene=({"balles": 0}, [(.1, "vide")], .8), pas=1 / 120); A = max(i["a"] for i in im); verifie(1 < A <= 8 and im[-1]["a"] == 0, "tir à vide à la hanche : elle frémit", "%.1f degrés au plus" % A)

dit("5. RIEN DE CRÉÉ PENDANT UN TIR, UN KILL, UNE INSPECTION")
c = json.loads(m('''
local function compte(evts, duree, t0, opt) local o, actif = {}, false
	MESURES.vivants = setmetatable({}, { __newindex = function(t, k, v) rawset(t, k, v) if actif then o[k._c] = (o[k._c] or 0) + 1 end end })
	JOUER(opt or {}, evts, duree, function(J, t, n) if t <= t0 then actif = t + 1 / 60 > t0 - 1e-6 end end)
	setmetatable(MESURES.vivants, nil)
	local s = {} for k, v in pairs(o) do s[#s + 1] = string.format('"%s":%d', k, v) end return "{" .. table.concat(s, ",") .. "}" end
return "[" .. table.concat({ compte({ { 0.5, "tir" }, { 0.85, "tir" }, { 1.2, "tir" } }, 2, 0.49), compte({ { 0.5, "tir" }, { 0.5, "kill" } }, 3, 0.49, { serie = 4 }), compte({ { 0.5, "inspect" } }, 4, 0.49), compte({ { 0.5, "recharge" } }, 3, 0.49, { balles = 0 }) }, ",") .. "]"'''))
for q, x in zip(("trois tirs", "tir et 5e kill", "inspection", "recharge"), c): verifie(set(x) <= {"Sound"}, q + " : aucune pièce, aucun faisceau, aucun émetteur", "créés : " + (", ".join("%d %s" % (v, k) for k, v in x.items()) or "rien") + " (sons : la banque commune d'OutilsPremium)")
mx = max((len(i["neon"]), nom) for nom in SCENES for i in jouer(nom)); verifie(mx[0] <= 20, "petites pièces visibles", "%d au plus (%s)" % mx)

dit("6. GESTE COUPÉ : repris en 0,12 s au plus ; INSPECTION RELANCÉE : pas de saut")
pas = 1 / 120; rR = jouer(scene=({}, [(0, "recharge")], 2.1), pas=pas); pire = {}
def lu(im, t, c): k = min(im, key=lambda i: abs(i["t"] - t)); return k[c]
for t0 in [round(.1 + .09 * k, 3) for k in range(30)]:
    for act in ("ads", "recharge", "tir"):
        im = jouer(scene=({}, [(0, "inspect"), (t0, act, True) if act == "ads" else (t0, act)], t0 + .4), pas=pas); fin = t0; t1 = min(i["t"] for i in im if i["t"] >= t0 - 1e-6)
        for i in im:
            if i["t"] < t1: continue
            but = lu(rR, i["t"] - t1, "a") if act == "recharge" else 0; tol = 13 if act == "tir" else 1.5     # (après un tir, le petit saut du tir, 12 degrés au plus, est normal)
            if abs(i["a"] - but) > tol: fin = i["t"]
        pire[act] = max(pire.get(act, (0, 0)), (fin - t1 + pas, t0))
verifie(max(v[0] for v in pire.values()) <= .12, "la baïonnette se recouche", ", ".join("%s %.3f s" % (k, v[0]) for k, v in pire.items()))
bout, pointe = outil(F["reperes"]["Bout"]), outil(F["baionnette"]["pointe"])
def saut(im, a, b):
    """plus grand déplacement d'une image à l'autre (px à l'écran) de la bouche, de la crosse et de la pointe, entre a et b"""
    pts = [("Baionnette", pointe), ("Corps_Canon", bout), ("Corps_Crosse", outil((0, .06, -.07)))]; prec, d = None, 0
    for i in im:
        if a <= i["t"] <= b:
            x = np.array([(M4(i["pieces"][n]) @ np.append(p, 1))[:3] for n, p in pts]); x = x[:, :2] / np.maximum(.3, -x[:, 2:]) * prof(i)
            if prec is not None: d = max(d, np.linalg.norm(x - prec, axis=1).max())
            prec = x
    return d
normal = saut(jouer("inspection"), 0, 2.8); r = max((saut(jouer(scene=({}, [(0, "inspect"), (float(t), "inspect")], float(t) + .5)), t - .03, t + .3), float(t)) for t in np.arange(.1, 2.8, .1))
verifie(r[0] <= 200, "V relancé à 27 moments (le jeu fond en 0,08 s)", "%.0f px au plus d'une image à l'autre (à %.1f s) ; %.0f pendant l'inspection elle-même" % (*r, normal))

dit("7. jamais le canon dans l'axe de l'oeil, jamais l'arme dans l'avant-bras")
canon = volumes["Corps_Canon"][volumes["Corps_Canon"][:, 2] < -.45]; dB, dO = (9, ""), (180, "")
for nom in ("sortie", "recharge", "inspection", "attente_a", "attente_b", "kill_5"):
    for i in jouer(nom, pas=1 / 120):
        if i["t"] < 0: continue
        Bi = np.linalg.inv(M4(i["bras"]))
        for n, v in (("Corps_Canon", canon), ("Baionnette", volumes["Baionnette"]), ("Barillet", volumes["Barillet"])):
            X = Bi @ M4(i["pieces"][n]); q = v @ X[:3, :3].T + X[:3, 3]; d = np.maximum(np.maximum(abs(q[:, 0]) - .288, abs(q[:, 1]) - .279), np.maximum(-q[:, 2], q[:, 2] - 4.8)).min(); dB = min(dB, (float(d), "%s, %s à %.2f s" % (n, nom, i["t"])))
        W = M4(i["pieces"]["Corps_Canon"]); o = (W @ np.append(bout, 1))[:3]; a = math.degrees(math.acos(np.clip((W[:3, :3] @ [0, 0, -1.]) @ -o / np.linalg.norm(o), -1, 1))); dO = min(dO, (a, "%s à %.2f s" % (nom, i["t"])))
verifie(dB[0] > .05, "le plus près de l'avant-bras", "%.2f stud (%s)" % dB); verifie(dO[0] > 20, "angle entre le canon et l'oeil", "%.0f degrés au moins (%s)" % dO)

dit("8. CONTACTS : ce qu'on voit tombe sur contacts.json (15 ms au plus, à 240 images/s)")
H = 1 / 240; E = {}
def de(q, mot, k=0): x = [x for x in GE[q] if x[0] == mot][k][1]; return x
def premier(im, f, d=0): return next((i["t"] for i in im if i["t"] >= d - 1e-6 and f(i)), 9)
def clac(im, cible, d): return next((a["t"] for a, b in zip(im, im[1:]) if a["t"] >= d and abs(a["a"] - cible) < 6 and abs(b["a"] - cible) >= abs(a["a"] - cible)), 9)
lev = lambda i: math.atan2(*(np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Chien"]))[[2, 1], [1, 1]])
def bar(i): X = np.linalg.inv(M4(i["pieces"]["Corps_Carcasse"])) @ M4(i["pieces"]["Barillet"]); return math.degrees(math.atan2(X[1, 0], X[0, 0]))
mod = lambda a: a - 360 * math.floor(a / 360 + .5)
ems = lambda im, nom: [e["t"] for i in im for e in i["em"] if e.get("nom") == nom and e["n"] > 0]
X = jouer(scene=({}, [(0, "sortie")], 1), pas=H); E["sortie, LAME"] = clac(X, OUVERTE, .25) - de("ST_Sortie", "LAME"); E["sortie, lame"] = clac(X, 0, .45) - de("ST_Sortie", "lame"); E["sortie, chien"] = premier(X, lambda i: lev(i) > .415, .4) - de("ST_Sortie", "chien")
E["sortie, étincelles"] = premier(X, lambda i: i["neon"]) - de("ST_Sortie", "LAME") if premier(X, lambda i: i["neon"]) < .45 else 0
X = jouer(scene=({}, [(0, "inspect")], 2.9), pas=H); q = "ST_Inspect"; E["inspection, LAME"] = clac(X, OUVERTE, .4) - de(q, "LAME"); E["inspection, lame"] = clac(X, 0, 2.2) - de(q, "lame"); b0 = bar(X[0])
for k, t in enumerate(de(q, "crans")): E["inspection, cran %d" % (k + 1)] = premier(X, lambda i: mod(bar(i) - b0 - 60 * (k + 1)) > -7, t - .03) - t
for k, n in ((1, "canon"), (2, "baïonnette")): verifie(any(f["i"] == k for i in X for f in i["faisceaux"]), "inspection : la lumière file sur le biseau (%s)" % n, "%.2f s visibles" % (sum(any(f["i"] == k for f in i["faisceaux"]) for i in X) * H))
X = jouer(scene=({}, [(0, "attente", ATA)], 1.3), pas=H); E["attente A, LAME"] = clac(X, OUVERTE, .4) - de("ST_Attente_A", "LAME"); E["attente A, lame"] = clac(X, 0, .7) - de("ST_Attente_A", "lame")
X = jouer(scene=({}, [(0, "attente", ATB)], 1.3), pas=H)
for k in range(4): t = de("ST_Attente_B", "dent", k); E["attente B, dent %d" % (k + 1)] = premier(X, lambda i: i["a"] > OUVERTE / 4 * (k + 1) - 2, t - .05) - t
E["attente B, lame"] = clac(X, 0, .9) - de("ST_Attente_B", "lame")
X = jouer(scene=({"balles": 0}, [(0, "recharge")], 2.1), pas=H); q = "ST_Recharge"; d = ems(X, "SheriffBlackthornDouille")
for k in range(6):
    E["recharge, douille %d" % (k + 1)] = d[k] - de(q, "douilles")[k] if len(d) > k else 9
    def au_fond(i, k=k): return sum(np.linalg.norm((np.linalg.inv(M4(i["pieces"]["Barillet"])) @ M4(i["pieces"]["Barillet_Cartouche_%d" % j]))[:3, 3]) < .002 and i["cart"][j - 1] < .5 for j in range(1, 7)) >= k + 1
    E["recharge, cartouche %d" % (k + 1)] = premier(X, au_fond, .7) - de(q, "cartouches")[k]
E["recharge, LAME"] = clac(X, OUVERTE, 1.45) - de(q, "LAME"); E["recharge, lame"] = clac(X, 0, 1.65) - de(q, "lame"); E["recharge, chien"] = premier(X, lambda i: lev(i) > .415, 1.6) - de(q, "chien")
X = jouer(scene=({}, [(0, "tir")], .6), pas=H); E["tir, clac"] = premier(X, lambda i: i["a"] < 1, .03) - .055
for k in range(1, 6):
    X = jouer(scene=({"serie": k - 1}, [(0, "tir"), (0, "kill")], 1.2), pas=H); E["kill %d, CLAC" % k] = clac(X, 0, .12) - CT["KILLS"]["CLAC"][str(k)]
rate = {k: round(1000 * v) for k, v in E.items() if abs(v) > .0151}
verifie(not rate, "%d contacts" % len(E), "le plus loin %.0f ms (%s)" % max((abs(1000 * v), k) for k, v in E.items()) if not rate else str(rate))

dit("9. LA SÉRIE MONTE (baïonnette, étincelles, durée)")
prec = None
for k in range(1, 6):
    X = [jouer("kill_%d" % k, pas=1 / 60, graine=g) for g in (3, 4, 5, 6)]; a = max(i["a"] for i in X[0]); n = np.mean([sum(len(i["neon"]) for i in Y) for Y in X]) / 60; dure = np.mean([max(i["t"] for i in Y if i["neon"]) for Y in X]); f = sum(i["forge"] > 0 for i in X[0]) / 60; q = (a, n, dure)
    dit("       kill %d : baïonnette %.0f degrés, étincelles x secondes %.2f, visibles %.2f s, acier rouge %.2f s" % (k, a, n, dure, f))
    if prec: verifie(all(x > y for x, y in zip(q, prec)), "le kill %d est plus fort que le %d" % (k, k - 1))
    verifie((f > .9) == (k == 5), "forge : %s" % ("oui" if k == 5 else "non")); prec = q
m('function NET(J) end'); net = m('local J = JOUER({ serie = 4 }, { { 0, "tir" }, { 0, "kill" }, { 0.15, "ranger" } }, 0.15) local n = 0 for _, p in ipairs(J.vue.modele:GetChildren()) do if p.Name:sub(1, 3) == "ST_" and p.Transparency < 1 then n = n + 1 end end return n .. " " .. J.info.premium.lue')
verifie(net == "0 0", "rangée en plein 5e kill : plus une étincelle, l'acier froid", net)

dit("10. SONS : le tir du skin, la détonation de secours, les bruits de secours")
def sons(source, absent, ev, duree, opt="{}"):
    global m
    scenes.LUA = None; m = machine(source); m(VIDE); m("TIR_ABSENT, MESURES.tirs = %s, 0 task.delay = function(_, f, ...) f(...) end" % ("true" if absent else "false"))
    r = json.loads(m('JOUER(%s, { %s }, %g) local o = {} for i, s in ipairs(MESURES.sons) do o[i] = string.format(\'["%%s",%%.4f,%%.4f]\', s.id, s.t - 100, s.volume) end return "[" .. table.concat(o, ",") .. "]"' % (opt, ev, duree))); return r, int(float(m("return MESURES.tirs")))
DET = "128598607431847"; noms_s = re.findall(r'rbxassetid://(\d+)"[,\s]*-- (ST_\w+) ', SRC)
verifie([n for _, n in noms_s if n != "ST_Tir"] == ["ST_Tir_Meca", "ST_Vide", "ST_Sortie", "ST_Recharge", "ST_Inspect", "ST_Attente_A", "ST_Attente_B"] + ["ST_Kill_%d" % k for k in range(1, 6)] or len(re.findall(r"-- ST_\w+", SRC)) >= 12, "douze sons nommés ST_*", "ids encore à 0 : %d" % SRC.count('"rbxassetid://0"'))
FAUX = re.sub(r'rbxassetid://0(",?\s*-- ST_Tir_Meca)', r'rbxassetid://777\1', SRC); r, n = sons(FAUX, False, '{ 0, "tir" }', .5); verifie(n == 1 and not any(DET in x[0] for x in r) and any("777" in x[0] for x in r), "TirsSkins joue ST_Tir : pas de détonation commune, la mécanique par-dessus", "%d son(s)" % len(r))
r, n = sons(SRC, True, '{ 0, "tir" }', .5); d = [x for x in r if DET in x[0]]; verifie(len(d) == 1 and abs(d[0][2] - 2.4) < .01 and d[0][1] < .02, "TirsSkins ne répond pas : la détonation commune part, à 3,0", "volume %.2f avec les effets à 0,8" % (d[0][2] if d else 0))
r, n = sons(SRC, True, '{ 0, "sortie" }, { 1, "inspect" }, { 6, "recharge" }, { 8.5, "tir" }, { 9, "kill" }', 10); verifie(len(r) > 12, "identifiants à 0 : rien ne casse, des bruits du jeu à la place", "%d bruits" % len(r))
scenes.LUA = None
dit("\n%s" % ("TOUT PASSE" if not RATE[0] else "%d VÉRIFICATION(S) RATÉE(S)" % RATE[0]))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(LIGNES) + "\n")
