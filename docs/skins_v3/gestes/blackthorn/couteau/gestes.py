"""
SIX SHOTS, couteau BLACKTHORN : LE COMPOSITEUR des gestes. Écrit AnimsBlackthorn.lua et contacts.json (ce dossier).
  bash py.sh gestes.py        (pas d'image : voir apercu.py et simuler.py)
Méthode et outils repris de blender/skins_v2/andromeda/gestes/gestes.py. On ne dessine pas la sortie, l'inspection ni les coups : on les RETRANSPOSE.
  1. LE TEMPS : choregraphie.py dit quelle image de la référence (60 par seconde, releve/trajectoires.json) correspond à quel instant du jeu.
  2. L'ORIENTATION est gardée par rapport au regard. Notre repos n'est pas exactement celui de la référence : la différence se fond au début et à la fin.
  3. LA PLACE : même chemin à l'écran (la garde) autour de notre repos, même éloignement relatif.
  4. LA MAIN est un bloc sans doigts. tenu = 1 : le manche DANS le poing, comme au repos. tenu = 0 : le couteau passe devant la paume, au plus près sans y entrer.
     pris = 1 : prise inversée ; seuls la lame et la garde évitent le bras, le manche s'enfonce dans le poing qui le serre.
  5. Le mouvement du couteau dans la main passe par six articulations : trois glissières (X, Y, Z) puis trois pivots à l'origine de l'outil.
Repère : celui de la caméra du jeu (X droite, Y haut, -Z devant), avant l'échelle de la vue. Écran de référence 1280 x 720.
"""
import hashlib, json, math, os, re, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
import simuler as S

# ====================================================================== le relevé
F_REF = 711.0                                                    # focale de la référence (px, 1280 x 720)
F_JEU = 360 / math.tan(math.radians(40))                         # celle du jeu (80 degrés)
CENTRE_E = np.array([640.0, 360.0])
def rot(v):
    a = np.linalg.norm(v); return np.eye(3) if a < 1e-12 else S.axe_angle(v / a, a)[:3, :3]
def rotvec(M):
    v = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / 2; s, c = np.linalg.norm(v), (np.trace(M) - 1) / 2
    if s < 1e-9:
        if c > 0: return np.zeros(3)
        w, V = np.linalg.eigh((M + M.T) / 2); return V[:, 2] * math.pi
    return v / s * math.atan2(s, c)
def arc(A, B, u): return rot(rotvec(B @ A.T) * u) @ A            # de A à B, par le plus court
def orth(M):
    U, _, V = np.linalg.svd(M); return U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V
def gauss(x, s):
    if s <= 0: return x
    k = np.arange(-int(4 * s) - 1, int(4 * s) + 2); g = np.exp(-k ** 2 / (2 * s * s)); g /= g.sum(); n = len(k) // 2
    return np.stack([np.convolve(np.pad(x[:, i], n, mode="edge"), g, "valid") for i in range(x.shape[1])], 1)
# les morceaux d'un passage : (relevé, de l'image, à l'image, décalage). L'image 715 de la vidéo vaut la pose B (480) : on y raccorde, sans la deuxième lecture de A et B
CLIPS = {"inspection": [("inspection1", 250, 480, 0), ("inspection2", 717, 800, -231)], "coup1": [("coup1", 0, 9999, 0), ("retour1", 0, 9999, 0)], "coup2": [("coup2", 0, 9999, 0), ("retour2", 0, 9999, 0)]}
class Releve:
    def __init__(self, clip, a, b, lisse=(0.8, 2.5, 0.8)):
        T, G = {}, {}; J = [json.load(open(os.path.join(ICI, "releve", f))) for f in ("trajectoires.json", "main.json")]
        for c, n0, n1, d in CLIPS.get(clip, [(clip, 0, 9999, 0)]):
            for K, j in zip((T, G), J): K.update({str(int(k) + d): v for k, v in j[c].items() if n0 <= int(k) <= n1})
        N = list(range(a, b + 1)); self.n = np.array(N, float); D = np.zeros((len(N), 9)); sp, sz, sr = lisse; ex = [n for n in N if str(n) in T]
        for i, n in enumerate(N):                                # (hors de l'écran, rien n'a été relevé : on passe de l'un à l'autre)
            u0, u1 = max(k for k in ex if k <= n), min(k for k in ex if k >= n); A, B = np.array(T[str(u0)]), np.array(T[str(u1)]); u = (n - u0) / max(1, u1 - u0); D[i] = A + (B - A) * u
            if 0 < u < 1: q = lambda d: orth(np.stack([d[3:6], np.cross(d[6:9], d[3:6]), d[6:9]], 1)); m = arc(q(A), q(B), u); D[i, 3:6], D[i, 6:9] = m[:, 0], m[:, 2]
        self.px = gauss(D[:, :2], sp); self.z = np.exp(gauss(np.log(D[:, 2:3]), sz))[:, 0]
        R = np.stack([np.stack([d[3:6], np.cross(d[6:9], d[3:6]), d[6:9]], 1) for d in D]); self.R = np.array([orth(m.reshape(3, 3)) for m in gauss(R.reshape(-1, 9), sr)])
        k = [n for n in N if str(n) in G]; g = np.array([G[str(n)] for n in k]) - np.stack([np.interp(k, self.n, self.px[:, i]) for i in (0, 1)], 1)
        self.g = gauss(np.stack([np.interp(self.n, k, g[:, i]) for i in (0, 1)], 1), 2.0)
    def lire(self, f):
        f = min(max(f, self.n[0]), self.n[-1]); i = min(int(f - self.n[0]), len(self.n) - 2); u = f - self.n[0] - i; m = lambda A: A[i] + (A[i + 1] - A[i]) * u
        return m(self.px), float(m(self.z)), arc(self.R[i], self.R[i + 1], u), m(self.g)
def regard(px, f):
    """rotation qui amène l'axe de la caméra sur le rayon du pixel px"""
    d = S.unit(np.array([(px[0] - 640) / f, (360 - px[1]) / f, -1.0])); a = np.cross([0, 0, -1.0], d); s = np.linalg.norm(a); return rot(a / s * math.atan2(s, -d[2])) if s > 1e-9 else np.eye(3)

# ====================================================================== notre couteau au repos
FI = S.F_; BASE = np.stack([np.array(FI["base"][k], float) for k in "uvw"], 1); BASE = orth(BASE)          # colonnes u, v, w (repère du modèle)
GARDE_M = np.array(FI["garde"], float); POINTE_M = np.array(FI["reperes"]["Marqueur_Pointe"], float); LONG = np.linalg.norm(POINTE_M - GARDE_M)
ROT3, B3 = S.ROT[:3, :3], S.B2T[:3, :3]; MAIN0 = S.MAIN[:3, 3]; RK0 = ROT3 @ B3                            # modèle -> caméra, au repos
G0 = MAIN0 + RK0 @ GARDE_M; R0 = RK0 @ BASE; AX = np.zeros(3); GO = B3 @ GARDE_M                                         # la garde et les axes du couteau au repos ; les pivots sont à l'origine de l'outil
def ecran(P): P = np.asarray(P); return np.stack([640 + F_JEU * P[..., 0] / -P[..., 2], 360 - F_JEU * P[..., 1] / -P[..., 2]], -1)
PX0 = ecran(G0); Z0 = -G0[2]
BRAS = S.bras_neufs()[0]; GRIP = BRAS["grip"]; P0 = MAIN0 + GRIP; RHO0 = R0.T @ (P0 - G0)                 # le poing vu du couteau, au repos
POINTS = np.concatenate([v[::3] for v in S.points_pleins().values()]); LAME = S.points_pleins()["Teinte_Lame"][::2]; LAME = LAME[(LAME - GARDE_M) @ BASE[:, 0] > .15]; CROIX = S.points_pleins()["Corps_Garde"]; PRISE = -.24          # (prise inversée : le milieu du poing sur le manche, studs depuis la garde)
# --- les six articulations (repère de l'outil)
DOIGT = S.unit(B3 @ BASE[:, 2])                                  # l'axe du dernier pivot : la normale du plat (gestes.py --axes : le plus loin du blocage)
def axes_pivots(theta):
    x = S.unit(np.cross([0, 1.0, 0], DOIGT)); y = np.cross(DOIGT, x); a = math.cos(theta) * x + math.sin(theta) * y; return np.stack([a, np.cross(DOIGT, a), DOIGT], 1)
THETA = math.radians(70)                                         # le plus loin du blocage des trois pivots (gestes.py --axes)
ORDRE = ("PlaceX", "PlaceY", "PlaceZ", "Couche", "Penche", "Tour")

def doux(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def courbe(cles, t, f=doux):
    """{ instant, valeur } ; adouci entre deux"""
    if t <= cles[0][0]: return cles[0][1]
    for a, b in zip(cles, cles[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * f((t - a[0]) / (b[0] - a[0]))
    return cles[-1][1]
class Temps:
    """instant du jeu -> image de la référence : courbe monotone et lisse par les points donnés (Fritsch-Carlson)"""
    def __init__(self, pts):
        self.t, self.f = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float); h = np.diff(self.t); d = np.diff(self.f) / h; m = np.r_[d[0], [0 if a * b <= 0 else (h0 + h1) * 3 / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b) for a, b, h0, h1 in zip(d, d[1:], h, h[1:])], d[-1]]
        self.m = np.array(m)
    def __call__(self, t):
        t = min(max(t, self.t[0]), self.t[-1]); i = min(int(np.searchsorted(self.t, t, "right")) - 1, len(self.t) - 2); h = self.t[i + 1] - self.t[i]; u = (t - self.t[i]) / h
        return (2*u**3-3*u*u+1)*self.f[i] + (u**3-2*u*u+u)*h*self.m[i] + (-2*u**3+3*u*u)*self.f[i+1] + (u**3-u*u)*h*self.m[i+1]
    def inverse(self, f):
        a, b = self.t[0], self.t[-1]
        for _ in range(50):
            m = (a + b) / 2; a, b = (m, b) if self(m) < f else (a, m)
        return (a + b) / 2

# ====================================================================== les gestes
PAS = 1 / 120
def bloc(P, coude):
    """repère du bloc du bras quand le poing est en P (hors coups : la main garde le haut du repos)"""
    d = S.unit(coude - P); x = S.unit(np.cross([0, 1.0, 0], d)); return np.stack([x, np.cross(d, x), d], 1)
def entre(pts, P, coude, m):
    q = (pts - P) @ bloc(P, coude); return ((abs(q[:, 0]) < 0.48 + m) & (abs(q[:, 1]) < 0.465 + m) & (q[:, 2] > -0.5 - m)).any()
class Geste:
    """un geste. cle : (place de la garde, axes du couteau, place du poing, tour de la main) à chaque instant de la grille, dans le repère de la caméra"""
    def __init__(self, duree, note="", sons=(), coup=False, **plus): self.duree, self.note, self.sons, self.coup, self.plus = duree, note, list(sons), coup, plus; self.ts = np.linspace(0, duree, math.ceil(duree / PAS - 1e-6) + 1); self.pas = self.ts[1]; self.extra = {}
    def poser(self, G, R, P, W): self.G, self.R, self.P, self.W = np.array(G), np.array(R), np.array(P), np.array(W); return self
class Retranspose(Geste):
    """clip, images a..b du relevé ; temps : [(instant, image)] ; tenu, repos : [(image, 0..1)] ; k : part du chemin à l'écran (x, montée, descente) ; zoom : [(image, éloignement relatif)] ;
    vers : [(instant, dx, dy)] déplacement en plus, en pixels ; incline : [(instant, rx, ry, rz)] ; avance : [(instant, studs)] le couteau glisse vers l'avant dans le poing ; pris : [(image, 0..1)] prise inversée ; marge : jour entre le couteau et le poing quand il tourne ; poignet : part du tour que fait notre main"""
    def __init__(self, duree, clip, a, b, temps, tenu, repos, pris=((0, 0),), k=(.9, .85, .6), zoom=((0, 1.0),), vers=((0, 0, 0),), incline=None, avance=None, marge=.06, gant=.8, loin=1.05, tenue=.05, poignet=.3, lisse=(.8, 2.5, .8), fin=None, debut_libre=False, **p):
        super().__init__(duree, **p); r = self.r = Releve(clip, a, b, lisse); T = self.T = Temps(temps); n = len(self.ts); self.f = np.array([T(t) for t in self.ts])
        L = [r.lire(f) for f in self.f]; px = np.array([l[0] for l in L]); z = np.array([l[1] for l in L]); Rv = [l[2] for l in L]; g = np.array([l[3] for l in L])
        w = np.array([courbe(repos, f) for f in self.f]); h = np.array([courbe(tenu, f) for f in self.f]); zo = np.array([courbe(zoom, f) for f in self.f]); ve = np.array([[courbe([(v[0], v[i]) for v in vers], t) for i in (1, 2)] for t in self.ts])
        fin_ = n - 1; debut = w[0] > .5; s = doux(np.linspace(0, 1, n))[:, None]; A, B = (px[0] if debut else px[-1]), px[-1]; ref = A + (B - A) * s; zr = z[0] * (1 - s[:, 0]) + z[-1] * s[:, 0] if debut else np.full(n, z[-1])
        d = px - ref; d = d * np.array([k[0], 1.0]) * np.where(d[:, 1:] < 0, [[1, k[1]]], [[1, k[2]]]); PXg = PX0 + d + ve; Zg = Z0 * (z / zr) * zo
        def jeu(i, C=None):                                      # même angle par rapport au regard, puis la différence des deux repos
            R = regard(PXg[i], F_JEU) @ regard(px[i], F_REF).T @ Rv[i]; return R if C is None else R @ rot(C * w[i])
        C1 = rotvec(jeu(fin_).T @ R0); C0 = rotvec(jeu(0).T @ R0) if debut else C1
        R = [jeu(i, C0 + (C1 - C0) * s[i, 0]) for i in range(n)]
        if incline: R = [rot(np.radians([courbe([(v[0], v[j]) for v in incline], t) for j in (1, 2, 3)])) @ R[i] for i, t in enumerate(self.ts)]   # (retouche : degrés autour de X, Y, Z de la caméra)
        G = np.stack([(PXg[:, 0] - 640) * Zg / F_JEU, (360 - PXg[:, 1]) * Zg / F_JEU, -Zg], 1)
        # le poing. tenu : vissé au couteau. Ouvert : là où est le gant, puis écarté le long de la normale du plat jusqu'à ne plus rien toucher
        tenuP = np.array([G[i] + R[i] @ RHO0 for i in range(n)]); ouvert = np.empty((n, 3)); sig = np.zeros(n); D = np.zeros((n, 3)); taille = (F_JEU * LONG / Zg) / (F_REF / z)
        for i in range(n):
            u = courbe(pris, self.f[i]); D[i] = np.array([g[i, 0], -g[i, 1], 0]) * taille[i] * Zg[i] / F_JEU * gant; D[i] += (R[i] @ np.array([PRISE, 0, 0]) - D[i]) * u
            if h[i] >= .999 or i % 2: continue
            K = (R[i] @ BASE.T @ (POINTS - GARDE_M).T).T + G[i]; e = R[i][:, 2]; base = G[i] + D[i] - e * (D[i] @ e)
            sig[i] = next((m for m in np.arange(.3, loin, .025) if not entre(K, base + e * m, BRAS["coude"], marge)), loin)
            if u > 0: K, Q = [(R[i] @ BASE.T @ (V - GARDE_M).T).T + G[i] for V in (LAME, CROIX)]; sig[i] += u * (next((m for m in np.arange(.3, loin, .025) if not entre(K, base + e * m, BRAS["coude"], .02) and not entre(Q, base + e * m, BRAS["coude"], -.02)), loin) - sig[i])
        I = np.where((h < .999) & (np.arange(n) % 2 == 0))[0]
        if len(I):
            q = np.interp(np.arange(n), I, sig[I]); m = max(1, int(tenue / PAS)); q = np.array([q[max(0, i - m):i + m + 1].max() for i in range(n)]); sig = gauss(q[:, None], tenue / PAS)[:, 0]
        for i in range(n): e = R[i][:, 2]; ouvert[i] = G[i] + D[i] + e * (sig[i] - D[i] @ e)
        P = ouvert + (tenuP - ouvert) * h[:, None]; P = P if self.coup else P0 + gauss(P - P0, 1.2); self.h, self.sig, self.w = h, sig, w
        W = np.array([R[i] @ R0.T if self.coup else rot(self.borne(rotvec(self.mini(R0[:, 2], R[i][:, 2])) * poignet, .8)) for i in range(n)])   # (un coup : le couteau est vissé à la main)
        if avance: G = [G[i] + R[i][:, 0] * courbe(avance, t) for i, t in enumerate(self.ts)]                                                   # (la main recule sur le manche : la lame dépasse plus, même orientation)
        if fin:                                                  # la main et le couteau au repos dès `fin`
            for i, t in enumerate(self.ts):
                u = 1 - doux((t - fin[0]) / (fin[1] - fin[0])); G[i] = G0 + (G[i] - G0) * u; P[i] = P0 + (P[i] - P0) * u; W[i] = rot(rotvec(W[i]) * u); R[i] = R0 @ rot(rotvec(R0.T @ R[i]) * u)
        self.poser(G, R, P, W)
    @staticmethod
    def borne(v, m): a = np.linalg.norm(v); return v if a < m else v / a * (m + (a - m) * .2)
    @staticmethod
    def mini(a, b): x = np.cross(a, b); s = np.linalg.norm(x); return rot(x / s * math.atan2(s, a @ b)) if s > 1e-9 else np.eye(3)
class Libre(Geste):
    """un geste à nous : f(t) rend (place de la garde, axes du couteau, place du poing ou None (dans le poing), tour de la main)"""
    def __init__(self, duree, f, **p):
        super().__init__(duree, **p); L = [f(t) for t in self.ts]; self.poser([l[0] for l in L], [l[1] for l in L], [l[0] + l[1] @ RHO0 if l[2] is None else l[2] for l in L], [l[3] for l in L])

def tenir(dep=(0, 0, 0), W=None, dans=None, glisse=0.0):
    """le couteau dans le poing : la main déplacée de dep et tournée de W autour du poing ; dans : tour du couteau dans la paume (repère caméra, autour de la prise) ; glisse : le long de la lame (studs)"""
    W = np.eye(3) if W is None else W; D = np.eye(3) if dans is None else dans; R = W @ D @ R0; P = P0 + np.asarray(dep, float); O = P + W @ (MAIN0 - P0) + R[:, 0] * glisse
    return O + W @ D @ (G0 - MAIN0), R, P, W
class Suite(Geste):
    """plusieurs gestes bout à bout : [(geste, son instant de départ, t0, t1)] : il joue seul de t0 à t1 (son temps à lui : t - départ) ; entre deux, on passe de l'un à l'autre en douceur"""
    def __init__(self, duree, morceaux, **p):
        super().__init__(duree, **p); M_ = []; n = len(self.ts)
        def lit(m, t):
            g, d = m[0], m[1]; x = min(max((t - d) / g.pas, 0), len(g.ts) - 1); i = min(int(x), len(g.ts) - 2); u = x - i
            return g.G[i] + (g.G[i+1] - g.G[i]) * u, arc(g.R[i], g.R[i+1], u), g.P[i] + (g.P[i+1] - g.P[i]) * u, arc(g.W[i], g.W[i+1], u)
        for t in self.ts:
            k = max([i for i, m in enumerate(morceaux) if t >= m[2]] or [0]); m = morceaux[k]
            if t <= m[3] or k == len(morceaux) - 1: M_.append(lit(m, t)); continue
            q = morceaux[k + 1]; u = float(doux((t - m[3]) / (q[2] - m[3]))); A, B = lit(m, t), lit(q, t); M_.append((A[0] + (B[0] - A[0]) * u, arc(A[1], B[1], u), A[2] + (B[2] - A[2]) * u, arc(A[3], B[3], u)))
        self.poser(*[[x[j] for x in M_] for j in range(4)])

# ---------------------------------------------------------------------- la main qui se ferme
PAR_PIECE = S.points_pleins() if os.path.exists(S.POINTS) else {}
def cadre_bras(g, i, P):
    """le bloc du bras à l'image i du geste si le poing est en P (le vrai cadreBras du jeu)"""
    F = np.eye(4); F[:3, :3] = g.W[i]; F[:3, 3] = P - g.W[i] @ GRIP; t = g.ts[i]; pc = st = 0.0
    if g.coup: bf = g.plus.get("brasFin", (.56, .76)); pc = S.borne(t / .03, 0, 1) * (1 - S.doux(S.seg(t, *bf))); st = 1 - S.doux(S.seg(t, g.duree - .16, g.duree))
    return S.cadreBras(F, BRAS, math.tan(math.radians(40)), 16 / 9, t, pc, 0.0, st, S.epaule(g.plus, t))
def degager(g, t0, t1, maille=.12, large=10, lisse=.018, tours=2, cout=(.6, 1.0, .35), rappel=.5, raideur=9, vers_oeil=2.0):
    """entre t0 et t1, la main se ferme (ou s'ouvre) sur le manche. Dans la référence, le couteau DISPARAÎT derrière le poignet : on déplace le poing par le chemin le plus doux
    (programmation dynamique) où aucun point du couteau ne se voit devant le bras (cout 0) ni ne se voit y entrer (cout 1) ; derrière : rien ; dans le bras, caché : peu (cout 2)"""
    I = [i for i, t in enumerate(g.ts) if t0 - 1e-9 <= t <= t1 + 1e-9][::2]; n = 2 * large + 1; a = (np.arange(n) - large) * maille; OFF = np.stack(np.meshgrid(a, a, a, indexing="ij"), -1).reshape(-1, 3).astype(np.float32)
    cle = hashlib.md5(b"".join(np.round(x, 3).tobytes() for x in (g.P[I], g.R[I], g.G[I], g.W[I], np.array([maille, large, lisse, tours, *cout, rappel, raideur, vers_oeil, t0, t1, len(POINTS), *g.plus.get("epaule", ())])))).hexdigest()[:12]; f = os.path.join(ICI, "ferme.json"); MEM = json.load(open(f)) if os.path.exists(f) else {}
    if cle in MEM: return poser_main(g, I, np.array(MEM[cle]), t0, t1)
    cor = np.concatenate([PAR_PIECE[k][::p] for k, p in (("Teinte_Lame", 3), ("Corps_Garde", 2), ("Corps_Pommeau", 3))]); ann = PAR_PIECE["Corps_Manche"][::8]
    Q = np.concatenate([cor, ann]); dev = np.r_[np.full(len(cor), cout[0]), np.zeros(len(ann))].astype(np.float32); lo, hi = np.array([-.48, -.465, -.5], np.float32), np.array([.48, .465, 7], np.float32)
    base = [g.P[i].copy() for i in I]; cour = [b.copy() for b in base]; pas = [(x, y, z) for x in range(-2, 3) for y in range(-2, 3) for z in range(-2, 3)]
    for _ in range(tours):
        E = []
        for j, i in enumerate(I):
            B = cadre_bras(g, i, cour[j])[:3, :3]; q = (((g.R[i] @ BASE.T @ (Q - GARDE_M).T).T + g.G[i] - base[j]) @ B).astype(np.float32); c0 = (-base[j] @ B).astype(np.float32); o = (OFF @ B).astype(np.float32)
            d = (q - c0)[None]; lon = np.linalg.norm(d, axis=2); d = np.where(abs(d) < 1e-6, 1e-6, d); t1_, t2_ = (lo - c0 + o)[:, None] / d, (hi - c0 + o)[:, None] / d
            en, so = np.minimum(t1_, t2_).max(2), np.maximum(t1_, t2_).min(2); touche = (en < so) & (so > 1); sous = (1 - en) * lon  # (profondeur sous la surface visible du bras, le long du regard)
            c = np.where(touche, np.where(en > 1, dev, cout[2] + (cout[1] - cout[2]) * np.clip(1 - sous / .15, 0, 1)), 0).sum(1); E.append(c * 60 / len(Q) + rappel * ((OFF ** 2).sum(1) + vers_oeil * (OFF @ S.unit(base[j])) ** 2))       # (s'approcher de l'oeil coûte plus : le bras gonflerait)
        C = np.full((n, n, n), 1e9); C[large, large, large] = 0; pris = []
        for e in E:
            best = np.full((n, n, n), 1e9); qui = np.zeros((n, n, n), int)
            for k, (x, y, z) in enumerate(pas):
                D = np.full((n, n, n), 1e9); s0 = lambda v: slice(max(0, v), n + min(0, v)); s1 = lambda v: slice(max(0, -v), n + min(0, -v)); D[s0(x), s0(y), s0(z)] = C[s1(x), s1(y), s1(z)] + raideur * maille ** 2 * (x * x + y * y + z * z); m = D < best; best[m] = D[m]; qui[m] = k
            C = best + e.reshape(n, n, n); pris.append(qui)
        v = np.array([large] * 3); ch = []
        for qui in pris[::-1]: ch.append(OFF[v[0] * n * n + v[1] * n + v[2]]); v = v - np.array(pas[qui[tuple(v)]])
        ch = gauss(np.array(ch[::-1], float), lisse / g.pas / 2); w = np.minimum(1, np.minimum(np.arange(len(I)), np.arange(len(I))[::-1]) / 3)[:, None]; ch = ch * w; cour = [b + o for b, o in zip(base, ch)]
    MEM = json.load(open(f)) if os.path.exists(f) else {}; MEM[cle] = np.round(ch, 4).tolist(); json.dump(MEM, open(f, "w")); return poser_main(g, I, ch, t0, t1)       # (ferme.json : mémoire des calculs, on peut l'effacer)
def poser_main(g, I, ch, t0, t1):
    for i in range(I[0], I[-1] + 1): g.P[i] = g.P[i] + np.array([np.interp(i, I, ch[:, k]) for k in range(3)])
    g.degage = getattr(g, "degage", []) + [(t0, t1, float(np.linalg.norm(ch, axis=1).max()))]; return g

# ---------------------------------------------------------------------- du mouvement voulu aux articulations
PAS_MAIN = {True: .012, False: .045}                             # un point de la main tous les... (s)
def articuler(g, tol=(.006, .35)):
    """la main d'abord (g.droite : clés du jeu, ou g.piste pour un coup), puis ce qu'il reste au couteau (g.val, g.pieces) : calculé face à la main telle que le jeu la jouera"""
    if not getattr(g, "degage", None):
        for a, b in g.plus.get("ferme", ()): degager(g, a, b)
    n = len(g.ts); main = []
    for i in range(n): M = np.eye(4); M[:3, :3] = g.W[i]; M[:3, 3] = g.P[i] - MAIN0 - g.W[i] @ GRIP; main.append(M)
    if g.coup:
        g.piste = reduire_cf(g.ts, main, .010, math.radians(.5)); g.main = [S.lirePiste(g.piste, t) for t in g.ts]
    else:
        m = max(8, int(round(g.duree / PAS_MAIN[g.duree < 1]))) if g.duree >= 1 else 28; X = np.array([[*M[:3, 3], *euler(M)] for M in main]); X[:, 3:] = np.unwrap(X[:, 3:], axis=0); q = np.linspace(0, g.duree, m + 1)
        g.droite = [[t / g.duree, *[np.interp(t, g.ts, X[:, k]) for k in range(6)]] for t in q]; g.main = [S.poseCles(g.droite, t / g.duree) for t in g.ts]
    Bp = axes_pivots(THETA); val = np.zeros((n, 6))
    for i in range(n):
        H = g.main[i][:3, :3] @ ROT3; O = MAIN0 + g.main[i][:3, 3]; C = H.T @ g.R[i] @ BASE.T @ B3.T
        val[i, :3] = H.T @ (g.G[i] - O) - C @ GO; E = Bp.T @ C @ Bp; val[i, 3:] = np.degrees([math.atan2(-E[1, 2], E[2, 2]), math.asin(max(-1, min(1, E[0, 2]))), math.atan2(-E[0, 1], E[0, 0])])
    for k in (3, 5): val[:, k] = np.degrees(np.unwrap(np.radians(val[:, k]))); val[:, k] -= 360 * round(val[-1, k] / 360)
    if g.coup and g.plus.get("visse", True): val[:] = 0
    g.val = val; g.pieces = {ORDRE[k]: reduire(g.ts, val[:, k], tol[0] if k < 3 else tol[1]) for k in range(6)}
    for k in range(6):                                           # (à 0 pour de bon à la fin, et au début si le geste part du repos)
        c = g.pieces[ORDRE[k]]; c[-1] = (c[-1][0], 0.0, "lin")
        if abs(c[0][1]) < (.02 if k < 3 else 1.5) and not g.coup: c[0] = (0.0, 0.0, "lin")
    if not g.coup:
        g.droite[-1][1:] = [0.0] * 6
        if max(abs(np.array(g.droite[0][1:]))) < .03: g.droite[0][1:] = [0.0] * 6
    else: g.piste[-1] = (g.piste[-1][0], np.eye(4))
    return g
def reduire_cf(ts, L, tp, ta):
    garde = [0]; i = 0; n = len(ts) - 1
    def ecart(i, j): return any(np.linalg.norm(L[i][:3, 3] + (L[j][:3, 3] - L[i][:3, 3]) * u - L[k][:3, 3]) > tp or np.linalg.norm(rotvec(arc(L[i][:3, :3], L[j][:3, :3], u).T @ L[k][:3, :3])) > ta for k in range(i + 1, j) for u in [(ts[k] - ts[i]) / (ts[j] - ts[i])])
    while i < n:
        j = i + 1
        while j < n and not ecart(i, j + 1): j += 1
        garde.append(j); i = j
    return [(float(ts[i]), L[i]) for i in garde]
def reduire(ts, A, tol):
    garde = [0]; i = 0; n = len(ts) - 1
    while i < n:
        j = i + 1
        while j < n:
            m = np.arange(i, j + 2); e = abs(A[i] + (A[j + 1] - A[i]) * (m - i) / (j + 1 - i) - A[i:j + 2]).max()
            if e > tol: break
            j += 1
        garde.append(j); i = j
    return [(float(ts[i]), float(A[i]), "lin") for i in garde]
def euler(M):
    """rx, ry, rz de CFrame.Angles (Rx Ry Rz)"""
    return np.array([math.atan2(-M[1, 2], M[2, 2]), math.asin(max(-1, min(1, M[0, 2]))), math.atan2(-M[0, 1], M[0, 0])])
def quat(M):
    v = rotvec(M); a = np.linalg.norm(v); return np.array([0, 0, 0, 1.0]) if a < 1e-12 else np.r_[v / a * math.sin(a / 2), math.cos(a / 2)]
def piece_cf(val):
    """les six valeurs -> la place du couteau (repère de l'outil), exactement comme Couteaux.cadres"""
    Bp = axes_pivots(THETA); M = S.tr(val[:3]) @ S.tr(AX)
    for k in range(3): M = M @ S.axe_angle(Bp[:, k], math.radians(val[3 + k]))
    return M @ S.tr(-AX)
def image(g, i):
    """l'image i du geste, telle que le jeu la montrera (sans passer par le .lua) : pour apercu.Vue.image"""
    W = S.MAIN @ g.main[i]; place = S.ROT @ piece_cf(g.val[i]) @ S.inv(S.ROT); pc = st = 0.0; t = g.ts[i]
    if g.coup: bf = g.plus.get("brasFin", (.56, .76)); pc = S.borne(t / .03, 0, 1) * (1 - S.doux(S.seg(t, *bf))); st = 1 - S.doux(S.seg(t, g.duree - .16, g.duree))
    return dict(W=W, ex={n: place for n in S.F_["pieces"]}, brasD=S.cadreBras(W, BRAS, math.tan(math.radians(40)), 16 / 9, t, pc, 0.0, st, S.epaule(g.plus, t)))

# ====================================================================== contrôles rapides et réglage des axes
def vitesses(g):
    """vitesse de rotation du couteau à l'écran (degrés par seconde) à chaque pas"""
    return np.array([math.degrees(np.linalg.norm(rotvec(g.R[i + 1] @ g.R[i].T))) / g.pas for i in range(len(g.R) - 1)])
def regler_axes(L):
    """l'angle THETA qui garde le deuxième pivot le plus loin de 90 degrés (là où trois pivots se bloquent)"""
    global THETA; r = []
    for d in range(0, 180, 5):
        THETA = math.radians(d); r.append((max(abs(articuler(g).val[:, 4]).max() for g in L), d))
    THETA = math.radians(min(r)[1]); return sorted(r)[:4], max(r)

# ====================================================================== le module Lua
def nb(x, d=3): s = ("%.*f" % (d, x)); s = s.rstrip("0").rstrip(".") if "." in s else s; return "0" if s in ("-0", "") else s
def cles_lua(k, duree, d): return "{ " + ", ".join("{ %s, %s%s }" % (nb(c[0] / duree, 4), nb(c[1], d), "" if i == len(k) - 1 else ', "%s"' % c[2]) for i, c in enumerate(k)) + " }"
def vec(v): return "Vector3.new(%s)" % ", ".join(nb(x, 5) for x in v)
def geste_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom]; d = 1.0 if g.coup else g.duree; p = g.plus
    if not g.coup: o.append("\t\tduree = %s," % nb(g.duree))
    for k in ("fondu",): o += ["\t\t%s = %s," % (k, nb(p[k]))] if k in p else []
    if g.coup: o.append("\t\tbrasFin = { %s, %s }, brasStable = true," % tuple(nb(x) for x in p.get("brasFin", (.56, .76))))
    if p.get("epaule"): o.append("\t\tepaule = { %s }, -- (x, y, z, puis de t1 à t2 elle rejoint l'épaule de tous les coups : lu par ArenaJeu si la retouche de NOTES.md est faite, sinon ignoré)" % ", ".join(nb(x) for x in p["epaule"]))
    if p.get("entreeBas"): o.append("\t\tentreeBas = { " + ", ".join("%s = %s" % (k, nb(v)) for k, v in p["entreeBas"].items()) + " },")
    if g.sons: o.append("\t\tsons = { " + ", ".join('{ %s, "%s"%s }' % (nb(t), s, ", 1, 1" if g.coup else "") for t, s in g.sons) + " },")
    for k in ("etincelles",): o += ["\t\t%s = { " % k + ", ".join("{ " + ", ".join(nb(x) for x in l) + " }" for l in p[k]) + " },"] if p.get(k) else []
    P = {**g.pieces, **p.get("pieces", {})}; L = ["\t\t\t%s = %s," % (n, cles_lua(k, d, 3 if n.startswith("Place") else 1)) for n, k in P.items() if any(abs(c[1]) > 1e-9 for c in k)]
    o += ["\t\tpieces = {"] + L + ["\t\t},"] if L else ["\t\tpieces = {},"]
    def ligne(t, M): return "\t\t\t{ " + ", ".join([nb(t, 4), *[nb(x) for x in M[:3, 3]], *([nb(x, 4) for x in quat(M[:3, :3])] if np.linalg.norm(rotvec(M[:3, :3])) > 1e-4 else [])]) + " },"
    if g.coup:
        o += ["\t\tpiste = piste({"] + [ligne(t, M) for t, M in g.piste] + ["\t\t}),"]
        if p.get("gauche"): o += ["\t\tpisteG = piste({"] + [ligne(t, S.tr((0, y, 0))) for t, y in p["gauche"]] + ["\t\t}),"]
    else:
        o += ["\t\tdroite = {"] + ["\t\t\t{ " + ", ".join(nb(v, 4 if i == 0 else 3) for i, v in enumerate(l)) + " }," for l in g.droite] + ["\t\t},"]
        if p.get("gauche"): o += ["\t\tgauche = {"] + ["\t\t\t{ %s, 0, %s, 0, 0, 0, 0 }," % (nb(t / g.duree, 4), nb(y)) for t, y in p["gauche"]] + ["\t\t},"]
    return o + ["\t},"]
SONS = [("blackthornSortie", "KT_Sortie", .60), ("blackthornInspect", "KT_Inspect", .60), ("blackthornAttenteA", "KT_Attente_A", .40), ("blackthornAttenteB", "KT_Attente_B", .40), ("blackthornSwish1", "KT_Swish_1", .75),
        ("blackthornSwish2", "KT_Swish_2", .75), ("blackthornCoupe", "KT_Coupe", .75)] + [("blackthornKill%d" % i, "KT_Kill_%d" % i, .80) for i in range(1, 6)]
def sons_lua():
    """les ids déjà posés par le pilote dans src sont repris"""
    f = os.path.join(S.RACINE, "src", "ReplicatedStorage", "AnimsBlackthorn.lua"); T = open(f, encoding="utf-8").read() if os.path.exists(f) else ""; o = []
    for n, w, v in SONS:
        m = re.search(r"\b%s = \{ id = \"(rbxassetid://\d+)\", volume = ([\d.]+)" % n, T); o.append('\t%s = { id = "%s", volume = %s, fondu = 0 }, -- %s.wav' % (n, m.group(1) if m else "rbxassetid://0", m.group(2) if m else "%.2f" % v, w))
    return "\n".join(o)
def articulations_lua():
    Bp = axes_pivots(THETA); o = ["M.ARTICULATIONS = {"]; av = None
    for n, d in zip(ORDRE[:3], ("xAxis", "yAxis", "zAxis")): o.append('\t{ nom = "%s",%s type = "glisse", direction = Vector3.%s, pieces = {} },' % (n, ' parent = "%s",' % av if av else "", d)); av = n
    for k, n in enumerate(ORDRE[3:]):
        pi = " " + ", ".join('"%s"' % x for x in ["Handle", *sorted(FI["pieces"])]) + " " if k == 2 else ""; o.append('\t{ nom = "%s", parent = "%s", type = "pivot", axe = "Pivot", direction = %s, pieces = {%s} },' % (n, av, vec(Bp[:, k]), pi)); av = n
    return "\n".join(o + ["}"])
def points_lua():
    """le fil du tranchant, de la garde à la pointe (repère de l'outil) : là où courent les étincelles"""
    Q = S.points_pleins()["Teinte_Lame"]; u, v, w = ((Q - GARDE_M) @ BASE).T; pts = []
    for a, b in ((.22, .40), (.50, .70), (.85, 1.05), (1.15, 1.35), (1.40, 1.52)): I = np.where((u > a) & (u < b))[0]; i = I[v[I].argmin()]; pts.append(B3 @ Q[i])
    return "local FIL = { %s } -- le tranchant, du talon à la pointe (repère de l'outil)" % ", ".join(vec(p) for p in pts + [B3 @ POINTE_M])
def ecrire(D, contacts):
    T = open(os.path.join(ICI, "entete.lua"), encoding="utf-8").read().replace("--@SONS@", sons_lua()).replace("--@ARTICULATIONS@", articulations_lua()).replace("--@POINTS@", points_lua())
    o = ["M.GESTES = {"]
    for n, g in D.items(): o += geste_lua(n, g)
    open(os.path.join(ICI, "AnimsBlackthorn.lua"), "w", encoding="utf-8", newline="\n").write(T.rstrip("\n") + "\n\n" + "\n".join(o + ["}", "", "return M", ""]))
    J = json.dumps
    open(os.path.join(ICI, "contacts.json"), "w", encoding="utf-8", newline="\n").write("{\n " + ",\n ".join('"%s": %s' % (k, J(v, ensure_ascii=False)) if not isinstance(v, dict) else '"%s": {\n  ' % k + ",\n  ".join('"%s": %s' % (a, J(b, ensure_ascii=False)) for a, b in v.items()) + "\n }" for k, v in contacts.items()) + "\n}\n")

if __name__ == "__main__":
    import gestes as M, choregraphie as C                        # (le module importé, pas __main__ : une seule géométrie pour tous)
    D = C.tous(M)
    if "--axes" in sys.argv: print(M.regler_axes([g for g in D.values() if not g.coup]))
    for n, g in D.items():
        M.articuler(g); v = M.vitesses(g); i = int(v.argmax())
        print("%-20s %.2f s ; vitesse au plus %4.0f degrés/s à %.3f s ; clés : main %d, couteau %s ; pivot du milieu %.0f degrés au plus" % (n, g.duree, v[i], g.ts[i], len(g.piste if g.coup else g.droite), "+".join(str(len(c)) for c in g.pieces.values()), abs(g.val[:, 4]).max()))
    M.ecrire(D, C.contacts(M, D))
