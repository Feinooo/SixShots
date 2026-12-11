# Vignette 1 (1920 x 1080) : DUEL — deux persos se braquent dans une arène façon TOYBOX, titre SIX SHOTS.
import bpy, math
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_V1_Duel", (1920, 1080), echantillons=96)

# héros à gauche (RGX néon), arme dans la main du fond pour ne pas cacher le visage
_, h = construire_avatar("V1Heros", col, peau="#f5cd30", haut="#2b7bff", bas="#1d2a5c", chaussures="#ffffff",
                         cheveux="#1d1a1a", coiffure="pointes", expression="malin", etoile_sherif=True,
                         capuche=True, accent="#ffd23f")
h["racine"].location = (-3.9, 0, 0)
h["racine"].rotation_euler = (0, 0, math.radians(38))
poser(h, epauleD=(-70, 0, 48), epauleG=(10, 0, 8), cou=(0, 0, -30), torse=(-4, 0, 6),
      hancheD=(12, 0, 0), hancheG=(-14, 0, 0))
a = copier_arme("RGX", h["racine"].users_collection[0])
tenir_arme(a, h["poingD"], echelle=10.0)

# rival à droite (Water Gun), casquette + lunettes
_, r = construire_avatar("V1Rival", col, peau="#b9773f", haut="#ff3d6e", bas="#2b2b33", chaussures="#ffd23f",
                         cheveux="#111111", coiffure="casquette", expression="lunettes", accent="#7a3cff")
r["racine"].location = (3.9, 0.3, 0)
r["racine"].rotation_euler = (0, 0, math.radians(-38))
poser(r, epauleG=(-70, 0, -48), epauleD=(10, 0, -8), cou=(0, 0, 30), torse=(-4, 0, -6),
      hancheD=(-14, 0, 0), hancheG=(12, 0, 0))
b = copier_arme("WaterGun", r["racine"].users_collection[0])
tenir_arme(b, r["poingG"], echelle=1.15)

ciel(sc)
decor_arene(col)
lumiere(col, "V1Soleil", (-20, -30, 40), (0, 0, 0), 2.2, 0, (1.0, 0.97, 0.9), type_="SUN")
cam = camera(sc, col, (0, -14.5, 5.6), (0, 0, 3.5), focale=40, mise_au_point=14.8, ouverture=1.4)
texte(col, "V1Titre", "SIX SHOTS", 1.45, parent=cam, loc=ecran(cam, 0, 0.72, 9.0), haut="#fff200", bas="#ff6a00",
      contour="#1a1240", cote="#4a1f9a", epaisseur=0.08, emission=0.85)
texte(col, "V1Sous", "REVOLVER DUELS!", 0.55, parent=cam, loc=ecran(cam, 0, -0.8, 9.0), haut="#ffffff",
      bas="#bfe9ff", contour="#1a1240", cote="#1a1240", epaisseur=0.12, profondeur=0.15, emission=0.85)

# action : éclair au canon, balle traçante, jet d'eau, impact au milieu
bpy.context.view_layer.update()
pa, da = bout_canon(a)
pb, db = bout_canon(b)
milieu = (pa + pb) / 2
eclair(col, "V1Flash", pa + da * 0.3, 0.6, "#ff9d00", cam, force=2.2)
eclair(col, "V1FlashCoeur", pa + da * 0.3 + Vector((0, -0.05, 0)), 0.3, "#fff3b0", cam, force=2.5, branches=6)
trait(col, "V1Balle", pa + da * 0.8, milieu + Vector((-0.3, 0, 0)), 0.03, "#ffe27a", force=3, rayon_fin=0.1)
trait(col, "V1Jet", pb + db * 0.3, milieu + Vector((0.25, 0, 0)), 0.16, "#5fd4ff", force=3, alpha=0.85, rayon_fin=0.26)
for i, (dx, dz, rr) in enumerate([(0.6, 0.35, 0.12), (0.9, -0.3, 0.09), (0.3, -0.45, 0.07), (1.2, 0.25, 0.06)]):
    g = sphere("V1Goutte" + str(i), rr, col, mat_lueur("V1Goutte_Mat", "#7fe0ff", 3, 0.85))
    g.location = milieu + Vector((dx, -0.2, dz))
eclair(col, "V1Impact", milieu, 0.6, "#ffd23f", cam, branches=10, force=2.2, creux=0.4)
eclair(col, "V1ImpactCoeur", milieu + Vector((0, -0.05, 0)), 0.28, "#ffffff", cam, branches=8, force=2.5, creux=0.5)

lumiere(col, "V1Cle", (0, -9, 9), (0, 0, 3), 1300, 8, (1.0, 0.96, 0.9))
lumiere(col, "V1ContreG", (-8, 5, 6), (-3, 0, 3), 3000, 3, (1.0, 0.5, 0.15))
lumiere(col, "V1ContreD", (8, 5, 6), (3, 0, 3), 3000, 3, (0.3, 0.7, 1.0))
print("vignette 1 prête")
