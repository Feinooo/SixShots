"""
SIX SHOTS, couteau papillon (Monarch, affiché « WINGBEAT ») : LE COMPOSITEUR des gestes.
Écrit AnimsMonarch.lua et contacts.json (ce dossier). On change un geste ICI, on relance, puis simuler.py pour regarder.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I gestes.py

Trois idées, dans tout le fichier :
  1. mvt() : une pièce lancée ACCÉLÈRE, vole, et TAPE sa butée à pleine vitesse (jamais d'arrivée en douceur sur un choc) ;
     rebond() : puis elle rebondit un peu, comme une balle. C'est ce qui fait le poids.
  2. La main tient le bout de l'aile A. On écrit le chemin du TALON (les deux pivots) à l'écran et l'angle du manche ; la place de
     la main s'en déduit. Le couteau reste donc où on le veut, et c'est la main qui tourne autour.
  3. La main ENCAISSE : la force des pièces qui bougent (masse x accélération, chocs compris) pousse une main sur ressort.
Angles : + = sens inverse des aiguilles d'une montre à l'écran. L = Lame, B = MancheB (0 ouvert, 180 fermé), a = Paume, R = Roulis.
Le papillon droit : lame à la verticale, L = 78 - a ; aile B levée de e degrés au-dessus de l'horizontale : B = 90 - e (aile A : 12 + a).
"""
import json, math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np

# ---------------------------------------------------------------------- les profils
def mvt(t0, v0, t1, v1, acc=0.35, fre=0.0):
    """de v0 à v1 : accélère sur la part acc du temps, vole, freine sur la part fre. acc = 0 : il est déjà lancé ; fre = 0 : choc"""
    T, D = t1 - t0, v1 - v0; v = D / (T * (1 - acc / 2 - fre / 2)); k = []
    if acc > 0: k.append((t0, v0, "lent"))
    if acc + fre < 0.999: k.append((t0 + acc * T, v0 + v * acc * T / 2, "lin"))
    if fre > 0: k.append((t1 - fre * T, v1 - v * fre * T / 2, "vif"))
    return k + [(t1, v1, "lin")]
def rebond(t, v, amp, duree, n=1, perte=0.3):
    """petits sauts après un choc : amp = degrés, signé (vers l'intérieur de la course)"""
    k = []
    for _ in range(n):
        k += [(t, v, "vif"), (t + duree / 2, v + amp, "lent")]; t += duree; amp *= perte; duree *= math.sqrt(perte)
    return k + [(t, v, "lin")]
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
ROT = None
def geometrie():
    global S, ROT, MAIN, X, Y, Z
    import importlib.util as iu
    sp = iu.spec_from_file_location("simuler", os.path.join(ICI, "simuler.py")); S = iu.module_from_spec(sp); sys.modules["simuler"] = S; sp.loader.exec_module(S)
    ROT = S.ROT[:3, :3]; X, Y, Z = ROT[:, 0], ROT[:, 1], ROT[:, 2]     # normale du plat, « dos » (bas de l'écran), vers le manche
def rot(axe, deg): return S.axe_angle(axe, math.radians(deg))[:3, :3]
TALON = 0.98
MASSES = {"L": (0.9, 0.62), "B": (1.0, 0.72)}                          # (masse, distance pivot -> centre de masse)

class Geste:
    def __init__(self, duree, L=None, B=None, a=None, R=None, Av=None, Dos=None, talon=None, main=None, gauche=None, sons=None, contacts=None, reaction=1.0, note="", pas=1 / 40, comp=None, flip=None, fichier=None, leve=None, penche=None):
        z = [(0, 0)]; self.flip, self.fichier = piste(*flip) if flip else None, fichier
        self.duree = duree; self.L, self.B, self.a, self.R, self.Av, self.Dos = (piste(*(k or z)) for k in (L, B, a, R, Av, Dos))
        self.talon = talon or [(0, 0, 0, 0), (duree, 0, 0, 0)]; self.main = main or [(0, 0, 0, 0), (duree, 0, 0, 0)]
        self.comp = comp or [(0, 1), (duree, 1)]                       # 1 : `talon` est le chemin du talon, la main suit ; 0 : `talon` est le chemin de la main, le couteau suit
        # leve : la main monte (x droite, y haut, z vers l'œil, en studs) pour garder tout le couteau entre le réticule et la barre XP ;
        # penche : le poignet se casse vers l'avant (radians), les ailes se présentent de face et ce qui pend descend moins bas
        self.leve, self.penche = leve or [(0, 0, 0, 0), (duree, 0, 0, 0)], penche or [(0, 0), (duree, 0)]
        self.gauche, self.sons, self.contacts, self.reaction, self.note, self.pas = gauche, sons or [], contacts or [], reaction, note, pas
    def poignet(self, t): return souple(self.main, t) + np.array([souple(self.penche, t)[0], 0, 0])
    def squelette(self, t):
        """talon, centres de masse de la lame et de l'aile B, par rapport à la main (repère caméra, sans la réaction)"""
        a, L, B, R = (val(k, t) for k in (self.a, self.L, self.B, self.R)); Pa = rot(X, a); axe = Pa @ Z; Ro = rot(axe, R)
        pivots = X * val(self.Dos, t) + Pa @ (-Z * (TALON + val(self.Av, t)))
        lame = Ro @ rot(Pa @ X, L) @ Pa @ (-Z); aile = Ro @ rot(Pa @ X, L + B) @ Pa @ Z
        return pivots, pivots + lame * MASSES["L"][1], pivots + aile * MASSES["B"][1]
    def cuire(self):
        """la piste « droite » : place de la main pour que le talon suive son chemin, plus la réaction aux forces"""
        h = 1 / 960; n = int(round(self.duree / h)); ts = np.arange(n + 1) * h
        sq = [self.squelette(t) for t in ts]; repos = -Z * TALON
        base = np.array([souple(self.talon, t) + souple(self.leve, t) + (repos - S.Angles(*self.poignet(t))[:3, :3] @ s[0]) * souple(self.comp, t)[0] for t, s in zip(ts, sq)])
        wl, wb = np.array([b + s[1] for b, s in zip(base, sq)]), np.array([b + s[2] for b, s in zip(base, sq)])
        acc = lambda p: np.gradient(np.gradient(p, h, axis=0), h, axis=0)
        F = -(MASSES["L"][0] * acc(wl) + MASSES["B"][0] * acc(wb))     # ce que les pièces font subir à la main
        bras = np.array([(s[1] * .9 + s[2]) / 1.9 for s in sq]); C = np.cross(bras, F)[:, 2]
        M, w, z = 14.0, 2 * math.pi * 5.0, 0.40; x = np.zeros(3); v = np.zeros(3); r = q = 0.0; I = 20.0; wr = 2 * math.pi * 6.0; X_, R_ = [], []
        for i in range(n + 1):
            fin = 1 - S.doux(S.borne((ts[i] - self.duree + 0.12) / 0.12, 0, 1))
            X_.append(x * fin * self.reaction); R_.append(r * fin * self.reaction)
            v += (F[i] / M - w * w * x - 2 * z * w * v) * h; x = x + v * h
            q += (C[i] / I - wr * wr * r - 2 * z * wr * q) * h; r += q * h
        self.pos, self.rz = base + np.array(X_), np.array(R_); self.ts = ts
        print('  %-22s réaction de la main : %.3f stud, %.1f degrés' % (self.note.strip().split('\n')[0][:22], np.linalg.norm(X_, axis=1).max(), math.degrees(abs(self.rz).max())))
        k = int(round(self.duree / self.pas)); out = []
        for i in range(k + 1):
            j = min(n, int(round(i / k * n))); m = self.poignet(ts[j]); out.append((i / k, *self.pos[j], m[0], m[1], m[2] + self.rz[j]))
        return out

# ====================================================================== l'écriture du .lua
def nb(x, d=3):
    s = ("%.*f" % (d, x)).rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def cles_lua(k, duree, d=1):
    return "{ " + ", ".join("{ %s, %s%s }" % (nb(c[0] / duree, 4), nb(c[1], 2), "" if c[2] == "lin" and i == len(k) - 1 else ', "%s"' % c[2]) for i, c in enumerate(k)) + " }"
NOMS = (("a", "Paume"), ("Dos", "Dos"), ("Av", "Avance"), ("R", "Roulis"), ("L", "Lame"), ("B", "MancheB"))
def pieces_lua(g, duree):
    return ["\t\t\t%s = %s," % (n, cles_lua(getattr(g, k), duree)) for k, n in NOMS if len(getattr(g, k)) > 1]
def geste_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom, "\t\tduree = %s," % nb(g.duree)]
    if g.sons: o.append("\t\tsons = { " + ", ".join('{ %s, "%s" }' % (nb(t), s) for t, s in g.sons) + " },")
    o += ["\t\tpieces = {"] + pieces_lua(g, g.duree) + ["\t\t},", "\t\tdroite = {"]
    o += ["\t\t\t{ " + ", ".join(nb(v, 4 if i == 0 else 3) for i, v in enumerate(l)) + " }," for l in g.cuire()] + ["\t\t},"]
    if g.gauche:
        o += ["\t\tgauche = {"] + ["\t\t\t{ " + ", ".join('"%s"' % v if isinstance(v, str) else nb(v) for v in l) + " }," for l in g.gauche] + ["\t\t},"]
    return o + ["\t},"]
def coup_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom]
    if g.sons: o.append("\t\tsons = { " + ", ".join('{ %s, "%s", 1, 1 }' % (nb(t), s) for t, s in g.sons) + " },")
    if g.flip: o.append("\t\tflip = %s," % cles_lua(g.flip, 1.0))
    return o + ["\t\tpieces = {"] + pieces_lua(g, 1.0) + ["\t\t},", "\t},"]

if __name__ == "__main__":
    import gestes, choregraphie                                 # (le module importé, pas __main__ : une seule géométrie pour tous)
    gestes.geometrie(); choregraphie.ecrire(gestes)
