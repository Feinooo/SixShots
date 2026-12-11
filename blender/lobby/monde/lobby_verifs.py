# Contrôles automatiques du LOBBY (sur le plan de lobby.py : collisions exactes, apparitions, zones, panneaux).
#   - apparitions libres (boîte 4 x 5,5 x 4) et points d'interaction libres, atteignables À PIED depuis l'apparition
#     (marches de 1 stud au plus, sans sauter), distance de marche depuis l'apparition
#   - chevauchements visuels (faces superposées), incrustations du sol (qui se chevauchent / cachées sous un objet)
#   - passages plus étroits que 4 studs entre deux collisions, là où l'on marche (coins où l'on reste coincé)
#   - dessus des socles libres, caisses de décor (place libre), panneaux (hauteur, taille, vus depuis l'apparition)
#   - triangles par MeshPart, nombre de MeshParts, collisions
# usage : python -I lobby_verifs.py [--sortie verifs.txt]      (triangles : écrits par lobby_rendus.py)
import json, math, os, sys
from collections import deque
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde"
TETE = 5.5          # hauteur libre pour se tenir debout
MARCHE = 1.0        # marche franchie en marchant
SAUT = 4.1          # marche franchie en sautant (saut réel ~6,6)

def charger_plan():
    P = os.path.join(ICI, "lobby.py")
    G = {"__name__": "plan"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
    return G

def solides(G):
    bx, cy = [], []
    for fam, zone, t, d in G["solides_collision"]():
        if t == "box":
            bx.append(d)
        elif t == "cyl":
            cy.append(d)
        else:
            raise ValueError("pas de rampe prévue dans le lobby")
    return np.array(bx, float), np.array(cy, float).reshape(-1, 5)

def dans_solide(B, C, x, y, z0, z1, m=0.0):
    """True si la boîte verticale (x ± m, y ± m, z0..z1) touche une collision"""
    if len(B) and np.any((B[:, 0] < x + m) & (B[:, 1] > x - m) & (B[:, 2] < y + m) & (B[:, 3] > y - m) & (B[:, 4] < z1) & (B[:, 5] > z0)):
        return True
    if len(C):
        qx = np.clip(x, C[:, 0] - m, C[:, 0] + m)
        dx = np.maximum(np.abs(C[:, 0] - x) - m, 0)
        dy = np.maximum(np.abs(C[:, 1] - y) - m, 0)
        if np.any((np.hypot(dx, dy) < C[:, 2]) & (C[:, 3] < z1) & (C[:, 4] > z0)):
            return True
    return False

def dessus_en(B, C, x, y):
    h = list(B[(B[:, 0] < x) & (B[:, 1] > x) & (B[:, 2] < y) & (B[:, 3] > y), 5]) if len(B) else []
    if len(C):
        h += list(C[np.hypot(C[:, 0] - x, C[:, 1] - y) < C[:, 2], 4])
    return h

def surfaces(G, B, C, pas):
    D = G["D"]
    cs = np.arange(-D + pas / 2, D, pas)
    pts = {}
    for x in cs:
        for y in cs:
            for h in sorted(set(round(v, 3) for v in dessus_en(B, C, x, y))):
                if not dans_solide(B, C, x, y, h + 0.05, h + TETE):
                    pts.setdefault((round(x, 3), round(y, 3)), []).append(h)
    return pts

def parcours(pts, departs, pas, marche):
    """distance de marche (BFS sur la grille) depuis les départs ; marche = plus haute marche franchie"""
    dist = {}
    file = deque()
    for (x, y, h) in departs:
        cle = (round(math.floor(x / pas) * pas + pas / 2, 3), round(math.floor(y / pas) * pas + pas / 2, 3))
        for hh in pts.get(cle, []):
            if abs(hh - h) < 0.6:
                dist[(cle, hh)] = 0.0
                file.append((cle, hh))
    while file:
        (c, h) = file.popleft()
        for dx, dy in ((pas, 0), (-pas, 0), (0, pas), (0, -pas)):
            n = (round(c[0] + dx, 3), round(c[1] + dy, 3))
            for hh in pts.get(n, []):
                if hh - h <= marche + 1e-6 and (n, hh) not in dist:
                    dist[(n, hh)] = dist[(c, h)] + pas
                    file.append((n, hh))
    return dist

def distance_a(dist, x, y, h, pas):
    best = None
    for ((cx, cy), hh), d in dist.items():
        if abs(hh - h) < 0.6 and abs(cx - x) <= pas and abs(cy - y) <= pas:
            dd = d + math.hypot(cx - x, cy - y)
            best = dd if best is None else min(best, dd)
    return best

def ecarts_etroits(G, B, C, pts):
    """paires de collisions qui laissent un passage de 0 à 4 studs à un niveau où l'on marche"""
    D = G["D"]
    sol_ici = {}
    for (c, hs) in pts.items():
        for h in hs:
            sol_ici.setdefault(round(h, 3), []).append(c)
    niveaux = [h for h, l in sol_ici.items() if len(l) >= 4]
    obj = [("b", tuple(b)) for b in B] + [("c", tuple(c)) for c in C]
    soucis = []
    for zf in niveaux:
        obst = [o for o in obj if (o[1][4] if o[0] == "b" else o[1][3]) < zf + TETE and (o[1][5] if o[0] == "b" else o[1][4]) > zf + MARCHE + 0.05]
        sol = np.array(sol_ici[zf])
        for i in range(len(obst)):
            for j in range(i + 1, len(obst)):
                (ta, a), (tb, b) = obst[i], obst[j]
                if ta == "b" and tb == "b":
                    gx = max(b[0] - a[1], a[0] - b[1], 0.0)
                    gy = max(b[2] - a[3], a[2] - b[3], 0.0)
                    g = math.hypot(gx, gy)
                    # un vrai couloir : les deux obstacles se font face sur au moins 1 stud (un écart en diagonale
                    # entre deux coins, ou un recoin ouvert d'un côté, n'enferme personne)
                    if gx > 0 and gy > 0:
                        continue
                    if gx > 0 and min(a[3], b[3]) - max(a[2], b[2]) < 1.0:
                        continue
                    if gy > 0 and min(a[1], b[1]) - max(a[0], b[0]) < 1.0:
                        continue
                    mx = (max(a[0], b[0]) + min(a[1], b[1])) / 2 if gx == 0 else ((a[1] + b[0]) / 2 if b[0] >= a[1] else (b[1] + a[0]) / 2)
                    my = (max(a[2], b[2]) + min(a[3], b[3])) / 2 if gy == 0 else ((a[3] + b[2]) / 2 if b[2] >= a[3] else (b[3] + a[2]) / 2)
                else:
                    if ta == "b":
                        (ta, a), (tb, b) = (tb, b), (ta, a)
                    cx, cy, r = a[:3]
                    if tb == "c":
                        d = math.hypot(b[0] - cx, b[1] - cy)
                        g = d - r - b[2]
                        k = (r + g / 2) / max(d, 1e-9)
                        mx, my = cx + (b[0] - cx) * k, cy + (b[1] - cy) * k
                    else:
                        qx, qy = min(max(cx, b[0]), b[1]), min(max(cy, b[2]), b[3])
                        d = math.hypot(qx - cx, qy - cy)
                        g = d - r
                        k = (r + g / 2) / max(d, 1e-9)
                        mx, my = cx + (qx - cx) * k, cy + (qy - cy) * k
                # le milieu du passage doit être un vrai vide (pas comblé par une 3e pièce)
                if 1e-6 < g < 4 - 1e-6 and abs(mx) < D and abs(my) < D and not dans_solide(B, C, mx, my, zf + 0.05, zf + TETE, 0.05):
                    if len(sol) and np.any((np.abs(sol[:, 0] - mx) <= 1.6) & (np.abs(sol[:, 1] - my) <= 1.6)):
                        soucis.append((zf, round(g, 2), ta, tuple(round(v, 2) for v in a), tb, tuple(round(v, 2) for v in b)))
    return soucis

def dans_poly(px, py, poly):
    """point (tableaux) dans un polygone (règle pair-impair)"""
    poly = np.asarray(poly)
    res = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        c = ((y0 > py) != (y1 > py)) & (px < (x1 - x0) * (py - y0) / (y1 - y0 + 1e-12) + x0)
        res ^= c
    return res

def incrustations(G, B, C, pas=0.2):
    D = G["D"]
    xs = np.arange(-D + pas / 2, D, pas)
    X, Y = np.meshgrid(xs, xs)
    compte = np.zeros(X.shape, np.int16)
    cachees = 0
    for loops in G["COUPES_SOL"]:
        m = dans_poly(X, Y, loops[0])
        if len(loops) > 1:
            m &= ~dans_poly(X, Y, loops[1])
        compte += m
    occ = np.zeros(X.shape, bool)
    for b in B:
        if b[4] <= 0.05 and b[5] > 0.3 and not (b[1] - b[0] >= 2 * D - 1 and b[3] - b[2] >= 2 * D - 1):
            occ |= (X > b[0]) & (X < b[1]) & (Y > b[2]) & (Y < b[3])
    for c in C:
        if c[3] <= 0.05:
            occ |= np.hypot(X - c[0], Y - c[1]) < c[2]
    double = int((compte > 1).sum())
    cachees = int(((compte > 0) & occ).sum())
    return double * pas * pas, cachees * pas * pas, int((compte > 0).sum()) * pas * pas

def verifier(G, triangles=None, pas=2.0):
    L = []
    ecrit = lambda s="": (L.append(s), print(s))
    B, C = solides(G)
    D = G["D"]
    nc = len(G["collisions"]())
    ecrit("LOBBY — contrôles automatiques (lobby.py)")
    ecrit("sol jouable %d x %d (demi = %d), %d pièces, %d collisions (%d boîtes, %d cylindres, 0 rampe), %d marqueurs"
          % (2 * D, 2 * D, D, len(G["PIECES"]), nc, len(B), len(C), len(G["MARQUEURS"])))
    ecrit()
    # --- apparitions ---
    sp = G["SPAWNS"]
    ok = 0
    ecrit("1. APPARITIONS (boîte libre 4 x 5,5 x 4 centrée à sol + 3,2, sol dessous)")
    for (x, y, h) in sp:
        libre = not dans_solide(B, C, x, y, h + 0.05, h + 5.5, 2.0)
        appui = any(abs(v - h) < 1e-6 for v in dessus_en(B, C, x, y))
        ok += libre and appui
        if not (libre and appui):
            ecrit("   PROBLÈME apparition (%g, %g, %g)" % (x, y, h))
    dmin = min(math.dist(sp[i], sp[j]) for i in range(len(sp)) for j in range(i + 1, len(sp)))
    ecrit("   apparitions libres : %d/%d ; écart mini entre deux : %.1f studs ; regard : nord (vers les portails)" % (ok, len(sp), dmin))
    ecrit()
    # --- surfaces / marche ---
    pts = surfaces(G, B, C, pas)
    a_pied = parcours(pts, sp, pas, MARCHE)
    en_sautant = parcours(pts, sp, pas, SAUT)
    tot = sum(len(v) for v in pts.values())
    ecrit("2. OÙ L'ON MARCHE (grille de %g studs) : %d cases où l'on tient debout ; %d atteintes À PIED (marches <= 1), %d en sautant"
          % (pas, tot, len(a_pied), len(en_sautant)))
    niv = {}
    for (c, h) in a_pied:
        niv[h] = niv.get(h, 0) + 1
    ecrit("   à pied, par hauteur : " + ", ".join("%g : %d" % (k, v) for k, v in sorted(niv.items())))
    jamais = sorted({float(round(h, 1)) for (c, hs) in pts.items() for h in hs if (c, h) not in en_sautant})
    ecrit("   dessus jamais atteints (toits, hauts de murs) : %s" % jamais[:12])
    ecrit("   rampes : aucune ; plus haute marche à pied : %g stud (tribune : 4 marches de 1)" % MARCHE)
    ecrit()
    # --- points d'interaction ---
    ecrit("3. POINTS D'INTERACTION (Marqueur_Zone_*) : libres (4 x 5,5 x 4), atteints à pied, distance depuis l'apparition")
    ecrit("   %-12s %-22s %-8s %-10s %s" % ("zone", "position (Blender x, y)", "libre", "à vol", "à pied (depuis la place)"))
    okz = 0
    for z, (pos, reg) in G["ZONES"].items():
        x, y, h = pos
        libre = not dans_solide(B, C, x, y, h + 0.05, h + 5.5, 1.5)
        d = distance_a(a_pied, x, y, h, pas)
        vol = math.hypot(x, y)
        okz += libre and d is not None
        ecrit("   %-12s (%6.1f, %6.1f)        %-8s %5.1f      %s" % (z, x, y, "oui" if libre else "NON", vol,
              "%.0f studs (%.1f s à 16 studs/s)" % (d, d / 16) if d is not None else "NON ATTEINT"))
    ecrit("   zones libres et atteintes à pied : %d/%d (objectif : toutes à moins de ~60 studs à vol d'oiseau)" % (okz, len(G["ZONES"])))
    for nom, (cx, larg) in G["PORTAILS"].items():
        libre = not dans_solide(B, C, cx, G["YF"] + 1.5, 0.05, 8.0, 0) and not any(
            dans_solide(B, C, cx + sx * (larg / 2 - 0.3), G["YF"] + sy, 0.05, 8.0, 0) for sx in (-1, 1) for sy in (0.2, 2.8))
        ecrit("   volume du seuil Portail_%s (%g x 8 x 3) : %s" % (nom, larg, "libre (aucune collision dedans)" if libre else "TOUCHE UNE COLLISION"))
    ecrit()
    # --- chevauchements / incrustations ---
    ch = G["verifier_chevauchements"]()
    ecrit("4. CHEVAUCHEMENTS VISUELS (faces superposées) : %d" % len(ch))
    for c in ch[:10]:
        ecrit("   %s" % (c,))
    dbl, cach, surf = incrustations(G, B, C)
    ecrit("   incrustations du sol : %d pièces, %.0f studs² ; qui se chevauchent : %.1f studs² ; cachées sous un objet : %.1f studs²"
          % (len(G["COUPES_SOL"]), surf, dbl, cach))
    ecrit()
    # --- passages étroits ---
    atteint = {}
    for (c, h) in en_sautant:
        atteint.setdefault(c, []).append(h)
    ec = ecarts_etroits(G, B, C, atteint)
    ecrit("5. PASSAGES DE MOINS DE 4 STUDS entre deux collisions qui se font face (là où l'on peut aller, même en sautant) : %d" % len(ec))
    for e in ec[:12]:
        ecrit("   niveau %g : écart %g entre %s%s et %s%s" % (e[0], e[1], e[2], tuple(float(x) for x in e[3]), e[4], tuple(float(x) for x in e[5])))
    ecrit()
    # --- socles, décor, présentoir ---
    ecrit("6. SOCLES DES CAISSES (dessus libre pour une caisse de 4,5 x 3,5 x 3,5 qui tourne : cylindre r 3 x 4)")
    for m in G["MARQUEURS"]:
        if m["nom"].startswith("Socle_Caisse_"):
            x, y, z = m["pos"]
            libre = not dans_solide(B, C, x, y, z + 0.05, z + 4.0, 2.9)
            ecrit("   %-22s dessus à %.1f, %s, à %.1f du point d'interaction" % (m["nom"], z, "libre" if libre else "GÊNÉ",
                  math.hypot(x - G["MC"][0], y - G["MC"][1])))
    deco = [m for m in G["MARQUEURS"] if m["nom"].startswith("Deco_Caisse_")]
    gene = 0
    for m in deco:
        x, y, z = m["pos"]
        a = math.radians(m["rotY"])
        for u in np.linspace(-2.1, 2.1, 7):
            for v in np.linspace(-1.45, 1.45, 5):
                if dans_solide(B, C, x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z - 1.5, z + 1.5):
                    gene += 1
                    break
            else:
                continue
            break
    ecrit("   caisses de décor : %d (types %s), %d dans une collision" % (len(deco),
          ", ".join("%s %d" % (t, sum(1 for m in deco if m["attrs"]["Type"] == t)) for t in ("Starter", "Outlaw", "Bounty", "Vault")), gene))
    px, py, pz = G["PRESENTOIR"][0]
    ecrit("   présentoir de l'arme : (%g, %g) à %.1f du sol (yeux ~4,5-5), regard vers le joueur" % (px, py, pz))
    ecrit()
    # --- panneaux ---
    ecrit("7. ENSEIGNES ET TABLEAUX (largeur x hauteur, hauteur du centre, distance et angle vus de l'apparition (0, 0))")
    for nom, pa in G["PANNEAUX"].items():
        cx, cy, cz = pa["centre"]
        nx, ny = pa["normale"]
        d = math.hypot(cx, cy)
        ang = math.degrees(math.acos(max(-1, min(1, (-cx * nx - cy * ny) / max(d, 1e-9)))))
        ecrit("   %-22s %4.1f x %-4.1f  centre à %4.1f  à %4.1f studs, vu à %3.0f° de face  « %s »" % (
            nom, pa["larg"], pa["haut"], cz, d, ang, pa["texte"]))
    ecrit()
    # --- budget ---
    if triangles:
        vis = {k: v for k, v in triangles.items()}
        ecrit("8. MESHPARTS VISUELS : %d (max 70), %d triangles en tout (max 120 000), plus grosse pièce %d (max 15 000)"
              % (len(vis), sum(vis.values()), max(vis.values())))
        for k, v in sorted(vis.items()):
            ecrit("   %-26s %6d%s" % (k, v, "   <-- TROP" if v > 15000 else ""))
        ecrit("   + %d marqueurs dans le FBX (4 d'orientation supprimés à l'installation ; les autres deviennent des Part"
              " invisibles dans MapLobby.Marqueurs) : ce ne sont pas des MeshParts du lobby installé"
              % (4 + sum(1 for m in G["MARQUEURS"] if m["nom"] not in G["PANNEAUX"])))
        ecrit("   budget : %s" % ("OK" if len(vis) <= 70 and max(vis.values()) <= 15000 and sum(vis.values()) <= 120000 else "DÉPASSÉ"))
    ecrit("   collisions : %d (max 300) %s" % (nc, "OK" if nc <= 300 else "TROP"))
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    a = sys.argv[1:]
    G = charger_plan()
    tri = None
    ft = os.path.join(ICI, "rendus", "_triangles.json")
    if os.path.exists(ft):
        tri = json.load(open(ft, encoding="utf-8"))
    txt = verifier(G, tri)
    if "--sortie" in a:
        open(a[a.index("--sortie") + 1], "w", encoding="utf-8").write(txt)
