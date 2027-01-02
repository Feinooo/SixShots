# ROPED IN : le finisher du Sheriff BLACKTHORN (EPIC), 1,60 s

Une corde vert-de-gris jaillit de l'impact et fait quatre tours autour de la victime ; un nœud claque devant elle ; la corde tire : elle tourne comme une toupie et fait « pop ».
Les quatre boucles vides restent suspendues un instant, retombent une à une et s'effacent. La corde tient les bras et la taille, **jamais le cou**.

| Moment | Ce qu'on voit | Ce qu'on devrait entendre |
|---|---|---|
| 0,00 | des brins de corde jaillissent de l'impact | un petit « pfft » |
| 0,05 à 0,35 | la corde s'enroule, elle se redresse, bras serrés | un fouet qui tourne ; un cran à **0,125 / 0,20 / 0,275** |
| **0,35** | **le nœud claque** devant elle, un éclat | **CLAC**, sec |
| 0,35 à 0,70 | elle monte un peu et tourne, de plus en plus vite (deux tours) | la corde qui gémit, le vent qui monte |
| **0,70** | **pop** : nuage et brins, elle n'est plus là | **POP** |
| **0,92 / 0,98 / 1,04 / 1,10** | les boucles vides tombent et s'empilent, le nœud dessus | quatre petits « flap » de plus en plus légers |
| 1,34 à 1,54 | tout s'efface | rien |

**État : écrit et essayé hors du jeu (le vrai module, dans un faux moteur). Jamais vu dans Roblox, jamais entendu.**

## 1. Dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSheriffBlackthorn.lua` | le module |
| `SheriffBlackthorn_Effets.fbx` | 4 maillages (quart de tour, boucle, nœud, bout) et 3 repères, 2 038 triangles. Mesures et instants dans `fiche.json` |
| `etude/*.jpg`, `etude/film.mp4` | mêmes planches que PLANTED ; les 4 couleurs des deux finishers sont sur `../planted/etude/5_couleurs.jpg` |

Les outils (formes, FBX, banc, rendus) sont dans `../planted/`. Tout refaire : `bash ../planted/etude/tout.sh roped_in <dossier de travail>`.

## 2. À brancher (le pilote)

1. `ReplicatedStorage.FinisherSheriffBlackthorn` (ModuleScript).
2. Importer `SheriffBlackthorn_Effets.fbx`, le nommer **`SheriffBlackthornEffets`**, dans ReplicatedStorage. Noms et `Marqueur_*` à garder, aucune texture. Absent : nil, sans erreur.
3. **Aucune image à envoyer** : LT_Bouffee, SB_Eclat et PI_Poussiere sont déjà en ligne, leurs ids sont dans le module.
4. Son : l'id de `ST_Finisher` dans `SON.normal`. À 0 : des bruits déjà dans le jeu, aux mêmes moments.
5. `SkinsPremium.lua` : `Blackthorn = { anims = "AnimsSheriffBlackthorn", finisher = "FinisherSheriffBlackthorn", cache = 0.70, secousse = ..., vitrine = ... }` (les deux dernières valeurs : au pilote).
6. `CouleursSkins` : la ligne `EFFETS` (« Blackthorn ») est déjà écrite ; les repères : §6.
7. Aucun changement demandé dans `OutilsPremium` ni `Finishers.client.lua`.

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `TOURS`, `LEVE`, `PRECESSION` | deux tours de toupie, 0,6 stud de haut, 0,13 rad de penché |
| `LARGE`, `K_MIN` | il faut 2 studs autour d'elle ; un mur : elle s'en écarte de 1,3 stud au plus et la corde serre davantage ; sous 62 % : pas de toupie, le nœud claque et pop aux mêmes moments |
| `ETROITE`, `PAS`, `GROS` | sa largeur une fois serrée, l'écart entre deux tours, la grosseur de la corde (0,19 stud de rayon) |
| `RONDE` | le rayon des boucles vides |
| `MATIERE`, `REFLET` | **la matière posée par le code** : SmoothPlastic, 0. À essayer : `Fabric` |

## 4. Ce que ça coûte (mesuré au banc)

| | Seul | Le 2e en même temps | Le 3e et plus |
|---|---|---|---|
| Pièces (hôtes compris) | 27 | 27 | 11 |
| Triangles | 5 084 | 5 084 | 4 220 |
| Beam | 3 | 3 | 1 |
| Particules vivantes | 28 | 22 | 18 puis 13 |
| Rayons et blocs au départ | 123 | 121 | 62 |

Aucune lumière, un seul `BulkMoveTo` par image. Les membres de la victime changent de taille pendant qu'elle est serrée (560 tailles réécrites au plus sur tout l'effet, contre 275 pour PLANTED) : à regarder
sur un téléphone moyen ; pour alléger, monter les deux seuils `0.030` et `0.020`.

## 5. À essayer en jeu

1. **La toupie** à 60 images par seconde : 48° par image à la fin. Si l'œil décroche, `TOURS = 1.5` (le nœud finit alors derrière elle, c'est sans importance).
2. **La corde** au soleil et à l'ombre : les creux entre les torons sont peints, ils doivent rester lisibles.
3. Un vrai avatar à cape, ailes ou vêtements en couches : ce qui sortirait de la corde s'efface au début.
4. Tueur à 2 studs : les boucles vides reculent et deviennent translucides, rien ne doit boucher l'écran.

## 6. Couleurs

Valeurs des 4 couleurs : `../planted/couleurs.json`, partie `Blackthorn`.

`Blackthorn = { { 170, 178, 156, "corde" }, { 206, 212, 192, "fibre" }, { 208, 208, 194, "bouffee" }, { 236, 240, 244, "garde" } },` (déjà dans `CouleursSkins.ANCRES`, mêmes noms, mêmes valeurs)

## 7. Vérifié, pas vérifié

- **Banc, 472 situations** (les mêmes que PLANTED) : rien ne reste, aucune erreur, budget tenu. Adversaire caché à plus de la moitié : 0,28 s au pire, donc un peu au-dessus du quart de seconde demandé, dans 1 décor au hasard sur 472
  (à 18 images par seconde, le nœud suspendu pile dans l'axe) ; 0,17 s au pire dans les scènes prévues (adversaire collé derrière elle). Pour l'effacer, il faudrait faire tomber la corde plus tôt, donc déplacer les instants.
  Le temps où la corde est sur elle n'est pas compté : son corps cachait déjà cette place.
- **Toléré** : quelques brins ou un bord de nuage peuvent entrer dans un mur (0,85 stud au plus, 3 situations) ; un bout de corde de 0,3 stud dans un mur (1 situation). C'est pour eux que le banc finit sur « À CORRIGER » : laissés exprès.
- **Images** : 1 à 3, rendu Blender des vrais FBX ; 4 et le film, petit moteur d'aperçu.
- **Pas vérifié** : Roblox, le son, un vrai téléphone.
