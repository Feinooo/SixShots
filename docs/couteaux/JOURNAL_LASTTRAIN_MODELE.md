# JOURNAL : modèle et textures du LAST TRAIN (identifiants internes « LastTrain »)

Dossier : `blender/couteaux/lasttrain/` (sauf `gestes/`, à l'agent des gestes). Contrat : `CONTRAT_COMMUN.md`, leçons : `LECONS_VAGUE_1.md`,
commande : `DIRECTION_ARTISTIQUE.md` §0 et §4. Mots du user : §B4 du prompt privé.

## OÙ J'EN SUIS

- [x] 04:35 lectures finies (contrat, leçons, DA, scripts du papillon et du BIG CATCH)
- [x] 04:47 `formes_lasttrain.py`, `build_lasttrain.py`, `verifier_lasttrain.py` : **FBX UTILISABLE**
- [x] 05:11 textures (`cuire_lasttrain.py` = ombres et arêtes cuites, `peindre_lasttrain.py` = la peinture)
- [x] 05:20 trois tours d'autocritique sur image (ci-dessous)
- [x] 05:26 build final (FBX de 05:16), 28 vues dans `rendus/`, icône, planche regardées : **LIVRÉ**

Relancer : `blender -b --factory-startup -P build_lasttrain.py` (modèle + textures ; `-- modele` ou `-- textures` pour une moitié), puis `-P rendre_lasttrain.py`
(tout, icône et planche ; `-- <vue> dossier=<sortie>` pour un essai). `_cache/` se refabrique tout seul.

## FBX UTILISABLE (04:47) : pour l'agent des gestes

- `blender/couteaux/lasttrain/Knife_LastTrain.fbx` et `fiche.json`. **Les pièces, leurs noms et les axes ne bougent plus.** Peuvent encore changer : de petits
  détails de forme (un chanfrein, un rivet) et les textures.
- Pièces fixes : `Teinte_Lame, Corps_Chassis, Corps_Foyer, Corps_Cheminee, Corps_Laiton, Corps_Manche, Corps_Pommeau`.
- Mobiles : `Corps_RoueA` (pivot, y -0,625 ; z 0,330), `Corps_RoueB` (pivot, y -1,000 ; z 0,330), `Corps_Bielle` (pivot, parent RoueA, sur son maneton :
  y -0,53855 ; z 0,36147). Direction `[-1,0,0]` = `Vector3.xAxis` dans l'outil. + = le train avance vers la pointe.
- **RoueB = RoueA, Bielle = -RoueA, toujours.** Contrôlé degré par degré sur un tour complet : 0 contact. Aucune butée.
- `Marqueur_Cheminee` = (0 ; -0,620 ; -0,500), centre de la bouche ; la vapeur part vers z- du modèle.
- `Corps_Foyer` = les braises (dalle derrière les barreaux) : Neon + couleur par le code, sans texture. Couleurs par série dans `fiche.json`.
- Pose dans un script : `matrices(R)` de `build_lasttrain.py`.

## Décisions

- **Pas de pièce `Poli_Rail`** (la DA la nommait) : le rail est soudé dans `Teinte_Lame`, avec le plat, le biseau et le contre-tranchant (leçon des points
  noirs). C'est un vrai profil de rail : champignon plus épais que la lame, âme creusée, patin. Vers la pointe, le champignon devient le contre-tranchant.
- Roues à disque plein derrière les rayons, et longeron descendu à z 0,405 entre les deux roues : ainsi aucun jour dans la silhouette, quel que soit
  l'angle de la bielle (le contour noir du jeu en ferait des taches).
- Ajouts : éclisse à quatre boulons sur l'âme du rail, collier-garde en laiton, contrepoids en face du maneton, lit de charbon devant les braises.
- On ne modèle que la moitié x < 0 ; l'autre est son miroir et relit les mêmes texels, sauf la lame (deux dessins : numéro au recto, roue gravée au verso).

## Les trois tours d'autocritique (vues du jeu, 1920 x 1080 recadré, soleil / ombre / GRIDLOCK)

- **Tour 1** : traverse avant rouge = jouet -> fonte ; plat de la lame trop sombre -> éclairci (138-180) ; le « N » coupé par ses ponts de pochoir ne se lisait
  plus -> lettres pleines ; jantes à facettes -> 36 côtés ; chapeau de moyeu peint en rouge (planches superposées) -> planches séparées ; manche en bâton ->
  creux d'index, renflement de paume, talon évasé.
- **Tour 2** : fonte trop proche du noir à l'ombre -> plus claire et plus bleue ; laiton et rouge trop roses sous le ciel -> plus chauds ; cheminée et colliers lisses
  -> filets tournés peints ; icône et vues de studio brûlées -> lumière baissée.
- **Tour 3** : reflets en éventail sur la lame (les normales dépendaient du découpage en triangles) -> chaque facette plane ne compte qu'une fois, arêtes vives
  choisies le long de la lame ; fond noir de l'atlas -> rempli avec les couleurs voisines (plus de liseré sombre de loin) ; barre du motif du verso cachée
  sous la traverse -> motif raccourci et avancé.

## État final (build de 05:16)

- 11 878 triangles (roues 2 376 chacune, le maximum), 0 contact sur 360 positions, 0 arête ouverte sur toutes les pièces, 0 rayon à travers la lame, aucun jour.
- Signalé dans `verification.txt` : éclisse enfoncée de 0,017 (0,02 demandé). L'âme du rail fait 0,034 d'épaisseur et l'éclisse la traverse : laissé ainsi.
- Cartes 2048 : rugosité mini 0,33. Métal vrai sous 85 (79 à 82) seulement sur la soie de la lame, enfermée dans le châssis.
- Depuis « FBX UTILISABLE » (04:47), noms, pivots et axes inchangés ; petits détails seulement (jantes, rivets, manche, bague de cheminée, normales).
- Pas vérifié : import dans Roblox, SurfaceAppearance, Neon du foyer avec le vrai halo du jeu.
