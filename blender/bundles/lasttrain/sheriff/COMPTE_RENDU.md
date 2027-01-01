# Sheriff LAST TRAIN (LastTrain, MYTHIC) : compte rendu du modèle

1. **Livré** : `Sheriff_LastTrain.fbx`, `LastTrain_{Couleur,Metal,Rugosite,Normale,Emissif}.png` (2048), `LastTrain_Sheriff.blend`, `LastTrain_Icone.png` (1024, fond transparent), `fiche.json`, `triangles.txt`, `rendus/`, et tous les scripts.
2. **Chiffres** : 19 732 triangles, 29 pièces, la plus grosse 5 596 (Corps_Canon). Maillages : 0 erreur. Encombrement X ±26,8, Y -238 à 78,6, Z -107,4 à 94,2 mm.
3. **Mécanique** : 2 roues motrices et 1 porteuse par flanc, bielles d'accouplement, bielles motrices, coulisses ; flancs décalés de 90°. Collisions : 0 (roues tous les 5° sur un tour, barillet, grue 0 à 80°, chien, détente). Plus petit jeu : 0,20 mm (coulisse et glissière).
   Preuve : `rendus/meca_roues_planche.png` (gauche puis droite, à 0, 60, 120, 180, 240, 300°). Formules et pivots dans `fiche.json`.
4. **Visée** : rien au-dessus de la ligne de mire ; guidon à 94,2 au dos de la cheminée, jour de 5,8 mm dans la cabine. Garde au bras : au moins 22 mm pour chaque pièce mobile.
5. **Teintes** : les chiffres du couteau, lus par le même code de peinture ; contrôle côte à côte dans `rendus/paire.png` et `paire_detail.png`.
6. **Après l'essai en jeu** : acier des bandages, du rail, du barillet et du pontet assombri de 20 à 27 %, avec usure, arêtes claires et creux gras. Les autres matières : identiques.
7. **À RENVOYER** : `_Couleur`, `_Metal`, `_Rugosite`, `_Normale` (l'acier) et surtout `_Emissif` : c'est maintenant un masque gris, comme celui du couteau. `EmissiveTint` = (235, 96, 24) pour la base, la teinte de chaque couleur sinon. Le FBX n'a pas changé.
8. **Écarts assumés** : couronne de cheminée à Z 91,5 (au lieu de 92,5) pour dégager le guidon ; insert d'émail rouge de 2,5 mm sur le guidon ; arches du foyer du dos allongées ; cornière de laiton à l'avant de la cabine ; roue porteuse de 8,8 mm de rayon.
9. **Moins réussi** : le flanc de la cabine sous le foyer reste la zone la plus calme ; à la taille du jeu, la bielle motrice d'acier se confond un peu avec le cylindre.
10. **Pas vérifié** : rien n'a été essayé dans Roblox de mon côté (le pilote l'a fait avec les cartes de 22 h 03, avant la retouche de l'acier et du masque).
11. **Les 4 couleurs** (`../couleurs/`) : `LastTrain_<Couleur>_Couleur.png` (2048), `_Metal.png` pour Snowplow et Turquoise seulement (comme le couteau), `_Icone.png` (1024), `produits/` (autocollants 512), `palettes.json`, `planche_couleurs.png`, et la paire de chacune (`rendus/<Couleur>/paire.png`).
    Teintes lues dans les palettes du couteau. Choix à moi : lettres ivoire sur Golden Spike et argent sur Turquoise (celles du couteau, or et turquoise, disparaissaient sur la chaudière) ; losanges et plumes réservés aux grandes tôles.
12. Relancer : `lancer_blender.sh .../tout_lasttrain_sheriff.py -- "build:cuire peindre modele" "rendre:fbx" "paire:"` ; peinture seule : `peindre_lasttrain_sheriff.py` (2 min) ; couleurs : `../couleurs/palettes_sheriff.py`, puis `livrer_couleurs.py`. `monter_en_direct(collection, pause)` : essayée en arrière-plan, 29 pièces posées, rien d'autre touché.
