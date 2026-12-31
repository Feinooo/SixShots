"""
SIX SHOTS, karambit (BigCatch, affiché « BIG CATCH ») : LE COMPOSITEUR des gestes.
Écrit AnimsBigCatch.lua et contacts.json (ce dossier). On change un geste dans choregraphie.py, on relance ici, puis simuler.py pour regarder.
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I gestes.py

Quatre idées, dans tout le fichier :
  1. LE TOUR EST UN VRAI PENDULE LOURD (lancer) : la gravité le retient quand la lame monte, le tire quand elle tombe ; le poignet le relance ;
     on ne choisit que les arrêts, la vitesse entre les deux est calculée. Jamais une hélice.
  2. L'ANNEAU EST VISSÉ AU POING. La main tourne avec l'avant-bras (dont le coude est fixe) : dans le repère du bras, l'anneau ne bouge
     plus tant que le couteau est « sur le doigt ». Il n'y a que trois mouvements : Doigt (il sort de la paume), Bascule (il se couche), Tour.
  3. LA MAIN ENCAISSE : force = masse x accélération du centre de masse, sur une main tenue par un ressort (mou pendant les tours : elle
     tourne à l'opposé de la lame ; ferme quand elle referme la paume).
  4. LA PLACE DE LA MAIN EST CALCULÉE (placer) : le chemin le plus doux qui garde tout le couteau entre le réticule et la barre d'XP.
Angles : + = sens inverse des aiguilles d'une montre à l'écran (la lame, à gauche, descend). T = 0 : dans la main, prêt à frapper.
"""
import json, math, os, re, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np

# ---------------------------------------------------------------------- les profils (mêmes outils que le papillon)
def mvt(t0, v0, t1, v1, acc=0.35, fre=0.0):
    """de v0 à v1 : accélère sur la part acc du temps, vole, freine sur la part fre. acc = 0 : il est déjà lancé ; fre = 0 : choc"""
    T, D = t1 - t0, v1 - v0; v = D / (T * (1 - acc / 2 - fre / 2)); k = []
    if acc > 0: k.append((t0, v0, "lent"))
    if acc + fre < 0.999: k.append((t0 + acc * T, v0 + v * acc * T / 2, "lin"))
    if fre > 0: k.append((t1 - fre * T, v1 - v * fre * T / 2, "vif"))
    return k + [(t1, v1, "lin")]
def rebond(t, v, amp, duree, n=1, perte=0.3):
    """petits dépassements après un arrêt : amp = degrés, signé"""
    k = []
    for _ in range(n):
        k += [(t, v, "vif"), (t + duree / 2, v + amp, "doux")]; t += duree; amp *= perte; duree *= math.sqrt(perte)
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

# ---------------------------------------------------------------------- 1. le pendule lourd
PENDU = 30.2                                                    # T où la lame pend droit sous l'anneau (centre de masse mesuré sur les contours)
def lancer(t0, T0, t1, T1, v0=None, g=70.0, frein=0.6, couple=None):
    """T de t0 à t1 : T'' = -g sin(T - PENDU) - frein T' + couple. L'inconnue, trouvée par essais, est la vitesse de départ (v0=None)
    ou la force du poignet (v0 donné, couple = [(t, force relative)...]). g : 1/s², la lourdeur. Rend des clés "lin" serrées."""
    h = 1 / 2400; n = int(round((t1 - t0) / h)); ts = t0 + np.arange(n + 1) * h; s = np.sign(T1 - T0) or 1
    u = np.interp(ts, [c[0] for c in couple], [c[1] for c in couple]) if couple else np.zeros(n + 1)
    def essai(x):
        a, w = math.radians(T0 - PENDU), (x if v0 is None else math.radians(v0)); f = 0.0 if v0 is None else x; A = np.empty(n + 1)
        for i in range(n + 1):
            A[i] = a; w += (-g * math.sin(a) - frein * w + f * u[i] * s) * h; a += w * h
        return np.degrees(A) + PENDU
    lo, hi = (0.0, 40.0 * s) if v0 is None else (-50.0, 900.0)
    for _ in range(46):
        m = (lo + hi) / 2
        if (essai(m)[-1] - T1) * s < 0: lo = m
        else: hi = m
    A = essai((lo + hi) / 2); assert abs(A[-1] - T1) < 0.5, ("arrêt impossible", A[-1], T1)
    A += (T1 - A[-1]) * (np.arange(n + 1) / n) ** 2
    return reduire(ts, A)
def reduire(ts, A, tol=0.22, pas=1 / 90):
    """le moins de clés droites possible (écart sous tol degré)"""
    garde = [0]; i = 0; n = len(ts) - 1; dt = ts[1] - ts[0]; q = max(1, int(round(pas / dt / 4)))
    while i < n:
        j = min(n, i + int(round(pas / dt)))
        while j < n:
            k = min(n, j + q); m = np.arange(i, k + 1); e = abs(A[i] + (A[k] - A[i]) * (m - i) / (k - i) - A[i:k + 1]).max()
            if e > tol: break
            j = k
        if n - j < pas / dt / 2: j = n
        garde.append(j); i = j
    return [(float(ts[i]), float(A[i]), "lin") for i in garde]

# ---------------------------------------------------------------------- la géométrie (repère caméra du jeu, voir simuler.py)
def geometrie():
    global S, X, R0, ANNEAU0, BRAS, B0, E0, COUDE, PRISE, AXES, PIECES, POINTS, CM, GIR
    import importlib.util as iu
    sp = iu.spec_from_file_location("simuler", os.path.join(ICI, "simuler.py")); S = iu.module_from_spec(sp); sys.modules["simuler"] = S; sp.loader.exec_module(S)
    R0 = S.ROT[:3, :3]; X = R0[:, 0]; ANNEAU0 = R0 @ S.attributs()["AxeTour"]
    BRAS = S.bras_neufs()[0]; B0 = S.cadreBras(S.MAIN, BRAS, 1, 1, 0); E0, COUDE, PRISE = S.unit(BRAS["vers"]), BRAS["coude"], BRAS["grip"]
    # LES TROIS MOUVEMENTS, écrits dans le repère du bloc du bras (x : à droite vu du poing, y : dessus, z : vers le coude) :
    # l'anneau glisse de sa place au repos jusqu'à l'arête haut gauche du bout du poing, et le plat se couche vers le dessus de la main
    bloc = lambda v: B0[:3, :3] @ np.array(v, float)
    dep = bloc(DOIGT) ; n = S.unit(bloc(PLAT)); n = n if n @ X > 0 else -n
    ax = np.cross(X, n); AXES = dict(doigt=R0.T @ S.unit(dep), bascule=R0.T @ S.unit(ax)); AXES["doigt_max"] = float(np.linalg.norm(dep)); AXES["bascule_max"] = math.degrees(math.atan2(np.linalg.norm(ax), X @ n))
    c = S.pieces_contours(); POINTS = np.concatenate([np.column_stack([np.full(len(k), x), k]) for L in c.values() for b, x0, x1 in L for k in [serrer(np.array(b[0]))] for x in (x0, x1)])
    if os.path.exists(S.POINTS): POINTS = np.concatenate([np.array(v) for v in json.load(open(S.POINTS, encoding="utf-8")).values()])   # (le vrai modèle)
    POINTS = (R0 @ S.B2T[:3, :3] @ POINTS.T).T; CM = R0 @ S.B2T[:3, :3] @ np.array([0, ANNEAU_CM[0], ANNEAU_CM[1]])
DOIGT = (-0.52, 0.41, 0.20)                                     # glissement de l'anneau, repos -> doigt (repère du bloc)
PLAT = (-0.60, 0.80, 0.0)                                       # normale du plat pendant les tours (repère du bloc)
ANNEAU_CM = (-0.30 - 0.438, -0.86 + 0.753)                      # centre de masse (y, z du modèle)
def serrer(p, n=26):
    p = np.vstack([p, p[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, L[-1], n + 1)[:-1]
    return np.column_stack([np.interp(u, L, p[:, k]) for k in (0, 1)])
def entre(a, b):
    ax = np.cross(a, b); s = np.linalg.norm(ax)
    return np.eye(3) if s < 1e-9 else S.axe_angle(ax / s, math.atan2(s, a @ b))[:3, :3]
def rigide(p):
    """rotation de la main quand elle est à p : elle suit l'avant-bras, dont le coude ne bouge pas"""
    Q = np.eye(3)
    for _ in range(5): Q = entre(E0, S.unit(COUDE - (S.MAIN[:3, 3] + p + Q @ PRISE)))
    return Q
def euler(M):
    """rx, ry, rz de CFrame.Angles (Rx Ry Rz)"""
    ry = math.asin(max(-1, min(1, M[0, 2]))); return np.array([math.atan2(-M[1, 2], M[2, 2]), ry, math.atan2(-M[0, 1], M[0, 0])])

class Geste:
    """T, D, B : clés du tour (degrés), du doigt (0 dans la paume, 1 sur le doigt) et de la bascule (0 à 1). poignet : petites rotations de la
    main, radians. envie : où la main voudrait être (studs) ; sa vraie place est calculée. dur : fermeté de la main (hertz) au fil du temps."""
    def __init__(self, duree, T=None, D=None, B=None, envie=None, poignet=None, dur=None, libre=None, sons=None, contacts=None, fichiers=(), gauche=None, reaction=1.0, note="", flip=None, roule=None, fixe=False, pose=None, souplesse=300.0):
        z = [(0, 0)]; self.duree = duree; self.T, self.D = (piste(*(k or z)) for k in (T, D)); self.B = piste(*B) if B else self.D
        self.envie = envie or [(0, 0, 0, 0), (duree, 0, 0, 0)]; self.poignet = poignet or [(0, 0, 0, 0), (duree, 0, 0, 0)]; self.dur = dur or [(0, 5.0)]
        self.libre, self.fixe = libre or [(0, 0.0), (duree, 0.0)], fixe; self.sons, self.contacts, self.fichiers, self.gauche, self.reaction, self.note = sons or [], contacts or [], fichiers, gauche, reaction, note
        self.pose, self.souplesse = pose or duree, souplesse              # pose : la main est à sa place à cet instant
        self.flip, self.roule = piste(*flip) if flip else None, piste(*roule) if roule else None
    def pieces(self): return dict(Doigt=[(a, b * AXES["doigt_max"], *c) for a, b, *c in self.D], Bascule=[(a, b * AXES["bascule_max"], *c) for a, b, *c in self.B], Tour=self.T)
    def cadre(self, t):
        """le couteau dans la main (repère de la main) : rotation, translation"""
        d, b, T = val(self.D, t) * AXES["doigt_max"], val(self.B, t) * AXES["bascule_max"], val(self.T, t)
        R = S.axe_angle(R0 @ AXES["bascule"], math.radians(b))[:3, :3] @ S.axe_angle(X, math.radians(T))[:3, :3]
        return R, ANNEAU0 + R0 @ AXES["doigt"] * d - R @ ANNEAU0
    def cuire(self, nom=""):
        """la piste « droite » de la main"""
        h = 1 / 960; n = int(round(self.duree / h)); ts = np.arange(n + 1) * h; K = [self.cadre(t) for t in ts]
        env = np.array([souple(self.envie, t) for t in ts]); poi = np.array([souple(self.poignet, t) for t in ts])
        Rp = [S.Angles(*q)[:3, :3] for q in poi]; dur = np.array([val(self.dur if len(self.dur[0]) > 2 else [(*c, "doux") for c in self.dur], t) for t in ts])
        base = env
        for tour in range(3):
            Q = [rigide(base[i]) @ Rp[i] if i % 8 == 0 else None for i in range(n + 1)]
            Q = [Q[i // 8 * 8] if q is None else q for i, q in enumerate(Q)]
            # ce que la masse fait subir à la main
            cm = np.array([b + q @ (r @ CM + p) for b, q, (r, p) in zip(base, Q, K)]); L = np.array([q @ (r @ (CM - ANNEAU0)) for q, (r, p) in zip(Q, K)])
            acc = np.gradient(np.gradient(cm, h, axis=0), h, axis=0); F = -MASSE * acc
            tau = np.zeros(n + 1); w = np.gradient(np.array([math.radians(val(self.T, t)) for t in ts]), h); tau = -INERTIE * np.gradient(w, h)
            x = np.zeros(3); v = np.zeros(3); r = q = 0.0; Xr, Rr = [], []
            for i in range(n + 1):
                fin = 1 - S.doux(S.borne((ts[i] - self.pose + 0.14) / 0.14, 0, 1)); f = 2 * math.pi * dur[i]
                Xr.append(x * fin); Rr.append(r * fin)
                v += (F[i] / MAIN_KG - f * f * x - 2 * 0.42 * f * v) * h; x = x + v * h
                q += (tau[i] / MAIN_I - (1.25 * f) ** 2 * r - 2 * 0.45 * 1.25 * f * q) * h; r += q * h
            Xr, Rr = np.array(Xr) * self.reaction, np.array(Rr) * self.reaction
            if self.fixe: total = base + Xr; break
            total = placer(self, ts, env, Xr, Q, K); base = total - Xr
        Rf = [rigide(total[i]) @ Rp[i] @ S.axe_angle((0, 0, 1), Rr[i])[:3, :3] for i in range(0, n + 1, 16)]
        self.trace = (ts, total, Xr, Rr); self.K = K
        E = np.array([euler(m) for m in Rf]); E = np.unwrap(E, axis=0); out = [(ts[i] / self.duree, *total[i], *E[i // 16]) for i in range(0, n + 1, 16)]
        out[-1] = (1.0, *([0.0] * 6)) if np.allclose(out[-1][1:], 0, atol=2e-3) else out[-1]
        print("  %-14s main : réaction %.2f stud, %.0f degrés ; chemin x %.2f à %.2f, y %.2f à %.2f ; hors cadre de %.2f stud" % (nom, np.linalg.norm(Xr, axis=1).max(), math.degrees(abs(Rr).max()), total[:, 0].min(), total[:, 0].max(), total[:, 1].min(), total[:, 1].max(), getattr(self, 'manque', 0)))
        return out
MASSE, INERTIE, MAIN_KG, MAIN_I = 1.0, 1.24, 9.0, 42.0          # couteau 1 ; la main (et l'avant-bras) 9 fois plus lourde
# ---------------------------------------------------------------------- 4. la place de la main
BAS, CERCLE, VUE = 684.0, 92.0, 764.0                           # au-dessus de la barre d'XP (690 sur 764) ; loin du réticule (pixels d'un écran de 764)
def placer(g, ts, env, Xr, Q, K, pas=16):
    """le chemin le plus doux (accélération) près de `envie` qui garde le couteau dans le cadre (libre = 1 : cadre ignoré, entrée par le bas).
    Contraintes actives : au point le plus bas, rester au-dessus de BAS ; au point le plus proche du réticule, rester à CERCLE."""
    I = np.arange(0, len(ts), pas); n = len(I); f = VUE / 2 / math.tan(math.radians(40)); M = S.MAIN[:3, 3]
    P = [M + (Q[i] @ (K[i][0] @ POINTS.T + K[i][1][:, None])).T + Xr[i] for i in I]; lib = np.array([souple(g.libre, ts[i])[0] for i in I])
    D2 = np.zeros((n, n))
    for k in range(1, n - 1): D2[k, k-1:k+2] = (1, -2, 1)
    A = g.souplesse * D2.T @ D2 + np.eye(n); fixe = np.zeros(n); fixe[ts[I] >= g.pose - 0.012] = 1e6; fixe[:2] = 0 if lib[0] > 0 else 1e6; A += np.diag(fixe)
    e = env[I].copy(); p = e.copy(); AA = np.zeros((2 * n, 2 * n)); AA[:n, :n] = AA[n:, n:] = A; actif = np.zeros((2, n), bool)
    for tour in range(40):
        F = np.stack([A @ (p[:, 0] - e[:, 0]), A @ (p[:, 1] - e[:, 1])], 1); H = AA.copy(); d = np.r_[A @ e[:, 0], A @ e[:, 1]]; W = 1e5; pire = 0
        for k in range(n):
            if lib[k] >= 0.99: continue
            q = P[k] + p[k]; z = -q[:, 2]; sx, sy = q[:, 0] / z * f, -q[:, 1] / z * f
            # réticule : on pousse tout le couteau dans la direction réticule -> anneau, jusqu'à ce que plus rien ne soit dans le cercle ni derrière lui
            j = sy.argmax(); a = M + Q[I[k]] @ (K[I[k]][0] @ ANNEAU0 + K[I[k]][1]) + Xr[I[k]] + p[k]; v = np.array([a[0], -a[1]]); v = v / np.linalg.norm(v)
            R = CERCLE * (1 - lib[k]); long, trav = sx * v[0] + sy * v[1], sx * v[1] - sy * v[0]; dans = abs(trav) < R; pousse = np.where(dans, np.sqrt(np.maximum(R * R - trav ** 2, 0)) - long, -99); i = pousse.argmax()
            for c, (u, manque) in enumerate((((0, 1), (sy[j] - (BAS + 400 * lib[k] - VUE / 2)) * z[j] / f), ((v[0], -v[1]), pousse[i] * z[i] / f))):
                u = np.array(u); actif[c, k] = manque > 0 or (actif[c, k] and F[k] @ u > 0); pire = max(pire, manque)
                if actif[c, k]:
                    but = u @ p[k, :2] + manque
                    for x in (0, 1):
                        d[k + x * n] += W * u[x] * but
                        for y in (0, 1): H[k + x * n, k + y * n] += W * u[x] * u[y]
        nv = np.linalg.solve(H, d); p[:, 0] += 0.7 * (nv[:n] - p[:, 0]); p[:, 1] += 0.7 * (nv[n:] - p[:, 1])
    g.manque = pire
    return np.column_stack([lisse(ts, ts[I], p[:, k]) for k in range(3)]) + Xr
def lisse(x, xs, ys):
    """interpolation cubique (Catmull-Rom) d'une suite régulière"""
    h = xs[1] - xs[0]; u = np.clip((x - xs[0]) / h, 0, len(xs) - 1 - 1e-9); i = u.astype(int); u = u - i; g = lambda k: ys[np.clip(k, 0, len(ys) - 1)]
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)

# ====================================================================== l'écriture du .lua
def nb(x, d=3):
    s = ("%.*f" % (d, x)).rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def cles_lua(k, duree, d=1):
    return "{ " + ", ".join("{ %s, %s%s }" % (nb(c[0] / duree, 4), nb(c[1], 2), "" if i == len(k) - 1 else ', "%s"' % c[2]) for i, c in enumerate(k)) + " }"
def pieces_lua(g, duree): return ["\t\t\t%s = %s," % (n, cles_lua(k, duree)) for n, k in g.pieces().items() if len(k) > 1]
def geste_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom, "\t\tduree = %s," % nb(g.duree)]
    if g.sons: o.append("\t\tsons = { " + ", ".join('{ %s, "%s" }' % (nb(t), s) for t, s in g.sons) + " },")
    o += ["\t\tpieces = {"] + pieces_lua(g, g.duree) + ["\t\t},", "\t\tdroite = {"]
    o += ["\t\t\t{ " + ", ".join(nb(v, 4 if i == 0 else 3) for i, v in enumerate(l)) + " }," for l in g.cuire(nom)] + ["\t\t},"]
    if g.gauche:
        o += ["\t\tgauche = {"] + ["\t\t\t{ " + ", ".join('"%s"' % v if isinstance(v, str) else nb(v) for v in l) + " }," for l in g.gauche] + ["\t\t},"]
    return o + ["\t},"]
def coup_lua(nom, g):
    o = ["\t-- " + l for l in g.note.strip().splitlines()] + ["\t%s = {" % nom]
    if g.sons: o.append("\t\tsons = { " + ", ".join('{ %s, "%s", 1, 1 }' % (nb(t), s) for t, s in g.sons) + " },")
    if g.flip: o.append("\t\tflip = %s," % cles_lua(g.flip, 1.0))
    if g.roule: o.append("\t\troule = %s," % cles_lua(g.roule, 1.0))
    return o + ["\t\tpieces = {"] + pieces_lua(g, 1.0) + ["\t\t},", "\t},"]
def noms_pieces():
    """toutes les pièces du couteau : celles du FBX (fiche.json : groupes), sinon celles des contours"""
    if os.path.exists(S.FICHE):
        g = json.load(open(S.FICHE, encoding="utf-8")).get("groupes", {})
        if g: return sorted({n for l in g.values() for n in l})
    return list(S.pieces_contours())
def vec(v): return "Vector3.new(%s)" % ", ".join(nb(x, 5) for x in v)

if __name__ == "__main__":
    import gestes, choregraphie                                 # (le module importé, pas __main__ : une seule géométrie pour tous)
    gestes.geometrie(); choregraphie.ecrire(gestes, sys.argv[1:])
