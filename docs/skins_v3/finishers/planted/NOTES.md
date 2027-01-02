# PLANTED : le finisher du couteau BLACKTHORN (EPIC), 1,50 s

Le Bowie du joueur, géant, tombe du ciel et se plante **derrière** la victime. Le sol éclate, le souffle la soulève et la fait tourner, elle disparaît dans la poussière.
Le couteau reste planté et vibre, un reflet court sur son fil, puis il s'enfonce. Elle n'est ni touchée, ni coupée, ni percée, ni écrasée : c'est le sol qui la fait sauter.

| Moment | Ce qu'on voit | Ce qu'on devrait entendre |
|---|---|---|
| 0,00 à 0,22 | une ombre grandit derrière elle, le couteau tombe ; elle lève la tête et les bras | un sifflement qui descend |
| **0,22** | **il se plante** : six dalles se soulèvent, cailloux, poussière au ras du sol | l'acier, le sol qui casse, un souffle grave |
| 0,22 à 0,40 | elle s'envole vers la gauche en faisant la roue | (le souffle) |
| 0,22 à 1,09 | la lame vibre : 11 battements par seconde, plus forts toutes les 0,26 s (0,48 ; 0,74 ; 1,00) | **la note d'acier qui bat** et s'éteint |
| **0,40** | **elle disparaît** : nuage, copeaux d'acier | un pouf, des copeaux qui tintent |
| 0,58 à 0,70 | un reflet descend le long du fil (le grand à 0,70) | un « ting » fin |
| 1,04 à 1,42 | il s'enfonce en accélérant, les dalles retombent, tout s'efface | un frottement sourd, une dernière bouffée |

**État : écrit et essayé hors du jeu (le vrai module, dans un faux moteur). Jamais vu dans Roblox, jamais entendu.**

## 1. Dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherBlackthorn.lua` | le module |
| `Blackthorn_Effets.fbx` | 11 maillages et 3 repères, 1 961 triangles (le couteau : 1 752 ; `fiche.json` en compte 24 de plus, des triangles nuls retirés à l'export). Mesures et instants dans `fiche.json` |
| `couleurs.json` | les teintes repères et leurs valeurs dans les 4 couleurs, **pour les deux finishers** |
| `forme.py`, `geometrie.py`, `mailles.py`, `objets.py` | les formes, les fiches, les deux FBX (communs avec ROPED IN) |
| `etude/*.jpg`, `etude/film.mp4` | `1` l'écran du tueur, `2` à 40 studs, `3` de côté, `4` les cas difficiles, `5` les 4 couleurs ; le film : vraie vitesse, cadré, puis quatre fois plus lent (sans son) |
| `etude/` (outils) | `tout.sh` refait tout ; `banc.py` joue le vrai module dans 472 situations |

Le couteau : mêmes contours que celui du joueur (écart moyen 0,001 à 0,004 stud avec `formes_blackthorn.py`, VOLUMES PRÊTS), même marque au barillet, mêmes neuf dents. Il est élargi
une fois et demie : aux vraies proportions, de loin, ce serait un trait.

## 2. À brancher (le pilote)

1. `ReplicatedStorage.FinisherBlackthorn` (ModuleScript).
2. Importer `Blackthorn_Effets.fbx`, le nommer **`BlackthornEffets`**, dans ReplicatedStorage. Garder les noms et les trois `Marqueur_*`, ne pas fusionner, aucune texture.
   Absent ou incomplet : `demarrer` rend nil, le corps disparaît au bon moment, sans erreur.
3. **Aucune image à envoyer** : les deux sont déjà en ligne (LT_Bouffee, SB_Eclat), leurs ids sont dans le module.
4. Son : l'id de `KT_Finisher` dans `SON.normal`. À 0 : des bruits déjà dans le jeu, aux mêmes moments.
5. `Couteaux.lua` : `Blackthorn = { anims = "AnimsBlackthorn", finisher = "FinisherBlackthorn", cache = 0.40 }`.
6. `CouleursSkins.ANCRES` : voir §6.
7. Aucun changement demandé dans `OutilsPremium` ni `Finishers.client.lua`.

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `PRES` | échelle 0,90 si le tueur est à 5 studs ou moins, 1,16 à 12 et plus (7 studs hors du sol) |
| `ELOIGNE`, `DERRIERE` | jamais à moins de 5,2 studs du tueur s'il y a la place ; 1,55 stud derrière elle |
| `K_MIN` | sous 42 % : pas la place, elle part dans la poussière au même moment, sans couteau |
| `CHUTE`, `CACHEE` | 13 studs de chute, moins sous un plafond ; un écran séparé d'elle par un mur : couteau à 72 %, chute de 1,2 stud, rien ne dépasse du mur |
| `LACET`, `PENCHE`, `RECUL` | planté de biais |
| `TREMBLE` | la vibration : ampleur, vitesse, amorti |
| `SAUT`, `TOUR`, `ECART` | sa hauteur, sa rotation, de combien elle part à gauche |
| `OPACITE` | transparence devant un adversaire, et tout contre l'œil |
| `MAT` | **les matières posées par le code** : Lame, Garde, Manche en SmoothPlastic (acier noirci : Reflectance 0,10), Biseau et Boulons en Metal |

Les éclats de sol prennent la couleur du vrai sol (pièce unie ou Terrain) ; sol texturé : gris `SOL`.

## 4. Ce que ça coûte (mesuré au banc)

| | Seul | Le 2e en même temps | Le 3e et plus |
|---|---|---|---|
| Pièces (hôtes compris) | 30 | 29 | 20 |
| Triangles | 2 411 | 2 411 | 2 113 |
| Beam | 2 | 2 | 2 |
| Particules vivantes | 43 | 33 | 25 puis 19 |
| Rayons et blocs au départ | 132 | 115 | 92 |

Une lumière sans ombre (le premier seulement), un seul `BulkMoveTo` par image.

## 5. À essayer en jeu

1. **La lame noircie** : Metal très sombre devient noir pur chez nous, d'où SmoothPlastic + reflet. Trop plastique : `Reflectance` 0,15 à 0,20. Le micarta : essayer `Fabric`.
2. **Le fantôme de la vibration** (0,25 à 0,60) : deux lames translucides aux extrêmes, à baisser si elles font sale.
3. **Un sol texturé** (les éclats sont gris) et une map à étages (rien ne doit se voir à l'étage du dessous).
4. Un vrai avatar à gros chapeau ou à ailes : il fait la roue avec.

## 6. Couleurs

Les teintes passent par `CouleursSkins.pour(script)`. Repères (valeurs des 4 couleurs : `couleurs.json`). Déjà dans `CouleursSkins.ANCRES` et dans `../../couleurs/palettes.json`, mêmes noms, mêmes valeurs (comparées le 2027-01-02) :

`K_Blackthorn = { { 104, 108, 112, "plat" }, { 212, 216, 220, "acier" }, { 58, 60, 62, "monture" }, { 158, 166, 146, "manche" }, { 150, 154, 158, "boulon" }, { 236, 240, 244, "garde" }, { 152, 150, 148, "garde" }, { 206, 200, 188, "garde" } },`

Huit repères. À réunir avec ceux de `AnimsBlackthorn` s'il en a d'autres. Les fissures et l'ombre sont tirées de la teinte `monture`. `plat` : l'acier noirci ; `acier` : biseau, dents, marque, copeaux ; `monture` : garde et pommeau ; `manche` : le micarta ; `boulon` : boulons et soie (en Redwood, la soie devient donc laiton elle aussi).

## 7. Vérifié, pas vérifié

- **Banc, 472 situations** : murs à 7 / 3 / 1,5 / 1, couloirs, coin, placard, plafonds, en l'air, saut, glissade, vide, étage creux, avatars trapu / géant / ailes / sans repères, tueur à 2 studs et au-dessus,
  kill refusé à plusieurs moments, panne au départ, modèle absent ou incomplet, 4 kills en 2 s, décors au hasard. Rien ne reste, aucune erreur, budget tenu.
  Le banc finit quand même sur « À CORRIGER » : ce sont les petits dépassements listés dans « Toléré » (40 environ, seuil du banc très serré), laissés exprès.
- **Adversaire caché** à plus de la moitié : 0,24 s au pire sur les 472 situations (le quart de seconde demandé est tenu).
- **Toléré** : victime collée à un mur, une main peut y entrer d'un stud (1,15 au pire) un court instant ; une bouffée de poussière peut entrer de 0,5 stud dans un mur ; un pied peut frôler le sol de 0,8 stud une image.
- **Images** : 1 à 3, rendu Blender des vrais FBX ; 4, 5 et le film, petit moteur d'aperçu. Places et moments exacts, matières approchées, les ombres portées n'existent pas dans le jeu.
- **Pas vérifié** : Roblox, le son, un vrai téléphone.
