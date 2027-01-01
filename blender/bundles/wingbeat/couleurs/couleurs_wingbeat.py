# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : LES 4 COULEURS (Morpho, Luna Moth, Glasswing, Peacock), les mêmes que le couteau.
Teintes reprises de blender/couteaux/couleurs/Monarch/palettes.py ; motifs (bande du morpho, lunes, verre, yeux) réécrits en mm pour les ailes, le dos et la crosse du Sheriff.
  python.exe -I -B couleurs_wingbeat.py [dossier d'essai] [noms]   -> Wingbeat_<Nom>_Couleur.png (+ _Metal.png si le métal change)
  python.exe -I -B couleurs_wingbeat.py json                       -> palettes.json
Relief, rugosité et carte émissive : ceux de la base.
"""
import os, sys, math, json
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SHERIFF = os.path.join(os.path.dirname(ICI), "sheriff")
if SHERIFF not in sys.path:
    sys.path.insert(0, SHERIFF)
import formes_wingbeat as F
import palettes as Pa
from palettes import rgb
doux = F.doux
plein = lambda c, z: np.broadcast_to(c, z["c"].shape)


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def anneau(q, r0, r1, aa=0.12):
    return doux(q, r0 - aa, r0 + aa) * (1 - doux(q, r1 - aa, r1 + aa))


# centre (a, b) et rayon des lunes et des yeux, par panneau : sur les ailes, la place exacte du couteau
_K = lambda y, w: tuple(float(x) for x in F.kn(y, w))
LUNES = {"av": [(*_K(-0.560, 0.232), 7.0)], "ar": [(*_K(0.030, 0.205), 6.6)], "dos": [(31.0, 13.2, 3.7), (55.5, 9.4, 3.9)], "crosse": [(52.5, -66.0, 6.4)]}
YEUX = {"av": [(*_K(-0.560, 0.226), 10.0)], "ar": [(*_K(0.050, 0.205), 10.0)], "dos": [(31.5, 13.0, 4.7), (55.5, 9.3, 5.0)], "crosse": [(52.5, -66.0, 8.4)]}


# ------------------------------------------------------------------ MORPHO
def pan_morpho(z):
    r = z["r"]
    on = r * 1.45 + 0.10 * np.sin(z["ang"] * 5.0 + 1.0) + 0.10 * (z["fib"] - 0.5)
    c = mel(plein(rgb(16, 74, 236), z), rgb(28, 190, 255), doux(on, 0.38, 0.62) * (1 - doux(on, 0.86, 1.06)))
    c = mel(c, rgb(150, 244, 255), 0.70 * doux(on, 0.56, 0.68) * (1 - doux(on, 0.74, 0.86)) * doux(z["fib"], 0.30, 0.62))
    c = mel(c, rgb(70, 50, 206), 0.80 * doux(on, 1.22, 1.62))
    c = mel(c, rgb(70, 50, 206), 0.60 * (1 - doux(on, 0.12, 0.30)))
    return mel(c, rgb(10, 24, 124), 0.80 * (1 - doux(z["f"], 0.0, 1.3)))


def plat_bleui(c, t):
    """acier bleui à la flamme : violet, bleu, paille, puis l'acier nu ; t = 0 côté carcasse (ou côté bague), 1 au bout"""
    k = c / np.maximum(c.mean(-1, keepdims=True), 1e-3)
    a = mel(np.broadcast_to(rgb(100, 82, 160), c.shape), rgb(62, 104, 186), doux(t, 0.02, 0.20))
    a = mel(a, rgb(104, 150, 204), doux(t, 0.30, 0.50))
    a = mel(a, rgb(184, 164, 130), doux(t, 0.52, 0.66))
    return mel(a, c, doux(t, 0.66, 0.84)) * (0.6 + 0.4 * k)


# ------------------------------------------------------------------ LUNA MOTH
def pan_luna(z):
    c = mel(plein(rgb(196, 238, 142), z), rgb(98, 206, 150), doux(z["r"], 0.22, 0.92))
    c = mel(c, rgb(48, 146, 108), 0.85 * (1 - doux(z["f"], 0.0, 1.7)))
    return mel(c, rgb(226, 250, 188), 0.45 * doux(z["fib"], 0.58, 0.82) * z["coeur"])


def lunes(C, z):
    for y, w, R in LUNES[z["nom"]]:
        q = np.hypot(z["a"] - y, z["b"] - w)
        C.pose(anneau(q, -1, R * 1.24), rgb(92, 30, 78), 0.0)
        C.pose(anneau(q, -1, R), rgb(255, 206, 66), 0.0)
        q2 = np.hypot(z["a"] - y - 0.34 * R, z["b"] - w - 0.24 * R)
        C.pose(anneau(q, -1, R * 1.02) * anneau(q2, -1, R * 0.76), rgb(92, 30, 78), 0.0)


# ------------------------------------------------------------------ GLASSWING
def pan_verre(z):
    F2, _ = z["champ"](z["a"] - 2.9, z["b"] + 3.2)
    k = 1.9 if z["nom"] == "dos" else 1.0
    t = k * (z["a"] * 0.80 / 96 + z["b"] * 1.35 / 122)
    c = mel(plein(rgb(138, 206, 226), z), rgb(164, 176, 236), 0.45 * (0.5 + 0.5 * np.sin(t * 22 + 1.0)))
    c = mel(c, rgb(150, 232, 214), 0.45 * (0.5 + 0.5 * np.sin(t * 22 + 3.2)))
    c = mel(c, rgb(92, 140, 164), 0.50 * (1 - doux(np.abs(F2), 0.10, 0.60)) + 0.22 * (1 - doux(F2, -0.4, 0.2)))
    u = t / 0.250
    u = u - np.floor(u)
    refl = np.maximum(anneau(u, 0.16, 0.36, 0.015), anneau(u, 0.45, 0.51, 0.012))
    c = mel(c, rgb(246, 252, 254), 0.92 * refl * doux(z["f"], 0.3, 0.8))
    c = mel(c, rgb(28, 92, 116), 0.85 * (1 - doux(z["f"], 0.0, 0.85)))
    return mel(c, rgb(206, 236, 242), 0.65 * anneau(z["f"], 0.85, 1.25, 0.15))


# ------------------------------------------------------------------ PEACOCK
def pan_paon(z):
    c = mel(plein(rgb(118, 12, 20), z), rgb(196, 30, 24), z["coeur"] * (0.80 + 0.5 * (z["fib"] - 0.5)))
    return mel(c, rgb(232, 78, 44), 0.40 * doux(z["fib"], 0.62, 0.86) * z["coeur"])


def yeux(C, z):
    for y, w, R in YEUX[z["nom"]]:
        dy, dw = z["a"] - y, z["b"] - w
        q = np.hypot(dy, dw)
        an = np.arctan2(dw, dy)
        C.pose(anneau(q, -1, R * 1.10), rgb(22, 14, 26), 0.0)
        C.pose(anneau(q, -1, R), rgb(250, 210, 112), 0.0)
        C.pose(anneau(q, -1, R * 0.80), rgb(20, 14, 34), 0.0)
        ray = 0.5 + 0.5 * np.sin(an * 15 + 2.0 * np.sin(an * 3))
        c = mel(np.broadcast_to(rgb(74, 190, 255), C.c.shape), rgb(38, 72, 232), doux(q / R, 0.24, 0.58))
        c = mel(c, rgb(150, 116, 250), 0.55 * ray * doux(q / R, 0.40, 0.66))
        C.pose(anneau(q, -1, R * 0.68), c, 0.0)
        C.pose(anneau(np.hypot(dy - 0.16 * R, dw + 0.10 * R), -1, R * 0.30), rgb(40, 14, 44), 0.0)
        for k in range(4):
            u = math.radians(118 + 30 * k)
            C.pose(anneau(np.hypot(dy - 0.50 * R * math.cos(u), dw - 0.50 * R * math.sin(u)), -1, R * (0.115 - 0.012 * k)), rgb(214, 238, 255), 0.0)


# ------------------------------------------------------------------ LES PALETTES (ce qui n'est pas redonné vient de la base)
COULEURS = {
    "Morpho": dict(
        cadre=rgb(20, 18, 30), cadre_use=rgb(96, 98, 128), nerv_use=rgb(70, 84, 130), ecaille=rgb(226, 232, 255), laque=rgb(36, 35, 54), laque_use=rgb(112, 116, 156),
        bord=rgb(10, 34, 150), coeur=rgb(18, 116, 255), pied=rgb(6, 18, 96), fibre=rgb(20, 60, 214), fibre_f=0.30, pan_m=0.55, panneau=pan_morpho,
        points=[rgb(240, 246, 255)], points_b=rgb(150, 176, 214),
        **{"or": rgb(196, 204, 216)}, or_c=rgb(230, 235, 242), or_f=rgb(112, 120, 138), or_j=rgb(238, 200, 120),
        jade=rgb(134, 86, 50), jade_c=rgb(186, 134, 84), jade_f=rgb(78, 46, 28), ocelle_j=(rgb(26, 18, 20), rgb(150, 210, 255)),
        plat=plat_bleui, grave=rgb(204, 214, 230), grave_bord=rgb(44, 52, 88), filet=rgb(44, 48, 74), mire=rgb(28, 190, 255)),
    "LunaMoth": dict(
        cadre=rgb(104, 34, 86), cadre_use=rgb(188, 116, 164), nerv_use=rgb(164, 88, 134), use_f=0.70, ecaille=rgb(255, 210, 240), ecaille_f=0.035, laque=rgb(98, 36, 84), laque_use=rgb(188, 116, 164),
        bord=rgb(96, 186, 140), coeur=rgb(206, 244, 196), pied=rgb(52, 122, 96), fibre=rgb(116, 204, 150), fibre_f=0.30, panneau=pan_luna, motif=lunes,
        points=[rgb(255, 226, 120)], points_b=rgb(210, 164, 90),
        jade=rgb(134, 96, 190), jade_c=rgb(188, 156, 232), jade_f=rgb(84, 52, 138), or_j=rgb(255, 214, 96),
        plat_d=rgb(140, 146, 154), plat_f=rgb(160, 167, 174), grave=rgb(214, 178, 84), grave_bord=rgb(92, 84, 70), filet=rgb(92, 40, 78), mire=rgb(255, 206, 66)),
    "Glasswing": dict(
        cadre=rgb(196, 124, 106), cadre_m=0.92, cadre_var=0.14, cadre_use=rgb(255, 214, 202), nerv_use=rgb(252, 202, 184), use_f=0.90, laque=rgb(158, 96, 82), laque_m=0.92, laque_use=rgb(255, 214, 202),
        ecaille=rgb(255, 214, 200), ecaille_f=0.010,
        bord=rgb(150, 190, 200), coeur=rgb(206, 230, 234), pied=rgb(64, 110, 122), fibre=rgb(196, 220, 226), fibre_f=0.10, panneau=pan_verre,
        points=[rgb(252, 248, 242)], points_b=rgb(150, 96, 92),
        **{"or": rgb(190, 190, 192)}, or_c=rgb(230, 230, 230), or_f=rgb(108, 110, 120), or_j=rgb(236, 226, 214),
        jade=rgb(206, 84, 98), jade_c=rgb(240, 146, 150), jade_f=rgb(140, 42, 62),
        bar=rgb(206, 192, 164), bar_c=rgb(242, 234, 214), bar_f=rgb(150, 132, 104),
        grave=rgb(40, 104, 140), grave_bord=rgb(30, 50, 66), filet=rgb(40, 66, 84), mire=rgb(96, 214, 240)),
    "Peacock": dict(
        cadre=rgb(58, 40, 38), cadre_use=rgb(150, 116, 96), nerv_use=rgb(140, 92, 72), use_f=0.65, ecaille=rgb(255, 214, 184), ecaille_f=0.030, laque=rgb(58, 40, 38), laque_use=rgb(150, 116, 96),
        bord=rgb(118, 12, 20), coeur=rgb(196, 30, 24), pied=rgb(70, 6, 14), fibre=rgb(140, 14, 20), fibre_f=0.35, panneau=pan_paon, motif=yeux,
        points=[rgb(120, 190, 250), rgb(246, 226, 170)], points_b=rgb(90, 100, 150),
        jade=rgb(40, 78, 148), jade_c=rgb(92, 142, 214), jade_f=rgb(22, 40, 92), or_j=rgb(250, 206, 110),
        plat_d=rgb(112, 108, 112), plat_f=rgb(134, 130, 134), grave=rgb(226, 172, 76), grave_bord=rgb(66, 54, 48), filet=rgb(52, 38, 34), mire=rgb(250, 210, 112)),
}
Pa.COULEURS.update(COULEURS)
NOMS = list(COULEURS)
METAL = ("Morpho", "Glasswing")                                     # ceux dont le métal change

# EmissiveTint / EmissiveStrength : valeurs du couteau ; "barillet" = son émail
LUEURS = {
    "Base": dict(defaut=((235, 118, 20), 0.50), barillet=((60, 196, 140), 0.45)),
    "Morpho": dict(defaut=((120, 180, 255), 0.90), barillet=((235, 170, 110), 0.45)),
    "LunaMoth": dict(defaut=((200, 255, 170), 0.50), barillet=((190, 140, 255), 0.50)),
    "Glasswing": dict(defaut=((190, 240, 255), 0.55), barillet=((255, 232, 190), 0.45)),
    "Peacock": dict(defaut=((255, 150, 130), 0.75), barillet=((110, 170, 255), 0.55)),
}
FICHES = {
    "Morpho": ("Le grand papillon bleu des tropiques : ses ailes sont en métal bleu qui vire au turquoise, et le barillet porte les petits yeux bruns du revers.",
               "Ailes de métal bleu irisé, laque noire, barillet et revers bruns à ocelles, argent ; canon bleui à la flamme, du violet au paille jusqu'à l'acier nu", "Bleu électrique"),
    "LunaMoth": ("Le papillon lune : ailes vert d'eau, bord prune, et un croissant de lune dans chaque aile.",
                 "Écailles vert d'eau poudrées, carcasse prune, barillet lilas, points et lunes jaunes ; acier clair gravé d'or", "Vert tendre, barillet lilas"),
    "Glasswing": ("Le papillon de verre : on voit à travers ses ailes, serties dans du cuivre rose.",
                  "Verre à reflets, carcasse de cuivre rose poli (métal), barillet de nacre champagne, argent ; acier de la base, gravé d'une plume bleue", "Bleu glacé, barillet doré pâle"),
    "Peacock": ("Le paon-du-jour : velours rouge et grands ocelles bleus pour faire peur aux oiseaux.",
                "Velours rouge brique, carcasse brune, barillet bleu, ocelles bleus cerclés de jaune ; acier gris gravé d'or", "Rouge braise, barillet bleu"),
}


def ecrire_json():
    src = json.load(open("C:/Users/User/Documents/SixShots/docs/couteaux/couleurs/palettes_couteaux.json", encoding="utf-8"))
    L = src if isinstance(src, list) else src.get("couleurs", src)
    L = L if isinstance(L, list) else list(L.values())
    K = {e["id"]: e for e in L if str(e.get("id", "")).startswith("Monarch_")}
    i8 = lambda c: [int(round(float(v) * 255)) for v in c]
    out = []
    for n in NOMS:
        e, p = K["Monarch_" + n], Pa.palette(n)
        b = "bar" if p["bar"] is not None else "jade"
        d = {"id": "Wingbeat_" + n, "base": "Wingbeat", "nom": e["nom"], "court": e["court"], "idee": FICHES[n][0], "matiere": FICHES[n][1], "lueur": FICHES[n][2]}
        for k in ("pastille", "corps", "crosse", "detail", "accent", "effets"):
            d[k] = e[k]
        d["detail"] = i8(p["or"])
        f = "blender/bundles/wingbeat/couleurs/Wingbeat_%s_" % n
        d["textures"] = dict(couleur=f + "Couleur.png", **(dict(metal=f + "Metal.png") if n in METAL else {}))
        d["unis"] = {"Barillet_Point_": {"couleur": i8(p["or_j"])}}
        t = lambda k: {"teinte": list(LUEURS[n][k][0]), "force": LUEURS[n][k][1]}
        d["emissif"] = {"defaut": t("defaut"), "pieces": {"Barillet": t("barillet")}}
        d["lumieres"] = {"jade": i8(p[b]), "jade_f": i8(p[b + "_f"]), "dore": i8(p["or"])}
        r, v, bl = d["effets"]["clair"]
        assert not (r > 1.6 * v and r > 1.6 * bl), "le voile serait rouge : " + n
        out.append(d)
    json.dump(out, open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("palettes.json : %d couleurs" % len(out))


def main():
    import peindre_wingbeat as Pe
    a = sys.argv[1:]
    if a == ["json"]:
        return ecrire_json()
    dossier = next((x for x in a if "/" in x or "\\" in x), ICI)
    for n in [x for x in a if x in COULEURS] or NOMS:
        Pe.peindre(Pa.palette(n), dossier, "Wingbeat_" + n, ("Couleur", "Metal") if n in METAL else ("Couleur",))
    if dossier == ICI:
        ecrire_json()


if __name__ == "__main__":
    main()
