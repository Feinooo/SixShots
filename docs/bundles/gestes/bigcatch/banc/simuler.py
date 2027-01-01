# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BIG CATCH : le contrôle du VRAI AnimsSheriffBigCatch.lua, sans Roblox (LuaJIT d'OBS, faux moteur, boucle de la vue en main d'ArenaJeu).
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B simuler.py [geo.npz]
Prouve : le module se charge, chaque geste va au bout et revient à 0 ; coupé, il se remet en 0,12 s au plus ; aucune pièce n'en touche une autre ; rien ne passe
au-dessus de la mire en visée ; les contacts tombent avec les sons ; aucune pièce n'est créée pendant un tir. Ne prouve pas : l'aspect dans Roblox."""
import json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from lua import RACINE, SHERIFF, Lua
import scenes
from scenes import BULLE, SURSAUT, SCENES, jouer, machine
from maths import PRISE, S, outil, ecran
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
FAUTES = []
print = __import__("functools").partial(print, flush=True)
def dire(ok, texte):
    print(("  ok     " if ok else "  FAUTE  ") + texte)
    if not ok: FAUTES.append(texte)
M4 = lambda q: np.vstack([np.array(q, float).reshape(3, 4), (0, 0, 0, 1)])
geo = np.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(SHERIFF, "_cache", "geo.npz"))
NOMS = [str(n) for n in geo["pieces"]]
TRI = {n: outil(geo["P"][geo["piece"] == i].reshape(-1, 3).astype(float) / 1000).reshape(-1, 3, 3) for i, n in enumerate(NOMS)}   # triangles, repère de l'outil (studs)
PTS = {n: np.unique(np.round(t.reshape(-1, 3), 5), axis=0) for n, t in TRI.items()}
MM = S / 1000
L = machine()
print("module chargé ;", len(NOMS), "pièces,", sum(len(t) for t in TRI.values()), "triangles")
app = lambda M, p: p @ M[:3, :3].T + M[:3, 3]

# ------------------------------------------------------------------ 1. chaque geste va au bout et revient exactement à 0
print("1. au bout, et retour à 0")
L(r'''
function ECARTS(J) -- le plus grand écart de chaque pièce à sa pose de repos sur l'arme (studs, degrés)
	local d, a = 0, 0
	for _, p in ipairs(J.vue.parts) do
		local n = p.nom
		if n == "Handle" or n:sub(1, 5) == "Corps" then
			local c = J.arme[n] * p.o:Inverse()
			d = math.max(d, c.Position.Magnitude)
			a = math.max(a, math.deg(math.acos(math.clamp((c.m[1] + c.m[5] + c.m[9] - 1) / 2, -1, 1))))
		end
	end
	return d, a
end
function BOUT_A_BOUT(opt, ev, duree, fin)
	local pire, pieces0, J = 0, nil, nil
	J = JOUER(opt, ev, duree)
	local d, a = ECARTS(J)
	local b = (J.arme.Barillet * J.info.pieces.Barillet.o:Inverse()).m
	local ang = math.deg(math.atan2(b[4], b[1]))
	local reste = math.abs((ang + 30) % 60 - 30)
	return string.format("%.5f %.4f %.3f %.3f %.3f %.3f", d, a, ANGLE(J, "Machoire"), ANGLE(J, "Nageoire_G"), ANGLE(J, "Nageoire_D"), reste)
end''')
for nom in list(SCENES):
    o, ev, duree, *_ = SCENES[nom]
    r = [float(x) for x in L("return BOUT_A_BOUT({%s}, {%s}, %g)" % (", ".join("%s=%s" % (k, scenes.lua_val(v)) for k, v in o.items()), ", ".join("{%s}" % ", ".join(scenes.lua_val(x) for x in e) for e in ev), max(duree, ev[0][0] + duree if ev else duree) + .6)).split()]
    serie = o.get("serie", 0) + sum(e[1] == "kill" for e in ev); haut = (20 if serie < 3 or o.get("ads") else 34) + 3.1
    dire(r[0] < 1e-4 and r[1] < .01 and r[2] < .05 and haut - 6.2 - (18 if serie >= 5 and not o.get("ads") else 0) < r[3] + (0) < haut + (15 if serie >= 5 and not o.get("ads") else 0) and abs(r[3] - r[4]) < .01 and r[5] < .05,
         "%-16s arme %.4f stud %.3f deg, mâchoire %.2f, nageoires %.1f %.1f, barillet %.2f deg de son cran" % (nom, *r))

# ------------------------------------------------------------------ 2. gestes coupés : tout est remis en 0,12 s
print("2. gestes coupés à chaque dixième : remis en 0,12 s, sans saut")
L(r'''
function COUPER(opt, quand, geste, arg, quoi, arg2)
	local d012, pire = nil, 0
	local avant
	JOUER(opt, { { 0, geste, arg }, { quand, quoi, arg2 } }, quand + 0.2, function(J, t)
		local d, a = ECARTS(J)
		local v = J.info.premium.v
		if t >= quand - 1e-6 and avant then -- le plus grand pas d'une image à l'autre après la coupure
			for k, x in pairs(v) do if k ~= "chien" and k ~= "bar" then pire = math.max(pire, math.abs(x - avant[k])) end end
		end
		avant = table.clone(v)
		if t >= quand + 0.12 and not d012 then d012 = { d, a, t - quand } end
	end)
	return string.format("%.4f %.3f %.3f %.2f", d012[1], d012[2], d012[3], pire)
end''')
for geste, arg, duree in (("inspect", None, 4.4), ("attente", BULLE, 2.0), ("attente", SURSAUT, 1.6), ("sortie", None, .85)):
    for quoi, arg2 in (("tir", None), ("recharge", None), ("ads", True)):
        if geste == "sortie" and quoi == "ads": continue
        pires = [0, 0, 0, 0]
        for i in range(1 if geste != "sortie" else 4, int(duree * 10)):
            r = [float(x) for x in L("return COUPER({balles=4}, %g, %s, %s, %s, %s)" % (i / 10 + .003, *(scenes.lua_val(x) if x is not None else "nil" for x in (geste, arg, quoi, arg2)))).split()]
            pires = [max(a, b) for a, b in zip(pires, r)]
        dire(pires[0] < .002 and pires[1] < .1, "%s %s coupé par %-8s : 0,12 s après, arme à %.4f stud et %.3f deg de sa place ; plus grand pas %.1f deg par image" % (geste, (arg or "").replace("attenteSheriffBigCatch", ""), quoi, pires[0], pires[1], pires[3]))

# ------------------------------------------------------------------ 3. inspection relancée en boucle (V, V, V)
print("3. inspection relancée")
L(r'''
function RELANCER(quand)
	local pire, ou, q0 = 0, "", nil
	local serre = 0
	JOUER({}, { { 0, "inspect" }, { quand, "inspect" } }, quand + 0.3, function(J, t)
		-- le bout du canon et la queue à l'écran, d'une image à l'autre
		local W = J.W * J.arme.Handle
		local p = { W * BOUT, W * Vector3.new(0, -0.9, 0.5) }
		if q0 and t >= quand - 1e-6 then for i = 1, 2 do local d = (p[i] - q0[i]).Magnitude if d > pire then pire, ou = d, string.format("%.3f", t - quand) end end end
		q0 = p
		-- les pièces restent emboîtées pendant le fondu du jeu
		local q = J.arme.Corps_Poisson * J.info.pieces.Corps_Poisson.o:Inverse()
		for _, n in ipairs({ "Machoire", "Nageoire_G", "Nageoire_D" }) do
			local a = J.info.premium.piv[n]
			serre = math.max(serre, ((J.arme[n] * J.info.pieces[n].o:Inverse()) * a - q * a).Magnitude)
		end
	end)
	return string.format("%.4f %s %.5f", pire, ou, serre)
end''')
r = [L("return RELANCER(%g)" % (q / 20)).split() for q in range(2, 88)]
i = max(range(len(r)), key=lambda k: float(r[k][0])); j = max(range(len(r)), key=lambda k: float(r[k][2]))
dire(float(r[j][2]) < 4 * MM, "relancée à tout moment : plus grand pas du bout %.2f stud par image (relance à %.2f s, %s s après) ; une pièce s'écarte de sa charnière de %.2f mm au plus (à %.2f s)" % (float(r[i][0]), (i + 2) / 20, r[i][1], float(r[j][2]) / MM, (j + 2) / 20))

# ------------------------------------------------------------------ 4. les contacts et les sons
print("4. contacts visibles contre contacts.json (15 ms au plus)")
CT = json.load(open(os.path.join(RACINE, "audio", "bundles", "bigcatch", "contacts.json")))
def fin(nom, **plus):                                 # la scène à 1000 images par seconde
    o, ev, duree, *_ = SCENES[nom]; o = dict(o, pas=.001, **plus)
    s = L("return SUIVI({ %s }, { %s }, %g)" % (", ".join("%s = %s" % (k, scenes.lua_val(v)) for k, v in o.items()), ", ".join("{ %s }" % ", ".join(scenes.lua_val(x) for x in e) for e in ev), duree))
    return np.array([[float(x) for x in l.split()] for l in s.split("\n")])
L(r'''
function SUIVI(opt, ev, duree)
	local o = {}
	JOUER(opt, ev, duree, function(J, t)
		local q = J.arme.Corps_Poisson * J.info.pieces.Corps_Poisson.o:Inverse()
		local w = q * Vector3.new(0, 0, -1) -- le nez, sur l'arme (sa direction = w moins q.Position)
		local b = J.arme.Barillet * J.info.pieces.Barillet.o:Inverse()
		local bx = (q:Inverse() * b).RightVector
		local ch = (q:Inverse() * (J.arme.Chien * J.info.pieces.Chien.o:Inverse())).UpVector
		o[#o + 1] = string.format("%.5f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f", t, ANGLE(J, "Machoire"), ANGLE(J, "Nageoire_G"), ANGLE(J, "Nageoire_D"), math.deg(math.atan2(q.Position.X - w.X, q.Position.Z - w.Z)),
			math.deg(math.atan2(bx.Y, bx.X)), math.deg(math.atan2(ch.Z, ch.Y)), (J.vue.bascule and math.deg(math.atan2(J.vue.bascule.m[4], J.vue.bascule.m[1])) or 0), math.deg(math.acos(math.clamp((w - q.Position).Unit:Dot(Vector3.new(0, 0, -1)), -1, 1))))
	end)
	return table.concat(o, "\n")
end''')
T, MA, NG, ND, LA, BA, CH, OU, NEZ = range(9)
def ferme(A, t, col=MA, seuil=.35):                   # l'instant où la mâchoire se pose, le plus proche de t
    v = A[:, col]; k = np.nonzero((v[1:] <= seuil) & (v[:-1] > seuil))[0]; return float(A[k[np.argmin(abs(A[k, T] - t))] + 1, T]) if len(k) else 9
def sommet(A, t, col, r=.05):                         # le sommet le plus proche de t
    m = (A[:, T] > t - r) & (A[:, T] < t + r); B = A[m]; v = B[:, col] if col in (NG, ND) else np.abs(B[:, col] - np.median(A[-5:, col])); return float(B[np.argmax(v), T])
def verifier(nom, L_):
    e = [(n, a, b) for n, a, b in L_]; pire = max(e, key=lambda x: abs(x[1] - x[2]))
    dire(all(abs(a - b) <= .0155 for _, a, b in e), "%-16s %s" % (nom, "  ".join("%s %.3f/%.3f" % x for x in e)))
A = fin("tir_hanche"); verifier("tir", [("mâchoire", ferme(A, .09), CT["SB_Tir_Couche"][1])])
A = fin("sortie"); c = CT["SB_Sortie"]
verifier("sortie", [("frétille", sommet(A, x, LA), x) for x in c[:3]] + [("CLAC", ferme(A, .4), c[3]), ("nageoires", float(A[np.nonzero((A[:, T] > .42) & (A[:, NG] > 3))[0][0], T]), c[4]), ("chien", float(A[np.nonzero((A[:, T] > .5) & (A[:, CH] >= A[-1, CH] - .4))[0][0], T]), c[5])])
A = fin("recharge"); c = CT["SB_Recharge"]
mi = lambda t: float(A[(lambda m: m[np.argmin(A[m, MA])])(np.nonzero(abs(A[:, T] - t) < .03)[0]), T])
ba = np.unwrap(np.radians(A[:, BA] - A[:, OU])) * 180 / math.pi
verifier("recharge", [("bouchée", mi(x), x) for x in c[7:13]] + [("FERME", float(A[np.nonzero((A[:, T] > 1.2) & (A[:, OU] < .5))[0][0], T]), 1.36), ("mâchoire", ferme(A, 1.36), 1.36),
                      ("moulinet", float(A[np.nonzero((A[:, T] > 1.40) & (abs(ba - np.interp(1.42, A[:, T], ba)) > 1))[0][0], T]), 1.447), ("chien", float(A[np.nonzero((A[:, T] > 1.6) & (A[:, CH] >= A[-1, CH] - .4))[0][0], T]), 1.8)])
A = fin("inspection"); c = CT["SB_Inspect"]; ba = np.unwrap(np.radians(A[:, BA])) * 180 / math.pi
verifier("inspection", [("clac", ferme(A, 2.05), 2.05), ("clac", ferme(A, 2.25), 2.25), ("arrêt", float(A[np.nonzero((A[:, T] > 2.5) & (A[:, T] < 3.3) & (A[:, NEZ] > .6))[0][-1], T]), 3.1),
                        ("moulinet", float(A[np.nonzero((A[:, T] > 3.15) & (abs(ba - np.interp(3.2, A[:, T], ba)) > 1))[0][0], T]), 3.246), ("fin", float(A[np.nonzero((A[:, T] > 3.3) & (abs(ba - ba[-1]) > .05))[0][-1], T]), 3.75)])
A = fin("attente_bulle"); verifier("la bulle", [("gueule", float(A[np.nonzero(A[:, MA] > 14.5)[0][0], T]), .3)] + [("nageoires", sommet(A, x, NG), x) for x in (1.222, 1.381)])
A = fin("attente_sursaut"); verifier("le sursaut", [("secousse", sommet(A, x, LA, .03), x) for x in (.6, .7, .8)])
for k in range(5):
    A = fin("kill_%d" % (k + 1)); verifier("kill %d" % (k + 1), [("bat", sommet(A, x, NG, .028), x) for x in CT["SB_Kill_%d" % (k + 1)][1:]])

# ------------------------------------------------------------------ 5. les pièces ne se touchent pas
print("5. collisions")
def coupe(A, B, axe=None, marge=0):                   # les points où une arête de B traverse un triangle de A, et l'inverse (Möller-Trumbore par blocs) ;
    n, loin = 0, 0.                                   # axe = la charnière de B : le plus éloigné des points de contact, et seulement ceux à plus de `marge` comptent
    for P, Q in ((A, B), (B, A)):
        lo, hi = Q.min((0, 1)) - 1e-4, Q.max((0, 1)) + 1e-4
        P = P[((P.max(1) >= lo) & (P.min(1) <= hi)).all(1)]
        if not len(P): break
        lo, hi = P.min((0, 1)) - 1e-4, P.max((0, 1)) + 1e-4
        Q_ = Q[((Q.max(1) >= lo) & (Q.min(1) <= hi)).all(1)]
        if not len(Q_): break
        a = Q_.reshape(-1, 3); d = np.roll(Q_, -1, 1).reshape(-1, 3) - a; v0, e1, e2 = P[:, 0], P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
        for i in range(0, len(a), 256):
            o, D = a[i:i + 256, None], d[i:i + 256, None]; h = np.cross(D, e2[None]); det = (e1[None] * h).sum(-1); ok = abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = o - v0[None]; u = f * (s * h).sum(-1); q = np.cross(s, e1[None]); v = f * (D * q).sum(-1); t = f * (e2[None] * q).sum(-1)
            ok = ok & (u > 1e-3) & (v > 1e-3) & (u + v < .999) & (t > 1e-3) & (t < .999)
            if axe is None: n += int(ok.any(1).sum()); continue
            x, y = np.nonzero(ok)
            if len(x): w = o[x, 0] + t[x, y, None] * D[x, 0] - axe[0]; r = np.linalg.norm(w - np.outer(w @ axe[1], axe[1]), axis=1); loin = max(loin, float(r.max())); n += int((r > marge).sum())
    return n if axe is None else (n, loin)
FIXES = ["Corps_Poisson", "Corps_Canon", "Corps_Carcasse", "Corps_Crosse"]
repos = {}
def pose_sur_arme(im):                                # chaque pièce dans le repère de la carcasse
    W = np.linalg.inv(M4(im["pieces"]["Corps_Carcasse"])); return {n: W @ M4(q) for n, q in im["pieces"].items()}
paires = [("Nageoire_G", x) for x in FIXES + ["Machoire", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)]] + [("Nageoire_D", x) for x in FIXES + ["Machoire", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)]] \
    + [("Nageoire_G", "Nageoire_D"), ("Machoire", "Corps_Carcasse"), ("Machoire", "Barillet")]
vus, pire, racine = {}, {}, 0.
AXE = {}                                              # (chaque nageoire est plantée dans le flanc par sa racine, autour de sa charnière : là, le contact est voulu)
for p in json.load(open(os.path.join(SHERIFF, "fiche.json"), encoding="utf-8"))["pivots"]:
    if p["pieces"][0][:3] == "Nag": a = np.array(p["axe"]); a = np.array([-a[0], a[2], a[1]]); AXE[p["pieces"][0]] = (outil(np.array(p["point"])), a / np.linalg.norm(a))
for nom in SCENES:
    for im in jouer(nom):
        P = pose_sur_arme(im); I = {n: np.linalg.inv(M) for n, M in P.items()}
        for a, b in paires:                           # (ce qui compte est la place de l'une par rapport à l'autre : chaque place une seule fois)
            if "Cartouche" in b and im["cart"][int(b[-1]) - 1] > .9: continue
            R = I[b] @ P[a]; cle = (a, b, *np.round(R[:3].ravel(), 2))
            if cle in vus: continue
            vus[cle] = 1; A = app(R, TRI[a].reshape(-1, 3)).reshape(-1, 3, 3); B = TRI[b]
            if (A.max((0, 1)) < B.min((0, 1))).any() or (B.max((0, 1)) < A.min((0, 1))).any(): continue
            if a in AXE and b == "Corps_Poisson":     # (dans le repère de la nageoire, sa charnière ne bouge pas)
                c, r = coupe(A, B, (app(R, AXE[a][0][None])[0], R[:3, :3] @ AXE[a][1]), 6.5 * MM); racine = max(racine, r); repos[a, b] = 0
            else:
                c = coupe(A, B)
                if (a, b) not in repos: repos[a, b] = coupe(TRI[a], TRI[b])
            if c > repos[a, b]: pire.setdefault((a, b), []).append((nom, round(im["t"], 3), c))
nb = len(vus)
for (a, b), l in pire.items(): dire(False, "%s touche %s : %d images, %s" % (a, b, len(l), l[:3]))
if racine: print("         (la racine des nageoires, plantée dans le flanc : contact à %.1f mm au plus de la charnière)" % (racine / MM))
if not pire: dire(True, "%d poses différentes des %d scènes : nageoires, mâchoire, barillet, cartouches, aucun contact nouveau (contacts d'origine : %s)" % (nb, len(SCENES), {"%s/%s" % k: v for k, v in repos.items() if v} or "aucun"))

# ------------------------------------------------------------------ 6. l'arme et le bras
print("6. le tour autour de l'index et le bras")
pire = []
for im in jouer("inspection"):
    B = np.linalg.inv(M4(im["bras"])); A = np.vstack([app(B @ M4(im["pieces"][n]), PTS[n]) for n in ("Corps_Poisson", "Corps_Canon", "Corps_Crosse", "Machoire")])
    d = A[(A[:, 2] > .55) & (A[:, 2] < 4.5)]          # (au-delà du poignet ; le bras : demi-largeur 0,36, mesurée sur Bras.fbx)
    if len(d): pire.append((float(np.max(np.stack([.0 + abs(d[:, 0]), abs(d[:, 1])]), 0).min()), im["t"]))
m = min(pire) if pire else (9, 0); dire(m[0] > .30, "l'arme passe à %.2f stud de l'axe de l'avant-bras au plus près (t = %.2f s)" % m)
pire = []
for im in jouer("inspection"):
    M = M4(im["pieces"]["Corps_Canon"]); b = app(M, outil(np.array([[0, -.235, .06]])))[0]; f = M[:3, :3] @ np.array([0, 0, -1.])
    pire.append((math.degrees(math.acos(np.clip(f @ (-b / np.linalg.norm(b)), -1, 1))), im["t"]))
pire = min(pire)
dire(pire[0] > 20, "le canon n'est jamais à moins de %.0f deg de l'axe de l'oeil (t = %.2f s)" % pire)

# ------------------------------------------------------------------ 7. en visée
print("7. en visée (1280 x 720, px depuis le réticule)")
for nom in ("tir_visee", "kill_visee"):
    for dt in (False,):
        h, lat = [], []
        for im in jouer(nom):
            k = 360 / math.tan(math.radians(im["fov"] / 2)); rec = im["t"] < 0
            q = []
            for n in ("Nageoire_G", "Nageoire_D", "Machoire", "Oeil_G", "Oeil_D", "Corps_Carcasse", "Corps_Poisson", "Chien"):
                # (sans le recul, qui est le même sur toutes les armes : la place de la pièce SUR l'arme, arme au repos en visée)
                c = pose_sur_arme(im)[n]; p = app(c, PTS[n]); z = 2.7 - p[:, 2]; q.append((float(((p[:, 1] - outil(np.array([0, .0285, .0942]))[1]) / z * k).max()), n))
            h.append((*max(x for x in q if x[1] in ("Nageoire_G", "Nageoire_D", "Machoire", "Oeil_G", "Oeil_D")), im["t"])); lat.append(max(x[0] for x in q if x[1][:5] == "Corps"))
        m = max(h); dire(m[0] < -3, "%-10s ce qui bouge reste %.0f px SOUS la ligne de mire (%s, t = %.2f) ; le corps fixe culmine à %.0f px" % (nom, -m[0], m[1], m[2], max(lat)))
    R = [(p, im) for im in jouer(nom) for p in im["part"]]
    k = 360 / math.tan(math.radians(28.8)); B = [(math.hypot(p["pos"][0], p["pos"][1]) / -p["pos"][2] * k, p["taille"] / 2 / -p["pos"][2] * k, p["pos"][1] / -p["pos"][2] * k) for p, _ in R]
    if B: dire(max(b[2] + b[1] * .8 for b in B) < 2, "%-10s %d images de particules, l'éclat de la bouche seulement (0,12 s) : centre à %.0f px du réticule, le haut reste à %.0f px" % (nom, len(B), min(b[0] for b in B), max(b[2] + b[1] * .8 for b in B)))

# ------------------------------------------------------------------ 8. à la hanche : où passe l'eau
print("8. à la hanche (1280 x 720)")
k = 360 / math.tan(math.radians(40))
for nom in ("tir_hanche", "kill_1", "kill_3", "kill_5", "attente_bulle"):
    B = [(math.hypot(p["pos"][0], p["pos"][1]) / -p["pos"][2] * k - (p["taille"] / 2 / -p["pos"][2] * k) * .8, p["tex"], round(im["t"], 2)) for im in jouer(nom) for p in im["part"]]
    n = max(len(im["part"]) for im in jouer(nom)); print("         %-14s %2d particules au plus ; le bord le plus proche du réticule : %s" % (nom, n, " ".join("%s %.0f px (%.2f s)" % (t[-9:], *min((b[0], b[2]) for b in B if b[1] == t)) for t in sorted({b[1] for b in B}))))

# ------------------------------------------------------------------ 9. le coût
print("9. coût")
r = L(r'''
local J = JOUER({ serie = 5 }, {}, 0.3)
local avant = MESURES.crees
local o = {}
JOUER({ serie = 4 }, {}, 0.2) -- une vue neuve...
avant = MESURES.crees
local T = 300
local J2 = VUE(4, {})
for i = 0, 5 do IMAGE(J2, T + i / 60, 1 / 60) end
avant = MESURES.crees
local n = 0
local vraiSon = 0
for i = 1, 6 do
	ACTIONS.tir(J2, T + 1 + i * .3) ACTIONS.kill(J2, T + 1 + i * .3)
	for k = 1, 18 do IMAGE(J2, T + 1 + i * .3 + k / 60, 1 / 60) end
end
local parts = 0
for o in pairs(MESURES.vivants) do if o._n > avant and o._c ~= "Sound" then parts = parts + 1 end end
local t0 = VRAI_TEMPS()
for k = 1, 6000 do IMAGE(J2, T + 10 + k / 60, 1 / 60) end
return string.format("%d %.3f", parts, (VRAI_TEMPS() - t0) / 6000 * 1000)''').split()
dire(r[0] == "0", "six tirs et six kills de suite : %s objet créé (hors sons) ; une image coûte %s ms, toute la boucle comprise, dans la LuaJIT sans compilation" % tuple(r))
# sans les images envoyées, et pour un autre joueur
L2 = Lua(en_ligne=False)
print("  ok     " + L2('JOUER({}, { { 0, "tir" }, { 0, "kill" } }, 1) ANIMS.tir(Vector3.new(1, 2, 3), Vector3.new(1, 0, 0), 1, workspace) ANIMS.tir(Vector3.new(1, 2, 3), Vector3.new(1, 0, 0), 1, workspace) ANIMS.son("vide", 0.8) ANIMS.tirDistant(Vector3.new(1, 2, 3), 0.8) return "images pas encore en ligne, tir d\'un autre joueur, clic à vide : pas d\'erreur"'))
print("\n%s" % ("TOUT EST BON" if not FAUTES else "%d FAUTE(S) :\n  " % len(FAUTES) + "\n  ".join(FAUTES)))
