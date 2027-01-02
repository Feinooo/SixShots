"""Du couteau de la vidéo au couteau du jeu. Une pose de la vidéo = place des pivots à l'écran, taille, orientation vue par l'œil, L, B (releve/mesures.py).
On garde à l'écran la même place (en parts de l'image), la même orientation vue par l'œil et, fois `taille`, la même grandeur ; le champ du jeu (80 degrés) n'est pas
celui de l'arme dans la vidéo (53,67) : la profondeur et la rotation de l'axe de visée sont donc recalculées."""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "releve")]
from suivi import expm, logm, FOC
import mesures, simuler as Z
FJ = .5 / Z.math.tan(Z.math.radians(40))                          # focale du jeu, en hauteurs d'écran
AXE = Z.attributs(); AL, AM = AXE["AxeLame"], AXE["AxeMancheA"]; MIL = (AL + AM) / 2; UNITE = float(np.linalg.norm(Z.POINTE - MIL))
V2O = np.array([[0, 0, -1.0], [0, -1, 0], [-1, 0, 0]]).T            # repère de la lame dans la vidéo (x pointe, y tranchant, z face) -> outil : colonnes = X, Y, Z de l'outil
def rot4(R, p=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def mel(R0, R1, a): return expm(a * logm(R1 @ R0.T)) @ R0
def visee(a, b):
    """la plus petite rotation qui amène le rayon a sur le rayon b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-9 else expm(v / s * np.arctan2(s, a @ b))
def rayon_v(x, y): return np.array([(x - 640) / FOC, (360 - y) / FOC, -1.0])
def rayon_j(x, y): return np.array([(x - 640) / 720 / FJ, (360 - y) / 720 / FJ, -1.0])
def ecran(T):
    """pose de la lame dans le jeu (outil -> caméra) -> (x, y, ln taille, R lame vue par l'œil) dans les mêmes unités que le relevé"""
    c = (T @ np.append(MIL, 1))[:3]; x, y = 640 + c[0] / -c[2] * FJ * 720, 360 - c[1] / -c[2] * FJ * 720; s = FJ * UNITE * 720 / -c[2]; return x, y, np.log(s), visee(rayon_j(x, y), rayon_v(x, y)) @ T[:3, :3] @ V2O.T
def jeu(x, y, ls, R):
    """l'inverse : la pose de la lame (outil -> caméra du jeu)"""
    d = FJ * UNITE * 720 / np.exp(ls); r = rayon_j(x, y); O = visee(rayon_v(x, y), r) @ R @ V2O; return rot4(O, r * d - O @ MIL)
def pivot(axe, c, deg): return Z.tr(c) @ Z.axe_angle(axe, Z.math.radians(deg)) @ Z.tr(-np.asarray(c))
REPOS = Z.MAIN @ Z.ROT; EC0 = ecran(REPOS)
def manche(T, L): return T @ np.linalg.inv(pivot((1, 0, 0), AL, L))   # pose de la lame -> pose du manche tenu (repère de l'outil)
def main(TA, glisse=(0, 0, 0)): return np.linalg.inv(Z.MAIN) @ TA @ np.linalg.inv(Z.tr(glisse)) @ np.linalg.inv(Z.ROT)   # -> pD (`droite`) ; glisse : le couteau dans la main
