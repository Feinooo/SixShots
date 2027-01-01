# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN : LES 4 COULEURS (numpy). Les teintes ne sont pas recopiées : on lit blender/couteaux/couleurs/LastTrain/palettes.py (le couteau),
et on ne refait ici que les dessins propres à une matière, sur les formes du Sheriff, aux mêmes dimensions (en studs).
  python -I -B palettes_sheriff.py [GoldenSpike Snowplow Turquoise NightOwl]   peint LastTrain_<Couleur>_Couleur.png (2048), et _Metal.png quand il change
"""
import os, sys, math, importlib.util
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SH = os.path.normpath(os.path.join(ICI, "..", "sheriff"))
CO = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "couleurs"))
for d in (CO, SH):
    if d not in sys.path:
        sys.path.insert(0, d)
import peindre_lasttrain_sheriff as Pe
import formes_sheriff as F
from formes_sheriff import doux, STUD
_s = importlib.util.spec_from_file_location("palettes_couteau", os.path.join(CO, "LastTrain", "palettes.py"))
Pk = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Pk)
rgb = Pk.rgb


# ------------------------------------------------------------------ repères
def barreaux(z):
    return z["pl"]("barreau", "barreau_d") * 1.0


def deplie(P, N, z):
    """la tôle mise à plat, en studs : u = le long du canon, h = vers le bas ; et un masque (1 au milieu d'une face, 0 sur un chant arrondi)"""
    x, y, h = P[:, 0] / STUD, P[:, 1] / STUD, -P[:, 2] / STUD
    n = np.abs(N)
    u, v = y.copy(), h.copy()
    k = n[:, 1] > 0.7
    u[k] = np.abs(x[k])
    k = n[:, 2] > 0.7
    v[k] = np.abs(x[k])
    m = doux(n.max(1), 0.72, 0.90)
    r = z["pl"]("chaudiere_tour", "fumee_tour") & (np.hypot(P[:, 0], P[:, 2] - F.ZB) > F.R_CH - 0.6)
    a = np.arctan2(P[:, 2] - F.ZB, np.abs(P[:, 0]))
    v[r] = -(a * F.R_CH / STUD)[r]
    u[r] = y[r]
    m[r] = 1.0
    return u, v, m.astype(np.float32)


def panneaux(P, z, marge=5.2):
    """les grandes tôles à décorer : viroles de la chaudière (entre deux cerclages), flanc et dos de la cabine. -> masque, et distance (mm) au bord du panneau.
    Sur une arme entière, un motif posé partout fait de l'osier : le reste de la tôle reste lisse."""
    x, y, h = P[:, 0], P[:, 1], P[:, 2]
    d = np.full(len(P), -9.0, np.float32)
    r = np.hypot(x, h - F.ZB)
    t = z["pl"]("chaudiere_tour") & (np.abs(r - F.R_CH) < 0.5)
    b = np.full(len(P), 99.0)
    for yb, l in F.BANDES + [(F.Y_CH[1] + 1.0, 4.0)]:
        b = np.minimum(b, np.abs(y - yb) - l / 2)
    a = np.degrees(np.arctan2(h - F.ZB, np.abs(x)))
    d = np.where(t, np.minimum(b, (62 - np.abs(a - 14)) * np.pi / 180 * F.R_CH), d)
    j = z["pl"]("joue") & (np.abs(x) > F.X_CAB - 0.4)
    d = np.where(j, np.minimum(np.minimum(y - F.CAB_Y[0] - 1.8, F.CAB_Y[1] - 0.6 - y), np.minimum(h - 18.4, 84.0 - h)), d)
    k = z["pl"]("dos") & (y > F.Y_DOS[1] - 0.4)
    d = np.where(k, np.minimum(np.minimum(np.abs(x) - 4.3, F.X_DOS - 2.2 - np.abs(x)), np.minimum(h - 18.8, 84.0 - h)), d)
    return doux(d, marge - 0.25, marge + 0.25).astype(np.float32), d


# ------------------------------------------------------------------ GOLDEN SPIKE : l'or gravé en losanges, ferrures d'acier bruni
def or_grave(C, P, N, z):
    u, h, k = deplie(P, N, z)
    pas = 0.052
    a, b = (u + h * 1.25) / pas, (u - h * 1.25) / pas
    d = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * pas * 0.78
    pt = np.hypot(a - np.floor(a) - 0.5, b - np.floor(b) - 0.5) * pas
    q, bord = panneaux(P, z, 2.6)
    k = (1 - barreaux(z)) * k * q * (0.45 + 0.55 * doux(z["vol"](P, 20, 3, 301), 0.36, 0.56)) * doux(z["ao"], 0.35, 0.65)
    C.pose(0.80 * (1 - doux(np.abs(bord - 1.9), 0.16, 0.42)), rgb(112, 68, 16), 0.6, 0.55)              # un filet gravé encadre chaque panneau
    C.pose(0.60 * k * (1 - doux(d, 0.0012, 0.0030)), rgb(112, 68, 16), 0.6, 0.55)
    C.pose(0.75 * k * (1 - doux(pt, 0.0034, 0.0056)), rgb(255, 226, 140), 0.9, 0.38)
    C.pose(barreaux(z), rgb(104, 104, 114) * (0.80 + 0.45 * z["ar"])[:, None], 0.8, 0.44)


# ------------------------------------------------------------------ SNOWPLOW : émail blanc, orange de sécurité, neige
def rayures(C, P, t):
    """bandes de sécurité orange et bleu nuit, en biais"""
    a = ((P[:, 1] - P[:, 2] + 0.9 * np.abs(P[:, 0])) / STUD / 0.115) % 1.0
    C.pose(t, rgb(28, 50, 96), 0.0, 0.46)
    C.pose(t * doux(a, 0.04, 0.08) * (1 - doux(a, 0.50, 0.54)), rgb(250, 128, 20), 0.0, 0.46)


def neige(C, P, h, haut, prof, ou):
    """une couche de neige qui descend en festons sous la cote « haut » (mm, h = la hauteur du point), là où le masque « ou » le dit"""
    s = (P[:, 1] + 0.8 * P[:, 0]) / STUD
    f = haut - prof * (0.55 + 0.45 * np.sin(s * 74 + 1.7 * np.sin(s * 31)))
    t = doux(h, f - 0.35, f + 0.35) * ou
    C.pose(0.75 * doux(h, f - 1.8, f - 0.2) * ou, rgb(120, 160, 206), 0.0, 0.6)          # son ombre bleue
    C.pose(t, rgb(250, 253, 255), 0.0, 0.62)
    C.pose(0.55 * t * (1 - doux(h, f + 0.1, f + 1.5)), rgb(186, 212, 238), 0.0, 0.6)


def chassis_neige(C, P, N, z):
    flanc = doux(np.abs(N[:, 0]), 0.70, 0.90)
    b = np.maximum(z["pl"]("cadre", "cadre_b", "flasque") * (1 - doux(P[:, 2], 17.4, 17.9)) * (P[:, 1] < 8.5), z["pl"]("longeron") * (1 - doux(P[:, 2], 26.5, 27.0))) * flanc
    b = np.maximum(b, z["pl"]("tiroir") * flanc)
    rayures(C, P, b)
    C.pose(0.55 * flanc * (1 - doux(z["ao"], 0.35, 0.80)) * (1 - b), rgb(150, 184, 220), 0.0, 0.55)               # givre bleuté dans les creux
    C.pose(barreaux(z), rgb(58, 84, 128) * (0.80 + 0.45 * z["ar"])[:, None], 0.0, 0.46)


def laiton_neige(C, P, N, z):
    pl, h = z["pl"], P[:, 2]
    neige(C, P, h, F.Z_CHEM, 4.6, pl("cheminee_tour") * 1.0)                                # un bonnet de neige sur la cheminée et sur le dôme
    neige(C, P, h, 84.5, 5.2, pl("dome_tour") * 1.0)
    neige(C, P, h, F.toit(P[:, 0]), 1.9, pl("rive", "rive_chant") * 1.0)
    neige(C, P, h, 76.5, 3.4, pl("chaudiere_tour") * 1.0)                                   # et un peu en haut des cerclages


def rouge_neige(C, P, N, z):
    rayures(C, P, z["pl"]("traverse", "traverse_b") * doux(np.abs(N[:, 1]), 0.7, 0.9))         # la traverse du chasse-neige


# ------------------------------------------------------------------ TURQUOISE : la pierre veinée, sertie d'argent
def pierre(C, P, N, z):
    v = z["vol"]
    n = v(P, 9, 4, 321)
    c = rgb(18, 142, 146) + (rgb(92, 214, 196) - rgb(18, 142, 146)) * doux(n, 0.34, 0.64)[:, None]
    C.pose((1 - 0.65 * z["u"]) * doux(z["ao"], 0.10, 0.45), c, 0.0, 0.42)
    a = np.abs(v(P, 13, 3, 331) - 0.5) + 0.35 * np.abs(v(P, 34, 2, 341) - 0.5)
    b = np.abs(v(P, 21, 3, 351) - 0.5)
    k = np.maximum(1 - doux(a, 0.016, 0.036), 0.80 * (1 - doux(b, 0.005, 0.014)))
    k *= 0.06 + 0.94 * doux(v(P, 5.5, 2, 391), 0.44, 0.60)                                    # les veines par bancs, et de la pierre pure entre eux
    C.pose(0.92 * k, rgb(62, 40, 32), 0.0, 0.55)
    C.pose(0.75 * k * doux(v(P, 60, 2, 361), 0.60, 0.70), rgb(206, 142, 72), 0.0, 0.45)
    C.pose(barreaux(z), rgb(196, 201, 211) * (0.72 + 0.45 * z["ar"])[:, None], 0.9, 0.40)


# ------------------------------------------------------------------ NIGHT OWL : plumes violettes, roues en yeux de hibou
def plumes(C, P, N, z):
    y, h, k_ = deplie(P, N, z)
    px, py = 0.074, 0.056
    k0 = np.floor(h / py)
    d, pl = np.full(len(y), 9.0), np.zeros(len(y))
    for i in (1, 0, -1):
        k = k0 - i
        x = y / px + 0.5 * (k % 2)
        dx = (x - np.floor(x) - 0.5) / 0.52
        dy = (h / py - k - 0.55) / 1.05
        q = np.where(dy < 0, np.abs(dx), np.hypot(dx, dy))
        m = (d > 1) & (q <= 1) & (dy > -0.60)
        d, pl = np.where(m, q, d), np.where(m, np.abs(dx) + 9.0 * (dy > 0.62), pl)
    f = (1 - barreaux(z)) * k_ * doux(z["ao"], 0.20, 0.55) * z["pl"]("chaudiere_tour", "fumee_tour", "joue", "dos", "longeron", "toit_chant", "cadre", "cadre_b")     # (les grandes tôles ; les petites pièces restent lisses)
    C.pose(0.80 * f * (1 - doux(d, 0.30, 0.90)), rgb(70, 42, 138), 0.6, 0.55)
    C.pose(0.70 * f * doux(d, 0.74, 0.86) * (1 - doux(d, 0.95, 1.0)), rgb(186, 162, 246), 0.6, 0.44)
    C.pose(0.50 * f * (1 - doux(pl, 0.05, 0.11)), rgb(150, 122, 224), 0.6, 0.46)
    C.pose(barreaux(z), rgb(188, 192, 210) * (0.72 + 0.45 * z["ar"])[:, None], 0.9, 0.40)


def iris(C, P, N, z):
    for nom, (cy, cz), jb in (("Roue_G_1", F.ROUES[0], 14.1), ("Roue_G_3", F.ROUES[2], F.R_PORT - 1.9)):
        k = (z["piece"] == nom) * 1.0
        r, an = np.hypot(P[:, 1] - cy, P[:, 2] - cz) / jb, np.arctan2(P[:, 2] - cz, P[:, 1] - cy)
        C.pose(0.85 * k * doux(r, 0.58, 0.93), rgb(240, 116, 12), 0.0, 0.46)
        C.pose(0.35 * k * doux(Pe.bruit(an * 9 + 40, r * 0.9, 371), 0.55, 0.75), rgb(255, 236, 130), 0.0, 0.46)
        C.pose(k * (1 - doux(r, 0.39, 0.43)), rgb(34, 22, 58), 0.0, 0.44)                        # la pupille


def argent_nuit(C, P, N, z):
    C.pose(z["pl"]("roue_moyeu_face", "petite_moyeu_face") * 1.0, rgb(104, 92, 140), 0.9, 0.40)


# ------------------------------------------------------------------ LES PALETTES : celles du couteau + ce que le Sheriff a en plus
OTER = ("chassis", "cuivres", "roues", "lame", "numero", "numero_c", "numero_m", "rail")           # dessins et pièces du couteau
def pal(nom, **k):
    d = {a: v for a, v in Pk.COULEURS[nom].items() if a not in OTER}
    d.update(k)
    return d


COULEURS = {
    # ivoire : les lettres sur l'or, comme les roues ; l'acier bruni du couteau est déjà sombre
    "GoldenSpike": pal("GoldenSpike", motif=or_grave, rail=Pk.COULEURS["GoldenSpike"]["rail"] * 0.92, numero=rgb(236, 222, 190), numero_c=rgb(252, 246, 228), numero_m=0.2, cerne=rgb(58, 34, 14), acier_k=1.0, service=0.45),
    "Snowplow": pal("Snowplow", motif=chassis_neige, x_laiton=laiton_neige, x_rouge=rouge_neige, numero=Pk.COULEURS["Snowplow"]["numero"], numero_c=Pk.COULEURS["Snowplow"]["numero_c"], numero_m=0.1, cerne=rgb(28, 50, 96), service=0.20),
    "Turquoise": pal("Turquoise", motif=pierre, numero=Pk.COULEURS["Turquoise"]["laiton_c"] * 0.95, numero_c=rgb(250, 252, 255), numero_m=0.55, cerne=rgb(44, 28, 24), service=0.30),              # lettres d'argent : la pierre est déjà dessous
    "NightOwl": pal("NightOwl", motif=plumes, x_laiton=argent_nuit, x_rouge=iris, numero=Pk.COULEURS["NightOwl"]["numero"], numero_c=Pk.COULEURS["NightOwl"]["numero_c"], numero_m=0.9, cerne=rgb(28, 18, 56), service=0.50),
}

if __name__ == "__main__":
    for nom in sys.argv[1:] or list(COULEURS):
        print("==", nom, flush=True)
        Pe.peindre(COULEURS[nom], "LastTrain_" + nom, ICI, ("Couleur", "Metal") if COULEURS[nom]["metal_a_elle"] else ("Couleur",))
