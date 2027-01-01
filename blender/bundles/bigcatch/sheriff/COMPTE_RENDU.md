# Sheriff BIG CATCH (BigCatch, EPIC) : compte rendu
- **Base validée par le pilote dans le vrai jeu** (GRIDLOCK, 1er janvier) : formes et pivots gelés depuis 21 h 32. Depuis cet essai, seules des miettes claires autour de la fente du chien ont été retirées (1 059 texels) : les 4 cartes de la base sont donc à renvoyer, pas le FBX.
- **Modèle** : `sheriff/Sheriff_BigCatch.fbx`, `BigCatch_Sheriff.blend`, `fiche.json` (13 repères ; pivots de la mâchoire 0 à 18°, des nageoires 0 à 55°, des yeux ±8°). 19 pièces, 15 824 triangles (budget 12 000 à 16 000), la plus lourde 3 770.
- **Cartes** : `sheriff/BigCatch_Couleur, _Metal, _Rugosite, _Normale.png`, 2048, un seul atlas, pas d'émissif.
- **Contrôles** (`sheriff/triangles.txt`) : tout passe. Mailles fermées, collisions nulles à toutes les butées, guidon à Z 94,2 et rien d'autre au-dessus de 93,4, cran de 5,8 mm, chien à 29 mm du bras.
- **Images** : `sheriff/rendus/` (vues du jeu, visée, mécanique, vitrine, `paire.png`, `comparaison.png`), icône `sheriff/BigCatch_Icone.png`.
- **Les 4 couleurs** : `couleurs/BigCatch_<FireTiger | Bobber | Bluegill | RainbowTrout>_Couleur.png` et `_Metal.png` (2048), `_Icone.png`, `palettes.json`, planche `couleurs/planche_bigcatch_sheriff.png`. Teintes lues dans la palette du couteau, motifs redessinés en mm.
  La carte métal est utile pour les quatre : sans elle, les points rouges de la base laissent des ronds mats.
- **Monter l'arme devant le user** : `build_sheriff_bigcatch.monter_en_direct(collection, pause)`, essayé en arrière-plan (32 objets).
- **Tout refaire** : `tout_sheriff_bigcatch.py -- build=geo,uv,cuire,fbx peindre couleurs verif vues=...` par `lancer_blender.sh`.
- **Moins réussi** : de très près, le relief des points de la base se devine sous la peinture des couleurs sans points (comme sur le couteau : normales communes) ; l'acier est un peu uni au grand soleil ; au dos de la crosse, sous la main, une écaille se ferme en pointe.
- **Pas vérifié** : les 4 couleurs dans le vrai jeu ; le modèle sur téléphone.
