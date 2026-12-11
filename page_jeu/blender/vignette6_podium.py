# Vignette 6 (1920 x 1080) : BECOME #1 — podium du classement, le héros couronné, confettis.
import bpy, math, random
from mathutils import Vector
DOSSIER = r"C:\Users\User\Documents\SixShots\page_jeu\blender"
exec(open(DOSSIER + r"\avatar.py", encoding="utf-8").read())
exec(open(DOSSIER + r"\compo.py", encoding="utf-8").read())

sc, col = nouvelle_scene("PJ_V6_Podium", (1920, 1080), echantillons=96)
cam = camera(sc, col, (0, -24, 5.0), (0, 0, 4.2), focale=40)
fond_rayons(col, "V6Fond", cam, 55, 90, c1="#1d3df0", c2="#2f5cff", centre="#fff4c2", bord="#0a1466",
            rayons=22, u=0.0, v=0.35, cam=cam)

# podium
marches = [("1", 0.0, 1.8, "#ffc21a", "#b37a00"), ("2", -5.8, 1.15, "#d9e2ee", "#8a97a8"),
           ("3", 5.8, 0.7, "#ff9a4d", "#a8551a")]
for num, x, ht, c, c2 in marches:
    m = materiau("V6Marche" + num, c, 0.3, metal=0.4)
    b = boite("V6Marche" + num, (5.0, 4.0, ht), col, m, biseau=0.25)
    b.location = (x, 0, ht / 2)
    texte(col, "V6Num" + num, num, 1.1 if num == "1" else 0.85, loc=(x, -2.25, ht * 0.5),
          rot=(math.radians(90), 0, 0), haut="#ffffff", bas="#fff6d6", contour=c2, cote=c2,
          epaisseur=0.06, profondeur=0.05, emission=0.9)

# n°1 : le héros couronné, bras en l'air
_, h = construire_avatar("V6Heros", col, peau="#f5cd30", haut="#2b7bff", bas="#1d2a5c", chaussures="#ffffff",
                         cheveux="#1d1a1a", coiffure="pointes", expression="sourire", etoile_sherif=True,
                         capuche=True, accent="#ffd23f")
h["racine"].location = (0, 0.2, 1.8)
poser(h, epauleD=(0, 150, 0), epauleG=(0, -150, 0), cou=(-6, 0, 0))
couronne(col, "V6Couronne", bpy.data.objects["V6Heros_TeteRepere"], loc=(0, 0.05, 1.05), echelle=1.0)
a = copier_arme("Gaia", h["racine"].users_collection[0])
tenir_arme(a, h["poingD"], crosse=(1, 0, 0), echelle=9.0)

# n°2 et n°3
_, r = construire_avatar("V6Second", col, peau="#b9773f", haut="#ff3d6e", bas="#2b2b33", chaussures="#ffd23f",
                         cheveux="#111111", coiffure="casquette", expression="lunettes", accent="#7a3cff")
r["racine"].location = (-5.8, 0.2, 1.15)
r["racine"].rotation_euler = (0, 0, math.radians(18))
poser(r, epauleG=(-20, -60, 0), epauleD=(10, 0, -6), cou=(0, 0, -8))
b = copier_arme("WaterGun", r["racine"].users_collection[0])
tenir_arme(b, r["poingG"], crosse=(-1, 0, 0), echelle=1.0)
_, t = construire_avatar("V6Troisieme", col, peau="#e8b98f", haut="#2fd36b", bas="#1d2a5c", chaussures="#ffffff",
                         cheveux="#6b3b1f", coiffure="pointes", expression="sourire", accent="#ffd23f")
t["racine"].location = (5.8, 0.2, 0.7)
t["racine"].rotation_euler = (0, 0, math.radians(-18))
poser(t, epauleD=(-20, 60, 0), epauleG=(10, 0, 6), cou=(0, 0, 8))
c3 = copier_arme("Frontier", t["racine"].users_collection[0])
tenir_arme(c3, t["poingD"], crosse=(1, 0, 0), echelle=8.0)

# confettis
random.seed(3)
couleurs = ["#ff3d6e", "#ffd23f", "#2fd36b", "#2f7bff", "#ff8a1f", "#b56bff", "#ffffff"]
for i in range(55):
    m = materiau("V6Confetti" + str(i % 7), couleurs[i % 7], 0.4, emission=0.4)
    u, vv = random.uniform(-1.05, 1.05), random.uniform(0.1, 1.05)
    if vv < 0.5 and abs(u) < 0.8:
        continue  # pas de confettis sur les visages
    p = cam.matrix_world @ ecran(cam, u, vv, random.uniform(14, 30))
    c = boite("V6Confetti" + str(i), (0.32, 0.04, 0.18), col, m, biseau=0.0)
    c.location = p
    c.rotation_euler = (random.uniform(0, 6.3), random.uniform(0, 6.3), random.uniform(0, 6.3))

texte(col, "V6Titre", "BECOME #1!", 1.25, parent=cam, loc=ecran(cam, 0, 0.78, 10.0), haut="#fff200",
      bas="#ff6a00", contour="#1a1240", cote="#4a1f9a", epaisseur=0.08, emission=0.85)
texte(col, "V6Sous", "TOP 100 LEADERBOARD", 0.42, parent=cam, loc=ecran(cam, 0, -0.86, 9.0), haut="#ffffff",
      bas="#d6e6ff", contour="#0a1466", cote="#0a1466", epaisseur=0.1, profondeur=0.1, emission=0.9)

lumiere(col, "V6Cle", (-6, -16, 14), (0, 0, 5), 4200, 10, (1.0, 0.96, 0.9))
lumiere(col, "V6Contre", (8, 8, 12), (0, 0, 6), 4000, 5, (1.0, 0.75, 0.3))
lumiere(col, "V6Bleu", (-9, 6, 9), (0, 0, 5), 3000, 5, (0.4, 0.7, 1.0))
print("vignette 6 prête")
