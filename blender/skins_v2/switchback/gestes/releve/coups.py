"""Relevé des deux coups : couteau ouvert et rigide (L = 2, B = 5), points pris sur les planches regle.py, puis silhouette. coups.py <c1|c2|r1|r2>"""
from relier import *
import relier as Z
def pl(t, k, x0, y0, cw, ch): return _conv(t, k, x0, y0, cw, ch)
def _conv(t, k, x0, y0, cw, ch):
    r = {}
    for l in t.replace("\n", "").split(";"):
        n, c, g, *v = l.split(); s = []
        for i in range(0, len(v), 3): s += [v[i], "%.0f" % (x0 + (float(v[i + 1]) - int(c) * cw) / k), "%.0f" % (y0 + (float(v[i + 2]) - int(g) * ch) / k)]
        r[int(n)] = " ".join(s)
    return r
C1 = _conv("""32 3 0 P 2455 207 T 2517 137 A 2382 293;34 0 1 P 508 576 T 567 503 A 436 665;36 1 1 P 1132 581 T 1189 508 A 1062 672;40 2 1 P 1731 594 T 1784 520 A 1668 686;44 3 1 P 2328 610 T 2373 539 A 2266 702;
48 0 2 P 348 982 T 388 920 A 290 1073;54 1 2 P 930 1003 T 957 940;60 2 2 P 1516 1025 T 1530 956;66 3 2 P 2101 1050 T 2108 973""", .5016, 0, 0, 644, 363)
C2 = {**_conv("""374 0 0 P 308 203 T 388 236 A 236 172;376 1 0 P 806 203 T 884 223 A 728 172;378 2 0 P 1312 200 T 1390 217 A 1236 174;380 3 0 P 1805 192 T 1881 202 A 1724 174;382 0 1 P 237 475 T 316 480 A 158 465;384 2 1 P 1250 470 T 1330 463 A 1172 468;
388 4 1 P 2262 470 T 2341 452 A 2184 480""", .4012, 0, 0, 515, 290.5), **_conv("""392 2 0 P 1217 176 T 1298 152 A 1142 191;394 3 0 P 1724 178 T 1806 149 A 1652 195;398 4 0 P 2228 175 T 2307 140 A 2160 203;402 0 1 P 170 466 T 241 428 A 98 497;410 2 1 P 1196 466 T 1265 426 A 1125 500;
424 4 1 P 2222 466 T 2288 424 A 2150 504;446 1 2 P 673 757 T 736 713 A 602 800;466 3 2 P 1697 758 T 1759 712 A 1630 803""", .4012, 0, 0, 515, 290.5), **_conv("""480 0 0 P 145 178 T 205 131 A 78 230;486 1 0 P 650 190 T 709 140 A 576 252;492 2 0 P 1152 203 T 1213 149 A 1078 267;
498 3 0 P 1642 250 T 1711 194;503 4 0 P 2142 290 T 2209 240""", .4012, 0, 0, 515, 290.5)}
R1 = _conv("""180 4 0 P 2255 268 T 2130 250;190 0 1 P 205 530 T 77 511;200 1 1 P 725 519 T 597 496 A 875 540;210 2 1 P 1245 508 T 1117 483 A 1390 535;220 3 1 P 1768 495 T 1637 462 A 1910 528;230 4 1 P 2287 481 T 2156 444 A 2428 518;240 0 2 P 240 745 T 102 703 A 375 785;
255 1 2 P 760 728 T 622 681 A 895 777;270 2 2 P 1285 720 T 1143 670 A 1415 770;290 3 2 P 1808 722 T 1667 671 A 1940 773;310 4 2 P 2332 733 T 2192 678 A 2465 781""", .5236, 300, 200, 515, 274)
R2 = _conv("605 3 2 P 1862 860 T 1767 862 A 1972 858;616 4 2 P 2380 848 T 2283 834 A 2500 855", .4012, 0, 0, 515, 290.5)
def pose_points(v, R0, t=285):
    """première pose : d'après P et T (direction à l'écran, longueur à l'écran -> inclinaison)"""
    w = v.split(); d = {w[i]: np.array(w[i + 1:i + 3], float) for i in range(0, len(w), 3)}; u = d["T"] - d["P"]; a = np.degrees(np.arctan2(-u[1], u[0])); l = np.hypot(*u); return d["P"], a, l
if __name__ == "__main__":
    t = time.time(); a = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    BAS = int(sys.argv[3]) if len(sys.argv) > 3 else 180; essai = len(sys.argv) > 4
    T = dict(c1=C1, c2=C2, r1=R1, r2=R2)[a]; cles = {}
    for n, v in T.items():
        P, ang, l = pose_points(v, None); s = dict(c1=270, c2=250, r1=285, r2=285)[a]; tg = np.degrees(np.arccos(min(1, l / s))) * (1 if a == "c1" else 1)
        cles[n] = init(P[0], P[1], s, cap(ang, BAS, tg), 2, 5)
    LB = {min(cles): (2, 5), max(cles): (2, 5)}; g = guide(cles, LB); Z.LIBRE = list(range(6))
    ns = dict(c1=list(range(32, 68, 2)), c2=list(range(365, 410, 2)) + list(range(410, 478, 6)) + list(range(478, 504, 2)), r1=list(range(180, 337, 6)), r2=list(range(601, 618, 3)))[a]; gauche = None if a in ("c1", "c2") else (lambda n: (640, 520))
    nom = a
    if essai: ns = ns[::6]; nom = a + "_%d" % BAS
    relier(nom, CO, ns, g, gauche, N, (35, 0, 0), pts=pointes(T, .5), rigide=True); controle(nom, CO, 1 if essai else dict(c1=1, c2=1, r1=1, r2=1)[a], cadre=(0, 0, 1280, 720))
    print("%.0f s" % (time.time() - t))
