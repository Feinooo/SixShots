# JOURNAL — FOLDED (couteau) et FANNED OUT (Sheriff), finishers du SWITCHBACK

Reprendre ici. Outils communs aux deux finishers : `folded/` (forme.py, mailles.py, objets.py, textures.py, etude/). Dossier de travail : n'importe lequel (ici `<tmp>`).

## Pour tout refaire
    PY = "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B
    PY folded/mailles.py <tmp>                     fiches (boîtes, triangles) et maillages de l'aperçu
    PY folded/textures.py                          SB_Eclat.png
    lancer_blender.sh folded/objets.py             les deux FBX
    PY folded/etude/banc.py folded|fanned_out <tmp> [court]      le vrai module, toutes les situations (HASARD=120 : moins de tirages)
    PY folded/etude/planches.py <tmp> <image.jpg> <colonnes> <largeur> folded_plein_air:zoom:0.1,0.3      aperçu rapide (20 s)
    bash folded/etude/tout.sh folded|fanned_out <tmp> [images|films|blender]      planches et film
    lancer_blender.sh folded/etude/etude.py -- <tmp> 960 <tmp>/folded_plein_air.json:tueur:0.1,0.3        image Blender

## Choix
- Contours relevés au pixel sur la photo redressée (dossier privé) : mêmes manches, même lame que le couteau du joueur, en géant.
- Pas de carte d'image sur les pièces : couleurs dans les sommets + matière Metal de Roblox (rien à télécharger, donc pas de fond gris au 1er kill).
- Arcs d'argent = Beam calculés sur le trajet exact, sans image. Pas de Trail.
- FOLDED : deux tours au lieu d'un et demi : il finit comme il a commencé, et l'image « ouvert, vide » répond à l'image « ouvert, elle est la lame ».
- FANNED OUT : la dernière lame passe DEVANT elle juste avant la fermeture : elle est pliée entre les lames. La pièce tourne sur un axe penché ET fait la roue.

## Tours d'autocritique
FOLDED 1 : manches trop sombres, V trop plat, réouverture à l'horizontale, sortie confuse -> titane plus clair, V à 58 degrés, réouverture sur la même image, sortie = il se referme et s'en va en tournant.
FOLDED 2 : arcs invisibles sur sol blanc -> un fil vif au bord + un voile d'acier plus sombre. Elle : cambrée comme une lame, resserrée en pointe.
FOLDED 3 : à 2 studs il remplissait l'écran en transparent -> il recule d'un pas (ELOIGNE). Étincelles encore là à la fin -> avancées.
FANNED OUT 1 : la pièce tournait sur un axe vertical : presque rien à voir, anneaux minuscules -> axe penché.
FANNED OUT 2 : elle se balançait d'un côté -> la roue en plus : grandes boucles d'argent, les neuf tranches visibles.
FANNED OUT 3 : pivot enfoncé dans le sol, deux disques sans rien entre eux -> vis à 0,80, un axe. Bras dans le mur -> ouverture selon la place.
FANNED OUT 4 et FOLDED 4 (rendus Blender des vrais FBX, puis de nuit) : voile des arcs trop plein, comme un cerceau d'acier ; échardes aux bouts des manches à l'arrêt ; titane encore sombre
  -> voile à 36 % et sensible à la lumière, titane 160, 176, 180.
FOLDED 5 et FANNED OUT 5 (planche 1 de nuit) : il restait des échardes aux bouts des manches (0,20 / 0,35 / 1,05) et l'arc se pliait en deux quand les manches rebondissent à la réouverture
  -> largeur d'un arc selon sa longueur, l'arc suit le rebond (`tempsArc`). L'aperçu ignorait LightInfluence (voile trop clair la nuit) : ajouté, avec une lumière de nuit ESTIMÉE à 30 %.

## Où j'en suis
- [x] géométrie, FBX, image, modules
- [x] banc long sur la version finale des deux modules : 222 situations chacun, TOUT EST BON ; adversaire caché à plus de la moitié 0,044 s au pire (2027-01-02, 03:41)
- [x] planches 1 à 4 et films refaits sur cette version ; planche 5 (Blender) plus ancienne, voir NOTES.md
- [ ] rien n'a été vu dans Roblox ; sons à 0 ; id de SB_Eclat.png à mettre dans les deux modules
Le PC était très chargé : un Blender en priorité basse y mettait une à deux minutes par image, d'où les planches en aperçu.
Le modèle du couteau (blender/skins_v2/switchback/couteau/) n'avait pas encore écrit « VOLUMES PRÊTS » : les contours d'ici viennent de la même photo redressée, pas de son fichier.
