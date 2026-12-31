# JOURNAL : modèle et textures du BIG CATCH (identifiants internes « BigCatch »)

Dossier : `blender/couteaux/bigcatch/` (sauf `gestes/`, à l'agent des gestes). Contrat : `CONTRAT_COMMUN.md`, leçons : `LECONS_VAGUE_1.md`,
commande : `DIRECTION_ARTISTIQUE.md` §0 et §2. Mots du user : §B2 du prompt privé (le §B3 est celui du QUICKDRAW).

## OÙ J'EN SUIS

- [x] 04:10 lectures finies (contrat, leçons, DA, scripts du papillon)
- [x] 04:29 formes, modèle, **FBX UTILISABLE**
- [x] 05:00 textures définitives (4 cartes 2048)
- [x] 4 tours d'autocritique sur image
- [x] 05:11 tous les rendus, planche et icône refaits avec les cartes finales
- [x] 07:29 **retouche après les captures du jeu : finie** (modèle et cartes 07:17, rendus, icône et planches 07:20 à 07:29)
- [ ] à voir en jeu : l'acier au soleil de GRIDLOCK, le contour autour de la bavette
- [ ] Blender du user : injoignable à chaque essai (04:08, 04:29, 04:46, 05:00)

## RETOUCHE APRÈS LES CAPTURES DU JEU (31 décembre, 05:30 à 07:30)

Trois défauts vus en jeu : l'acier faisait porcelaine au soleil, l'anneau plastique blanc, la bavette et le piton encombraient le haut de la silhouette.

**Mesuré sur la capture au soleil de GRIDLOCK** (même caméra que nos rendus) : l'acier s'affiche 2,1 à 2,3 fois plus clair (en lumière linéaire) que sa
couleur peinte, et s'écrase vers le blanc au-dessus de 200 affiché. Peint 116 -> vu 167, 125 -> 178, 146 -> 205, 219 -> 246. Les reflets du jeu n'ajoutent presque rien :
le contraste d'un acier doit être PEINT. La peinture et le laiton, eux, ne montent que de 1,2 fois. À savoir pour les autres couteaux.
Attention en comparant les captures entre elles : celle du BIG CATCH a été prise dans une lumière environ 1,7 fois plus forte que celles du QUICKDRAW et du WINGBEAT.

- **Lame** : deux pans qui vont du clair au sombre, un reflet peint le long de la courbe (sombre sous la queue, coupure franche, double éclat, clair à la pointe), sillons
  des écailles 1,6 fois plus larges et plus sombres (couleur et relief), filet sombre entre plat et biseau, biseau froid à son pied et clair au fil.
- **Anneau** : acier poli, moitié basse sombre, éclat clair en haut, trait de lumière le long du jonc. Bague de laiton inchangée.
- **Bavette** : longueur 0,345 -> 0,223, couchée contre l'anneau, le bout y plonge de 0,026. Deux essais ratés avant : couchée en rasant, elle coupait l'anneau en dents
  de scie ; posée à fleur, elle laissait une fente de moins d'un pixel.
- **Piton retiré**, et les deux rivets de la bavette (pris dans l'anneau maintenant). Ils étaient dans `Corps_Virole` : **aucun nom de pièce ne disparaît ni ne s'ajoute**.
- Métal à 0,82 dans les ombres peintes (`metal_de`) : à 1, un métal plus sombre que 86 est rendu noir pur par Roblox.

**Ce qui n'a pas bougé (comparé à la version de 05:00)** : axes, repères, matrices, UV de toutes les pièces restantes (écart 0, coin par coin) ; dans l'atlas, seuls les pixels
des îles `lame`, `anneau` et `bavette` changent (et `lame` seule pour la normale). 8 950 triangles.
**Ce qui bouge** : le centre de la boîte de deux pièces, donc leur position si on réimporte. `Corps_Virole` z -0,336 -> 0,042 ; `Corps_Bavette` (y -0,572 ; z -0,754) -> (-0,484 ; -0,736).

## FBX UTILISABLE (04:29) : pour l'agent des gestes

- `blender/couteaux/bigcatch/Knife_BigCatch.fbx` (prêt à frapper) et `fiche.json`. **Pièces et axes ne bougent plus.** Il peut encore changer de détails
  de forme (bord d'une nageoire) et de textures, jamais les noms, les groupes ni les pivots.
- Un seul groupe, `Tour` = les 8 pièces : `Teinte_Lame, Corps_Poisson, Corps_Anneau, Corps_Queue, Corps_Nageoire, Corps_Bavette, Corps_Virole, Corps_Oeil`.
- Articulations : `Avance` (glisse, `[-1,0,0]`, 0 à 0,85), puis `Tour` (pivot libre, `[-1,0,0]`, `Marqueur_AxeTour` = (0 ; -0,30 ; -0,86), centre de l'anneau).
- Mesuré avec le vrai modèle (`verification.txt`) : à Avance 0,80 et 0,85, aucun point dans le bras sur les 360 degrés ; à 0,75 il commence à toucher
  (vers 87 degrés). Les 4 gestes de la DA passent : 0 % dans le bras, jamais à moins de 78 px du réticule.
- Pose dans un script : `matrices(T, Av)` de `build_bigcatch.py`.

- **FBX remplacé à 07:17 par celui de la retouche** (8 950 triangles, mêmes noms, mêmes axes). Avant : FBX de 05:00 (9 472 triangles, même forme que celui de 04:49). Depuis 04:29 : mêmes pièces, mêmes axes, bavette plus longue de 0,04, queue et nageoires plus fines. Relancer
  `gestes/points_modele.py` pour contrôler avec la forme finale. La direction d'`Avance` de la fiche est celle de la DA ; si les gestes en prennent
  une autre, c'est leur module qui fait foi.

## Décisions

- La DA dit « toutes » les pièces sans les nommer : les noms ci-dessus sont les miens. **Pas de pièce `Poli_*`** : la lame est un seul maillage soudé
  (consigne du pilote, points noirs du contour). Le biseau brille par la texture.
- Le poisson mord l'anneau (bouche ouverte, l'anneau a une tige qui entre dedans) : drôle, et c'est ce qui tient l'anneau.
- Ventre du côté gauche de l'écran : c'est la moitié que le poing laisse voir.
- Ajouts : bavette en acier sous la mâchoire, petite nageoire de dos (cachée par le poing au repos). Le piton de laiton du ventre a été retiré à la retouche.
- Peinture par calcul (pas de cuisson) : `peindre_bigcatch.py`. Refaire les cartes seules : `python -I -B peindre_bigcatch.py`.

## Étapes

- 04:26 tour 1 (image) : points rouges trop gros, on lit « saucisson » ; bout du corps visible sous la virole ; laiton de l'anneau tordu près de la bouche.
- 04:35 tour 2 : nageoire de flanc retirée (elle encombrait les écailles), 6 points rouges petits, bavette allongée, vernis à 0,36, plat de lame assombri.
- 04:45 tour 3 : queue et nageoires affinées (lentille au lieu d'une planche), pointes nettes. FBX réexporté : mêmes pièces, mêmes axes, 9 392 triangles.
- 04:50 : petites retouches (bout de la bavette, bord lisse des nageoires, points plus ronds, écailles argent un peu moins claires), rendus complets lancés.
- 05:00 tour 4 : l'usure et les veines du dos étaient coupées net sur la couture des deux flancs : même tirage des deux côtés, elles se referment en miroir.
  Points rouges redisposés (7 par flanc, tailles inégales, moins alignés). La forme ne change pas. Reconstruction complète + tous les rendus lancés.
- 05:11 fin. Icône : même caméra que celle du papillon, mais roulis de -10 au lieu de -32 degrés (le karambit remplit mieux le carré). Pour la pose
  exacte du papillon, remettre -32 à la ligne `icone` de `rendre_bigcatch.py`, puis `-- icone`.
- 07:29 retouche livrée : `rendus/planche_avant_apres.png`. La refaire : rendre l'ancienne version avec `source=<dossier>` et `dossier=<sortie>`, puis `-- avant_apres "avant=<sortie>"`.
