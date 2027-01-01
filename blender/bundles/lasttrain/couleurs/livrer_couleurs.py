# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN, les 4 couleurs : palettes.json (format de docs/couteaux/couleurs/palettes_couteaux.json), l'autocollant 512 de chaque produit,
et la planche des cinq. Sans Blender : python -B livrer_couleurs.py   (après palettes_sheriff.py et les rendus de rendus/<Couleur>/)."""
import json, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
RACINE = os.path.dirname(BL)
sys.path[:0] = [ICI, os.path.join(BL, "couteaux", "couleurs"), os.path.join(BL, "couleurs")]
import numpy as np
import lueurs as Lu
from outils_couleurs import texte, rect, ecrire, lire, oiio           # lecture seule
import palettes_sheriff as Pa
NOMS = ["GoldenSpike", "Snowplow", "Turquoise", "NightOwl"]
MATIERE = {
    "GoldenSpike": "Tôle d'or gravée en losanges, cheminée, cornières et boulons d'acier bruni, roues, barillet et lettres ivoire, rail doré",
    "Snowplow": "Émail blanc givré, ferrures orange de sécurité (peinture), roues et barillet bleus, bandes orange et bleu nuit au châssis, neige sur la cheminée et le dôme",
    "Turquoise": "Pierre turquoise à veines brunes sertie d'argent, roues et barillet corail, lettres et barreaux d'argent",
    "NightOwl": "Émail violet à plumes, ferrures d'argent, roues jaunes à pupille noire comme des yeux de hibou, barillet et lettres jaunes",
}


def palettes():
    K = {p["id"]: p for p in json.load(open(os.path.join(RACINE, "docs", "couteaux", "couleurs", "palettes_couteaux.json"), encoding="utf-8"))}
    v = lambda c: [int(round(float(x) * 255)) for x in c]
    L = []
    for n in NOMS:
        k, p = K["LastTrain_" + n], Pa.COULEURS[n]
        t = {c: "blender/bundles/lasttrain/couleurs/LastTrain_%s_%s.png" % (n, s) for c, s in (("couleur", "Couleur"), ("metal", "Metal"))
             if os.path.exists(os.path.join(ICI, "LastTrain_%s_%s.png" % (n, s)))}
        L.append(dict({a: k[a] for a in ("id", "base", "nom", "court", "idee")}, matiere=MATIERE[n], lueur=k["lueur"], pastille=k["pastille"],
                      corps=v(p["fonte"]), crosse=v(p["bois"]), detail=v(p["laiton"]), accent=k["accent"], effets=k["effets"], textures=t, unis={},
                      emissif=dict(pieces={"Corps_Carcasse": dict(teinte=list(Lu.TEINTES[n]))}), lumieres=k["lumieres"],
                      foyer=dict(pieces=["Lueur_Foyer_G", "Lueur_Foyer_D", "Lueur_Foyer_Dos"], serie=[list(c) for c in Lu.FEU[n]], reflet=list(Lu.REFLET)),
                      icone="blender/bundles/lasttrain/couleurs/LastTrain_%s_Icone.png" % n))
    json.dump(L, open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return L


def autocollants(L):
    import icones as Ik                                            # le dessin des icônes de produit des couteaux
    os.makedirs(os.path.join(ICI, "produits"), exist_ok=True)
    for f in L:
        r = os.path.join(ICI, f["id"] + "_Icone.png")
        if not os.path.exists(r):
            continue
        b = oiio.ImageBuf(r)                                       # alpha droit -> prémultiplié
        p = b.get_pixels(oiio.FLOAT).copy()
        p[..., :3] *= p[..., 3:]
        q = oiio.ImageBuf(oiio.ImageSpec(p.shape[1], p.shape[0], 4, oiio.FLOAT))
        q.set_pixels(oiio.ROI(), np.ascontiguousarray(p))
        t = os.path.join(ICI, "_icone.tif")
        q.write(t)
        g = dict(f, effets=dict(f["effets"]))
        Ik.RAYON, Ik.MONTE = 216, 20
        Ik.Ic.icone(g, t, os.path.join(ICI, "produits", f["id"] + ".png"))
        os.remove(t)


def reduit(f, w, cadre=None):
    b = oiio.ImageBuf(f)
    a = b.get_pixels(oiio.FLOAT)
    if cadre:
        x0, y0, x1, y1 = [int(round(c * d)) for c, d in zip(cadre, (a.shape[1], a.shape[0]) * 2)]
        a = a[y0:y1, x0:x1]
    if a.shape[2] == 4:
        al = a[..., 3:]
        a = a[..., :3] * al + 0.17 * (1 - al)
    a = np.ascontiguousarray(a[..., :3])
    q = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.FLOAT))
    q.set_pixels(oiio.ROI(), a)
    h = int(round(w * a.shape[0] / a.shape[1]))
    return oiio.ImageBufAlgo.resize(q, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 3), filtername="lanczos3" if a.shape[1] > w else "triangle").get_pixels(oiio.FLOAT)


# (fichier, légende, cadre en parts de l'image)
RANGS = [("vue_jeu", "taille du jeu, 0 kill", (0.47, 0.44, 0.72, 0.84)), ("vue_jeu_5kills", "taille du jeu, 5 kills", (0.47, 0.44, 0.72, 0.84)), ("vue_jeu_clair", "GRIDLOCK", (0.47, 0.44, 0.72, 0.84)),
         ("vue_ads_5kills", "en visée, 5 kills", (0.40, 0.42, 0.60, 0.74)), ("vitrine_hero", "entier", (0.12, 0.02, 0.84, 0.82)), ("paire", "la paire, même couleur", (0.0, 0.0, 0.5, 1.0)), ("icone", "icône", None)]


def planche(L):
    W, e = 460, 8
    noms = ["base"] + NOMS
    P = {f["id"]: f for f in L}
    d = lambda n: os.path.join(ICI, "..", "sheriff", "rendus") if n == "base" else os.path.join(ICI, "rendus", n)
    col = []
    for n in noms:
        R = []
        for v, _, c in RANGS:
            f = os.path.join(d(n), v + ".png")
            if v == "icone":
                f = os.path.join(ICI, "..", "sheriff", "LastTrain_Icone.png") if n == "base" else os.path.join(ICI, "LastTrain_%s_Icone.png" % n)
            R.append(reduit(f, W, c) if os.path.exists(f) else None)
        col.append(R)
    hauts = [max([c[i].shape[0] for c in col if c[i] is not None] or [0]) for i in range(len(RANGS))]
    a = np.zeros((60 + sum(h + 30 for h in hauts if h), 12 * 2 + len(noms) * (W + e), 3), np.float32) + 0.13
    for i, n in enumerate(noms):
        x = 12 + i * (W + e)
        p = P.get("LastTrain_" + n)
        rect(a, x, 18, 24, 24, p["pastille"] if p else (72, 82, 102))
        texte(a, p["nom"] if p else "LAST TRAIN (base)", x + 36, 14, 20)
        y = 56
        for j, (v, leg, _) in enumerate(RANGS):
            if not hauts[j]:
                continue
            texte(a, leg, x, y + 1, 14, (0.72, 0.74, 0.80))
            if col[i][j] is not None:
                q = np.clip(col[i][j], 0, 1)
                a[y + 22:y + 22 + q.shape[0], x:x + W] = q
            y += hauts[j] + 30
    ecrire(a, os.path.join(ICI, "planche_couleurs.png"))
    print("planche", a.shape)


if __name__ == "__main__":
    L = palettes()
    autocollants(L)
    planche(L)
