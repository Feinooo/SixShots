# Journal : Sheriff CURSED TREASURE (id `Pirate`)

## GEOMETRIE FIGEE
Les noms de pièces, les 10 repères et les 10 pivots de `fiche.json` ne changeront plus. `Sheriff_Pirate.fbx` (premier export, déjà cuit) et `fiche.json`
peuvent servir aux animations ; les textures seront encore affinées, le FBX sera réexporté avec les mêmes noms, repères et pivots.
- Sabords : 0° = fermé (pose modélisée), 75° = ouvert, positif = s'ouvre sur les deux flancs. Un seul point (`Marqueur_AxeSabord_G` / `_D`) et un seul axe
  par flanc suffisent. 1 = le plus près du barillet, 5 = près de la proue.
- Fenêtres `Lueur_Vitrail_1..5` : 1 = à gauche du joueur. Filet `Lueur_Gravure_1..4` : 1 = bouche, 4 = près du chien.
- Le chien passe de 0 à 29° (24° d'armé + 5° de dépassement) sans rien toucher ; pas au-delà.

## État (à jour au fil de l'eau)
- [x] Lu : contrat, direction artistique, annexe + section M du user, contrat commun, skill blender-armes, scripts et rendus du Mosquito, planches des voisins
- [x] outils_pirate.py (repris du Mosquito), ornements_pirate.py et gravures_pirate.py (gravures dessinées en numpy), matieres_pirate.py, build_pirate.py, pieces_pirate.py, suite_pirate.py
- [x] GEOMETRIE FIGEE + premier FBX + fiche.json : 18 691 triangles, 0 erreur au contrat, 0 contact, mire dégagée, bras à 21 mm au moins
- [x] verifier_fbx.py : FBX réimporté seul, 32 poses rejouées depuis fiche.json, 0 contact, 0 erreur (à repasser après chaque export)
- [x] montage en direct dans le Blender du user (scène `Pirate_Sheriff`)
- [x] cuisson finale (19 777 triangles, 0 erreur), rendus, comparaison, 4 couleurs, compte rendu

## Tours d'auto-critique (images regardées)
- **Tour 1** : silhouette trouvée (tromblon, coque, château arrière), mais crosse trop fine, volutes maigres, charnières pas alignées, hausse molle.
- **Tour 2** : les pentures des volets dessinaient un symbole « pause » ; le chien armé descendait dans la fenêtre du milieu ; languette de calotte en
  bouteille ; collet mangé par la carcasse aux coins ; filet caché par la hausse ; 19 contacts. Fenêtres et corniche descendues de 5 mm, col du chien affiné.
- **Tour 3** : 0 contact ; vu de l'oeil qui vise, le dos est un château de galion entier (fenêtres, crâne, fanal).
- **Tour 4** : à 5 kills les fenêtres restaient grises (vitres sous la fonte) et le filet turquoise était construit à l'envers (invisible dans Roblox) :
  niche creusée, faces retournées, et deux contrôles automatiques ajoutés (dos des faces, part visible de chaque lumière). Croisillons passés en fonte noire.

Tour 5 (textures cuites, gros plans) : frises du barillet pixelisées, couture en pointillé sur la calotte, avant de la carcasse « fondu », usure trop claire aux coins.
-> barillet et calotte dépliés à la main, faces jamais visibles réduites, rangement refait (30 % -> 54 % de l'atlas, 4,8 px/mm au lieu de 3,6) ; culasse redessinée
   en section de stade, concentrique au canon ; usure de la fonte affinée. Repères, noms et pivots inchangés. 19 777 triangles, 0 erreur, 0 contact.

Tour 6 (livraison complète + contre-contrôle du FBX) : quelques UV du canon dépassaient de l'atlas de 0,4 % (vu par verifier_fbx.py, pas par le contrôle interne) ; or et bronze un peu ternes à côté des autres LEGENDARY.
-> UV ramenés dans l'atlas et contrôle ajouté à verifier_pr ; patine de l'or et du bronze allégée (or médian 190,142,61). Recuit, réexporté, tout relu : 0 erreur.
Comparaison à même caméra (comparaison_pirate.py) : silhouette unique (tromblon + galion), mais c'est la base la plus sombre de la famille à 0 kill (palette de la DA).
En direct : arme montée dans le Blender du user (scène « Pirate_Sheriff »), sa scène « Scene » intacte, rien d'enregistré, verrou rendu.

Couleurs, tour 1 : plumes du Parrot = craquelé ; barillet du Ghost Ship confondu avec la carcasse ; crosse d'Old Map trop proche de la base ; X du trésor trop fin.
Couleurs, tour 2 : vrais rangs de plumes (écarlate -> jaune -> bleu), bronze vert-de-gris, cuir miel, X peint à la cire. Chaîne relançable : blender/couleurs/Pirate/outils/faire.sh.
