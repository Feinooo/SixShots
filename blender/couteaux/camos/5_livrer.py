# -*- coding: utf-8 -*-
"""SIX SHOTS, camouflages du Classic : icônes 512 (fond transparent), fiche.json et contrôle final des livrables.   python -I 5_livrer.py"""
import os, sys, json
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planches_outils import *
import OpenImageIO as oiio
FICHES = {
    "K_OilSlick": dict(nom="Oil Slick", idee="Acier noir poli couvert du film arc-en-ciel que fait l'essence sur l'eau ; manche en caoutchouc noir quadrillé.", couleur=(20, 220, 200)),
    "K_Dazzle": dict(nom="Dazzle", idee="Le camouflage géométrique des navires d'il y a cent ans, en violet, bleu canard et corail ; la peinture est usée jusqu'à l'acier sur les bords.", couleur=(255, 98, 78)),
    "K_Doodle": dict(nom="Doodle", idee="Une page de cahier couverte de petits dessins à l'encre ; le manche est un crayon jaune, sa bague de métal et sa gomme rose.", couleur=(255, 214, 40)),
    "K_Wildflower": dict(nom="Wildflower", idee="Fleurs des champs pressées sous un vernis bleu nuit pailleté d'or ; garde, anneau et pommeau en laiton.", couleur=(98, 140, 255))}
C4 = ("Couleur", "Metal", "Rugosite", "Normale")


def icone(k):
    c, a = rgba(os.path.join(CACHE, "rendus", k + "_icone.png")); y, x = np.nonzero(a > 0.02); w = max(np.ptp(x), np.ptp(y)) * 1.06; cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2; w = int(w)
    q = np.zeros((w, w, 4), np.float32); X0, Y0 = int(cx - w / 2), int(cy - w / 2); im = np.dstack([c * a[..., None], a]); sy = slice(max(Y0, 0), min(Y0 + w, im.shape[0])); sx = slice(max(X0, 0), min(X0 + w, im.shape[1]))
    q[sy.start - Y0:sy.stop - Y0, sx.start - X0:sx.stop - X0] = im[sy, sx]; q = reech(q, 512, 512); al = q[..., 3:4]; q[..., :3] = np.where(al > 1e-3, q[..., :3] / np.maximum(al, 1e-3), 0)
    o = oiio.ImageBuf(oiio.ImageSpec(512, 512, 4, oiio.UINT8)); o.set_pixels(oiio.ROI(), np.ascontiguousarray(np.clip(q, 0, 1))); f = os.path.join(ICI, k, k + "_Icone.png"); o.write(f); return f


R = {"modele": "Knife_Camo.fbx", "note": "Même forme et mêmes noms de pièces que Knife.fbx ; une seule SurfaceAppearance par camouflage, posée sur toutes les pièces visibles. teinte_attente = couleur moyenne de la texture sur la pièce.", "camouflages": []}
pb = []
for k, d in FICHES.items():
    f = icone(k); m = json.load(open(os.path.join(CACHE, "moyennes_%s.json" % k))); t = {}
    for c in C4:
        b = oiio.ImageBuf(os.path.join(ICI, k, "%s_%s.png" % (k, c))); s = b.spec(); t[c] = (s.width, s.height)
        v = b.get_pixels(oiio.FLOAT)
        if s.width != s.height or not np.isfinite(v).all():
            pb.append("%s %s : carte invalide" % (k, c))
        if c == "Rugosite" and v.min() < 0.295:
            pb.append("%s : rugosité %.2f trop basse" % (k, v.min()))
        if c == "Normale" and abs(np.linalg.norm(v[..., :3] * 2 - 1, axis=2).mean() - 1) > 0.02:
            pb.append("%s : normales non unitaires" % k)
    if len(set(t.values())) != 1:
        pb.append("%s : tailles différentes %s" % (k, t))
    R["camouflages"].append(dict(id=k, nom=d["nom"], idee=d["idee"], couleur_interface=list(d["couleur"]), taille=t["Couleur"][0], cartes={c: "%s/%s_%s.png" % (k, k, c) for c in C4}, icone="%s/%s_Icone.png" % (k, k), teinte_attente=m))
    print(k, t["Couleur"], len(m), "pièces")
json.dump(R, open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("PROBLEMES :", pb or "aucun")
