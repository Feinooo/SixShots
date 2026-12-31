# Les 4 camouflages du Classic : compte rendu

Images à regarder : `planche_4.png` (les 4 finis), `planche_8.png` (les 8 idées), `comparaison.png` (à côté du Classic, du RGX, du
Mosquito et du Kraken Pearl), `plein_soleil.png` (l'épreuve de GRIDLOCK).

## Les 4 gardés

| Id | Nom | L'idée | Pourquoi |
|---|---|---|---|
| `K_OilSlick` | Oil Slick | acier noir poli, film arc-en-ciel de l'essence sur l'eau, caoutchouc noir | le plus fort de loin, au soleil et à l'ombre |
| `K_Dazzle` | Dazzle | peinture des navires d'il y a cent ans, violet, bleu canard, corail, usée jusqu'à l'acier | seul motif géométrique, reconnu d'un coup d'oeil |
| `K_Doodle` | Doodle | page de cahier gribouillée à l'encre ; le manche est un crayon, avec sa bague et sa gomme | le seul blanc, le seul drôle |
| `K_Wildflower` | Wildflower | fleurs des champs sous un vernis bleu nuit pailleté d'or, ferrures de laiton | le plus travaillé, les fleurs sortent bien du bleu |

Les 4 autres : STICKER BOMB (très bien, premier remplaçant, mais trop proche de DOODLE), SUNBURST (de loin on lit « lave »), DENIM
(plat et sombre de loin), BANDANA (fait « nappe »).

## Ce qui est livré

- `Knife_Camo.fbx` : commun aux 4. Un seul atlas, donc une seule SurfaceAppearance par camouflage, à poser sur les 35 pièces visibles.
- `K_<Nom>/` : 4 cartes 2048 (Couleur, Metal, Rugosite, Normale OpenGL) et une icône 512 à fond transparent.
- `fiche.json` : nom, idée, couleur d'interface, teinte d'attente de chaque pièce pendant le chargement.
- Scripts : ordre de lancement dans `docs/couteaux/JOURNAL_CAMOS.md`.

## Le voile blanc vu en jeu (31 décembre)

**La cause principale est dans le code du jeu, pas dans les cartes.** `ArenaJeu.client.lua` (l. 4495-4509) pose sur `Teinte_Lame` une
copie blanche en Neon, `Eclat_Lame`. La ligne 10442 la rend visible jusqu'à 70 % quand le soleil tape ou quand la lame tourne vite.
Sur le Classic en acier, c'est un bel éclat. Sur un camouflage, c'est de la peinture blanche par-dessus le dessin. Aucune rugosité ne
peut l'enlever.

Les preuves :
- le bord net du voile est exactement le bord de `Teinte_Lame` (sa moitié haute est cachée sous `Poli_Biseau`) ;
- le voile blanchit même l'encre noire. Opacité estimée sur les captures : DOODLE 0,37, WILDFLOWER 0,23, DAZZLE 0,09. Rien à voir
  avec leurs rugosités d'alors (0,42, 0,30, 0,36) ;
- refait dans Blender, le voile redonne la même forme que les captures ; sans lui, le même plein soleil ne la donne pas.

**À faire dans le jeu (pas fait ici, je n'ai pas le droit au code)** : pour les quatre `K_...`, ne pas créer `Eclat_Lame`, ou plafonner
son opacité vers 0,10 à 0,15 pour garder un petit éclat.

Ce que j'ai changé dans les cartes, car le vrai reflet du soleil délavait aussi un peu les couleurs :
- OIL SLICK : film à 0,42-0,47 de rugosité au lieu de 0,32 ; métal gardé.
- DAZZLE : peinture mate, 0,76 à 0,90.
- DOODLE : mat, 0,76 à 0,90 ; papier (207, 202, 189) au lieu de (240, 238, 231) ; encre plus noire, traits un tiers plus épais.
- WILDFLOWER : satiné, 0,56 à 0,70 ; bleu nuit plus profond et plus saturé.
- Le fil de la lame, les éclats d'acier et les ferrures de laiton gardent leur brillant.

**7 cartes sur 16 à renvoyer** (les 9 autres sont les mêmes qu'avant) :

| Camouflage | Couleur | Metal | Rugosite | Normale |
|---|---|---|---|---|
| `K_OilSlick` | - | - | changée | - |
| `K_Dazzle` | - | - | changée | - |
| `K_Doodle` | changée | - | changée | changée |
| `K_Wildflower` | changée | - | changée | - |

Pour DAZZLE, DOODLE et WILDFLOWER, « pas changée » veut dire fichier identique à l'octet près. Pour OIL SLICK, j'avais remplacé un
moment les fichiers par une version 1024 : je les ai repeints en 2048 avec le même script, qui redonne à chaque fois le même résultat.

## 1024 ou 2048 ?

Les cartes restent en 2048, la taille déjà installée, pour ne pas tout renvoyer. Mais 1024 suffirait : j'ai comparé les deux sur OIL
SLICK, WILDFLOWER et DAZZLE, l'écart moyen est de 0,1 à 0,4 sur 255 à la taille du jeu, et je ne vois pas de différence en gros plan.

## Ce qui est vérifié

- Par script (`verification.txt`, 0 erreur) : mêmes 44 objets et mêmes noms que `Knife.fbx`, points identiques dans le fichier, mêmes
  faces, repères Prise, Haut et Bout au même endroit, 9 910 triangles comme l'original, UV sur toutes les pièces visibles, aucune
  partie de la texture partagée par deux faces.
- Par script (`5_livrer.py`) : cartes carrées de même taille, rugosité jamais sous 0,30, normales correctes.
- À l'oeil : 4 tours d'autocritique (détail dans le journal), vue du jeu à la vraie taille, soleil, ombre et plein soleil de GRIDLOCK.

## Ce qui n'est PAS vérifié, et mes doutes

- Les nouvelles cartes n'ont pas été vues dans Roblox. Sans la correction du code, le voile restera : il sera seulement un peu moins
  gênant sur DOODLE, grâce à l'encre plus noire et plus épaisse.
- L'opacité du voile est une estimation, lue sur des captures (pour OIL SLICK, 0,6 choisi à l'oeil). Le soleil de mon rendu est réglé à l'oeil sur ces captures.
- OIL SLICK : l'arc-en-ciel est peint, il ne change pas quand on tourne le couteau (Roblox ne sait pas le faire avec ces cartes).
- Le manche est presque caché par la main en jeu. On voit le crayon de DOODLE surtout à l'inspection, dans les menus et sur l'icône.
- Les 6 pièces `Reflet_*` n'ont pas d'UV, comme dans le Classic : ne pas y poser la texture. Le jeu les laisse invisibles.
