# JOURNAL : Sheriff ANDROMEDA (MYTHIC ; « Andromeda » / `SheriffMesh_Andromeda`)

Commande : `docs/skins_v2/DIRECTION_ARTISTIQUE.md` §0, §2, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`, `docs/bundles/CONTRAT_SHERIFFS.md`.

## OÙ J'EN SUIS

- [x] lectures, formes, maille, 16 802 triangles, 25 pièces
- [x] **VOLUMES PRÊTS** (2027-01-02, 2 h 38) : `fiche.json` donne les pivots DÉFINITIFS (je n'y toucherai plus). Maillages fermés, collisions et ligne de mire à 0 erreur, contrôlés par calcul
      hors de Blender. Confirmé ensuite dans Blender (FBX exporté et relu).
- [x] **CARTES PRÊTES** (2027-01-02, 03 h 41) : `Andromeda_Couleur / Metal / Rugosite / Normale / Emissif.png` en 2048 (`_Emissif.png` en couleurs sur fond noir : teinte blanche, force 1 ; `_Emissif_Gris.png` = le même en masque, de secours).
- [x] garde au bras (voir plus bas)
- [x] **FIGÉ à 4 h 47 par le pilote** : FBX de 4 h 33, cartes de base de 4 h 25, quatre couleurs (4 h 27 à 4 h 31), masques gris des couleurs (4 h 46), cinq icônes (4 h 45), paire, planches. Ne plus y toucher.
- **Le FBX de 4 h 33 et les cartes de 4 h 25 et après vont ENSEMBLE.** La retouche du croissant a fait re-ranger tout l'atlas : aucune pièce n'a gardé ses UV depuis le FBX de 4 h 10. Ancien FBX + nouvelles cartes = dessin en vrac.
  Pièces, noms, pivots et repères : inchangés. Forme : seul `Corps_Croissant` a bougé (2 mm au plus, à la pointe) ; `Corps_Carcasse` : normales du pontet seulement.
- Masques gris : ceux des 4 couleurs = maximum de R, V, B, un canal (demande du pilote). Celui de la base (`Andromeda_Emissif_Gris.png`) suit une AUTRE formule (lumière divisée par la couleur) et il est plus fort : 91 contre 59 en moyenne là où c'est allumé.
- `meca_*`, `vitrine_crosse`, `vitrine_culots`, `comparaison` (3 h 56) et `silhouettes` (3 h 12) sont calculées sans Blender. `vitrine_hero/profil/droite/dos/detail` et `vue_*` datent d'avant la dernière retouche (pointe, pontet, planète).
- `_cache/` : restent `geometrie.pkl` et `geo.npz` ; pour repeindre, relancer d'abord `sans_blender/cuire_np.py` (45 s).

## Pour l'agent des gestes (tout est dans fiche.json)

- Gyroscope : centre commun (0 ; -0,112 ; 0,0327) m, `Planete`, `Anneau_1`, `Anneau_2` : tours complets autour de n'importe quel axe passant par ce centre, dans n'importe quel ordre.
- `Galaxie_G`, `Galaxie_D` (pièces ajoutées) : deux disques sertis dans les hanches, derrière le barillet. C'est la surface la plus visible du joueur ; ils tournent sur eux-mêmes
  (« la galaxie tourne vraiment » à 5 kills). Le droit tourne de l'angle OPPOSÉ autour de son axe.
- `Barillet_Planete_i` est le culot de `Barillet_Cartouche_i` : elle tourne avec le barillet et part avec sa cartouche à la recharge.
- Chien 24°, détente 26°, barillet 60° par cran, grue 80°.

## Les fichiers

- `formes_andromeda.py` : toutes les cotes. `maille_andromeda.py` : outils de volume. `build_andromeda_sheriff.py` : le modèle (étapes `compte | modele | fiche | cuire | peindre | blend | direct`).
- `verifier_andromeda_sheriff.py` : contrôles -> `triangles.txt`, `fiche.json`. `cuire_*` -> `_cache/`. `ciel_andromeda.py` (la galaxie), `palettes.py` (lit le couteau), `peindre_*` -> cartes.
- `rendre_*`, `paire_*` : images. `tout_*` : plusieurs étapes dans un seul Blender. `apercu_ciel.py` : le ciel à plat, sans Blender.

- `sans_blender/` : la même chaîne avec numpy seul (faux modules `bpy`, `mathutils`), pour régler sans attendre la file. `essai.py atlas` (maillages), `chocs.py` (collisions, mire), `bras.py` (garde au bras), `cuire_np.py`
  (cuisson : C'EST ELLE qui a servi aux cartes livrées), `voir.py` (vues), `paires.py`, `icone_np.py`, `fbx.py` (lecteur de FBX), `tout.sh` (tout à la suite).
- `_cache/geometrie.pkl` : la géométrie et le rangement de l'atlas ; Blender le relit, le FBX a donc exactement les UV des cartes. Si on change une forme : `essai.py atlas`, `chocs.py`, `cuire_np.py`, `peindre`, puis `build:modele`.
- `tout_andromeda_sheriff.py` lit `_cache/ordres.txt` (une étape par ligne) s'il existe : on peut changer d'avis pendant qu'on attend son tour.

## Décisions

- Le croissant est fait de DEUX VRAIS ARCS DE CERCLE (creux et tranchant), comme une lune : à main levée il ressemblait à une nageoire. Pointe libre, sous le canon.
- Le gyroscope lévite dans le creux. La planète a TOUJOURS son anneau ; aucune étoile seule à côté du croissant.
- Carcasse étroite derrière le barillet : au repos le joueur voit les planètes des chambres 2 et 3, et chaque tir en fait passer une autre.
- L'acier reste clair et brossé, l'or limité aux filets et aux anneaux : Astral est marine et couvert d'or, le nôtre ne doit pas lui ressembler.
- Les teintes viennent du fichier du couteau (`../couteau/palettes_andromeda.py`), lu et non recopié.

## Pièges

- Un chanfrein plus grand que le rayon d'un coin arrondi fait croiser le contour.
- La bande du canon passait à travers le barillet (bas à Z 64) : au-dessus de la fenêtre elle s'arrête à Z 71,8.
- Là où la fenêtre du croissant se ferme, son fond doit rejoindre le filet, sinon deux parois se superposent.

- Blender fond les points confondus d'un contour et refuse de trianguler ; mon faux module le laissait passer (corrigé : il refuse aussi).
- Un chanfrein de largeur fixe sur une pièce qui s'amincit change d'angle en route : il passe le seuil de lissage et le reflet casse net. Il doit être proportionnel à l'épaisseur.
- Rendus numpy en `ss=3` : plus de 2 Go chacun, le PC a manqué de mémoire à 4 h. Rester en `ss=2`, un seul à la fois.

## Tours de critique

1. (volumes, profil et vue du jeu) Silhouette unique : croissant, planète à anneau, anneau de crosse. Hausse en bloc brut -> ailette couchée vers l'arrière. Chien en virgule molle -> griffe épaisse.
   Bande noire sous la fente du chien -> soie d'acier continue avec la crosse.
2. (première peinture) Constellation du dos en « bonhomme bâton » -> Grande Ourse ; étoiles étirées sur les flancs -> coordonnées dépliées ; brossage de la lame trop fort (on aurait dit du bois) -> réduit ; foyers roses
   en petits pois -> nuages déchirés ; coin carré sous la carcasse -> reculé.
3. (vue du joueur) Phases de la lune incrustées d'or dans la soie d'acier : elles se voient à la taille du jeu. Crosse trop bariolée -> laque sobre.
4. (à côté du couteau) Son manche est une laque bleu nuit gravée d'orbites : ma crosse reprend les mêmes orbites, centrées sur l'anneau d'or. La planète du gyroscope prend les teintes de celle du couteau. Chien lissé (14 côtés).
5. (paire, fond clair, fond sombre) Mon ciel était plus rose et plus violet que le sien -> bras et voie lactée bleu clair, grandes étoiles à quatre branches, foyers roses réduits ; biseau éclairci jusqu'au fil. Lisible sur
   fond presque blanc comme sur fond bleu sombre.
6. (gros plans) Acier taché de points -> propre ; planète à rayures blanches de « bonbon » -> nuages filés ; foyers roses en pointillé -> semés au hasard.
7. (visée, bras du jeu en place) Le guidon d'acier se perdait dans un ciel clair -> dos sombre et grain de feu au sommet, lisible sur fond presque blanc, bleu et sombre.
8. (rendus de Blender, FBX relu) Reflet cassé au dos du croissant et au pontet -> chanfrein proportionnel, pontet tout lissé ; pointe carrée -> fine ; les deux taches de la planète faisaient un visage -> aux antipodes.

## La paire : les trois questions du contrat (images calculées sans Blender, `Knife_Andromeda.fbx` de 2 h 19 et ses cartes)

- Mêmes teintes ? Oui : les deux palettes sont le même fichier. Reste un écart voulu : le couteau porte plus d'or (collier, gros anneau), le Sheriff plus d'acier.
- Même univers reconnu sans lire ? Oui, par trois choses : le croissant d'acier à galaxie cernée d'or, l'anneau d'or au bout de la poignée, la planète à anneau.
- Lequel a l'air moins cher, et pourquoi ? Le Sheriff, d'un rien, sur la galaxie : sa fenêtre est basse et longue, la spirale y est vue de biais. Les deux disques des hanches, vus de face, compensent.

## Garde au bras (calcul hors Blender, `Bras.fbx` posé comme dans `rendu_jeu`)

Détente 22,7 mm ; Galaxie_G 24,9 ; Galaxie_D 27,1 ; Chien 28,3 ; Barillet ouvert à 80° 33 ; tout le reste plus loin (il en faut 5). La crosse et le bas de la carcasse sont dans la main.
