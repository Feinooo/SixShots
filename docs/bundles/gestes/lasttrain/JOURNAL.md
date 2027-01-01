# LAST TRAIN, le Sheriff : journal des gestes

Une page, du plus ancien au plus récent. Les planches sont refaites à chaque tour avec `banc/apercu.py` (sans Blender : la file des rendus n'a jamais donné son tour à `banc/planches.py`).

## Tour 0 : avant la première image (calculs)
- La cheminée tombe à **68 px** du réticule, arme à la hanche. La direction artistique veut la vapeur à la cheminée ET jamais à moins de 150 px : les deux sont impossibles au repos. Choix : la cheminée quand elle est assez loin (inspection, attente), sinon la **soupape**, au bord droit du toit de la cabine (258 px).
- Le message du pilote (« jamais en continu au repos ») passe avant le tableau du couteau (roues qui tournent à 0,3 → 2,2 tours/s). Les roues ne bougent donc que par à-coups : tir, sortie, recharge, inspection, kill, et un coup de piston de temps en temps à partir de 3 kills.
- Premier passage au banc : deux repères de direction pas tout à fait orthonormés (refusés par le moteur d'essai), le levier qui atteignait son cran 38 ms avant le clic, le rail 17 ms avant le tintement, la roue du 5e kill qui glissait encore à 2,9 s. Corrigés.

## Tour 1 : « où est la vapeur ? »
- **Ce que je vois** : la silhouette est bonne, l'inspection se lit tout de suite (le train, ses rails). Mais la vapeur est INVISIBLE. Les réglages du couteau (0,35 stud, presque transparents) sont faits pour une arme tenue près de l'œil ; ici la cheminée est deux fois plus loin. Le jet du levier (3,70) ne se voit pas du tout, le rond de la gare fait 40 px, les étincelles du frein sont des points.
- **Est-ce que ça vit ?** Non : un train sans fumée est un jouet.
- **Changé** : l'image des bouffées est le petit nuage rond du finisher du couteau (`LT_Bouffee`), plus grand, deux fois plus franc ; le rond de la gare presque doublé ; les jets ont chacun leur force ; braises et étincelles deux fois plus grosses. Les escarbilles de la recharge passaient à 88 px du réticule : elles passent désormais par la même règle que la vapeur.

## Tour 2 : « il roule, mais le vent ne le sait pas »
- **Ce que je vois** : les « tchouf » se comptent enfin. Mais au plein régime la fumée monte tout droit, comme à l'arrêt ; et les kills 3, 4 et 5 se ressemblent : même petit nuage, à la taille du jeu on ne compte plus.
- **Lourd ou mou ?** Le départ est lourd (chaque piston la soulève du nez, puis elle prend son quart de tour). Le freinage était mou : les roues mouraient en douceur. Elles gardent maintenant la moitié de leur vitesse jusqu'au bout et s'arrêtent sec à 2,60.
- **Changé** : la vapeur se couche vers l'arrière à mesure que le train accélère (droite au premier coup, à 45 degrés au plein régime) ; les rails dépassent de 11 cm devant la bouche : on voit où elle va. Kills : 1, 1, 2, 3 bouffées, plus d'escarbilles (0, 2, 5, 9, 14), et au 5e **une colonne de vapeur droite de 0,8 stud sur le coup de sifflet** (0,350).

## Tour 3 : « ce qui cloche encore »
- **Ce que je vois** : au 5e kill, la colonne se lit à la taille du jeu, loin du réticule (165 px au plus près, tous gestes confondus). Les escarbilles des kills 4 et 5 avaient disparu : la grande gerbe n'avait pas la place et rien ne partait. Elle retombe maintenant sur la petite.
- Les rails s'allumaient avec un contour noir pendant 0,15 s, puis le perdaient d'un coup (à transparence 0, une pièce est prise par le contour de l'arme). Ils restent à 0,06.
- **Le geste raconte-t-il quelque chose ?** Oui, dans l'ordre : on pose la machine sur ses rails, elle part, elle fonce, on la freine, on la fait tourner au doigt, on purge. Le plus beau moment est 1,57 → 2,45.
- **Ça gêne pour viser ?** En visée : aucune vapeur, foyer deux crans plus bas, rien qui batte ; tirs rapides compris, la pièce mobile la plus haute reste 14,8 mm sous la mire.
- **Ce qui reste moins bon** : pendant le tour autour de l'index (3,05 → 3,15), le canon traverse l'avant-bras 2 ou 3 images. C'est le tour commun du jeu (`tour`), le bras suit l'arme : j'ai essayé 30 orientations de la main, aucune ne l'évite. Pirate et Mosquito font le même tour au même endroit : ils doivent avoir le même défaut (pas mesuré).

## Tour 4 : les volumes réels (collisions)
- Contrôle triangle contre triangle sur le modèle, aux poses que le module donne vraiment : roues, bielles, coulisses, levier, grue, barillet : **zéro choc** (un tour complet tous les degrés, et chaque geste image par image).
- Sauf les cartouches, reprises telles quelles des autres Sheriffs : elles basculaient alors qu'elles étaient encore à moitié dans leur chambre, et la 4e rentrait à travers la cabine. Refait : la douille sort tout entière (0,12 s), puis bascule vers l'extérieur et tombe ; la neuve arrive du côté libre, s'aligne, puis s'enfonce. On voit maintenant six vraies douilles couler du barillet : c'est aussi plus beau.
- Il reste trois paires de douilles qui se touchent en l'air, une image chacune : de vraies douilles s'entrechoquent, je laisse.
