# -*- coding: utf-8 -*-
"""Toutes les formes du Sheriff « CURSED TREASURE » (exécuté par build_pirate.py dans SON espace de noms). Cotes en mm."""
CA = (0.0, ZC)

# =================================================================== 1) CARCASSE : sculpture par champ de distance
PROFIL_AVANT = [(48.2, 16.0), (47.0, 9.0), (40.0, 1.0), (28.0, -3.0), (14.0, -1.4), (6.0, 2.2), (-6.0, 4.4), (-22.0, 5.8), (-36.0, 7.2), (-45.0, 10.4), (-50.6, 16.4), (-54.6, 24.4), (-57.6, 34.0),
                (-58.4, 52.0), (-58.4, 72.6), (-54.0, 73.0), (-46.0, 73.5), (-32.0, 74.4), (-16.0, 75.8), (-5.0, 78.2), (3.0, 80.4), (10.0, 81.4)]
PAS_SDF = float(os.environ.get("PR_PAS", "0.45"))
TRI_CARCASSE = int(os.environ.get("PR_TRI_CARCASSE", "2700"))
W_AVANT = table([(-70, 12.4), (-58, 12.4), (-49, 12.3), (-44, 11.4), (-39, 9.6), (-34, 8.6), (-20, 8.2), (-4, 8.6), (6, 10.0), (14, 11.6), (30, 14.0), (50, 15.0)])


def _larg_avant():
    """demi-largeur de la carcasse au ras du cordon, selon la hauteur : fût en bas, canon rond en haut."""
    g = coupe_fut(-57.4, 0.0, nb=12)
    fz, fx_ = [z for x, z, _ in reversed(g)], [x for x, z, _ in reversed(g)]
    zs = np.linspace(26.0, 76.0, 101)
    out = []
    for z in zs:
        f = float(np.interp(z, fz, fx_)) if fz[0] <= z <= fz[-1] else 0.0
        bas = max(0.0, 41.0 - z) * 2.0                                    # sous la quille, le profil suffit
        out.append(max(f, bas) + 0.1 if z < Z_LISSE else 40.0)            # au-dessus de la lisse : la section en stade s'en charge
    return lambda Z: np.interp(Z, zs, out)


LARG_AV = _larg_avant()


def dist_dos(Y, Z):
    """(profondeur sous le dos, v le long du dos), dans le plan (y, z) ; le dos est prolongé aux deux bouts."""
    y, z = np.broadcast_arrays(Y[0], Z[0])
    t0, t1 = _dos[0] - _dos[1], _dos[-1] - _dos[-2]
    P = np.concatenate([[_dos[0] + t0 / np.linalg.norm(t0) * 25], _dos[::2], [_dos[-1] + t1 / np.linalg.norm(t1) * 25]])
    L = np.concatenate([[-25.0], _ldos[::2], [_ldos[-1] + 25.0]])
    best, s, v = np.full(y.shape, 1e9), np.zeros(y.shape), np.zeros(y.shape)
    for a, b, la, lb in zip(P, P[1:], L, L[1:]):
        e = b - a
        t = np.clip(((y - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1)
        dy, dz = y - a[0] - e[0] * t, z - a[1] - e[1] * t
        d = dy * dy + dz * dz
        n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        m = d < best
        best = np.where(m, d, best)
        s = np.where(m, -np.sign(dy * n[0] + dz * n[1]) * np.sqrt(d), s)
        v = np.where(m, la + (lb - la) * t, v)
    return s[None].astype(np.float32), v[None].astype(np.float32)


NEZ = [(14.2, 59.2), (14.2, 64.4), (18.6, 65.4), (24.0, 61.6), (23.6, 54.6), (18.6, 55.4)]       # percuteur (y, z)
NEZ_LARGE = [(13.0, 57.8), (13.0, 65.6), (18.8, 66.8), (25.6, 62.4), (25.2, 53.2), (18.0, 54.0)]


def balayage_chien(Y, Z, x=None):
    """union de tout ce que le chien occupe de l'abattu à l'armé (24 deg + marge)."""
    ya, za = AXE_CHIEN.y * 1000, AXE_CHIEN.z * 1000
    formes = [contour(CHIEN, 1.0), contour(ERGOT, 0.9), rect_tete(-6.0, 7.6, -2.6, 12.0, 0.6), NEZ_LARGE]
    out = None
    for k in range(15):
        an = math.radians(30.5) * k / 14
        c, s = math.cos(an), math.sin(an)
        for F_ in formes:
            q = dist_poly([(ya + c * (y - ya) + s * (z - za), za - s * (y - ya) + c * (z - za)) for y, z in F_], Y, Z)
            out = q if out is None else np.minimum(out, q)
    return out


def champ_carcasse():
    lo, hi = (0.0, -66.0, -9.0), (20.0, 54.0, 86.0)
    X, Y, Z = axes_grille(lo, hi, PAS_SDF)
    prof = dist_poly([tuple(p) for p in np.concatenate([_dos, np.array(PROFIL_AVANT)[1:]])], Y, Z)
    s, v = dist_dos(Y, Z)
    Wf = W_AVANT(Y).astype(np.float32) - 1.6 * rampe_np(Z, 66.0, 74.0) * rampe_np(Y, -44.0, -30.0) * rampe_np(Y, 14.0, 2.0)
    Wb = _wv(v).astype(np.float32)
    k = rampe_np(s, 9.0, 27.0)
    W = Wb * (1 - k) + Wf * k
    # dos : grand arrondi super-elliptique (la poupe) ; ailleurs, arêtes adoucies
    a, b = np.maximum(X / W, 0), np.clip(1.0 - s / PROF_COIN, 0.0, 3.0)
    kk = (a ** EX_COIN + b ** EX_COIN) ** (1 / EX_COIN) + 1e-6
    gx, gs = (a / kk) ** (EX_COIN - 1) / W, (b / kk) ** (EX_COIN - 1) / PROF_COIN
    d_dos = (kk - 1.0) / np.sqrt(gx ** 2 + gs ** 2 + 1e-9)
    d = smax(prof, X - W, 3.4)
    d = np.where(s < 40, np.maximum(d, d_dos), d)
    # bouclier de recul : un galbe derrière le barillet
    d = smin(d, dist_ellipsoide((X - 7.0, Y - 13.6, Z - 41.0), (6.4, 5.4, 17.5)), 3.0)
    # logement du canon
    d = smin(d, np.maximum(np.sqrt(X ** 2 + (Z - ZB) ** 2) - 12.4, np.maximum(-58.4 - Y, Y + 47.5)), 2.0)
    # bande des fenêtres : une vraie niche entre les deux corniches, plus profonde que les vitres
    bande = np.minimum(rampe_np(v, V_CORN - 0.2, V_CORN + 0.8), rampe_np(v, V_BAS + 0.2, V_BAS - 0.8)) * rampe_np(X, 14.0, 12.9)
    d = d + 2.3 * bande * rampe_np(s, 7.0, 5.0)
    # fente du chien, ouverte vers l'arrière et le haut, et passage du nez
    f = balayage_chien(Y, Z)
    nez = np.maximum(np.maximum(12.6 - Y, Y - 30.0), np.maximum(56.4 - Z, Z - 67.8))
    f = np.minimum(np.minimum(f, nez), np.maximum(np.maximum(13.0 - Y, 64.0 - Z), Z - 90.0))
    d = smax(d, -np.maximum(f, X - X_FENTE), 0.7)
    # passage des doublons quand le barillet bascule : arcs autour de l'axe de la grue
    q0 = np.sqrt((X - AXE_GRUE.x * 1000) ** 2 + (Z - AXE_GRUE.z * 1000) ** 2)
    for rr, y0, y1 in ((57.2, CY0 - 0.6, 0.0), (55.6, -2.0, CY1 + 0.4), (52.9, CY1 - 1.0, CY1 + 2.4)):
        d = smax(d, -np.maximum(np.maximum(np.maximum(q0 - rr, 56.0 - Z), 3.0 - X), np.maximum(y0 - Y, Y - y1)), 0.9)
    # culasse : section en stade (flancs droits, dessus rond concentrique au canon) qui sort du cordon d'or et file dans le pont ;
    # sous le fût, un chanfrein doux rejoint le bouclier
    av = np.maximum(Y + 57.6, 0.0)
    rond = np.where(Z > ZB, np.sqrt(X ** 2 + (Z - ZB) ** 2), X) - (12.1 + 0.115 * av)
    d = np.where(Z > ZB - 6, smax(d, rond.astype(np.float32), 0.8), d)
    d = smax(d, X - (LARG_AV(Z).astype(np.float32) + av), 2.4)
    # quille : une nervure douce sous la carcasse
    d = d - 0.7 * rampe_np(X, 2.4, 0.0) * rampe_np(Z, 14.0, 9.0) * rampe_np(Y, 4.0, -4.0)
    c = (COL_B - COL_A).normalized()
    plan = -((Y - COL_A.x) * -c.y + (Z - COL_A.y) * c.x) - 1.5
    return np.where(Y > 9.0, smax(d, plan, 0.6), d), lo


def _coupe_1(bm):
    bm_cyl(bm, R_FEN, CY0 - 0.9, CY1 + 2.3, CA, seg=44)                               # fenêtre du barillet
    bm_boite(bm, (-3.2, -13.5, -4.0), (3.2, 2.0, 16.5))                               # fente de la détente


def _coupe_2(bm):
    bm_boite(bm, (-5.2, -48.8, 38.0), (50.0, CY0 + 0.6, 53.0))                            # moyeu de la grue


def _coupe_3(bm):
    bm_boite(bm, (4.0, -48.8, 6.0), (50.0, CY0 - 0.3, 40.0))                              # logement de la grue (un outil par coupe : deux solides qui se chevauchent laissent une paroi)


def tailler(me, constructeurs):
    """coupes franches (booléens) dans la sculpture DENSE."""
    o = bpy.data.objects.new("tmp_taille", me)
    COLL.objects.link(o)
    outils = []
    for f in constructeurs:
        bm = bmesh.new()
        en_mm(f)(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mc = bpy.data.meshes.new("tmp_outil")
        bm.to_mesh(mc)
        bm.free()
        c = bpy.data.objects.new("tmp_outil", mc)
        COLL.objects.link(c)
        outils.append(c)
        m = o.modifiers.new("Coupe", "BOOLEAN")
        m.operation, m.object = "DIFFERENCE", c
        try:
            m.solver = "MANIFOLD"
        except TypeError:
            m.solver = "EXACT"
    vl = SCENE.view_layers[0]
    vl.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    for x in [o] + outils:
        bpy.data.objects.remove(x, do_unlink=True)
    print("taille : %d -> %d faces (%.1f s)" % (len(me.polygons), len(out.polygons), time.time() - T0))
    return out


def dater(me, angle):
    """arêtes vives au-delà de « angle » degrés."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle))
    bm.to_mesh(me)
    bm.free()


_champ, _lo = champ_carcasse()
_, ME_PLEIN = alleger("Corps", mailler_champ("Carcasse", _champ, _lo, PAS_SDF), 3000, lissages=2)
SURF = Surface(ME_PLEIN)                                       # surface où l'on pose moulures et filet (avant les coupes)
ME_DENSE = tailler(ME_PLEIN, [_coupe_1, _coupe_2, _coupe_3])
ME_LEGER, _ = alleger("Carcasse", ME_DENSE, TRI_CARCASSE, lissages=0, symetrie=False)
dater(ME_DENSE, 48)
piece("Coque", lambda bm: bm.from_mesh(ME_LEGER), "Corps_Carcasse", "FonteCoque", vif=50)
if not EN_DIRECT and ETAPES == "tout":
    piece("Dense", lambda bm: bm.from_mesh(ME_DENSE), "DENSE", "FonteCoque", vif=48)
print("carcasse (%.1f s)" % (time.time() - T0))


# =================================================================== 2) CHÂTEAU ARRIÈRE : corniches, 5 fenêtres, fronton brisé
def moulure(bm, chemin, profil, echelles=None):
    """baguette balayée sur le dos ; chemin = [(v, w)], profil fermé [(travers, hauteur)]."""
    P = [st_pt(v, w, 0.0) for v, w in chemin]
    N = [(st_pt(v, w, 1.0) - p).normalized() for (v, w), p in zip(chemin, P)]
    balayer(bm, P, lisser_vecteurs(N, 1), profil, echelles)


CORN_HAUT = [(-1.75, -1.2), (-1.75, 0.55), (-1.15, 1.50), (0.10, 1.75), (0.55, 1.05), (1.35, 0.70), (1.50, -1.2)]
CORN_BAS = [(-1.35, -1.2), (-1.20, 0.55), (-0.45, 0.95), (0.35, 1.70), (1.25, 1.45), (1.65, 0.30), (1.65, -1.2)]
W_MAX = 16.6
arc_h = lambda w: V_CORN + 0.9 * math.cos(math.pi * min(1.0, abs(w) / W_MAX)) - 0.2                   # corniche en accolade : elle plonge au milieu, sous le chien


def _corniches(bm):
    W_ = [W_MAX * math.sin(math.pi / 2 * (i / 9 - 1) * 1.0) if False else -W_MAX + 2 * W_MAX * i / 18 for i in range(19)]
    moulure(bm, [(arc_h(w), w) for w in W_], CORN_HAUT)
    moulure(bm, [(V_BAS, w) for w in W_], CORN_BAS)


pc("Corniches", _corniches, "Corps_Carcasse", "Or", vif=42)


def _denticules(bm):
    """petits corbeaux sous l'appui des fenêtres."""
    for i in range(-3, 4):
        w = i * 4.6
        s = []
        for v, h in ((V_BAS + 1.2, -0.5), (V_BAS + 1.2, 1.35), (V_BAS + 2.2, 1.0), (V_BAS + 3.4, 0.15), (V_BAS + 3.4, -0.5)):
            s.append([st_pt(v, w - 0.85, h), st_pt(v, w + 0.85, h)])
        g, d_ = [bm.verts.new(p[0]) for p in s], [bm.verts.new(p[1]) for p in s]
        for a in range(4):
            bm.faces.new((g[a], g[a + 1], d_[a + 1], d_[a]))
        bm.faces.new(g)
        bm.faces.new(d_)


pc("Denticules", _denticules, "Corps_Carcasse", "Or", vif=40)
FEN_L, FEN_PIED = 1.95, V_FEN1 - 0.6                          # demi-largeur d'une fenêtre, bas de la vitre
FEN_NAISS = V_FEN0 + 3.4                                       # naissance de l'arc


def baie_arc(i, e=0.0):
    """contour (v, w) d'une fenêtre en arc : e = débord."""
    wc = (i - 3) * W_BAIE
    r = FEN_L + e
    pts = [(FEN_PIED + e, wc + r), (FEN_NAISS + 3.2, wc + r)]
    for k in range(7):
        a = math.pi * k / 6
        pts.append((FEN_NAISS - r * 1.06 * math.sin(a), wc + r * math.cos(a)))
    pts += [(FEN_NAISS + 3.2, wc - r), (FEN_PIED + e, wc - r)]
    return pts


def _boiserie(bm):
    """panneau d'or ajouré : pour chaque baie, un anneau entre le cadre et l'arc, puis le tableau de la fenêtre qui s'enfonce."""
    for i in range(1, 6):
        wc = (i - 3) * W_BAIE
        g, d_ = wc - W_BAIE / 2, wc + W_BAIE / 2
        if i == 1:
            g -= 0.9
        if i == 5:
            d_ += 0.9
        v0 = lambda w: arc_h(w) + 0.9
        ext = [(V_BAS - 0.6, d_), (FEN_NAISS + 3.2, d_), (FEN_NAISS, d_), (v0(d_), d_), (v0(d_ - 0.9), wc + 1.35), (v0(wc), wc), (v0(g + 0.9), wc - 1.35), (v0(g), g), (FEN_NAISS, g), (FEN_NAISS + 3.2, g), (V_BAS - 0.6, g)]
        a0, a1 = baie_arc(i, 0.42), baie_arc(i, 0.0)
        A_ = [bm.verts.new(st_pt(v, w, 0.55)) for v, w in ext]
        B_ = [bm.verts.new(st_pt(v, w, 0.55)) for v, w in a0]
        C_ = [bm.verts.new(st_pt(v, w, 0.10)) for v, w in a1]
        E_ = [bm.verts.new(st_pt(v, w, -1.5)) for v, w in a1]
        n = len(A_)
        for a in range(n - 1):
            for U_, V_ in ((A_, B_), (B_, C_), (C_, E_)):
                bm.faces.new((U_[a], U_[a + 1], V_[a + 1], V_[a]))
        for U_, V_ in ((A_, B_), (B_, C_), (C_, E_)):          # appui
            bm.faces.new((U_[-1], U_[0], V_[0], V_[-1]))
        if i in (1, 5):                                        # joues du panneau
            idx = range(0, 3) if i == 5 else range(7, 10)
            for a in idx:
                v, w = ext[a]
                v2, w2 = ext[a + 1]
                bm.faces.new((A_[a], A_[a + 1], bm.verts.new(st_pt(v2, w2, -2.9)), bm.verts.new(st_pt(v, w, -2.9))))


def _pilastres(bm):
    """entre les fenêtres, une demi-colonne fine."""
    for i in range(6):
        w = (i - 2.5) * W_BAIE + (-0.35 if i == 0 else 0.35 if i == 5 else 0.0)
        moulure(bm, [(arc_h(w) + 0.6, w), (FEN_NAISS + 1.0, w), (V_BAS - 0.4, w)], [(-0.55, 0.1), (-0.32, 0.95), (0.32, 0.95), (0.55, 0.1)], [1.25, 0.9, 1.15])


def _croisillons(bm):
    for i in range(1, 6):
        w = (i - 3) * W_BAIE
        pr = [(-0.26, -1.4), (0.0, -0.45), (0.26, -1.4)]
        moulure(bm, [(FEN_NAISS - 2.3, w), (FEN_PIED + 0.2, w)], pr)
        for v in (FEN_NAISS + 0.5, FEN_NAISS + 3.7):
            moulure(bm, [(v, w - FEN_L - 0.1), (v, w + FEN_L + 0.1)], pr)


pc("Boiserie", _boiserie, "Corps_Carcasse", "OrFin", vif=35)
pc("Pilastres", _pilastres, "Corps_Carcasse", "OrFin", vif=50)
pc("Croisillons", _croisillons, "Corps_Carcasse", "Fonte", vif=50)


def _vitre(bm, i):
    c = baie_arc(i, 0.30)
    bords = [bm.verts.new(st_pt(v, w, -1.15)) for v, w in c]
    m = bm.verts.new(st_pt((FEN_NAISS + FEN_PIED) / 2, (i - 3) * W_BAIE, -0.95))
    for a in range(len(bords)):
        bm.faces.new((bords[a], bords[(a + 1) % len(bords)], m))


for i in range(1, 6):                                          # 1 = la plus à gauche du joueur, puis vers la droite
    pc("Lueur_Vitrail_%d" % i, lambda bm, i=i: _vitre(bm, 6 - i), "Lueur_Vitrail_%d" % i, "Tresor", vif=0)


def _fronton(bm):
    """fronton brisé : deux bras montent des bouts de la corniche, longent la fente du chien et s'enroulent près de la hausse."""
    for s in (1.0, -1.0):
        ch = [(V_CORN - 0.4, 16.0), (31.6, 14.2), (25.0, 11.4), (18.6, 9.6), (13.0, 8.7), (8.6, 8.5), (5.2, 9.3), (3.4, 11.2), (4.4, 13.2), (6.8, 13.4), (7.8, 11.9), (6.6, 10.9)]
        P = lisse_nd(ch, 2)
        n = len(P)
        ech = [0.62 + 0.55 * math.sin(math.pi * min(1.0, i / (n - 1) * 1.15)) ** 0.8 if i < n - 1 else 0.45 for i in range(n)]
        pts = [st_pt(v, s * w, 0.0) for v, w in P]
        N = [(st_pt(v, s * w, 1.0) - p).normalized() for (v, w), p in zip(P, pts)]
        q, nn = [], []
        for p, m in zip(pts, N):                               # posé sur la vraie surface sculptée
            a, b = SURF.rayon((p + m * 6) / 1000, -m)
            ok = a is not None and (Vector(a) * 1000 - p).length < 3.0
            q.append(Vector(a) * 1000 if ok else p)
            nn.append(m)
        balayer(bm, q, lisser_vecteurs(nn, 2), [(-1.55, -0.7), (-1.05, 0.55), (0.0, 1.25), (1.05, 0.55), (1.55, -0.7)], ech)


pc("Fronton", _fronton, "Corps_Carcasse", "Or", vif=0)


def _hausse(bm):
    """deux vagues d'or dressées face au tireur ; la brèche entre elles est le cran de mire."""
    dos_ = lisse_nd([(-17.0, 76.6), (-11.0, 78.4), (-5.0, 80.6), (0.0, 83.4), (3.6, 86.4), (6.6, 88.5), (9.6, 89.15), (12.2, 88.2), (13.2, 86.2), (12.4, 84.6), (10.8, 84.5), (10.1, 83.0), (10.9, 81.2), (12.6, 79.6)], 2)
    P = dos_ + [(12.4, 77.6), (0.0, 77.0), (-10.0, 75.6)]
    for s in (1.0, -1.0):
        v = [[bm.verts.new((s * x(y, z), y, z)) for y, z in P] for x in (lambda y, z: 2.75, lambda y, z: 2.75 + 1.15 + (1.10 + 0.10 * (89.5 - z)) * min(1.0, max(0.0, (y + 9.0) / 9.0)))]
        bm.faces.new(v[0])
        bm.faces.new(v[1])
        for k in range(len(P)):
            j = (k + 1) % len(P)
            bm.faces.new((v[0][k], v[0][j], v[1][j], v[1][k]))


pc("Hausse", _hausse, "Corps_Carcasse", "Or", biseau=0.00055, segs=1, angle=40, vif=30, pondere=True)
pc("Cran", lambda bm: bm_loft(bm, [[(-3.0, y, 76.0), (-3.0, y, z), (3.0, y, z), (3.0, y, 76.0)] for y, z in ((-12.0, 77.4), (-4.0, 80.8), (3.0, Z_CRAN - 0.6), (6.8, Z_CRAN), (11.4, Z_CRAN))]), "Corps_Carcasse", "Fonte", vif=38)
print("château arrière (%.1f s)" % (time.time() - T0))


# =================================================================== 3) CANON
def _pans(bm):
    secs = []
    for y in (-50.0, -90.0, Y_OCT - 1.5):
        r = _ap(y) / math.cos(math.radians(22.5))
        secs.append([(r * math.sin(math.radians(22.5 + 45 * k)), y, ZB + r * math.cos(math.radians(22.5 + 45 * k))) for k in range(8)])
    bm_loft(bm, secs)


pc("Pans", _pans, "Corps_Canon", "FonteCanon", biseau=0.00055, segs=1, angle=30, vif=0, pondere=True)


def _tube(bm):
    """partie ronde, pavillon de tromblon et âme : un seul tour de profil."""
    ys = [-128.0, -150.0, -178.0, -200.0, -208.0, -214.0, -219.0, -223.5, -227.5, -231.0, -234.2, -237.0]
    ext = [(y, float(_ro(y))) for y in ys]
    lev = [(-238.4, 16.8), (-238.5, 15.9)]
    inn = [(-236.6, 14.9), (-231.0, 11.4), (-225.0, 8.3), (-218.0, 6.0), (-208.0, 5.1), (-188.0, 5.0), (-188.0, 0.4), (-128.0, 0.4)]
    P = ext + lev + inn
    m = [0] * (len(ext) + 1) + [1] * 4 + [2] * (len(P) - len(ext) - 5)
    bm_revolution(bm, P, 32, (0.0, ZB), mats=m)


pc("Tube", _tube, "Corps_Canon", ["FonteCanon", "Fonte", "Ame"], vif=45)


def anneau(bm, y, prof, seg, c=(0.0, ZB)):
    """moulure de révolution ; prof = [(dy, r)] ouvert, refermé dessous."""
    P = [(y + a, r) for a, r in prof]
    bm_revolution(bm, P, seg, c)


def _moulures_canon(bm):
    r = _ap(Y_OCT) / math.cos(math.radians(22.5))
    anneau(bm, -131.0, [(-2.5, 8.4), (-2.4, 9.7), (-1.5, 10.0), (-0.9, r + 0.95), (0.9, r + 0.95), (1.6, r + 0.25), (2.4, r + 0.10), (2.5, 8.4)], 26)      # passage pans / rond
    anneau(bm, -206.6, [(-1.2, 7.4), (-1.1, 8.55), (-0.4, 9.15), (0.5, 9.15), (1.1, 8.5), (1.2, 7.4)], 26)


pc("Moulures_Canon", _moulures_canon, "Corps_Canon", "Or", vif=42)


N_TORS, R_TORS, Y_TORS = 18, 17.45, -235.2                 # tours de toron, rayon, position


def _torsade(bm):
    """torsade d'or autour de la bouche ; les torons tournent (relief du maillage, sillons noircis par la matière)."""
    n, m, r0 = N_TORS * 4, 5, 1.55
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        e, T = Vector((math.sin(a), 0, math.cos(a))), Vector((0, 1, 0))
        ring = []
        for j in range(m):
            b = 2 * math.pi * (j + 0.5) / m
            r = r0 * (1.0 + 0.13 * math.cos(b - N_TORS * a))
            ring.append(bm.verts.new(Vector((0, Y_TORS, ZB)) + e * (R_TORS + r * math.cos(b)) + T * (r * math.sin(b))))
        rings.append(ring)
    for i in range(n):
        A_, B_ = rings[i], rings[(i + 1) % n]
        for j in range(m):
            bm.faces.new((A_[j], A_[(j + 1) % m], B_[(j + 1) % m], B_[j]))


pc("Torsade", _torsade, "Corps_Canon", "OrTorsade", vif=0)


def _guidon(bm):
    """une crête de vague en or : elle prend au col du pavillon, grimpe et se dresse sur la bouche ; tête nette pour viser."""
    L = [(-222.0, -212.5, 68.6, 1.2), (-228.6, -214.6, 71.6, 1.35), (-232.6, -218.6, 74.8, 1.35), (-233.0, -223.0, 78.0, 1.25), (-232.0, -226.2, 81.4, 1.1), (-231.8, -228.4, 84.8, 0.95), (-232.4, -229.8, 87.6, 0.85), (-233.0, -231.0, Z_GUIDON, 0.7)]
    secs = []
    for y0, y1, z, e in lisse_nd(L, 2):
        ym = (y0 + y1) / 2
        secs.append([(0.0, y0, z), (e, y0 * 0.7 + ym * 0.3, z), (e, y1 * 0.75 + ym * 0.25, z), (0.0, y1, z), (-e, y1 * 0.75 + ym * 0.25, z), (-e, y0 * 0.7 + ym * 0.3, z)])
    bm_loft(bm, secs)


pc("Guidon", _guidon, "Corps_Canon", "OrFin", vif=50)


# ------------------------------------------------------------------ le filet maudit : 4 tronçons
def ruban_vif(bm, P, N, larg):
    """filet très fin : deux pans en toit, bords enfoncés sous la surface."""
    n = len(P)
    rows = []
    for i in range(n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        S = T.cross(N[i]).normalized()
        w = larg[i] / 2
        rows.append([bm.verts.new(P[i] - S * w - N[i] * 0.30), bm.verts.new(P[i] + N[i] * 0.24), bm.verts.new(P[i] + S * w - N[i] * 0.30)])
    for A_, B_ in zip(rows, rows[1:]):
        for j in range(2):
            bm.faces.new((A_[j], A_[j + 1], B_[j + 1], B_[j]))


def _filet_canon(bm, k):
    c = reechantillonner([Vector((a, b)) for a, b in crom(FILET_CANON[k], 10)[:, :2]], {1: 26, 2: 20, 3: 28}[k])
    n = len(c)

    def bande(L, w):
        ruban_vif(bm, [canon_pt(p[0], p[1]) for p in L], [(canon_pt(p[0], p[1], 1.0) - canon_pt(p[0], p[1])).normalized() for p in L], w)
    bande(c, [0.45 + 0.85 * math.sin(math.pi * (i + 0.4) / n) ** 0.6 * (0.80 + 0.20 * math.sin(i * 1.7)) for i in range(n)])
    for p, cote, elan, r in CROSSES_FILET[k]:
        L, _ = rinceau([tuple(q) for q in c], 1.0, [(p, cote, elan, r)])
        q = reechantillonner([Vector((a, b)) for a, b in L[1][0]], 11)
        bande(q[1:], [0.85 - 0.45 * i / 10 for i in range(10)])


for k in (1, 2, 3):
    pc("Lueur_Gravure_%d" % k, lambda bm, k=k: _filet_canon(bm, k), "Lueur_Gravure_%d" % k, "Maudit", vif=0, recalc=False)
FILET_4 = [(5.0, -55.5), (4.2, -49.0), (3.3, -41.0), (3.4, -33.0), (4.4, -26.0), (5.0, -20.0), (5.5, -13.0), (5.9, -6.5), (7.8, -1.0), (10.2, 4.0), (10.6, 10.0)]


def _filet_carcasse(bm):
    """il traverse le pont de la carcasse et meurt au pied de la hausse, contre le chien."""
    P, N = [], []
    for x, y in reechantillonner([Vector(p) for p in spline([(a, b, 0) for a, b in FILET_4], 4)], 26) if False else [(p[0], p[1]) for p in spline([(a, b, 0) for a, b in FILET_4], 3)]:
        d_ = Vector((0.62 if y < 0 else 0.62 + 0.03 * y, 0.0, 1.0)).normalized()
        q, n = SURF.rayon(Vector((x, y, 74.0)) / 1000 + d_ * 0.03, -d_)
        if q is None:
            continue
        P.append(Vector(q) * 1000)
        N.append(n)
    N = lisser_vecteurs(N, 3)
    n = len(P)
    ruban_vif(bm, P, N, [0.45 + 0.85 * math.sin(math.pi * (i + 0.4) / n) ** 0.6 * (0.8 + 0.2 * math.sin(i * 1.9)) for i in range(n)])


pc("Lueur_Gravure_4", _filet_carcasse, "Lueur_Gravure_4", "Maudit", vif=0, recalc=False)
print("canon (%.1f s)" % (time.time() - T0))


# =================================================================== 4) FÛT : la coque
def _coque_fut(bm):
    TV = couche(bm, "tv")
    ys = [Y_F0, -90.0, -125.0, Y_F1, -156.0, -160.0]
    secs = []
    for y in ys:
        g = coupe_fut(y)
        s = [(x, y, z, t) for x, z, t in g]
        s += [(-x, y, z, t) for x, z, t in reversed(g[:-1])]
        s += [(-5.0, y, ZB - 0.4, 0.0), (5.0, y, ZB - 0.4, 0.0)]
        secs.append(s)
    rings = []
    for s in secs:
        r = []
        for x, y, z, t in s:
            v = bm.verts.new((x, y, z))
            v[TV] = t
            r.append(v)
        rings.append(r)
    n = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])


fut = pc("Coque_Fut", _coque_fut, "Corps_Fut", "BoisFut", vif=40)


def _trous(bm):
    for y in Y_PORTS:
        for cote, _ in COTES:
            p = [flanc(y, e * PORT_L / 2, t, n, cote) for n in (-3.0, 3.0) for t in (-0.28, PORT_H) for e in (-1, 1)]
            v = [bm.verts.new(q) for q in p]
            for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([v[i] for i in f])


couper(fut, en_mm(_trous))


def _embout(bm):
    """embout de proue : un sabot d'or qui remonte vers le canon comme une étrave, avec sa lèvre."""
    ys = [-155.6, -155.6, -156.6, -158.0, -159.0, -162.0, -165.5, -169.0, -172.0, -174.4, -175.8]
    pl = [-0.8, 0.75, 1.15, 1.05, 0.45, 0.50, 0.55, 0.55, 0.50, 0.35, -0.6]
    secs = []
    for y, p in zip(ys, pl):
        g = coupe_fut(y, p)
        secs.append([(x, y, z) for x, z, t in g] + [(-x, y, z) for x, z, t in reversed(g[:-1])] + [(-5.0, y, ZB - 0.4), (5.0, y, ZB - 0.4)])
    bm_loft(bm, secs)


pc("Embout", _embout, "Corps_Fut", "Or", vif=48)


def _lisse(bm):
    """lisse d'or sur le plat-bord, et un filet sous la ligne des sabords."""
    for s in (1.0, -1.0):
        for z, pr in ((Z_LISSE + 0.1, [(-1.25, -1.2), (-1.05, 0.55), (-0.2, 1.05), (0.75, 0.80), (1.05, 0.15), (1.05, -1.2)]), (None, [(-0.62, -0.5), (-0.35, 0.42), (0.35, 0.42), (0.62, -0.5)])):
            ys = [Y_F0 - 0.5, -157.5] if z is not None else [Y_F0 - 0.5, -100.0, -130.0, -157.5]
            P = []
            for y in ys:
                yy = max(y, Y_F1 - 3)
                zz = z if z is not None else float(_zf(y)) + 0.6
                P.append(Vector((s * X_PLAN(y, zz), y, zz)))
            N = [Vector((s * FL_N.x, FL_N.y, FL_N.z))] * len(P)
            balayer(bm, P, N, pr if s > 0 else [(-a, h) for a, h in reversed(pr)])


pc("Lisse", _lisse, "Corps_Fut", "Or", vif=42)


def _cadres(bm):
    """encadrement d'or de chaque sabord."""
    L, H_, b, h = PORT_L / 2, PORT_H, 0.85, 0.70
    for y in Y_PORTS:
        for cote, _ in COTES:
            ext = [(-L - b, -0.50 - b), (L + b, -0.50 - b), (L + b, H_ + b), (-L - b, H_ + b)]
            inn = [(-L, -0.50), (L, -0.50), (L, H_), (-L, H_)]
            mid = [((a[0] * 0.75 + c[0] * 0.25), (a[1] * 0.75 + c[1] * 0.25)) for a, c in zip(ext, inn)]
            R_ = [[bm.verts.new(flanc(y, e, t, n, cote)) for e, t in Q] for Q, n in ((ext, -0.15), (mid, h), (inn, h), (inn, -1.0))]
            for A_, B_ in zip(R_, R_[1:]):
                for k in range(4):
                    bm.faces.new((A_[k], A_[(k + 1) % 4], B_[(k + 1) % 4], B_[k]))


pc("Cadres", _cadres, "Corps_Fut", "OrFin", vif=35, lisse=False)


def _cordon(bm):
    """cordon d'or à la jonction carcasse / canon / fût : il suit la coque puis le canon."""
    g = coupe_fut(-57.4, 0.25, nb=5)
    P = [Vector((x, -57.4, z)) for x, z, _ in reversed(g)]                            # de la quille à la lisse
    P = P[:-1] + [Vector((11.9, -57.4, 57.6)), Vector((12.5, -57.4, 60.4))]
    for a in (74, 58, 40, 20, 0):
        P.append(Vector((12.35 * math.sin(math.radians(a)), -57.4, ZB + 12.35 * math.cos(math.radians(a)))))
    P = P + [Vector((-p.x, p.y, p.z)) for p in reversed(P[1:-1])]
    c = Vector((0, -57.4, 55.0))
    N, n = [], len(P)
    for i in range(n):
        t = (P[(i + 1) % n] - P[(i - 1) % n]).normalized()
        m = Vector((t.z, 0, -t.x))
        N.append(m if m.dot(P[i] - c) > 0 else -m)
    balayer(bm, P, lisser_vecteurs(N, 1, True), [(-1.5, -0.8), (-1.35, 0.35), (-0.55, 0.95), (0.55, 0.95), (1.35, 0.35), (1.5, -0.8)], ferme=True)


pc("Cordon", _cordon, "Corps_Carcasse", "Or", vif=42)


# ------------------------------------------------------------------ sabords : volet, pentures, fond lumineux
def _volet(bm, y, cote):
    """mantelet : panneau de bois à bord abattu, deux pentures sombres près des bords, un cabochon d'or taillé en pointe."""
    L, H_ = PORT_L / 2 - 0.14, PORT_H - 0.18
    A = N_AXE
    ext = [(-L, 0.0), (L, 0.0), (L, H_), (-L, H_)]
    inn = [(-L + 0.55, 0.55), (L - 0.55, 0.55), (L - 0.55, H_ - 0.55), (-L + 0.55, H_ - 0.55)]
    R_ = [[bm.verts.new(flanc(y, e, t, n, cote)) for e, t in Q] for Q, n in ((ext, A - 1.25), (ext, A - 0.55), (inn, A - 0.10))]
    for k in range(4):
        bm.faces.new((R_[0][k], R_[0][(k + 1) % 4], R_[1][(k + 1) % 4], R_[1][k]))
        bm.faces.new((R_[1][k], R_[1][(k + 1) % 4], R_[2][(k + 1) % 4], R_[2][k]))
    bm.faces.new(R_[2])
    bm.faces.new(list(reversed(R_[0]))).material_index = 1
    for e in (-2.65, 2.65):
        q = [(e - 0.50, 0.45), (e + 0.50, 0.45), (e + 0.50, H_ - 0.75), (e - 0.50, H_ - 0.75)]
        a = [bm.verts.new(flanc(y, x, t, A - 0.35, cote)) for x, t in q]
        b = [bm.verts.new(flanc(y, x, t, A + 0.26, cote)) for x, t in q]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])).material_index = 2
        bm.faces.new(b).material_index = 2
    c = H_ * 0.52
    q = [bm.verts.new(flanc(y, x, t, A - 0.15, cote)) for x, t in ((0.0, c - 1.75), (1.25, c), (0.0, c + 1.75), (-1.25, c))]
    m = bm.verts.new(flanc(y, 0.0, c, A + 0.85, cote))
    for k in range(4):
        bm.faces.new((q[k], q[(k + 1) % 4], m)).material_index = 1


def _fond_sabord(bm, y, cote):
    L = PORT_L / 2 + 0.15
    v = [bm.verts.new(flanc(y, e, t, -2.3, cote)) for e, t in ((-L, -0.15), (L, -0.15), (L, PORT_H + 0.15), (-L, PORT_H + 0.15))]
    m = bm.verts.new(flanc(y, 0.0, PORT_H * 0.56, -1.7, cote))
    for k in range(4):
        bm.faces.new((v[k], v[(k + 1) % 4], m))


for cote, L_ in COTES:
    for i, y in enumerate(Y_PORTS, 1):
        nom = "Sabord_%s_%d" % (L_, i)
        pc(nom, lambda bm, y=y, cote=cote: _volet(bm, y, cote), nom, ["Bois", "OrFin", "Fonte"], vif=35, lisse=False)
        nl = "Lueur_" + nom
        pc(nl, lambda bm, y=y, cote=cote: _fond_sabord(bm, y, cote), nl, "Tresor", vif=0)
        # ouvrir = le bas du volet part vers l'extérieur et le haut : t -> n
        axe = FL_T.cross(FL_N)
        axe = Vector(axe) if cote > 0 else Vector((axe[0], -axe[1], -axe[2]))
        PIVOTS.append(dict(pieces=[nom], point=flanc(y, 0.0, 0.0, N_AXE, cote) / 1000, axe=axe, min_deg=0.0, max_deg=75.0, pose_deg=0.0, role="sabord", repere="AxeSabord_" + L_))
print("fût et sabords (%.1f s)" % (time.time() - T0))


# =================================================================== 5) BARILLET, doublons, cartouches, grue
def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


def _noyau_b(bm):
    """six flancs ; entre eux une cannelure en goutte qui part de l'avant et meurt vers l'arrière."""
    sect = (0.0, 11.0, 20.5, 24.0, 30.0, 36.0, 39.5, 49.0)
    ys = [CY1, CY1 - 1.0, -9.0, -12.0, -16.0, -21.0, -27.0, -34.0, CY0 + 1.0, CY0]
    rings = []
    for y in ys:
        ring = []
        R = R_BAR - (0.9 if y in (CY1, CY0) else 0.0)
        for q in range(6):
            for d in sect:
                L = min(1.0, max(0.0, (-9.0 - y) / 24.0)) ** 0.70
                f = max(0.0, 1.0 - ((d - 30.0) / (2.6 + 7.2 * L)) ** 2) ** 0.5
                r = R - 3.1 * f * L
                t = math.radians(60 * q + d)
                ring.append(bm.verts.new((r * math.sin(t), y, ZC + r * math.cos(t))))
        rings.append(ring)
    m = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((A_[k], A_[(k + 1) % m], B_[(k + 1) % m], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


noyau = pc("Noyau", _noyau_b, "Barillet", "BronzeBarillet", vif=34)
couper(noyau, en_mm(lambda bm: [bm_cyl(bm, R_CH, CY0 - 2, CY1 + 2, pos_ch(math.radians(60 * i)), seg=14) for i in range(6)]), mat="Ame")
ejec = pc("Ejecteur", lambda bm: bm_cyl(bm, 9.2, CY1 - 0.5, CY1 + 0.8, CA, seg=18), "Barillet", "Or", vif=50)
couper(ejec, en_mm(lambda bm: [bm_cyl(bm, 5.4, CY1 - 2, CY1 + 2, pos_ch(math.radians(60 * i)), seg=10) for i in range(6)]))
pc("Moyeu", lambda bm: bm_cyl(bm, 3.0, CY1, CY1 + 1.5, CA, seg=8), "Barillet", "Bronze", vif=50)
pc("Tige", lambda bm: bm_revolution(bm, [(CY0 + 2, 0.1), (CY0 + 2, 2.1), (-48.4, 2.1), (-48.4, 0.1)], 10, CA), "Barillet", "Bronze", vif=50)


def disque(bm, i, anneaux, seg, fond=None, mats=None, flou=0.0, graine=0):
    """couronnes concentriques posées sur le barillet, face à la chambre i : anneaux = [(rayon, hauteur depuis l'axe)]."""
    a0 = -math.radians(60 * i)
    e, u = Vector((math.sin(a0), 0, math.cos(a0))), Vector((math.cos(a0), 0, -math.sin(a0)))
    c = Vector((0, Y_DBL, ZC))
    rg = np.random.default_rng(graine)
    irr = 1.0 + flou * (np.sin(np.arange(seg) * 2.4 + i) * 0.5 + rg.uniform(-1, 1, seg))
    R_ = [[bm.verts.new(c + e * h + u * (r * irr[k] * math.cos(2 * math.pi * k / seg)) + Vector((0, 1, 0)) * (r * irr[k] * math.sin(2 * math.pi * k / seg))) for k in range(seg)] for r, h in anneaux]
    for q, (A_, B_) in enumerate(zip(R_, R_[1:])):
        for k in range(seg):
            f = bm.faces.new((A_[k], A_[(k + 1) % seg], B_[(k + 1) % seg], B_[k]))
            if mats:
                f.material_index = mats[q]
    if fond is not None:
        v = bm.verts.new(c + e * fond)
        for k in range(seg):
            bm.faces.new((R_[-1][k], R_[-1][(k + 1) % seg], v))


pc("Chatons", lambda bm: [disque(bm, i, [(9.0, 18.2), (8.75, 21.0), (7.5, 21.1)], 20) for i in range(6)], "Barillet", "Bronze", vif=45)
for i in range(6):
    nom = "Barillet_Doublon_%d" % (i + 1)
    pc(nom, lambda bm, i=i: disque(bm, i, [(R_DBL, 19.4), (R_DBL, 21.95), (R_DBL * 0.96, 22.28), (R_DBL * 0.50, 22.38)], 22, fond=22.5, flou=0.030, graine=i + 4), nom, "OrCrane" if i % 2 else "OrRose", vif=48)
    nom = "Barillet_Halo_%d" % (i + 1)
    pc(nom, lambda bm, i=i: disque(bm, i, [(8.45, 20.95), (8.2, 21.45), (R_DBL * 1.0, 21.30)], 22), nom, "Maudit" if False else "Tresor", vif=0)

for i in range(6):
    c = pos_ch(-math.radians(60 * i))                       # _1 = haut, puis sens horaire vu de derrière
    Y_CUL = CY1 + 1.4
    n_c = "Barillet_Cartouche_%d" % (i + 1)

    def _culot(bm, c=c):
        """la pièce : tranche crénelée, face à rose des vents (gravée)."""
        rings = []
        for q, (a, r) in enumerate(((0.10, 0.0), (0.10, 4.35), (-0.25, 4.95), (-1.5, 4.95), (-1.5, 4.2), (-33.5, 4.1))):
            if r == 0:
                rings.append([bm.verts.new((c[0], Y_CUL + a, c[1]))])
                continue
            n = 16 if q in (1, 2, 3) else 16
            rings.append([bm.verts.new((c[0] + r * (0.955 if q in (2, 3) and k % 2 else 1.0) * math.sin(2 * math.pi * k / n), Y_CUL + a, c[1] + r * (0.955 if q in (2, 3) and k % 2 else 1.0) * math.cos(2 * math.pi * k / n))) for k in range(n)])
        for q, (A_, B_) in enumerate(zip(rings, rings[1:])):
            for k in range(16):
                j = (k + 1) % 16
                f = bm.faces.new((A_[0], B_[k], B_[j]) if len(A_) == 1 else (A_[k], A_[j], B_[j], B_[k]))
                f.material_index = 0 if q < 4 else 1
    pc("Culot", _culot, n_c, ["OrCulot", "Laiton"], vif=40)
    pc("Balle", lambda bm, c=c: bm_rev_axe(bm, [(33.3, 3.6), (39.0, 2.9), (43.0, 0.0)], 8, (c[0], Y_CUL, c[1]), (0, -1, 0)), n_c, "Plomb", vif=50)


def _grue(bm):
    ym = -45.6
    bras = [(0, 46.5, 2.0, 3.4), (4.4, 42.6, 2.0, 2.6), (8.6, 34.5, 2.0, 2.4), (10.4, 25.0, 2.0, 2.5), (10.0, 18.0, 2.0, 2.6), (9.0, 14.0, 2.0, 2.4)]
    bm_tube_ell(bm, [(x, ym, z, a, b) for x, z, a, b in lisse_nd(bras, 2)], seg=8, cote=(0, 1, 0), ex=2.6)
    bm_cyl(bm, 4.4, -48.0, -43.6, CA, seg=14)
    bm_cyl(bm, 3.3, -48.4, -43.7, (AXE_GRUE.x * 1000, AXE_GRUE.z * 1000), seg=12)


pc("Grue", _grue, "Grue", "Bronze", vif=50)
print("barillet (%.1f s)" % (time.time() - T0))


# =================================================================== 6) CHIEN = le fanal ; DÉTENTE
def _col(bm):
    bm_tube_ell(bm, [(0.0, y, z, x, e) for y, z, e, x in lisse_nd(CHIEN, 2)], seg=10, cote=(1, 0, 0), ex=2.6)
    bm_tube_ell(bm, [(0.0, y, z, x, e) for y, z, e, x in lisse_nd(ERGOT, 2)], seg=8, cote=(1, 0, 0), ex=2.4)


pc("Col_Chien", _col, "Chien", "Bronze", vif=50)


def tete_pt(x, a, h):
    return TETE + Vector((x, 0, 0)) + AV_TETE * a + AXE_TETE * h


def plaque_tete(bm, contour_, h0, h1, k0=0.86, k1=0.86):
    """mâchoire : plaque ovale à bord adouci ; contour_ = [(x, a)]."""
    hs = ((h0, k0), (h0 + 0.35, 1.0), (h1 - 0.35, 1.0), (h1, k1))
    bm_loft(bm, [[tete_pt(x * k, a * k, h) for x, a in contour_] for h, k in hs])


OVALE = lambda L, av, ar, n=14: [(L * math.copysign(abs(math.sin(2 * math.pi * i / n)) ** 0.8, math.sin(2 * math.pi * i / n)), (av if math.cos(2 * math.pi * i / n) > 0 else ar) * math.cos(2 * math.pi * i / n)) for i in range(n)]
H_SIL0, H_SIL1 = 1.0, 6.4


def _machoires(bm):
    plaque_tete(bm, OVALE(4.0, 4.8, 4.6), -1.2, H_SIL0 + 0.15)
    plaque_tete(bm, OVALE(3.7, 4.2, 4.4), H_SIL1 - 0.1, H_SIL1 + 1.7)


pc("Machoires", _machoires, "Chien", "Or", vif=40)


def _vis(bm):
    """vis de mâchoire : une tige derrière le silex, une tête tournée en olive percée d'une fente."""
    o = tete_pt(0, -3.2, 0)
    bm_rev_axe(bm, [(0.6, 1.15), (6.6, 1.15)], 8, o, AXE_TETE)
    o = tete_pt(0, -0.4, 0)
    bm_rev_axe(bm, [(H_SIL1 + 1.5, 2.3), (H_SIL1 + 2.1, 2.3), (H_SIL1 + 2.5, 1.25), (H_SIL1 + 3.0, 1.35), (H_SIL1 + 3.9, 2.0), (H_SIL1 + 4.8, 1.6), (H_SIL1 + 5.4, 0.0)], 10, o, AXE_TETE)


pc("Vis_Chien", _vis, "Chien", "Or", vif=45)


def _silex(bm):
    """silex taillé : éclat à facettes, plus large que ses mâchoires, tranchant en avant ; il dépasse aussi derrière."""
    base = [(-4.6, 2.2), (-3.0, 5.6), (-0.6, 7.4), (2.4, 6.6), (4.7, 3.4), (4.9, -0.8), (4.2, -4.4), (1.2, -5.4), (-2.2, -5.1), (-4.5, -3.6), (-5.0, -0.6)]
    n = len(base)
    rg = np.random.default_rng(5)
    bas = [bm.verts.new(tete_pt(x * 0.80, a * 0.74, H_SIL0)) for x, a in base]
    mil = [bm.verts.new(tete_pt(x * (1.0 + rg.uniform(-0.05, 0.05)), a, 2.4 + 2.3 * (k % 2) + rg.uniform(-0.3, 0.3))) for k, (x, a) in enumerate(base)]
    hau = [bm.verts.new(tete_pt(x * 0.76, a * 0.70, H_SIL1)) for x, a in base]
    for A_, B_ in ((bas, mil), (mil, hau)):
        for k in range(n):
            j = (k + 1) % n
            if k % 2:
                bm.faces.new((A_[k], A_[j], B_[j]))
                bm.faces.new((A_[k], B_[j], B_[k]))
            else:
                bm.faces.new((A_[k], A_[j], B_[k]))
                bm.faces.new((A_[j], B_[j], B_[k]))
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(hau)


pc("Chien_Silex", _silex, "Chien_Silex", "Silex", vif=0, lisse=False)
pc("Nez", lambda bm: bm_prisme(bm, NEZ, -2.6, 2.6), "Chien", "Bronze", biseau=0.0006, segs=1, angle=30, vif=40)


def _axe_chien(bm):
    """bouton de l'axe du chien, au coeur de la rose des vents (et de la croix)."""
    for s in (1.0, -1.0):
        q, n = SURF.rayon((s * 0.05, AXE_CHIEN.y + 0.0002, AXE_CHIEN.z + 0.0004), (-s, 0, 0))
        bm_rev_axe(bm, [(-0.8, 2.5), (0.35, 2.5), (0.95, 2.0), (1.25, 0.9), (1.3, 0.0)], 12, Vector(q) * 1000, (s, 0, 0))


pc("Axe_Chien_Bouton", _axe_chien, "Corps_Carcasse", "Or", vif=45)
DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.2, 6.5), (-4.8, -0.5), (-7.0, -7.5), (-10.2, -13.0), (-14.4, -16.4), (-17.2, -15.8), (-16.8, -13.9), (-14.2, -12.2), (-11.8, -7.0), (-10.6, 0.0), (-10.8, 7.0)]
pc("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -2.4, 2.4), "Detente", "Bronze", biseau=0.0009, segs=1, angle=30, pondere=True)


# =================================================================== 7) CROSSE, incrustations, calotte
def _crosse(bm):
    SG, TG = couche(bm, "sg"), couche(bm, "tg")
    n = 20
    ss = [0.0, 0.06, 0.14, 0.23, 0.33, 0.43, 0.53, 0.63, 0.73, 0.82, 0.90, 0.97]
    rings = []
    for q, s in enumerate(ss):
        r = []
        for k in range(n):
            ph = 2 * math.pi * (k + 0.5) / n
            p = crosse_pt(s, ph, 0.93 if q == 0 else 1.0)
            v = bm.verts.new(p)
            v[SG], v[TG] = s * L_CR, 15.0 * math.cos(ph)
            r.append(v)
        rings.append(r)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])


pc("Poignee", _crosse, "Corps_Crosse", "BoisCrosse", vif=0)


def plaque_crosse(bm, s0, s1, ph0, demi, h=0.55, n=9):
    """incrustation de métal qui épouse la crosse : axe à l'angle ph0, demi(t) = demi-largeur en mm."""
    R_ = []
    for i in range(n + 1):
        t = i / n
        s = s0 + (s1 - s0) * t
        w = demi(t)
        r_ = (crosse_pt(s, ph0 + 0.05) - crosse_pt(s, ph0 - 0.05)).length / 0.1
        R_.append([bm.verts.new(crosse_pt(s, ph0 + a * w / r_, h=hh)) for a, hh in ((-1.0, -0.5), (-0.82, h), (0.0, h + 0.12), (0.82, h), (1.0, -0.5))])
    for A_, B_ in zip(R_, R_[1:]):
        for k in range(4):
            bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
    bm.faces.new(R_[0])
    bm.faces.new(R_[-1])


def _langues(bm):
    """langues de la calotte sur les flancs (vraies crosses de capitaine) et queue de culasse sur le dos."""
    ogive = table([(0.0, 8.6), (0.08, 6.6), (0.18, 4.5), (0.28, 3.7), (0.40, 4.5), (0.52, 4.9), (0.66, 3.8), (0.80, 1.9), (0.90, 0.9), (1.0, 0.25)])
    for ph in (math.pi / 2, 3 * math.pi / 2):
        plaque_crosse(bm, 0.917, 0.62, ph, lambda t: float(ogive(t)), n=12)


pc("Langues", _langues, "Corps_Calotte", "Or", vif=45)
pc("Queue", lambda bm: plaque_crosse(bm, 0.03, 0.36, 0.0, lambda t: 5.4 * (1 - t) ** 0.6 * (0.62 + 0.38 * abs(math.cos(1.7 * math.pi * t))) + 0.25, n=9), "Corps_Crosse", "Or", vif=45)


def _calotte(bm):
    """bourrelet, gorge, puis une face bombée où le crâne est repoussé."""
    N = 17
    bord = [(i, 0) for i in range(N)] + [(N, j) for j in range(N)] + [(N - i, N) for i in range(N)] + [(0, N - j) for j in range(N)]
    m = len(bord)

    def disq(i, j):
        a, b = 2 * i / N - 1, 2 * j / N - 1
        return a * math.sqrt(1 - b * b / 2), b * math.sqrt(1 - a * a / 2)
    KR, HF = 1.055, 6.6                                          # évasement, hauteur du bombé
    face = {}
    for i in range(N + 1):
        for j in range(N + 1):
            u, v = disq(i, j)
            pu, pv = u * CAL_RU * KR, v * CAL_RV * KR
            r2 = min(1.0, u * u + v * v)
            z = HF * (1 - r2) ** 0.62 + cal_relief(pu, pv) * (1 - r2 ** 5)
            face[(i, j)] = bm.verts.new(CAL_C + CAL_U * pu + CAL_V * pv + CAL_N * (2.4 + z))
    for i in range(N):
        for j in range(N):
            bm.faces.new((face[(i, j)], face[(i + 1, j)], face[(i + 1, j + 1)], face[(i, j + 1)]))
    avant = [face[b] for b in bord]
    for s, k in ((1.0, 1.085), (0.968, 1.10), (0.945, 1.055), (0.932, 1.075), (0.915, 1.045), (0.905, 0.96)):
        ring = []
        for (i, j) in bord:
            u, v = disq(i, j)
            ring.append(bm.verts.new(crosse_pt(s, math.atan2(u, v), k)))
        for a in range(m):
            bm.faces.new((avant[a], avant[(a + 1) % m], ring[(a + 1) % m], ring[a]))
        avant = ring


pc("Calotte", _calotte, "Corps_Calotte", "OrCalotte", vif=55)


def _collier(bm):
    """collet d'or entre carcasse et crosse : plus carré que la crosse, il enveloppe aussi les coins de la carcasse."""
    n = 24
    rings = [[] for _ in range(6)]
    for j in range(n):
        ph = 2 * math.pi * (j + 0.5) / n
        for q, (x, k) in enumerate(((-2.6, 0.94), (-2.4, 1.11), (-1.2, 1.165), (0.6, 1.165), (1.7, 1.09), (2.0, 0.92))):
            p = crosse_pt(max(0.0, x) / L_CR, ph, k, ex=3.0)
            rings[q].append(bm.verts.new(p + Vector((0.0, -0.22, 0.975)) * max(0.0, -x)))
    for A_, B_ in zip(rings, rings[1:] + rings[:1]):
        for j in range(n):
            bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))


pc("Collier", _collier, "Corps_Carcasse", "Or", vif=42)

# =================================================================== 8) PONTET
PONTET = [(-48.6, 14.6, 4.2, 2.6), (-52.6, 6.6, 4.4, 1.7), (-54.8, -2.6, 4.0, 1.4), (-53.4, -12.0, 3.6, 1.3), (-47.4, -19.6, 3.5, 1.25), (-37.0, -24.8, 3.8, 1.25), (-24.0, -27.2, 4.2, 1.3), (-11.0, -26.4, 4.0, 1.25),
          (0.0, -22.4, 3.5, 1.2), (8.6, -16.2, 3.1, 1.2), (14.6, -10.6, 2.8, 1.3), (17.8, -8.6, 2.4, 1.2)]


def _pontet(bm):
    bm_tube_ell(bm, [(0.0, y, z, a, b) for y, z, a, b in lisse_nd(PONTET, 2)], seg=8, cote=(1, 0, 0), ex=3.0)


pc("Pontet", _pontet, "Corps_Carcasse", "Fonte", vif=50)


def _liseres_pontet(bm):
    """une feuille d'or couchée sous le pontet, comme la proue d'une chaloupe."""
    P = lisse_nd(PONTET, 2)[9:16]
    pts = [Vector((0, p[0], p[1])) for p in P]
    n = len(pts)
    N = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        N.append(Vector((0, t.z, -t.y)) if t.y > 0 else Vector((0, -t.z, t.y)))
    ech = [0.30 + 0.80 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
    pts = [p + m * (P[i][3] + 0.05) for i, (p, m) in enumerate(zip(pts, N))]
    balayer(bm, pts, N, [(-2.6, -0.3), (-1.6, 0.55), (0.0, 0.85), (1.6, 0.55), (2.6, -0.3)], ech)


pc("Feuille", _liseres_pontet, "Corps_Carcasse", "Or", vif=0)
rafraichir()
print("pièces posées (%.1f s)" % (time.time() - T0))
