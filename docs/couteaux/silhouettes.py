"""
SIX SHOTS, mission COUTEAUX : les silhouettes de la direction artistique.
Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P docs/couteaux/silhouettes.py
Écrit docs/couteaux/silhouettes.png (et affiche les mesures : recouvrement entre les ombres, surface visible).

FORMES = les contours des 4 couteaux, dans le repère du modèle (celui de blender/Knife.fbx) :
  y : -y = vers la pointe, prise = 0, pointe du Classic = -2,30 ;   z : z+ = BAS de l'écran au repos, z- = haut.
C'est la source des tableaux de points de DIRECTION_ARTISTIQUE.md. Un modeleur peut l'importer (voir formes()).
Le Classic et le Hollyquill viennent de leurs vrais .fbx. Le bras droit est celui du jeu (mêmes valeurs qu'ArenaJeu).
"""
import math, os, struct, sys, zlib
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, ICI)
import mesures_classic as J                                     # pose de repos, écran, bras : lus dans ArenaJeu

# ------------------------------------------------------------------ outils de contour
def arc(cy, cz, r, a0, a1, n=24):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def courbe(pts, n=8, ferme=False):
    """Catmull-Rom centripète : passe par tous les points."""
    P = [np.array(p, float) for p in pts]
    P = [P[-1]] + P + [P[0], P[1]] if ferme else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** 0.5)
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1]-u)/(t[1]-t[0])*p0 + (u-t[0])/(t[1]-t[0])*p1
            A2 = (t[2]-u)/(t[2]-t[1])*p1 + (u-t[1])/(t[2]-t[1])*p2
            A3 = (t[3]-u)/(t[3]-t[2])*p2 + (u-t[2])/(t[3]-t[2])*p3
            B1 = (t[2]-u)/(t[2]-t[0])*A1 + (u-t[0])/(t[2]-t[0])*A2
            B2 = (t[3]-u)/(t[3]-t[1])*A2 + (u-t[1])/(t[3]-t[1])*A3
            out.append(tuple((t[2]-u)/(t[2]-t[1])*B1 + (u-t[1])/(t[2]-t[1])*B2))
    if not ferme: out.append(tuple(P[-2]))
    return out
def tourner(pts, c, deg):
    ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(c[0] + (y-c[0])*ca - (z-c[1])*sa, c[1] + (y-c[0])*sa + (z-c[1])*ca) for y, z in pts]
def decaler(pts, dy, dz): return [(y + dy, z + dz) for y, z in pts]
def miroir(pts): return [(y, -z) for y, z in pts]

# ------------------------------------------------------------------ LES FORMES
def monarch(t1=0.0, t2=0.0):
    """t1 = angle lame / manche A (0 ouvert, -180 fermé, passe par le bas) ; t2 = angle manche B / lame (0 ouvert, -180 fermé)."""
    PA, PB = (-0.98, 0.085), (-0.98, -0.085)
    fil = [(-1.06, -0.085), (-1.10, -0.118), (-1.32, -0.158), (-1.58, -0.170), (-1.84, -0.146), (-2.08, -0.090), (-2.30, -0.016)]
    dos = [(-2.30, -0.016), (-2.10, 0.052), (-1.86, 0.098), (-1.60, 0.122), (-1.32, 0.118), (-1.06, 0.092)]
    lame = [(-0.90, 0.085), (-0.90, -0.085), (-1.04, -0.095)] + courbe(fil) + courbe(dos)[1:]
    aile = courbe([(-1.065, 0.045), (-1.055, 0.120), (-0.98, 0.168), (-0.88, 0.205), (-0.76, 0.275), (-0.64, 0.352), (-0.50, 0.390), (-0.36, 0.355), (-0.27, 0.280)]) \
         + courbe([(-0.27, 0.280), (-0.13, 0.345), (0.05, 0.365), (0.22, 0.300), (0.36, 0.185), (0.455, 0.065), (0.480, -0.010), (0.430, -0.055),
                   (0.25, -0.058), (0.00, -0.040), (-0.28, -0.012), (-0.46, 0.022), (-0.60, 0.042), (-0.80, 0.044), (-0.95, 0.034), (-1.03, 0.020)])[1:]
    A, B = aile, miroir(aile)
    B = tourner(B, PB, t2)
    lame, B = tourner(lame, PA, t1), tourner(B, PA, t1)
    return {"Lame": (lame, 0.058), "MancheA": (A, 0.21), "MancheB": (B, 0.13)}
def big_catch(rot=0.0):
    C = (-0.30, -0.86)
    anneau = [arc(*C, 0.235, 0, 360, 48), arc(*C, 0.140, 0, 360, 48)]
    poisson = courbe([(-0.42, -0.66), (-0.545, -0.50), (-0.655, -0.30), (-0.735, -0.10), (-0.775, 0.06), (-0.80, 0.14)]) \
            + courbe([(-0.56, 0.26), (-0.475, 0.10), (-0.405, -0.08), (-0.335, -0.28), (-0.255, -0.48), (-0.17, -0.65)])
    dehors = courbe([(-0.545, 0.250), (-0.70, 0.415), (-0.92, 0.535), (-1.18, 0.580), (-1.45, 0.545), (-1.72, 0.430), (-1.94, 0.265), (-2.10, 0.060)])
    dedans = courbe([(-2.10, 0.060), (-1.95, 0.155), (-1.82, 0.205)]) + [(-1.765, 0.145), (-1.725, 0.240)] \
           + courbe([(-1.725, 0.240), (-1.55, 0.280), (-1.36, 0.285), (-1.17, 0.255), (-0.99, 0.190), (-0.80, 0.085)])[1:]
    nageoire = courbe([(-0.600, -0.385), (-0.690, -0.350), (-0.755, -0.265), (-0.775, -0.170), (-0.745, -0.060)]) + [(-0.690, -0.080), (-0.620, -0.300)]
    queue = courbe([(-0.735, 0.020), (-0.845, 0.040), (-0.870, 0.120), (-0.790, 0.165), (-0.680, 0.205), (-0.600, 0.270), (-0.545, 0.345), (-0.470, 0.300), (-0.480, 0.200), (-0.500, 0.120)])
    f = lambda p: tourner(p, C, rot)
    return {"Nageoire": (f(nageoire), 0.07), "Queue": (f(queue), 0.17), "Lame": (f(dehors + dedans[1:]), 0.058), "Poisson": (f(poisson), 0.20), "Anneau": ([f(a) for a in anneau], 0.13)}
def quickdraw(rentre=0.0):
    lame = [(-1.00, 0.085), (-1.00, -0.085), (-1.84, -0.085)] + courbe([(-1.84, -0.085), (-2.02, -0.072), (-2.17, -0.046), (-2.30, -0.016)])[1:] \
         + courbe([(-2.30, -0.016), (-2.17, 0.028), (-2.02, 0.064), (-1.84, 0.085)])[1:]
    manche = [(-1.04, -0.105), (-1.00, -0.128), (0.66, -0.128), (0.72, -0.085), (0.72, 0.085), (0.66, 0.128), (-1.00, 0.128), (-1.04, 0.105)]
    g = 0.24 * rentre
    chien = [(-0.86 + g, -0.12), (-0.835 + g, -0.185), (-0.80 + g, -0.200), (-0.70 + g, -0.215), (-0.655 + g, -0.200), (-0.665 + g, -0.175), (-0.70 + g, -0.160), (-0.71 + g, -0.12)]
    return {"Lame": (decaler(lame, 1.30 * rentre, 0), 0.05), "Manche": (manche, 0.15), "Poussoir": (chien, 0.09)}
ROUES_LT = [(-0.625, 0.330), (-1.000, 0.330)]                  # centres des deux roues, rayon 0,170
def last_train(roue=20.0):
    lame = [(-0.76, -0.185), (-1.62, -0.185)] + courbe([(-1.62, -0.185), (-1.74, -0.150), (-1.90, -0.085), (-2.08, -0.040), (-2.30, -0.016)])[1:] \
         + courbe([(-2.30, -0.016), (-2.20, 0.105), (-2.05, 0.215), (-1.86, 0.290), (-1.62, 0.320), (-1.42, 0.318), (-1.225, 0.300)])[1:] \
         + [(-1.195, 0.215), (-0.76, 0.215)]
    chassis = [(-1.175, 0.10), (-0.80, 0.10), (-0.80, -0.225), (-0.46, -0.225), (-0.42, -0.10), (-0.42, 0.245), (-1.140, 0.245), (-1.175, 0.21)]
    cheminee = [(-0.70, -0.21), (-0.685, -0.34), (-0.760, -0.425), (-0.720, -0.500), (-0.520, -0.500), (-0.480, -0.425), (-0.555, -0.34), (-0.54, -0.21)]
    pieces = {"Lame": (lame, 0.058), "Garde": (chassis, 0.24), "Cheminee": (cheminee, 0.20)}
    a = math.radians(roue); m = (0.092 * math.cos(a), 0.092 * math.sin(a))               # maneton : la bielle fait un cercle de rayon 0,092 sans pencher
    for k, c in enumerate(ROUES_LT):
        pieces["Roue%d_Jante" % k] = ([arc(*c, 0.170, 0, 360, 40), arc(*c, 0.128, 0, 360, 40)], 0.30)
        pieces["Roue%d_Moyeu" % k] = (arc(*c, 0.045, 0, 360, 20), 0.31)
        for i in range(5):
            pieces["Roue%d_Rayon%d" % (k, i)] = (tourner([(c[0] + 0.03, c[1] - 0.013), (c[0] + 0.14, c[1] - 0.013), (c[0] + 0.14, c[1] + 0.013), (c[0] + 0.03, c[1] + 0.013)], c, roue + 72 * i), 0.28)
    y0, y1, zb = ROUES_LT[1][0] + m[0], ROUES_LT[0][0] + m[0], ROUES_LT[0][1] + m[1]
    pieces["Bielle"] = ([(y0 - 0.04, zb - 0.028), (y1 + 0.04, zb - 0.028), (y1 + 0.04, zb + 0.028), (y0 - 0.04, zb + 0.028)], 0.38)
    pieces["Manche"] = ([(-0.44, -0.125), (0.62, -0.115), (0.62, 0.135), (0.30, 0.150), (-0.05, 0.120), (-0.44, 0.135)], 0.24)
    pieces["Pommeau"] = ([(0.62, -0.14), (0.80, -0.14), (0.86, -0.08), (0.86, 0.10), (0.80, 0.16), (0.62, 0.16)], 0.24)
    return pieces
def formes():
    return {"MONARCH": monarch(), "BIG CATCH": big_catch(), "QUICKDRAW": quickdraw(), "LAST TRAIN": last_train()}

# ------------------------------------------------------------------ triangles
def extruder(pieces):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    T = []
    for contour, ep in pieces.values():
        boucles = contour if isinstance(contour[0], list) else [contour]
        plat = [p for b in boucles for p in b]
        tri = tessellate_polygon([[Vector((y, z, 0)) for y, z in b] for b in boucles])
        for x in (-ep / 2, ep / 2):
            T += [[(x, *plat[i]) for i in t] for t in tri]
        for b in boucles:
            for (y0, z0), (y1, z1) in zip(b, b[1:] + b[:1]):
                q = [(-ep/2, y0, z0), (-ep/2, y1, z1), (ep/2, y1, z1), (ep/2, y0, z0)]
                T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array(T, float)
def fbx(chemin):
    import bpy
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    T = []
    for o in [o for o in bpy.data.objects if o not in avant]:
        if o.type == "MESH" and not o.name.startswith(("Marqueur", "Reflet")):
            me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
            v = np.array([o.matrix_world @ s.co for s in me.vertices])
            T.append(v[np.array([t.vertices[:] for t in me.loop_triangles])])
    return np.concatenate(T)
def texte(s, taille):
    import bpy
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = taille; c.resolution_u = 3
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    v = np.array([s_.co[:] for s_ in me.vertices])
    return v[np.array([t.vertices[:] for t in me.loop_triangles])][:, :, :2] if len(v) else np.zeros((0, 3, 2))

# ------------------------------------------------------------------ dessin (tampon de profondeur, suréchantillonné)
SS = 4
class Toile:
    def __init__(self, w, h, fond):
        self.w, self.h = w, h
        self.c = np.empty((h * SS, w * SS, 3), np.float32); self.c[:] = fond
        self.z = np.full((h * SS, w * SS), np.inf, np.float32)
        self.id = np.zeros((h * SS, w * SS), np.uint8)
    def tri(self, P, Z, couleur, ident=0, boite=None):
        """P : (n,3,2) pixels ; Z : (n,3) profondeur"""
        bx0, by0, bx1, by1 = [int(v * SS) for v in (boite or (0, 0, self.w, self.h))]
        for p, z in zip(P * SS, Z):
            x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), (bx0, by0)); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, (bx1, by1))
            if x1 <= x0 or y1 <= y0: continue
            d = (p[1][0]-p[0][0])*(p[2][1]-p[0][1]) - (p[2][0]-p[0][0])*(p[1][1]-p[0][1])
            if abs(d) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            b = ((X-p[0][0])*(p[2][1]-p[0][1]) - (p[2][0]-p[0][0])*(Y-p[0][1])) / d
            c = ((p[1][0]-p[0][0])*(Y-p[0][1]) - (X-p[0][0])*(p[1][1]-p[0][1])) / d
            zz = z[0] + b * (z[1]-z[0]) + c * (z[2]-z[0])
            m = (b >= 0) & (c >= 0) & (b + c <= 1) & (zz < self.z[y0:y1, x0:x1])
            self.z[y0:y1, x0:x1][m] = zz[m]; self.c[y0:y1, x0:x1][m] = couleur; self.id[y0:y1, x0:x1][m] = ident
    def rect(self, x0, y0, x1, y1, couleur):
        self.c[int(y0*SS):int(y1*SS), int(x0*SS):int(x1*SS)] = couleur
        self.z[int(y0*SS):int(y1*SS), int(x0*SS):int(x1*SS)] = 1e9
    def ecrire(self, x, y, s, taille, couleur):
        t = texte(s, taille)
        if len(t): self.tri(np.stack([x + t[:, :, 0], y - t[:, :, 1]], 2), np.full((len(t), 3), -1e6), couleur)
    def png(self, chemin):
        im = np.clip(self.c.reshape(self.h, SS, self.w, SS, 3).mean((1, 3)), 0, 255).astype(np.uint8)
        brut = b"".join(b"\0" + im[i].tobytes() for i in range(self.h))
        bloc = lambda n, d: struct.pack(">I", len(d)) + n + d + struct.pack(">I", zlib.crc32(n + d))
        open(chemin, "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))

H_JEU = 1080
def vers_camera(T):                                             # modèle Blender (x, y, z) -> caméra Roblox
    return J.MAIN + T[..., 0:1] * -J.RX + T[..., 1:2] * J.RZ + T[..., 2:3] * J.RY
def projeter(C, h=H_JEU):
    z = -C[..., 2]
    f = h / 2 / J.TAN
    return np.stack([h * J.ASPECT / 2 + C[..., 0] / z * f, h / 2 - C[..., 1] / z * f], -1), z
def boite_bras():
    look = -J.COUDE; d = J.unit(np.cross(look, [0, 1, 0])); h = np.cross(d, look); B = np.array([d, h, -look])
    c = np.array([J.GRIP + B.T @ np.array([x, y, z]) for x in (-.48, .48) for y in (-.465, .465) for z in (-.5, 2.35)])
    q = [(0,1,3,2), (4,5,7,6), (0,1,5,4), (2,3,7,6), (0,2,6,4), (1,3,7,5)]
    return np.array([[c[a], c[b], c[e]] for (a, b, e, f) in q] + [[c[a], c[e], c[f]] for (a, b, e, f) in q])

def principal():
    noms = ["CLASSIC", "HOLLYQUILL", "MONARCH", "BIG CATCH", "QUICKDRAW", "LAST TRAIN"]
    M = {"CLASSIC": fbx(os.path.join(RACINE, "blender", "Knife.fbx")),
         "HOLLYQUILL": fbx(os.path.join(RACINE, "blender", "hollyquill", "couteau", "Knife_Hollyquill.fbx"))}
    M.update({k: extruder(v) for k, v in formes().items()})
    bras = boite_bras()
    L, X0, Y0, LC, HC = 1920, 790, 560, 620, 400               # fenêtre du jeu recadrée : 620 x 400 px au point (790, 560)
    W = 3 * LC + 60
    gris, noir, fond, blanc = (150, 152, 158), (12, 12, 14), (226, 229, 234), (246, 247, 249)
    H1, HP = HC + 34, 330
    haut = 74 + 2 * H1 + 44 + 2 * HP + 44 + 884
    t = Toile(W, haut, blanc)
    t.ecrire(20, 34, "SIX SHOTS : silhouettes des couteaux, taille réelle du jeu en 1920 x 1080 (repos, champ de vision 80)", 21, (30, 30, 34))
    t.ecrire(20, 60, "En gris : le bras. En noir : tout ce qu'on voit vraiment du couteau.", 16, (90, 92, 98))
    masques = {}
    for i, n in enumerate(noms):
        x, y = 20 + (i % 3) * (LC + 10), 74 + (i // 3) * H1
        t.rect(x, y, x + LC, y + HC, fond)
        b = (x, y, x + LC, y + HC); dec = np.array([x - X0, y - Y0])
        for tri, coul, ident in ((bras, gris, 1), (vers_camera(M[n]), noir, 2)):
            P, Z = projeter(tri); t.tri(P + dec, -1 / Z, coul, ident, b)
        t.ecrire(x + 10, y + 24, n, 20, (30, 30, 34))
        masques[n] = (t.id[y*SS:(y+HC)*SS, x*SS:(x+LC)*SS] == 2)[::2, ::2]
    # profils entiers, x 1,25
    y0 = 74 + 2 * H1 + 30
    t.ecrire(20, y0, "Profils entiers, sans le bras (trait bleu = où commence ce que le poing cache ; pointe du Classic = trait rouge)", 18, (30, 30, 34))
    K = 178
    for i, n in enumerate(noms):
        x, y = 20 + (i % 3) * (LC + 10), y0 + 14 + (i // 3) * HP
        t.rect(x, y, x + LC, y + HP - 10, fond)
        ox, oy = x + LC - 200, y + (195 if n == "BIG CATCH" else 160)
        for yy, col in ((-0.45, (40, 110, 230)), (-2.30, (220, 50, 50))):
            t.rect(ox + yy * K - 1, y, ox + yy * K + 1, y + HP - 10, col)
        P = np.stack([ox + M[n][..., 1] * K, oy + M[n][..., 2] * K], -1)
        t.tri(P, M[n][..., 0] * 0 - 1, noir, 0, (x, y, x + LC, y + HP - 10))
        t.ecrire(x + 10, y + 24, n, 18, (30, 30, 34))
    # pièces mobiles
    y1 = y0 + 14 + 2 * HP + 30
    t.ecrire(20, y1, "Pièces mobiles : MONARCH fermé / ailes ouvertes (le monarque) / ouvert, BIG CATCH à trois moments d'un tour, QUICKDRAW lame rentrée", 18, (30, 30, 34))
    vues = [("fermé", monarch(-180, -180), 0.0, 0.0), ("le monarque", monarch(-90, -90), 0.0, 0.0), ("ouvert", monarch(0, 0), 0.2, 0.0),
            ("tour 0", big_catch(0), 0.1, 0.1), ("tour 120", big_catch(-120), 0, 0), ("tour 240", big_catch(-240), 0, 0), ("rentrée", quickdraw(1), -0.1, 0.0)]
    lx = (W - 40) / len(vues)
    for i, (lab, f, *_) in enumerate(vues):
        x = 20 + i * lx
        t.rect(x, y1 + 14, x + lx - 8, y1 + 340, fond)
        T = extruder(f); K2 = 80
        cy, cz = (T[..., 1].min() + T[..., 1].max()) / 2, (T[..., 2].min() + T[..., 2].max()) / 2
        P = np.stack([x + lx / 2 - 4 + (T[..., 1] - cy) * K2, y1 + 185 + (T[..., 2] - cz) * K2], -1)
        t.tri(P, T[..., 0] * 0 - 1, noir, 0, (x, y1 + 14, x + lx - 8, y1 + 340))
        t.ecrire(x + 8, y1 + 34, lab, 15, (30, 30, 34))
    # en mouvement, dans la vue du jeu : le couteau est avancé de 0,85 vers l'oeil (devant le poing)
    y3 = y1 + 380
    t.ecrire(20, y3, "En mouvement dans la vue du jeu, couteau avancé de 0,85 vers l'oeil, devant le poing (x 0,3 ; point rouge = réticule)", 18, (30, 30, 34))
    AV = 0.85
    mv = [("MONARCH fermé", monarch(-180, -180), AV), ("1er tour : la lame sort", monarch(-90, -180), AV), ("le monarque", monarch(-90, -90), AV), ("verrouillé", monarch(0, 0), AV),
          ("BIG CATCH -60", big_catch(-60), AV), ("BIG CATCH -150", big_catch(-150), AV), ("BIG CATCH -270", big_catch(-270), AV)]
    for i, (lab, f, av) in enumerate(mv):
        x = 20 + i * lx; T = extruder(f); T[..., 0] -= av
        t.rect(x, y3 + 14, x + lx - 8, y3 + 274, fond)
        for tri, coul in ((bras, gris), (vers_camera(T), noir)):
            P, Z = projeter(tri); t.tri((P - np.array([1130, 720])) * 0.30 + np.array([x + lx / 2, y3 + 144]), -1 / Z, coul, 0, (x, y3 + 14, x + lx - 8, y3 + 274))
        print("  %-24s boite a l'ecran (px, 1080p) : x %4d a %4d, y %4d a %4d" % (lab, P[..., 0].min(), P[..., 0].max(), P[..., 1].min(), P[..., 1].max()))
        t.rect(x + lx / 2 + (960 - 1130) * 0.30 - 3, y3 + 144 + (540 - 720) * 0.30 - 3, x + lx / 2 + (960 - 1130) * 0.30 + 3, y3 + 144 + (540 - 720) * 0.30 + 3, (220, 50, 50))
        t.ecrire(x + 8, y3 + 34, lab, 14, (30, 30, 34))
    # les six couteaux au tiers de la taille : ce qui reste sur un petit écran
    y2 = y3 + 312
    t.ecrire(20, y2, "Au tiers de la taille (petit écran de téléphone) : bras noir compris, le pire des cas", 18, (30, 30, 34))
    for i, n in enumerate(noms):
        x = 20 + i * (W - 40) / 6; y = y2 + 14; lw = (W - 40) / 6 - 8
        t.rect(x, y, x + lw, y + 170, fond)
        for tri, coul in ((bras, noir), (vers_camera(M[n]), noir)):
            P, Z = projeter(tri); t.tri((P - np.array([X0, Y0])) * 0.36 + np.array([x + 40, y + 10]), -1 / Z, coul, 0, (x, y, x + lw, y + 170))
        t.ecrire(x + 8, y + 160, n, 13, (30, 30, 34))
    t.png(os.path.join(ICI, "silhouettes.png"))
    # recouvrement des ombres visibles (1 = même ombre). Repère : deux couteaux qu'on confond dépassent 0,75
    print("\nsurface visible (px a 1080p) :", {n: int(m.sum() / 4) for n, m in masques.items()})
    print("RECOUVREMENT (intersection / union), couteau pose au meme endroit :")
    print(" " * 12 + "".join("%12s" % n for n in noms))
    for a in noms:
        print("%-12s" % a + "".join("%12.2f" % ((masques[a] & masques[b]).sum() / (masques[a] | masques[b]).sum()) for b in noms))
def dedans(pts, contour):
    y, z = pts[:, 0], pts[:, 1]; ok = np.zeros(len(pts), bool)
    for (y0, z0), (y1, z1) in zip(contour, contour[1:] + contour[:1]):
        c = (z0 > z) != (z1 > z)
        if z1 != z0: ok ^= c & (y < (y1 - y0) * (z - z0) / (z1 - z0) + y0)
    return ok
def grille(pieces, pas=0.02):
    """points pleins de chaque pièce : (x, y, z)"""
    out = []
    for contour, ep in pieces.values():
        boucles = contour if isinstance(contour[0], list) else [contour]
        a = np.array(boucles[0]); Y, Z = np.meshgrid(np.arange(a[:, 0].min(), a[:, 0].max(), pas), np.arange(a[:, 1].min(), a[:, 1].max(), pas))
        g = np.stack([Y.ravel(), Z.ravel()], 1); ok = dedans(g, boucles[0])
        for b in boucles[1:]: ok &= ~dedans(g, b)
        for x in (-ep / 2, 0, ep / 2): out.append(np.column_stack([np.full(ok.sum(), x), g[ok]]))
    return np.concatenate(out)
def dans_bras(C):
    look = -J.COUDE; d = J.unit(np.cross(look, [0, 1, 0])); h = np.cross(d, look)
    L = (C - J.GRIP) @ np.array([d, h, -look]).T
    return (abs(L[:, 0]) < .48) & (abs(L[:, 1]) < .465) & (L[:, 2] > -.5)
def verifier():
    print("\nPOING TRAVERSE (part du couteau en mouvement qui est dans le bras, pire angle) :")
    for av in (0.0, 0.6, 0.7, 0.8, 0.85, 0.95):
        pire = {}
        for nom, etats in (("MONARCH", [monarch(-a, -b) for a in range(0, 181, 30) for b in range(0, 181, 30)]), ("BIG CATCH", [big_catch(-a) for a in range(0, 360, 20)])):
            pire[nom] = max(dans_bras(vers_camera(grille(e, 0.03) - np.array([av, 0, 0]))).mean() for e in etats)
        print("  avance %.2f : " % av + "   ".join("%s %4.1f %%" % (k, v * 100) for k, v in pire.items()))
    f = monarch(-180, -180)
    g = grille({"Lame": f["Lame"]}, 0.01)[:, 1:]; c = dedans(g, f["MancheA"][0]) | dedans(g, f["MancheB"][0])
    print("MONARCH ferme : %.0f %% de la lame cachee dans les manches" % (100 * c.mean()))
    q = grille({"Lame": quickdraw(1)["Lame"]}, 0.01)[:, 1:]
    print("QUICKDRAW rentre : %.0f %% de la lame dans le manche" % (100 * dedans(q, quickdraw(1)["Manche"][0]).mean()))
if __name__ == "__main__":
    verifier()
    principal()
