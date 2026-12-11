# Vignette 3 (1920 x 1080) : 6 MAPS — les vraies images du vote en cartes, avec leur nom.
import bpy, math
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

VOTE = r"C:\Users\User\Documents\RobloxImports\vote_maps" + "\\"
sc, col = nouvelle_scene("PJ_V3_Maps", (1920, 1080), echantillons=96)
cam = camera(sc, col, (0, -40, -0.8), (0, 0, -0.8), focale=50)
fond_rayons(col, "V3Fond", cam, 60, 90, c1="#0aa5d8", c2="#19c2ee", centre="#d8fbff", bord="#05497a",
            rayons=20, u=0.0, v=0.1, cam=cam)

cartes = [("TOYBOX", "vote_toybox.png", -9.0, 1.2, -4), ("CARGO", "vote_cargo.png", 0.0, 1.6, 3),
          ("GRIDLOCK", "vote_gridlock.png", 9.0, 1.2, -3), ("SANDBAR", "vote_sandbar.png", -9.0, -6.0, 3),
          ("VERTEX", "vote_vertex_v2.png", 0.0, -5.6, -3), ("SNOWGLOBE", "vote_snowglobe_v2.png", 9.0, -6.0, 4)]
for nom, fichier, x, z, incl in cartes:
    _, ht = carte_image(col, "V3Carte" + nom, VOTE + fichier, (x, 0, z), 7.6, inclinaison=incl)
    texte(col, "V3Nom" + nom, nom, 0.95, loc=(x, -0.6, z - ht / 2 - 0.15),
          rot=(math.radians(90), math.radians(incl), 0), haut="#ffffff", bas="#d6f4ff",
          contour="#0b1a3d", cote="#0b1a3d", epaisseur=0.1, profondeur=0.1, emission=0.9)

texte(col, "V3Titre", "6 MAPS!", 1.45, parent=cam, loc=ecran(cam, 0, 0.74, 12.0), haut="#fff200", bas="#ff6a00",
      contour="#1a1240", cote="#4a1f9a", epaisseur=0.08, emission=0.85)
lumiere(col, "V3Cle", (-10, -25, 18), (0, 0, 0), 6000, 14, (1.0, 0.97, 0.92))
print("vignette 3 prête")
