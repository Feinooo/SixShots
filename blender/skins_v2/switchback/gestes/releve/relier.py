"""Passages trop rapides ou ambigus pour le suivi image par image : beaucoup de départs autour d'un guide, on garde les meilleures poses de chaque image, puis le chemin le plus lisse (programmation dynamique).
relier.py <tâche> [nombre de départs]"""
import rapide, sys, time
from suivi import *
from pister import S, G, IR, SR, CO, de, controle
from multiprocessing import Pool
def mel(R0, R1, a): return expm(a * logm(R1 @ R0.T)) @ R0
def guide(cles, LB):
    """cles : {n: pose} (l'orientation du MANCHE TENU est interpolée) ; LB : {n: (L, B)}"""
    N = sorted(cles); M = sorted(LB)
    def g(n):
        i = min(max(np.searchsorted(N, n) - 1, 0), len(N) - 2); n0, n1 = N[i], N[i + 1]; a = np.clip((n - n0) / (n1 - n0), 0, 1); p0, p1 = cles[n0], cles[n1]
        A0, A1 = expm(p0[3:6]) @ Rz(p0[6]), expm(p1[3:6]) @ Rz(p1[6]); q = p0 + a * (p1 - p0); q[6] = np.interp(n, M, [LB[m][0] for m in M]); q[7] = np.interp(n, M, [LB[m][1] for m in M]); q[3:6] = logm(mel(A0, A1, a) @ Rz(-q[6])); return q
    return g
def un(a):
    (c, w, m, o), g, graine, N, sig, seuls, pts, libre = a; rapide.PTS[:] = pts; r = np.random.default_rng(graine); R = []
    for i in range(N):
        z = g.copy()
        if i: z[:2] += r.normal(0, 14, 2); z[2] += r.normal(0, .05); z[3:6] = logm(expm(r.normal(0, np.radians(sig[0]), 3)) @ expm(z[3:6])); z[6:] = np.clip(z[6:] + r.normal(0, 1, 2) * sig[1:], 0, 180)
        try: q, e = affiner(z, c, w, o, prior=g, k=np.array([.01, .01, .25, .04, .04, .04, .02, .02]), flous=(4, 1), it=7, libre=libre)
        except np.linalg.LinAlgError: continue
        R.append((e, q))
    for z in seuls:
        try: q, e = affiner(z, c, w, o, prior=g, k=np.array([.01, .01, .25, .04, .04, .04, .02, .02]), flous=(3, 1), it=7, libre=libre); R.append((e, q))
        except np.linalg.LinAlgError: pass
    return R
def ecart(p, q):
    t = np.linalg.norm(logm(expm(p[3:6]) @ expm(q[3:6]).T)); A = np.linalg.norm(logm(expm(p[3:6]) @ Rz(p[6]) @ (expm(q[3:6]) @ Rz(q[6])).T))
    return (np.degrees(A) / 14) ** 2 + (np.degrees(t) / 30) ** 2 + ((p[6] - q[6]) / 25) ** 2 + ((p[7] - q[7]) / 25) ** 2 + (np.hypot(*(p[:2] - q[:2])) / 40) ** 2 + ((p[2] - q[2]) / .07) ** 2
def relier(nom, clip, ns, g, gauche=None, N=60, sig=(16, 22, 22), p0=None, p1=None, lisse=.02, procs=6, pts={}, rigide=False):
    libre = list(range(6)) if rigide else None
    f = np.load(S + clip + "_fond.npy"); I = images(clip, ns[0], ns[-1] - ns[0] + 1); M = [masques(I[n - ns[0]], f, gauche(n) if callable(gauche) else gauche) for n in ns]
    with Pool(procs) as pool:
        lots = 3; R = pool.map(un, [(M[i], g(n), 100 * i + j, N // lots, sig, [], pts.get(n, []), libre) for i, n in enumerate(ns) for j in range(lots)], 1); R = [sum((R[i * lots + j] for j in range(lots)), []) for i in range(len(ns))]
        def trier(r, k=10):
            r = sorted(r, key=lambda x: x[0]); s = []
            for x in r:
                if all(ecart(x[1], y[1]) > .05 for y in s): s.append(x)
                if len(s) == k: break
            return s
        if pts:                                                  # l'écart aux points relevés compte aussi dans le choix
            def e2(n, r):
                rapide.PTS[:] = pts.get(n, []); return [(x[0] + (np.abs(rapide.projeter_points(x[1])).mean() * .02 if rapide.PTS else 0), x[1]) for x in r]
        else: e2 = lambda n, r: r
        R = [trier(e2(n, r)) for n, r in zip(ns, R)]
        for tour in range(2):                                    # chaque image essaie aussi les bonnes poses de ses voisines
            V = pool.map(un, [(M[i], g(n), 0, 0, sig, [x[1] for j in (i - 1, i + 1) if 0 <= j < len(ns) for x in R[j][:5]], pts.get(n, []), libre) for i, n in enumerate(ns)], 1); R = [trier(r + e2(n, v)) for n, r, v in zip(ns, R, V)]
    C = [[x[0] + (lisse * ecart(x[1], p0) if p0 is not None else 0) for x in R[0]]]; D = []
    for i in range(1, len(ns)):
        m = np.array([[C[-1][a] + lisse * ecart(R[i - 1][a][1], x[1]) for a in range(len(R[i - 1]))] for x in R[i]]); D.append(m.argmin(1)); C.append([v + x[0] for v, x in zip(m.min(1), R[i])])
    fin = np.array(C[-1]) + (np.array([lisse * ecart(x[1], p1) for x in R[-1]]) if p1 is not None else 0); k = int(fin.argmin()); K_ = [k]
    for d in D[::-1]: k = int(d[k]); K_.append(k)
    K_ = K_[::-1]; P = np.array([R[i][k][1] for i, k in enumerate(K_)]); E = np.array([R[i][k][0] for i, k in enumerate(K_)]); np.savez(ICI + "/brut/%s.npz" % nom, n=np.array(ns), p=P, e=E)
    print(nom, " ".join("%d:%.2f(%.2f)" % (n, e, r[0][0]) for n, e, r in zip(ns, E, R)))
def pointes(T, w=.5):
    """{n: "P x y T x y A x y B x y"} -> points ; entre deux images relevées, interpolés (poids moitié)"""
    T = {n: {v.split()[3 * i]: np.array(v.split()[3 * i + 1:3 * i + 3], float) for i in range(len(v.split()) // 3)} for n, v in T.items()}; N = sorted(T); r = {}
    for n in range(N[0], N[-1] + 1):
        a = max(x for x in N if x <= n); b = min(x for x in N if x >= n); u = (n - a) / max(1, b - a)
        r[n] = [(k, *(T[a][k] + (T[b][k] - T[a][k]) * u), w if a == b else w * .5) for k in T[a] if k in T[b]]
    return r
S3 = {185: "P 705 375 B 672 55 A 743 658", 191: "P 682 372 B 646 132 A 753 655 T 702 638", 197: "P 672 383 B 644 195 A 764 668 T 679 620", 203: "P 660 408 B 645 253 A 780 680 T 641 580", 206: "P 656 418 B 649 280 A 786 685 T 622 562",
      209: "P 655 421 B 650 311 A 790 689 T 597 541", 212: "P 651 426 B 671 328 A 789 689 T 583 506", 215: "P 662 418 B 692 353 A 787 686 T 568 461", 218: "P 668 411 B 710 374 A 788 684 T 561 421", 221: "P 672 406 B 727 396 A 784 682 T 557 381"}
# relevé sur les planches regle.py (x, y à l'écran de la planche, colonne, ligne) -> pixels de l'image
def _pl(t, k=.8541, x0=500, cw=754, ch=724):
    r = {}
    for l in t.split(";"):
        n, c, g, *v = l.split(); s = []
        for i in range(0, len(v), 3): s += [v[i], "%.0f" % (x0 + float(v[i + 1]) / k - int(c) * cw), "%.0f" % (float(v[i + 2]) / k - int(g) * ch)]
        r[int(n)] = " ".join(s)
    return r
I1 = _pl("""138 0 0 P 225 400 T 265 148;144 1 0 P 893 365 T 1018 110;150 2 0 P 1570 328 T 1726 122 B 1340 240;156 3 0 P 2262 290 T 2382 165 B 2190 12 A 2256 488;162 0 1 P 343 885 T 296 888 A 325 1140;168 1 1 P 1027 870 T 962 890 A 962 1113;
174 2 1 P 1690 868 T 1620 890 A 1603 1106 B 1697 690;180 3 1 P 2345 870 A 2242 1104 B 2300 800;186 0 0 P 412 268 A 308 500 B 330 285;192 1 0 P 1050 298 A 951 526;200 2 0 P 1690 335 A 1600 556 B 1580 448;208 3 0 P 2327 362 A 2247 585 B 2232 490;
216 0 1 P 393 1010 A 325 1225 B 318 1148;224 1 1 P 1035 1027 A 990 1235;232 2 1 P 1690 1018 A 1650 1240;240 3 1 P 2330 1015 B 2390 1005;248 0 0 P 388 388 T 455 457 B 465 325 A 372 630;256 1 0 P 1010 375 T 1115 400 B 1128 242 A 995 612;
264 2 0 P 1617 367 T 1777 314 B 1770 145 A 1625 582;272 3 0 P 2222 378 T 2395 170 B 2298 75 A 2250 585;280 0 1 P 240 1018 T 352 767 B 117 755 A 300 1210;288 1 1 P 828 1043 T 850 820 A 935 1225;296 2 1 P 1440 1067 T 1390 838;304 3 1 P 2060 1093 T 1977 870 B 1958 1145""".replace("\n", ""))
if __name__ == "__main__":
    t = time.time(); a = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    if a == "s2":
        p0, p1 = de("s1", 158).copy(), de("s1", 239); p0[3:6] = logm(expm(p0[3:6]) @ Rz(p0[6] - 180)); p0[6] = 180
        g = guide({158: p0, 239: p1}, {158: (180, 118), 164: (180, 95), 173: (180, 55), 182: (178, 12), 191: (165, 5), 200: (140, 5), 209: (100, 3), 218: (60, 3), 227: (5, 3), 239: (0, 4)})
        relier("s2", SR, list(range(158, 240, 3)), g, lambda n: G if n > 195 else None, N, (22, 25, 20), p0, p1); controle("s2", SR, 1)
    if a == "s3":
        p0, p1 = de("s2", 176), de("s1", 239)
        g = guide({176: p0, 239: p1}, {176: (180, 45), 182: (178, 6), 191: (160, 2), 197: (150, 2), 203: (140, 2), 209: (115, 2), 215: (75, 2), 221: (40, 2), 227: (20, 2), 239: (0, 4)})
        relier("s3", SR, list(range(176, 240, 3)), g, lambda n: G if n > 195 else None, N, (25, 22, 12), p0, p1, pts=pointes(S3)); controle("s3", SR, 1, cadre=(500, 0, 1000, 720))
    if a in ("j1", "j2"):
        p0, p1 = de("i1", 142).copy(), de("i2", 304).copy(); d = p0[6] - 10; p0[3:6] = logm(expm(p0[3:6])); p0[6] = 10
        LB = {142: (10, 64), 150: (25, 88), 156: (45, 125), 162: (75, 150), 168: (100, 165), 174: (115, 120), 180: (130, 125), 186: (145, 150), 192: (155, 165), 200: (162, 172), 208: (168, 175), 216: (172, 178), 224: (172, 178), 232: (160, 178), 240: (130, 175), 248: (105, 165), 256: (80, 155), 264: (60, 150), 272: (40, 140), 280: (28, 115), 288: (22, 98), 296: (18, 84), 304: (17, 76)}
        g = guide({142: p0, 304: p1}, LB); pt = pointes(I1, .4)
        if a == "j1": relier("j1", IR, list(range(142, 226, 3)), g, None, N, (35, 25, 30), p0, None, pts=pt); controle("j1", IR, 1, cadre=(500, 0, 1250, 720))
        else: relier("j2", IR, list(range(220, 305, 3)), g, None, N, (35, 25, 30), None, p1, pts=pt); controle("j2", IR, 1, cadre=(500, 0, 1250, 720))
    if a == "s4":                                                # la main redescend, couteau ouvert et rigide : le penché se lit mal image par image, le chemin lisse le fixe
        p0, p1 = de("s1", 260).copy(), de("s1", 434).copy(); p0[6:] = p1[6:] = (2, 5)
        relier("s4", SR, list(range(260, 437, 8)), guide({260: p0, 434: p1}, {260: (2, 5), 434: (2, 5)}), lambda n: G, N, (28, 0, 0), p0, p1, rigide=True); controle("s4", SR, 1)
    print("%.0f s" % (time.time() - t))
