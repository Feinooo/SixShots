# Icône du jeu (512 x 512) : le héros sourire en coin, revolver tendu, barillet doré géant derrière.
import bpy, math
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_Icone", (1024, 1024), echantillons=128)

col_h, j = construire_avatar("IcoHeros", col, peau="#f5cd30", haut="#2b7bff", bas="#1d2a5c", chaussures="#ffffff",
                             cheveux="#2a1b12", coiffure="pointes", expression="malin", etoile_sherif=True,
                             capuche=True, accent="#ffd23f")
j["racine"].rotation_euler = (0, 0, math.radians(22))
# bras gauche (côté droit de l'image) tendu vers l'avant-droite, l'autre bras décontracté
poser(j, epauleG=(-78, -38, 0), epauleD=(18, 0, -8), cou=(4, -8, 16), torse=(-4, 0, 6))
arme = copier_arme("Hollyquill", col_h)
tenir_arme_dir(arme, j["poingG"], crosse=(-0.6, 0.8, 0), echelle=13.0, recul=-0.1)

bar = barillet_geant(col, "IcoBarillet", rayon=2.5, epaisseur=0.8)
bar.location = (-1.6, 3.0, 5.0)
bar.rotation_euler = (math.radians(4), math.radians(-48), math.radians(-14))

cam = camera(sc, col, (1.6, -9.0, 4.6), (0.9, 0, 4.1), focale=45, mise_au_point=9.3, ouverture=9)
fond_rayons(col, "IcoFond", cam, 40, 60, c1="#ff8a00", c2="#ffb627", centre="#fff1a8", bord="#e0400a",
            rayons=16, u=-0.2, v=0.3, cam=cam)
texte(col, "IcoTitre", "SIX\nSHOTS", 1.22, parent=cam, loc=ecran(cam, -0.03, -0.58, 8.2), haut="#fff200",
      bas="#ff6a00", contour="#1a1240", cote="#4a1f9a", epaisseur=0.08, interligne=0.78, emission=0.85)

lumiere(col, "IcoCle", (-6, -8, 9), (0, 0, 3.5), 1800, 6, (1.0, 0.95, 0.88))
lumiere(col, "IcoContreG", (-6, 4, 6), (0, 0, 4), 2200, 3, (1.0, 0.55, 0.2))
lumiere(col, "IcoContreD", (7, 3, 5), (0, 0, 4), 2600, 3, (0.35, 0.75, 1.0))
lumiere(col, "IcoFace", (2, -9, 3), (0, 0, 4), 600, 5, (1, 1, 1))
print("icône prête")
