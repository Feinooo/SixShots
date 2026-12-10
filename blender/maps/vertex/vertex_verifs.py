# Contrôles automatiques de la map VERTEX (sur le plan de map_vertex.py : collisions exactes, spawns, barils).
#   - spawns libres (boîte 4 x 5,5 x 4) et barils libres (4 x 5 x 4), distances entre spawns
#   - chevauchements visuels (faces superposées) et pieds enterrés bien dans le sol
#   - surfaces où l'on peut se tenir + atteignables (marche, saut de 4, chute), lignes de vue entre yeux (4,5 studs
#     au-dessus du sol) : plus longue ligne dégagée, et ce que voit chaque spawn
#   - passages plus étroits que 4 studs entre deux collisions
# usage : python -I vertex_verifs.py [--pas 4] [--sortie verifs.txt]       (triangles : écrits par vertex_rendus.py)
import json, math, os, sys
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\maps\vertex"
OEIL = 4.5
SAUT = 4.1          # marche franchissable en sautant (saut réel ~6,6 ; une caisse de 4 se monte)
TETE = 5.5          # hauteur libre pour se tenir debout

def charger_plan():
    P = os.path.join(ICI, "map_vertex.py")
    G = {"__name__": "plan"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
    return G

# ---------------------------------------------------------------------------------------------------------
def solides(G):
    """boîtes (N, 6) et rampes [(b, haut)] de collision, en repère Blender"""
    bx, rp = [], []
    for fam, t, b, haut in G["solides_collision"]():
        (bx if t == "box" else rp).append((b, haut) if t == "rampe" else b)
    return np.array(bx, float), rp

def hauteur_rampe(b, haut, x, y):
    x0, x1, y0, y1, zb, zh = b
    if haut == "+x":
        f = (x - x0) / (x1 - x0)
    elif haut == "-x":
        f = (x1 - x) / (x1 - x0)
    elif haut == "+y":
        f = (y - y0) / (y1 - y0)
    else:
        f = (y1 - y) / (y1 - y0)
    return zb + (zh - zb) * min(max(f, 0.0), 1.0)

def marches_rampe(b, haut, n=8):
    # une rampe vue par les lignes de vue = n marches SOUS la pente (prudent : une ligne qui rase la pente passe)
    x0, x1, y0, y1, zb, zh = b
    out = []
    for i in range(n):
        a, c = i / n, (i + 1) / n
        z = zb + (zh - zb) * a          # dessus de la marche = bas de la tranche
        if haut == "+x":
            out.append((x0 + (x1 - x0) * a, x1, y0, y1, zb, z if i else zb))
        elif haut == "-x":
            out.append((x0, x1 - (x1 - x0) * a, y0, y1, zb, z if i else zb))
        elif haut == "+y":
            out.append((x0, x1, y0 + (y1 - y0) * a, y1, zb, z if i else zb))
        else:
            out.append((x0, x1, y0, y1 - (y1 - y0) * a, zb, z if i else zb))
    return [m for m in out if m[5] > m[4]]

def libre(boites, rampes, b, marge=0.0):
    """aucun solide dans la boîte b ; renvoie la liste des solides gênants"""
    x0, x1, y0, y1, z0, z1 = b
    gene = []
    for c in boites:
        if c[0] < x1 - marge and c[1] > x0 + marge and c[2] < y1 - marge and c[3] > y0 + marge and c[4] < z1 and c[5] > z0:
            gene.append(("box", tuple(c)))
    for rb, haut in rampes:
        a0, a1, b0, b1 = max(x0, rb[0]), min(x1, rb[1]), max(y0, rb[2]), min(y1, rb[3])
        if a0 < a1 and b0 < b1:
            zmax = max(hauteur_rampe(rb, haut, x, y) for x in (a0, a1) for y in (b0, b1))
            if rb[4] < z1 and zmax > z0:
                gene.append(("rampe", rb))
    return gene

# ---------------------------------------------------------------------------------------------------------
def surfaces(G, boites, rampes, pas):
    """cellules (x, y, h) où l'on peut se tenir (sol + 5,5 de hauteur libre), dans l'arène"""
    D = G["D"]
    pts = []
    cs = np.arange(-D + pas / 2, D, pas)
    for x in cs:
        for y in cs:
            dessus = []
            for c in boites:
                if c[0] < x < c[1] and c[2] < y < c[3]:
                    dessus.append(c[5])
            for rb, haut in rampes:
                if rb[0] < x < rb[1] and rb[2] < y < rb[3]:
                    dessus.append(hauteur_rampe(rb, haut, x, y))
            for h in sorted(set(round(v, 3) for v in dessus)):
                col = [c for c in boites if c[0] < x < c[1] and c[2] < y < c[3] and c[4] < h + TETE and c[5] > h + 0.05]
                colr = [1 for rb, haut in rampes if rb[0] < x < rb[1] and rb[2] < y < rb[3] and rb[4] < h + TETE
                        and hauteur_rampe(rb, haut, x, y) > h + 0.05]
                if not col and not colr:
                    pts.append((float(x), float(y), float(h)))
    return pts

def atteignables(pts, departs, pas):
    idx = {}
    for i, (x, y, h) in enumerate(pts):
        idx.setdefault((round(x, 2), round(y, 2)), []).append(i)
    vu = set()
    pile = []
    for (x, y, h) in departs:
        cle = (round(math.floor((x) / pas) * pas + pas / 2, 2), round(math.floor((y) / pas) * pas + pas / 2, 2))
        for i in idx.get(cle, []):
            if abs(pts[i][2] - h) < 0.6:
                pile.append(i)
    while pile:
        i = pile.pop()
        if i in vu:
            continue
        vu.add(i)
        x, y, h = pts[i]
        for dx, dy, saut in ((pas, 0, 0), (-pas, 0, 0), (0, pas, 0), (0, -pas, 0),
                             (2 * pas, 0, 1), (-2 * pas, 0, 1), (0, 2 * pas, 1), (0, -2 * pas, 1)):
            for j in idx.get((round(x + dx, 2), round(y + dy, 2)), []):
                if j not in vu and pts[j][2] - h <= SAUT:
                    pile.append(j)
    return sorted(vu)

def segments_bloques(A, B, boites):
    """A, B : (n, 3) ; True si le segment A-B traverse une boîte (méthode des dalles)"""
    d = B - A
    lo, hi = boites[:, [0, 2, 4]] + 0.02, boites[:, [1, 3, 5]] - 0.02
    res = np.zeros(len(A), bool)
    with np.errstate(divide="ignore", invalid="ignore"):
        inv = 1.0 / np.where(np.abs(d) < 1e-9, 1e-9, d)
    for k0 in range(0, len(boites), 64):
        l, h = lo[k0:k0 + 64][None], hi[k0:k0 + 64][None]
        t1 = (l - A[:, None, :]) * inv[:, None, :]
        t2 = (h - A[:, None, :]) * inv[:, None, :]
        tmin = np.minimum(t1, t2).max(-1)
        tmax = np.maximum(t1, t2).min(-1)
        res |= ((tmax >= np.maximum(tmin, 0)) & (tmin <= 1)).any(-1)
    return res

BUSTE = 1.5         # le buste est 1,5 sous les yeux (3 studs du sol)

def lignes_de_vue(P, boites_vue, dmin, rayon=0.0, nmax=12, buste=False):
    """plus longues lignes œil-œil dégagées (distance > dmin) entre les points P (n, 3) déjà à hauteur d'œil ;
    rayon > 0 : il faut que le « tube » (ligne centrale + 2 lignes décalées de ±rayon à l'horizontale) passe :
    on voit tout le corps, ce n'est pas un rayon qui rase deux arêtes"""
    n = len(P)
    I, J = np.triu_indices(n, 1)
    dist = np.linalg.norm(P[I] - P[J], axis=1)
    m = dist > dmin
    I, J, dist = I[m], J[m], dist[m]
    o = np.argsort(-dist)
    I, J, dist = I[o], J[o], dist[o]
    vues = []
    for k0 in range(0, len(I), 4000):
        sl = slice(k0, k0 + 4000)
        A, B = P[I[sl]], P[J[sl]]
        bl = segments_bloques(A, B, boites_vue)
        if rayon > 0:
            dv = B - A
            n = np.stack([-dv[:, 1], dv[:, 0], np.zeros(len(dv))], 1)
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            for sgn in (-1, 1):
                bl |= segments_bloques(A + sgn * rayon * n, B + sgn * rayon * n, boites_vue)
        if buste:
            # « on voit le joueur en entier » : il faut aussi voir le buste de l'autre (dans les deux sens) ;
            # un couvert de 4 (caisse, muret) posé sur la ligne cache donc le corps d'au moins un des deux
            bas = np.array([0.0, 0.0, BUSTE])
            bl |= segments_bloques(A, B - bas, boites_vue)
            bl |= segments_bloques(B, A - bas, boites_vue)
        for a, b, d, x in zip(I[sl], J[sl], dist[sl], bl):
            if not x:
                vues.append((float(d), int(a), int(b)))
        if len(vues) >= nmax:
            break
    return vues

def ecarts_etroits(G, boites, rampes, pts):
    """paires de collisions qui laissent un passage de 0 à 4 studs à un niveau où l'on marche"""
    D = G["D"]
    niveaux = sorted(set(round(h, 3) for (_, _, h) in pts if abs(h - round(h)) < 1e-6))
    sol_ici = {}
    for (x, y, h) in pts:
        sol_ici.setdefault(round(h, 3), []).append((x, y))
    objets = [tuple(c) for c in boites] + [tuple(rb) for rb, _ in rampes]
    soucis = []
    for zf in niveaux:
        if zf not in (0.0, -4.0, 8.0, 4.0):
            continue
        obst = [o for o in objets if o[4] < zf + TETE and o[5] > zf + 1.05]
        for i in range(len(obst)):
            a = obst[i]
            for j in range(i + 1, len(obst)):
                b = obst[j]
                gx = max(b[0] - a[1], a[0] - b[1], 0.0)
                gy = max(b[2] - a[3], a[2] - b[3], 0.0)
                g = math.hypot(gx, gy)
                if 1e-6 < g < 4 - 1e-6:
                    # milieu du passage : y a-t-il un sol à ce niveau ?
                    mx = (max(a[0], b[0]) + min(a[1], b[1])) / 2 if gx == 0 else ((a[1] + b[0]) / 2 if b[0] >= a[1] else (b[1] + a[0]) / 2)
                    my = (max(a[2], b[2]) + min(a[3], b[3])) / 2 if gy == 0 else ((a[3] + b[2]) / 2 if b[2] >= a[3] else (b[3] + a[2]) / 2)
                    if abs(mx) >= D or abs(my) >= D:
                        continue
                    proche = any(abs(px - mx) <= 2.5 and abs(py - my) <= 2.5 for (px, py) in sol_ici.get(zf, []))
                    if proche:
                        soucis.append((zf, round(g, 2), a, b))
    return soucis

def enterrements(G):
    """les pieds enterrés (visuel) doivent être DANS le sol, jamais au-dessus de la fosse ou d'une rampe taillée"""
    sol = [b for (fam, t, b, h) in G["solides_collision"]() if fam == "sol" and t == "box"]
    soucis = []
    for p in G["PIECES"]:
        if p["colli"] or p["t"] != "box":
            continue
        zb = G["bas_visuel"](p)
        x0, x1, y0, y1, z0, z1 = p["b"]
        if zb >= z0:
            continue
        for fx in np.linspace(x0, x1, 9):
            for fy in np.linspace(y0, y1, 9):
                fx, fy = float(fx), float(fy)
                if any(t[0] < fx < t[1] and t[2] < fy < t[3] and t[4] < z0 - 0.5 < t[5] for t in p["trous"]):
                    continue
                if not any(s[0] - 1e-6 <= fx <= s[1] + 1e-6 and s[2] - 1e-6 <= fy <= s[3] + 1e-6 and s[4] <= zb + 1e-6 and s[5] >= z0 - 1e-6 for s in sol):
                    if not (abs(fx) >= G["D"] or abs(fy) >= G["D"]):
                        soucis.append((p["fam"], p["b"], (round(fx, 2), round(fy, 2))))
                        break
            else:
                continue
            break
    return soucis

# ---------------------------------------------------------------------------------------------------------
def verifier(G, triangles=None, pas=4.0):
    L = []
    ecrit = lambda s="": (L.append(s), print(s))
    boites, rampes = solides(G)
    D = G["D"]
    ecrit("VERTEX — contrôles automatiques (map_vertex.py)")
    ecrit("arène %d x %d (demi = %d), %d pièces, %d collisions (%d boîtes, %d rampes)"
          % (2 * D, 2 * D, D, len(G["PIECES"]), len(boites) + len(rampes), len(boites), len(rampes)))
    ecrit()
    # --- spawns ---
    sp = G["SPAWNS"]
    ok = 0
    ecrit("1. POINTS D'APPARITION (boîte libre 4 x 5,5 x 4 centrée à sol + 3,2)")
    for (x, y, h) in sp:
        g = libre(boites, rampes, (x - 2, x + 2, y - 2, y + 2, h + 3.2 - 2.75, h + 3.2 + 2.75))
        appui = any(c[0] <= x <= c[1] and c[2] <= y <= c[3] and abs(c[5] - h) < 1e-6 for c in boites)
        ok += (not g) and appui
        if g or not appui:
            ecrit("   PROBLÈME spawn (%g, %g, %g) : %s" % (x, y, h, g or "pas de sol dessous"))
    ecrit("   spawns libres : %d/%d" % (ok, len(sp)))
    dmin, paire = 1e9, None
    for i in range(len(sp)):
        for j in range(i + 1, len(sp)):
            d = math.dist(sp[i], sp[j])
            if d < dmin:
                dmin, paire = d, (sp[i], sp[j])
    ecrit("   distance mini entre deux spawns : %.1f studs (%s - %s) %s" % (dmin, paire[0], paire[1], "OK" if dmin >= 25 else "TROP PRÈS"))
    ecrit()
    # --- barils ---
    ecrit("2. BARILS (boîte libre 4 x 5 x 4, pas dans un spawn, pas collés à l'enceinte)")
    okb = 0
    for (x, y, h) in G["BARILS"]:
        g = libre(boites, rampes, (x - 2, x + 2, y - 2, y + 2, h + 0.05, h + 5))
        ds = min(math.dist((x, y), s[:2]) for s in sp)
        dm = D - max(abs(x), abs(y))
        bon = not g and ds >= 8 and dm >= 6
        okb += bon
        ecrit("   baril (%g, %g, %g) : %s, spawn le plus proche %.1f, enceinte à %.1f" % (x, y, h, "libre" if not g else g, ds, dm))
    ecrit("   barils libres : %d/%d" % (okb, len(G["BARILS"])))
    ecrit()
    # --- chevauchements / enterrements ---
    ch = G["verifier_chevauchements"]()
    ecrit("3. CHEVAUCHEMENTS VISUELS (faces superposées) : %d" % len(ch))
    for c in ch[:10]:
        ecrit("   %s" % (c,))
    en = enterrements(G)
    ecrit("   pieds enterrés hors du sol (au-dessus de la fosse / d'une rampe) : %d" % len(en))
    for c in en[:10]:
        ecrit("   %s" % (c,))
    ecrit()
    # --- surfaces / atteignables ---
    pts = surfaces(G, boites, rampes, pas)
    acc = atteignables(pts, sp, pas)
    P = np.array([pts[i] for i in acc])
    T = lambda v: "(%g, %g, %g)" % tuple(round(float(c), 1) for c in v)
    niv = {}
    for (_, _, h) in P:
        niv[round(h, 1)] = niv.get(round(h, 1), 0) + 1
    hors = [pts[i] for i in range(len(pts)) if i not in set(acc)]
    ecrit("4. SURFACES OÙ L'ON PEUT SE TENIR (grille de %g) : %d atteignables depuis les spawns" % (pas, len(acc)))
    ecrit("   par hauteur : " + ", ".join("%g : %d" % (k, v) for k, v in sorted(niv.items()) if v >= 3))
    hauts = sorted(set(round(p[2], 1) for p in hors if p[2] > 0.5))
    ecrit("   dessus non atteignables (toits de murs, Sommet...) à : %s" % hauts)
    ecrit()
    # --- lignes de vue ---
    vue = [tuple(c) for c in boites]
    for rb, haut in rampes:
        vue += marches_rampe(rb, haut)
    vue = np.array(vue, float)
    Y = P.copy()
    Y[:, 2] += OEIL
    ecrit("5. LIGNES DE VUE (œil à 4,5 studs du sol, entre deux endroits atteignables, grille de %g)" % pas)
    bas = P[:, 2] <= 0.5
    if bas.sum() > 1:
        Pb = P[bas]
        lvs = lignes_de_vue(Y[bas], vue, 60, rayon=1.0, nmax=6, buste=True)
        if lvs:
            d, a, b = lvs[0]
            ecrit("   AU SOL (ou dans la fosse), joueur vu en entier (yeux ±1 stud + buste, dans les deux sens) : %.1f studs"
                  "  de %s à %s  %s" % (d, T(Pb[a]), T(Pb[b]), "OK (<= 150)" if d <= 150.5 else "TROP LONGUE"))
            for d, a, b in lvs[1:6]:
                ecrit("      puis %.1f  %s -> %s" % (d, T(Pb[a]), T(Pb[b])))
        lvs = lignes_de_vue(Y[bas], vue, 60, rayon=1.0, nmax=1)
        if lvs:
            d, a, b = lvs[0]
            ecrit("   au sol, tête seule (œil à œil, sans compter les couverts de 4 qui cachent le corps) : %.1f studs  de %s à %s"
                  % (d, T(Pb[a]), T(Pb[b])))
    lv = lignes_de_vue(Y, vue, 60, rayon=1.0, buste=True)
    if lv:
        d, a, b = lv[0]
        ecrit("   en comptant les hauteurs (estrades, plateformes), joueur vu en entier : %.1f studs  de %s à %s  %s"
              % (d, T(P[a]), T(P[b]), "(depuis une hauteur : pas de limite stricte)" if max(P[a][2], P[b][2]) > 0.5 else ""))
        for d, a, b in lv[1:6]:
            ecrit("      puis %.1f  %s -> %s" % (d, T(P[a]), T(P[b])))
    else:
        ecrit("   aucune ligne dégagée de plus de 60 studs")
    lv0 = lignes_de_vue(Y, vue, 60, rayon=0.0, nmax=1)
    if lv0:
        d, a, b = lv0[0]
        ecrit("   (mesure stricte, un seul rayon qui rase les arêtes : %.1f studs de %s à %s ; GRIDLOCK : 265,9)" % (d, T(P[a]), T(P[b])))
    # ce que voit chaque spawn (plus loin point visible, autres spawns visibles)
    S = np.array([(x, y, h + OEIL) for (x, y, h) in sp], float)
    bas_ = np.array([0.0, 0.0, BUSTE])
    ecrit("   depuis chaque spawn (4 dessinés, les autres sont leurs rotations), joueur vu en entier (yeux + buste) :")
    ecrit("   point visible le plus loin / autres spawns d'où l'on voit en entier un joueur posé sur ce spawn")
    for i in range(4):
        A = np.repeat(S[i:i + 1], len(Y), 0)
        bl = segments_bloques(A, Y, vue) | segments_bloques(A, Y - bas_, vue) | segments_bloques(Y, A - bas_, vue)
        dv = np.linalg.norm(Y - S[i], axis=1)
        dv[bl] = 0
        A2 = np.repeat(S[i:i + 1], len(S), 0)
        bl2 = segments_bloques(A2, S, vue) | segments_bloques(S, A2 - bas_, vue)
        nvis = int((~bl2).sum()) - 1
        ecrit("      spawn %s : %.0f studs, vu en entier depuis %d autre(s) spawn(s)" % (sp[i], dv.max(), nvis))
    ecrit()
    # --- passages étroits ---
    ec = ecarts_etroits(G, boites, rampes, [pts[i] for i in acc])
    ecrit("6. PASSAGES DE MOINS DE 4 STUDS entre deux collisions (là où l'on marche) : %d" % len(ec))
    for e in ec[:12]:
        ecrit("   niveau %g : écart %g entre %s et %s" % e)
    ecrit()
    if triangles:
        ecrit("7. TRIANGLES PAR PIÈCE (MeshParts) : %d pièces, %d triangles en tout (max 150 000)" % (len(triangles), sum(triangles.values())))
        for k, v in sorted(triangles.items()):
            ecrit("   %-18s %6d%s" % (k, v, "   <-- TROP (max 15 000)" if v > 15000 else ""))
        ecrit("   budget : %s" % ("OK" if len(triangles) <= 60 and max(triangles.values()) <= 15000 and sum(triangles.values()) <= 150000 else "DÉPASSÉ"))
    nc = len(G["collisions"]())
    ecrit("   collisions : %d (max 350) %s" % (nc, "OK" if nc <= 350 else "TROP"))
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    a = sys.argv[1:]
    pas = float(a[a.index("--pas") + 1]) if "--pas" in a else 4.0
    G = charger_plan()
    tri = None
    ft = os.path.join(ICI, "rendus", "_triangles.json")
    if os.path.exists(ft):
        tri = json.load(open(ft, encoding="utf-8"))
    txt = verifier(G, tri, pas)
    if "--sortie" in a:
        open(a[a.index("--sortie") + 1], "w", encoding="utf-8").write(txt)
