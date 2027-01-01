# BIG CATCH, le Sheriff : journal des gestes

Chaque tour : le vrai module joué dans le banc, les planches par la caméra du jeu (`banc/apercu.py`, sans Blender : file pleine), quatre questions (est-ce que ça vit ? lourd ou mou ? est-ce que ça raconte quelque chose ? est-ce que ça gêne pour viser ?).

## Tour 1 : tout existe, la moitié ne se voit pas
- **Ça vit ?** Les nageoires, oui, tout de suite. La nage de l'inspection, non : l'arme restait de profil, une seule nageoire visible, trois ondulations sans différence.
- **Ça raconte ?** Le regard (1,80 s) et les deux « clac » : oui, c'est le meilleur moment. Le tour autour de l'index passait la bouche du canon presque dans l'œil (15 degrés) et l'arme frôlait l'avant-bras (0,29 stud).
- **Ça gêne ?** La gerbe du tir couvrait le réticule (bord à 9 px DEDANS) ; les gouttes, trop petites, disparaissaient derrière l'arme.
- **Corrigé** : à la nage, le dos du poisson penché vers le joueur et le nez qui va franchement de gauche à droite : on voit les deux nageoires ramer l'une après l'autre. Plan du tour penché de 34 degrés : le canon ne passe plus à moins de
  63 degrés de l'œil. Gerbe réduite d'un tiers, gouttes un tiers plus grosses.

## Tour 2 : il mâche, mais de dos on ne le sait pas
- **Ça raconte ?** Au kill la mâchoire s'ouvre et se ferme, et le joueur ne voit rien : il est derrière. Même défaut pour « la bulle » : la gueule s'ouvre, l'arme reste morte. Le « ploc » du 5e kill : un cercle fin, presque rien.
- **Lourd ou mou ?** « Le sursaut » était mou : 10 px de haut, on aurait dit une respiration.
- **Ça gêne ?** Les gouttes du tir, renvoyées vers la droite, se perdaient vert sur vert.
- **Corrigé** : chaque bouchée a son coup de tête. La bulle : il sursaute pour la cracher, lève le nez pour la suivre, rentre la tête au « ploc ». Le 5e kill a une vraie éclaboussure autour de la gueule, deux cercles, une couronne de dix
  gouttes, un petit bond, les nageoires ouvertes qui se referment lentement. Gouttes du tir vers le bas, dans le vide sous le canon : on les compte. Sursaut deux fois plus haut.

## Tour 3 : le sursaut passait sur la cible
- **Ça gêne ?** Oui : plus haut, le sursaut amenait le bout du canon pile sur le réticule (0,60 s). L'arme saute maintenant vers le dehors, première secousse nez à droite. La main tournait en sens inverse et mangeait la moitié de la
  deuxième secousse : main remise droite.
- **Ça vit ?** La bulle suivait la main comme si elle était collée au canon, et retombait de 12 px juste avant d'éclater. Elle monte maintenant par elle-même, à une place qui ne dépend que de l'œil.
- **Poisson et bras** : à la deuxième ondulation la queue entrait un peu dans l'avant-bras (0,23 stud pour un bras de 0,29) : pose relevée, 0,31.

## Tour 4 : vraie taille, et carte sombre
- **À la taille du jeu** (1280 de large) : on lit les battements, les gouttes de chaque côté, l'éclaboussure du 5e. Les écailles qui s'allument pendant la nage restent discrètes : gardé, c'est un détail.
- **Nombre** : 28 particules au plus au 5e kill, 16 au 4e, 8 ailleurs, 0 au repos.
- **Le moins réussi** : en visée, le tir ne montre que les nageoires qui se plaquent ; l'éclat est presque caché par l'arme. C'est la règle (rien près de la mire) qui le veut. Et de dos, la mâchoire, la pièce la plus drôle, ne se voit
  vraiment qu'à l'inspection.

## Mesures (`banc/simuler.py`)
Sortie complète : `banc/controle.txt`. 15 scènes, environ 11 400 poses différentes, aucun contact entre pièces (la racine des nageoires est plantée dans le flanc, à 6,1 mm au plus de sa charnière : voulu) ; gestes coupés à chaque dixième de seconde
par un tir, une recharge ou la visée : remis en 0,12 s au plus ; contacts visibles à 15 ms au plus des sons ; en visée, ce qui bouge reste 20 px sous la ligne de mire ; aucune pièce créée pendant six tirs et six kills de suite.
