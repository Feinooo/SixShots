"""SIX SHOTS, couteau papillon SWITCHBACK : LE GÉNÉRATEUR. Écrit AnimsSwitchback.lua (ce dossier) à partir de choregraphie.py (les gestes de la vidéo) et d'entete.lua.
  bash py.sh gestes.py        (30 s ; reprend les ids de sons déjà posés dans src/ReplicatedStorage/AnimsSwitchback.lua)
Ordre complet : releve/mesures.py (tableaux) -> placer_main.py (la main) -> gestes.py -> controler.py -> comparer.py / simuler.py."""
import os, re, sys
from choregraphie import *
SRC = os.path.join(Z.RACINE, "src", "ReplicatedStorage", "AnimsSwitchback.lua")
def nb(x, d=3): s = ("%.*f" % (d, x)).rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def angles(M, avant):
    """rotation -> (rx, ry, rz) de CFrame.Angles, au plus près de la clé d'avant (pas de tour de trop)"""
    sy = np.clip(M[0, 2], -1, 1); ry = np.arcsin(sy)
    if abs(sy) > .9999: rx, rz = (np.arctan2(M[1, 0], M[1, 1]) - avant[2] * 0, 0.0)
    else: rx, rz = np.arctan2(-M[1, 2], M[2, 2]), np.arctan2(-M[0, 1], M[0, 0])
    C = []
    for a in ((rx, ry, rz), (rx + np.pi, np.pi - ry, rz + np.pi)): a = np.array(a); C.append(a + 2 * np.pi * np.round((avant - a) / (2 * np.pi)))
    return min(C, key=lambda a: np.abs(a - avant).sum())
def reduire(K, tol):
    """enlève les clés qu'une droite remplace à tol près (Douglas-Peucker)"""
    K = np.asarray(K)
    def r(i, j):
        if j <= i + 1: return []
        y = np.interp(K[i + 1:j, 0], K[[i, j], 0], K[[i, j], 1]); e = np.abs(y - K[i + 1:j, 1]); k = int(e.argmax()); return [] if e[k] <= tol else r(i, i + 1 + k) + [i + 1 + k] + r(i + 1 + k, j)
    return K[[0, *r(0, len(K) - 1), len(K) - 1]]
TEMPS = dict(sortie=np.r_[np.arange(0, .6001, 1 / 90), .65, .75, .85], inspection=np.r_[np.arange(0, .7001, 1 / 90), np.arange(.7167, .9601, 1 / 60), 1.0, 1.4, 1.8, 2.2, 2.58, 2.62, np.arange(2.64, 3.06, 1 / 75), np.arange(3.065, 3.301, 1 / 100), np.arange(3.315, 3.89, 1 / 50), 3.90], attenteA=np.linspace(0, 1.20, 61), attenteB=np.linspace(0, 1.40, 71))
NOMS = ("Ecart", "Hausse", "Avance", "Lame", "MancheA")
def geste(nom, note, son, fic, eclats):
    f, d = GESTES[nom][:2]; T = TEMPS[nom]; av = np.zeros(3); D = []
    for t in T:
        TA, L, B, g = f(t); M = main(manche(TA, L), g); av = angles(M[:3, :3], av); D.append((t / d, *M[:3, 3], *av))
    tf = np.unique(np.r_[np.arange(0, d, 1 / 240), d, [e[0] for e in eclats]]); V = []
    for t in tf: TA, L, B, g = f(t); V.append((g[0], g[1], -g[2], L, B))
    V = np.array(V); V[-1] = 0
    o = ["\t-- " + l for l in note.strip().splitlines()] + ["\t%s = {" % fic, "\t\tduree = %s," % nb(d), '\t\tsons = { { 0, "%s" } },' % son, "\t\teclats = { " + ", ".join("{ %s, %d }" % (nb(t), n) for t, n in eclats) + " }, -- (secondes, grains)", "\t\tpieces = {"]
    for i, n in enumerate(NOMS):
        K = reduire(np.c_[tf / d, V[:, i]], .5 if i > 2 else .006); o.append("\t\t\t%s = { " % n + ", ".join('{ %s, %s, "lin" }' % (nb(a, 4), nb(b, 1 if i > 2 else 3)) for a, b in K) + " },")
    return o + ["\t\t},", "\t\tdroite = {"] + ["\t\t\t{ " + ", ".join(nb(v, 4 if i == 0 else 3) for i, v in enumerate(l)) + " }," for l in D] + ["\t\t},", "\t},"]
def quat(R):
    K = np.array([[R[0,0]-R[1,1]-R[2,2], 0, 0, 0], [R[0,1]+R[1,0], R[1,1]-R[0,0]-R[2,2], 0, 0], [R[0,2]+R[2,0], R[1,2]+R[2,1], R[2,2]-R[0,0]-R[1,1], 0], [R[2,1]-R[1,2], R[0,2]-R[2,0], R[1,0]-R[0,1], R[0,0]+R[1,1]+R[2,2]]]) / 3
    w, v = np.linalg.eigh(K); q = v[:, -1]; return q if q[3] >= 0 else -q
def coup(nom, note, fic, sons):
    f = GESTES[nom][0]; T = np.r_[np.arange(0, .1601, 1 / 120), np.arange(.17, .4401, 1 / 90), np.arange(.455, .7799, 1 / 60), .78]; o = ["\t-- " + l for l in note.strip().splitlines()] + ["\t%s = {" % fic, "\t\tsons = { " + ", ".join('{ %s, "%s", 1, 1 }' % (nb(t), s) for t, s in sons) + " },", "\t\tpieces = {},", "\t\tpiste = construire({"]
    for t in T: TA = f(t)[0]; M = main(TA); o.append("\t\t\t{ " + ", ".join([nb(t, 4)] + [nb(x, 3) for x in M[:3, 3]] + [nb(x, 4) for x in quat(M[:3, :3])]) + " },")
    return o + ["\t\t}),", "\t},"]
def eventail(nom, t0, t1):
    """7 points du couteau, de la lame vers le manche, pendant [t0, t1] : une courbe de Bézier chacun (moindres carrés), jamais à moins de 42 px du réticule (1080p)"""
    f = GESTES[nom][0]; T = np.linspace(t0, t1, 25); A = [f(t)[0] for t in T]; L = []
    for s in np.linspace(.0, 1.3, 131):
        p = Z.POINTE + (MIL - Z.POINTE) * s + np.array([0, -.10 * np.sin(np.pi * min(1, s * 1.1)), 0]) * 0; P = np.array([(a @ np.append(p, 1))[:3] for a in A]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u /= u[-1]
        for _ in range(60):
            B = np.stack([(1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3], 1); C = np.zeros((4, 3)); C[0], C[3] = P[0], P[-1]; C[1:3] = np.linalg.lstsq(B[:, 1:3], P - B[:, [0]] * P[0] - B[:, [3]] * P[-1], rcond=None)[0]
            w = np.linspace(0, 1, 401)[:, None]; Q = C[0] * (1 - w) ** 3 + 3 * C[1] * (1 - w) ** 2 * w + 3 * C[2] * (1 - w) * w * w + C[3] * w ** 3; u = np.maximum.accumulate(w[((P[:, None] - Q[None]) ** 2).sum(-1).argmin(1), 0]); u[0], u[-1] = 0, 1
        e = np.sqrt(((P[:, None] - Q[None]) ** 2).sum(-1).min(1)).max(); v = np.linspace(0, 1, 60)[:, None]; q = C[0] * (1 - v) ** 3 + 3 * C[1] * (1 - v) ** 2 * v + 3 * C[2] * (1 - v) * v * v + C[3] * v ** 3; q = q[q[:, 2] < -.4]; d = np.hypot(q[:, 0], q[:, 1]) / -q[:, 2] * FJ * 1080; L.append((s, C, d.min(), e))
    bons = [x for x in L if x[2] >= 46]; I = np.linspace(0, len(bons) - 1, 7).round().astype(int); print("  éventail %s : %d traits possibles sur %d ; gardés à" % (nom, len(bons), len(L)), [round(float(bons[i][0]), 2) for i in I], "px du réticule", [round(float(bons[i][2])) for i in I], "écart %.3f" % max(bons[i][3] for i in I))
    return "\t{\n" + "\n".join("\t\t{ " + ", ".join("Vector3.new(%s)" % ", ".join(nb(x, 3) for x in p) for p in bons[i][1]) + " }," for i in I) + "\n\t},"
def ecrire():
    v3 = lambda v: ", ".join(nb(x, 4) for x in v)
    D = np.load(Z.MAILLES); P = D["Corps_MancheA_pos"].reshape(-1, 3); P = P @ Z.B2T[:3, :3].T; bout = P[P[:, 2].argmax()].copy(); bout[0] = 0; bout[2] -= .03
    s = open(os.path.join(ICI, "entete.lua"), encoding="utf-8").read()
    for k, v in (("POINTE", v3(Z.POINTE)), ("BOUT", v3(bout)), ("AXE_LAME", v3(AL)), ("AXE_MANCHE", v3(AM)), ("EVENTAIL", eventail("coup1", T1 + .004, T1 + .078) + "\n" + eventail("coup2", T2 + .002, T2 + .075))): s = s.replace("@%s@" % k, v)
    o = [s.rstrip(), "M.GESTES = {"]
    o += geste("sortie", "SORTIE (0,85 s, on frappe dès 0,16 s, au repos à 0,60 s) : la sortie 1 de la vidéo. Fermé, il monte à droite ; le manche libre part dehors,\npasse par le haut et claque (0,217) ; la lame sort par la gauche, CLAC (0,352) ; le poignet se couche.", "switchbackSortie", "sortieSwitchback", [(.217, 2), (.352, 5)])
    o += geste("inspection", "INSPECTION (3,90 s, la vraie durée) : l'inspection 1 de la vidéo. Le manche se décroche (0,10), passe par le haut, tout se referme derrière (0,305) ;\nça ressort à droite et s'ouvre en V contre la paume (0,60) ; la pose de profil (0,93 à 2,64) ; le manche repart par le haut (2,82), la lame tombe\navec lui (3,115), la main se retourne et tout se rouvre vers la gauche, CLAC (3,27) ; retour au repos.", "switchbackInspect", "inspectionSwitchback", [(.305, 3), (.60, 2), (3.115, 3), (3.272, 5)])
    o += geste("attenteA", "ATTENTE A (1,20 s) : le manche libre saute hors du poing, hésite en l'air, retombe, clac (0,62).", "switchbackAttenteA", "attenteSwitchbackA", [(.62, 2)])
    o += geste("attenteB", "ATTENTE B (1,40 s) : le manche passe par-dessus et se ferme sur la lame (0,42), les deux plongent, tout se rouvre, clac (0,86).", "switchbackAttenteB", "attenteSwitchbackB", [(.42, 2), (.86, 3)])
    o += coup("coup1", "COUP 1 de la vidéo : la main saute à droite, pointe en haut, et coupe en biais vers le bas à gauche ; la lame passe au réticule à 0,11 s, sort de l'écran,\nrevient par le bas.", "coupSwitchback1", [(.065, "switchbackSwish1")])
    o += coup("coup2", "COUP 2 de la vidéo, le revers : poing en bas à droite, pointe en bas ; la lame balaie vers la gauche, passe au réticule à 0,105 s, reste tendue à\ngauche, sort par le bas.", "coupSwitchback2", [(.06, "switchbackSwish2")])
    o += ["\t-- LA COUPE (0,30 s après le kill) : la coupe horizontale du Classic (trajet, main gauche, entrée par le bas), avec l'arc d'argent ; le son est celui du finisher.", "\tcoupeSwitchback = {", "\t\tpieces = {},", "\t},", "}", "", "return M", ""]
    s = "\n".join(o)
    if os.path.exists(SRC):
        ids = dict(re.findall(r'(\w+) = \{ id = "(rbxassetid://[1-9]\d*)"', open(SRC, encoding="utf-8").read())); s = re.sub(r'(\w+) = \{ id = "rbxassetid://0"', lambda m: '%s = { id = "%s"' % (m[1], ids.get(m[1], "rbxassetid://0")), s)
    open(os.path.join(ICI, "AnimsSwitchback.lua"), "w", encoding="utf-8", newline="\n").write(s); print("  AnimsSwitchback.lua : %d octets, %d lignes" % (len(s.encode()), s.count("\n")))
if __name__ == "__main__": ecrire()
