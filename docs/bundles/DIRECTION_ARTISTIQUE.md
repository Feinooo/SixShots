# Direction artistique : les 3 BUNDLES (Sheriffs assortis aux couteaux)

Écrite le 2027-01-01, avant toute modélisation. Demande du user : « je veux des skin qui colle parfaitement au skin de couteau donc ca fais 3 bundle ».

Un **bundle** = le couteau (déjà fait, `blender/couteaux/`) + un **Sheriff** neuf du même univers, du même nom et de la même rareté.

| Bundle | id du Sheriff | Rareté | Le Sheriff en une phrase | Ce qu'on reconnaît en une demi-seconde |
|---|---|---|---|---|
| **WINGBEAT** | `Wingbeat` | LEGENDARY | Un revolver dont le canon est une lame en feuille, tenue entre deux ailes de monarque qui battent à chaque tir. | Deux ailes orange cernées de noir, de chaque côté du canon |
| **BIG CATCH** | `BigCatch` | EPIC | Un leurre de pêche de collection, verni et lourd, qui a mordu un canon d'acier et refuse de le lâcher. | Un poisson peint, la gueule ouverte sur le canon |
| **LAST TRAIN** | `LastTrain` | MYTHIC | La dernière locomotive à vapeur, devenue revolver : le canon est la chaudière, le foyer est dans votre main. | Une cheminée de laiton, des roues rouges, un foyer qui rougeoie |

**La règle qui commande tout** : posés côte à côte, le couteau et le Sheriff doivent avoir l'air sortis du même atelier, le même jour, des mêmes
mains. Mêmes matières, mêmes teintes au chiffre près, mêmes vis, mêmes gravures, même façon de bouger, mêmes sons. On ne « s'inspire » pas
du couteau : on **reprend ses pièces** (les scripts `formes_*` et `peindre_*` sont là pour ça) et on les monte en revolver.

---

## 0. À lire par tout le monde

### 0.1 Ce que le joueur voit vraiment

- L'arme est petite, en bas à droite de l'écran, vue **de derrière, d'un peu au-dessus et du côté GAUCHE** (+X dans Blender). Exemples à la bonne taille :
  `blender/pirate/sheriff/rendus/vue_jeu.png`, `blender/moustique/sheriff/rendus/vue_jeu.png`.
- On voit, dans l'ordre : le **dos de la carcasse** et le **chien**, le **flanc gauche** et le **barillet**, le **dessus et la gauche du canon**. La
  **crosse est cachée par le bras**. L'effort va là. La crosse, le flanc droit et la bouche se voient à l'inspection, chez les autres et en vitrine :
  même soin, mais aucune idée forte ne doit vivre seulement là.
- Un contour cartoon noir entoure l'arme : un détail plus fin que 3,5 mm disparaît, un creux de silhouette se lit très bien.
- 1 m du modèle = 8,75 studs dans la main. 1 mm = environ 1 pixel et demi à 1080p, au mieux.
- En visée (ADS), l'œil est pile derrière `Marqueur_Visee`. **Rien, jamais, ne dépasse la ligne de mire** en visée, même au tir.

### 0.2 Ce qui rend une arme du jeu belle ou ratée (vu en jeu, pas théorique)

- **Métal sombre = noir pur** en jeu. Base ≥ 85 ou métal ≤ 0,85.
- **Grande surface de rugosité < 0,32 = ciel blanc.** Peintures satinées ou mates (0,43 à 0,90).
- **GRIDLOCK (plein soleil, sol presque blanc) délave l'acier clair** : il devient de la porcelaine. Plat d'acier vers 122-158 sur 255, gravure vers
  60-67 et sillons larges, biseaux seuls vers 214-220 et polis (0,33).
- **PORT CARGO (hangar bleu)** : l'orange tourne au rouge sombre, le noir se perd. Il faut du CLAIR contre du FONCÉ.
- Le néon du jeu pousse l'orange au jaune citron : pour un orange, une matière normale avec la carte émissive.
- Deux pièces voisines s'enfoncent l'une dans l'autre d'au moins 1,5 mm, ou sont soudées (sinon : points noirs du contour).
- **Le piège du bibelot** : un objet rigolo collé sur un pistolet. Ici, la forme d'abord **revolver** (on voit un canon, un barillet, un chien, un pontet,
  une crosse au premier regard), puis l'univers. Lourd, précis, coûteux. Jamais jouet, jamais mascotte.

### 0.3 Hiérarchie des raretés

EPIC plus simple que LEGENDARY, lui-même plus simple que MYTHIC. Le HOLLYQUILL reste le plus haut du jeu. Finisher spécial « 5 kills et plus » :
**LAST TRAIN seulement**. Aucun avantage en jeu : mêmes durées, mêmes délais, même recul, mêmes contours que les autres Sheriffs.

### 0.4 Interdits absolus

- **Rien ne pend** (ni chaîne, ni ligne, ni hameçon, ni breloque, ni cloche qui se balance).
- L'arme ne quitte **jamais** la main (main droite seule à l'inspection).
- Ni sang, ni chair, ni blessure ; rien ne se plante dans un corps ; le train n'écrase personne ; ni alcool, ni tabac, ni cartes, ni dés.
- Aucun nom, logo, personnage ou son d'une marque ou d'un autre jeu.

### 0.5 Vocabulaire des gestes

Les modules de Sheriff bougent des pièces autour de pivots lus sur des repères (`Marqueur_Axe...`). Les angles ci-dessous sont en degrés, 0 = la pose
modélisée. **Série** = kills d'affilée sans mourir (0 à 5 et plus).

---

## 1. WINGBEAT (LEGENDARY)

### 1.1 La reprise du couteau

Le couteau : une lame en feuille, gravée d'une nervure, qui sort de deux ailes de monarque ; deux vis dorées ; du jade caché dans les ailes.
Le Sheriff est **le même objet, une taille au-dessus** : la lame devient le canon, les deux manches deviennent les deux ailes qui l'encadrent.

### 1.2 Silhouette et pièces

- **Canon-lame** (`Corps_Canon`) : un vrai canon rond d'acier, mais dont la partie libre (de Y -0,190 à la bouche, 45 mm) s'élargit en **feuille** vue de
  côté (22 mm de haut au collier, 30 mm au ventre vers Y -0,207, puis se resserre vers la bouche, 20 mm), 14 mm d'épaisseur, chants en biseaux polis.
  Gravure du couteau : nervure centrale et 4 paires de nervures courbes. Bouche percée (Ø 9 mm), cerclée d'or. Collier d'or à la sortie des ailes,
  comme au talon de la lame. Le guidon est la pointe haute de la feuille : une fine lame dont le sommet est à la hauteur de visée.
- **Les deux ailes** (`Voilure_G_1`, `Voilure_G_2`, `Voilure_D_1`, `Voilure_D_2`) : chaque aile reprend le contour exact du manche du couteau (`AILE` dans
  `formes_monarch.py`, deux lobes et leur creux), réduit à **150 mm de long et 40 mm de haut** : extrémité étroite vers la bouche (Y ≈ -0,205), fin du second
  lobe contre la carcasse (Y ≈ -0,056). Elle est coupée au creux en **deux pièces** : 1 = l'aile avant (le grand lobe), 2 = l'aile arrière, qui passe de 4 mm
  sous la première. Ainsi elles battent avec un léger retard l'une sur l'autre, comme un vrai papillon.
  - Charnière : une seule droite par flanc, le long de l'arête haute du canon (X = ±0,0105 ; Z ≈ 0,073), presque parallèle à Y.
  - 0° = plaquée contre le flanc du canon (fermée). 90° = à l'horizontale. 165° = relevée au-dessus du canon, comme un papillon au repos.
  - Face du dehors : panneaux orange creusés, cadre et nervures de laque noire, **une rangée de gros points blancs** (Ø 4,5 à 5 mm, 6 ou 7 par aile) dans le
    bord festonné. Face du dedans : **jade** aux points d'or.
  - Épaisseur 3 à 3,5 mm. Les vis du couteau (tête ronde fendue, or, Ø 8 mm) servent de pivots, à chaque bout de charnière.
- **Carcasse-thorax** (`Corps_Carcasse`) : laque noire profonde, galbée, avec les micro-écailles du couteau, **points blancs** disposés en symétrie comme sur
  un vrai monarque. Au dos, face au joueur : deux **cellules orange** en miroir de part et d'autre du chien. De dos, on lit déjà un papillon. Un filet d'or fin
  suit la fenêtre du barillet.
- **Hausse** : deux courtes **antennes** à bout renflé, en V, dont le creux est le cran de mire. Elles ne montent pas plus haut que Z 0,101.
- **Barillet-chrysalide** (`Barillet`) : émail **jade** (celui du couteau), six facettes douces au lieu de cannelures, un **anneau d'or bordé de noir** au tiers
  arrière, comme une vraie chrysalide de monarque, et **six points d'or** (`Barillet_Point_1..6`, un par chambre, unis) qui s'éteignent quand la balle est
  partie. C'est le jade du couteau qu'on ne voyait qu'en le faisant tourner : ici, c'est le trésor au milieu de l'arme.
- **Chien** (`Chien`) : laque noire, crête d'or **enroulée en spirale**, comme la trompe d'un papillon. Détente d'acier, pontet de laque noire à filet d'or.
- **Crosse** (`Corps_Crosse`) : une **aile repliée** : deux plaquettes orange et noir, rangée de points blancs le long du dos, tranche de **jade** entre les deux,
  deux vis d'or. Léger creux entre les deux lobes : c'est le repose-doigt.

### 1.3 Matières (chiffres du couteau, `peindre_monarch.py` : à reprendre tels quels)

| Zone | RVB | Matière |
|---|---|---|
| Panneaux d'aile | bord 222,82,2 ; cœur 235,138,14 ; ombre 150,44,2 | non métal, 0,56 à 0,62 ; émissif au cœur |
| Laque noire | 13,12,14, micro-écailles | non métal, 0,43 à 0,48 |
| Points blancs | 236,232,222 | non métal, 0,55 |
| Jade | 42,166,124 ; clair 118,218,176 ; creux 18,104,80 | non métal, 0,40 à 0,45 |
| Or | 216,166,72 | métal 1, 0,36 |
| Acier du canon | 130,137,148 à 150,157,168 ; gravure 60,65,76 ; biseau 214,219,227 | métal 1, 0,39 à 0,47 ; 0,33 |

Carte **émissive** : le cœur des cellules orange (ailes, dos de la carcasse, crosse), force réglée par le jeu selon la série.

### 1.4 Ce qui vit

- **Repos** : ailes à 26°, entrouvertes comme un toit. Une respiration (±2,5° en 3,2 s), l'aile arrière 0,12 s derrière l'aile avant.
- **Chaque tir = un battement** : 26° à 78° en 0,05 s, retour en 0,24 s avec un petit dépassement. En visée : 26° à 52° seulement.
- **Série** : l'ouverture au repos grandit : 26, 32, 38, 46, 54, **66°** à 5 et plus (en visée : 40° au plus), et la lueur ambrée des cellules monte (force 0, 0,15,
  0,3, 0,5, 0,7, 1). Au kill : un grand battement ample et six ou huit écailles orange qui s'envolent (0,4 s).
- **Éclat du tir** : une gerbe courte en forme de deux ailes ouvertes, orange et crème, 0,09 s ; plus petite en visée.
- **Traînée de la balle** : fine, orange vers ambre.

### 1.5 Gestes (secondes)

| Geste | Durée | Déroulé |
|---|---|---|
| **Sortie** | 0,85 | 0,00 l'arme monte, ailes plaquées (0°) ; 0,16 et 0,28 deux petits battements (18°, 30°) ; **0,40 calée : les ailes s'ouvrent d'un coup à 95°, CLAC** ; 0,47 à 0,62 elles reviennent au repos ; 0,588 chien armé |
| **Recharge** | 2,00 | 0,10 les ailes se lèvent (70°) et le barillet de jade bascule à gauche ; 0,36 à 0,60 les douilles tombent ; 0,80 à 1,30 six cartouches, une toutes les 0,10 s, un point d'or se rallume à chacune ; **1,36 le barillet se referme, clac** ; 1,40 à 1,60 un battement lent ; 1,80 chien armé |
| **Inspection** | 4,60 | 0,00 à 0,40 on lève l'arme, flanc gauche vers soi ; 0,55 à 1,05 les ailes montent à **165°** : elles se ferment au-dessus du canon, on ne voit plus que du jade et de l'or ; 1,05 à 1,55 silence, elles frémissent deux fois (1,20 ; 1,38) ; **1,60 elles s'ouvrent d'un coup à 90°** : le monarque entier ; 1,60 à 2,50 on penche l'arme pour le voir de dessus, deux battements lents (1,95 ; 2,35) ; 2,60 à 3,20 un tour complet autour de l'index ; 3,20 dans la paume ; 3,40 à 3,80 on montre l'autre flanc, le barillet fait un tour cranté ; **4,00 les ailes se plaquent, clac feutré**, puis s'entrouvrent au repos ; 4,30 calée |
| **Attente A, « la visite »** | 2,40 | un petit monarque (celui du finisher du couteau) arrive à 0,30, tourne une fois et se pose sur le guidon à 0,95 ; les ailes de l'arme lui répondent (1,20) ; il bat des ailes une fois (1,45) ; il s'en va à 1,70 ; fini à 2,20 |
| **Attente B, « au soleil »** | 2,20 | les ailes s'ouvrent lentement à 84° (0,20 à 0,90), prennent la lumière, l'arme roule de 14° et revient, les ailes se reposent (1,50 à 1,90) |

### 1.6 Finisher : METAMORPHOSIS (2,80 s, un seul)

**La victime est la chenille. L'arme lui donne des ailes, et elle ne sait pas s'en servir.**

| Temps | Déroulé |
|---|---|
| 0,00 à 0,25 | La victime se fige, debout, à peine penchée en arrière |
| 0,08 à 0,50 | Des **fils de soie** de lumière crème montent des pieds en spirale serrée |
| **0,30, 0,42, 0,54** | La **chrysalide** se ferme en trois coups de 60°, comme le barillet : trois coques d'émail jade montent et se verrouillent, CLAC, CLAC, CLAC. Anneau d'or bordé de noir aux deux tiers de la hauteur. 2,6 studs de large, 6,6 de haut |
| 0,54 à 1,05 | **Silence.** Elle luit doucement de l'intérieur. À 0,80 et 0,92 on entend toquer de dedans, « toc toc », et la coque tremble |
| **1,05** | Elle se fend le long de l'anneau. Les coques s'écartent et tombent en poussière de jade (finie à 1,60) |
| 1,05 à 1,40 | La victime est là, entière, **deux grandes ailes de monarque repliées dans le dos** ; elles se déplient, **FLAP** à 1,38 : 7 studs d'envergure |
| 1,40 à 1,75 | Elle regarde son aile gauche, puis son aile droite |
| 1,75 à 2,30 | Deux battements maladroits (elle monte de 1,5 stud, retombe de 0,5, bras qui s'agitent), puis **un troisième, énorme** à 2,12 |
| 2,12 à 2,40 | Elle file vers le ciel (12 studs) |
| **2,40** | `eclat` : elle se change en écailles de lumière orange |
| 2,40 à 2,80 | Les écailles planent et s'éteignent |

- Plafond : la montée s'arrête 1 stud dessous, l'éclat se fait là. Sous 8 studs de libre : elle monte d'1 stud et se change en écailles.
- Mur : l'envergure se réduit à la place libre (4 studs au moins), ailes face au tueur.
- Ce qui la sépare du reste : BUTTERFLY EFFECT (le couteau) est un petit papillon et un coup de vent ; le lotus du Dawnlotus est une fleur et une carpe de
  lumière ; THE QUEEN est un insecte géant qui attaque. **Ici aucun animal : c'est la victime qui s'envole.**

### 1.7 Sons (préfixe `SW_`)

Même famille que `MN_*` (`audio/couteaux/`) : claquement clair d'ouverture (2,6 et 5,1 kHz, 60 ms), clac feutré de fermeture (900 Hz, 40 ms), froissement d'aile
(bruit 2 à 5 kHz), notes de lame de bois et de verre (ré, mi, fa dièse, la, si).

---

## 2. BIG CATCH (EPIC)

### 2.1 La reprise du couteau

Le couteau : un leurre peint à la main (écailles argent et vertes, points rouges, œil d'ambre, nageoires orange), un anneau d'acier à cœur d'or, une griffe
d'acier gravée d'écailles. Le Sheriff est **le grand frère du même coffret** : le même leurre, en long, qui a mordu un canon gravé des mêmes écailles.

### 2.2 Silhouette et pièces

Une seule grande courbe, celle d'un **poisson qui saute** : la gueule au bout du canon, le dos qui court jusqu'au chien, la queue qui descend dans la crosse.

- **Corps** (`Corps_Poisson`) : le leurre enveloppe le canon de Y -0,200 à -0,052 : ventru (38 mm de haut, 29 mm de large vers Y -0,135), effilé vers la gueule,
  resserré contre la carcasse. Section ovale, haute, lisse : c'est du bois tourné et verni, pas un poisson réaliste. Les points rouges cerclés de crème
  (5, Ø 6,5 mm) courent sur chaque flanc.
- **Tête** : gueule ouverte vers l'avant, **lèvres rouges** épaisses (comme un leurre « popper »), intérieur crème et rouge, ouïe en relief. **Œil d'ambre** bombé
  (`Oeil_G`, `Oeil_D`, Ø 11 mm, vers Y -0,178, Z 0,068), cerclé d'or, pupille noire à reflet.
- **Mâchoire** (`Machoire`) : la mâchoire du bas, articulée sous l'œil (`Marqueur_AxeMachoire`, axe X, vers Y -0,172, Z 0,050). 0° = serrée sur le canon ; 18° = ouverte.
- **Canon d'acier** (`Corps_Canon`) : sort de la gueule sur 35 mm, Ø 17 mm, **gravé des écailles de la lame**, couronne polie, bouche percée. Une bande
  d'acier étroite court sur le dos du poisson et porte la visée.
- **Visée** : guidon = petite nageoire dorsale orange au bord crème (sur la bande d'acier, juste derrière la gueule) ; hausse = cran net taillé dans l'acier.
- **Nageoires** (`Nageoire_G`, `Nageoire_D`) : deux pectorales orange, nervurées, bord crème et filet noir, 34 mm de long, plantées vers Y -0,085, Z 0,046,
  rabattues vers l'arrière. Axe `Marqueur_AxeNageoire_G/_D`. 0° = le long du corps ; 55° = déployées. On les voit de derrière.
- **Carcasse** (`Corps_Carcasse`) : le dos du poisson continue : vert très sombre au-dessus, écailles sur les flancs, rousseur orange au bas, et un **fil d'or** serré en
  ligature aux deux jointures (devant le barillet, en haut de la crosse), comme sur le couteau. Au dos, face au joueur : écailles vertes, petite nageoire de
  part et d'autre du chien.
- **Barillet-moulinet** (`Barillet`) : acier gravé d'écailles comme la lame, deux joues polies, une gorge d'or au milieu : un moulinet de collection.
- **Pontet = l'anneau du couteau** (dans `Corps_Carcasse`) : un **anneau rond et plein**, acier épais (6 mm), doublé d'or à l'intérieur. Détente d'acier courbe, sans
  ardillon ni pointe.
- **Chien** (`Chien`) : acier, crête en éventail, comme une petite nageoire caudale.
- **Crosse** (`Corps_Crosse`) : le corps s'affine, vert sombre et écailles, ligature de fil d'or sur 20 mm, puis la **queue** s'ouvre en éventail au talon, orange à
  nervures, bord crème et noir (12 mm de débord au plus, arrondie, rien de coupant).

### 2.3 Matières (chiffres du couteau, `peindre_bigcatch.py`)

| Zone | RVB | Matière |
|---|---|---|
| Écailles argent / vertes | 146,168,138 à 203,214,184 / 46,98,48 à 106,172,78, filet 24,46,30 | métal 0,55 à 0,75, 0,40 ; une sur deux penchée de +12°, l'autre de -12° (carte de normales) |
| Dos | 34,66,38 vers 16,34,22 | non métal, 0,45 |
| Ventre, liserés | 232,218,184 | non métal, 0,45 |
| Rouge (points, lèvres) | 196,38,26 ; clair 236,92,60 | non métal, 0,45 |
| Nageoires, queue | 222,92,24 ; creux 84,24,12 ; clair 240,140,60 | non métal, 0,55 |
| Or, fil | 210,162,82 ; creux 126,88,38 | métal 1, 0,36 |
| Acier | plat 122,129,142 ; écailles gravées 60,65,76 larges ; biseau 214,219,227 | métal 1, 0,39 à 0,47 ; 0,33 |
| Œil | iris 244,196,66 vers 206,116,22 ; pupille 10,10,12 | 0,34 |

Vernis épais, coups de pinceau visibles sur les points, peinture usée jusqu'au laiton sur les arêtes les plus exposées. Pas de carte émissive.

### 2.4 Ce qui vit

- **Chaque tir** : la mâchoire claque (0 à 18° en 0,03 s, refermée à 0,12), les nageoires se plaquent puis se rouvrent.
- **Repos** : nageoires à 20°, petite ondulation (±3° en 2,6 s). Les yeux suivent le mouvement de la souris de quelques degrés.
- **Série** : pas d'état lumineux. Au kill, il mâche deux fois et frétille des nageoires (0,35 s) ; à partir de 3 kills, les nageoires restent un peu plus ouvertes (34°).
- **Éclat du tir** : gerbe claire, avec quatre ou cinq gouttes rondes (0,12 s). **Traînée** : vert d'eau pâle, fine.

### 2.5 Gestes (secondes)

| Geste | Durée | Déroulé |
|---|---|---|
| **Sortie** | 0,85 | 0,00 l'arme monte par le bas, elle frétille de ±9° (trois oscillations qui s'amortissent) ; **0,40 calée, la mâchoire claque** ; les nageoires s'ouvrent à 0,46 ; 0,588 chien armé |
| **Recharge** | 2,00 | 0,10 le barillet bascule, la gueule s'ouvre ; 0,36 à 0,60 douilles ; 0,80 à 1,30 six cartouches, un **clic de moulinet** chacune ; **1,36 tout se referme ensemble**, mâchoire comprise ; 1,45 à 1,70 le barillet file de deux crans, moulinet ; 1,80 chien armé |
| **Inspection** | 4,40 | 0,00 à 0,40 on lève ; 0,45 à 1,60 **il nage** dans la main : trois ondulations de tout le poignet, nageoires qui rament, écailles qui s'allument tour à tour ; 1,80 on le regarde dans les yeux (bouche vers le joueur, de trois quarts, jamais pile dans l'axe), **il mord dans le vide : clac, clac** (2,05 ; 2,25) ; 2,45 à 3,10 un tour autour de l'index par l'anneau du pontet ; 3,10 arrêt net ; 3,25 à 3,75 le barillet tourne en moulinet et ralentit ; 4,05 calée |
| **Attente A, « la bulle »** | 2,00 | il ouvre la gueule (0,30), une bulle de la taille d'une bille en sort, monte de 20 cm et éclate (0,95, « ploc ») ; il cligne des nageoires |
| **Attente B, « le sursaut »** | 1,60 | rien, puis un sursaut de poisson : trois secousses de ±5° en 0,30 s ; il se calme |

### 2.6 Finisher : GULP (2,00 s, un seul)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,25 | La victime se fige. Un **rond d'eau** de 7 studs s'ouvre au sol à côté d'elle, à peine bombé, trois cercles qui s'élargissent |
| 0,15 à 0,45 | L'**ombre** d'un grand poisson passe sous la surface |
| **0,45** | Le **leurre géant** (9 studs, le même, peint pareil, mâchoire articulée) jaillit du rond, gueule grande ouverte |
| **0,70** | Il **gobe** la victime tout entière, d'un coup : CLAC de bois. `eclat` |
| 0,70 à 1,10 | Il finit sa courbe au-dessus du sol. Une bosse gigote dans son ventre, deux fois |
| **1,10** | Il plonge dans un second rond d'eau, queue en l'air : PLOC, couronne de gouttes |
| 1,10 à 2,00 | Les cercles s'élargissent. Une bulle remonte (1,50), éclate (1,70) : un petit rot. Tout s'efface |

- La courbe passe toujours **en travers** de la vue du tueur. Elle se choisit dans la direction la plus libre ; taille et hauteur réduites au plafond (le sommet de la
  courbe reste 1 stud dessous), 5 studs de long au moins. Tout bouché : il sort et replonge dans le même rond, à la verticale.
- L'eau : peu, claire, ronde (120,205,165 et 200,235,215), jamais une vague. Le poisson est un **objet de bois verni**, pas un animal : pas de dents, pas de chair.
- Ce qui le sépare du reste : REELED IN tire la victime vers le ciel ; le Kraken tire vers le bas avec des bras ; la carpe du Dawnlotus est une lumière.

### 2.7 Sons (préfixe `SB_`)

Même famille que `BC_*` : clic de moulinet (8 ms de bruit à 3 kHz et un petit bois à 700 Hz), arrêt sec, goutte, « ploc ». En plus : le claquement de bois verni de la
mâchoire, et sous chaque tir un « **pop** » creux et rond de leurre de surface (180 à 420 Hz, 45 ms) : c'est sa signature.

---

## 3. LAST TRAIN (MYTHIC)

### 3.1 La reprise du couteau

Le couteau : un Bowie forgé avec les pièces de la dernière locomotive. Le Sheriff est **la locomotive elle-même**. Mêmes roues, même cheminée, même foyer à
barreaux, même plaque « N° 5 », même fonte graphite, même laiton.

### 3.2 Silhouette et pièces

- **Chaudière** (`Corps_Canon`) : cylindre de fonte graphite (Ø 30 mm, axe Z 0,060) de Y -0,055 à -0,203, **quatre bandes de laiton** boulonnées. **Boîte à fumée**
  (Ø 35 mm) de -0,203 à -0,229 : porte ronde, charnières et couronne de boulons de laiton autour de la bouche percée (Ø 10 mm).
- **Plaque « N° 5 »** : lettres de laiton en relief cernées de noir, 14 mm de haut, sur les deux flancs de la chaudière, entre la 2e et la 3e bande. Les lettres du couteau.
- **Rail** : sur le dessus, un vrai profil de rail d'acier (5,5 mm de large, dessus poli) de la cabine à la cheminée. C'est le trait le plus brillant de l'arme.
- **Cheminée** (`Corps_Cheminee`) : laiton, évasée, celle du couteau (base Ø 12 mm, sommet Ø 22 mm), à Y -0,210, de la chaudière à Z 0,0925, intérieur
  noir de suie. Une lame d'acier fine sur son bord arrière fait le **guidon** (sommet à la hauteur de visée).
- **Dôme** de laiton bas à Y -0,135 (sommet sous Z 0,085), à cheval sur le rail.
- **Roues** : par flanc, **deux grandes roues rouges** à 5 rayons et bandage d'acier (`Roue_G_1`, `Roue_G_2` ; rayon 16,5 mm ; centres Y -0,089 et -0,127 ;
  Z 0,0345) et une petite roue porteuse (`Roue_G_3`, rayon 9 mm, Y -0,163, Z 0,027). Idem `Roue_D_*`. Épaisseur 5 mm, |X| de 15 à 20 mm.
- **Bielles** : d'accouplement (`Bielle_G`, `Bielle_D`, laiton, relie les deux grandes roues) ; motrice (`BielleAv_G`, `BielleAv_D`, acier, de la roue 2 à la
  coulisse) ; **coulisse** (`Coulisse_G`, `Coulisse_D`, tige d'acier qui va et vient dans le cylindre à vapeur, à l'avant, Y -0,163 à -0,195). Flancs décalés
  de 90° l'un par rapport à l'autre, comme en vrai. Rien ne dépasse |X| 27 mm.
- **Chasse-pierres** (dans `Corps_Canon`) : lames rouges en V sous la boîte à fumée, filet de laiton, pointe à Y -0,238 au plus.
- **Cabine** (`Corps_Carcasse`) : fonte rivetée, arêtes franches, filets de laiton, petit toit débordant dont la fente est le **cran de mire**. Derrière le barillet, sur
  chaque flanc, **la fenêtre du foyer du couteau** : arche cerclée de laiton, 5 barreaux (22 mm de large, 27 de haut). Au dos, face au joueur, de part et d'autre
  du chien : deux fentes en arche, hautes et étroites, avec barreaux.
- **Le feu** (`Lueur_Foyer_G`, `Lueur_Foyer_D`, `Lueur_Foyer_Dos`) : le fond derrière les barreaux, uni, teinté par le jeu.
- **Barillet** (`Barillet`) : « tout ce qui tourne est rouge » : émail rouge des roues dans six larges gorges, deux **bandages d'acier** poli aux bouts, un rivet de laiton
  entre les gorges. Il doit se lire comme une roue de la même machine.
- **Chien** (`Chien`) : un **levier de régulateur** : bras d'acier, poignée boule en laiton.
- **Détente** d'acier ; **pontet** : un rail plié (profil en I visible), acier.
- **Crosse** (`Corps_Crosse`) : le bois du manche du couteau (veines, rivets de laiton), talon en **tampon de wagon** rouge et acier.

### 3.3 Matières (chiffres du couteau, `peindre_lasttrain.py`)

| Zone | RVB | Matière |
|---|---|---|
| Fonte | 72,82,102 ; arêtes 146,156,174 ; creux 34,34,42 | métal 0,65, 0,55, grain de moulage |
| Laiton | 216,160,70 ; clair 242,204,124 ; creux 106,62,24 | métal 1, 0,34 à 0,38 |
| Rouge | 142,22,12 ; usé 184,60,38 ; creux 52,10,10 | non métal, 0,48 |
| Acier, bandages | 186,192,201 ; rail poli 214,219,227 | métal 1, 0,40 ; 0,33 |
| Bois | 88,48,30 ; clair 136,82,50 ; creux 42,22,16 | non métal, 0,60 |
| Suie | 30,28,30 | non métal, 0,80 |

Carte **émissive** : le reflet du feu sur la fonte et le laiton autour des fenêtres, force réglée par le jeu.

### 3.4 La série de kills (mêmes valeurs que le couteau)

| Série | Foyer | Roues au repos | Vapeur |
|---|---|---|---|
| 0 | 70,16,6 | arrêtées | aucune |
| 1 | 124,30,10 | 0,3 tour/s | une bouffée au kill |
| 2 | 168,46,12 | 0,6 | une bouffée |
| 3 | 204,70,16 | 1,0 | deux bouffées |
| 4 | 224,98,22 | 1,5 | deux bouffées |
| 5 et plus | 235,128,34, bat à chaque tour de roue | 2,2 | trois bouffées, puis une toute petite toutes les 2,5 s (jamais en visée) |

Au kill : coup de fouet des roues (3 tours/s pendant 0,4 s). À la mort : tout retombe en 1,2 s. La vapeur sort de la cheminée, vers le haut et la droite, s'arrête à 0,35 stud,
ne passe jamais à moins de 150 px du réticule, **jamais en visée**.

**Chaque tir** : un quart de tour de roues, les bielles travaillent, le foyer flambe d'un cran pendant 0,15 s, une petite bouffée (pas en visée).
**Éclat du tir** : gerbe de foyer, orange et crème, avec trois escarbilles. **Traînée** : orange sourd.

### 3.5 Gestes (secondes)

| Geste | Durée | Déroulé |
|---|---|---|
| **Sortie** | 0,85 | 0,00 l'arme monte, lourde ; roues lancées (un tour et demi) ; **0,40 calée : choc de fonte**, une bouffée ; les roues freinent et s'arrêtent à 0,66 ; 0,588 le levier s'arme |
| **Recharge** | 2,00 | on **charge la chaudière** : 0,10 le barillet bascule, le foyer baisse ; 0,36 à 0,60 les douilles tombent, fumantes ; 0,80 à 1,30 six cartouches = six pelletées, le foyer monte d'un cran à chacune ; **1,36 on referme, CLAC de fonte** ; 1,42 à 1,70 deux « tchouf », un tour de roues ; 1,80 levier armé |
| **Inspection** | 4,80 | 0,00 à 0,40 on lève, flanc gauche vers soi ; 0,50 deux **rails de lumière** apparaissent sous les roues ; **0,70, 1,00, 1,24, 1,42, 1,57** cinq « tchouf » de plus en plus serrés : les roues accélèrent, l'arme avance de quelques centimètres sur ses rails ; 1,57 à 2,20 plein régime, bielles au travail, foyer vif ; **2,20 à 2,60 freinage** (étincelles aux roues), les rails s'effacent ; 2,80 à 3,40 un tour autour de l'index ; 3,40 dans la paume ; 3,60 à 4,00 le joueur tire le levier : un jet de vapeur sur le côté, à droite ; 4,35 calée |
| **Attente A, « la soupape »** | 1,80 | la pression monte (le foyer s'avive, l'arme tremble de 0,4°), **0,90 pschit** court, tout retombe |
| **Attente B, « la gare »** | 2,40 | la cheminée lâche un **rond de vapeur** parfait qui s'élève (0,40 à 1,40) ; une note de cloche de gare, lointaine, à 0,45 ; les roues font un demi-tour en arrière puis en avant |

### 3.6 Finisher : ONE WAY TICKET (2,30 s, série de 1 à 4)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,20 | La victime se fige |
| **0,18, 0,32, 0,46** | Un **billet de train géant** (5,4 studs de large, 9 de haut), ancien, crème et rouge, sort du sol derrière elle par à-coups, comme d'un distributeur : trois « tac » |
| **0,62** | La victime est **plaquée dessus et devient une gravure** : à plat, à l'encre brune. Un coup de tampon. `eclat` |
| 0,62 à 1,05 | On lit le billet : ONE WAY, N° 5, une locomotive en filigrane, une bordure guillochée |
| 1,05 à 1,20 | Une **pince de contrôleur** en laiton, de 4 studs, arrive par le côté |
| **1,25** | **CLAC** : elle poinçonne le **coin** du billet (jamais la silhouette). Un trou en forme de roue ; huit confettis |
| 1,40 | Une note de cloche de gare |
| 1,45 à 1,95 | Le souffle d'un train qui passe sans qu'on le voie : le billet se plie, s'envole, tourne deux fois et se défait en vapeur |
| 2,30 | Plus rien |

### 3.7 Finisher : NIGHT EXPRESS (5 kills et plus, 3,90 s)

| Temps | Déroulé |
|---|---|
| 0,00 à 0,30 | La victime se fige. La lumière baisse un peu autour d'elle (3 studs, pas l'écran) |
| 0,25 à 0,95 | Deux **rails de lumière** ambrée jaillissent du sol et montent en **hélice** autour d'elle (rayon 4,5 studs, deux tours), traverse après traverse, jusqu'au ciel |
| 0,90 à 1,35 | **Le sifflet**, loin, puis plus près |
| **1,10** | La **locomotive pleine** (celle d'END OF THE LINE) et deux wagons sortent d'un rond de vapeur, au pied de l'hélice |
| 1,10 à 2,00 | Ils montent en tournant autour de la victime ; le phare balaie ; les bielles tournent ; les fenêtres sont allumées |
| **2,00** | En passant à sa hauteur, le train la **prend à bord** : elle est à la fenêtre du dernier wagon et fait signe. `eclat` |
| 2,00 à 3,10 | Il quitte l'hélice et file vers les étoiles, de plus en plus petit ; les rails s'éteignent derrière lui |
| **3,15** | Une étoile s'allume : « ding » |
| 3,90 | Plus rien |

- **LE TRAIN EMMÈNE, IL NE HEURTE JAMAIS** : il passe autour d'elle, jamais à travers ; aucun bruit de choc.
- Wagons et rails translucides (35 à 45 %), locomotive pleine : personne n'est caché plus d'un quart de seconde. À moins de 6 studs de l'œil du tueur, tout est réduit à 75 %.
- Plafond : l'hélice s'arrête 1 stud dessous, dans un rond de vapeur, et l'étoile s'allume là. Sous 9 studs, un seul tour, serré. Murs : rayon réduit (2,8 au moins) ; si tout est bouché,
  ONE WAY TICKET à la place.
- Vapeur : des particules douces. **Jamais de maillage à facettes transparent** (défaut relevé sur le couteau).

### 3.8 Sons (préfixe `SL_`)

Même famille que `LT_*` : « tchouf » (moins de 0,20 s), choc de fonte (120 Hz et un tintement à 640 Hz), cloche de gare, sifflet à deux notes (587 et 740 Hz) réservé
aux 5 kills et plus. En plus : le claquement sec de la pince de contrôleur, le coup de tampon, la pelletée de charbon.

---

## 4. Les couleurs à 10 Robux (4 par Sheriff : celles des couteaux)

Les mêmes que le couteau, mêmes noms, mêmes teintes, pour pouvoir assortir la paire : `blender/couteaux/couleurs/<Couteau>/palettes.py`, `docs/couteaux/couleurs/`.

| Sheriff | Couleurs |
|---|---|
| WINGBEAT | **Morpho**, **Luna Moth**, **Glasswing**, **Peacock** |
| BIG CATCH | **Fire Tiger**, **Bobber**, **Bluegill**, **Rainbow Trout** |
| LAST TRAIN | **Golden Spike**, **Snowplow**, **Turquoise**, **Night Owl** |

Aucun rouge sur la victime dans les finishers, quelle que soit la couleur. Les scripts de peinture prennent donc une **palette en paramètre** dès le départ.

## 5. Le questionnaire d'âge : rien ne change

Violence irréaliste (la victime s'envole avec des ailes, se fait gober par un leurre en bois, devient un billet de train, part dans les étoiles). Aucun sang ajouté, aucun gore, aucune peur, ni
alcool, ni tabac, ni jeu d'argent (le billet est un titre de transport, jamais un billet de loterie ni de banque).

## 6. Ce qui sépare ces Sheriffs du reste du jeu

| Sheriff | Voisin | Ce qui les sépare |
|---|---|---|
| **WINGBEAT** | Mosquito (ailes de verre étroites, anneaux, rouge sang) | Larges ailes opaques, cellules orange, points blancs, jade ; ni verre, ni anneaux, ni rouge |
| | Seraph (ailes d'or), Kitsune Lantern (noir et orange), Obsidian (braise) | Ni plume, ni flamme, ni fissure : des cellules nettes et un festin de points blancs |
| | Dawnlotus (végétal, rose et violet) | Insecte laqué et acier |
| **BIG CATCH** | Wyrmfire (tête de dragon au bout du canon) | Ventre rond, verni, nageoires, lèvres rouges : un objet de bois peint, sans cornes, sans crocs, sans cou |
| | Kraken (bronze et vert marin, plongée) | Ni bronze, ni hublot, ni tentacule : un poisson de lac |
| **LAST TRAIN** | Titan et sa couleur Locomotive | Fonte graphite, roues rouges qui tournent, chaudière ronde, foyer vivant |
| | Pirate (fonte, or, bois) | Aucune gravure, aucune pièce, aucun sabord ; cylindre, roues, cheminée |
| | Plasma, Reckoning | Ni bobine, ni pierre |
