# -*- coding: utf-8 -*-
"""Compose les toiles gravées du Sheriff « CURSED TREASURE » (exécuté par build_pirate.py dans SON espace de noms)."""
TOILES = {}
yz = lambda s, dec: MIL_CR[int(round(min(max(s, 0), 1) * 200))] + dec * (LCR[1][int(round(min(max(s, 0), 1) * 200))] - LCR[0][int(round(min(max(s, 0), 1) * 200))]).normalized()


# ------------------------------------------------------------------ CANON : (u = arc depuis le haut, y)
def toile_canon():
    T = Toile(-32.0, 32.0, -241.0, -47.0, 14)
    # sillon du filet maudit, bordé d'un trait d'or
    S = [(crom(P, 8), 2.0) for P in FILET_CANON.values()]
    D_ = T.sd_traits(S)
    T.poser(D_, or_=None, relief=-0.35, bord=0.5, noir=0.85)
    for cote in (1.0, -1.0):
        L = []
        for P in FILET_CANON.values():
            c = crom(P, 8)
            t = np.gradient(c, axis=0)
            t /= np.linalg.norm(t, axis=1)[:, None]
            L.append((c + np.stack([-t[:, 1], t[:, 0]], 1) * 1.85 * cote, 0.55))
        T.poser(T.sd_traits(L), or_=1.0, relief=0.10)
    # flancs des pans : trois vagues qui déferlent vers la bouche, de plus en plus petites
    for s in (1.0, -1.0):
        L, y = [], -63.0
        for k in range(4):
            P_, H_ = 15.6 - 1.1 * k, 5.6 - 0.35 * k
            for pts, w in vague(0, 0, P_, H_, 0.95):
                q = np.stack([s * (16.0 + 2.6 - pts[:, 1]), y - pts[:, 0]], 1)
                L.append((q, w))
            y -= P_
        T.poser(T.sd_traits(L), or_=1.0, relief=0.14, halo=0.55)
        T.poser(T.sd_traits([([(s * (16.0 + 3.35), -61.0), (s * (16.0 + 3.35), -127.0)], 0.5)]), or_=1.0, relief=0.08)
    # pan du dessus : l'échelle d'une carte marine (cases pleines et vides), une petite rose près de la carcasse
    for s in (1.0, -1.0):
        T.poser(T.sd_traits([([(s * 2.35, -62.0), (s * 2.35, -127.0)], 0.32), ([(s * 3.45, -62.0), (s * 3.45, -127.0)], 0.32)]), or_=1.0, relief=0.06)
        for k in range(13):
            if (k + (s > 0)) % 2:
                T.poser(T.sd_poly([(s * 2.35, -62 - 5 * k), (s * 3.45, -62 - 5 * k), (s * 3.45, -67 - 5 * k), (s * 2.35, -67 - 5 * k)]), or_=1.0, relief=0.06)
    # bouts des pans : double filet
    for y, w in ((-60.2, 0.7), (-127.6, 0.7)):
        T.poser(T.sd_traits([([(-32.5, y), (32.5, y)], w)]), or_=1.0, relief=0.10)
    # bouche : une couronne de vagues qui roulent autour du pavillon de tromblon
    L = []
    n = 9
    for k in range(-n, n + 1):
        for pts, w in vague(0, 0, 64.0 / n, 7.6, 1.05):
            L.append((np.stack([k * 64.0 / n + pts[:, 0], -219.6 - pts[:, 1]], 1), w))
    D_ = T.sd_traits(L)
    fil = np.abs(T.U - 0) < 99                                                       # la vague s'efface sous le filet maudit
    c = crom(FILET_CANON[1], 8)
    libre = T.sd_traits([(c, 5.0)])
    D_ = np.maximum(D_, -libre)
    T.poser(D_, or_=1.0, relief=0.16, halo=0.55)
    T.poser(np.maximum(T.sd_traits([([(-32.5, -218.4), (32.5, -218.4)], 0.6), ([(-32.5, -209.6), (32.5, -209.6)], 0.45)]), -libre), or_=1.0, relief=0.08)
    T.image("PR_G_canon")
    return T


# ------------------------------------------------------------------ CARCASSE : flanc gauche (rose des vents), flanc droit (carte), dos (tableau de poupe)
def frise(T, z0, y0, n, P0, H0, larg, sens=-1.0):
    L, y = [], y0
    for k in range(n):
        P_ = P0 * (1 - 0.06 * k)
        for pts, w in vague(0, 0, P_, H0 * (1 - 0.05 * k), larg):
            L.append((np.stack([y + sens * pts[:, 0], z0 + pts[:, 1]], 1), w))
        y += sens * P_
    T.poser(T.sd_traits(L), or_=1.0, relief=0.14, halo=0.5)


def toile_flanc_g():
    T = Toile(-62.0, 52.0, -2.0, 92.0, 14)
    c = (AXE_CHIEN.y * 1000 + 0.2, AXE_CHIEN.z * 1000 + 0.4)
    for k in range(16):                                                              # lignes de rhumb, gravées très fin
        a = math.radians(22.5 * k)
        T.poser(T.sd_traits([([(c[0] + 7 * math.sin(a), c[1] + 7 * math.cos(a)), (c[0] + (12.4 if k % 2 else 11.6) * math.sin(a), c[1] + (12.4 if k % 2 else 11.6) * math.cos(a))], [0.5, 0.15])]), or_=1.0, relief=0.08)
    ang = np.linspace(0, 2 * np.pi, 90)
    T.poser(T.sd_poly(np.stack([c[0] + 7.4 * np.cos(ang), c[1] + 7.4 * np.sin(ang)], 1)), or_=0.0, relief=-0.20, noir=0.45)
    T.poser(T.sd_traits([(np.stack([c[0] + 7.4 * np.cos(ang), c[1] + 7.4 * np.sin(ang)], 1), 0.75)]), or_=1.0, relief=0.10)
    rose_vents(T, c, 10.9, larg=0.42, relief=0.30, R2=0.66)
    frise(T, 9.4, -3.0, 4, 10.6, 5.6, 0.95)
    T.image("PR_G_flanc_g")
    return T


def toile_flanc_d():
    """la carte au trésor : une côte, des sondes, un chemin en pointillé qui mène à la croix (l'axe du chien)."""
    T = Toile(-62.0, 52.0, -2.0, 92.0, 14)
    c = np.array((AXE_CHIEN.y * 1000 + 0.2, AXE_CHIEN.z * 1000 + 0.4))
    cote_ = crom([(6.0, 60.0), (11.0, 57.5), (13.0, 52.0), (10.4, 47.0), (12.6, 41.0), (10.8, 35.0), (14.6, 30.5), (20.0, 29.6), (24.0, 25.4), (30.0, 26.6), (34.6, 23.2), (42.0, 24.0)], 10)
    for q, w in ((0.0, 0.75), (1.25, 0.32), (2.3, 0.22)):
        t = np.gradient(cote_, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        T.poser(T.sd_traits([(cote_ + np.stack([t[:, 1], -t[:, 0]], 1) * q, w)]), or_=1.0 if q == 0 else 0.55, relief=0.08)
    ch = crom([(-44.0, 13.0), (-32.0, 15.8), (-20.0, 11.6), (-8.0, 13.6), (3.0, 18.0), (12.0, 24.0), (20.0, 33.0), (28.0, 36.0), (30.4, 44.0), (25.6, 48.0), (22.6, 44.4)], 12)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ch, axis=0), axis=1))])
    for k in range(int(s[-1] / 3.0)):
        a, b = 3.0 * k, 3.0 * k + 1.7
        T.poser(T.sd_traits([([(np.interp(a, s, ch[:, 0]), np.interp(a, s, ch[:, 1])), (np.interp(b, s, ch[:, 0]), np.interp(b, s, ch[:, 1]))], 0.80)]), or_=1.0, relief=0.10)
    X_ = [([c + np.array((-4.6, -4.4)), c + np.array((0.2, 0.3)), c + np.array((4.5, 4.7))], [0.9, 1.7, 0.8]), ([c + np.array((-4.4, 4.6)), c + np.array((0.1, -0.2)), c + np.array((4.7, -4.3))], [0.8, 1.7, 0.9])]
    T.poser(T.sd_traits(X_), or_=1.0, relief=0.28, halo=0.8)
    for (a, b, k) in ((30.0, 56.0, 1.0), (22.0, 61.0, 0.8), (-36.0, 20.0, 0.0)):                                   # trois collines, deux vaguelettes
        if k:
            for i in (0, 1):
                T.poser(T.sd_traits([(crom([(a + 3.4 * i - 2.4 * k, b), (a + 3.4 * i, b + 3.4 * k), (a + 3.4 * i + 2.4 * k, b)], 6), 0.5)]), or_=1.0, relief=0.08)
    rose_vents(T, (-52.5, 57.0), 6.2, larg=0.34, relief=0.20, R2=0.62)
    T.image("PR_G_flanc_d")
    return T


CRANE_TAB = (0.0, 26.4, 4.8)                                                         # centre (x, z), mm par unité


def toile_tableau():
    T = Toile(-22.0, 22.0, 10.0, 92.0, 16)
    # figure de poupe : un crâne d'or en bas-relief entre deux vagues
    cx, cz, k = CRANE_TAB
    X, Y = np.broadcast_arrays((T.U - cx) / k, (T.V - cz) / k)
    h, noir, d = crane(X, Y)
    for s in (1.0, -1.0):
        L = []
        for a0, P_, H_ in ((6.2, 8.4, 8.6),):
            for pts, w in vague(0, 0, P_, H_, 1.0, ecume=True):
                L.append((np.stack([s * (a0 + pts[:, 0] * 0.95), cz - 5.4 + pts[:, 1]], 1), w))
        T.poser(T.sd_traits(L), or_=1.0, relief=0.16, halo=0.5)
    T.poser((d * k).astype(np.float32), or_=1.0, relief=0.10, halo=0.95)
    T.h += (h * 1.05).astype(np.float32)
    T.noir = np.maximum(T.noir, noir.astype(np.float32))
    T.image("PR_G_tableau", 1.6)
    return T


# ------------------------------------------------------------------ BARILLET : (arc, y)
def toile_barillet():
    m = math.pi * R_BAR
    T = Toile(-m, m, -44.0, 7.0, 12)
    for y, w in ((1.2, 0.7), (-2.2, 0.45), (-40.4, 0.8)):
        T.poser(T.sd_traits([([(-m - 1, y), (m + 1, y)], w)]), or_=1.0, relief=0.10)
    L = []
    for k in range(-36, 37):                                                          # torsade entre les deux filets de l'arrière
        u = k * 2 * m / 72
        L.append(([(u - 0.6, -1.7), (u + 0.6, 0.7)], [0.7, 0.7]))
    T.poser(T.sd_traits(L), or_=1.0, relief=0.16)
    p = 2 * m / 6
    for k in range(-3, 4):
        for s in (1, -1):                                                              # devant chaque doublon : deux vagues adossées
            for pts, w in vague(0, 0, 5.6, 6.6, 0.85, ecume=False):
                T.poser(T.sd_traits([(np.stack([k * p + s * (0.5 + pts[:, 0]), -38.6 + pts[:, 1]], 1), w)]), or_=1.0, relief=0.12, halo=0.4)
    T.image("PR_G_barillet")
    return T


# ------------------------------------------------------------------ CROSSE : (y, z), la même toile des deux côtés
def feuille(o, a, L, w, courbe=0.0):
    """feuille d'acanthe simplifiée : une goutte courbée qui part du point o dans la direction a (radians)."""
    t = np.linspace(0, 1, 12)
    b = a + courbe * t
    p = np.stack([np.cos(b), np.sin(b)], 1) * (L / 11)
    pts = np.asarray(o, float) + np.concatenate([[[0, 0]], np.cumsum(p[1:], axis=0)])
    return pts, 0.35 + w * np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 1.1


RIN_S = float(os.environ.get("PR_RIN", "1"))


def toile_crosse():
    T = Toile(4.0, 100.0, -112.0, 26.0, 12)
    P = lambda s, d_: tuple(yz(s, d_))
    ond = lambda s: 1.6 * RIN_S + 4.2 * math.sin(2 * math.pi * (s - 0.02) / 0.34)
    base = [P(s, ond(s) * (0.6 if s < 0.05 else 1.0 if s < 0.52 else 0.45)) for s in (0.055, 0.10, 0.14, 0.18, 0.22, 0.26, 0.30, 0.34, 0.38, 0.42, 0.46, 0.50, 0.54, 0.585)]
    CR = [(0.10, -1, 1.0, 5.4), (0.40, 1, 1.0, 5.6), (0.70, -1, 1.0, 4.8)]
    L, pts = rinceau(base, 1.9, CR, 0.75)
    T.poser(T.sd_traits(L), or_=1.0, relief=0.16, halo=0.6)
    tige = np.asarray(L[0][0])
    F = []
    n = len(tige)
    for p, cote, l, w, cb in ((0.17, 1, 7.0, 2.0, 0.9), (0.30, -1, 5.0, 1.5, 0.8), (0.45, -1, 7.4, 2.0, 0.9), (0.58, 1, 5.0, 1.5, 0.8), (0.75, 1, 6.6, 1.9, 0.9), (0.86, -1, 5.4, 1.5, 0.8), (0.90, 1, 4.6, 1.3, 0.8)):
        i = int(p * (n - 1))
        t = tige[min(i + 2, n - 1)] - tige[max(i - 2, 0)]
        a = math.atan2(t[1], t[0])
        F.append(feuille(tige[i], a + cote * 0.75, l, w, -cote * cb))
    for (pts_, _), (c, r) in zip(L[1:], pts):                                           # une feuille au dos de chaque enroulement
        q = pts_[len(pts_) // 2]
        F.append(feuille(q, math.atan2(*(q - c)[::-1]) + 0.9, 3.8, 1.3, 0.9))
    T.poser(T.sd_traits(F), or_=1.0, relief=0.20, bord=0.7, halo=0.5)
    for c, r in pts:
        a = np.linspace(0, 2 * np.pi, 20)
        T.poser(T.sd_poly(np.stack([c[0] + 1.25 * np.cos(a), c[1] + 1.25 * np.sin(a)], 1)), or_=1.0, relief=0.24)
    T.image("PR_G_crosse")
    return T


# ------------------------------------------------------------------ CALOTTE : crâne ciselé (gros relief dans le maillage, le reste dans la normale)
CAL_K, CAL_A = 11.6, 3.6                                                             # mm par unité, relief en mm


def flouter(a, s):
    n = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda x: np.convolve(np.pad(x, n, mode="edge"), k, "valid"), 0, a)
    return np.apply_along_axis(lambda x: np.convolve(np.pad(x, n, mode="edge"), k, "valid"), 1, a)


def toile_calotte():
    T = Toile(-20.0, 20.0, -21.0, 21.0, 14)
    X, Y = np.broadcast_arrays(T.U / CAL_K, T.V / CAL_K - 0.02)
    h, noir, d = crane(X, Y)
    plein = h * CAL_A
    # fond : rayons creusés, comme une coquille, et un cordon perlé au bord
    r, a = np.hypot(T.U / CAL_RU, T.V / CAL_RV), np.arctan2(T.U, T.V)
    ray = 0.5 + 0.5 * np.cos(a * 22)
    plein = plein + np.where(d > 0, 0.50 * ray * _doux(r, 0.55, 0.85) * _doux(d, 0.0, 0.10), 0.0)
    T.noir = np.maximum(noir, 0.75 * np.exp(-((d - 0.02) / 0.055) ** 2) * (d > -0.01)).astype(np.float32)
    T.noir = np.maximum(T.noir, (0.40 * (1 - ray) * (d > 0) * _doux(r, 0.55, 0.85)).astype(np.float32))
    bas = flouter(plein.astype(np.float32), 0.85 * T.res)
    T.bas = bas
    T.h = (plein - bas).astype(np.float32)
    T.or_ = np.clip(0.9 * _doux(h, 0.75, 1.15), 0, 1).astype(np.float32)                # arêtes claires
    T.image("PR_G_calotte", 2.6)
    return T


def cal_relief(pu, pv):
    """gros relief (mm) lu dans la toile lissée."""
    T = TOILES["calotte"]
    x, y = (pu - T.u0) * T.res - 0.5, (pv - T.v0) * T.res - 0.5
    i, j = int(min(max(x, 0), T.nu - 2)), int(min(max(y, 0), T.nv - 2))
    a, b = min(max(x - i, 0), 1), min(max(y - j, 0), 1)
    q = T.bas
    return float((q[j, i] * (1 - a) + q[j, i + 1] * a) * (1 - b) + (q[j + 1, i] * (1 - a) + q[j + 1, i + 1] * a) * b)


TOILES["rose"] = piece_or("PR_G_rose", "rose", 3)
TOILES["crane"] = piece_or("PR_G_crane", "crane", 8)
TOILES["canon"] = toile_canon()
TOILES["flanc_g"] = toile_flanc_g()
TOILES["flanc_d"] = toile_flanc_d()
TOILES["tableau"] = toile_tableau()
TOILES["barillet"] = toile_barillet()
TOILES["crosse"] = toile_crosse()
TOILES["calotte"] = toile_calotte()
print("gravures (%.1f s)" % (time.time() - T0))
if os.environ.get("PR_VOIR_TOILES"):                                                  # contrôle visuel : or + relief en gris
    for _n, _T in TOILES.items():
        _im = bpy.data.images.new("voir", _T.nu, _T.nv, alpha=False)
        _px = np.ones((_T.nv, _T.nu, 4), np.float32)
        _s = np.clip(0.35 + 0.30 * _T.h / _T.H + (np.gradient(_T.h, axis=0) * -2.0 if _T.nu < 4000 else 0), 0, 1)
        for _c, _k in enumerate(((0.95, 0.72, 0.30), (0.42, 0.40, 0.42))[0]):
            _px[..., _c] = np.clip(_s * ((1 - _T.or_) * 0.8 + _T.or_ * _k * 1.9) * (1 - 0.85 * _T.noir), 0, 1)
        _im.pixels.foreach_set(_px.ravel())
        _im.filepath_raw, _im.file_format = os.path.join(os.environ["PR_VOIR_TOILES"], "toile_%s.png" % _n), "PNG"
        _im.save()
        bpy.data.images.remove(_im)
