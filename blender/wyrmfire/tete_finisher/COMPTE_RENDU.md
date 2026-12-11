# Tête WYRM'S MAW — compte rendu
- Livré : `build_tete.py` (relançable : `blender -b --factory-startup -P build_tete.py`), `Wyrmfire_TeteFinisher.fbx` (Tete_Crane, Tete_Machoire, Tete_Yeux, Tete_Gorge + 3 repères de 1 cm), `fiche.json`, `rendus\` (34 fermée/ouverte, profil, face, silhouette).
- Triangles : Crâne 3468, Mâchoire 914, Yeux 48, Gorge 192 = **4622**. Toutes les pièces sont fermées (0 arête non-manifold), facettes plates, 1 matériau par pièce.
- Orientation : museau +Z, crâne -Y, mâchoire +Y, charnière // X, gueule FERMÉE ; longueur 1,0 m (base du cou à la pointe du museau, transforms appliqués).
- Mâchoire : ouvrir = rotation **négative** autour de +X passant par `Marqueur_AxeMachoire`. `angle_ouvert_deg` = -55, `angle_max_deg` = -80 (aucune collision de 0 à -80° contre crâne, gorge, yeux ; le témoin +6° touche bien).
- Repères (m) : AxeMachoire (0, 0.1037, 0.381) · Gueule (0, 0.2649, 0.6907) à -55° · Base (0, 0, 0).
- Gueule à -55° : 0,544 m entre la pointe du museau et celle du menton (54 % de la longueur totale, 69 % de la tête seule).
- Corrigé en cours de route : museau de gavial puis boîte, raccourci et biseauté ; fente des lèvres comblée (palais voûté, crocs du haut à l'extérieur, crocs du bas dans la voûte) ; flammes de cou en aiguilles/« hérisson » remplacées par 2 éventails festonnés rabattus vers l'avant ; œil rendu plus étroit et oblique (moins mignon) ; deux chocs de la mâchoire supprimés (-42° et -65°) ; cou affiné.
- En jeu : Neon aplatit les facettes, préférer ForceField (ou Glass + noyau Neon légèrement plus petit) pour Crâne et Mâchoire ; Gorge en Neon le plus lumineux (jaune), Yeux en Neon blanc-jaune ; ajouter un PointLight orange dans la gueule et des étincelles et braises sur les flammes du cou.
