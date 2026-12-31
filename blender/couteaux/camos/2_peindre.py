# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : PEINDRE ET RENDRE.
  python -I 2_peindre.py idees          les 8 idées (1024, dans _cache/idees) et leurs rendus -> planche_8.png
  python -I 2_peindre.py finals [Nom..]  les 4 camouflages gardés -> K_<Nom>/K_<Nom>_Couleur|Metal|Rugosite|Normale.png
  VUES="hero icone" python -I 2_peindre.py vues    seulement des rendus des 4 finis
  python -I 2_peindre.py comparer        rendus du Classic, du RGX, du Mosquito et du Kraken Pearl -> comparaison.png
  python -I 2_peindre.py jeu             l'épreuve du plein soleil, sans et avec le voile Eclat_Lame -> plein_soleil.png
(python = celui de Blender 5.3)
"""
import os, sys, json, subprocess, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idees
from outils_camos import Peinture, CACHE, ICI
BLENDER = "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
C4 = ("Couleur", "Metal", "Rugosite", "Normale")


def rendre(travaux):
    f = os.path.join(CACHE, "travaux.json"); json.dump(travaux, open(f, "w")); r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(ICI, "3_rendre.py"), "--", f], capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
    n = r.stdout.count("RENDU "); print("rendus :", n, flush=True)
    if n < sum(len(t["vues"]) for t in travaux):
        print(r.stdout[-1500:], r.stderr[-1500:])


def cartes(dossier, nom):
    return {k: os.path.join(dossier, "%s_%s.png" % (nom, k)) for k in C4}


if __name__ == "__main__":
    if sys.argv[1] == "idees":
        d = os.path.join(CACHE, "idees"); N = sys.argv[2:] or ["OilSlick", "Dazzle", "Doodle", "Wildflower", "Stickers", "Denim", "Sunburst", "Bandana"]
        for n in N:
            t0 = time.time(); s = Peinture(2); getattr(idees, n)(s); s.ecrire(d, n); print("%s %.0f s" % (n, time.time() - t0), flush=True)
        rendre([dict(arme="camo", cartes=cartes(d, n), vues=["jeu_soleil", "jeu_ombre", "gros_soleil"], sortie=os.path.join(CACHE, "rendus", "idee_" + n)) for n in N])
    elif sys.argv[1] in ("finals", "essai"):
        import camos
        N = sys.argv[2:] or ["OilSlick", "Dazzle", "Doodle", "Wildflower"]; essai = sys.argv[1] == "essai"; fiche = {}
        for n in N:                          # 2048 ; pour livrer en 1024 : s.ecrire(d, "K_" + n, 1024)
            t0 = time.time(); s = Peinture(2 if essai else 1); getattr(camos, n)(s); d = os.path.join(CACHE, "essai") if essai else os.path.join(ICI, "K_" + n); s.ecrire(d, "K_" + n); fiche[n] = s.moyennes(); print("%s %.0f s" % (n, time.time() - t0), flush=True)
            json.dump(fiche[n], open(os.path.join(CACHE, "moyennes_K_%s.json" % n), "w"), indent=1)
        V = os.environ.get("VUES", "jeu_soleil jeu_ombre gros_soleil gros_ombre profil_d profil_g hero icone").split()
        rendre([dict(arme="camo", cartes=cartes(os.path.join(CACHE, "essai") if essai else os.path.join(ICI, "K_" + n), "K_" + n), vues=V, sortie=os.path.join(CACHE, "rendus", ("essai_" if essai else "K_") + n)) for n in N])
    elif sys.argv[1] == "vues":              # seulement des rendus des 4 finis, sans repeindre :  VUES="hero icone" python -I 2_peindre.py vues
        V = os.environ["VUES"].split(); rendre([dict(arme="camo", cartes=cartes(os.path.join(ICI, "K_" + n), "K_" + n), vues=V, sortie=os.path.join(CACHE, "rendus", "K_" + n)) for n in (sys.argv[2:] or ["OilSlick", "Dazzle", "Doodle", "Wildflower"])])
    elif sys.argv[1] == "comparer":          # le Classic gratuit, puis trois revolvers haut de gamme et l'OIL SLICK dans le même cadre d'écran
        G = [700, 300, 1800, 1080]; r = lambda n: os.path.join(CACHE, "rendus", n)
        rendre([dict(arme="classic", vues=["jeu_soleil", "jeu_ombre", "gros_soleil", "hero"], sortie=r("classic"))] + [dict(arme=a, vues=["arme_soleil", "arme_ombre"], cadre=G, sortie=r(a)) for a in ("RGX", "Mosquito", "KrakenPearl")]
               + [dict(arme="camo", cartes=cartes(os.path.join(ICI, "K_OilSlick"), "K_OilSlick"), vues=["jeu_soleil", "jeu_ombre"], cadre=G, sortie=r("large_OilSlick"))])
    elif sys.argv[1] == "jeu":               # l'épreuve du plein soleil de GRIDLOCK : sans puis avec le voile blanc du jeu (Eclat_Lame)
        rendre([dict(arme="camo", cartes=cartes(os.path.join(CACHE, "essai") if "essai" in sys.argv else os.path.join(ICI, "K_" + n), "K_" + n), vues=["jeu_grid"], voile=v, sortie=os.path.join(CACHE, "rendus", p + n))
                for n, o in (("OilSlick", 0.6), ("Dazzle", 0.09), ("Doodle", 0.37), ("Wildflower", 0.23)) for p, v in (("nu_", 0.0), ("voile_", o))])
