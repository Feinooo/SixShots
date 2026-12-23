# Skin « CURSED TREASURE » (Pirate, LEGENDARY) : direction artistique (2026-12-23)

Document commun au modèle, aux effets, aux sons et au code. Le cahier des charges du user (mot pour mot) est l'**ANNEXE** de
`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_retours_pirate.md`, complétée par la section **M** du même fichier :
**ils font foi, lis-les en entier d'abord**. Ce document choisit une réponse à ce cahier des charges.

Revolver seul (couteau Classic). Nom affiché **CURSED TREASURE**, identifiant partout `Pirate`. Tout est dessiné par nous : aucun
logo, pavillon, personnage, navire ni nom d'une licence connue, aucun texte sur l'arme. Aucun gore.

## 1. L'idée en une phrase

**Un galion maudit devenu revolver : chaque balle se paie d'une pièce d'or, chaque kill ouvre un sabord sur le trésor.**

C'est d'abord **un trésor et une malédiction** (or ancien, fonte noire, bois précieux) ; la mer n'est qu'un souffle.

## 2. L'anatomie = l'arme (chaque détail a une raison d'être)

| Sur le galion | Sur le Sheriff |
|---|---|
| la coque de bois bordée, sa lisse dorée, ses sabords | le **fût** : une vraie longuesse de pistolet de capitaine en bois précieux sombre, sous le canon, du barillet jusqu'aux deux tiers ; bordages fins, un filet d'or, **5 petits sabords par flanc** |
| la pièce de chasse | le **canon** : fonte noire, à **pans** (octogonal) côté barillet, puis rond et effilé, puis une **bouche évasée de tromblon** cerclée d'une torsade d'or ; gravures nautiques fines en or (lignes de rhumb, vagues, une rose des vents) |
| la cale au trésor | le **barillet** : 6 chambres bien visibles, entre les cannelures **6 doublons** anciens sertis, un par balle |
| le château arrière, ses fenêtres et sa boiserie dorée | l'**arrière de la carcasse, vu de face par le joueur** : un fronton d'or patiné sur fonte noire, avec **5 petites fenêtres** en arc qui s'allument |
| le fanal de poupe | le **chien** : un chien de platine à silex en col de cygne, dont les mâchoires serrent un **silex turquoise** |
| le capitaine | la **crosse** courbe de pistolet ancien en bois précieux, incrustations de métal, terminée par une **calotte d'or** où un crâne stylisé est ciselé en bas-relief |

C'est un **vrai revolver** : canon, carcasse, barillet à 6 chambres percées, chien, détente, pontet, crosse, mire. À 3 m on dit « revolver
de capitaine » d'abord, « galion » une seconde après. **Jamais** un bateau jouet, jamais un accessoire de déguisement : proportions d'arme,
matières réalistes, ornements en **bas-relief** ou en incrustation, de grandes surfaces calmes entre deux ornements.

## 3. Ce qui le sépare des autres skins

| Skin | Son terrain à lui | Donc, sur le PIRATE |
|---|---|---|
| **Kraken** (le plus gros piège) | corps **turquoise** marbré, gros tube droit à 3 colliers de laiton rivetés, volant et compas sur le flanc, crosse à tentacules, finisher tourbillon | aucun corps turquoise, aucun rivet, aucun collier large, ni volant, ni cadran, ni hublot rond, ni manomètre, ni tentacule ; canon à pans, fin, évasé, sur un fût de bois ; turquoise ≤ 4 % |
| **Reckoning** | marbre noir veiné, filigrane d'or partout, lame d'or sous le canon, œil, balance, crosse rouge | pas de marbre ni de filigrane qui déborde ; or **patiné brun**, jamais jaune vif ; sous le canon du **bois** |
| **RGX Gold, Titan** | or et jaune modernes, rails | rien de moderne, aucun rail |
| **Sovereign, Solaris, Chronos** | carcasse en bloc rectangulaire, or et noir / laiton d'horloger, engrenages | silhouette courbe de pistolet ancien ; aucun engrenage |
| **Astral** | bleu nuit et or, anneaux d'astrolabe | pas de bleu, pas d'anneaux |
| **Requiem** | gris violet gothique, losanges, âmes | pas de violet ; notre spectre est d'or et de fumée brune, yeux turquoise |
| **Water Gun** | plastique, boule d'eau | jamais d'eau en volume |
| **Dawnlotus** (finisher) | un bouton de lotus se referme sur la victime | le corps **devient or**, casse en pièces, et ce sont les **pièces** qui rentrent dans un coffre |

**Signature vue de loin** : bouche évasée + bois sombre sous un canon noir + or vieilli + un point turquoise au chien.

## 4. Palette (sRGB 0-255)

| Rôle | Couleur | Matière | Part visible |
|---|---|---|---|
| Fonte noire (canon, carcasse, pontet) | noir chaud (58, 54, 56), arêtes usées (120, 110, 100) | métal ≤ 0,45, rugosité 0,42-0,5, grain de fonte très fin | 32 % |
| Or ancien | (196, 146, 62), creux bruns (92, 58, 24), arêtes (232, 190, 104) | métal 0,75, rugosité 0,36-0,42 | 24 % |
| Bronze patiné (barillet, détente, grue, chien) | (134, 98, 62), creux (60, 44, 34) | métal 0,7, rugosité 0,42 | 12 % |
| Bois précieux (fût, crosse) | acajou presque noir (74, 40, 26), veines (112, 62, 36) | non métal, rugosité 0,34-0,42 (vernis ancien) | 28 % |
| Lueur du trésor (sabords, fenêtres) | éteinte (70, 44, 16), allumée (255, 176, 52), plein feu (255, 208, 112) | néon réglé par le jeu | 2 % |
| Malédiction (silex, filet des gravures) | éteint (12, 60, 58), allumé (38, 214, 190), plein feu (120, 250, 226) | néon réglé par le jeu | 2 % |

## 5. Ce qui bouge

- **Doublons** : la balle tirée « dépense » sa pièce : son liseré s'éteint. À la recharge ils se rallument un par un.
- **Sabords** : fermés à 0 kill ; **un de plus s'ouvre à chaque kill de la vie** (les deux flancs ensemble), une lueur d'or derrière.
- **Fenêtres** du château arrière : une de plus par kill, face au joueur. À 5 et plus : tout est ouvert et allumé, un filet turquoise
  court dans les gravures. Discret : jamais de lumière qui gêne la visée.
- **Silex** : braise turquoise faible au repos, étincelle à chaque tir, plus vive avec la série.
- **Gravures** : un filet d'énergie en 4 tronçons remonte de la bouche vers le chien (inspection, kill, sortie), presque éteint en combat.

**Rien ne pend**, sur aucune couleur : ni charme, ni chaîne, ni anneau de crosse, ni corde au bout libre, ni ancre, ni pavillon.

## 6. Gestes (codés par le pilote) ; **la main gauche n'apparaît JAMAIS à l'inspection, l'arme ne quitte jamais la main**

- **Sortie (0,85 s)** : elle monte d'un trait assuré ; calée à 0,40 ; le silex prend (0,44), le filet turquoise file du chien à la bouche
  (0,44 → 0,70) ; chien armé à 0,50.
- **Inspection (4,60 s)**, main droite seule : flanc gauche vers soi, le barillet fait un tour, les 6 doublons brillent l'un après l'autre
  (0,45 → 1,05) ; on incline le poignet, les 5 sabords s'ouvrent en cascade (1,20 → 1,60) et le filet turquoise remonte le canon
  (1,20 → 1,75) ; petit coup de poignet : **une pièce de lumière saute de la bouche** (1,95), tourne en l'air (sommet 2,30) et retombe sur
  le canon où elle devient poussière d'or (2,65) ; **un tour autour de l'index** (3,00 → 3,55) ; un souffle sort de la bouche et un crâne
  de fumée s'y dessine un instant (3,70 → 4,05) ; sabords refermés en claquant (4,05) ; calée (4,25).
- **Attente « la pièce » (2,40 s)** : une pièce de lumière roule sur le dessus du canon, de la carcasse à la bouche (0,30 → 1,50), hésite,
  bascule et disparaît en poussière (1,70) ; calée 2,05.
- **Attente « le navire respire » (2,60 s)** : le bois craque comme une coque (0,40 → 1,50), deux sabords battent (0,70 / 1,05), le silex
  crépite (1,30 / 1,45), le filet turquoise passe (1,50 → 2,00) ; calée 2,30.
- **Recharge (2 s)** : le barillet bascule ; les 6 douilles tombent, noircies, et se défont en poussière ; 6 pièces d'or rentrent l'une
  après l'autre dans les chambres ; le barillet se referme ; le silex se ranime ; chien armé.

## 7. Univers sonore

Métal ancien et lourd, **pièces d'or** (tintement rond et mat, jamais aigu de caisse enregistreuse), mécanismes de platine à silex,
bois de coque qui craque, souffle grave surnaturel venu d'une cale. **Aucun son de mer ou de vent en continu** : il couvrirait les pas.
Couleur musicale : ré dorien, grave ; le 5e kill se pose sur une quinte pleine (ré, la). Aucune mélodie connue, aucun chant de marin.

## 8. LE finisher (un seul : skin LEGENDARY, pas de version « 5 kills et plus »)

**« THE CAPTAIN'S DUE » (3,00 s)** : le capitaine vient chercher son dû.

- **0,00** : la balle touche : un **doublon maudit** claque sur la victime, face crâne, et tinte ; le corps se fige.
- **0,08 → 0,75** : **l'or gagne le corps** depuis l'impact : une statue d'or ancien, un front d'étincelles sur le bord de la vague.
- **0,40 → 0,85** : au sol une fine **rose des vents** d'or se trace autour d'elle ; quelques pièces montent et flottent.
- **0,70 → 1,10** : derrière la victime, un **vieux coffre ouvert** sort de l'ombre, or et lueur turquoise dedans ; au-dessus de lui la fumée
  brune et dorée prend la forme du **Capitaine** : crâne stylisé, tricorne, deux mains, yeux turquoise (buste d'environ 5 studs, translucide).
- **1,30 → 1,58** : il referme le poing ; la statue se fissure, la lumière turquoise passe par les fentes.
- **1,60** : elle **éclate en pièces d'or**, qui s'envolent en arc et plongent dans le coffre (1,60 → 2,10).
- **2,20** : le Capitaine **claque le couvercle** : CLAC, la serrure s'allume, un anneau de poussière d'or s'ouvre au ras du sol ; le
  Capitaine est aspiré par la serrure (2,20 → 2,45).
- **2,45 → 3,00** : le coffre se défait en poussière d'or. **Rien ne reste.**

Règles : tout tient dans un rayon de 6 studs, translucide près des joueurs, invisible derrière un mur, ne bloque ni n'aveugle personne.
Spectacle nettement au-dessus des EPIC, un cran sous les MYTHIC. Ni tourbillon, ni tentacule, ni geyser, ni vague.

## 9. Les 4 couleurs à 10 R$ (de vraies variantes, pas des filtres)

| Id | Nom | Matières |
|---|---|---|
| `Pirate_Ghost_Ship` | Ghost Ship | bois flotté gris pâle, fonte bleu-gris, **argent terni**, lueurs vert spectral |
| `Pirate_Buccaneer` | Buccaneer | laque **rouge profond** sur le bois, fonte noire, or vif, silex et fenêtres rubis |
| `Pirate_Old_Map` | Old Map | **parchemin** beige verni, gravures à l'encre sépia, laiton brun, X et silex rouge cire |
| `Pirate_Parrot` | Parrot | perroquet : émail **bleu roi**, bois écarlate, or jaune, silex jaune citron |
