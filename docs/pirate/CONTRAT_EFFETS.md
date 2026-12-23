# Contrat des objets d'effets : « CURSED TREASURE » (id `Pirate`)

À lire d'abord : `docs/pirate/DIRECTION_ARTISTIQUE.md` (surtout §3, §4, §6 et §8), l'ANNEXE et la section M du prompt
(`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_retours_pirate.md`). Livraison modèle et scripts à réutiliser :
`blender/moustique/effets/`, `blender/moustique/textures/`, et le contrat `docs/moustique/CONTRAT_EFFETS.md` : **ses §1, §2 (règles communes),
§5 (format de livraison) et §6 (règles de travail) s'appliquent ici** en remplaçant `moustique` par `pirate`, `Mosquito` par `Pirate`.
Le pilote fait l'envoi, l'installation, le code et les tests. **Personne d'autre ne touche au code, à Studio ni à git.**

## 1. Les objets (couleurs de sommet, avant = -Y, haut = +Z ; triangles comptés, silhouettes nettes à 12 m comme à 40 m)

**Groupe COFFRE** (coffre de capitaine ancien : bois noir, ferrures d'or patiné, bombé ; largeur 1,0 en X ; origine = centre du dessous)

| Objet | Ce que c'est | Triangles |
|---|---|---|
| `Coffre_Corps` | la caisse, bordages, ferrures, coins, plaque de serrure ornée d'un crâne stylisé en relief | ≤ 1 500 |
| `Coffre_Couvercle` | le couvercle bombé, modélisé FERMÉ ; charnière arrière = `Marqueur_Charniere` (axe X) ; s'ouvre à 105° | ≤ 900 |
| `Coffre_Or` | le tas de pièces et deux ou trois joyaux qui remplit le coffre et bombe au-dessus du bord (visible ouvert, caché fermé) | ≤ 1 100 |
| `Lueur_Coffre` | un fond lumineux sous l'or, qui déborde en lumière par les interstices | ≤ 60 |
| `Lueur_Serrure` | le trou de serrure et un liseré autour de la plaque | ≤ 80 |

**Groupe CAPITAINE** (buste spectral, hauteur 1,0 du bas du manteau au sommet du tricorne ; regarde vers -Y ; origine = bas du buste)

| Objet | Ce que c'est | Triangles |
|---|---|---|
| `Capitaine_Tete` | crâne **stylisé** et élégant (jamais réaliste ni gore), tricorne usé à galon d'or, mâchoire serrée | ≤ 1 600 |
| `Capitaine_Manteau` | col haut, épaules, revers à galons ; le bas s'effiloche en langues de fumée (couleur de sommet de plus en plus sombre) | ≤ 1 100 |
| `Capitaine_Main_G`, `Capitaine_Main_D` | mains osseuses stylisées, ouvertes, dans une manchette à galon ; attache au poignet = `Marqueur_Poignet_G`, `_D` | ≤ 700 chacune |
| `Capitaine_Poing_D` | la main droite fermée, même attache | ≤ 600 |
| `Lueur_Orbites` | les deux yeux de lumière, à leur place | ≤ 80 |

**À part** (chacun à l'origine)

| Objet | Ce que c'est | Triangles |
|---|---|---|
| `Doublon` | la pièce maudite, diamètre 1,0, face vers -Y : crâne stylisé d'un côté, rose des vents de l'autre, listel, bord irrégulier | ≤ 700 |
| `Doublon_Simple` | la même vue de loin (pluie de pièces) : disque épais, un relief suggéré par la couleur | ≤ 44 |
| `Rose_Vents` | rose des vents à 8 branches et un cercle fin, à plat (normale +Z), diamètre 1,0, épaisseur 0,01, élégante et ajourée | ≤ 500 |
| `Rose_Fleche` | sa flèche mobile, à plat, pivot au centre | ≤ 60 |
| `Fissures_Corps` | un réseau de fissures en ruban plaqué sur un cylindre vertical (rayon 0,5, hauteur 1,0), qui rayonne d'un point à mi-hauteur côté -Y | ≤ 500 |

**Deux FBX** : `Pirate_Effets.fbx` (couleurs de la direction artistique) et `Pirate_Effets_neutres.fbx` (mêmes objets, mêmes noms, couleurs de
sommet en **gris** de même luminosité, pour les teinter dans les 4 couleurs du skin).

## 2. Textures de particules (`blender/pirate/textures/`, PNG RGBA, **blanc ou gris neutre**, fond transparent, bords doux, 256 px sauf mention)

`PI_Piece.png` (**planche 4 x 4 de 1024 px** : une pièce qui fait un tour complet sur elle-même, 16 images régulières, bouclable, dans l'ordre de
lecture de Roblox), `PI_Eclair.png` (éclat du tir : gerbe de poudre à canon, courte, asymétrique, avec des grains), `PI_Fumee.png` (volute de poudre
noire), `PI_Poussiere.png` (paillette d'or : losange doux à éclat), `PI_Onde.png` (anneau fin torsadé comme un cordage), `PI_Lueur.png` (halo rond très
doux), `PI_Spectre.png` (crâne stylisé fait de fumée, qui se devine, pour l'inspection ; 512 px), `PI_Flamme.png` (petite flamme froide, feu
Saint-Elme). Tout est dessiné par script, rien de téléchargé.

## 3. Rendus attendus (`rendus/`)

`coffre_ouvert.png`, `coffre_ferme.png`, `capitaine.png` (3/4), `capitaine_dos.png`, `doublon.png` (les deux faces), `rose.png`, `textures.png` (planche), et
surtout `finisher_1.png` à `finisher_4.png`, vus par un joueur à 14 m, avec un personnage de 6 studs : (1) statue d'or, rose au sol, pièces
qui flottent ; (2) coffre ouvert de 4 studs de large derrière elle, Capitaine translucide de 5 studs au-dessus ; (3) la statue éclate, les pièces
plongent dans le coffre ; (4) couvercle claqué. Le décor et la victime restent lisibles.

## 4. Auto-critique (au moins 3 tours)

Le Capitaine est-il inquiétant et noble, jamais comique, jamais un personnage connu ? Le coffre fait-il « trésor maudit » et pas « coffre de jeu
mobile » ? Se distingue-t-il des caisses du lobby (`blender/lobby/caisses_v4/*`) et du Juge du Reckoning (`blender/reckoning/effets/rendus/`) ? La
pièce se lit-elle à 20 pixels ? Rien ne rappelle les tentacules et le tourbillon du Kraken. Corrige, puis livre.
