# Vignette 5 (1920 x 1080) : EPIC FINISHERS — coup de couteau, l'adversaire part en ragdoll (étoiles autour de la tête).
import bpy, math
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_V5_Finisher", (1920, 1080), echantillons=96)
cam = camera(sc, col, (0.6, -16.0, 4.2), (0.6, 0, 3.5), focale=40)
fond_rayons(col, "V5Fond", cam, 50, 80, c1="#ff3d2e", c2="#ff7a1a", centre="#fff0b3", bord="#8a0f1e",
            rayons=34, u=0.12, v=0.05, cam=cam)

# héros : fente en avant, coup de couteau
_, h = construire_avatar("V5Heros", col, peau="#f5cd30", haut="#2b7bff", bas="#1d2a5c", chaussures="#ffffff",
                         cheveux="#1d1a1a", coiffure="pointes", expression="fache", etoile_sherif=True,
                         capuche=True, accent="#ffd23f")
h["racine"].location = (-3.0, -0.4, 0.3)
h["racine"].rotation_euler = (0, 0, math.radians(62))
poser(h, torse=(16, 0, 0), cou=(-10, 0, -34), epauleD=(-105, 0, 28), epauleG=(55, 0, -14),
      hancheD=(-38, 0, 0), hancheG=(34, 0, 0))
k = copier_arme("Couteau", h["racine"].users_collection[0])
tenir_arme(k, h["poingD"], crosse=(0, 1, 0), echelle=1.0, couteau=True)

# victime : projetée en arrière (ragdoll), bras en l'air, revolver qui s'envole
_, v = construire_avatar("V5Victime", col, peau="#e8b98f", haut="#ff3d6e", bas="#2b2b33", chaussures="#ffd23f",
                         cheveux="#6b3b1f", coiffure="pointes", expression="surpris", accent="#ffd23f")
v["racine"].rotation_mode = "ZYX"
v["racine"].location = (2.9, 1.0, 1.0)
v["racine"].rotation_euler = (0, math.radians(30), math.radians(-50))
poser(v, epauleD=(-20, 150, 0), epauleG=(-30, -135, 0), cou=(-25, 0, 10), hancheD=(-40, 0, 12),
      hancheG=(20, 0, -18), torse=(-12, 0, 0))
g = copier_arme("Service", col)
poser_arme(g, col, (6.3, -0.4, 3.0), 7.0, inclinaison=-150, lacet=-90)

bpy.context.view_layer.update()
tete = bpy.data.objects["V5Victime_TeteRepere"].matrix_world.translation
or_ = mat_lueur("V5Etoile_Mat", "#ffd23f", 1.6)
for i, (dx, dz) in enumerate([(-1.2, 1.1), (0.3, 1.6), (1.3, 0.8)]):
    e = etoile("V5Etoile" + str(i), 0.3, 0.14, 0.08, col, or_)
    e.location = tete + Vector((dx, -0.6, dz))
    e.rotation_euler = (0, math.radians(20 * i), 0)

# trace du coup de couteau
croissant(col, "V5Coup", (0.9, -0.9, 3.0), 2.3, 165, 5, 0.7, "#ffffff", cam, force=3.0)
croissant(col, "V5CoupBleu", (0.9, -0.8, 3.0), 2.45, 170, 0, 1.1, "#6fd8ff", cam, force=2.0)

texte(col, "V5Titre", "EPIC FINISHERS!", 1.25, parent=cam, loc=ecran(cam, 0, 0.74, 10.0), haut="#fff200",
      bas="#ff6a00", contour="#1a1240", cote="#4a1f9a", epaisseur=0.08, emission=0.85)

texte(col, "V5Pow", "POW!", 0.6, parent=cam, rot=(0, 0, math.radians(14)), loc=ecran(cam, 0.36, -0.52, 9.0),
      haut="#ffffff", bas="#fff3a0", contour="#c4001a", cote="#5c0010", epaisseur=0.08, profondeur=0.12, emission=0.9)

lumiere(col, "V5Cle", (-4, -12, 9), (0, 0, 3), 2600, 8, (1.0, 0.95, 0.9))
lumiere(col, "V5Contre", (6, 6, 8), (0, 0, 3), 3500, 4, (1.0, 0.55, 0.2))
lumiere(col, "V5Bleu", (-8, 4, 5), (-3, 0, 3), 2500, 4, (0.35, 0.7, 1.0))
print("vignette 5 prête")
