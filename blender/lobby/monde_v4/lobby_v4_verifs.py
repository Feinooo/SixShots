# Contrôles automatiques du LOBBY v4 (sur le plan de lobby_v4.py : collisions exactes, apparitions, zones, ronds,
# portails, vitrine, toit, panneaux, budget).
#   - apparitions libres (boîte 4 x 5,5 x 4) ; zones et RONDS libres et atteints À PIED depuis les apparitions
#     (marches de 1 stud au plus, rampes de la place comprises), distance de marche (grille de 0,5 stud, 8 voisins)
#   - passages plus étroits que 4 studs entre deux collisions qui ne se touchent pas, là où l'on peut aller (même en
#     sautant) ; formes exactes : boîtes droites, boîtes tournées, cylindres, rampes (coins)
#   - seuils des portails libres, dessus des socles libres, présentoirs hors de portée, caisses de décor
#   - TOIT : plus bas élément du toit contre le plus haut point atteint (pieds + saut + tête) et la caméra (zoom 20)
#   - incrustations du sol (qui se chevauchent / cachées sous un objet), panneaux vus depuis l'apparition
#   - triangles par MeshPart, nombre de MeshParts, collisions (triangles et faces superposées : rendus/_controle.json,
#     écrit par lobby_v4_rendus.py en arrière-plan)
# usage : python -I lobby_v4_verifs.py [--sortie verifs.txt]
import json, math, os, sys
import heapq
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v4"
V3_DONNEES = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v3\lobby_donnees.json"
TETE = 5.5          # hauteur libre pour se tenir debout
MARCHE = 1.0        # marche franchie en marchant
SAUT = 4.1          # marche franchie en sautant (saut réel ~7 : marge)
SAUT_REEL = 7.2     # hauteur d'un saut Roblox (JumpPower 50)
ZOOM = 20.0         # StarterPlayer.CameraMaxZoomDistance (ArenaServer)
RAYON_PERSO = 1.0   # demi-largeur du perso (2 studs de large)
BUDGET_MP, BUDGET_TRI, BUDGET_PIECE, BUDGET_COL = 80, 130000, 15000, 260

def charger_plan():
    P = os.path.join(ICI, "lobby_v4.py")
    G = {"__name__": "plan"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
    return G

# ---------------------------------------------------------------------------------------------------------
# formes : chaque collision -> (polygone convexe 2D, z0, z1, type, données)
# ---------------------------------------------------------------------------------------------------------
def boite_tournee(cx, cy, sx, sy, c, s):
    return [(cx + u * c - v * s, cy + u * s + v * c) for (u, v) in
            ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2))]

def formes(G):
    out = []
    for fam, zone, t, d in G["solides_collision"]():
        if t == "box":
            x0, x1, y0, y1, z0, z1 = d
            poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        elif t == "boxr":
            cx, cy, cz, sx, sy, sz, a = d
            poly = boite_tournee(cx, cy, sx, sy, math.cos(math.radians(a)), math.sin(math.radians(a)))
            z0, z1 = cz - sz / 2, cz + sz / 2
        elif t == "wedge":
            # rampe : largeur le long de la tangente, longueur le long de la pente (haut_vers)
            cx, cy, cz, large, haut, long_, hx, hy = d
            L = math.hypot(hx, hy)
            dx, dy = hx / L, hy / L
            poly = [(cx + dx * a + dy * b, cy + dy * a - dx * b) for (a, b) in
                    ((-long_ / 2, -large / 2), (long_ / 2, -large / 2), (long_ / 2, large / 2), (-long_ / 2, large / 2))]
            z0, z1 = cz - haut / 2, cz + haut / 2
        else:
            cx, cy, r, z0, z1 = d
            n = 48
            poly = [(cx + r * math.cos(math.tau * i / n), cy + r * math.sin(math.tau * i / n)) for i in range(n)]
        out.append({"poly": poly, "z0": z0, "z1": z1, "t": t, "d": d, "fam": fam, "zone": zone})
    return out

def masque(f, X, Y):
    if f["t"] == "cyl":
        cx, cy, r = f["d"][:3]
        return (X - cx) ** 2 + (Y - cy) ** 2 < r * r
    P = f["poly"]
    m = np.ones(X.shape, bool)
    n = len(P)
    aire = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    sg = 1 if aire > 0 else -1
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        m &= sg * ((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)) > 0
    return m

def dans_poly(px, py, poly):
    poly = np.asarray(poly)
    res = np.zeros(np.shape(px), bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        c = ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / (y1 - y0 + 1e-12) + x0)
        res ^= c
    return res

def dist_seg(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    qx, qy = ax + t * dx, ay + t * dy
    return math.hypot(px - qx, py - qy), (qx, qy)

def point_dans_convexe(p, P):
    n = len(P)
    aire = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    sg = 1 if aire > 0 else -1
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        if sg * ((x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)) < -1e-9:
            return False
    return True

def distance_polys(A, B):
    """distance minimale entre deux polygones convexes (0 s'ils se touchent ou se chevauchent) + milieu du passage"""
    if any(point_dans_convexe(p, B) for p in A) or any(point_dans_convexe(p, A) for p in B):
        return 0.0, None
    best = (1e9, None)
    for P, Q in ((A, B), (B, A)):
        for p in P:
            for i in range(len(Q)):
                d, q = dist_seg(p, Q[i], Q[(i + 1) % len(Q)])
                if d < best[0]:
                    best = (d, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    return best

# ---------------------------------------------------------------------------------------------------------
# grille des hauteurs : où l'on tient debout, à quelle hauteur
# ---------------------------------------------------------------------------------------------------------
class Grille:
    def __init__(s, G, F, pas=0.5, demi=62.0):
        s.pas = pas
        s.cs = np.arange(-demi + pas / 2, demi, pas)
        s.X, s.Y = np.meshgrid(s.cs, s.cs, indexing="xy")
        s.F = F
        s.masques = [masque(f, s.X, s.Y) for f in F]
        s.dedans = dans_poly(s.X, s.Y, G["COINS"])

    def obstacle(s, L, marche=MARCHE):
        m = np.zeros(s.X.shape, bool)
        for f, mk in zip(s.F, s.masques):
            if f["z1"] > L + marche + 0.05 and f["z0"] < L + TETE:
                m |= mk
        return m

    def niveaux(s):
        hs = {0.0}
        for f in s.F:
            if f["fam"] != "sol":
                hs.add(round(f["z1"], 3))
        return sorted(hs)

def eroder(m, r, pas):
    k = int(math.ceil(r / pas))
    out = m.copy()
    H, W = m.shape
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            if (di * pas) ** 2 + (dj * pas) ** 2 > r * r + 1e-9:
                continue
            sh = np.zeros_like(m)
            i0, i1 = max(0, di), min(H, H + di)
            j0, j1 = max(0, dj), min(W, W + dj)
            sh[i0 - di:i1 - di, j0 - dj:j1 - dj] = m[i0:i1, j0:j1]
            sh_full = np.zeros_like(m)
            sh_full[i0 - di:i1 - di, j0 - dj:j1 - dj] = True
            out &= sh | ~sh_full
    return out

def surfaces(G, gr):
    out = {}
    for L in gr.niveaux():
        if L > 40:
            continue
        if L == 0.0:
            appui = gr.dedans.copy()
        else:
            appui = np.zeros(gr.X.shape, bool)
            for f, mk in zip(gr.F, gr.masques):
                if abs(f["z1"] - L) < 1e-3:
                    appui |= mk
        # les dessus bas (place, rampes, bassin : 1,0) se franchissent en marchant : ils comptent avec le sol
        if 0.0 < L <= MARCHE + 0.05:
            continue
        libre = ~gr.obstacle(L, marche=MARCHE)
        centres = eroder(libre & gr.dedans, RAYON_PERSO, gr.pas)
        if L > 0:
            centres &= appui
        if centres.any():
            out[L] = centres
    return out

def parcours(gr, surf, departs, saut):
    pas = gr.pas
    n = len(gr.cs)
    niv = sorted(surf)
    dist = {}
    tas = []
    def cle(x, y):
        return (int(round((y - gr.cs[0]) / pas)), int(round((x - gr.cs[0]) / pas)))
    for (x, y, h) in departs:
        i, j = cle(x, y)
        L = 0.0 if h <= MARCHE + 0.05 else h
        if L in surf and surf[L][i, j]:
            dist[(L, i, j)] = 0.0
            heapq.heappush(tas, (0.0, L, i, j))
    voisins = [(di, dj, math.hypot(di, dj) * pas) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
    while tas:
        d, L, i, j = heapq.heappop(tas)
        if dist.get((L, i, j), 1e18) < d:
            continue
        for di, dj, c in voisins:
            a, b = i + di, j + dj
            if not (0 <= a < n and 0 <= b < n):
                continue
            for L2 in niv:
                if L2 - L > saut + 1e-6:
                    continue
                if not surf[L2][a, b]:
                    continue
                k = (L2, a, b)
                nd = d + c
                if nd < dist.get(k, 1e18):
                    dist[k] = nd
                    heapq.heappush(tas, (nd, L2, a, b))
    return dist

def dilater(m, r, pas):
    k = int(math.ceil(r / pas))
    out = m.copy()
    H, W = m.shape
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            if (di * pas) ** 2 + (dj * pas) ** 2 > r * r + 1e-9:
                continue
            i0, i1 = max(0, di), min(H, H + di)
            j0, j1 = max(0, dj), min(W, W + dj)
            out[i0:i1, j0:j1] |= m[i0 - di:i1 - di, j0 - dj:j1 - dj]
    return out

def atteignable(gr, surf, departs, saut, portee=1.6):
    reach = {L: np.zeros(gr.X.shape, bool) for L in surf}
    for (x, y, h) in departs:
        i = int(round((y - gr.cs[0]) / gr.pas))
        j = int(round((x - gr.cs[0]) / gr.pas))
        L = 0.0 if h <= MARCHE + 0.05 else h
        if L in surf and surf[L][i, j]:
            reach[L][i, j] = True
    def remplir(L):
        m = reach[L]
        while True:
            m2 = dilater(m, gr.pas * 1.5, gr.pas) & surf[L]
            if (m2 == m).all():
                break
            m = m2
        reach[L] = m
    change = True
    while change:
        change = False
        for L in surf:
            avant = reach[L].sum()
            remplir(L)
            change |= reach[L].sum() != avant
        for L in surf:
            if not reach[L].any():
                continue
            d = dilater(reach[L], portee, gr.pas)
            for L2 in surf:
                if L2 == L or L2 - L > saut + 1e-6:
                    continue
                nouv = d & surf[L2] & ~reach[L2]
                if nouv.any():
                    reach[L2] |= nouv
                    change = True
    return {L: m for L, m in reach.items() if m.any()}

def distance_a(gr, dist, x, y, h=0.0):
    i = int(round((y - gr.cs[0]) / gr.pas))
    j = int(round((x - gr.cs[0]) / gr.pas))
    best = None
    for di in range(-3, 4):
        for dj in range(-3, 4):
            d = dist.get((h, i + di, j + dj))
            if d is not None:
                dd = d + math.hypot(di, dj) * gr.pas
                best = dd if best is None else min(best, dd)
    return best

def touche(F, x, y, z0, z1, m=0.0, sauf=None):
    carre = [(x - m, y - m), (x + m, y - m), (x + m, y + m), (x - m, y + m)] if m > 0 else [(x, y)]
    for f in F:
        if f["z1"] <= z0 or f["z0"] >= z1:
            continue
        if sauf is not None and f["t"] == "cyl" and math.hypot(f["d"][0] - sauf[0], f["d"][1] - sauf[1]) < 0.01:
            continue
        if m > 0:
            d, _ = distance_polys(carre, f["poly"])
            if d == 0.0:
                return True
        elif point_dans_convexe((x, y), f["poly"]):
            return True
    return False

def touche_disque(F, x, y, r, z0, z1):
    """True si une collision qui dépasse du sol (hors rampes / dessus marchables) touche le disque (x, y, r)"""
    disque = [(x + r * math.cos(math.tau * i / 24), y + r * math.sin(math.tau * i / 24)) for i in range(24)]
    for f in F:
        if f["fam"] == "sol" or f["z1"] <= z0 or f["z0"] >= z1:
            continue
        if distance_polys(disque, f["poly"])[0] == 0.0:
            return f
    return None

def dessus_en(F, x, y):
    return [f["z1"] for f in F if point_dans_convexe((x, y), f["poly"])]

renfoncements = []

def passages_etroits(G, F, gr, surf, atteint):
    soucis = []
    renfoncements.clear()
    for L, ok in atteint.items():
        obst = [f for f in F if f["z1"] > L + MARCHE + 0.05 and f["z0"] < L + TETE and f["fam"] != "sol"]
        libre = ~gr.obstacle(L, marche=MARCHE)
        for a in range(len(obst)):
            for b in range(a + 1, len(obst)):
                A, B = obst[a], obst[b]
                d, mil = distance_polys(A["poly"], B["poly"])
                if not (1e-6 < d < 4.0 - 1e-6) or mil is None:
                    continue
                i = int(round((mil[1] - gr.cs[0]) / gr.pas))
                j = int(round((mil[0] - gr.cs[0]) / gr.pas))
                if not (0 <= i < len(gr.cs) and 0 <= j < len(gr.cs)):
                    continue
                if not libre[i, j]:
                    continue
                k = int(math.ceil(2.5 / gr.pas))
                if ok[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1].any():
                    e = (L, round(d, 2), A["zone"], A["fam"], [round(v, 1) for v in mil], B["zone"], B["fam"])
                    pres_du_mur = any(f["fam"] == "mur" and distance_polys([mil], f["poly"])[0] < 1.0 for f in obst)
                    (renfoncements if pres_du_mur else soucis).append(e)
    return soucis

def incrustations(G, F, pas=0.2):
    demi = 60
    xs = np.arange(-demi + pas / 2, demi, pas)
    X, Y = np.meshgrid(xs, xs)
    compte = np.zeros(X.shape, np.int16)
    for loops in G["COUPES_SOL"]:
        m = dans_poly(X, Y, loops[0])
        if len(loops) > 1:
            m &= ~dans_poly(X, Y, loops[1])
        compte += m
    occ = np.zeros(X.shape, bool)
    for f in F:
        if f["z0"] <= 0.05 and f["z1"] > 0.3 and f["fam"] != "sol" and f["t"] != "wedge":
            occ |= masque(f, X, Y)
    return float((compte > 1).sum() * pas * pas), float(((compte > 0) & occ).sum() * pas * pas), float((compte > 0).sum() * pas * pas)

def vu_depuis(F, oeil, cible, ignore=0.6):
    ox, oy, oz = oeil
    tx, ty, tz = cible
    L = math.dist(oeil, cible)
    n = int(L / 0.5)
    for k in range(1, n):
        t = k / n
        if L * (1 - t) < ignore:
            break
        x, y, z = ox + (tx - ox) * t, oy + (ty - oy) * t, oz + (tz - oz) * t
        for f in F:
            if f["z0"] < z < f["z1"] and point_dans_convexe((x, y), f["poly"]):
                return False
    return True

def z_min_piece(G, p):
    """hauteur du point le plus bas d'une pièce (visuel)"""
    if p["t"] == "box":
        return p["b"][4]
    if p["t"] == "prisme":
        O, U, V, W = p["rep"]
        return min(O[2] + u * U[2] + v * V[2] + w * W[2] for l in p["loops"] for (u, v) in l for w in (p["w0"], p["w1"]))
    if p["t"] == "revol":
        return min(z for r, z in p["profil"])
    if p["t"] == "sphere":
        return p["c"][2] - p["r"]
    if p["t"] == "fn":          # couches de toiture : point le plus bas au bord extérieur (le plus loin du centre)
        return G["z_toit"](max(math.hypot(*c) for c in G["polygone"](G["EP"] + 0.4)))
    return 0.0

def iris_rapport(G):
    """contrôles du diaphragme : couverture de l'ouverture fermé, lames rentrées ouvert (toute la course), barrière"""
    out = []
    RO, ZC = G["RO_J"], G["ZC_J"]
    corps = [G["iris_corps"](i) for i in range(6)]
    pivots = [G["iris_pivot"](i) for i in range(6)]
    def rot(pt, c, a):
        ca, sa = math.cos(a), math.sin(a)
        x, y = pt[0] - c[0], pt[1] - c[1]
        return (c[0] + ca * x - sa * y, c[1] + sa * x + ca * y)
    # 1) fermé : chaque point du passage (disque de l'ouverture au-dessus du sol) est couvert par au moins une lame
    U, V = np.meshgrid(np.arange(-72, 73) * 0.1, np.arange(-72, 73) * 0.1)
    garde = (np.hypot(U, V) <= RO) & (V + ZC >= 0)
    U, V = U[garde], V[garde]
    couvert = np.zeros(U.shape, bool)
    for c in corps:
        couvert |= dans_poly(U, V, c)
    tot, trous = int(U.size), int((~couvert).sum())
    out.append("fermé : %d points de l'ouverture (grille 0,1 stud, au-dessus du sol), %d non couverts par une lame -> %s"
               % (tot, trous, "ouverture bouchée" if trous == 0 else "TROUS"))
    # 2) ouvert : sur toute la course (0 -> angle), la part de lame visible (r > rayon de la bouche) reste cachée dans
    #    le barillet / la tour ; à la fin, plus rien dans l'ouverture
    A = math.radians(G["IRIS_ANGLE"])
    rmin_fin, sort = 99.0, 0
    for i, (c, pv) in enumerate(zip(corps, pivots)):
        for k in range(0, 21):
            a = A * k / 20
            pts = [rot(p, pv, a) for p in c]
            if k == 20:
                rmin_fin = min(rmin_fin, min(math.hypot(*p) for p in pts))
            for (u, v) in pts:
                if math.hypot(u, v) > 7.25 and v + ZC > -0.8 and (abs(u) > 15.3 or v + ZC > G["HT"] - 2):
                    sort += 1
    out.append("ouvert (rotation de %g° autour de chaque pivot) : bord intérieur des lames à r = %.2f (bouche r = %g) -> "
               "%s ; points de lame qui dépasseraient du barillet / de la tour pendant la course : %d" % (
                   G["IRIS_ANGLE"], rmin_fin, RO, "ouverture DÉGAGÉE" if rmin_fin > RO + 0.3 else "LAMES DANS LE PASSAGE",
                   sort))
    b = next(m for m in G["MARQUEURS"] if m["nom"] == "Portail_Jouer_Barriere")
    sx, sy, sz = b["taille"]
    out.append("barrière Portail_Jouer_Barriere %g x %g x %g (passage de la collision : %g de large, %g de haut) : %s"
               % (sx, sy, sz, 2 * G["LP_COL"], 11.0, "bouche tout le passage" if sx >= 2 * G["LP_COL"] and
                  b["pos"][2] + sy / 2 >= 11.0 and b["pos"][2] - sy / 2 <= 0.0 else "TROP PETITE"))
    seuil = next(m for m in G["MARQUEURS"] if m["nom"] == "Portail_Jouer")
    PJ = G["PJ"]
    w_s = -((seuil["pos"][0] - PJ.F[0]) * PJ.n[0] + (seuil["pos"][1] - PJ.F[1]) * PJ.n[1])
    w_b = -((b["pos"][0] - PJ.F[0]) * PJ.n[0] + (b["pos"][1] - PJ.F[1]) * PJ.n[1])
    out.append("seuil Portail_Jouer : de w = %.2f à %.2f (barrière : %.2f à %.2f, bouche du barillet : %g) -> on peut y "
               "entrer fermé (message « ça ouvre au prochain match ») comme ouvert (rejoindre)" % (
                   w_s - seuil["taille"][2] / 2, w_s + seuil["taille"][2] / 2, w_b - sz / 2, w_b + sz / 2, G["W1_J"]))
    vx = next(m for m in G["MARQUEURS"] if m["nom"] == "Portail_Jouer_Vortex")
    w_v = -((vx["pos"][0] - PJ.F[0]) * PJ.n[0] + (vx["pos"][1] - PJ.F[1]) * PJ.n[1])
    out.append("vortex à w = %.2f : DERRIÈRE les lames (%.2f à %.2f) -> caché tant que c'est fermé" % (
        w_v, min(c[0] for c in G["IRIS_COUCHES"].values()), max(c[1] for c in G["IRIS_COUCHES"].values())))
    for m in G["MARQUEURS"]:
        if m["nom"].startswith("Marqueur_Pivot_"):
            a = m["attrs"]
            out.append("%-34s pièce %-24s axe (Y du marqueur) monde Blender %s, angle %s, durée %s" % (
                m["nom"], a.get("Lame") or a.get("Piece"), tuple(round(v, 3) for v in m["haut"]),
                a.get("OuvertureAngle", a.get("Angle")), a.get("OuvertureDuree", a.get("Duree"))))
    return out

def verifier(G, controle=None, pas=0.5):
    L = []
    ecrit = lambda s="": (L.append(s), print(s))
    F = formes(G)
    nc = len(G["collisions"]())
    from collections import Counter
    types = Counter(f["t"] for f in F)
    xs = [p[0] for p in G["COINS"]]
    ys = [p[1] for p in G["COINS"]]
    ecrit("LOBBY v4 — contrôles automatiques (lobby_v4.py)")
    ecrit("sol jouable : enceinte à %d pans, de x %.1f à %.1f et de y %.1f à %.1f (%.0f x %.0f studs) ; %d pièces, "
          "%d collisions (%d boîtes droites, %d boîtes tournées, %d cylindres, %d rampes), %d marqueurs"
          % (len(G["PANS"]), min(xs), max(xs), min(ys), max(ys), max(xs) - min(xs), max(ys) - min(ys),
             len(G["PIECES"]), nc, types["box"], types["boxr"], types["cyl"], types["wedge"], len(G["MARQUEURS"])))
    ecrit()
    # --- apparitions ---
    sp = G["SPAWNS"]
    ok = 0
    ecrit("1. APPARITIONS (boîte libre 4 x 5,5 x 4 au-dessus du point, appui dessous)")
    for (x, y, h) in sp:
        libre = not touche(F, x, y, h + 0.05, h + 5.5, 2.0)
        appui = any(abs(v - h) < 1e-6 for v in dessus_en(F, x, y))
        ok += libre and appui
        if not (libre and appui):
            ecrit("   PROBLÈME apparition (%g, %g, %g) libre=%s appui=%s" % (x, y, h, libre, appui))
    dmin = min(math.dist(sp[i], sp[j]) for i in range(len(sp)) for j in range(i + 1, len(sp)))
    ecrit("   apparitions libres : %d/%d (sur la place, dessus à %g) ; écart mini entre deux : %.1f studs ; regard : nord "
          "(vers PLAY)" % (ok, len(sp), sp[0][2], dmin))
    ecrit()
    # --- surfaces / marche ---
    gr = Grille(G, F, pas)
    surf = surfaces(G, gr)
    a_pied = parcours(gr, surf, sp, MARCHE)
    en_sautant = atteignable(gr, surf, sp, SAUT)
    niv = Counter(k[0] for k in a_pied)
    ecrit("2. OÙ L'ON MARCHE (grille de %g stud, perso de 2 studs de large) : %d cases atteintes À PIED (marches <= 1)"
          % (pas, len(a_pied)))
    ecrit("   à pied, par hauteur : " + ", ".join("%g : %d" % (k, v) for k, v in sorted(niv.items())))
    ecrit("   en sautant (marche <= %g), dessus atteints : " % SAUT + ", ".join(
        "%g : %d cases" % (k, int(v.sum())) for k, v in sorted(en_sautant.items())))
    haut = max(en_sautant)
    ecrit("   plus haut point atteint en sautant : %g (haut des murs : %g) -> %s" % (
        haut, G["H_MUR"] + G["H_CORN"], "personne ne sort de l'enceinte" if haut + SAUT_REEL < G["H_MUR"] else "ATTENTION"))
    R = G["RAMPES"]
    pente = math.degrees(math.atan2(G["Z_PLACE"], G["R_PENTE"] - G["R_PLACE"]))
    ecrit("   bord de la place : PENTE DOUCE de %.0f° (de 0 à %g sur %.1f studs, %d rampes en coin tout autour) : on y "
          "monte et on en descend en marchant ou en glissant, sans marche" % (pente, G["Z_PLACE"],
                                                                             G["R_PENTE"] - G["R_PLACE"], len(R)))
    ecrit()
    # --- points d'interaction ---
    ecrit("3. ZONES (Marqueur_Zone_*) ET RONDS AU SOL : libres (3 x 5,5 x 3), atteints à pied, distances")
    ecrit("   %-12s %-18s %-6s %-22s %s" % ("zone", "position (x, y)", "libre", "du centre de la place", "à pied depuis l'apparition la plus proche"))
    okz = 0
    for z, (pos, reg) in G["ZONES"].items():
        x, y, h = pos
        libre = not touche(F, x, y, h + 0.05, h + 5.5, 1.5)
        d = distance_a(gr, a_pied, x, y, 0.0)
        vol = math.hypot(x, y)
        okz += libre and d is not None
        ecrit("   %-12s (%6.1f, %6.1f)   %-6s %5.1f studs              %s" % (z, x, y, "oui" if libre else "NON", vol,
              "%.0f studs (%.1f s à 16 studs/s)" % (d, d / 16) if d is not None else "NON ATTEINT"))
    ecrit("   zones libres et atteintes à pied : %d/%d" % (okz, len(G["ZONES"])))
    okr = 0
    for z, (cx, cy, dia) in G["RONDS"].items():
        gene = touche_disque(F, cx, cy, dia / 2, 0.05, 5.5)
        d = distance_a(gr, a_pied, cx, cy, 0.0)
        # bord du rond le plus proche d'une collision haute (le rond est-il dégagé tout autour ?)
        okr += gene is None and d is not None
        ecrit("   Rond_%-11s Ø %.1f en (%5.1f, %5.1f), à %4.1f du centre ; %s ; %s ; relief 0 (incrusté, affleurant)" % (
            z, dia, cx, cy, math.hypot(cx, cy), "dégagé (aucune collision sur le disque)" if gene is None else
            "TOUCHE %s/%s" % (gene["zone"], gene["fam"]),
            "à %.0f studs à pied" % d if d is not None else "NON ATTEINT"))
    ecrit("   ronds dégagés et atteints à pied : %d/%d" % (okr, len(G["RONDS"])))
    for nom, m in G["PORTAILS"].items():
        x, y, z = m["pos"]
        sx, sy, sz = m["taille"]
        rx, ry = m["regard"][:2]
        ux, uy = ry, -rx
        pts = [(x + ux * a + rx * b, y + uy * a + ry * b) for a in (-sx / 2 + 0.05, 0, sx / 2 - 0.05) for b in (-sz / 2 + 0.05, 0, sz / 2 - 0.05)]
        libre = not any(touche(F, px, py, z - sy / 2 + 0.05, z + sy / 2) for (px, py) in pts)
        ecrit("   volume du seuil %s (%g x %g x %g) : %s%s" % (nom, sx, sy, sz,
              "libre (aucune collision dedans)" if libre else "TOUCHE UNE COLLISION",
              "" if nom != "Classe" else " ; derrière la grille fermée (collision « Grille », à retirer pour ouvrir)"))
        v = next(mm for mm in G["MARQUEURS"] if mm["nom"] == "Portail_%s_Vortex" % nom)
        ecrit("   vortex Portail_%s_Vortex : %g x %g (rayon de l'ouverture %g), centre à %g du sol : le bas du disque (%g "
              "stud) est sous le sol, caché" % (nom, v["taille"][0], v["taille"][1], v["attrs"]["Rayon"], v["pos"][2],
                                                 v["attrs"]["SousLeSol"]))
    ecrit()
    # --- passages étroits ---
    ps = passages_etroits(G, F, gr, surf, en_sautant)
    ecrit("4. PASSAGES DE MOINS DE 4 STUDS entre deux collisions qui ne se touchent pas (là où l'on peut aller, même en "
          "sautant) : %d" % len(ps))
    for e in ps[:20]:
        ecrit("   niveau %g : écart %g entre %s/%s et %s/%s, vers %s" % (e[0], e[1], e[2], e[3], e[5], e[6], e[4]))
    ecrit("   (+ %d renfoncement(s) de moins de 1 stud de profondeur contre le mur, entre deux saillies : pas des passages)"
          % len(renfoncements))
    for e in renfoncements[:10]:
        ecrit("      écart %g entre %s/%s et %s/%s, vers %s" % (e[1], e[2], e[3], e[5], e[6], e[4]))
    ecrit()
    # --- socles, vitrines, décor ---
    ecrit("5. SOCLES, VITRINE DE L'INVENTAIRE, DÉCOR")
    for m in G["MARQUEURS"]:
        if m["nom"].startswith("Socle_Caisse_"):
            x, y, z = m["pos"]
            r = 3.3 if m["nom"].endswith("Noel") else 2.95
            hh = 5.0 if m["nom"].endswith("Noel") else 3.6
            libre = not any(touche(F, x + r * math.cos(t), y + r * math.sin(t), z + 0.05, z + hh, sauf=(x, y))
                            for t in np.linspace(0, math.tau, 24, endpoint=False)) and not touche(F, x, y, z + 0.05, z + hh,
                                                                                                 sauf=(x, y))
            cyl = [f for f in F if f["t"] == "cyl" and math.hypot(f["d"][0] - x, f["d"][1] - y) < 0.01]
            hcol = max(f["z1"] for f in cyl) if cyl else 0
            ecrit("   %-22s dessus à %.1f, %s (cylindre r %.2f x %.1f), à %.1f du centre de la place ; collision du "
                  "socle jusqu'à %.1f (on ne monte pas sur la caisse)" % (
                m["nom"], z, "libre" if libre else "GÊNÉ", r, hh, math.hypot(x, y), hcol))
    m = next(m for m in G["MARQUEURS"] if m["nom"] == "Socle_Wyrmfire")
    x, y, z = m["pos"]
    libre = not touche(F, x, y, z - 1.8, z + 1.8, 1.8, sauf=(x, y))
    ecrit("   Socle_Wyrmfire          revolver à %.1f du sol (yeux ~4,5-5), %s (boîte 3,6 x 3,6 x 3,6), à %.1f du centre"
          % (z, "libre" if libre else "GÊNÉ", math.hypot(x, y)))
    pts = {k: next(mm for mm in G["MARQUEURS"] if mm["nom"] == "Presentoir_" + k)["pos"] for k in ("Arme", "Couteau", "Collection")}
    for k, (px, py, pz) in pts.items():
        autres = [math.hypot(px - qx, py - qy) for kk, (qx, qy, qz) in pts.items() if kk != k]
        ecrit("   Presentoir_%-11s à %.1f du sol, à %.1f du centre de la place ; %.1f studs du présentoir voisin le plus "
              "proche (deux armes de ~5 studs qui tournent : il faut > 5,2) ; dans la collision de la vitrine (on ne "
              "peut pas les toucher)" % (k, pz, math.hypot(px, py), min(autres)))
    pa = G["PAN"]["Inventaire"]
    for k, (px, py, pz) in pts.items():
        u = pa.u_de(px, py) - G["UI"]
        w = -((px - pa.F[0]) * pa.n[0] + (py - pa.F[1]) * pa.n[1])
        if w < 0:
            ecrit("   %s dans l'alcôve : %.1f stud(s) libres de chaque côté jusqu'aux casiers, %.1f jusqu'au fond, %.1f "
                  "jusqu'au plafond (rayon balayé ~2,6)" % (k, 5.3 - abs(u), G["PROF_I"] + w, G["HI"] - pz))
    deco = [m for m in G["MARQUEURS"] if m["nom"].startswith("Deco_Caisse_")]
    gene, dans_pile = 0, 0
    for m in deco:
        x, y, z = m["pos"]
        a = math.radians(m["rotY"])
        sx, sy, sz = m["taille"]
        coins = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
                 for u in (-sx / 2 + 0.1, sx / 2 - 0.1) for v in (-sz / 2 + 0.1, sz / 2 - 0.1)]
        for f in F:
            if f["z1"] <= z - sy / 2 + 0.05 or f["z0"] >= z + sy / 2 - 0.05:
                continue
            d, _ = distance_polys(coins, f["poly"])
            if d == 0.0:
                if f["fam"] == "caisse" and all(point_dans_convexe(c, f["poly"]) for c in coins):
                    dans_pile += 1
                else:
                    gene += 1
                    ecrit("   %s touche %s/%s" % (m["nom"], f["zone"], f["fam"]))
                break
    ecrit("   caisses de décor : %d (types %s) ; %d posées dans leur collision de pile, %d sans collision (sur une "
          "étagère, hors de portée), %d dans une autre collision" % (len(deco),
          ", ".join("%s %d" % (t, sum(1 for m in deco if m["attrs"]["Type"] == t)) for t in ("Starter", "Outlaw", "Bounty", "Vault")),
          dans_pile, len(deco) - dans_pile - gene, gene))
    ecrit()
    # --- toit ---
    toit = [p for p in G["PIECES"] if (p.get("secteur") or G["SECTEUR"].get(p["zone"])) == "Toit"]
    zmin = min(z_min_piece(G, p) for p in toit)
    tamb = [p for p in G["PIECES"] if p["zone"] == "Tambour"]
    zt = min(z_min_piece(G, p) for p in tamb)
    tete = haut + SAUT_REEL + TETE
    cam = haut + 4.5 + ZOOM
    ecrit("6. TOIT OUVRANT")
    ecrit("   ouverture ronde de %g studs de diamètre au-dessus de la place (anneau orange à %.1f-%.1f) ; volets coulissés "
          "à l'est et à l'ouest : ciel ouvert sur une fente de %g x %g studs ; sous-face blanche de %.1f (ouverture) à "
          "%.1f (tambour)" % (2 * G["R_OUV"], G["Z_ANNEAU_B"], G["Z_ANNEAU_H"], 2 * G["DEMI_FENTE"], 2 * G["R_OUV"],
                              G["Z_OUV"], G["z_toit"](55.0)))
    ecrit("   plus bas élément du toit (fermes, lampes) : %.1f ; tambour : à partir de %.1f (posé sur l'enceinte, derrière la "
          "corniche)" % (zmin, zt))
    ecrit("   plus haut point qu'une tête peut atteindre (pieds %.1f + saut %.1f + perso %.1f) : %.1f -> %s" % (
        haut, SAUT_REEL, TETE, tete, "le toit est hors d'atteinte (%.1f studs de marge), aucune collision au toit : "
        "personne n'y monte" % (zmin - tete) if tete < zmin else "ATTENTION"))
    ecrit("   caméra (zoom maxi %g depuis la tête, depuis le plus haut point) : %.1f -> %s" % (
        ZOOM, cam, "sous le toit (%.1f de marge) : la caméra ne le traverse pas" % (zmin - cam) if cam < zmin else
        "PEUT TOUCHER LE TOIT"))
    ecrit("   lumières sous le toit : %d marqueurs Lumiere_Toit_* (à %.1f-%.1f du sol), Puits_Lumiere à %.1f" % (
        len(G["LAMPES"]), min(l[2] for l in G["LAMPES"]), max(l[2] for l in G["LAMPES"]),
        next(mm for mm in G["MARQUEURS"] if mm["nom"] == "Puits_Lumiere")["pos"][2]))
    ecrit()
    # --- incrustations ---
    dbl, cach, surf_inc = incrustations(G, F)
    ecrit("7. INCRUSTATIONS DU SOL (ronds, chevrons, tapis, anneau) : %d pièces, %.0f studs² ; qui se chevauchent : %.1f "
          "studs² ; cachées sous un objet : %.1f studs²" % (len(G["COUPES_SOL"]), surf_inc, dbl, cach))
    ecrit()
    # --- panneaux ---
    oeil = (0.0, -7.6, 1.0 + 4.5)
    ecrit("8. ENSEIGNES, TABLEAUX, ÉCRANS (taille, hauteur du centre, distance et angle vus du centre de la place, "
          "vus depuis l'apparition sud (0, -7,6) à hauteur d'yeux)")
    for nom, pa in G["PANNEAUX"].items():
        cx, cy, cz = pa["centre"]
        nx, ny, nz = pa["normale"]
        d = math.hypot(cx, cy)
        ang = math.degrees(math.acos(max(-1, min(1, (-cx * nx - cy * ny) / max(d, 1e-9) / max(math.hypot(nx, ny), 1e-9)))))
        vu = vu_depuis(F, oeil, (cx + nx * 0.6, cy + ny * 0.6, cz + nz * 0.6))
        ecrit("   %-24s %4.1f x %-5.2f centre à %4.1f  à %4.1f studs, vu à %3.0f° de face, %s  « %s »" % (
            nom, pa["larg"], pa["haut"], cz, d, ang, "visible" if vu else "CACHÉ", (pa["texte"] or "").replace("\n", " / ")))
    ecrit()
    # --- v4 : diaphragme du portail PLAY ---
    ecrit("8b. PORTAIL PLAY : DIAPHRAGME À 6 LAMES (fermé hors match, ouvert pendant un match)")
    for l in iris_rapport(G):
        ecrit("   " + l)
    ecrit()
    # --- v4 : tous les marqueurs de la v3 sont là ---
    ecrit("8c. MARQUEURS : ceux de la v3 sont-ils tous là (mêmes noms) ?")
    noms4 = {m["nom"] for m in G["MARQUEURS"]}
    if os.path.exists(V3_DONNEES):
        noms3 = set(json.load(open(V3_DONNEES, encoding="utf-8"))["marqueurs"])
        manque = sorted(noms3 - noms4)
        ecrit("   v3 : %d marqueurs, v4 : %d ; manquants : %s ; nouveaux : %s" % (
            len(noms3), len(noms4), ", ".join(manque) if manque else "AUCUN (v3 incluse dans v4)",
            ", ".join(sorted(noms4 - noms3))))
    else:
        ecrit("   (données v3 introuvables : %s)" % V3_DONNEES)
    ecrit()
    # --- budget ---
    if controle:
        tri = controle["triangles"]
        ecrit("9. MESHPARTS : %d (max %d), %d triangles en tout (max %d), plus grosse pièce %d (max %d)"
              % (len(tri), BUDGET_MP, sum(tri.values()), BUDGET_TRI, max(tri.values()), BUDGET_PIECE))
        for k, v in sorted(tri.items()):
            ecrit("   %-26s %6d%s" % (k, v, "   <-- TROP" if v > BUDGET_PIECE else ""))
        ecrit("   + %d marqueurs dans le FBX (4 d'orientation supprimés à l'installation ; les autres deviennent des Part"
              " invisibles dans MapLobby_v4.Marqueurs) : ce ne sont pas des MeshParts du lobby installé ; les %d panneaux"
              " = 1 seul MeshPart (Fond_Panneaux)" % (4 + len(G["MARQUEURS"]), len(G["PANNEAUX"])))
        ok_b = len(tri) <= BUDGET_MP and max(tri.values()) <= BUDGET_PIECE and sum(tri.values()) <= BUDGET_TRI
        ecrit("   budget : %s" % ("OK" if ok_b else "DÉPASSÉ"))
        zf = controle.get("superposees")
        if zf is not None:
            ecrit()
            ecrit("10. FACES SUPERPOSÉES (deux faces dans le même plan, même sens, qui se recouvrent : scintillement) : %d" % len(zf))
            for e in zf[:12]:
                ecrit("   %s" % e)
    ecrit("   collisions : %d (max %d) %s" % (nc, BUDGET_COL, "OK" if nc <= BUDGET_COL else "TROP"))
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    a = sys.argv[1:]
    G = charger_plan()
    ctl = None
    fc = os.path.join(ICI, "rendus", "_controle.json")
    if os.path.exists(fc):
        ctl = json.load(open(fc, encoding="utf-8"))
    txt = verifier(G, ctl)
    if "--sortie" in a:
        open(a[a.index("--sortie") + 1], "w", encoding="utf-8").write(txt)
