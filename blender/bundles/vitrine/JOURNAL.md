# Vitrine des bundles : journal

Quatre images 2560 x 1440 sans texte, dans `SixShots_fichiers_prives/captures_bundles/vitrine/` :
`bundle_wingbeat.png`, `bundle_bigcatch.png`, `bundle_lasttrain.png`, `les_3_bundles.png`.

## Relancer
Toujours par la file d'attente :
`bash blender/bundles/lancer_blender.sh C:/Users/User/Documents/SixShots/blender/bundles/vitrine/rendre_bundles.py -- ech=256`

- `wingbeat`, `bigcatch`, `lasttrain`, `affiche` : seulement ces images.
- `essai ech=40 large=960` : essai rapide, rangé dans `_cache/<nom>_essai.png`.
- `retouche` : relit les rendus bruts de `_cache` et refait seulement le fond et les couleurs ; `refaire=a,b` en rend quelques-uns à nouveau.
- `vap=`, `vapc=` : autre forme de vapeur (Sheriff, couteau).

## Fichiers
- `rendre_bundles.py` : les quatre images (poses, lumières, décors). `SIX` = la place de chaque arme sur l'affiche.
- `outils_bundles.py` : charge et articule les Sheriffs. Le reste vient de `blender/couteaux/vitrine`, importé sans y toucher.

## Choix
- Échelle vraie entre le Sheriff et son couteau dans les trois images de bundle (1 stud = 114,3 mm). Sur l'affiche, chaque arme a sa propre taille.
- WINGBEAT : clairière, le jour passe entre les deux armes. BIG CATCH : sous la surface. LAST TRAIN : nuit, le couteau roule sur sa voie.
- Affiche : un seul lieu, la gare au bord du lac, à l'orée du bois, au crépuscule. Le train est au centre et le plus grand.

## Pièges
- Une image toute noire = un NaN étalé par le flou (sinus à peine négatif puis puissance 0,9, dans `banc`).
- Les cartes de lumière et le halo remplissent les canons, qui ont l'air bouchés : `_ame` pose un disque noir 2,5 mm derrière la bouche (dans la scène seulement, les modèles livrés ne changent pas) et `halo` épargne ce disque.
- Une vapeur orange et opaque ressemble à de la peinture : elle est chaude près de la cheminée, froide ensuite, et laisse voir le fond.
