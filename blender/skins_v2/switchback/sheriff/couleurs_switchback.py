# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LES 4 COULEURS (Rosewood, Ivory, Blackout, Emerald). Python seul :
  python.exe -I -B couleurs_switchback.py [noms...]      -> couleurs/Switchback_<Couleur>_Couleur.png (+ _Metal quand elle change ; rugosité et normales : celles de la base) et couleurs/palettes.json
Teintes : docs/skins_v2/DIRECTION_ARTISTIQUE.md §1, recalées sur le palettes.json du couteau (qui fait foi). L'acier reste de l'acier.
"""
import os, sys, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import numpy as np
from palettes import rgb
from formes_switchback import doux
import formes_switchback as F
NOMS = ("Rosewood", "Ivory", "Blackout", "Emerald")


def _axe_bois(T):
    """fil du bois : il suit chaque manche ; -> (le long, en travers, épaisseur) en mm"""
    P = T["pos"]
    Y, Z = P[:, 1], P[:, 2]
    a, t = np.zeros(len(Y)), np.full(len(Y), 1e9)
    for d in (F.M_AR, F.M_AV, F.M_BRAS, F.OEIL):
        A = d["axe"]
        L = F.longueur(A)
        q = np.full(len(Y), 1e9)
        s = np.zeros(len(Y))
        v = np.zeros(len(Y))
        for i in range(0, len(A) - 4, 4):
            e = A[i + 4] - A[i]
            l2 = e @ e
            u = np.clip(((Y - A[i, 0]) * e[0] + (Z - A[i, 1]) * e[1]) / l2, 0, 1)
            dy, dz = Y - A[i, 0] - u * e[0], Z - A[i, 1] - u * e[1]
            r = np.hypot(dy, dz)
            k = r < q
            q = np.where(k, r, q)
            s = np.where(k, L[i] + u * np.sqrt(l2), s)
            v = np.where(k, (e[0] * dz - e[1] * dy) / np.sqrt(l2), v)
        k = q < np.abs(t)
        t = np.where(k, v, t)
        a = np.where(k, s, a)
    return a, t, P[:, 0]


def bois_de_rose(C, T, p, k):
    """veines longues et fines, cernes sombres, pores ; verni satiné"""
    from peindre_switchback import bruit, fbm
    a, t, x = _axe_bois(T)
    onde = 2.2 * (fbm(a / 34.0, t / 15.0 + x / 22.0, 3, 91) - 0.5)
    c = t + onde * 2.0 + 0.35 * np.abs(x)
    cerne = 0.5 + 0.5 * np.sin(c * 2.7 + 3.0 * (bruit(a / 52.0, c / 9.0, 93) - 0.5))
    fil = bruit(a * 0.035, c * 3.6, 94)
    pore = doux(bruit(a * 0.16, c * 7.5, 95), 0.74, 0.90)
    col = np.asarray(p["bois_f"], np.float32) + (np.asarray(p["bois_d"], np.float32) - np.asarray(p["bois_f"], np.float32)) * np.clip(0.34 + 0.40 * cerne ** 1.5 + 0.36 * (fil - 0.3), 0, 1)[:, None]
    col *= (1 - 0.40 * pore)[:, None]
    C.pose(k, col, 0.0, 0.46)
    C.h += k * (-0.05 * pore + 0.008 * fil)


# teintes du couteau (../couteau/palettes_switchback.py, qui fait foi), dites avec les mots de cette peinture
def rosewood(b):
    return dict(ti=rgb(108, 46, 32), ti_a=rgb(168, 92, 62), ti_a2=rgb(182, 108, 76), ti_c=rgb(46, 20, 16), ti_m=0.0, ti_am=0.0, ti_r=0.46, ti_af=0.60, rain=rgb(40, 20, 16), rain_m=0.1, filet=rgb(206, 166, 98), trou=rgb(40, 20, 16),
                bois=bois_de_rose, bois_f=rgb(64, 26, 19), bois_d=rgb(146, 72, 48),
                carc=dict(ti=rgb(84, 73, 67), ti_a=rgb(150, 133, 118), ti_a2=rgb(170, 152, 136), ti_c=rgb(46, 38, 34), ti_m=0.62, ti_am=0.70, ti_r=0.44, ti_af=0.9, rain=rgb(34, 27, 24), trou=rgb(34, 27, 24), rain_m=0.4),
                acier=rgb(160, 155, 149), poli=rgb(212, 206, 197), bar=rgb(166, 161, 154), plat_f=rgb(154, 149, 143), plat_d=rgb(192, 185, 176), bis_f=rgb(96, 91, 86), bis_c=rgb(156, 149, 141), fil=rgb(228, 222, 212), contre=rgb(218, 212, 203),
                vis=rgb(206, 166, 96), vis_c=rgb(232, 200, 136), creux=rgb(62, 42, 26), laiton=rgb(206, 166, 96), goujon=rgb(206, 166, 96), goujon_m=0.95, cann=rgb(66, 54, 48), mire=rgb(52, 26, 20))


def ivory(b):
    return dict(ti=rgb(216, 207, 188), ti_a=rgb(234, 228, 214), ti_a2=rgb(240, 235, 223), ti_c=rgb(132, 122, 106), ti_m=0.0, ti_am=0.0, ti_r=0.50, ti_af=0.7, rain=rgb(58, 76, 100), rain_m=0.1, filet=rgb(190, 180, 160), trou=rgb(58, 76, 100),
                plat_f=rgb(160, 163, 168), plat_d=rgb(190, 193, 198), bis_f=rgb(82, 93, 110), bis_c=rgb(146, 156, 170),
                carc=dict(ti=rgb(76, 86, 101), ti_a=rgb(134, 147, 165), ti_a2=rgb(152, 165, 183), ti_c=rgb(42, 50, 63), ti_m=0.55, ti_am=0.66, ti_r=0.45, ti_af=0.9, rain=rgb(34, 44, 60), trou=rgb(34, 44, 60), rain_m=0.4),
                vis=rgb(220, 176, 88), vis_c=rgb(242, 210, 140), creux=rgb(74, 54, 26), goujon=rgb(220, 176, 88), goujon_m=0.95, cann=rgb(58, 76, 100), mire=rgb(58, 72, 94), laiton=rgb(220, 176, 88))


def blackout(b):
    return dict(ti=rgb(37, 39, 44), ti_a=rgb(92, 97, 105), ti_a2=rgb(108, 113, 122), ti_c=rgb(20, 21, 25), ti_m=0.35, ti_am=0.5, ti_r=0.48, ti_af=0.9, rain=rgb(14, 15, 18), rain_m=0.2, filet=rgb(74, 78, 86), trou=rgb(14, 15, 18),
                acier=rgb(80, 83, 89), poli=rgb(160, 165, 172), bar=rgb(78, 81, 87), plat_f=rgb(70, 72, 78), plat_d=rgb(96, 99, 106), bis_f=rgb(48, 50, 55), bis_c=rgb(78, 81, 88), bis_m=0.6, ac_m=0.80, fil=rgb(228, 231, 236), contre=rgb(118, 122, 130),
                vis=rgb(104, 108, 114), vis_c=rgb(160, 165, 172), creux=rgb(22, 23, 27), goujon=rgb(146, 22, 28), goujon_m=0.5, laiton=rgb(150, 30, 34), laiton_c=rgb(206, 60, 58), cann=rgb(20, 21, 25), mire=rgb(30, 31, 35))


def emerald(b):
    return dict(ti=rgb(16, 90, 68), ti_a=rgb(66, 150, 120), ti_a2=rgb(88, 168, 138), ti_c=rgb(8, 40, 32), ti_m=0.55, ti_am=0.66, ti_r=0.46, ti_af=0.8, rain=rgb(8, 38, 31), rain_m=0.3, filet=rgb(200, 164, 100), trou=rgb(8, 38, 31),
                vis=rgb(204, 168, 100), vis_c=rgb(232, 204, 142), creux=rgb(54, 44, 26), goujon=rgb(204, 168, 100), goujon_m=0.95, laiton=rgb(204, 168, 100), cann=rgb(12, 62, 48), mire=rgb(16, 44, 36))


PALETTES = {"Rosewood": rosewood, "Ivory": ivory, "Blackout": blackout, "Emerald": emerald}


CHAMPS = ("idee", "matiere", "lueur", "pastille", "corps", "crosse", "detail", "accent", "effets")
MATIERES = {
    "Rosewood": "Manches et bras en bois de rose à longues veines sombres, carcasse bronze sombre, chanfreins patinés, filets et vis de laiton ; lame, canon et barillet d'acier brossé à reflet chaud",
    "Ivory": "Manches et bras blanc os satinés, carcasse et rainures bleu ardoise, vis et goujon d'or ; acier clair au biseau bleu ardoise",
    "Blackout": "Manches noir satiné, canon et barillet d'acier noirci, fil et chanfreins polis, goujon et bagues rouge sombre",
    "Emerald": "Manches, carcasse et bras anodisés vert émeraude satinés, filets et vis de laiton ; lame, canon et barillet d'acier brossé",
}


def palettes_json():
    """la fiche du jeu : mêmes idées, pastilles et effets que le couteau (son palettes.json fait foi), nos matières et nos fichiers"""
    c = os.path.normpath(os.path.join(ICI, "..", "couteau"))
    if os.path.exists(os.path.join(c, "couleurs", "palettes.json")):
        K = {e["court"]: e for e in json.load(open(os.path.join(c, "couleurs", "palettes.json"), encoding="utf-8"))}
    else:                                                           # le couteau n'a pas encore écrit sa fiche : on lit sa source
        import runpy
        K = runpy.run_path(os.path.join(c, "palettes_switchback.py"), run_name="lecture")["COULEURS"]
    L = []
    d = "blender/skins_v2/switchback/sheriff/couleurs/"
    for n in NOMS:
        t = {k: d + "Switchback_%s_%s.png" % (n, s) for k, s in (("couleur", "Couleur"), ("metal", "Metal")) if os.path.exists(os.path.join(ICI, "couleurs", "Switchback_%s_%s.png" % (n, s)))}
        e = {"id": "Switchback_" + n, "base": "Switchback", "nom": "Switchback " + n, "court": n}
        e.update({k: ({x: list(y) for x, y in K[n][k].items()} if k == "effets" else list(K[n][k]) if isinstance(K[n][k], (list, tuple)) else K[n][k]) for k in CHAMPS})
        e["idee"] = e["idee"].replace("Le couteau du", "L'arme du")
        e.update(matiere=MATIERES[n], textures=t, unis={}, icone=d + "Switchback_%s_Icone.png" % n)
        L.append(e)
    json.dump(L, open(os.path.join(ICI, "couleurs", "palettes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import palettes as Pa, peindre_switchback as Pe
    os.makedirs(os.path.join(ICI, "couleurs"), exist_ok=True)
    if "fiche" not in sys.argv:
        for n in (sys.argv[1:] or NOMS):
            Pe.peindre(Pa.palette(n), os.path.join(ICI, "couleurs"), "Switchback_" + n, ("Couleur",) if n == "Emerald" else ("Couleur", "Metal"))
    palettes_json()
