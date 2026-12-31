"""
SIX SHOTS, mission COUTEAUX : mesures du couteau Classic pour la direction artistique (lecture seule du jeu).
Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I docs/couteaux/mesures_classic.py
Lit src/StarterPlayerScripts/ArenaJeu.client.lua (pose de repos + PISTE_COUP_1 / PISTE_COUP_2) et affiche :
  1. par où passe la lame du Classic à l'écran pendant les coups 1 et 2 (en % de l'écran 16:9, FOV vertical 80) ;
  2. si c'est le fil ou le dos qui mène le coup ;
  3. quelles parties du couteau le bras cache au repos (dans le plan de la lame).
Aucun fichier n'est écrit.
"""
import math, os, re
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
LUA = os.path.join(ICI, "..", "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
T = open(LUA, encoding="utf-8").read()
N = r"([-\d.]+)"
V3 = r"\(\s*" + N + r",\s*" + N + r",\s*" + N + r"\s*\)"
def lire(motif):
    return np.array([float(x) for x in re.search(motif, T).groups()])
MAIN = lire(r"local COUTEAU_MAIN = CFrame\.new" + V3)
DIR = lire(r"local COUTEAU_DIR = Vector3\.new" + V3)
g = lire(r"local COUTEAU_ROT = CFrame\.fromMatrix\(Vector3\.zero,\s*Vector3\.new" + V3 + r",\s*Vector3\.new" + V3)
unit = lambda v: v / np.linalg.norm(v)
RX, RY, RZ = unit(g[:3]), unit(g[3:]), -unit(DIR)          # normale du plat, dos (Z+ du modèle), -lame (Y+ du modèle)
g = lire(r"brasAccroche\(COUTEAU_MAIN,\s*COUTEAU_MAIN\.Position \+ Vector3\.new" + V3 + r",\s*Vector3\.new" + V3)
GRIP, COUDE = MAIN + g[:3], unit(g[3:6])
TAN = math.tan(math.radians(40))
ASPECT = 16 / 9
def ecran(p):
    """repère caméra Roblox -> % de l'écran (0,0 = haut gauche)"""
    if p[2] > -0.05: return None
    return (50 + 50 * p[0] / (-p[2] * TAN * ASPECT), 50 - 50 * p[1] / (-p[2] * TAN))
def quat(q):
    x, y, z, w = np.array(q) / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def piste(nom):
    bloc = re.search(r"local " + nom + r" = construirePiste\(\{(.*?)\n\}\)", T, re.S).group(1)
    return [[float(x) for x in re.findall(r"-?[\d.]+", l)] for l in bloc.strip().splitlines()]
def local(y, z):
    """point du modèle Blender (0, y, z) -> repère de la main"""
    return RY * z + RZ * y
def pose(l):
    R = quat(l[4:8]); t = np.array(l[1:4])
    return R, t
FMT = lambda e: "  hors  " if e is None else "%5.0f,%4.0f" % e
if __name__ == "__main__":
    print("repos : garde", FMT(ecran(MAIN + local(-0.443, 0))), " milieu", FMT(ecran(MAIN + local(-1.35, 0))), " pointe", FMT(ecran(MAIN + local(-2.3, 0))))
    for nom in ("PISTE_COUP_1", "PISTE_COUP_2"):
        P = piste(nom)
        print("\n" + nom + "   (x %, y %) garde | milieu | pointe | mene : fil>0, dos<0 | plat vu (1 = plat face a l'oeil)")
        prec = None
        for l in P:
            R, t = pose(l)
            pts = [MAIN + t + R @ local(y, 0) for y in (-0.443, -1.35, -2.3)]
            mene = ""
            if prec is not None:
                # vitesse du milieu de lame dans le repère de la lame, composante perpendiculaire à la vue
                v = (pts[1] - prec[0]) / (l[0] - prec[1])
                dos, nor = R @ RY, R @ RX
                s = np.linalg.norm(v)
                mene = "%+.2f fil, %+.2f plat (v=%.0f)" % (-v @ dos / s, v @ nor / s, s)
            vue = abs(unit(pts[1]) @ (R @ RX))
            print("%.3f  %s | %s | %s | %-34s | %.2f" % (l[0], *[FMT(ecran(p)) for p in pts], mene, vue))
            prec = (pts[1], l[0])
    # ---- ce que le bras cache au repos : boîte 0,96 x 0,93, bout plat à 0,5 devant la prise du bras
    look = -COUDE
    droite = unit(np.cross(look, [0, 1, 0])); haut = np.cross(droite, look)
    B = np.array([droite, haut, -look])                     # lignes : repère du bras (z = vers le coude)
    lo, hi = np.array([-0.48, -0.465, -0.5]), np.array([0.48, 0.465, 12.0])
    def cache(p):
        o, d = B @ (-GRIP), B @ p
        with np.errstate(divide="ignore", invalid="ignore"):
            a, b = (lo - o) / d, (hi - o) / d
        t0, t1 = np.max(np.minimum(a, b)), np.min(np.maximum(a, b))
        return t0 < t1 and t0 < 1.0 and t1 > 0
    print("\nplan de la lame au repos : # = cache par le bras (colonnes : y du modele, lignes : z du modele, z+ = bas de l'ecran)")
    ys = np.arange(-1.3, 1.31, 0.1)
    print("  z\\y  " + "".join("%5.1f" % y for y in ys))
    for z in np.arange(-0.9, 0.95, 0.1):
        print("%5.1f  " % z + "".join("    #" if cache(MAIN + local(y, z)) else "    ." for y in ys))
