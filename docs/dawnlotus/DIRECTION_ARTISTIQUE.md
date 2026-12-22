# Skin « DAWNLOTUS » (LEGENDARY) : direction artistique (2026-12-22)

Document commun au modèle du revolver, aux objets du finisher, aux sons et aux effets. Demande du user : un Sheriff
**LEGENDARY** dans une ambiance **jardin de lotus** : florale, rose, printanière, précieuse, zen. Carte blanche sur les
animations, les sons et les effets. **Revolver seul** (il garde le couteau Classic).

## 1. L'idée en une phrase

**Un étang de lotus à l'aube, tenu dans la main** : des tiges d'or rose s'enroulent autour d'un revolver laqué prune,
un **grand lotus** vit sur chaque flanc, juste derrière le barillet, et il **s'ouvre pétale par pétale avec la série de
kills**. Doux à regarder, puissant quand il tire.

Nom : **DAWNLOTUS** (dawn = l'aube ; lotus). Identifiant partout : `Dawnlotus`.

Tout est **dessiné par nous** : aucune forme, texture, son, animation ni nom repris d'un autre jeu.

## 2. Ce qui le rend unique ici (à ne pas confondre avec)

| Skin existant | Son terrain à lui | Donc, sur le Dawnlotus |
|---|---|---|
| Gaia (LEGENDARY) | branches ivoire tressées, veines et cristaux ROUGES, ailes, sève | jamais d'ivoire, jamais de cristal, jamais d'ailes ; les tiges sont en **métal or rose poli**, fines, avec des **fleurs** |
| Kitsune (EPIC) | porcelaine blanche + laque vermillon, feux-follets, talisman, clochettes, gamme Hirajoshi | pas de blanc ni de rouge en grande surface, rien qui pend, pas de clochette |
| Sakura (UNCOMMON) | revolver rose uni, fleur de cerisier (5 petits pétales échancrés) | le rose est seulement sur les **pétales de lotus** : grands, pointus, bombés, en couches |
| Eclipse (RARE) | anguleux, prune et or rose, bandes de néon | formes **organiques**, aucune bande de néon, le végétal domine |
| Kraken (EPIC) | vert-de-gris et bronze | l'eau n'apparaît que dans les effets |
| Hollyquill | piquants, lumières qui comptent les balles, tour sur soi, frisson, barillet au pouce, spirale montante, boule qui éclate, paillettes, neige, animal qui sort d'une boîte | rien de tout ça |

## 3. Silhouette

- Lue **de derrière à gauche** (la vue FPS) : le **grand lotus rose** ouvert sur le flanc gauche juste derrière le
  barillet, son **cœur d'or** au centre, les tiges d'or qui filent le long du canon avec de petites fleurs.
- De profil : carcasse **ajourée** en courbes (aucun bloc rectangulaire), canon fin comme une **tige**, bouche du canon en
  **bouton de lotus** (5 pétales), deux ou trois **grands pétales couchés** sous le canon comme une quille, crosse courbe
  qui finit en pétale enroulé, pontet en tige recourbée.
- Barillet = le **réceptacle du lotus** (la « pomme d'arrosoir » à graines) : les 6 chambres sont ses alvéoles, les
  6 cartouches sont ses **graines**.

## 4. Palette (sRGB 0-255 ; la lumière du jeu est très vive : saturer plutôt qu'éclaircir)

| Rôle | Couleur | Matière |
|---|---|---|
| Pétales | base crème rosé (255, 226, 228) → rose (240, 128, 172) → pointe magenta doux (214, 70, 134), nervures fines | non métal, rugosité 0,45-0,55, satiné comme une vraie fleur |
| Tiges, bagues, pontet, bords | or rose (232, 172, 124) | métal 1, rugosité 0,34-0,42 |
| Carcasse, canon, crosse | laque prune profonde (92, 48, 92) → (120, 66, 112) sur les arêtes | non métal, rugosité 0,32-0,4 ; JAMAIS noire |
| Feuilles de nénuphar (petit accent) | jade (84, 158, 118) → bord (150, 200, 140) | non métal, 0,5 |
| Barillet (réceptacle) | or miel (226, 182, 96), alvéoles prune | métal 0,7, rugosité 0,4 |
| Cœur des lotus (étamines) | or chaud lumineux (255, 200, 84) | pièces `Coeur_*`, allumées par le jeu |
| Goutte de rosée | eau claire bleutée (170, 224, 236) | pièce `Goutte`, verre |
| Effets (étang, ondes) | eau sombre bleu-vert (24, 86, 104), reflets d'aube rose-or | |

Répartition visible en vue FPS : **pétales 45 %, or rose 30 %, prune 20 %, jade et or miel 5 %**.

## 5. Ce qui bouge (codé par le pilote)

- **Le grand lotus** (`Lotus_G_*`, `Lotus_D_*`) : bouton presque fermé à 0 kill, il s'ouvre d'un cran par kill de la vie ;
  à 5 et plus il est **grand ouvert**, son cœur d'or rayonne, des pétales et des lucioles s'en échappent. Il
  **sursaute** à chaque tir et se referme un instant à la recharge.
- **Les 4 petites fleurs du canon** (`Fleur_1..4` autour de `Bourgeon_1..4`) : simples bourgeons à 0 kill ; une fleur
  éclot à chaque kill, de la carcasse vers la bouche.
- **La bouche** (`Bouche_1..5`) : le bouton s'ouvre d'un coup au tir, se referme doucement.
- **La goutte de rosée** : elle roule dans une feuille de nénuphar en coupe, selon les mouvements de l'arme.
- **La libellule** (objet à part) : elle vient se poser sur le canon dans une attente.
- **Barillet, 6 graines, grue, chien, détente** : comme les autres revolvers du jeu. À la recharge, les graines tirées
  s'envolent en pétales ; les nouvelles tombent une par une comme des gouttes.

## 6. Univers sonore

**Goutte d'eau dans une jarre** (résonance ronde et métallique, façon jardin japonais), **cordes pincées** (cithare),
**flûte de bambou** soufflée, **bol chantant**, froissement de **pétales**, vent léger. Gamme **pentatonique majeure de
ré** (ré mi fa# la si) : lumineuse et calme. Le tir reste une **vraie détonation** : l'eau et la corde viennent par-dessus.
Jamais de clochettes, de boîte à musique, de carillon ni de harpe.

Série de kills : 1 une goutte et une corde ; 2 deux notes ; 3 trois notes et une éclaboussure ; 4 une montée rapide avec
la flûte ; 5 tout le jardin s'ouvre (grand arpège, bol, souffle grave).

## 7. Tir

Flamme courte **rose vif au cœur or**, 5-6 pétales qui filent vers l'avant, un petit **anneau d'onde** qui s'ouvre
autour de la bouche ; traînée de balle rose. Tout a disparu en 0,25 s et rien ne cache la cible en visée.

## 8. Finishers

**Normal, « MIRROR POND »** (2,80 s) : le sol devient un **étang-miroir** sombre où courent des ondes d'or ; un **bouton
de lotus géant** monte autour de la victime et se referme ; un battement de silence ; il **s'ouvre** : la victime n'est
plus que pétales et lucioles qui montent. Nénuphars et petits lotus s'ouvrent sur le pourtour, puis l'eau s'en va.

| s | |
|---|---|
| 0,00-0,45 | l'étang s'étend (3 ondes : 0,10 / 0,25 / 0,40) |
| 0,35-0,85 | les pétales géants montent et se referment ; 0,85 le bouton est clos (le corps disparaît) |
| 0,85-1,30 | le bouton respire, une lueur d'or monte dedans (battement à 1,05) |
| 1,30 | **ÉCLOSION** |
| 1,40 / 1,50 / 1,60 / 1,70 | les petits lotus s'ouvrent autour |
| 2,30-2,80 | l'étang se retire, les pétales se posent et s'effacent |

**À 5 kills et plus, « KOI ASCENSION »** (3,90 s) : l'étang est plus grand ; **deux carpes koï** de lumière (une blanche et
rose, une d'or) tournent sous l'eau autour de la victime prise dans le bouton, **bondissent** en se croisant au-dessus
d'elle, replongent, et le lotus s'ouvre dans une colonne douce de pétales et d'or.

| s | |
|---|---|
| 0,00-0,45 | grand « ploc » grave, l'étang s'étend |
| 0,10-0,95 | les deux koï tournent sous l'eau |
| 0,45-0,95 | le bouton géant se referme (corps caché à 0,95) |
| 1,05 | **BOND** des deux koï, sommet à 1,45 |
| 1,85 / 1,92 | elles replongent |
| 2,00 | **ÉCLOSION** d'or |
| 2,00-3,30 | pluie de pétales, petits lotus |
| 3,30-3,90 | l'étang se retire |

Règles : rien ne se voit à travers un mur, rien ne gêne le tueur, rien ne reste au sol.

## 9. Place dans la hiérarchie

LEGENDARY : au niveau de Gaia ou au-dessus, nettement au-dessus des EPIC, un cran sous les MYTHIC en spectacle.
HOLLYQUILL reste le plus beau et le plus rare.
