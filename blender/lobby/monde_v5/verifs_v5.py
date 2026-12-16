# -*- coding: utf-8 -*-
"""
VÉRIFICATIONS du lobby v5 (agent LOBBY 3D) -> verifs.txt
  python -I verifs_v5.py            (Python de Blender : pas besoin de bpy)
Lit lobby_donnees.json (le mien) et les *_donnees.json des autres pièces (blender/lobby/v5_*/).
  1. marqueurs : liste v4 incluse dans la v5 (ou déclarée par une autre pièce)
  2. budget (MeshParts, triangles, collisions)
  3. fermeture : règle « dessus <= 7,0 ou >= 16,0, ou fermé (plafond à moins de 4 au-dessus) » sur TOUTES les
     collisions (les miennes + celles des autres) ; saut 7,2 + 1,5 = 8,7 ; glissade 44 studs/s (portée ~12)
  4. étanchéité : rayons tirés de l'intérieur vers l'extérieur (murs + dôme + pièces) : aucun ne doit sortir
  5. emprises / chevauchements entre mes collisions et celles des autres pièces
"""
import json, math, os, glob

ICI = os.path.dirname(os.path.abspath(__file__))
LOBBY = os.path.dirname(ICI)
SAUT = 7.2 + 1.5
BAS, HAUT, FERME = 7.0, 16.0, 4.0


def rot_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    # Roblox CFrame.fromOrientation(0, a, 0) : colonnes = axes X, Y, Z locaux en monde
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def rot_xyz(rx, ry, rz):
    """CFrame.fromOrientation(rx, ry, rz) = Ry * Rx * Rz (ordre Roblox YXZ)"""
    def m(a, axe):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        if axe == "x":
            return [[1, 0, 0], [0, c, -s], [0, s, c]]
        if axe == "y":
            return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

    def mul(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(mul(m(ry, "y"), m(rx, "x")), m(rz, "z"))


class Boite:
    """boîte orientée (repère Roblox) : centre c, demi-tailles h, rotation R (colonnes = axes locaux)"""

    def __init__(self, nom, piece, c, s, R, zone="", forme="box"):
        self.nom, self.piece, self.c, self.h, self.R, self.zone, self.forme = nom, piece, c, [v / 2 for v in s], R, zone, forme

    def coins(self):
        out = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    l = (sx * self.h[0], sy * self.h[1], sz * self.h[2])
                    out.append([self.c[i] + sum(self.R[i][k] * l[k] for k in range(3)) for i in range(3)])
        return out

    def local(self, p):
        d = [p[i] - self.c[i] for i in range(3)]
        return [sum(self.R[k][i] * d[k] for k in range(3)) for i in range(3)]

    def rayon(self, o, d, tmax=1e9):
        """entrée du rayon o + t d dans la boîte (t >= 0) ; None si pas touché"""
        ol = self.local(o)
        dl = [sum(self.R[k][i] * d[k] for k in range(3)) for i in range(3)]
        t0, t1 = 0.0, tmax
        for i in range(3):
            if abs(dl[i]) < 1e-12:
                if abs(ol[i]) > self.h[i]:
                    return None
            else:
                a, b = (-self.h[i] - ol[i]) / dl[i], (self.h[i] - ol[i]) / dl[i]
                if a > b:
                    a, b = b, a
                t0, t1 = max(t0, a), min(t1, b)
                if t0 > t1:
                    return None
        return t0

    def dessus(self):
        """face la plus haute : (hauteur, normale y, points de test sur la face)"""
        best = None
        for i in range(3):
            for sgn in (-1, 1):
                n = [self.R[k][i] * sgn for k in range(3)]
                if best is None or n[1] > best[1][1]:
                    best = (i, n, sgn)
        i, n, sgn = best
        j, k = [a for a in range(3) if a != i]
        pts = []
        for (a, b) in ((0, 0), (0.85, 0.85), (-0.85, 0.85), (0.85, -0.85), (-0.85, -0.85)):
            l = [0.0, 0.0, 0.0]
            l[i] = sgn * self.h[i]
            l[j] = a * self.h[j]
            l[k] = b * self.h[k]
            pts.append([self.c[q] + sum(self.R[q][m] * l[m] for m in range(3)) for q in range(3)])
        return max(p[1] for p in self.coins()), n[1], pts, (2 * self.h[j], 2 * self.h[k])


def lire_collisions(d, piece):
    out = []
    for i, c in enumerate(d.get("collisions") or []):
        t = c.get("t") or c.get("type") or "box"
        nom = c.get("nom") or "%s_%d" % (piece, i)
        zone = c.get("zone") or (c.get("attributs") or {}).get("Zone") or ""
        if t == "boxcf":
            cf = c["cf"]
            pos = cf[:3]
            R = [[cf[3], cf[4], cf[5]], [cf[6], cf[7], cf[8]], [cf[9], cf[10], cf[11]]]
            out.append(Boite(nom, piece, pos, c["s"], R, zone, t))
            continue
        cc = c.get("c") or c.get("centre")
        r = c.get("r") or [0, 0, 0]
        if t == "cyl":
            if "s" in c:
                s = c["s"]
                if abs(r[2]) == 90:          # axe X tourné vers Y : (h, d, d) -> boîte d x h x d verticale
                    s = [s[1], s[0], s[2]]
                    r = [r[0], r[1], 0]
            else:
                s = [c["d"], c["h"], c["d"]]
            out.append(Boite(nom, piece, cc, s, rot_xyz(*r), zone, "cyl"))
            continue
        if t in ("box", "boxr", "wedge"):
            out.append(Boite(nom, piece, cc, c["s"], rot_xyz(*r), zone, t))
    return out


def chevauche_cyl(a, b):
    """cylindre vertical (rayon = demi-taille X) contre cylindre ou boîte : exact en plan, intervalle en hauteur"""
    if a.forme != "cyl":
        a, b = b, a
    ya0, ya1 = a.c[1] - a.h[1], a.c[1] + a.h[1]
    yb = [q[1] for q in b.coins()]
    if min(yb) >= ya1 - 0.02 or max(yb) <= ya0 + 0.02:
        return False
    if b.forme == "cyl":
        return math.hypot(a.c[0] - b.c[0], a.c[2] - b.c[2]) < a.h[0] + b.h[0] - 0.02
    l = b.local([a.c[0], b.c[1], a.c[2]])
    dx = max(abs(l[0]) - b.h[0], 0.0)
    dz = max(abs(l[2]) - b.h[2], 0.0)
    return math.hypot(dx, dz) < a.h[0] - 0.02


def main():
    L = []
    p = lambda *a: L.append(" ".join(str(x) for x in a))
    moi = json.load(open(os.path.join(ICI, "lobby_donnees.json"), encoding="utf-8"))
    v4 = json.load(open(os.path.join(LOBBY, "monde_v4", "lobby_donnees.json"), encoding="utf-8"))
    autres = {}
    for f in sorted(glob.glob(os.path.join(LOBBY, "v5_*", "*_donnees.json"))):
        try:
            autres[os.path.basename(os.path.dirname(f))[3:].upper()] = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            p("JSON illisible :", f, e)
    p("VÉRIFICATIONS DU LOBBY v5 (agent LOBBY 3D : verifs_v5.py), pièces lues :", ", ".join(["LOBBY"] + list(autres)))
    p("")
    # ---------------- 1. marqueurs
    p("1. MARQUEURS (liste v4 incluse dans la v5)")
    mes = set(moi["marqueurs"])
    ailleurs = {}
    for piece, d in autres.items():
        for m in d.get("marqueurs") or []:
            ailleurs.setdefault(m.get("nom"), []).append(piece)
    manquants = []
    for nom in sorted(v4["marqueurs"]):
        if nom in mes:
            continue
        if nom in ailleurs:
            p("   %-32s -> fourni par %s" % (nom, "/".join(ailleurs[nom])))
        else:
            manquants.append(nom)
    p("   %d marqueurs v4, %d chez moi, %d chez les autres" % (len(v4["marqueurs"]), len(mes & set(v4["marqueurs"])),
                                                           len([n for n in v4["marqueurs"] if n not in mes and n in ailleurs])))
    if manquants:
        p("   ABSENTS de la v5 (à voir avec le pilote / MONDE) :", ", ".join(manquants))
        for piece, d in autres.items():
            if d.get("anciens_marqueurs_supprimes"):
                p("     %s dit les avoir supprimés exprès : %s" % (piece, ", ".join(d["anciens_marqueurs_supprimes"])))
    else:
        p("   -> OK, aucun absent")
    doublons = [(n, ps) for n, ps in ailleurs.items() if len(ps) > 1 or n in mes]
    for n, ps in doublons:
        p("   DOUBLON de nom : %s (%s%s)" % (n, "/".join(ps), " + LOBBY" if n in mes else ""))
    if not doublons:
        p("   noms en double entre pièces : aucun -> OK")
    p("")
    # ---------------- 2. budget
    b = moi["budget"]
    p("2. BUDGET (pièce Lobby)")
    p("   MeshParts : %d (<= 70) -> %s" % (b["meshparts"], "OK" if b["meshparts"] <= 70 else "TROP"))
    p("   triangles : %d (<= 80 000) -> %s" % (b["triangles"], "OK" if b["triangles"] <= 80000 else "TROP"))
    gros = max(moi["triangles"].items(), key=lambda kv: kv[1])
    p("   plus gros MeshPart : %s %d triangles (<= 10 000) -> %s" % (gros[0], gros[1], "OK" if gros[1] <= 10000 else "TROP"))
    p("   collisions (Parts invisibles) : %d ; marqueurs : %d" % (b["collisions"], len(moi["marqueurs"])))
    tot_m, tot_t = b["meshparts"], b["triangles"]
    for piece, d in autres.items():
        tr = d.get("triangles") or {}
        if not tr and isinstance(d.get("budget"), dict):
            n, t = int(d["budget"].get("meshparts", 0)), int(d["budget"].get("triangles", 0))
        elif isinstance(tr, dict):
            n = len(tr)
            t = sum(v for v in tr.values() if isinstance(v, (int, float)))
        else:
            n, t = 0, int(tr or 0)
        tot_m += n
        tot_t += t
        p("   %-10s %3d MeshParts %7d triangles %3d collisions" % (piece, n, t, len(d.get("collisions") or [])))
    p("   TOUT LE LOBBY : %d MeshParts, %d triangles" % (tot_m, tot_t))
    p("")
    # ---------------- 3. fermeture
    p("3. FERMETURE : dessus des collisions (règle : <= 7,0 ou >= 16,0, ou fermé à moins de 4 au-dessus)")
    p("   saut %.1f (JumpHeight 7,2 + 1,5 de marge), glissade 44 studs/s (portée ~12 en longueur, pas en hauteur)" % SAUT)
    boites = lire_collisions(moi, "LOBBY")
    for piece, d in autres.items():
        boites += lire_collisions(d, piece)
    p("   %d collisions lues (%s)" % (len(boites), ", ".join("%s %d" % (pc, len([x for x in boites if x.piece == pc]))
                                                            for pc in ["LOBBY"] + list(autres))))
    soucis = 0
    hauts = []
    for bx in boites:
        top, ny, pts, dims = bx.dessus()
        if ny < 0.5 or top <= BAS + 1e-6 or top >= HAUT - 1e-6:
            if BAS < top < HAUT + 30:
                hauts.append((bx, top))
            continue
        couverts = 0
        for q in pts:
            o = [q[0], q[1] - 0.02, q[2]]
            ok = False
            for ot in boites:
                if ot is bx:
                    continue
                t = ot.rayon(o, [0, 1, 0], FERME + 0.02)
                if t is not None:
                    ok = True
                    break
            couverts += ok
        if couverts == len(pts):
            continue
        soucis += 1
        p("   ! %-8s %-34s dessus %.2f (%d/5 points fermés) taille du dessus %.2f x %.2f" %
          (bx.piece, bx.nom[:34], top, couverts, dims[0], dims[1]))
    if not soucis:
        p("   -> OK : aucun dessus atteignable entre 7,0 et 16,0")
    pmax = max((bx.dessus()[0] for bx in boites if bx.dessus()[0] <= BAS + 1e-6 and bx.dessus()[1] >= 0.5), default=0)
    p("   plus haut point où l'on tient : %.2f -> on saute au plus à %.2f (< 16 : aucun dessus à 16 ou plus n'est "
      "atteignable)" % (pmax, pmax + SAUT))
    p("")
    # ---------------- 4. étanchéité
    p("4. ÉTANCHÉITÉ : rayons tirés de l'intérieur (toutes les collisions : murs, dôme, pièces)")
    fuites = []
    sources = [(0, 0), (0, 30), (25, 25), (-25, 25), (35, 0), (-35, 0), (25, -25), (-25, -25), (0, -35), (0, 0)]
    hauteurs = [0.5, 3.0, 7.0, 11.0, 15.0, 18.0, 19.4, 19.6, 19.9, 20.2, 24.0, 35.0, 50.0]
    n = 0
    for (x, z_) in sources:
        for y in hauteurs:
            o = [x, y, z_]
            if any(bx.rayon(o, [0, 1, 0], 0.0) == 0.0 for bx in boites if bx.local(o) and all(
                    abs(v) < h for v, h in zip(bx.local(o), bx.h))):
                continue
            for k in range(360):
                a = math.radians(k)
                d = [math.cos(a), 0.0, math.sin(a)]
                n += 1
                if not any(bx.rayon(o, d, 90.0) is not None for bx in boites):
                    fuites.append((x, y, z_, k))
            for k in range(0, 360, 15):
                for el in (25, 50, 75, 90):
                    a, e = math.radians(k), math.radians(el)
                    d = [math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]
                    n += 1
                    if not any(bx.rayon(o, d, 140.0) is not None for bx in boites):
                        fuites.append((x, y, z_, "haut %d/%d" % (k, el)))
    p("   %d rayons, %d fuite(s) -> %s" % (n, len(fuites), "OK, aucune fente" if not fuites else "À CORRIGER"))
    for f in fuites[:12]:
        p("     fuite depuis (%.1f, %.1f, %.1f) direction %s" % f)
    p("   règle de sortie retenue pour MONDE (repère du lobby) : distance horizontale > 57, y < -8 ou y > 80 -> "
      "remettre le joueur sur un Marqueur_Spawn_*")
    p("")
    # ---------------- 5. chevauchements
    p("5. CHEVAUCHEMENTS entre mes collisions et celles des autres (hors murs, que les pièces doublent exprès)")
    mes_b = [bx for bx in boites if bx.piece == "LOBBY" and bx.zone not in ("Enceinte", "Sol")]
    leurs = [bx for bx in boites if bx.piece not in ("LOBBY", "DOME")]
    nb = 0
    for a in mes_b:
        ca = a.coins()
        for bb in leurs:
            # test simple : un coin (ou le centre) de l'une dans l'autre
            cb = bb.coins()
            dedans = lambda B, pts: any(all(abs(v) < h - 0.02 for v, h in zip(B.local(q), B.h)) for q in pts)
            if a.forme == "cyl" or bb.forme == "cyl":
                touche = chevauche_cyl(a, bb)
            else:
                touche = dedans(bb, ca + [a.c]) or dedans(a, cb + [bb.c])
            if touche:
                nb += 1
                p("   %s %s (%s) <-> %s %s" % (a.piece, a.nom, a.zone, bb.piece, bb.nom))
    if not nb:
        p("   -> aucun chevauchement")
    p("")
    # ---------------- 6. notes pour les autres
    p("6. NOTES")
    p("   - NOËL : ses festons (crochets z 18,55, w 0,45) passent devant ma gorge lumineuse (bandeau graphite w -0,35 "
      "-> 0,55, z 18,8 -> 19,47) : ils doivent pendre DEVANT le bandeau (w >= 0,6) ou s'accrocher à son nez (w 0,55) ; "
      "pas de collision, donc rien à craindre pour la fermeture.")
    p("   - DÔME : %s" % ("ses 14 boîtes commencent à y = 19,5 dans l'épaisseur des murs ; raccord vérifié ci-dessus (4)."
                         if "DOME" in autres else "JSON absent : raccord non vérifié."))
    p("   - NOËL : le sapin (collision rayon 5,6) passe à 0,05 de mon socle de Noël (rayon 3,85) et ses cadeaux à "
      "plus de 0,3 : pas de chevauchement, mais ni l'un ni l'autre ne doit grossir de ce côté.")
    p("   - Lumiere_Toit_7..12 (v4) : le DÔME n'en pose que 6 (budget lumières) : le code doit tolérer leur absence.")
    open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
