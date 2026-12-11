# Vignette 4 (1920 x 1080) : NOËL — le pack HOLLYQUILL offert, sur la vraie map SNOWGLOBE (sapin géant derrière).
import bpy, math, random
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_V4_Noel", (1920, 1080), echantillons=96)
sc.collection.children.link(bpy.data.collections["Snowglobe"])   # la vraie map, juste liée (pas copiée)
ciel(sc, haut="#4fa8ff", bas="#d6efff", force=1.0)
lumiere(col, "V4Soleil", (-30, -60, 50), (0, 0, 0), 3.2, 0, (1.0, 0.96, 0.9), type_="SUN")

_, h = construire_avatar("V4Heros", col, peau="#f5cd30", haut="#1fa35a", bas="#b3122a", chaussures="#ffffff",
                         cheveux="#1d1a1a", coiffure="bonnet_noel", expression="sourire", etoile_sherif=True,
                         capuche=True, accent="#ffffff")
h["racine"].location = (-1.5, -27.2, 0)
h["racine"].rotation_euler = (0, 0, math.radians(-4))
poser(h, epauleD=(-10, 150, 0), epauleG=(-10, -148, 0), cou=(0, 0, 8), torse=(-3, 0, -4),
      hancheD=(8, 0, 0), hancheG=(-8, 0, 0))
g = copier_arme("Hollyquill", h["racine"].users_collection[0])
tenir_arme(g, h["poingD"], crosse=(1, 0, 0), echelle=12.0)
k = copier_arme("HollyquillCouteau", h["racine"].users_collection[0])
tenir_arme(k, h["poingG"], crosse=(-1, 0, 0), echelle=0.85, couteau=True)

cam = camera(sc, col, (1.6, -35.6, 4.8), (0.2, -24.0, 5.6), focale=24, mise_au_point=8.3, ouverture=2.0)

# neige qui tombe devant la caméra (flou = jolis flocons)
random.seed(7)
blanc = mat_lueur("V4Flocon_Mat", "#ffffff", 1.4)
for i in range(110):
    p = cam.matrix_world @ ecran(cam, random.uniform(-1.05, 1.05), random.uniform(-1.05, 1.05), random.uniform(3.5, 14))
    f = sphere("V4Flocon" + str(i), random.uniform(0.06, 0.13), col, blanc)
    f.location = p

texte(col, "V4Titre", "FREE", 1.6, parent=cam, loc=ecran(cam, 0.6, 0.5, 9.0), haut="#ffffff", bas="#ffe0e0",
      contour="#b5001f", cote="#5c0010", epaisseur=0.085, emission=0.9, penche=0.1)
texte(col, "V4Sous", "CHRISTMAS\nSKIN!", 0.95, parent=cam, loc=ecran(cam, 0.6, 0.0, 9.0), haut="#fff200",
      bas="#ff9d00", contour="#0c4a1f", cote="#06301a", epaisseur=0.09, emission=0.85, interligne=0.8)

lumiere(col, "V4Cle", (-6, -36, 10), (0, -27, 3), 2600, 8, (1.0, 0.95, 0.88))
lumiere(col, "V4Contre", (6, -20, 8), (0, -27, 3), 3000, 4, (1.0, 0.6, 0.3))
print("vignette 4 prête")
