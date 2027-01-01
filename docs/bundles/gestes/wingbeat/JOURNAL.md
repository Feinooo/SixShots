# JOURNAL — gestes du Sheriff WINGBEAT (AnimsSheriffWingbeat)

## Départ (2027-01-01, 21 h 40)
- Trajet de la main à la sortie et à la recharge : recopié du Cursed Treasure (AnimsPirate), sans rien changer.
- Une seule règle pour les ailes : une ouverture (repos, kills) + des battements qui s'amortissent (`battement`) ; un geste écrit sa `piste`, et tout geste coupé repart
  de l'angle où il était, en 0,10 s. L'aile arrière suit un filtre de 30 ms, retenue entre 11,3° derrière et 0,4° devant (limites du modeleur : 12° et 1°).
- La file d'attente de Blender était trop longue (plus de 15 minutes) : le banc lit les FBX et les textures finales du modeleur sans Blender (`banc/modele.py`),
  et `planches.py` les dessine avec la caméra du jeu. Rien n'a été écrit chez le modeleur.

## Tour 1 : la première version, vue par la caméra
- **Est-ce que ça vit ?** Oui pour le tir, l'envol du kill 5 (six coups d'aile, élan, grand coup) et l'éclosion de l'inspection. Avant et arrière ne sont jamais ensemble.
- **Ça gêne la visée, à la hanche** : les écailles du kill 5 passaient SUR le réticule ; le petit monarque se posait pile dessus pendant 0,7 s ; « au soleil », le guidon aussi.
- **Ça ne raconte pas** : le « flanc droit » de l'inspection montrait l'arrière de l'arme, canon dans l'axe de l'oeil. Et elle faisait son tour autour de l'index ailes ouvertes.
- Changé : écailles lancées depuis l'aile arrière (à droite elles montent, à gauche elles tombent) ; l'arme s’efface d’environ 35 px en diagonale, à droite et en bas pendant les deux attentes ; flanc droit
  à 70° ; ailes plaquées pendant le tour, elles s'évasent quand l'arme retombe dans la paume (3,20). En visée, les écailles encore en vol disparaissent.
- Retour du pilote (jeu) : points d'or jaune citron → SmoothPlastic, éclat de 0,12 s en (150,96,24) au rallumage. Image d'ailes absente → rien à la place.

## Tour 2 : avec l'éclat du tir en ailes de lumière
- **Lisible** : l'éclat se lit comme un monarque en 0,05 s ; un peu grand, il recouvrait le réticule. Ramené de 2,1 à 1,8.
- **Mou** : à gauche, les écailles tombaient trop lentement et se perdaient, orange sur orange. Plus rapides, elles sortent sous l'aile et se détachent du décor.
- Flanc droit : ailes à 92°, vues par la tranche. Ramenées à 56-76° : on voit l'orange, et le « plaquées » de 4,00 s se lit.
- Collisions : premier passage complet, rien ne se croise (le test voit bien les deux croisements provoqués exprès).

## Tour 3 : la recharge
- **Il manquait quelque chose** : barillet vide, AUCUNE douille ne tombait de 0,36 à 0,60 s, alors qu'on les entend. Corrigé : les six sortent, une par une.
- Première correction ratée : elles glissaient en rang, collées à l'arme, et l'une traînait encore sur la main à 0,79 s. Maintenant chacune recule, bascule et tombe du côté ouvert en 0,18 s.
- Attente « visite » revue : le papillon se pose à 37 px du réticule au plus près, les ailes lui répondent, il repart. C'est le geste qui raconte le plus.
- **Ce qui reste moins bien** : du repos à 2 kills, l'ouverture (26, 32, 38°) se voit peu, parce que l'aile droite est cachée par le canon ; on sent la série à partir du 3e.
