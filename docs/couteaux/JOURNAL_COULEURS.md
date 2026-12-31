# JOURNAL : les 12 couleurs à 10 Robux des couteaux (agent COULEURS DES COUTEAUX)

Dossiers : `blender/couteaux/couleurs/` (cartes, scripts, planches) et `docs/couteaux/couleurs/` (json, contrat, tableau). Rien d'autre n'est touché.

## OÙ J'EN SUIS

- [x] Lectures (contrat, palettes, DA, journaux, scripts de peinture, modules d'effets, CouleursSkins)
- [x] 18 idées sur papier, 12 gardées : `couleurs/IDEES.md`
- [x] **WINGBEAT LIVRÉ** : Morpho, Luna Moth, Glasswing, Peacock (cartes, json, ANCRES, planche, teintes vérifiées)
- [x] **BIG CATCH LIVRÉ** : Fire Tiger, Bobber, Bluegill, Rainbow Trout (cartes, json, ANCRES, planche, teintes vérifiées)
- [ ] LAST TRAIN : Golden Spike, Snowplow, Turquoise, Night Owl (relire son journal et ses cartes avant)

## Notes de travail

- `Monarch/peindre.py` = copie paramétrée du script d'origine ; `verif` : la palette « base » redonne les 5 cartes (écart moyen < 0,001 sur 255).
- Leçon du pilote (réglée en jeu sur LAST TRAIN) : les pièces Neon des finishers sont très éclaircies par Roblox. Arêtes et traits : 200 au plus sur la voie
  la plus forte, les deux autres nettement plus bas. Repères du finisher LAST TRAIN : ORANGE 200,90,20 ; BRAISE 200,54,15 ; AMBRE 200,118,44.
- LAST TRAIN : modèle, textures, gestes et finisher DÉFINITIFS (message du pilote).

## Relancer (dossier `blender/couteaux/couleurs/`)

1. `python -I -B <Couteau>/peindre.py [verif | couleurs...]` : cartes 1024 (`verif` = la palette d'origine redonne bien les cartes d'origine)
2. `blender -b --factory-startup -P rendre.py -- <Couteau> [base | couleurs...] [vues=...]` : rendus EEVEE dans `_cache/rendus/`
3. `python -I -B assembler.py` (json, COULEURS.md, contrôles), `ancres.py` (ANCRES.lua), `teintes.py` (X.teinte en Python), `planche.py <Couteau>` ou `generale`

## WINGBEAT : les tours

- Tour 1 : Morpho = la base repeinte en bleu, lame « juste colorée » ; Glasswing : cuivre en plastique saumon, verre blanc ; Luna Moth trop pâle sur GRIDLOCK ;
  Peacock : plat de lame marron.
- Tour 2 : Morpho : bandes turquoise qui virent, lame bleuie à la flamme (violet, bleu, paille, acier nu à la pointe) ; verre plus foncé, reflets en biais, arête
  polie ; vert plus dense ; acier gris pour Peacock.
- Tour 3 : violet du Morpho réduit ; cuivre trop orange, puis trop rouge.
- Tour 4 : cuivre désaturé et plus contrasté ; ocelles : le reflet blanc centré faisait un oeil humain -> points clairs du vrai papillon ; Luna Moth : croissant net.
- Peacock : les écailles du finisher sont BLEUES (rôle « second »), pas rouges : une poudre rouge sur une victime ressemblerait à du sang.

## BIG CATCH : les tours

- Avant de peindre : Spoon (cuivre) remplacé par Rainbow Trout (voir IDEES.md). Tout le poisson se voit au repos : c'est le dessin du flanc qui compte.
- Tour 1 : rayures du Fire Tiger perdues dans les écailles ; gravure ROUGE sur la lame du Bobber (du sang ?) ; barres du Bluegill illisibles ; bande rose de la
  truite cachée du côté du poing, points cerclés = boutons.
- Tour 2 : 5 rayures larges jusqu'au ventre, filets d'écailles plus clairs ; gravure bleu nuit ; barres nettes ; bande rose remontée vers le ventre et élargie, poivre fin.
- Tour 3 : gravure de la truite passée du rose au prune ; Bluegill éclairci (il était plus sombre que la base).
- Le relief des 7 points de la base reste dans la carte normale commune : à peine visible sous les écailles, repris en poivre noir sur la truite.

## Retours du pilote (en jeu) et icônes

- WINGBEAT jugé en jeu : très réussi, aucune retouche. Sur Peacock, les croissants d'air ROUGES en travers de la victime faisaient penser à un coup de lame :
  repère { 235, 132, 40, "clair" } ajouté (déjà dans src). RÈGLE : jamais de rouge vif translucide, de poudre ni de trait rouge SUR la victime.
  -> la ligne du Bobber est blanche à bord BLEU NUIT (elle avait un bord rouge), bords du Fire Tiger et de la truite passés au vert et au violet.
- Icônes de produit 512 x 512 : `icones.py` -> `icones/<id>.png` (vue « icone » de rendre.py). 8 faites et regardées.
- Faute corrigée : un `import *` a fait écrire ma planche de contrôle à la place de `blender/couleurs/_cache/icones_planche.png` (cache, hors git). Refaite avec
  `blender/couleurs/icones_produits.py` à partir des 72 icônes, intactes. Rien d'autre touché hors de mes dossiers.

## LAST TRAIN LIVRÉ (en ligne, jugé en match par le pilote : rien à changer)

- `LastTrain/peindre.py verif` : écart 1 au plus avec les cartes de la base. 4 cartes couleur, 2 cartes métal (Snowplow, Turquoise).
- Tour 1 : la gravure du Golden Spike brouillait les barreaux ; le feu sarcelle de Turquoise se fondait dans la pierre ; la neige du Snowplow ne se voyait pas ; les
  plumes du Night Owl ressemblaient à des flèches et sa lame était trop violette.
- Tour 2 : barreaux unis d'une autre matière sur les quatre ; feu VERT pour Turquoise ; bonnet de neige sur la cheminée ; vraies plumes, pupilles plus grandes.
- Tour 3 : flocons espacés (ils se chevauchaient) ; le voile de givre gardait des creux à métal 0,83, sous le garde-fou de 0,86 : métal remonté.
- Le foyer a ses rôles dans `lumieres` ; vapeur, fumée et volume aussi (rôles libres, voir CONTRAT.md).

## Glasswing, deux retouches après le jeu

1. La gravure brun-rouge pouvait faire penser à du sang séché, le cadre à du cuir : gravure bleue, cadre cuivre rose poli, verre plus clair, écailles du finisher bleues.
2. Au soleil de GRIDLOCK la lame sortait blanche et la gravure pâle : acier de la base (plat, biseau, talon), gravure 40,104,140 à bord 30,50,66, vis et anneau grisés.
   LEÇON : le jeu éclaircit beaucoup au soleil. Un trait clair sur un acier clair disparaît ; il faut un trait SOMBRE et saturé.
La carte métal n'a jamais changé.

## BIG CATCH, l'acier repris avec la base

- L'agent du modèle a repris l'acier (reflets peints en gris, sillons 1,6 fois plus larges, anneau plus sombre en bas, bavette courte, piton retiré).
- `BigCatch/reporter.py` recopie cet acier dans `BigCatch/peindre.py` en y remettant les crochets de couleur. Si la base bouge encore : `reporter.py`, `peindre.py verif`,
  `peindre.py`, `rendre.py`, `icones.py`, `planche.py`, `assembler.py`.
- Palettes : gravure des écailles teintée et sombre (vert, bleu nuit, bleu, prune) ; lame du Bluegill moins bleue ; six rayures vert charbon sur celle du Fire Tiger ; blanc du
  Bobber et ventre de la truite baissés (ils grillaient sur GRIDLOCK).
- Cartes vérifiées sur la base de 07:06 puis de 07:17 (écart 1 au plus sur les quatre cartes ; entre les deux, seule la forme avait changé) : BIG CATCH RELIVRÉ.
