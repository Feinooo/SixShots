"""SWITCHBACK : la chorégraphie. Tout vient du relevé de la vidéo (releve/) ; ici, seulement ce que le jeu impose ou ce que notre bras sans doigts demande :
les temps comprimés, le raccord avec le repos du jeu, la grandeur à l'écran, la place de la main. Chaque geste : f(t du jeu, s) -> (pose de la lame, L, B, glisse du couteau dans la main)."""
import json
from transposer import *
def doux(x, a=0.0, b=1.0): u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def plus_doux(x, a, b): u = min(1.0, max(0.0, (x - a) / (b - a))); return u ** 3 * (u * (6 * u - 15) + 10)
def cles(K, t):
    """valeurs adoucies entre des clés [(t, v, v, ...)]"""
    if t <= K[0][0]: return np.array(K[0][1:], float)
    for a, b in zip(K, K[1:]):
        if t <= b[0]: return np.array(a[1:]) + (np.array(b[1:]) - np.array(a[1:])) * doux(t, a[0], b[0])
    return np.array(K[-1][1:], float)
P = {n: mesures.piste(n) for n in ("sortie", "inspection", "coup1", "coup2")}
TAILLE = 0.92                                                    # grandeur à l'écran pendant les gestes, en parts de celle de la vidéo
LN = np.log(TAILLE)
def corriger(p, w, ref):
    """w x (repos du jeu - repos de la vidéo) ajouté à la pose : le mouvement de la vidéo reste entier, seul le départ ou l'arrivée glisse vers le repos du jeu"""
    x, y, s, R, L, B = p
    if w > 0: x += w * (EC0[0] - ref[0]); y += w * (EC0[1] - ref[1]); s += w * (EC0[2] - ref[2]); R = R @ expm(w * logm(ref[3].T @ EC0[3])); L -= w * ref[4]; B -= w * ref[5]
    return x, y, s + LN * (1 - w), R, max(0.0, L), max(0.0, B)
def meler(p, q, w):
    """de la pose p à la pose q (place, taille, rotation au plus court, angles)"""
    return tuple(a + (b - a) * w for a, b in zip(p[:3], q[:3])) + (mel(p[3], q[3], w), p[4] + (q[4] - p[4]) * w, p[5] + (q[5] - p[5]) * w)
RJ = (*EC0, 0.0, 0.0)                                            # le repos du jeu, dans les unités du relevé
# ---- LA MAIN. Le bout de notre bras est un bloc : placer_main.py cherche où le mettre autour du manche tenu (mains.json) pour que rien ne le traverse et que tout se lise.
_GT = np.linalg.inv(Z.ROT[:3, :3]) @ Z.bras_neufs()[0]["grip"]
_M = json.load(open(os.path.join(ICI, "mains.json"))) if os.path.exists(os.path.join(ICI, "mains.json")) and not os.environ.get("SANS_MAINS") else {}
_M = {k: np.array(v) for k, v in _M.items()}
def sortir(nom, t, p, w):
    """w : 0 = la prise du jeu (le poing sur les manches), 1 = la place cherchée"""
    g = np.array([np.interp(t, _M[nom][:, 0], _M[nom][:, i]) for i in (1, 2, 3)]) * w if nom in _M and w > 0 else np.zeros(3); return jeu(*p[:4]), p[4], p[5], g
# ---------------------------------------------------------------------- sortie : 0,85 s, prêt et au repos à 0,60 s
_K = [(0, .018), (.350, .368), (.385, .410), (.60, .8575)]        # (jeu, vidéo) : les flips à la vitesse de la vidéo ; seule la descente vers le repos est raccourcie
_x = np.linspace(0, .60, 241); _b = np.interp(_x, *np.array(_K).T); _y = _b.copy()
for _i, _t in enumerate(_x):
    _r = min(.03, max(0, _t - .33), .60 - _t)
    if _r > 0: _y[_i] = np.interp(_t + np.linspace(-_r, _r, 21), _x, _b).mean()
def tv_sortie(t): return float(np.interp(t, _x, _y))
def sortie(t):
    q = P["sortie"]; p = corriger(q.pose(tv_sortie(t)), doux(t, .395, .598), q.pose(q.t[-1])); return sortir("sortie", t, p if t < .6 else RJ, 1 - doux(t, .42, .58))
# ---------------------------------------------------------------------- inspection : 3,90 s (la vraie durée de la vidéo, arrêt compris)
D_INSP = 3.90; BAS = .885                                         # rien de ce qui se voit ne descend sous cette part de la hauteur
def _insp(t):
    q = P["inspection"]; fin = q.pose(q.t[-1]); T1 = 3.30
    if t <= T1: return corriger(q.pose(t), 1 - doux(t, 0, .13), q.pose(0))
    a = q.pose(T1 + (q.t[-1] - T1) * plus_doux(t, T1 - .25, 3.84) if t < 3.84 else q.t[-1]); b = corriger(q.pose(T1), 0, None); w = plus_doux(t, T1 - .12, 3.84)     # le couteau est ouvert : il remonte droit au repos du jeu
    x, y = (1 - w) * a[0] + w * RJ[0], (1 - w) * a[1] + w * RJ[1]; m = meler(b, RJ, plus_doux(t, T1, 3.80)); return x, y, m[2], m[3], 0.0, 0.0
def _bas(p):
    """le point le plus bas de ce qui se lit (pointe, pivots, bout du manche libre), en parts de la hauteur"""
    T = jeu(*p[:4]); M = T @ pivot((1, 0, 0), AM, p[5]); Y = []
    for X, c in ((T, Z.POINTE), (T, MIL), (M, AM + np.array([0, .05, 1.38])), (T, MIL + (Z.POINTE - MIL) * .5)): v = (X @ np.append(c, 1))[:3]; Y.append(.5 - v[1] / -v[2] * FJ)
    return max(Y)
_ti = np.linspace(0, D_INSP, 469); _ex = np.array([max(0.0, _bas(_insp(t)) - BAS) for t in _ti]); _n = 7
_ex = np.array([_ex[max(0, i - _n):i + _n + 1].max() for i in range(len(_ex))]); _ex = np.convolve(np.pad(_ex, _n, mode="edge"), np.hanning(2 * _n + 3)[1:-1] / np.hanning(2 * _n + 3).sum(), "valid")
# (le réticule : la lame y passe quatre fois, en vol, comme dans la vidéo ; elle ne s'y arrête jamais. Écarter la figure aurait changé le geste : on n'y touche pas)
def _bouge(t): p = _insp(t); return (p[0], p[1] - 720 * float(np.interp(t, _ti, _ex)) * (1 - doux(t, 3.70, 3.84)), *p[2:])
def inspection(t):
    if t >= 3.86: return sortir("inspection", t, RJ, 0)
    p = _bouge(t); return sortir("inspection", t, p, doux(t, .03, .13) * (1 - doux(t, 3.22, 3.40)))
# ---------------------------------------------------------------------- les deux coups : 0,78 s, la lame passe au centre entre 0,10 et 0,16 s
DY1, DY2 = -96, -52                                              # (px sur 720) l'élan est remonté de 13 et 7 % de la hauteur : la pointe passe au réticule (dans la vidéo, juste dessous)
def _hors(p, x, y): return (x, y, *p[2:])
def _suite(K, t):
    """poses à la suite : [(t, pose, courbe de l'arrivée)]"""
    for (a, p, _), (b, q, c) in zip(K, K[1:]):
        if t <= b: u = min(1.0, max(0.0, (t - a) / (b - a))); return meler(p, q, {"doux": u * u * (3 - 2 * u), "lin": u, "vif": 1 - (1 - u) ** 2, "lent": u * u}[c])
    return K[-1][1]
def _v(nom, tv, dy=0): p = P[nom].pose(tv); return (p[0], p[1] + dy, p[2] + LN, p[3], 0.0, 0.0)
T1, T2 = .052, .048                                              # l'armé : dans la vidéo la main saute du repos au départ de l'élan en une image
def _retour(t, a, b, n0=172):
    """la remontée au repos, relevée sur le coup 1 (images 172 à 336)"""
    u = (t - a) / (b - a); q = P["coup1"]; tv = (n0 - 31) / 400 + u * (336 - n0) / 400; p = q.pose(max(tv, q.t[np.searchsorted(q.t, .3)])); d = min(0.0, tv - .3875); w = doux(u, .25, 1); p = corriger(p, w, q.pose(q.t[-1])); return (p[0] - d * 300, p[1] - d * 2600, *p[2:4], 0.0, 0.0)
def coup1(t):
    if t <= 0 or t >= .765: p = RJ
    elif t < T1: a = _v("coup1", .0025, DY1); p = meler(RJ, a, doux(t, 0, T1)); p = (p[0], p[1] - 40 * np.sin(np.pi * t / T1), *p[2:])
    elif t < T1 + .085: tv = .0025 + (t - T1); p = _v("coup1", tv, DY1)
    elif t < .40:
        a, b = _v("coup1", .0875, DY1), _retour(.36, .36, .765); c = _v("coup1", .075, DY1); v = ((a[0] - c[0]) / .0125, (a[1] - c[1]) / .0125); h = t - T1 - .085; s = _hors(a, a[0] + v[0] * .045, a[1] + v[1] * .045 + 330)
        if h < .07: u = h / .07; p = meler(a, s, u); p = (a[0] + v[0] * min(h, .045), a[1] + v[1] * h + 330 * u * u, *p[2:])
        elif t < .36: p = meler(_hors(s, a[0] + v[0] * .045, a[1] + v[1] * .07 + 330), b, doux(t, T1 + .155, .36))
        else: p = _retour(t, .36, .765)
    else: p = _retour(t, .36, .765)
    return sortir("coup", t, p, 0)
def coup2(t):
    R0 = .50
    if t <= 0 or t >= .775: p = RJ
    elif t < T2: a = _v("coup2", .0025, DY2); p = meler(RJ, a, doux(t, 0, T2))
    elif t < T2 + .33: p = _v("coup2", .0025 + (t - T2), DY2 * (1 - doux(t, .16, .30)))
    elif t < R0: a = _v("coup2", .3325); b = _retour(R0, R0, .775); p = meler(_hors(a, a[0] - 60, a[1] + 420 * min(1, (t - T2 - .33) / .05)), b, doux(t, T2 + .38, R0))
    else: p = _retour(t, R0, .775)
    return sortir("coup", t, p, 0)
# ---------------------------------------------------------------------- les attentes : deux petites figures calmes, avec les mêmes pièces et les mêmes chocs que la vidéo
def courbe(K, t):
    """[(t, v, courbe jusqu'à la clé suivante)] : lent = part de l'arrêt (et tape), vif = lancé puis s'arrête, doux, lin"""
    if t <= K[0][0]: return float(K[0][1])
    for (a, x, c), (b, y, _) in zip(K, K[1:]):
        if t <= b: u = (t - a) / (b - a); return x + (y - x) * {"lin": u, "vif": 1 - (1 - u) ** 2, "lent": u * u}.get(c, u * u * (3 - 2 * u))
    return float(K[-1][1])
def _ecart(K, t):
    """le repos du jeu décalé : (t, px à droite, px vers le haut, ln taille, degrés dans le sens inverse des aiguilles, degrés de bascule de la face)"""
    dx, dy, ds, rz, ry = cles(K, t); return RJ[0] + dx, RJ[1] - dy, RJ[2] + ds, expm(np.radians([0, 0, rz])) @ expm(np.radians([ry, 0, 0])) @ RJ[3]
ATT_A = dict(duree=1.20, main=[(0, 0, 0, 0, 0, 0), (.24, 16, 62, .12, -17, 6), (.46, 22, 70, .13, -20, 7), (.63, 14, 56, .12, -12, 5), (.72, 12, 46, .11, -14, 4), (1.10, 0, 0, 0, 0, 0)],
             B=[(.18, 0, "vif"), (.40, 122, "lent"), (.62, 0, "vif"), (.665, 7, "lent"), (.71, 0, "lin")], L=[(.62, 0, "vif"), (.66, 3, "lent"), (.70, 0, "lin")])
ATT_B = dict(duree=1.40, main=[(0, 0, 0, 0, 0, 0), (.20, 10, 66, .12, -12, 4), (.43, 26, 84, .15, -22, 8), (.60, 34, 96, .16, -32, 10), (.86, 16, 66, .13, -12, 5), (.95, 14, 54, .12, -15, 4), (1.30, 0, 0, 0, 0, 0)],
             B=[(.16, 0, "lent"), (.42, 180, "vif"), (.455, 172, "lent"), (.49, 180, "lin"), (.56, 180, "doux"), (.86, 0, "vif"), (.90, 7, "lent"), (.94, 0, "lin")], L=[(.42, 0, "vif"), (.61, 78, "lent"), (.83, 0, "vif"), (.87, 3, "lent"), (.91, 0, "lin")])
def _attente(nom, D):
    def f(t):
        d = D["duree"]; p = _ecart(D["main"], t); return sortir(nom, t, (*p, courbe(D["L"], t), courbe(D["B"], t)), doux(t, .05, .17) * (1 - doux(t, d - .46, d - .22)))
    return f
GESTES = {"sortie": (sortie, .85, tv_sortie), "inspection": (inspection, D_INSP, lambda t: min(t, P["inspection"].t[-1])), "coup1": (coup1, .78, lambda t: max(0, t - T1)), "coup2": (coup2, .78, lambda t: max(0, t - T2) if t < .48 else .5925 + (t - .5) * 1.49), "attenteA": (_attente("attenteA", ATT_A), 1.20, None), "attenteB": (_attente("attenteB", ATT_B), 1.40, None)}
