# JOURNAL, Sheriff BIG CATCH (BigCatch)

## Étape 1 : les volumes (1er janvier 2027)
- **Tour 1, profil en noir plein** : une belle courbe unique, mais le corps fait saucisson (même épaisseur partout), les pointes de la queue coupent, l'anneau pend. REFAIT : taille creusée devant la carcasse, ventre arrondi, lobes de queue arrondis, anneau remonté dans la carcasse.
- **Tour 2, profil en noir plein** : ventre, taille, bosse du dos et queue se lisent. Gardé, passage en volume.
- **Tour 3, premier volume (vue du jeu, profil, trois quarts, derrière)** : le poisson et le revolver se lisent tout de suite. Défauts : la nageoire du flanc est vue par la tranche (une languette) ; la fente du chien est un trou béant ; la crête du chien se confond avec les nageoires ; le corps reste maigre (anguille) ; la queue est trop courte ; lèvres minces.
  Corrigé : la charnière penche et la nageoire fuit de 16 degrés à 0 (à 20, le joueur la voit de face) ; le chien remplit sa fente ; la crête est en acier ; ventre descendu de 4 mm et élargi ; la queue commence plus haut et s'ouvre plus ; lèvres 1,9 à 3,5 mm.
- **Tour 4, volumes corrigés (vue du jeu, profil, gueule, derrière)** : ventre rond, taille, bosse, queue en éventail ; de derrière on voit les deux pectorales ouvertes, les deux petites nageoires du dos et la crête d'acier. Lèvres ramenées de 3,5 à 2,9 mm (elles faisaient maquillage), nez de la bande de visée adouci.

**VOLUMES PRÊTS** (1er janvier, 21 h 32) : `fiche.json` porte les repères et pivots DÉFINITIFS, ils ne bougeront plus.
- Convention : repère Blender en mètres, main droite, 0 degré = pose modélisée, pos = point + R(axe, angle) * (pos0 - point).
- Mâchoire 0 à 18 (positif = ouverte), nageoires 0 à 55 (positif = s'écarte, sur les deux flancs ; repos 20), yeux ±8 autour de `axe` (gauche/droite) et `axe2` (haut/bas), `regard` = direction de la pupille.
- Déjà contrôlé au calcul : nageoires à plus de 10 mm du barillet à tous les angles (même ouvert), la mâchoire reste rentrée dans la gorge à 0, 9 et 18. Le contrôle complet des collisions (Blender) suit : il attend une place dans la file.
- Seules la peinture et de petites formes sans repère (détente, lèvres) peuvent encore changer.

## Étape 2 : la peinture
(Aperçus par un petit z-buffer numpy, la file Blender étant longue ; les images finales viennent toutes de Cycles.)
- **Tour 5, première peinture** : la paire se lit d'un coup (mêmes écailles, même oeil, mêmes points, même anneau). Défauts : deux points rouges côte à côte font une paire d'yeux ; les vermicules du dos se reflètent en miroir sous le chien (tache de Rorschach) ; le haut du flanc, ce que le joueur voit, est trop sombre ; le bas de la carcasse est couleur chair ; la détente finit en crochet ; un fil rouge dans la jointure de la mâchoire.
  Corrigé : points écartés ; vermicules mesurés depuis la ligne du dos ; écailles montées plus haut ; orange franc qui fonce dessous ; détente en croissant à bout rond ; fond de gueule noir.
- **Tour 6, gros plans** : la coque perce la lèvre du bas (deux petits triangles crème) ; le liseré crème des nageoires s'arrête net ; le dos face au joueur est un aplat gris ; sourcil peint trop « dessin animé ».
  Corrigé : la coque se resserre et s'arrête dans la lèvre, dont le chemin est arrondi ; liseré sur tout le bord ; au dos de la carcasse, les écailles vertes passent par-dessus et se referment sur une rangée entière ; sourcil réduit de moitié, vert nuit.
- **Tour 7, première image de la paire (Cycles)** : les trois questions.
  1. *Même atelier ?* Oui : mêmes écailles (pas 7,5 mm, rang 7,3 mm), même oeil d'ambre cerclé d'or, mêmes points rouges cerclés de crème, même queue, même virole à vis, même anneau d'acier à bague d'or, mêmes écailles gravées dans l'acier.
  2. *Le Sheriff tient-il seul ?* Oui : c'est un revolver (canon, barillet, cran de mire, chien, pontet) qu'un poisson mord, pas un poisson à gâchette.
  3. *La paire est-elle plus belle que chacun ?* Oui : la lame prolonge la queue du couteau, le canon sort de la gueule du Sheriff : le même poisson, une fois par chaque bout.
  Défauts : lèvres encore trop épaisses face au fin liseré du couteau ; une fente noire sur la bande de visée, là où deux aciers se superposent ; deux taches d'usure en miroir au dos de la crosse (deux petits masques) ; des points clairs au bord des écailles.
  Corrigé : lèvres de 1,25 à 2,3 mm ; le bout de la bande plonge dans l'autre ; usure sans miroir ; relief adouci d'un texel.
- **Contrôle mécanique n° 1** : 7 fautes (l'épaule gauche de la carcasse gênait le barillet qui sort, la grue frottait sa fente, le talon du chien et la détente touchaient la carcasse et l'anneau, guidon 0,85 mm trop haut). Corrigé sans bouger un seul pivot. **Contrôle n° 2 : tout passe.**
- **Tour 8, dans le vrai jeu (essai du pilote, GRIDLOCK, fichiers de 21 h 56)** : base VALIDÉE (« superbe ; on lit le poisson tout de suite »). Formes et peinture gelées. Un seul défaut net restait, visible aussi sur ses images :
  des miettes crème autour de la fente du chien (l'usure du bord). Corrigé : pas d'usure à cet endroit. Un essai d'acier plus sombre a été annulé : dans le jeu, l'acier est déjà gris satiné, pas porcelaine.

## Étape 4 : les 4 couleurs (Fire Tiger, Bobber, Bluegill, Rainbow Trout)
- Les teintes sont LUES dans la palette du couteau (`blender/couteaux/couleurs/BigCatch/palettes.py`), rien n'est recopié. Seuls les motifs sont redessinés en millimètres pour la longueur du Sheriff (`motifs_sheriff_bigcatch.py`).
- **Tour 9, premier jet des couleurs (aperçus numpy)** : Fire Tiger, Bluegill et Rainbow Trout tout de suite justes. Bobber raté : rouge devant, mais toute la carcasse blanche collée à l'acier, l'arme faisait porcelaine.
  Corrigé : l'équateur du bouchon est placé sur la bande du barillet ; la bague bleu nuit passe par le barillet et fait le tour de l'arme d'un trait ; moitié rouge, moitié blanche comme sur le couteau (0,55 contre 0,56).
  Fire Tiger : la bande du barillet prend le vert acide de la bague (le fil et les vis restent en acier bruni, comme sur le couteau).
- Carte métal livrée pour les 4 couleurs : sans elle, les points rouges de la base laisseraient des ronds mats fantômes. Rugosité et normales : celles de la base.
- **Tour 10, images finales de la base** : paire, comparaison (Wyrmfire, Kraken, Pirate, Mosquito, Dawnlotus), mécanique, vitrine, icône regardées une par une. Aucune confusion avec le dragon de Wyrmfire : le poisson mord le canon, il n'est pas le canon.
  Le cadrage de la paire coupait l'anneau du couteau : recentré. `monter_en_direct` essayé : 32 objets posés.
- **Tour 11, images finales des couleurs (Cycles)** : les cinq paires regardées côte à côte avec le couteau de la même couleur : mêmes teintes, même métal, même anneau. Lisibles au soleil, sur GRIDLOCK et dans PORT CARGO. Planche et 4 icônes faites.

## État : TOUT EST LIVRÉ (base + 4 couleurs). Reste hors de ce dossier : envoi des cartes, essai des 4 couleurs dans le vrai jeu.
