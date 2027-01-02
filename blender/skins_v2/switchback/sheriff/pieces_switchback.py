# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LES PIÈCES. `construire()` -> {nom : Maille}. Cotes en mm, contours dans formes_switchback.py.
Les bras sont construits à 0 degré (couchés le long du canon, bout vers le barillet) : c'est la pose du FBX, de la fiche et du repos en jeu.
"""
import math, time
import numpy as np
import bpy, bmesh
import formes_switchback as F
import outils_switchback as O
from outils_switchback import Maille, plaque, vis6, anneau, lentille, FLANC, Repere, unit
V = np.array
CA = (0.0, F.ZC)
cer = F.cercle


def BM(f):
    bm = bmesh.new()
    f(bm)
    return bm


# =================================================================== LES BRAS : deux manches miniatures
def bras(cote):
    M = Maille("Manche_" + ("G" if cote > 0 else "D"))
    d, R = F.M_BRAS, FLANC[cote]
    plaque(M, R, d["contour"], F.X_BR0, F.X_BR1, trous=[cer(d["trou"], d["r_trou"], 18), cer(d["bout"], d["r_bout"], 18), cer(d["vis"], F.R_LOG, 20)],
           rainures=[(d["pilule"], d["ilot"], 0.95)], ch=1.1, ch0=0.8, ch_trou=0.5)
    # la vis, prise dans l'oeil : elle tourne avec le bras ; bague de laiton au fond du logement
    anneau(M, R, d["vis"], F.R_VIS - 0.8, F.R_LOG + 0.5, F.X_BR0 + 0.5, F.X_BR1 - 1.3, "laiton", 18, 0.2)
    vis6(M, R, d["vis"], F.X_BR0 + 1.0, F.X_BR1 + 0.15, F.R_VIS, n=18, tourne=0.35)
    return M


# =================================================================== CANON : LA LAME
def region_lame(y, z):
    dv, dd = F.dist_ligne(y, z, F.VENTRE), F.dist_ligne(y, z, F.DOS_L[F.I_COIN:])
    sous = F.dedans(y, z, np.concatenate([F.VENTRE, F.BISEAU[::-1]]))
    sur = F.dedans(y, z, np.concatenate([F.DOS_L[F.I_COIN:], F.CONTRE[::-1]]))
    lar = dv + F.dist_ligne(y, z, F.BISEAU)
    r = np.where(sous, np.where(dv < np.minimum(F.L_FIL, 0.34 * lar), 1, 2), np.where(sur, 3, 0))
    ch = (F.dist_ligne(y, z, F.DOS_L[:F.I_COIN + 1]) < F.CH_DOS) & (r == 0)
    return np.where(ch, 4, r)


def canon():
    M = Maille("Corps_Canon")
    s = lambda P, t=0.05: F.simplifier(P, t, False)
    fil = F.direct(F.propre(np.concatenate([F.VENTRE, V([[-49.6, 120.0], [-242.0, 120.0]])])))
    L = F.longueur(F.VENTRE)[-1]
    n = np.gradient(F.VENTRE, axis=0)
    n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1, keepdims=True)
    n *= np.sign(n[len(n) // 2, 1])
    lar = F.dist_ligne(F.VENTRE[:, 0], F.VENTRE[:, 1], F.BISEAU)
    fil = (F.VENTRE + n * np.minimum(F.L_FIL, 0.34 * lar)[:, None])[1:-1]
    D = F.DOS_L[:F.I_COIN + 1]
    t = np.gradient(D, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    k = V([t[:, 1], -t[:, 0]]).T
    k *= np.sign(-k[:, 1:2])
    dos = D + k * F.CH_DOS
    dos[0, 0] = F.DOS_L[0, 0]
    grille = [(y, z) for y in np.arange(-225, -50, 22.0) for z in (52.0, 62.0)]
    grille = [q for q in grille if region_lame(V([q[0]]), V([q[1]]))[0] == 0]
    lentille(M, F.contour_lame(), [s(F.BISEAU), s(F.CONTRE)[:], s(fil), s(dos)], F.e_lame, region_lame)
    # LE CANON : un tube d'acier du barillet à la bouche, encastré dans la lame (il dépasse de 3,6 mm de chaque flanc) ; deux gorges, couronne fraisée, vrai trou
    R, r, B = F.R_TUBE, F.R_AME, F.BOUT_Y
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-42.9, r), (-42.9, 6.9), (-49.4, 6.9), (-49.4, R), (-219.2, R), (-219.7, R - 0.75), (-220.9, R - 0.75), (-221.4, R), (-223.4, R), (-223.9, R - 0.75), (-225.1, R - 0.75), (-225.6, R),
                                                (B + 1.3, R), (B, R - 1.3), (B, r + 2.0), (B + 2.0, r), (-206.0, r)], 24, (0, F.ZB))), "tube", vif=28)
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-212.0, 0.0001), (-212.0, r + 0.8), (-208.0, r + 0.8), (-208.0, 0.0001)], 12, (0, F.ZB))), "ame", vif=40)
    for c in (1, -1):
        # goujon rond du talon, un peu saillant, dans sa noyure
        anneau(M, FLANC[c], F.GOUJON, 0.8, F.R_GOUJON, 4.4, F.E_LAME + 0.75, "goujon", 20, 0.5)
        plein(M, FLANC[c], F.GOUJON, 1.2, 4.5, F.E_LAME + 0.35, "goujon")
        # entretoise de l'axe du bras
        x0, x1 = c * 4.6, c * (F.X_BR0 - 0.25)
        M.solide(BM(lambda bm: O.bm_revolution(bm, [(x0, 0.0001), (x0, 7.2), (x1 - c * 0.35, 7.2), (x1, 6.85), (x1, 0.0001)], 20, (F.PIV[0], F.PIV[1]), axe="X")), "acier", vif=28)
    # éperon du talon
    plaque(M, FLANC[1], F.courbe(F.EPERON + F.EPERON[:1], 3)[:-1], -3.6, 3.6, ch=1.15, ch0=1.15, zone="acier")
    # LE POINT DE MIRE : un grain de laiton dans sa bague sombre, au dos de la pointe (la pointe seule disparaissait sur un ciel clair) ; son sommet reste sous la ligne de visée
    d = unit(F.DOS_L[-1] - F.DOS_L[-6])
    nn = V([0, abs(d[1]), abs(d[0])])
    nn = unit(nn + V([0, 1.0, 0]))
    i = int(np.argmin(np.abs(F.DOS_L[F.I_COIN:, 1] - 87.3))) + F.I_COIN
    for prof, z in (([(-2.4, 2.1), (0.9, 2.1), (1.15, 1.8)], "hausse"), ([(0.4, 1.5), (1.5, 1.4), (1.85, 0.8)], "laiton")):
        M.solide(BM(lambda bm: O.bm_rev_axe(bm, prof, 12, (0, *F.DOS_L[i]), nn)), z, vif=40)
    return M


def plein(M, R, c, r, w0, w1, zone, n=14):
    M.nouvelle()
    C = cer(c, r, n)
    O.face_plane(M, R, [C], w1, 1, zone)
    O.face_plane(M, R, [C], w0, -1, "cache")
    O.ceinture(M, R, C, w0, C, w1, O._nseg(C), 0, 0, zone, 2)


# =================================================================== CARCASSE
def carcasse():
    M = Maille("Corps_Carcasse")
    X0, X1 = F.X_INT, F.X_PLAQUE
    G, D, C = FLANC[1], FLANC[-1], FLANC[1]
    plaque(M, G, F.PL_AR, X0, X1, ch=F.CH, rainures=[(*F.PIL_BAS, 0.9)])
    plaque(M, D, F.PL_AR, X0, X1, ch=F.CH)
    plaque(M, G, F.PL_AV_G, X0, X1, ch=F.CH)
    plaque(M, D, F.PL_AV_D, X0, X1, ch=F.CH)
    plaque(M, C, F.AME_BAS, -F.X_AME, F.X_AME, zone="acier", zone_dos="acier", ch=0.5, ch0=0.5)
    plaque(M, C, F.AME_AV, -F.X_AME, F.X_AME, zone="acier", zone_dos="acier", ch=0.5, ch0=0.5)
    # la bande du dessus, percée de part en part, et sa longue rainure vue de dessus
    plaque(M, C, F.BANDE, -F.X_BANDE, F.X_BANDE, trous=[cer(q[:2], q[2], 14) for q in F.TROUS_BANDE], ch=1.5, ch0=1.5, ch_trou=0.6)
    # hausse : deux oreilles arrondies (les deux manches, debout)
    for c in (1, -1):
        plaque(M, FLANC[c], F.AILERON, *F.X_HAUSSE, trous=[cer(F.TROU_HAUSSE[:2], F.TROU_HAUSSE[2], 14)], ch_trou=0.4, ch=0.8, ch0=0.6, zone="hausse")
    plaque(M, C, F.arrondir([(4.0, 81.0, 0.3), (4.0, 84.6, 0.8), (12.2, 84.8, 0.8), (12.2, 81.0, 0.3)], 3), -5.4, 5.4, ch=0.4, ch0=0.4, zone="hausse", zone_dos="hausse")
    # pontet
    plaque(M, C, F.PONTET, -4.3, 4.3, trous=[cer(F.TROU_PONT[:2], F.TROU_PONT[2], 14)], ch=1.15, ch0=1.15, ch_trou=0.45)
    # l'oeil posé sur le talon de la lame, et sa vis ; le même dessin que les manches
    for c in (1, -1):
        d = F.OEIL
        plaque(M, FLANC[c], d["contour"], 4.4, F.X_OEIL, trous=[], rainures=[(cer(d["vis"], F.R_LOG2, 20), None, 1.1)], ch=0.9)
        vis6(M, FLANC[c], d["vis"], 7.0, F.X_OEIL - 0.1, F.R_VIS2, n=18, tourne=0.2)
    return M


# =================================================================== CROSSE : les deux manches, chacun fait de deux flasques et d'une âme d'acier en retrait
def crosse():
    M = Maille("Corps_Crosse")
    X0, X1 = F.X_INT, F.X_CROSSE
    for d in (F.M_AV, F.M_AR):
        for c in (1, -1):
            plaque(M, FLANC[c], d["contour"], X0, X1, trous=[cer(d["trou"], d["r_trou"], 16), cer(d["bout"], d["r_bout"], 16)],
                   rainures=[(d["pilule"], d["ilot"], 1.0), (cer(d["vis"], F.R_LOG, 18), None, 1.3)], ch=1.4, ch_trou=0.6)
            vis6(M, FLANC[c], d["vis"], X1 - 2.2, X1 - 0.1, F.R_VIS, n=18, tourne=0.1 if d is F.M_AV else 0.5)
        A = F.simplifier(F.decaler(d["contour"], -1.9), 0.25)
        if d is F.M_AR:                                             # l'âme du manche arrière laisse la place au chien
            A = F.sans_cercle(A, (21.0, 41.0), 17.0)
        plaque(M, FLANC[1], A, -F.X_AME, F.X_AME, trous=[cer(d["trou"], d["r_trou"] + 0.5, 12), cer(d["bout"], d["r_bout"] + 0.5, 12)], zone="acier", zone_dos="acier", ch=0.5, ch0=0.5, ch_trou=0.3)
    plaque(M, FLANC[1], F.VERROU, -6.5, 6.5, ch=0.8, ch0=0.8, zone="acier", zone_dos="acier")
    return M


# =================================================================== BARILLET, cartouches, grue
def barillet():
    M = Maille("Barillet")
    R0, pi = F.R_BAR, math.pi
    M.nouvelle()
    y0, y1 = F.CY0 + 2.4, F.CY1 - 0.9                                # le cylindre droit, entre les deux chanfreins
    a0, a1 = -12.0, 48.0
    mm = pi / 180 * R0
    an = lambda a: pi / 180 * a
    kx = lambda u: u / R0                                          # u = mm le long du tour
    pil = lambda cy0, cy1, c, r, n: np.concatenate([[(c + r * math.cos(t), cy1 - r + r * math.sin(t)) for t in np.linspace(0, pi, n)], [(c + r * math.cos(t), cy0 + r + r * math.sin(t)) for t in np.linspace(pi, 2 * pi, n)]])
    fl = F.direct(pil(-37.0, -9.6, 30 * mm, 4.35, 9))                # cannelure « pilule »
    no = F.direct(pil(-5.6, 2.4, 0 * mm, 1.9, 5))                    # cran d'arrêt
    rect = [(a * mm, y0) for a in np.linspace(a0, a1, 7)] + [(a * mm, y1) for a in np.linspace(a1, a0, 7)]
    plus = [(a * mm, y) for a in (8.0, 46.0) for y in (-30.0, -20.0, -10.0)] + [(a * mm, -3.0) for a in (12.0, 24.0, 36.0)]
    def S(Q, r, k):
        u = Q[:, 0] / R0 + k * pi / 3
        e = np.stack([np.sin(u), 0 * u, np.cos(u)], 1)
        return e * np.reshape(r, (-1, 1)) + np.stack([0 * u, Q[:, 1], 0 * u + F.ZC], 1), e, u
    for k in range(6):
        def nappe(boucles, r, zone, genre, pl=None):
            Q, T = O.remplir(boucles, pl)
            P, e, u = S(Q, r, k)
            c = [(P[i], e[i], (genre, 0, 0), None) for i in range(len(Q))]
            for t in T:
                M.face([c[i] for i in t], zone)
        nappe([rect, fl, no], R0, "barillet", 30, plus)
        for b, pr, zf in ((fl, 2.5, "cannelure"), (no, 1.5, "barillet")):
            bi = F.decaler(b, -0.45)
            d, f = O._nseg(b)
            Pa, ea, ua = S(b, R0, k)
            Pb, eb, ub = S(bi, R0 - pr, k)
            for i in range(len(b)):
                j = (i + 1) % len(b)
                nn = lambda w, u: unit(V([math.cos(u) * -w[0], -w[1], -math.sin(u) * -w[0]]) + 0.25 * V([math.sin(u), 0, math.cos(u)]))
                M.face([(Pa[i], nn(d[i], ua[i]), (33, 0, 0), None), (Pa[j], nn(f[i], ua[j]), (33, 0, 0), None), (Pb[j], nn(f[i], ub[j]), (33, 0, 0), None), (Pb[i], nn(d[i], ub[i]), (33, 0, 0), None)], "barillet")
            nappe([bi], R0 - pr, zf, 34)
    # chanfreins avant et arrière, puis les faces percées
    Ts = np.concatenate([an(np.linspace(a0, a1, 7))[:-1] + k * pi / 3 for k in range(6)])
    E = np.stack([np.sin(Ts), 0 * Ts, np.cos(Ts)], 1)
    an_ = lambda r, y: E * r + V([0, y, F.ZC])
    bor = []
    for (ya, yb, rb, sg) in ((y1, F.CY1, R0 - 0.9, 1), (y0, F.CY0, R0 - 2.4, -1)):
        A, B = an_(R0, ya), an_(rb, yb)
        N = unit(E + V([0, sg, 0]))
        M.bande([(p, n, (31, 0, 0), None) for p, n in zip(A, N)], [(p, n, (31, 0, 0), None) for p, n in zip(B, N)], "barillet")
        bor.append((B, yb, sg))
    ce = lambda i, r, m=14: [(F.OFF_CH * math.sin(pi / 3 * i) + r * math.sin(2 * pi * j / m), F.ZC + F.OFF_CH * math.cos(pi / 3 * i) + r * math.cos(2 * pi * j / m)) for j in range(m)]
    for B, y, sg in bor:
        M.pleine([[(p, (0, sg, 0), (32, 0, 0), None) for p in B]] + [[((x, y, z), (0, sg, 0), (32, 0, 0), None) for x, z in ce(i, F.R_CH)] for i in range(6)], "barillet")
    for i in range(6):
        c = V([F.OFF_CH * math.sin(pi / 3 * i), F.ZC + F.OFF_CH * math.cos(pi / 3 * i)])
        b = [[((x, y, z), (c[0] - x, 0, c[1] - z), (35, 0, 0), None) for x, z in ce(i, F.R_CH)] for y in (F.CY1, F.CY0)]
        M.bande(b[0], b[1], "ame")
    # étoile d'extraction, tige courte
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY1 - 0.5, 0.0001), (F.CY1 - 0.5, 7.9), (F.CY1 + 0.5, 7.9), (F.CY1 + 0.9, 7.4), (F.CY1 + 0.9, 3.0), (F.CY1 + 1.8, 2.6), (F.CY1 + 1.8, 0.0001)], 18, CA)), "acier", vif=45)
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY0 + 2, 0.0001), (F.CY0 + 2, 2.1), (-48.5, 2.1), (-48.5, 0.0001)], 10, CA)), "acier", vif=45)
    return M


def cartouches():
    out = []
    for i in range(6):
        t = -math.radians(60 * i)
        c = (F.OFF_CH * math.sin(t), F.ZC + F.OFF_CH * math.cos(t))
        M = Maille("Barillet_Cartouche_%d" % (i + 1))
        M.solide(BM(lambda bm: O.bm_rev_axe(bm, [(-1.7, 0.0), (-1.7, 5.0), (-1.35, 5.35), (-0.25, 5.35), (-0.25, 4.4), (34.0, 4.3), (39.0, 3.1), (43.0, 0.0)], 12, (c[0], F.CY1, c[1]), (0, -1, 0))), "etui",
                 vif=40, loc=lambda p, c=c: (40, math.hypot(p[0] - c[0], p[2] - c[1]), p[1]))
        out.append(M)
    return out


def grue():
    M = Maille("Grue")
    plaque(M, Repere((1, 0, 0), (0, 0, 1), (0, 1, 0)), F.GRUE, -48.55, -43.9, ch=0.7, ch0=0.7, zone="titane", zone_dos="titane")
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-45.0, 0.0001), (-45.0, 4.6), (-43.2, 4.6), (-42.9, 4.3), (-42.9, 0.0001)], 16, CA)), "acier", vif=28)
    return M


# =================================================================== CHIEN, DÉTENTE
def chien():
    M = Maille("Chien")
    C = F.arrondir(F.CHIEN, 5)
    plaque(M, FLANC[1], F.simplifier(C, 0.08), -2.9, 2.9, ch=0.75, ch0=0.75, zone="chien", zone_dos="chien")
    # la crête où se pose le pouce : plus large, striée
    plaque(M, FLANC[1], F.arrondir(F.CRETE, 4), -5.4, 5.4, ch=0.7, ch0=0.7, zone="chien", zone_dos="chien")
    return M


def detente():
    M = Maille("Detente")
    C = F.simplifier(F.courbe(F.DETENTE + F.DETENTE[:1], 4)[:-1], 0.05)
    plaque(M, FLANC[1], C, -2.7, 2.7, ch=0.8, ch0=0.8, zone="detente", zone_dos="detente")
    return M


def construire():
    import traceback
    t0 = time.time()
    L, rates = [], []
    for nom, f in (("carcasse", carcasse), ("canon", canon), ("crosse", crosse), ("barillet", barillet), ("cartouches", cartouches), ("grue", grue), ("chien", chien), ("detente", detente), ("bras G", lambda: bras(1)), ("bras D", lambda: bras(-1))):
        try:
            m = f()
            L += m if isinstance(m, list) else [m]
        except Exception:
            rates.append(nom)
            print("PIÈCE RATÉE :", nom)
            traceback.print_exc()
    print("pièces construites : %d, %d triangles, %.0f s%s" % (len(L), sum(m.triangles() for m in L), time.time() - t0, " ; RATÉES : " + ", ".join(rates) if rates else ""))
    return {m.nom: m for m in L}
