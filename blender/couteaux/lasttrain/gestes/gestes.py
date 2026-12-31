"""
SIX SHOTS, LAST TRAIN (Bowie MYTHIC, id LastTrain) : LE COMPOSITEUR des gestes. Écrit AnimsLastTrain.lua et contacts.json (ce dossier).
On change un geste dans choregraphie.py, on relance, puis simuler.py pour regarder.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I gestes.py

Le poids, dans tout le fichier :
  1. mvt() : ce qui tombe ACCÉLÈRE tout du long et tape à pleine vitesse ; ce qu'on lève part lentement. rebond() : UN rebond, amorti.
  2. La main ENCAISSE : la masse du couteau (centre de masse à 0,95 stud de la prise, un tiers de la masse de la main et de l'avant-bras) pousse
     une main sur ressort. Rien n'est dessiné à la main dans ces secousses : elles viennent des accélérations du couteau.
Angles : + = sens inverse des aiguilles d'une montre à l'écran (+ : la pointe descend). P = Paume (le couteau pivote dans la main), T = Roulis (autour de la
lame ; + : le dos vient vers l'œil), R = les roues (+ : le train avance vers la pointe ; s'AJOUTE à l'angle de l'état vivant). Temps en secondes.
"""
import math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np

# ---------------------------------------------------------------------- les profils (repris du papillon)
def mvt(t0, v0, t1, v1, acc=0.35, fre=0.0):
    """de v0 à v1 : accélère sur la part acc du temps, vole, freine sur la part fre. fre = 0 : choc"""
    T, D = t1 - t0, v1 - v0; v = D / (T * (1 - acc / 2 - fre / 2)); k = []
    if acc > 0: k.append((t0, v0, "lent"))
    if acc + fre < 0.999: k.append((t0 + acc * T, v0 + v * acc * T / 2, "lin"))
    if fre > 0: k.append((t1 - fre * T, v1 - v * fre * T / 2, "vif"))
    return k + [(t1, v1, "lin")]
def rebond(t, v, amp, duree, repos=None):
    """UN rebond : il part du choc (t, v), remonte de amp, puis se pose à `repos` (v par défaut) sans retaper"""
    r = v if repos is None else repos
    return [(t, v, "vif"), (t + duree * .42, r + amp, "doux"), (t + duree, r, "lin")]
def piste(*morceaux):
    """met les morceaux bout à bout ; un point en double garde la courbe du morceau qui en part"""
    out = []
    for m in morceaux:
        for c in (m if isinstance(m, list) else [m]):
            c = tuple(c) if len(c) > 2 else (*c, "lin")
            if out and abs(out[-1][0] - c[0]) < 1e-6: out[-1] = c
            else: out.append(c)
    assert all(b[0] > a[0] for a, b in zip(out, out[1:])), out
    return out
def courbe(n, u): return {"lin": u, "vif": 1 - (1 - u) ** 2, "lent": u * u}.get(n, u * u * (3 - 2 * u))
def val(c, t):
    if not c: return 0.0
    if t <= c[0][0]: return c[0][1]
    for a, b in zip(c, c[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * courbe(a[2], (t - a[0]) / (b[0] - a[0]))
    return c[-1][1]
def souple(cles, t):
    """courbe lisse (Hermite, pentes en temps réel) à travers { t, x, y, z... } ; départ et arrivée à l'arrêt"""
    if t <= cles[0][0]: return np.array(cles[0][1:], float)
    if t >= cles[-1][0]: return np.array(cles[-1][1:], float)
    i = max(j for j in range(len(cles) - 1) if cles[j][0] <= t); P = [np.array(c[1:], float) for c in cles]; T = [c[0] for c in cles]
    def pente(j):
        if j in (0, len(cles) - 1): return np.zeros_like(P[0])
        g, d = (P[j] - P[j-1]) / (T[j] - T[j-1]), (P[j+1] - P[j]) / (T[j+1] - T[j])
        m = (g * (T[j+1] - T[j]) + d * (T[j] - T[j-1])) / (T[j+1] - T[j-1])
        return np.where(g * d <= 0, 0, np.sign(m) * np.minimum(abs(m), 3 * np.minimum(abs(g), abs(d))))   # (jamais de dépassement parasite)
    h = T[i+1] - T[i]; u = (t - T[i]) / h; m0, m1 = pente(i) * h, pente(i+1) * h
    return (2*u**3 - 3*u*u + 1) * P[i] + (u**3 - 2*u*u + u) * m0 + (-2*u**3 + 3*u*u) * P[i+1] + (u**3 - u*u) * m1

# ---------------------------------------------------------------------- la géométrie (repère caméra du jeu, voir simuler.py)
def geometrie():
    global S, X, Y, Z
    import simuler as S_; S = S_; R = S.ROT[:3, :3]; X, Y, Z = R[:, 0], R[:, 1], R[:, 2]     # normale du plat, bas de l'écran, vers le manche
def rot(axe, deg): return S.axe_angle(axe, math.radians(deg))[:3, :3]
MASSE, BRAS_LEVIER = 1 / 3, 0.95                                # masse du couteau / celle de la main ; prise -> centre de masse

class Geste:
    def __init__(self, duree, P=None, T=None, R=None, main=None, sons=None, contacts=None, vapeur=None, reaction=1.0, hz=4.0, amorti=0.45, calme=None, note="", fichier=None, flip=None, roule=None, pas=1 / 40, gauche=None):
        self.duree = duree; self.P, self.T, self.R = (piste(*k) if k else None for k in (P, T, R)); self.main = main or [(0,) + (0,) * 6, (duree,) + (0,) * 6]
        self.flip, self.roule = (piste(*k) if k else None for k in (flip, roule)); self.sons, self.contacts, self.vapeur = sons or [], contacts or [], vapeur or []
        self.reaction, self.hz, self.amorti, self.calme, self.note, self.fichier, self.pas, self.gauche = reaction, hz, amorti, calme or (duree - .15, duree), note, fichier, pas, gauche
    def cuire(self):
        """la piste « droite » : le chemin de la main, plus ce que le couteau lui fait subir"""
        h = 1 / 960; n = int(round(self.duree / h)); ts = np.arange(n + 1) * h
        M = np.array([souple(self.main, t) for t in ts]); axe = np.array([S.Angles(*m[3:])[:3, :3] @ rot(X, val(self.P, t)) @ -Z for m, t in zip(M, ts)]) * BRAS_LEVIER
        acc = np.gradient(np.gradient(M[:, :3] + axe, h, axis=0), h, axis=0); lisse = np.ones(9) / 9
        acc = np.stack([np.convolve(acc[:, k], lisse, "same") for k in range(3)], 1); F = -MASSE * acc; C = np.cross(axe, F)[:, 2]
        w, z = 2 * math.pi * self.hz, self.amorti; x = np.zeros(3); v = np.zeros(3); r = q = 0.0; X_, R_ = [], []
        for i in range(n + 1):
            fin = 1 - S.doux(S.borne((ts[i] - self.calme[0]) / (self.calme[1] - self.calme[0]), 0, 1)); X_.append(x * fin * self.reaction); R_.append(r * fin * self.reaction)
            v = v + (F[i] - w * w * x - 2 * z * w * v) * h; x = x + v * h
            q += (C[i] * .30 - w * w * r - 2 * z * w * q) * h; r += q * h
        X_, R_ = np.array(X_), np.array(R_); print("  %-20s la main encaisse : %.3f stud, %.1f degrés" % (self.note.strip().split(" ")[0][:20], np.linalg.norm(X_, axis=1).max(), math.degrees(abs(R_).max())))
        k = int(round(self.duree / self.pas)); out = []
        for i in range(k + 1): j = min(n, int(round(i / k * n))); out.append((i / k, *(M[j, :3] + X_[j]), M[j, 3], M[j, 4], M[j, 5] + R_[j]))
        return out

# ====================================================================== l'écriture du .lua
def nb(x, d=3):
    s = ("%.*f" % (d, x)).rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def cles_lua(k, duree):
    return "{ " + ", ".join("{ %s, %s%s }" % (nb(c[0] / duree, 4), nb(c[1], 2), "" if i == len(k) - 1 else ', "%s"' % c[2]) for i, c in enumerate(k)) + " }"
def pieces_lua(g, duree): return ["\t\t\t%s = %s," % (n, cles_lua(getattr(g, k), duree)) for k, n in (("P", "Paume"), ("T", "Roulis"), ("R", "RoueA")) if getattr(g, k)]
def commun_lua(g):
    o = []
    if g.sons: o.append("\t\tsons = { " + ", ".join("{ " + ", ".join('"%s"' % v if isinstance(v, str) else nb(v) for v in s) + " }" for s in g.sons) + " },")
    if g.vapeur: o.append("\t\tvapeur = { " + ", ".join("{ %s, %d }" % (nb(t), n) for t, n in g.vapeur) + " }, -- (secondes, taille)")
    return o
def geste_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom, "\t\tduree = %s," % nb(g.duree)] + commun_lua(g) + ["\t\tpieces = {"] + pieces_lua(g, g.duree) + ["\t\t},", "\t\tdroite = {"]
    o += ["\t\t\t{ " + ", ".join(nb(v, 4 if i == 0 else 3) for i, v in enumerate(l)) + " }," for l in g.cuire()] + ["\t\t},"]
    if g.gauche: o += ["\t\tgauche = {"] + ["\t\t\t{ " + ", ".join('"%s"' % v if isinstance(v, str) else nb(v) for v in l) + " }," for l in g.gauche] + ["\t\t},"]
    return o + ["\t},"]
def coup_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom] + commun_lua(g)
    for k in ("roule", "flip"):
        if getattr(g, k): o.append("\t\t%s = %s," % (k, cles_lua(getattr(g, k), 1.0)))
    return o + ["\t\tpieces = {"] + pieces_lua(g, 1.0) + ["\t\t},", "\t},"]

if __name__ == "__main__":
    import gestes, choregraphie                                 # (le module importé, pas __main__ : une seule géométrie pour tous)
    gestes.geometrie(); choregraphie.ecrire(gestes)
