# FOLDED : le finisher du couteau SWITCHBACK (LEGENDARY), 1,55 s

Un couteau papillon géant cueille la victime par les pieds, ses deux manches ouverts en V : elle se tend, prend l'éclat de l'acier, **elle est la lame**.
Clac, CLAC : les manches se referment sur elle. Le couteau saute, tourne deux fois, se rouvre d'un coup sur la même image qu'au début : personne.

**Le son : les moments de la direction artistique sont tous respectés, avec une précision et deux ajouts.**
Le tour de 0,42 à 0,95 est de **deux tours** (et non un et demi) : le talon repasse en bas à 0,69 et à 0,95. À 1,05 il reste ouvert et vide un instant,
puis les manches se referment à la volée (**petit clac vers 1,28**) pendant qu'il part en tournant.

| Moment | Ce qu'on voit | Ce qu'on devrait entendre |
|---|---|---|
| 0,00 à 0,11 | la racine et les manches surgissent, ouverts en V | un souffle d'acier, un déclic sourd |
| 0,17 | un reflet court au bout de la lame qu'elle est devenue | un « ting » très fin |
| 0,13 à **0,28** | le manche de gauche se rabat | un souffle bref, puis **clac** (à gauche) |
| 0,25 à **0,42** | celui de droite ; on ne la voit plus | un souffle, puis **CLAC**, le plus lourd (à droite) |
| 0,46 à 0,95 | il saute et tourne ; passages : 0,60 / 0,69 / 0,79 / 0,95 | quatre souffles qui ralentissent |
| **0,95** | il se rouvre d'un coup : personne | un claquement ouvert, clair, qui résonne dans le vide |
| 1,14 à 1,28 | les manches se referment, il s'en va | petit clac, plus loin |
| 1,34 à 1,52 | il tourne, rapetisse, s'efface ; un dernier reflet | un souffle qui s'éloigne |

**État : écrit et essayé hors du jeu (le vrai module, dans un faux moteur). Jamais vu dans Roblox.**

## 1. Dans le dossier

| Fichier | Rôle |
|---|---|
| `FinisherSwitchback.lua` | le module, à poser dans ReplicatedStorage |
| `Switchback_Effets.fbx` | 9 maillages et 3 repères, 3 864 triangles. Mesures dans `fiche.json` |
| `SB_Eclat.png` | 256 x 256, blanc : le reflet d'une arête. **La même image sert aux deux finishers** |
| `forme.py`, `mailles.py`, `objets.py`, `textures.py` | la géométrie (contours relevés sur le vrai couteau), les fiches, les deux FBX, l'image |
| `etude/*.jpg` | `1` l'écran du tueur à 14 studs (1re rangée : taille réelle, puis cadré, puis de nuit), `2` à 40 studs, `3` de côté, `4` une rangée par cas (mur à droite, mur derrière, couloir, plafond bas, en l'air, glissade, tueur à 2 studs, adversaire derrière), `5` de près, rendu Blender des vrais FBX |
| `etude/film.mp4` | l'écran du tueur, puis cadré, puis cadré quatre fois plus lent (sans son) |
| `etude/` (outils) | le banc (`banc.py`, `moteur.lua`, `scenes.lua`, `situations.lua`), l'aperçu (`planches.py`, `apercu.py`), le rendu Blender (`etude.py`, `montage.py`), tout refaire (`tout.sh`). Ils servent aussi à FANNED OUT |

## 2. À poser dans le jeu

1. **Module** : `ReplicatedStorage.FinisherSwitchback`.
2. **Modèle** : importer `Switchback_Effets.fbx`, le nommer `SwitchbackEffets`, dans ReplicatedStorage. Garder les noms des pièces et les trois
   `Marqueur_*`. **Aucune texture** : couleurs dans les sommets, le code pose `Color`, `Material` (Metal) et `Reflectance`. Ne pas fusionner les pièces.
   Modèle absent ou incomplet : `demarrer` rend nil, le corps disparaît au bon moment, sans erreur.
3. **Image** : envoyer `SB_Eclat.png`, mettre l'id dans `IMAGES.eclat` **des deux modules**. À 0 : la lueur commune, déjà en ligne.
4. **Son** : l'id de `KS_Finisher` dans `SON.normal`. À 0 : des bruits déjà dans le jeu, aux mêmes moments.
5. **Registre**, `Couteaux.lua` : `finisher = "FinisherSwitchback", cache = 0.42`.
6. **Pas de changement demandé** dans `OutilsPremium` ni dans `Finishers.client.lua`.

## 3. Réglages (en tête du module)

| Nom | Effet |
|---|---|
| `PRES` | tueur à 5 studs ou moins : couteau à 74 % ; pleine taille à 12 |
| `ELOIGNE` | 4,8 : tout contre le tueur, le couteau l'emporte d'un pas en arrière (2,6 studs au plus, jamais dans un mur) |
| `K_MIN` | sous 38 % : pas la place, elle part dans une étincelle, au même moment |
| `V_OUVERT` | 1,02 rad : l'ouverture du V, au départ et à la fin (moins si un mur gêne) |
| `COURBE` | 0,30 : sa cambrure de lame |
| `TOURS`, `SAUT` | 2 tours (un nombre entier), 1,5 stud de haut |
| `POSE` | 0,16 s : la longueur des arcs |
| `OPACITE` | transparence du couteau devant un adversaire (65 %) et collé à l'œil (60 %) |

## 4. Ce que ça coûte (mesuré au banc)

| | Seul | Le 2e en même temps | Le 4e |
|---|---|---|---|
| Pièces (hôtes compris) | 12 | 11 | 11 |
| Triangles | 3 864 | 3 864 | 3 864 |
| Arcs (Beam) allumés au plus | 12 | 12 | 4 |
| Particules vivantes | 15 | 12 | 9 |

Une petite lumière sans ombre (le premier seulement), un seul `BulkMoveTo` par image (27 pièces au plus, elle comprise). Au plus une centaine de rayons au départ, puis seulement
ceux de l'équité (15 fois par seconde).

## 5. À essayer en jeu

1. **La matière** : Metal de Roblox sous le soleil et à l'ombre. Trop sombre : monter `TITANE` ; trop gris : monter le `Reflectance` (0,04).
2. **Le premier kill de la partie** : les pièces doivent être en acier tout de suite, jamais en gris uni.
3. **Les arcs** : des cercles nets, sans cassure entre les trois morceaux.
4. **Un vrai avatar** de face et de dos, avec gros chapeau ou ailes : ce qui sortirait des manches s'efface avant le premier clac.
5. Contre un mur, dans un couloir, sous un plafond, tueur à 2 studs, kill refusé à 0,3 s : rien ne doit rester.

## 6. Vérifié, pas vérifié

- **Vérifié au banc** : voir `JOURNAL.md` (toutes les situations du contrat, 150 décors tirés au hasard, kill refusé à douze moments, panne au départ, modèle absent,
  quatre kills en deux secondes). Un adversaire n'est jamais caché à plus de la moitié plus de 0,25 s.
- **Toléré** : dans les 0,12 premières secondes, une main de la victime peut traverser un mur qu'elle touchait presque (elle lève les bras) ; on ne le voit pas de l'autre côté
  d'un mur de plus d'un stud et demi.
- **Les images** : 1 à 4 et le film viennent d'un petit moteur d'aperçu (bonnes places, bons moments, matières approchées) ; la 5 est un rendu Blender des vrais FBX, fait AVANT les derniers réglages
  (titane un peu plus clair depuis ; les petites échardes d'argent au bout des manches ont été retirées). L'obscurité des arcs la nuit est estimée ; les ombres portées qu'on y voit n'existent pas dans le jeu.
- **Pas vérifié** : l'aspect dans Roblox, le son, un vrai téléphone.

## 7. Couleurs

Teintes repères et rôles proposés (à adapter aux noms de la palette du skin) :

`K_Switchback = { { 160, 176, 180, "manche" }, { 52, 61, 67, "rainure" }, { 190, 196, 202, "vis" }, { 198, 164, 104, "laiton" }, { 222, 226, 232, "lame" }, { 166, 174, 184, "garde" }, { 214, 226, 232, "arc" }, { 150, 166, 178, "garde" } },`

`Color` est l'arête ; le plat est peint à 70 % dans les sommets. Pour un plat donné, prendre donc une teinte d'environ 1,5 fois la valeur :

| | manche | rainure | vis | laiton | lame | arc |
|---|---|---|---|---|---|---|
| Rosewood | 150, 68, 50 | 46, 22, 18 | 206, 172, 108 | 206, 172, 108 | 230, 222, 212 | 236, 226, 214 |
| Ivory | 250, 242, 222 | 74, 92, 116 | 222, 184, 104 | 222, 184, 104 | 226, 228, 232 | 236, 232, 220 |
| Blackout | 52, 55, 62 | 20, 21, 25 | 92, 96, 104 | 120, 26, 30 | 104, 108, 116 | 200, 206, 216 |
| Emerald | 28, 126, 96 | 10, 44, 36 | 196, 200, 204 | 204, 170, 104 | 222, 228, 230 | 212, 234, 226 |
