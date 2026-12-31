# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau automatique QUICKDRAW : LE COMPOSITEUR des gestes. Écrit AnimsQuickdraw.lua et contacts.json (ce dossier).
On change un geste dans choregraphie.py, on relance ce fichier, puis simuler.py pour regarder.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I gestes.py

Trois idées, dans tout le fichier (les deux premières viennent du papillon, blender/couteaux/monarch/gestes) :
  1. mvt() : une pièce lancée ACCÉLÈRE, vole, et TAPE sa butée à pleine vitesse. Jamais d'arrivée en douceur sur un choc.
  2. rebond() : puis elle rebondit à peine. La lame fait ses 1,30 stud en 0,030 s : deux images. On ne la voit pas glisser, on la voit dehors.
  3. choc() : la main ENCAISSE. Un ressort amorti, calculé en temps réel : la lame part, la main recule et le nez se lève, puis tout revient.
Angles : + = sens inverse des aiguilles d'une montre à l'écran (la pointe descend). La = Lame (0 sortie, 1,30 rentrée), Po = Poussoir
(0 en avant, 0,20 en arrière), R = Roulis (tour sur sa longueur), a = Paume (tour dans la main), Dos (vers l'oeil), Re = Recul (+ = en arrière).
"""
import json, math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
COURSE, COURSE_P = 1.30, 0.20

# ---------------------------------------------------------------------- les profils
def mvt(t0, v0, t1, v1, acc=0.35, fre=0.0):
    """de v0 à v1 : accélère sur la part acc du temps, vole, freine sur la part fre. acc = 0 : il est déjà lancé ; fre = 0 : choc"""
    T, D = t1 - t0, v1 - v0; v = D / (T * (1 - acc / 2 - fre / 2)); k = []
    if acc > 0: k.append((t0, v0, "lent"))
    if acc + fre < 0.999: k.append((t0 + acc * T, v0 + v * acc * T / 2, "lin"))
    if fre > 0: k.append((t1 - fre * T, v1 - v * fre * T / 2, "vif"))
    return k + [(t1, v1, "lin")]
def rebond(t, v, amp, duree, n=1, perte=0.3):
    """petits sauts après un choc : amp signé, vers l'intérieur de la course"""
    k = []
    for _ in range(n):
        k += [(t, v, "vif"), (t + duree / 2, v + amp, "lent")]; t += duree; amp *= perte; duree *= math.sqrt(perte)
    return k + [(t, v, "lin")]
def piste(*morceaux):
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
    """courbe lisse (Hermite) à travers { t, x, y, z, tangage, lacet, roulis } ; départ et arrivée à l'arrêt ; jamais de dépassement parasite"""
    if t <= cles[0][0]: return np.array(cles[0][1:], float)
    if t >= cles[-1][0]: return np.array(cles[-1][1:], float)
    i = max(j for j in range(len(cles) - 1) if cles[j][0] <= t); P = [np.array(c[1:], float) for c in cles]; T = [c[0] for c in cles]
    def pente(j):
        if j in (0, len(cles) - 1): return np.zeros_like(P[0])
        g, d = (P[j] - P[j-1]) / (T[j] - T[j-1]), (P[j+1] - P[j]) / (T[j+1] - T[j])
        m = (g * (T[j+1] - T[j]) + d * (T[j] - T[j-1])) / (T[j+1] - T[j-1])
        return np.where(g * d <= 0, 0, np.sign(m) * np.minimum(abs(m), 3 * np.minimum(abs(g), abs(d))))
    h = T[i+1] - T[i]; u = (t - T[i]) / h; m0, m1 = pente(i) * h, pente(i+1) * h
    return (2*u**3 - 3*u*u + 1) * P[i] + (u**3 - 2*u*u + u) * m0 + (-2*u**3 + 3*u*u) * P[i+1] + (u**3 - u*u) * m1

# ---------------------------------------------------------------------- LE MÉCANISME (t = l'instant où la lame TAPE)
SON_SORT, SON_RENTRE = 0.055, 0.060             # le son part avant le choc (audio/couteaux/quickdraw/SONS.md)
def lame_sort(t, de=COURSE):  return mvt(t - 0.030, de, t, 0, 0.30) + rebond(t, 0, 0.055, 0.036)
def lame_rentre(t):           return mvt(t - 0.030, 0, t, COURSE, 0.30) + rebond(t, COURSE, -0.050, 0.034)
def pouce_sort(t):            return mvt(t - 0.055, COURSE_P, t - 0.030, 0, 0.30) + rebond(t - 0.030, 0, 0.022, 0.030)
def pouce_rentre(t):          return mvt(t - 0.060, 0, t - 0.030, COURSE_P, 0.30) + rebond(t - 0.030, COURSE_P, -0.022, 0.030)

# la main encaisse : (x droite, y haut, z vers l'oeil, tangage, lacet, roulis) au plus fort. Roulis - = le nez se lève.
RECUL_SORT = np.array([0.105, 0.050, 0.030, 0.0, -0.03, -0.155])
RECUL_RENTRE = np.array([0.060, -0.020, 0.010, 0.0, 0.02, 0.050])
def choc(t, t0, f=7.0, z=0.30):
    """réponse d'un ressort amorti à un coup donné en t0, ramenée à 1 au plus fort (0,03 s plus tard environ)"""
    if t <= t0: return 0.0
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); u = t - t0; tp = math.atan2(wd, z * w) / wd
    return math.exp(-z * w * u) * math.sin(wd * u) / (math.exp(-z * w * tp) * math.sin(wd * tp))
def ressort(t0, amp, f=8.0, z=0.28, fin=None, seuil=0.02):
    """le même ressort en clés de pièce (pour les coups, où la main est celle du Classic) : zéros et sommets, dernière clé à 0"""
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); k = [(t0, 0.0, "vif")]; i = 0
    tp = math.atan2(wd, z * w) / wd
    while True:
        s, zero = t0 + tp + i * math.pi / wd, t0 + (i + 1) * math.pi / wd; v = amp * choc(s, t0, f, z)
        if abs(v) < seuil * abs(amp) or fin and zero > fin: break
        k += [(s, v, "lent"), (zero, 0.0, "vif")]; i += 1
    k[-1] = (*k[-1][:2], "lin")
    return k

class Geste:
    def __init__(self, duree, La=None, Po=None, R=None, a=None, Dos=None, Re=None, main=None, chocs=None, gauche=None, sons=None, contacts=None, note="", pas=1 / 60):
        z = [(0, 0)]; self.duree = duree; self.La, self.Po, self.R, self.a, self.Dos, self.Re = (piste(*(k or z)) for k in (La, Po, R, a, Dos, Re))
        self.main = main or [(0, 0, 0, 0, 0, 0, 0), (duree, 0, 0, 0, 0, 0, 0)]
        self.chocs, self.gauche, self.sons, self.contacts, self.note, self.pas = chocs or [], gauche, sons or [], contacts or [], note, pas
    def cuire(self):
        """la piste « droite » : le chemin de la main, plus les chocs qu'elle encaisse ; au pas de 1/60 s, dernière clé au repos"""
        k = int(round(self.duree / self.pas)); out = []
        for i in range(k + 1):
            t = i / k * self.duree; v = souple(self.main, t); fin = min(1.0, max(0.0, (self.duree - t) / 0.12)); fin = fin * fin * (3 - 2 * fin)
            for (t0, vec, force) in self.chocs: v = v + vec * force * choc(t, t0) * fin
            out.append((i / k, *v))
        return out

# ====================================================================== l'écriture du .lua
def nb(x, d=3):
    s = ("%.*f" % (d, x)).rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def cles_lua(k, duree, d=3):
    return "{ " + ", ".join("{ %s, %s%s }" % (nb(c[0] / duree, 4), nb(c[1], d), "" if c[2] == "lin" and i == len(k) - 1 else ', "%s"' % c[2]) for i, c in enumerate(k)) + " }"
NOMS = (("Dos", "Dos"), ("a", "Paume"), ("Re", "Recul"), ("R", "Roulis"), ("La", "Lame"), ("Po", "Poussoir"))
def pieces_lua(g, duree): return ["\t\t\t%s = %s," % (n, cles_lua(getattr(g, k), duree)) for k, n in NOMS if len(getattr(g, k)) > 1]
def sons_lua(g): return "\t\tsons = { " + ", ".join('{ %s, "%s", %s, %s }' % (nb(t), s, nb(v, 2), nb(h, 2)) for t, s, v, h in sorted(g.sons)) + " },"
def geste_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom, "\t\tduree = %s," % nb(g.duree)]
    if g.sons: o.append(sons_lua(g))
    o += ["\t\tpieces = {"] + pieces_lua(g, g.duree) + ["\t\t},", "\t\tdroite = {"]
    o += ["\t\t\t{ " + ", ".join(nb(v, 5 if i == 0 else 4) for i, v in enumerate(l)) + " }," for l in g.cuire()] + ["\t\t},"]
    if g.gauche:
        o += ["\t\tgauche = {"] + ["\t\t\t{ " + ", ".join('"%s"' % v if isinstance(v, str) else nb(v) for v in l) + " }," for l in g.gauche] + ["\t\t},"]
    return o + ["\t},"]
def coup_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom]
    if g.sons: o.append(sons_lua(g))
    return o + ["\t\tpieces = {"] + pieces_lua(g, 1.0) + ["\t\t},", "\t},"]

if __name__ == "__main__":
    import choregraphie; choregraphie.ecrire()
