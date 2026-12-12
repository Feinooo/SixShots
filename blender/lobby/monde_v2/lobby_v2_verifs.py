# Contrôles automatiques du LOBBY v2 (sur le plan de lobby_v2.py : collisions exactes, apparitions, zones, panneaux).
#   - apparitions libres (boîte 4 x 5,5 x 4) ; points d'interaction libres et atteints À PIED depuis les apparitions
#     (marches de 1 stud au plus), distance de marche (grille de 0,5 stud, 8 voisins)
#   - passages plus étroits que 4 studs entre deux collisions qui ne se touchent pas, là où l'on peut aller (même en
#     sautant) ; formes exactes : boîtes droites, boîtes tournées, cylindres
#   - seuils des portails libres, dessus des socles libres, caisses de décor dans leur collision de pile
#   - incrustations du sol (qui se chevauchent / cachées sous un objet), panneaux vus depuis l'apparition
#   - triangles par MeshPart, nombre de MeshParts, collisions (triangles et faces superposées : rendus/_controle.json,
#     écrit par lobby_v2_rendus.py en arrière-plan)
# usage : python -I lobby_v2_verifs.py [--sortie verifs.txt]
import json, math, os, sys
from collections import deque
import heapq
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v2"
TETE = 5.5          # hauteur libre pour se tenir debout
MARCHE = 1.0        # marche franchie en marchant
SAUT = 4.1          # marche franchie en sautant (saut réel ~6,6 : marge)
RAYON_PERSO = 1.0   # demi-largeur du perso (2 studs de large)

def charger_plan():
    P = os.path.join(ICI, "lobby_v2.py")
    G = {"__name__": "plan"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
    return G

# ---------------------------------------------------------------------------------------------------------
# formes : chaque collision -> (polygone convexe 2D, z0, z1, type, données)
# ---------------------------------------------------------------------------------------------------------
def formes(G):
    out = []
    for fam, zone, t, d in G["solides_collision"]():
        if t == "box":
            x0, x1, y0, y1, z0, z1 = d
            poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        elif t == "boxr":
            cx, cy, cz, sx, sy, sz, a = d
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            poly = [(cx + u * c - v * s, cy + u * s + v * c) for (u, v) in
                    ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2))]
            z0, z1 = cz - sz / 2, cz + sz / 2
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
    # sens du polygone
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
        """cases bloquées pour quelqu'un dont les pieds sont à la hauteur L"""
        m = np.zeros(s.X.shape, bool)
        for f, mk in zip(s.F, s.masques):
            if f["z1"] > L + marche + 0.05 and f["z0"] < L + TETE:
                m |= mk
        return m

    def niveaux(s):
        """hauteurs où l'on peut se tenir : 0 (sol) + dessus des collisions (sous la tête : rien)"""
        hs = {0.0}
        for f in s.F:
            if f["fam"] != "sol":
                hs.add(round(f["z1"], 3))
        return sorted(hs)

def eroder(m, r, pas):
    """m (libre) érodé par un disque de rayon r : centres possibles d'un disque libre"""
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
    """{niveau: masque des cases où le CENTRE du perso peut se tenir à ce niveau}"""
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
        # au niveau du sol, les dessus bas (place : 1, marche : 0,5) se franchissent en marchant : ils comptent avec le sol
        if L <= MARCHE + 0.05:
            if L > 0.0:
                continue
        libre = ~gr.obstacle(L, marche=MARCHE)
        centres = eroder(libre & gr.dedans, RAYON_PERSO, gr.pas)
        if L > 0:
            centres &= appui
        if centres.any():
            out[L] = centres
    return out

def parcours(gr, surf, departs, saut):
    """distance de marche (Dijkstra, 8 voisins) depuis les départs ; saut = plus haute marche franchie vers le haut"""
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
    """{niveau: masque} des cases atteintes depuis les départs, en marchant sur chaque niveau et en passant d'un
    niveau à l'autre (montée de saut au plus, descente libre) à moins de portee studs"""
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
    """True si la boîte (x ± m, y ± m, z0..z1) touche une collision (sauf : centre (x, y) du cylindre de la vitrine
    elle-même, qui monte jusqu'au-dessus de l'objet exposé)"""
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

def dessus_en(F, x, y):
    return [f["z1"] for f in F if point_dans_convexe((x, y), f["poly"])]

renfoncements = []

def passages_etroits(G, F, gr, surf, atteint):
    """paires de collisions (obstacles à un niveau où l'on va) séparées de 0 à 4 studs, milieu atteint"""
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
                # le milieu doit être un vrai vide, au bord d'une zone où l'on va
                i = int(round((mil[1] - gr.cs[0]) / gr.pas))
                j = int(round((mil[0] - gr.cs[0]) / gr.pas))
                if not (0 <= i < len(gr.cs) and 0 <= j < len(gr.cs)):
                    continue
                if not libre[i, j]:
                    continue
                k = int(math.ceil(2.5 / gr.pas))
                if ok[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1].any():
                    e = (L, round(d, 2), A["zone"], A["fam"], [round(v, 1) for v in mil], B["zone"], B["fam"])
                    # renfoncement contre le mur : le vide entre les deux a moins de 1 stud de profondeur (le milieu
                    # touche presque la collision du mur) : ce n'est pas un passage, on ne peut pas y entrer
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
        if f["z0"] <= 0.05 and f["z1"] > 0.3 and f["fam"] != "sol":
            occ |= masque(f, X, Y)
    return float((compte > 1).sum() * pas * pas), float(((compte > 0) & occ).sum() * pas * pas), float((compte > 0).sum() * pas * pas)

def vu_depuis(F, oeil, cible, ignore=0.6):
    """True si aucun obstacle ne coupe le rayon oeil -> cible (échantillonné ; on ignore le dernier bout)"""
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

def verifier(G, controle=None, pas=0.5):
    L = []
    ecrit = lambda s="": (L.append(s), print(s))
    F = formes(G)
    nc = len(G["collisions"]())
    from collections import Counter
    types = Counter(f["t"] for f in F)
    xs = [p[0] for p in G["COINS"]]
    ys = [p[1] for p in G["COINS"]]
    ecrit("LOBBY v2 — contrôles automatiques (lobby_v2.py)")
    ecrit("sol jouable : enceinte à %d pans, de x %.1f à %.1f et de y %.1f à %.1f (%.0f x %.0f studs) ; %d pièces, "
          "%d collisions (%d boîtes droites, %d boîtes tournées, %d cylindres), %d marqueurs"
          % (len(G["PANS"]), min(xs), max(xs), min(ys), max(ys), max(xs) - min(xs), max(ys) - min(ys),
             len(G["PIECES"]), nc, types["box"], types["boxr"], types["cyl"], len(G["MARQUEURS"])))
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
        haut, G["H_MUR"] + G["H_CORN"], "personne ne sort de l'enceinte" if haut + 7.5 < G["H_MUR"] else "ATTENTION"))
    ecrit("   rampes : aucune ; marches : place (0,5 puis 1,0) ; plus haute marche à pied : %g stud" % MARCHE)
    ecrit()
    # --- points d'interaction ---
    ecrit("3. POINTS D'INTERACTION (Marqueur_Zone_*) : libres (3 x 5,5 x 3), atteints à pied, distances")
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
    for nom, m in G["PORTAILS"].items():
        x, y, z = m["pos"]
        sx, sy, sz = m["taille"]
        rx, ry = m["regard"][:2]
        ux, uy = ry, -rx
        pts = [(x + ux * a + rx * b, y + uy * a + ry * b) for a in (-sx / 2 + 0.05, 0, sx / 2 - 0.05) for b in (-sz / 2 + 0.05, 0, sz / 2 - 0.05)]
        libre = not any(touche(F, px, py, z - sy / 2 + 0.05, z + sy / 2) for (px, py) in pts)
        devant = not any(touche(F, x + rx * (sz / 2 + 0.6) + ux * a, y + ry * (sz / 2 + 0.6) + uy * a, 0.05, 5.0) for a in (-2, 0, 2))
        ecrit("   volume du seuil %s (%g x %g x %g) : %s%s" % (nom, sx, sy, sz,
              "libre (aucune collision dedans)" if libre else "TOUCHE UNE COLLISION",
              "" if nom != "Portail_Classe" else " ; derrière la grille fermée (collision « Grille », à retirer pour ouvrir)"))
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
    # --- socles, décor ---
    ecrit("5. SOCLES, VITRINES, DÉCOR")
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
    px, py, pz = G["PRESENTOIR"][0]
    libre = not touche(F, px, py, pz - 1.5, pz + 1.5, 1.5, sauf=(px, py))
    ecrit("   Presentoir_Arme         arme à %.1f du sol, %s, à %.1f du centre" % (pz, "libre" if libre else "GÊNÉ", math.hypot(px, py)))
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
    # --- incrustations ---
    dbl, cach, surf_inc = incrustations(G, F)
    ecrit("6. INCRUSTATIONS DU SOL : %d pièces, %.0f studs² ; qui se chevauchent : %.1f studs² ; cachées sous un objet : %.1f studs²"
          % (len(G["COUPES_SOL"]), surf_inc, dbl, cach))
    ecrit()
    # --- panneaux ---
    oeil = (0.0, -7.6, 1.0 + 4.5)
    ecrit("7. ENSEIGNES, TABLEAUX, ÉCRANS (taille, hauteur du centre, distance et angle vus du centre de la place, "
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
    # --- budget ---
    if controle:
        tri = controle["triangles"]
        ecrit("8. MESHPARTS : %d (max 60), %d triangles en tout (max 90 000), plus grosse pièce %d (max 15 000)"
              % (len(tri), sum(tri.values()), max(tri.values())))
        for k, v in sorted(tri.items()):
            ecrit("   %-26s %6d%s" % (k, v, "   <-- TROP" if v > 15000 else ""))
        ecrit("   + %d marqueurs dans le FBX (4 d'orientation supprimés à l'installation ; les autres deviennent des Part"
              " invisibles dans MapLobby_v2.Marqueurs) : ce ne sont pas des MeshParts du lobby installé"
              % (4 + sum(1 for m in G["MARQUEURS"] if m["nom"] not in G["PANNEAUX"])))
        ok_b = len(tri) <= 60 and max(tri.values()) <= 15000 and sum(tri.values()) <= 90000
        ecrit("   budget : %s" % ("OK" if ok_b else "DÉPASSÉ"))
        zf = controle.get("superposees")
        if zf is not None:
            ecrit()
            ecrit("9. FACES SUPERPOSÉES (deux faces dans le même plan, même sens, qui se recouvrent : scintillement) : %d" % len(zf))
            for e in zf[:12]:
                ecrit("   %s" % e)
    ecrit("   collisions : %d (max 220) %s" % (nc, "OK" if nc <= 220 else "TROP"))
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
