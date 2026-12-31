"""
SIX SHOTS, karambit (BigCatch, affiché « BIG CATCH ») : simulateur des gestes. Repris de celui du papillon (../../monarch/gestes/simuler.py).
Rejoue EXACTEMENT les formules du jeu (ArenaJeu.client.lua : boucle de rendu, cadreBras, inspecter, couteau ; Couteaux.lua :
valeur, cadres, offsets, figureCoup) avec les nombres lus dans les fichiers du jeu et dans AnimsBigCatch.lua (ce dossier).
Rien n'est recopié à la main : si ArenaJeu ou le module change, on relance et c'est à jour.

Lancer (Blender en arrière-plan) :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P simuler.py -- planches [noms de scènes]
                                 -> planches/<scène>.png (une vignette toutes les 1/60 s)
  ... -- video [noms de scènes]  -> planches/<scène>.mp4 (vitesse réelle, puis au quart)
  ... -- controle                -> controle.txt (sans Blender : python.exe -I simuler.py -- controle)
Options : modele=contours|fbx (par défaut : le vrai modèle s'il existe), sortie=<dossier>, pas=<images sautées>, de=, a= (secondes), haut=, col=,
lignes=, fov=, ecran=20/9, hud=pc|tel|non (barre XP du bas de l'écran), classic=1 (coups : le Classic), fondu=double : avec le second fondu d'ArenaJeu à la relance d'une inspection

SCÈNES : voir la table en bas. Une scène = une suite d'événements { instant, action } comme les ferait le joueur.
Repère : celui de la caméra du jeu AVANT ECHELLE_VUE (X droite, Y haut, -Z devant). L'échelle 0,25 réduit ET rapproche :
l'image est la même (vérifié dans controle : les deux projections sont comparées).
"""
import json, math, os, re, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, "..", "..", "..", ".."))
ARENA = os.path.join(RACINE, "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
MODULE = os.path.join(ICI, "AnimsBigCatch.lua")
FBX = os.path.join(ICI, "..", "Knife_BigCatch.fbx")
FICHE = os.path.join(ICI, "..", "fiche.json")

# ====================================================================== 1. LIRE LE LUA
JETON = re.compile(r"""\s+|--\[\[.*?\]\]|--[^\n]*|(?P<num>\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)|(?P<nom>[A-Za-z_]\w*)|(?P<ch>"[^"]*"|'[^']*')|(?P<op>\.\.|[-+*/%^=(){}\[\],;.<>~#:])""", re.S)
def jetons(s, i=0):
    out = []
    while i < len(s):
        m = JETON.match(s, i)
        if not m: raise SyntaxError("Lua illisible : " + s[i:i + 40])
        if m.lastgroup: out.append((m.lastgroup, m.group(m.lastgroup), m.start()))
        i = m.end()
    return out
class Lecteur:
    """expressions constantes de Luau : tables, nombres, chaînes, math.*, Vector3.*, fonctions sautées"""
    def __init__(self, s, i=0): self.s, self.i = s, i
    def suivant(self, avance=False):
        while True:
            m = JETON.match(self.s, self.i) if self.i < len(self.s) else None
            if not m: return (None, None)
            if m.lastgroup:
                if avance: self.i = m.end()
                return (m.lastgroup, m.group(m.lastgroup))
            self.i = m.end()
    def prend(self, op=None):
        t = self.suivant(True)
        if op and t[1] != op: raise SyntaxError("attendu %s, lu %s vers %s" % (op, t, self.s[self.i - 60:self.i + 20]))
        return t
    def expr(self):
        v = self.terme()
        while self.suivant()[1] in ("+", "-"):
            o = self.prend()[1]; w = self.terme(); v = v + w if o == "+" else v - w
        return v
    def terme(self):
        v = self.facteur()
        while self.suivant()[1] in ("*", "/"):
            o = self.prend()[1]; w = self.facteur(); v = v * w if o == "*" else v / w
        return v
    def facteur(self):
        g, t = self.suivant()
        if t == "-": self.prend(); return -self.facteur()
        if g == "num": self.prend(); return float(t)
        if g == "ch": self.prend(); return t[1:-1]
        if t == "(": self.prend(); v = self.expr(); self.prend(")"); return v
        if t == "{": return self.table()
        if g == "nom":
            self.prend()
            if t in ("true", "false", "nil"): return {"true": True, "false": False, "nil": None}[t]
            if t == "function":
                n = 1
                while n:
                    m = self.prend()[1]
                    if m in ("function", "if", "do"): n += 1        # (for / while : leur « do » compte)
                    elif m == "end": n -= 1
                return ("fonction",)
            nom = t
            while self.suivant()[1] == ".": self.prend(); nom += "." + self.prend()[1]
            args = None
            if self.suivant()[1] == "(":
                self.prend(); args = []
                while self.suivant()[1] != ")":
                    args.append(self.expr())
                    if self.suivant()[1] == ",": self.prend()
                self.prend(")")
            return self.valeur(nom, args)
        raise SyntaxError("expression inconnue %s vers %s" % (t, self.s[self.i:self.i + 60]))
    def valeur(self, nom, args):
        fixes = {"math.pi": math.pi, "Vector3.xAxis": np.array([1.0, 0, 0]), "Vector3.yAxis": np.array([0, 1.0, 0]), "Vector3.zAxis": np.array([0, 0, 1.0])}
        if args is None: return fixes.get(nom, ("nom", nom))
        if nom == "Vector3.new": return np.array(args, float)
        if nom == "math.rad": return math.radians(args[0])
        return ("appel", nom, args)
    def table(self):
        self.prend("{"); liste, d = [], {}
        while self.suivant()[1] != "}":
            g, t = self.suivant(); cle, i0 = None, self.i
            if t == "[":
                self.prend(); cle = self.expr(); self.prend("]"); self.prend("=")
            elif g == "nom":
                self.prend()
                if self.suivant()[1] == "=": self.prend(); cle = t
                else: self.i = i0
            v = self.expr()
            if cle is None: liste.append(v)
            else: d[cle] = v
            if self.suivant()[1] in (",", ";"): self.prend()
        self.prend("}")
        return d if d and not liste else liste if not d else {**d, **{i + 1: v for i, v in enumerate(liste)}}
def affecte(texte, nom):
    m = re.search(r"(?m)^[ \t]*(?:local[ \t]+)?" + re.escape(nom) + r"[ \t]*=[ \t]*", texte)
    if not m: raise KeyError(nom)
    return Lecteur(texte, m.end()).expr()

T = open(ARENA, encoding="utf-8").read()

# ====================================================================== 2. LES OUTILS DU JEU (mêmes formules)
def unit(v): return v / np.linalg.norm(v)
def tr(x, y=None, z=None):
    M = np.eye(4); M[:3, 3] = x if y is None else (x, y, z); return M
def axe_angle(axe, a):
    x, y, z = unit(np.asarray(axe, float)); c, s = math.cos(a), math.sin(a); C = 1 - c
    M = np.eye(4)
    M[:3, :3] = [[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]]
    return M
def Angles(rx, ry, rz):                                         # CFrame.Angles = Rx * Ry * Rz
    return axe_angle((1, 0, 0), rx) @ axe_angle((0, 1, 0), ry) @ axe_angle((0, 0, 1), rz)
def quat_mat(q, p=(0, 0, 0)):
    x, y, z, w = np.array(q, float) / np.linalg.norm(q)
    M = np.eye(4)
    M[:3, :3] = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
    M[:3, 3] = p
    return M
def rot_vers(M):                                                # (axe, angle) d'une rotation
    R = M[:3, :3]; a = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))
    if a < 1e-6: return np.array([1.0, 0, 0]), 0.0
    if math.pi - a < 1e-4:
        w, V = np.linalg.eigh((R + R.T) / 2); return V[:, 2], a
    return unit(np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])), a
def lerp(A, B, u):                                              # CFrame:Lerp
    if u <= 0: return A.copy()
    if u >= 1: return B.copy()
    D = np.eye(4); D[:3, :3] = A[:3, :3].T @ B[:3, :3]
    ax, a = rot_vers(D)
    M = A.copy(); M[:3, :3] = A[:3, :3] @ axe_angle(ax, a * u)[:3, :3]
    M[:3, 3] = A[:3, 3] + (B[:3, 3] - A[:3, 3]) * u
    return M
def lookAt(p, cible, haut=(0, 1, 0)):
    z = -unit(np.asarray(cible, float) - p); x = np.cross(haut, z)
    x = unit(x) if np.linalg.norm(x) > 1e-6 else np.array([1.0, 0, 0])
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p
    return M
inv = np.linalg.inv
RIEN = np.eye(4)
borne = lambda x, a, b: max(a, min(b, x))
doux = lambda x: x * x * (3 - 2 * x)
seg = lambda p, a, b: borne((p - a) / (b - a), 0, 1)
COURBES = {"vif": lambda u: 1 - (1 - u) * (1 - u), "lent": lambda u: u * u, "tenu": doux}
def poseCles(cles, p):                                          # ArenaJeu : Catmull-Rom entre les poses
    p = borne(p, 0, 1); n = len(cles); i = 0
    while i < n - 2 and p > cles[i + 1][0]: i += 1
    a, b = cles[i], cles[i + 1]; av, ap = cles[max(0, i - 1)], cles[min(n - 1, i + 2)]
    u = borne((p - a[0]) / max(1e-4, b[0] - a[0]), 0, 1)
    if len(a) > 7: u = COURBES[a[7]](u)
    v = [0.5 * (2*a[k] + (-av[k] + b[k])*u + (2*av[k] - 5*a[k] + 4*b[k] - ap[k])*u*u + (-av[k] + 3*a[k] - 3*b[k] + ap[k])*u*u*u) for k in range(1, 7)]
    return tr(v[:3]) @ Angles(*v[3:])
def valeurCles(cles, p):                                        # ArenaJeu : une valeur, toujours adoucie
    if p <= cles[0][0]: return cles[0][1]
    for a, b in zip(cles, cles[1:]):
        if p <= b[0]: return a[1] + (b[1] - a[1]) * doux((p - a[0]) / max(1e-4, b[0] - a[0]))
    return cles[-1][1]
def courbe(nom, u): return {"lin": u, "vif": 1 - (1 - u) * (1 - u), "lent": u * u}.get(nom, doux(u))
def valeur(cles, p):                                            # Couteaux.valeur
    if p <= cles[0][0]: return cles[0][1]
    for a, b in zip(cles, cles[1:]):
        if p <= b[0]: return a[1] + (b[1] - a[1]) * courbe(a[2] if len(a) > 2 else None, (p - a[0]) / max(1e-4, b[0] - a[0]))
    return cles[-1][1]
def lirePiste(P, tau):
    if tau <= P[0][0]: return P[0][1]
    if tau >= P[-1][0]: return P[-1][1]
    i = 0
    while P[i + 1][0] < tau: i += 1
    return lerp(P[i][1], P[i + 1][1], (tau - P[i][0]) / (P[i + 1][0] - P[i][0]))

# ---------------------------------------------------------------------- constantes lues dans ArenaJeu
N = r"([-\d.]+)"; V3 = r"\(\s*" + N + r",\s*" + N + r",\s*" + N + r"\s*\)"
def lire(motif): return np.array([float(x) for x in re.search(motif, T).groups()])
MAIN = tr(lire(r"local COUTEAU_MAIN = CFrame\.new" + V3))
DIR = lire(r"local COUTEAU_DIR = Vector3\.new" + V3)
AXE = unit(DIR)
MAIN_GAUCHE = tr(lire(r"local MAIN_GAUCHE = CFrame\.new" + V3))
EPAULE = lire(r"local EPAULE_COUP = Vector3\.new" + V3)
ANGLE_MIN = lire(r"local ANGLE_MIN_BRAS_COUP = " + N)[0]
_r = lire(r"local COUTEAU_ROT = CFrame\.fromMatrix\(Vector3\.zero,\s*Vector3\.new" + V3 + r",\s*Vector3\.new" + V3)
ROT = np.eye(4); ROT[:3, 0], ROT[:3, 1], ROT[:3, 2] = _r[:3], _r[3:], -AXE
_b = lire(r"brasAccroche\(COUTEAU_MAIN,\s*COUTEAU_MAIN\.Position \+ Vector3\.new" + V3 + r",\s*Vector3\.new" + V3 + r", \"Bras\", true, \{ L = " + N + r", longueurTest = " + N)
_g = lire(r"brasAccroche\(MAIN_GAUCHE,\s*MAIN_GAUCHE\.Position,\s*Vector3\.new" + V3 + r", \"BrasFixe\", true, \{ roulis = " + N)
def accroche(ref, grip, vers, L, longueur, roulis=0.0):
    e = unit(vers)
    return dict(grip=(inv(ref) @ np.append(grip, 1))[:3], coude=grip + e * 3.5, vers=e * 3.5, ref=ref[:3, :3], L=L, longueur=longueur, roulis=roulis)
def bras_neufs():
    return (accroche(MAIN, MAIN[:3, 3] + _b[:3], _b[3:6], _b[6], _b[7]), accroche(MAIN_GAUCHE, MAIN_GAUCHE[:3, 3], _g[:3], 4.8, 4.8, _g[3]))
def cadreBras(F, b, tan_v, aspect, t, pCoup=0.0, pRigide=0.0, stable=0.0):
    main = (F @ np.append(b["grip"], 1))[:3]; coude = b["coude"]
    if pCoup > 0:
        d = unit(EPAULE - main)
        if main[2] < -0.2:
            def angle(v):
                c = main + v * 0.05
                return math.degrees(math.atan2(-(c[1] / -c[2] - main[1] / -main[2]), c[0] / -c[2] - main[0] / -main[2]))
            if angle(d) < ANGLE_MIN:
                bas = unit(np.array([0.25, -1, 0.35])); lo, hi = 0.0, 1.0
                for _ in range(14):
                    m = (lo + hi) / 2
                    if angle(unit(d + (bas - d) * m)) < ANGLE_MIN: lo = m
                    else: hi = m
                d = unit(d + (bas - d) * hi)
        coude = coude + (main + d * 3.5 - coude) * pCoup
    if pRigide > 0:
        v = F[:3, :3] @ b["ref"].T @ b["vers"]; n = np.linalg.norm(v)
        v = unit(np.array([max(v[0], 1.2 * n), min(v[1], -0.3 * n), v[2]])) * n
        L, th = b["longueur"], tan_v * aspect
        def dedans(d):
            q = main + d * L
            return q[2] < -0.05 and abs(q[0]) < -q[2] * th * 1.05 and abs(q[1]) < -q[2] * tan_v * 1.05
        u = unit(v)
        if dedans(u):
            s = unit(np.array([0.6, -0.7, 0.4])); lo, hi = 0.0, 1.0
            for _ in range(16):
                m = (lo + hi) / 2
                if dedans(unit(u + (s - u) * m)): lo = m
                else: hi = m
            u = unit(u + (s - u) * hi)
        v = u * n
        if b.get("lisse") is not None and t - b["tL"] < 0.2: v = b["lisse"] + (v - b["lisse"]) * (1 - math.exp(-(t - b["tL"]) * 20))
        b["lisse"], b["tL"] = v, t
        coude = coude + (main + v - coude) * pRigide
    d = coude - main
    if np.linalg.norm(d) < 0.3: d = b["vers"]
    d = unit(d); haut = F[:3, :3] @ b["ref"].T @ np.array([0, 1.0, 0])
    if stable > 0:
        d0 = unit(b["vers"]); ax = np.cross(d0, d); s = np.linalg.norm(ax); hs = np.array([0, 1.0, 0])
        if s > 1e-4: hs = axe_angle(ax / s, math.atan2(s, d0 @ d))[:3, :3] @ hs
        haut = haut + (hs - haut) * stable; haut = unit(haut) if np.linalg.norm(haut) > 1e-3 else hs
    if abs(d @ haut) > 0.95: haut = np.array([0, 1.0, 0])
    return lookAt(main, main - d, haut) @ Angles(0, 0, b["roulis"])  # (le roulis du bras gauche est dans piece.loc)

# ---------------------------------------------------------------------- pistes et gestes du Classic
def piste(nom):
    bloc = re.search(r"local " + nom + r" = construirePiste\(\{(.*?)\n\}\)", T, re.S).group(1)
    return [(l[0], quat_mat(l[4:8], l[1:4])) for l in ([float(x) for x in re.findall(r"-?[\d.]+", s)] for s in bloc.strip().splitlines())]
def coupe_finisher():
    bloc = T[T.index("coupFinisher = (function()"):]; bloc = bloc[:bloc.index("end)(),")]
    C = affecte(bloc, "CLES"); E0 = unit(np.array([0.144, -0.8163, 0.5594]))
    base = np.eye(4); base[:3, 0], base[:3, 1], base[:3, 2] = AXE, E0, np.cross(AXE, E0); vers = inv(base)
    P = []; n = len(C)
    for i in range(97):
        tau = i / 120; j = 0
        while j < n - 2 and tau > C[j + 1][0]: j += 1
        a, b, av, ap = C[j], C[j + 1], C[max(0, j - 1)], C[min(n - 1, j + 2)]
        u = borne((tau - a[0]) / (b[0] - a[0]), 0, 1)
        v = [0.5 * (2*a[k] + (-av[k] + b[k])*u + (2*av[k] - 5*a[k] + 4*b[k] - ap[k])*u*u + (-av[k] + 3*a[k] - 3*b[k] + ap[k])*u*u*u) for k in range(1, 7)]
        an = math.radians(v[3]); d = unit(np.array([-math.cos(an), v[4], math.sin(an)]))
        e = np.array([-d[2], -0.15, d[0]]); e = unit(e - d * (e @ d))
        A = np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2] = d, e, np.cross(d, e)
        P.append((tau, tr(v[:3]) @ lerp(A @ vers, RIEN, borne(v[5], 0, 1))))
    return dict(duree=0.80, piste=P, fondu=0.09, brasFin=[0.56, 0.76], entreeBas=dict(seuilX=1.0, y=-4.2, t1=0.045, t2=0.075, fin=0.14), brasStable=True)
CLASSIC = {n: affecte(T[T.index("local GESTES = {"):], n) for n in ("sortieCouteau", "inspectionCouteau", "attenteCouteauRoule")}
COUPS_CLASSIC = [dict(duree=0.78, piste=piste("PISTE_COUP_1"), pisteG=piste("PISTE_GAUCHE_COUP_1")),
                 dict(duree=0.78, piste=piste("PISTE_COUP_2"), pisteG=piste("PISTE_GAUCHE_COUP_2"), fondu=0.05), coupe_finisher()]

class Module:
    """AnimsBigCatch.lua, passé par la même préparation que Couteaux.preparer"""
    def __init__(self, chemin=MODULE):
        s = open(chemin, encoding="utf-8").read()
        for n in ("SORTIE", "INSPECTIONS", "ATTENTES", "COUPS", "SWISH", "SONS", "ARTICULATIONS", "GESTES"): setattr(self, n, affecte(s, "M." + n))
        if "function M.offsets" in s: self.PETIT = affecte(s, "PETIT")
        G = self.GESTES
        def regler(noms, eq, **p):
            for n in noms:
                for k in ("camera", "lacher", "attrape", "cale"): G[n].pop(k, None)
                G[n].update(bloque=0, equivalent=eq, nom=n); G[n].update(p)
        c = CLASSIC["sortieCouteau"]
        regler([self.SORTIE], "sortieCouteau", bloque=c["bloque"], inspectApres=c["inspectApres"], coupable=True, sortie=True)
        regler(self.INSPECTIONS, "inspectionCouteau", coupable=True)
        regler(self.ATTENTES, "attenteCouteauRoule", annulable=True)
        for n, cl in zip(self.COUPS, COUPS_CLASSIC):
            for k, v in cl.items(): G[n].setdefault(k, v)
            G[n]["duree"] = cl["duree"]

# ====================================================================== 3. LA VUE, image par image
class Vue:
    """mod = None : le Classic. attributs = {"AxeLame": Vector3...} (repère de l'outil : -Z la pointe)"""
    def __init__(self, mod, attributs, fov=80.0, aspect=16 / 9, fondu_double=False):
        self.mod, self.att, self.tan, self.aspect = mod, attributs, math.tan(math.radians(fov / 2)), aspect
        self.g = self.fondu = None; self.pose = None; self.coup = None; self.numCoup = 0; self.dernier = -9
        self.depart = self.actuel = None; self.stable = False; self.fig = None; self.info = dict(val={}, lu=False, src=None, fondu=None, dep={})
        self.brasD, self.brasG = bras_neufs(); self.tour = 0; self.fondu_double = fondu_double; self.sons = []
    # --- les actions du joueur
    def geste(self, nom, t):
        d = self.mod.GESTES[nom] if self.mod else CLASSIC[nom]
        self.g = dict(nom=nom, d=d, debut=t, annule=None, faits=set(), apres=None, id=object())
    def bloque(self, t): return self.g is not None and t < self.g["debut"] + self.g["d"].get("bloque", 0)
    def inspection(self):
        if not self.mod: return "inspectionCouteau"
        self.tour = self.tour % len(self.mod.INSPECTIONS) + 1; return self.mod.INSPECTIONS[self.tour - 1]
    def inspecter(self, t):
        if self.g and self.g["d"].get("sortie") and t < self.g["debut"] + self.g["d"]["inspectApres"]:
            self.g["apres"] = self.g["debut"] + self.g["d"]["inspectApres"]; return
        if self.bloque(t): return
        self.fondu = None
        if self.g and self.pose: self.fondu = dict(self.pose, debut=t)
        self.geste(self.inspection(), t)
    def frapper(self, t, num=None):
        if self.bloque(t) or t - self.dernier < 0.479: return False
        if self.g and (self.g["d"].get("annulable") or self.g["d"].get("coupable")): self.g["annule"] = self.g["annule"] or t
        if t - self.dernier > 1.2: self.numCoup = 0
        self.dernier = t; self.lancer_coup(t, num or self.numCoup % 2 + 1); return True
    def coupe(self, t):
        if self.g and (self.g["d"].get("annulable") or self.g["d"].get("coupable")): self.g["annule"] = self.g["annule"] or t
        self.lancer_coup(t, 3)
    def lancer_coup(self, t, num):
        self.depart = self.actuel if self.coup else None
        self.stable = ((self.depart or {}).get("stable") or 0) > 0
        self.numCoup = num; self.coup = dict(debut=t, id=object(), faits=set())
    def defCoup(self): return self.mod.GESTES[self.mod.COUPS[self.numCoup - 1]] if self.mod else COUPS_CLASSIC[self.numCoup - 1]
    # --- une image
    def image(self, t):
        pD, pG_, tourArme, flip = RIEN, RIEN, None, None
        g = self.g; pG = None
        if g and g["apres"] and t >= g["apres"]:
            g["apres"] = None; self.geste(self.inspection(), t); g = self.g
        if g:
            d = g["d"]; pG = (t - g["debut"]) / d["duree"]; poids = 1.0
            if g["annule"] is not None: poids = 1 - borne((t - g["annule"]) / 0.15, 0, 1)
            if pG >= 1 or poids <= 0: self.g = g = None
            else:
                pG = max(pG, 0)
                if d.get("droite"): pD = lerp(RIEN, poseCles(d["droite"], pG), poids)
                if d.get("rotLame"): pD = pD @ axe_angle(AXE, valeurCles(d["rotLame"], pG) * poids)
                if d.get("tremble"):
                    f = math.sin(borne(pG, 0, 1) * math.pi) * poids
                    pD = pD @ Angles(math.sin(t * 7.3) * 0.012 * f, math.sin(t * 5.1) * 0.014 * f, math.sin(t * 6.2) * 0.01 * f)
                if d.get("gauche"): pG_ = lerp(RIEN, poseCles(d["gauche"], pG), poids)
                for r in d.get("roules") or ([d["roule"]] if isinstance(d.get("roule"), dict) else []):
                    if r["debut"] < pG < r["fin"]: tourArme = axe_angle(AXE, 2 * math.pi * r["tours"] * doux((pG - r["debut"]) / (r["fin"] - r["debut"])) * poids)
                if d.get("flip"): flip = valeurCles(d["flip"], pG) * poids
        pb = 0.0
        if g and g["d"].get("brasSuit"):
            bf = g["d"].get("brasFin")
            pb = borne(pG / 0.12, 0, 1) * ((1 - doux(seg(pG, *bf))) if bf else borne((1 - pG) / 0.16, 0, 1))
            if g["annule"] is not None: pb *= 1 - borne((t - g["annule"]) / 0.15, 0, 1)
        # inspection relancée
        f = self.fondu; a = (t - f["debut"]) / 0.08 if f else 1
        if a >= 1 or not g: self.fondu = f = None
        else:
            a = doux(max(a, 0)); pD, pG_ = lerp(f["pD"], pD, a), lerp(f["pG"], pG_, a)
            if f["tour"] is not None or tourArme is not None: tourArme = lerp(f["tour"] if f["tour"] is not None else RIEN, tourArme if tourArme is not None else RIEN, a)
            pb = f["bras"] + (pb - f["bras"]) * a
        self.pose = dict(pD=pD, pG=pG_, tour=tourArme, bras=pb)
        # coup
        coup, coupG, pc, stable, tc = RIEN, RIEN, 0.0, 0.0, None
        if self.coup:
            tc = t - self.coup["debut"]; d = self.defCoup()
            if tc / d["duree"] < 1:
                coup = lirePiste(d["piste"], tc)
                if d.get("pisteG"): coupG = lirePiste(d["pisteG"], tc)
                else:
                    s = math.sin(tc / d["duree"] * math.pi); coupG = tr(0.1 * s, -0.05 * s, 0.06 * s) @ Angles(0, -0.1 * s, 0.05 * s)
                bf = d.get("brasFin") or (0.6, 0.75); pc = borne(tc / 0.03, 0, 1) * (1 - doux(seg(tc, *bf)))
                if d.get("brasStable") or self.stable: stable = 1 - doux(seg(tc, d["duree"] - 0.16, d["duree"]))
                dep = self.depart
                if dep:
                    eb = d.get("entreeBas"); sous = eb and dep["d"][0, 3] > eb["seuilX"]
                    a = borne(tc / (eb["fin"] if sous else d.get("fondu", 0.1)), 0, 1)
                    if a >= 1: self.depart = None
                    else:
                        if sous:
                            rj = lirePiste(d["piste"], eb["fin"]); sd, sg = dep["d"].copy(), rj.copy(); sd[1, 3] = sg[1, 3] = eb["y"]
                            if tc < eb["t1"]: coup = lerp(dep["d"], sd, doux(tc / eb["t1"]))
                            elif tc < eb["t2"]: coup = lerp(sd, sg, doux((tc - eb["t1"]) / (eb["t2"] - eb["t1"])))
                            else: coup = lerp(sg, coup, doux((tc - eb["t2"]) / (eb["fin"] - eb["t2"])))
                        else: coup = lerp(dep["d"], coup, a)
                        coupG = lerp(dep["g"], coupG, a); pc = dep["poids"] + (pc - dep["poids"]) * a
                        stable = dep["stable"] + (stable - dep["stable"]) * a
                self.actuel = dict(d=coup, g=coupG, poids=pc, stable=stable)
                if self.mod:                                    # Couteaux.figureCoup
                    F = self.fig = self.fig or dict(flip=0, roule=0, ref=None)
                    if F["ref"] is not self.coup["id"]:
                        F["ref"] = self.coup["id"]; F["f0"], F["r0"] = (F["flip"] + 180) % 360 - 180, (F["roule"] + 180) % 360 - 180
                    r = 1 - doux(borne(tc / 0.08, 0, 1))
                    F["flip"] = (valeur(d["flip"], tc) if d.get("flip") else 0) + F["f0"] * r
                    F["roule"] = (valeur(d["roule"], tc) if d.get("roule") else 0) + F["r0"] * r
                    flip = (flip or 0) + math.radians(F["flip"])
                    if F["roule"]: tourArme = (tourArme if tourArme is not None else RIEN) @ axe_angle(AXE, math.radians(F["roule"]))
            else: self.coup = self.actuel = self.depart = self.fig = None
        R = MAIN @ pD @ coup; G = MAIN_GAUCHE @ pG_ @ coupG
        W = R.copy()
        if tourArme is not None: W = W @ tourArme
        if flip: W = W @ axe_angle(W[:3, :3].T @ np.array([0, 0, 1.0]), flip)
        ex, val = self.pieces(t) if self.mod else ({}, {})
        if self.mod and f and f.get("ex") and self.fondu_double:  # ArenaJeu : « inspection relancée : les pièces du skin... »
            a = doux(borne((t - f["debut"]) / 0.08, 0, 1)); ex = {k: lerp(f["ex"].get(k, RIEN), ex.get(k, RIEN), a) for k in set(ex) | set(f["ex"])}
        self.pose["ex"] = ex
        brasD = cadreBras(R, self.brasD, self.tan, self.aspect, t, pc, pb, stable)
        brasG = cadreBras(G, self.brasG, self.tan, self.aspect, t)
        for src, dd, tau in ((g, g and g["d"], g and pG * g["d"]["duree"]), (self.coup, self.coup and self.defCoup(), tc)):
            if src and dd.get("sons") and src.get("annule") is None:
                for i, s in enumerate(dd["sons"]):
                    if i not in src["faits"] and tau >= s[0]: src["faits"].add(i); self.sons.append((t, s[1]))
        return dict(t=t, W=W, R=R, ex=ex, val=val, brasD=brasD, brasG=brasG, pD=pD, flip=flip or 0, tc=tc, geste=g and g["nom"], pG=pG)
    # --- Couteaux.offsets + Couteaux.cadres
    def pieces(self, t):
        I = self.info; g = self.g; src = pistes = p = None
        if self.coup:
            d = self.defCoup(); src, pistes, p = self.coup["id"], d.get("pieces"), t - self.coup["debut"]
        elif g and g["annule"] is None:
            src, pistes, p = g["id"], g["d"].get("pieces"), borne((t - g["debut"]) / g["d"]["duree"], 0, 1)
        nouvelle = I["lu"] and I["src"] is not src; I["src"], I["lu"] = src, True
        if nouvelle: I["fondu"] = t
        u = (t - I["fondu"]) / 0.08 if I["fondu"] is not None else 1
        if u >= 1: I["fondu"] = None
        u = doux(borne(u, 0, 1)); val = {}
        for art in self.mod.ARTICULATIONS:
            n = art["nom"]; but = valeur(pistes[n], p) if pistes and pistes.get(n) else 0.0
            if nouvelle:
                v0 = I["val"].get(n, 0)
                if art["type"] != "glisse": v0 += 360 * math.floor((but - v0) / 360 + 0.5)
                I["dep"][n] = v0
            val[n] = I["dep"][n] + (but - I["dep"][n]) * u if I["fondu"] is not None else but
        if hasattr(self.mod, "PETIT"): self.relance(t, val)
        I["val"] = val
        return self.cadres(val), val
    def relance(self, t, val):                                   # AnimsBigCatch.offsets, ligne à ligne : l'inspection qui coupe un tour le finit dans son sens
        I = self.info; g = self.g if self.g and not self.coup and self.g["annule"] is None else None; avant = I["val"].get("Tour", 0)
        pc = g and g["d"].get("pieces"); p = borne((t - g["debut"]) / g["d"]["duree"], 0, 1) if g else 0
        if g is not I.get("vu"):
            I["vu"], I["elan"] = g, None
            if g and I["dep"] and g["nom"] in self.mod.INSPECTIONS:
                e, w = I["dep"].get("Tour", 0) - valeur(pc["Tour"], p), I.get("vitesse", 0)
                if e * w > 0:
                    if abs(e) >= self.mod.PETIT: e -= 360 * math.copysign(1, w)
                    else: w = 0
                n = abs(e)
                if n > 12:
                    d = borne(n / max(abs(w) / 2, 700), 0.08, 0.28)
                    I["elan"] = dict(t=t, e=e, w=borne(w * d, -3 * n, 3 * n), d=d, Doigt=I["dep"].get("Doigt", 0), Bascule=I["dep"].get("Bascule", 0))
        E = I.get("elan")
        if E:
            u = (t - E["t"]) / E["d"]
            if u >= 1: I["elan"] = None
            else:
                h = 1 - u * u * (3 - 2 * u); val["Tour"] = valeur(pc["Tour"], p) + E["e"] * h + E["w"] * u * (1 - u) ** 2
                for k in ("Doigt", "Bascule"): val[k] = E[k] * h + valeur(pc[k], p) * (1 - h)
        dt = t - I.get("tVu", t)
        if dt > 0: I["vitesse"] = borne(((val["Tour"] - avant + 180) % 360 - 180) / dt, -1950, 1950)
        I["tVu"] = t
    def cadres(self, val):
        ex, cumul = {}, {}
        for art in self.mod.ARTICULATIONS:
            v = val.get(art["nom"], 0); d = unit(art["direction"])
            if art["type"] == "glisse": cf = tr(d * v)
            else:
                ax = self.att.get("Axe" + art.get("axe", art["nom"]), np.zeros(3)); cf = tr(ax) @ axe_angle(d, math.radians(v)) @ tr(-ax)
            if art.get("parent") in cumul: cf = cumul[art["parent"]] @ cf
            cumul[art["nom"]] = cf; place = ROT @ cf @ inv(ROT)
            for n in art["pieces"]: ex[n] = place
        self.cumul = cumul
        return ex
# point du modèle Blender (x, y, z) -> repère de l'outil (X droite, Y haut, -Z la pointe)
B2T = np.array([[-1.0, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
def place(im, piece): return im["W"] @ im["ex"].get(piece, RIEN) @ ROT @ B2T
def ecran(P, tan_v, aspect, h=1080):
    P = np.atleast_2d(P); z = -P[:, 2]; f = h / 2 / tan_v
    return np.stack([h * aspect / 2 + P[:, 0] / z * f, h / 2 - P[:, 1] / z * f], 1), z
def pt(M, *p): return (M @ np.array([*p, 1.0]))[:3]

# ====================================================================== 4. LE MODÈLE
sys.path.insert(0, os.path.join(RACINE, "docs", "couteaux"))
ANNEAU = (-0.30, -0.86)                                          # centre de l'anneau (y, z du modèle)
AXES_DA = {"AxeTour": (0, *ANNEAU)}
def outil(p): return (B2T[:3, :3] @ np.array(p, float))
def attributs():
    """les repères Marqueur_Axe<Nom> du modèle (fiche.json), que le serveur recopie en attributs « Axe<Nom> » de l'outil"""
    if os.path.exists(FICHE):
        r = json.load(open(FICHE, encoding="utf-8")).get("reperes", {}); r = {k.replace("Marqueur_", ""): outil(v) for k, v in r.items() if "_Axe" in k}
        if "AxeTour" in r: return r
    return {k: outil(v) for k, v in AXES_DA.items()}
def pieces_contours():
    """{ pièce : [(boucles, x0, x1), ...] } d'après silhouettes.py ; boucles[0] = le contour, les autres = des trous"""
    import silhouettes as S
    m = S.big_catch(0); b = lambda c: c if isinstance(c[0], list) else [c]
    return {n: [(b(m[k][0]), -m[k][1] / 2, m[k][1] / 2)] for n, k in (("Teinte_Lame", "Lame"), ("Corps_Poisson", "Poisson"), ("Corps_Anneau", "Anneau"), ("Corps_Nageoire", "Nageoire"), ("Corps_Queue", "Queue"))}
POINTS = os.path.join(ICI, "points_modele.json")                  # sommets du vrai FBX (écrits par points_modele.py, à relancer si le FBX change)
def points_pleins(pas=0.035):
    """nuage de points de chaque pièce (repère Blender), pour mesurer ce qui entre dans le poing ou couvre le réticule : le vrai modèle s'il
    est là, plus l'intérieur de la lame (ses sommets sont tous sur les bords)"""
    import silhouettes as S
    out = {}
    if os.path.exists(POINTS):
        out = {n: np.array(v) for n, v in json.load(open(POINTS, encoding="utf-8")).items()}
    for n, L in pieces_contours().items():
        pts = []
        for c, x0, x1 in L:
            a = np.array(c[0]); Y, Z = np.meshgrid(np.arange(a[:, 0].min(), a[:, 0].max(), pas), np.arange(a[:, 1].min(), a[:, 1].max(), pas))
            g = np.stack([Y.ravel(), Z.ravel()], 1); ok = S.dedans(g, c[0])
            for t in c[1:]: ok &= ~S.dedans(g, t)
            g = np.concatenate([g[ok]] + [np.array(k) for k in c])
            for x in (x0, (x0 + x1) / 2, x1): pts.append(np.column_stack([np.full(len(g), x), g]))
        if n == "Teinte_Lame" or not os.path.exists(POINTS): out[n] = np.concatenate(([out[n]] if n in out else []) + pts)
    return out
def dans_poing(P, bras):
    """points P (n,3) dans le bloc du bras droit ; rend (masque, profondeur maxi en studs)"""
    L = (np.c_[P, np.ones(len(P))] @ inv(bras).T)[:, :3]
    q = np.stack([0.48 - abs(L[:, 0]), 0.465 - abs(L[:, 1]), L[:, 2] + 0.5], 1).min(1)
    return q > 0, max(0.0, q.max())

# ====================================================================== 5. LES SCÈNES
def scenes(mod):
    """nom : (durée montrée, cadre, [(instant, action, *arguments)]) ; cadre = part de l'écran montrée (x0, y0, x1, y1), 0,0 en haut à gauche"""
    G = mod.GESTES; A = mod.INSPECTIONS[0]; a1, a2 = mod.ATTENTES
    PRES, TOUT = (0.32, 0.34, 0.92, 1.0), (0, 0, 1, 1)
    d = lambda n: G[n]["duree"]
    return {
        "sortie": (d(mod.SORTIE) + 0.05, PRES, [(0, "geste", mod.SORTIE)]),
        "inspection": (d(A) + 0.05, PRES, [(0, "geste", A)]),
        "attente_A": (d(a1) + 0.05, PRES, [(0, "geste", a1)]),
        "attente_B": (d(a2) + 0.05, PRES, [(0, "geste", a2)]),
        "coup_1": (0.80, TOUT, [(0, "coup", 1)]),
        "coup_2": (0.80, TOUT, [(0, "coup", 2)]),
        "coupe": (0.82, TOUT, [(0, "coupe")]),
        "coups_enchaines": (0.48 * 2 + 0.80, TOUT, [(0, "coup", 1), (0.48, "coup", 2), (0.96, "coup", 1)]),
        "sortie_frappe_016": (0.16 + 0.45, TOUT, [(0, "geste", mod.SORTIE), (0.16, "coup", 1)]),
        "sortie_frappe_030": (0.30 + 0.45, TOUT, [(0, "geste", mod.SORTIE), (0.30, "coup", 1)]),
        "sortie_V": (1.10, PRES, [(0, "geste", mod.SORTIE), (0.30, "V")]),
        "inspections_rafale": (1.90, PRES, [(0, "V"), (0.35, "V"), (0.72, "V"), (1.02, "V"), (1.22, "V")]),
        "inspection_coupee_tour1": (0.90, TOUT, [(0, "geste", A), (0.50, "coup", 1)]),
        "inspection_coupee_tour2": (1.70, TOUT, [(0, "geste", A), (1.30, "coup", 1)]),
    }
def jouer(mod, evts, duree, pas=1 / 60, avant=0.0, debut=0, **k):
    """rend la liste des images ; les actions partent à la première image qui les suit, avec leur vrai instant (debut : première image calculée)"""
    v = Vue(mod, attributs(), **k); evts = sorted(evts, key=lambda e: e[0]); out = []; i = 0
    for n in range(int(debut) or int(round(-avant / pas)), int(round(duree / pas)) + 1):
        t = n * pas
        while i < len(evts) and evts[i][0] <= t + 1e-9:
            te, act, *arg = evts[i]; i += 1; te = min(te, t)
            if act == "geste": v.geste(arg[0], te)
            elif act == "V": v.inspecter(te)
            elif act == "coup": v.dernier = -9; v.frapper(te, *arg)
            elif act == "coupe": v.coupe(te)
        out.append(v.image(t))
    return out, v

# ====================================================================== 6. LES IMAGES (Blender, moteur Workbench)
COUL = {"Teinte_Lame": (.62, .66, .72), "Poli": (.86, .89, .94), "Corps_Poisson": (.30, .48, .27), "Corps_Anneau": (.72, .75, .80), "Corps_Nageoire": (.75, .20, .13), "Corps_Queue": (.74, .77, .81)}
def couleur(n): return COUL.get(n) or (COUL["Poli"] if n.startswith(("Poli", "Clair")) else (.45, .55, .42))
class Studio:
    def __init__(self, modele, fov=80.0, haut=270, aspect=16 / 9, hud="pc"):
        import bpy
        self.bpy = bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = self.sc = bpy.context.scene
        sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = int(haut * aspect), haut
        sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"
        sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_object_outline = True; sh.object_outline_color = (0, 0, 0)
        sh.show_cavity = True; sh.cavity_type = "SCREEN"; sc.display.render_aa = "8"; sh.background_type = "VIEWPORT"; sh.background_color = (.60, .68, .76)
        c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); c.clip_start = 0.4   # (NearPlane 0,1 du jeu, avant ECHELLE_VUE 0,25)
        self.cam = bpy.data.objects.new("c", c); sc.collection.objects.link(self.cam); sc.camera = self.cam
        self.tan = math.tan(math.radians(fov / 2)); self.aspect = aspect
        self.obj = {}
        for n, o in (self.fbx() if modele == "fbx" else self.contours()).items(): self.obj[n] = o
        self.brasD, self.brasG = self.bras("BrasD", _b[6]), self.bras("BrasG", 4.8)
        k = 0.9; self.ret = []
        for (w, h) in ((.022, .0035), (.0035, .022)):
            o = self.maille("reticule", [(-w, -h, -k), (w, -h, -k), (w, h, -k), (-w, h, -k)], [(0, 1, 2, 3)], (.9, .05, .05)); self.ret.append(o)
        # le bas du HUD (barre XP + médaillon ; cartes d'armes au téléphone), en parts de la hauteur : relevé en jeu (PC, 1891x764) et dans BarrePasse (844x390)
        H = {"pc": ([(-157, 140, 700, 730, 764)], (168, 710, 30, 764)), "tel": ([(-130, 130, 487, 508, 620), (-122, 122, 538, 614, 620)], (140, 494, 24, 620))}.get(hud)
        if H:
            q = lambda x, y, e: (2 * x / e * self.tan * .8, (1 - 2 * y / e) * self.tan * .8, -.8)
            for i, (x0, x1, y0, y1, e) in enumerate(H[0]): self.maille("barre%d" % i, [q(x0, y1, e), q(x1, y1, e), q(x1, y0, e), q(x0, y0, e)], [(0, 1, 2, 3)], (.16, .19, .26))
            x, y, r, e = H[1]; self.maille("medaillon", [q(x + r * math.cos(a), y - r * math.sin(a), e) for a in np.linspace(0, 6.1, 24)], [tuple(range(24))], (.20, .55, .30))
        t = bpy.data.curves.new("t", "FONT"); self.txt = bpy.data.objects.new("t", t); sc.collection.objects.link(self.txt); self.txt.color = (0, 0, 0, 1); m = bpy.data.materials.new("noir"); m.diffuse_color = (0, 0, 0, 1); t.materials.append(m)
    def lier(self, me, n, coul):
        o = self.bpy.data.objects.new(n, me); o.color = (*coul, 1); self.sc.collection.objects.link(o)
        if not me.materials: m = self.bpy.data.materials.new(n); m.diffuse_color = (*coul, 1); me.materials.append(m)
        return o
    def maille(self, n, v, f, coul):
        me = self.bpy.data.meshes.new(n); me.from_pydata(v, [], f); return self.lier(me, n, coul)
    def contours(self):
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        out = {}
        for n, L in pieces_contours().items():
            v, f = [], []
            for c, x0, x1 in L:
                b = len(v); plat = [p for k in c for p in k]; m = len(plat); v += [(x, y, z) for x in (x0, x1) for y, z in plat]
                for t in tessellate_polygon([[Vector((y, z, 0)) for y, z in k] for k in c]): f += [tuple(b + i for i in t), tuple(b + m + i for i in t[::-1])]
                o = b
                for k in c: q = len(k); f += [(o + i, o + (i + 1) % q, o + m + (i + 1) % q, o + m + i) for i in range(q)]; o += q
            out[n] = self.maille(n, v, f, couleur(n))
        # l'oeil et trois points rouges, sur les deux flancs : on voit quel côté on regarde
        k = [((-0.33, -0.58), .055, (.87, .67, .24)), ((-0.50, -0.30), .04, (.75, .18, .13)), ((-0.58, -0.10), .04, (.75, .18, .13)), ((-0.62, 0.08), .035, (.75, .18, .13))]
        for i, ((y, z), r, coul) in enumerate(k):
            v = [(s * .104, y + r * math.cos(a), z + r * math.sin(a)) for s in (-1, 1) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
            n = "Corps_Poisson"; o = self.maille("point%d" % i, v, [tuple(range(12)), tuple(range(23, 11, -1))], coul); o.parent = out[n]
        return out
    def fbx(self):
        avant = set(self.bpy.data.objects); self.bpy.ops.import_scene.fbx(filepath=FBX); out = {}
        im = os.path.join(ICI, "..", "BigCatch_Couleur.png"); mat = None
        if os.path.exists(im):                                   # la vraie peinture, si l'agent du modèle l'a déjà faite
            mat = self.bpy.data.materials.new("peinture"); mat.use_nodes = True; t = mat.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = self.bpy.data.images.load(im); mat.node_tree.nodes.active = t; self.sc.display.shading.color_type = "TEXTURE"
        for o in [o for o in self.bpy.data.objects if o not in avant]:
            if o.type != "MESH" or o.name.startswith("Marqueur"): o.hide_render = True; continue
            me = o.data.copy(); me.transform(o.matrix_world); n = o.name.split(".")[0]; o.hide_render = True
            me.materials.clear()
            if mat: me.materials.append(mat)
            out[n] = self.lier(me, n, couleur(n))
        return out
    def bras(self, n, L):                                        # Bras.fbx : bloc de 0,96 x 0,93, la main au bout ; étiré à L / 4,8 comme dans le jeu
        k = L / 4.8; a, b = (-0.2 * k, 4.8 * k); s = []
        for z, w, h in ((a, .96, .93), (b, 1.0, .97)):
            c = 0.045; x, y = w / 2, h / 2
            s += [(px, py, z) for px, py in ((x-c, y), (x, y-c), (x, -y+c), (x-c, -y), (-x+c, -y), (-x, -y+c), (-x, y-c), (-x+c, y))]
        f = [tuple(range(8)), tuple(range(15, 7, -1))] + [(i, 8 + i, 8 + (i + 1) % 8, (i + 1) % 8) for i in range(8)]
        return self.maille(n, s, f, (.83, .60, .44))
    def image(self, im, cadre, texte, chemin):
        from mathutils import Matrix
        for n, o in self.obj.items(): o.matrix_world = Matrix(place(im, n).tolist())
        self.brasD.matrix_world = Matrix(im["brasD"].tolist()); self.brasG.matrix_world = Matrix(im["brasG"].tolist())
        x0, y0, x1, y1 = cadre; r = self.sc.render; r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
        k = 0.5; h = self.tan * k; w = h * self.aspect; self.txt.data.body = texte; self.txt.data.size = 2 * h * (y1 - y0) * 0.085
        self.txt.location = ((2 * x0 - 1) * w + 0.012 * w, (1 - 2 * y1) * h + 0.02 * h, -k)
        r.filepath = chemin; self.bpy.ops.render.render(write_still=True)
def lire_png(bpy, c):
    i = bpy.data.images.load(c); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i)
    return a.reshape(h, w, 4)[::-1]
def ecrire_png(bpy, a, c):
    h, w = a.shape[:2]; i = bpy.data.images.new("s", w, h, alpha=False); i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw = c; i.file_format = "PNG"; i.save(); bpy.data.images.remove(i)
def etiquette(im, n):
    v = im["val"]; s = "%.3f" % im["t"]
    for k in v:
        if abs(v[k]) > 0.005: s += (" %s%.0f" if abs(v[k]) > 1 else " %s%.2f") % (k[0], v[k])
    if abs(im["flip"]) > 0.01: s += " F%.0f" % math.degrees(im["flip"])
    return s
def planches(noms, opt):
    mod = Module(); S = scenes(mod); import tempfile, subprocess, glob
    dos = opt.get("sortie", os.path.join(ICI, "planches")); os.makedirs(dos, exist_ok=True)
    modele = opt.get("modele", "fbx" if os.path.exists(FBX) else "contours"); video = opt.get("video"); tmp = tempfile.mkdtemp(prefix="bigcatch_")
    classic = "classic" in opt                                   # classic=1 : le même coup, avec le Classic et ses gestes (pour comparer)
    if classic: globals()["FBX"] = os.path.join(RACINE, "blender", "Knife.fbx"); modele = "fbx"
    fov, asp = float(opt.get("fov", 80)), eval(opt.get("ecran", "16/9"), {})
    st = Studio(modele, fov, int(opt.get("haut", 480 if video else 300)), asp, opt.get("hud", "pc"))
    for nom in noms or S:
        duree, cadre, ev = S[nom]; saut = int(opt.get("pas", 1)); d0, d1 = float(opt.get("de", 0)), float(opt.get("a", 99))
        ims = [im for im in jouer(None if classic else mod, ev, duree, fov=fov, aspect=asp, fondu_double=opt.get("fondu") == "double")[0] if d0 <= im["t"] + 1e-6 and im["t"] <= d1 + 1e-6][::saut]; f = []
        for i, im in enumerate(ims):
            c = os.path.join(tmp, "%s_%04d.png" % (nom, i)); st.image(im, cadre, etiquette(im, nom), c); f.append(c)
        if video:
            ff = glob.glob(os.path.join(os.path.expanduser("~"), "AppData", "Local", "Medal", "recorder-*", "ffmpeg7.exe"))[0]
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "60", "-i", os.path.join(tmp, nom + "_%04d.png"), "-filter_complex",
                            "[0]split=2[a][b];[b]setpts=4*PTS,fps=60[c];[a][c]concat=n=2,scale=trunc(iw/2)*2:trunc(ih/2)*2", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", os.path.join(dos, nom + ".mp4")], check=True)
        else:
            col = int(opt.get("col", 6 if cadre[0] > 0 else 5)); P = [lire_png(st.bpy, c) for c in f]; h, w = P[0].shape[:2]; lig = int(opt.get("lignes", 9))
            for k in range(0, len(P), col * lig):
                Q = P[k:k + col * lig]; n = math.ceil(len(Q) / col); a = np.ones((n * (h + 4), col * (w + 4), 4), np.float32)
                for i, q in enumerate(Q): y, x = divmod(i, col); a[y * (h + 4):y * (h + 4) + h, x * (w + 4):x * (w + 4) + w] = q
                ecrire_png(st.bpy, a, os.path.join(dos, ("classic_" if classic else "") + nom + ("" if len(P) <= col * lig else "_%d" % (k // (col * lig) + 1)) + ".png"))
        print("ok", nom, len(ims), "images")

if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["controle"]
    opt = dict(a.split("=", 1) for a in A[1:] if "=" in a); noms = [a for a in A[1:] if "=" not in a]
    if A[0] == "planches": planches(noms, opt)
    elif A[0] == "video": planches(noms, dict(opt, video=True))
    elif A[0] == "controle":
        sys.path.insert(0, ICI); import controler; controler.tout(sys.modules["__main__"], opt)
