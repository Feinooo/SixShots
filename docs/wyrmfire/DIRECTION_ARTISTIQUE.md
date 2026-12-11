# Skin « WYRMFIRE » — le 10e et dernier revolver du LOADOUT (2026-12-11)

Direction artistique commune au modèle du Sheriff, à la tête du finisher, aux sons et aux effets. Choix du user :
thème **dragon / inferno**, skin **haut de gamme complet** (modèle, animations, sons, série de kills et finisher à
lui), **revolver seul** (pas de couteau : il garde le couteau de base). Le reste est choisi par le pilote.

## 0. Règle d'or du user : le bundle de Noël reste AU-DESSUS

Le user l'a dit clairement : **le bundle HOLLYQUILL doit rester le plus beau et le plus rare de tous**, et on ne
recopie rien de lui. WYRMFIRE est donc :

- un skin **MYTHIC** (la rareté par le prix, sous « EXCLUSIVE ») ; revolver seul, pas de bundle ;
- **sans aucun de ses motifs ni de ses mécaniques** : pas de crête ou de rangée de piquants qui se dresse, pas de
  rangée de lumières qui compte les balles, pas d'arme qui roule sur elle-même à la sortie, pas de frisson / « on
  s'ébroue », pas de barillet qu'on fait tourner au pouce à l'inspection, pas de spirale montante au finisher, pas
  de boule qui éclate, pas de paillettes ni de neige.
- Pas non plus de ce qu'ont les autres skins premium : pas d'ailes (Gaia), pas d'écran (RGX), pas de réservoir (Water
  Gun), pas de cristaux.

## 1. L'idée en une phrase

Un revolver **forgé dans un dragon** : carcasse et barillet en **écailles d'obsidienne** fendues de **lave**, le canon
est le **cou** du dragon et se termine par sa **tête** (la balle sort de sa **gueule**), la crosse est gainée de **cuir
de dragon** et se finit en **griffe de bronze** qui serre une **braise**. Il **chauffe** quand on tire, ses **yeux
s'allument** avec la série de kills, sa **mâchoire claque** à chaque tir et il **crache le feu**.

Nom : **WYRMFIRE** (wyrm = vieux mot pour dragon ; fire = feu). Rareté MYTHIC.
Il doit avoir l'air d'une relique de dragon, pas d'un jouet : matières crédibles, lisible en jeu, silhouette forte.

## 2. Palette (sRGB 0-255 ; à ajuster en jeu, la lumière du jeu est très vive)

| Rôle | Couleur | Matière |
|---|---|---|
| Écailles d'obsidienne (carcasse, cou, barillet) | (92, 54, 46) → (118, 70, 56) sur le bord des écailles | presque pas métal (0,25-0,4), rugosité 0,42-0,5 ; reflet brun-rouge, PAS noir |
| Bronze ancien (cornes, griffe, bagues, bord des chambres, vis) | (206, 134, 58) | métal 1, rugosité 0,36-0,42 (pas miroir) |
| Os / ivoire (dents, bout des cornes) | (232, 214, 180) | non métal, rugosité 0,5 |
| Cuir de dragon (crosse) | (128, 30, 26) → (150, 40, 30) | non métal, rugosité 0,6-0,7, grain d'écailles fines |
| Acier bleui (âme du canon, face du barillet, chien, détente) | (88, 92, 104) | métal 0,8, rugosité 0,38 |
| Lave (fentes entre les écailles, gorge, braise de la griffe) | (255, 96, 16) → cœur (255, 196, 80) | **émissive** : carte d'émission dans l'atlas + pièces `Lave_*` que le jeu allume en Neon |
| Yeux | ambre (255, 150, 40) → blanc-jaune (255, 236, 170) en rage | le jeu les allume (Neon) |

Pièges Roblox déjà vérifiés : un métal sombre sort NOIR PUR (garder ≥ ~85/255 sur la composante principale) ; un
métal trop lisse (rugosité < 0,3) renvoie le ciel en blanc ; GRIDLOCK est très claire : préférer la saturation à la
luminosité. La lave doit se voir en plein jour : c'est elle qui fait le skin.

## 3. Motifs (originaux, aucun logo, aucun texte, pas la copie d'un skin d'un autre jeu)

- **Écailles** : plaques en recouvrement (comme des tuiles), plus grandes sur le dos de la carcasse, plus fines sur le
  cou ; fentes de lave entre certaines plaques (pas partout : la lave doit « respirer »).
- **Tête de dragon** au bout du canon : longue et basse (type serpent / crocodile), **jamais au-dessus de la ligne de
  mire**, deux **cornes** couchées vers l'arrière le long du canon, une **mâchoire inférieure** mobile, des dents
  d'ivoire, une **gorge de lave** visible quand la gueule s'ouvre, un **œil** de chaque côté.
- **Griffe** de bronze au bas de la crosse qui serre une **braise** ronde (lave).
- **Barillet « œuf de dragon »** : écailles en relief, fentes de lave, bord des chambres en bronze.

## 4. Univers sonore (sons faits maison, synthèse)

**Feu** (souffle qui gronde, crépitement de braises, « fwoomp » d'embrasement), **forge** (enclume, marteau sur métal
chaud, métal brûlant plongé dans l'eau = sifflement de vapeur), **pierre et os** (claquement de mâchoire, raclement
d'écailles), **le dragon** (grognement grave, souffle des naseaux, rugissement synthétisé), **tambours de guerre**
graves et **gong** pour la série. Gamme sombre et héroïque (ré mineur / phrygien). Jamais « jouet » ni « dessin
animé » : le tir reste une vraie détonation puissante, le feu est par-dessus.

## 5. Mécaniques et effets (codés en jeu par le pilote)

- **Mâchoire** : la gueule s'ouvre d'un coup et se referme à chaque tir (la balle sort de la gueule), elle claque deux
  fois dans une attente, elle s'ouvre lentement à l'inspection pour souffler de la fumée.
- **Chaleur** : chaque tir fait monter la lave (fentes, gorge, braise de la griffe) du rouge sombre au jaune-blanc ;
  elle refroidit doucement quand on ne tire plus ; à la recharge, le dragon **expire la chaleur** (jet de vapeur par
  la gueule) et la lave retombe au rouge sombre.
- **Yeux** : ils s'allument avec la série de kills de la vie (1 → 5) ; à 5 et plus, le dragon est **en rage** : yeux
  blanc-jaune, petites flammes qui lèchent la gueule en permanence, braises qui s'envolent.
- **Tir** : à la place de la flamme normale, un **jet de feu** sort de la gueule (flammes orange, braises, fumée
  sombre), plus une traînée de balle orange.
- **Série 1 → 5** : enclume, puis tambours, puis rugissement ; au 5e kill, le palier spécial **« WYRM'S MAW »**.
- **Finisher normal « INCINÉRATION »** (2,6 s) : la victime s'embrase depuis l'impact, le feu court sur tout le corps,
  qui devient une **statue de charbon fendue de lave**, se fige un instant, puis **s'effondre en cendres** pendant que
  les braises s'envolent.
- **Palier « WYRM'S MAW »** (5 kills et plus, 3,6 s) : le sol se fend en cercle de lave sous la victime, une **tête
  de dragon de feu géante** (mesh dédié) surgit du sol gueule ouverte, se dresse, **referme ses mâchoires sur la
  victime** (CHOMP), puis éclate en **colonne de feu** ; il reste un cercle de sol brûlé et une pluie de cendres.
