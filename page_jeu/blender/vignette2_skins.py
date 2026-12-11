# Vignette 2 (1920 x 1080) : EPIC SKINS — tous les revolvers du jeu, le héros ébahi.
import bpy, math
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_V2_Skins", (1920, 1080), echantillons=96)
cam = camera(sc, col, (0.7, -40, -0.5), (0.7, 0, -0.5), focale=50)
fond_rayons(col, "V2Fond", cam, 60, 90, c1="#5b2bd6", c2="#7a46f0", centre="#d9c8ff", bord="#2a0f73",
            rayons=20, u=-0.25, v=-0.05, cam=cam)

# taille de base d'une arme = 0.32 ; WaterGun = 2.97 (il faut le réduire d'autant)
BASE = {"WaterGun": 2.97}
def arme(nom, pos, longueur, incl=0.0, lacet=-90.0):
    p = copier_arme(nom, col)
    e = longueur / BASE.get(nom, 0.32)
    return poser_arme(p, col, pos, e, inclinaison=incl, lacet=lacet)

# rangée du fond : les 5 skins de base
for i, nom in enumerate(["Service", "Frontier", "Marshal", "Ironclad", "Tactical"]):
    x = -12.0 + i * 4.6
    arme(nom, (x, 3, 1.2 + (0.35 if i % 2 else 0)), 3.6, incl=8 if i % 2 else -6)
# rangée de devant : les skins spéciaux, plus gros, avec halo de rareté
devant = [("Gaia", -10.0, "#ff5fa2", 6), ("RGX", -4.3, "#39ff88", -8), ("Hollyquill", 1.5, "#ffcc33", 6),
          ("WaterGun", 7.3, "#4fd2ff", -6)]
for nom, x, couleur, incl in devant:
    arme(nom, (x, -2, -3.2), 4.9, incl=incl)
    halo(col, "V2Halo" + nom, (x, 1.0, -3.2), 3.2, couleur, force=1.1)

# héros ébahi à droite
_, h = construire_avatar("V2Heros", col, peau="#f5cd30", haut="#2b7bff", bas="#1d2a5c", chaussures="#ffffff",
                         cheveux="#1d1a1a", coiffure="pointes", expression="surpris", etoile_sherif=True,
                         capuche=True, accent="#ffd23f")
h["racine"].location = (14.2, 2.0, -12.2)
h["racine"].rotation_euler = (0, 0, math.radians(-28))
h["racine"].scale = (2.1,) * 3
poser(h, epauleD=(-140, 0, -34), epauleG=(8, 0, 6), cou=(-6, 0, 16), torse=(-4, 0, 0))

texte(col, "V2Titre", "EPIC SKINS!", 1.35, parent=cam, loc=ecran(cam, -0.18, 0.72, 12.0), haut="#fff200",
      bas="#ff6a00", contour="#1a1240", cote="#d1206b", epaisseur=0.08, emission=0.85, penche=0.12)
texte(col, "V2Neuf", "NEW!", 0.42, parent=cam, rot=(0, 0, math.radians(-12)), loc=ecran(cam, 0.2, -0.06, 11.0), haut="#ffffff", bas="#ffe1e1",
      contour="#c4001a", cote="#7a0010", epaisseur=0.07, profondeur=0.1, emission=0.85)

lumiere(col, "V2Cle", (-10, -25, 18), (0, 0, 0), 9000, 14, (1.0, 0.97, 0.92))
lumiere(col, "V2Contre", (15, 10, 12), (0, 0, 0), 6000, 8, (0.6, 0.8, 1.0))
lumiere(col, "V2Bas", (0, -20, -14), (0, 0, -3), 3000, 14, (1.0, 0.8, 0.95))
print("vignette 2 prête")
