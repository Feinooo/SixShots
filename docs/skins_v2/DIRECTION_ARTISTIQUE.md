# SWITCHBACK et ANDROMEDA : direction artistique (2027-01-02)

Deux bundles (couteau + Sheriff) qui **remplacent** WINGBEAT et BIG CATCH, refusés par le user avant leur sortie. Règles communes, toujours vraies : `docs/couteaux/CONTRAT_COMMUN.md`,
`docs/couteaux/DIRECTION_ARTISTIQUE.md` §0 (repère, poing, trajet des coups, tours, matières), `docs/couteaux/LECONS_VAGUE_1.md`, `docs/bundles/CONTRAT_*.md`. Ce document passe avant eux quand il dit autre chose.

## 0. Ce que le user a dit (fait foi)

- « change-moi le design du couteau papillon, il est moche ; c'est pas parce que je t'ai dit de faire un couteau papillon que tu dois faire un design papillon ». Le design voulu : **la photo** `papillon_ref.png`.
- Animations du couteau papillon : celles de **sa vidéo** (sortie, inspection, et les **deux mêmes coups de couteau**). Finisher adapté au design du skin. **LEGENDARY**, le Sheriff aussi, **même design**.
- Karambit : **autre tenue en main** (`karambit_tenue.png`), autre design, « **dans la DA galaxie** », **MYTHIC**, Sheriff refait aussi. Animations de sa vidéo : sortie, inspection, premier coup, deuxième coup. Attentes : « je te fais confiance ».
- « Lorsqu'on tire, ça fait pratiquement tout le temps le même son, tu ne fais pas d'effort : je veux que le son du tir soit en fonction du skin. »

Il aime ce qui **ressemble vraiment** à sa référence ; « à peu près » le déçoit. Il regarde l'arme en jeu, de près, pas un tableau de chiffres.

**Références (privées, dépôt PUBLIC : jamais copiées dans le dépôt, jamais citées par leur nom de jeu)** : `C:/Users/User/Documents/SixShots_fichiers_prives/skins_v2/reference/`. Aucun son n'en est tiré.

## 1. SWITCHBACK (LEGENDARY) : ids `Switchback` (Sheriff), `K_Switchback` (couteau)

**Une phrase** : un couteau papillon de précision, acier brossé et titane gris-vert, si bien usiné que chaque flip laisse une courbe de lumière dans l'air.
**Une demi-seconde** : une longue lame courbe d'acier clair au biseau sombre, deux manches gris-vert percés de trous ronds.
**Ce que ce n'est pas** : ni insecte, ni ailes, ni néon, ni orange. Le luxe vient de l'usinage : arêtes nettes, vis, trous, rainures, reflets.

### Palette (mesurée sur la photo)

| Zone | sRGB | Matière |
|---|---|---|
| Manches, carcasse | 92,104,108 (arêtes 128,142,146 ; creux 58,68,74) | titane anodisé satiné : métal 0,6, rugosité 0,48 |
| Rainure « pilule » gravée | fond 52,61,67, filet 104,116,121 | |
| Plat de lame | acier brossé long, 150 à 182 sur 255, traits fins dans la longueur | métal 0,9, rugosité 0,40 |
| Grand biseau vers le tranchant | 76,77,80 qui s'éclaircit à 130 vers la pointe ; **fil poli 222** | métal 0,85, rugosité 0,34 |
| Contre-tranchant clair (dos, vers la pointe) | 210 à 222 | poli 0,32 |
| Vis six pans, goujons, axes | 168,174,178, creux 40,44,48 | |
| Accent rare (axe central, fine bague) | laiton pâle 198,164,104, **au plus 2 % de la surface** | |

### Le couteau

Silhouette relevée **sur la photo, au pixel** (c'est le travail n° 1) : lame en cimeterre (dos droit puis creusé, ventre plein, pointe qui remonte), grand biseau sombre côté tranchant dont le bord haut fait une seconde courbe parallèle, contre-tranchant clair au dernier
tiers, **deux encoches arrondies** près du talon côté tranchant, **un goujon rond** gris au talon, **petit éperon** sous le pivot. Deux manches **légèrement courbes**, bouts arrondis : deux vis six pans au pivot, **un trou rond traversant** en haut, une longue rainure « pilule » gravée, **un trou au bout**, petit verrou.
Vrais trous (on voit à travers), vraies vis en creux, chanfreins partout. Proportions ajustées seulement pour que le poing ne cache pas l'essentiel (§0.2 : ce qui est derrière y = -0,45 est caché, donc pivot, goujon, encoches et trous du haut des manches vivent devant).
Tenue : manches fermés ensemble dans le poing, lame vers la gauche, comme le Classic.

### Le Sheriff (même objet, autre usage)

- **Canon = la lame** : acier brossé, flancs plats, et **le même grand biseau sombre à fil poli** qui court sous le canon et remonte vers la bouche en courbe de cimeterre ; les deux encoches arrondies et le goujon rond à la racine, près de la carcasse.
- **Carcasse, pontet et crosse = les manches** : gris-vert anthracite, rainures « pilule », trous ronds traversants (dans la crosse squelette et sur la bande supérieure), vis six pans, chanfreins. La crosse est faite de **deux plaques courbes côte à côte** comme les deux manches refermés, avec le trou au bout.
- **Barillet** : acier brossé, cannelures en « pilule », six culots laiton pâle.
- **Ce qui vit : les deux bras** `Manche_G`, `Manche_D` : deux manches miniatures articulés sur une vis six pans, couchés le long du canon ; ils font un flip (tour complet) à la sortie, à l'inspection, à la fermeture du barillet et aux kills hors visée ; en visée, un simple « clac » de 10°. Zéro collision sur tout le tour, rien au-dessus de la ligne de mire en visée.

### Gestes

- **Sortie** (0,85 s) : la sortie 1 de la vidéo : couteau fermé qui monte à droite, un manche part dehors, passe par le haut, la lame sort, clac, il se couche au repos.
- **Inspection** : l'inspection 1 de la vidéo, image par image (main ET pièces) ; longueur de la vraie vitesse de la vidéo (≈ 3,7 s).
- **Coups 1 et 2** : les deux coups de la vidéo. L'équité ne bouge pas (le touché est celui de la lame fantôme du Classic) ; la durée et la cadence sont imposées, donc on reprend **la trajectoire et l'orientation de la vidéo, remises à la vitesse du jeu** : l'impact visuel tombe entre 0,10 et 0,16 s.
- **Attentes** : deux petites figures de flip calmes. **Kills** : l'arc d'argent s'allonge avec la série (1 : un trait ; 5 : l'éventail complet de 7 traits).

### Signature de lumière

Pendant un flip rapide, **arcs d'argent en longue pose** : 2 à 4 fines courbes blanches-bleutées (sRGB 214,226,232) qui suivent le bout des pièces et s'éteignent en 0,18 s. Jamais en visée, jamais au réticule. Étincelle minuscule au « clac ». C'est tout : ni halo, ni néon.

### Finishers (un seul chacun : LEGENDARY)

- **Couteau : « FOLDED »** (1,55 s). Deux manches géants (5,5 studs, gris-vert, trous, vis, rainure) surgissent derrière la victime, ouverts en V, comme si **elle était la lame**. 0,00 à 0,28 : ils tournent et se referment, clac (0,28, à gauche), CLAC (0,42, à droite). 0,42 à 0,95 : le couteau géant fermé fait un tour et demi sur son pivot, arcs d'argent.
  0,95 : il se rouvre d'un coup : **personne**. 1,05 à 1,55 : les manches repartent en flip et s'effacent. Le corps disparaît à 0,42.
- **Sheriff : « FANNED OUT »** (1,60 s). La balle allume un fil d'argent le long de la victime. 0,10 à 0,55 : **un éventail de neuf lames courbes** s'ouvre derrière elle, une à une, de gauche à droite (neuf tic de plus en plus aigus). 0,62 : il se referme d'un seul coup, comme un éventail de main, et **la victime est pliée avec** (elle s'aplatit dans la dernière lame, sans choc). 0,75 à 1,35 : l'éventail fermé tourne comme une pièce, puis
  s'éloigne en un trait de lumière. Le corps disparaît à 0,62.

### Quatre couleurs (10 R$)

**Rosewood** (manches bois de rose 104,46,34, vis laiton, lame chaude), **Ivory** (manches blanc os 222,214,196, rainures bleu ardoise, vis or), **Blackout** (manches 34,36,40, lame acier noirci 66 à fil poli, goujon rouge sombre), **Emerald** (manches vert profond 18,86,66 satinés, accents laiton). L'acier reste de l'acier.

## 2. ANDROMEDA (MYTHIC) : ids `Andromeda` (Sheriff), `K_Andromeda` (couteau)

**Une phrase** : un croissant de lune taillé dans une vraie lame d'acier, qui contient une galaxie ; ses anneaux d'or tournent encore.
**Une demi-seconde** : un grand croissant brillant rempli de ciel étoilé, un anneau d'or planétaire à gauche du poing.
**Ce que ce n'est pas** : ni un bleu-violet flou de fond d'écran (piège n° 1), ni du néon partout, ni Nova (explosion, violet), Astral, Nebula, Eclipse, Specter. La galaxie a **une structure** : un noyau clair, deux bras spiraux, des poussières sombres qui les coupent, des étoiles de trois tailles, une nébuleuse rose.

### Palette

| Zone | sRGB | Matière |
|---|---|---|
| Ciel profond | 10,12,34 puis 22,26,70 | laque, métal 0, rugosité 0,38 |
| Bras spiraux | 58,92,190 puis 96,168,226 (jamais au-dessus de 235) | émissif doux |
| Nébuleuse | 196,62,140 et 232,118,150, par touches | émissif |
| Noyau, étoiles proches | 255,226,178 | émissif fort, points |
| **Or** (anneaux, filets de constellation) | 212,162,74, arêtes 244,206,128 | métal 1, rugosité 0,34 |
| **Acier** du tranchant | 150 à 182, fil poli 224 | vrai acier, large : au moins 30 % de la hauteur de la lame |
| Manche, carcasse | 26,28,48, arêtes 70,76,116 | satiné 0,5 |

### Le couteau (karambit)

- **La tenue du user** (`karambit_tenue.png`) : prise inversée. Le manche est couché, à peu près horizontal, dans le poing ; **l'anneau sort à GAUCHE du poing** (centre ≈ 58 % x, 68 % y de l'écran ; diamètre apparent ≈ 7 % de la hauteur d'écran) ; **la lame sort à DROITE** et remonte en croissant, pointe vers le haut (≈ 74 % x, 58 % y), tranchant côté extérieur du croissant comme sur l'image.
  Le poing ne bouge pas (même main que le Classic). **Cette tenue est dans le modèle** : mêmes trois `Marqueur_` que le Classic, mais la géométrie est placée tête-bêche autour de la prise. Rien à changer dans le jeu, et les autres joueurs voient une vraie prise inversée. Un peu plus grand que l'image (le croissant doit se lire à 6 % de l'écran).
- **Lame** : croissant large en vrai acier ; le plat est une **fenêtre** : la galaxie spirale peinte, cernée d'un filet d'or ; large biseau d'acier brossé, fil poli ; petite échancrure en étoile au talon.
- **Anneau** : anneau d'accrétion en or, épais, avec un **second anneau fin incliné** (pièce `Anneau_Orbite`, tourne) et **une petite planète** de 0,07 (pièce `Planete`) qui en fait le tour.
- **Manche** : trois creux de doigts, ciel noir, **constellation incrustée en or** (points et traits), pommeau côté lame serti.

### Le Sheriff

- **Sous le canon : le même croissant** (la lame du karambit, en grand, pointe en avant, biseau d'acier vers le bas), la galaxie dans son plat. Dans le creux du croissant flotte **une planète à anneau** (`Planete`, `Anneau_1`, `Anneau_2` : deux cercles d'or qui tournent l'un dans l'autre, comme un gyroscope), vue entre canon et croissant.
- Canon fin en acier brossé, bague d'or à la bouche. Carcasse ciel noir, constellations d'or. **Barillet : six chambres, six planètes** (`Barillet_Planete_1..6`, calottes peintes au culot : Terre bleue, géante rayée, rouge, glacée, dorée, violette). Crosse : ciel profond, **anneau de karambit en or** au bas de la crosse, un doigt pourrait y passer.
- Noms de pièces : suivre la liste des interdits (`Etoile`, `Couronne`, `Halo`, `Lueur_Foyer`... sont pris).

### Gestes

- **Sortie** (0,85 s) : premier geste de la vidéo : la main monte, le karambit fait **un tour complet autour de l'anneau** (le doigt dans l'anneau), et se cale.
- **Inspection** : deuxième geste de la vidéo, image par image, à sa vitesse (≈ 9 s : garder la structure, resserrer les pauses à 6,5 s au plus).
- **Coup 1, coup 2** : troisième et quatrième gestes de la vidéo, à la cadence du jeu (voir SWITCHBACK).
- **Attentes** (libres) : la planète fait le tour de l'anneau pendant que le couteau s'incline ; un demi-tour lent autour du doigt, les étoiles scintillent l'une après l'autre.
- **Série de kills** : 1 : le noyau s'allume ; 2 et 3 : les bras s'allument ; 4 : la constellation du manche ; 5 : tout tourne (la galaxie du plat tourne vraiment, lentement ; la planète file).

### Finishers (MYTHIC : un normal, un « 5 kills et plus » chacun)

- **Couteau 1 à 4 : « EVENT HORIZON »** (1,70 s). Un point noir s'ouvre au cœur de la victime, grandit en **bille noire de 1,2 stud cernée d'un disque d'or et de feu incliné**. La victime s'étire en spirale et tourne dedans (spaghettis, cartoon). 0,70 : elle n'est plus là. 0,95 : la bille se contracte, un anneau de lumière file à plat sur 6 studs. Une petite étoile reste une seconde.
- **Couteau 5+ : « MILKY WAY »** (3,60 s). La victime se lève de 2 studs, bras écartés, et **devient poussière d'étoiles** en partant des pieds ; la poussière s'enroule en une vraie **galaxie spirale de 9 studs**, deux bras, noyau doré, bande sombre, qui tourne au-dessus du sol et se penche vers le tueur. 2,60 : le noyau bat ; 2,90 : elle se replie en un trait de lumière qui monte.
- **Sheriff 1 à 4 : « CONSTELLATION »** (1,80 s). La balle touche : **neuf étoiles s'allument sur les articulations** de la victime, une à une, très vite ; des traits d'or les relient ; 0,55 : le corps s'efface, il reste sa constellation, exacte, dans sa pose. Elle salue de la main (0,80 à 1,15), monte et rentre dans le ciel en étoile filante.
- **Sheriff 5+ : « NEW PLANET »** (3,80 s). La victime se met en boule dans une sphère de lave noire et orange de 3 studs (0,5) ; elle tourne, **refroidit** (1,0 : croûte ; 1,5 : océans ; 2,0 : nuages) ; 2,3 : un anneau d'or s'ouvre, *ding* ; 2,5 : une lune minuscule se met en orbite ; 2,9 à 3,8 : la planète rapetisse en s'éloignant vers le ciel et devient une étoile.

### Quatre couleurs (10 R$)

**Red Giant** (ciel brun-rouge, bras orange et braise, or rose), **Pulsar** (ciel presque noir, bras cyan glacé et blanc, anneaux argent), **Stardust** (ciel lavande profond, bras rose poudré et crème, or pâle), **Wormhole** (ciel vert nuit, bras turquoise et violet, anneaux bronze). L'acier reste de l'acier.

## 3. Les tirs

Un tir doit dire le skin **les yeux fermés**. Le son propre au skin est le tir (100 %), pas une couche cachée dessous. Détails : [CONTRAT_TIRS.md](CONTRAT_TIRS.md).

- **SWITCHBACK** : détonation sèche, claire, très mécanique ; une lame d'acier qui vibre (partiels 2 100, 3 350, 4 900 Hz, 0,25 s) et le double « clac-clac » d'un flip (0,045 et 0,095 s).
- **ANDROMEDA** : un coup sourd très grave qui plonge (110 à 38 Hz), un « laser de verre » qui descend vite (2 400 à 500 Hz en 90 ms), une queue de réverbération immense mais douce (0,7 s), trois étincelles de verre à la fin.

## 4. Note d'âge : rien ne change

Violence irréaliste, aucun sang, aucune peur (le corps n'est jamais coupé, percé, brûlé ni écrasé avec un choc), pas de symbole religieux (**un croissant et une étoile ne sont jamais posés côte à côte** : la planète a toujours son anneau), ni argent ni hasard.
