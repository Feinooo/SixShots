# LAST TRAIN, le Sheriff : notes pour le pilote

`AnimsSheriffLastTrain.lua` → ReplicatedStorage, ModuleScript `AnimsSheriffLastTrain`. Rien d'autre à installer.

- **Sons** : tous remplis (les `SL_...` d'`identifiants.json`, plus la détonation commune). Rien à remplir.
- **Images** : toutes remplies, aucune nouvelle (Pirate et finisher du couteau : `PI_Fumee`, `PI_Eclair`, `PI_Flamme`, `PI_Lueur`, `PI_Poussiere`, `LT_Bouffee`, `LT_Rond`).

## Teintes repères (9)
| Teinte | Rôle |
| --- | --- |
| 70, 16, 6 | foyer éteint (0 kill) ; identique au couteau |
| 124, 30, 10 | foyer, 1 kill |
| 168, 46, 12 | foyer, 2 kills ; traverses des rails |
| 204, 70, 16 | foyer, 3 kills ; traînée de la balle ; identique au couteau |
| 224, 98, 22 | foyer, 4 kills ; rails, bord des escarbilles |
| 235, 128, 34 | foyer, 5 kills ; bord de l'éclat du tir ; identique au couteau |
| 246, 249, 255 | vapeur (neutre : à ne pas teinter) |
| 206, 212, 222 | fumée des douilles (neutre) |
| 255, 226, 168 | crème : cœur de l'éclat, des escarbilles, des étincelles |

Proposition pour `ANCRES` (mêmes rôles que `K_LastTrain` ; les deux oranges du milieu et le rouge de 1 et 2 kills suivent le repère le plus proche) :
```lua
LastTrain = { { 70, 16, 6, "eteint" }, { 204, 70, 16, "allume" }, { 235, 128, 34, "plein_feu" }, { 246, 249, 255, "vapeur" }, { 206, 212, 222, "fumee" } },
```
Les teintes du finisher (autres agents) sont à y ajouter. Le crème n'a pas de repère : d'après la règle de CouleursSkins il devrait suivre la vapeur et rester crème (pas essayé). Pour qu'il prenne la couleur, lui donner une ligne.

## Coût (arme en main seulement)
- Avec la vue : 8 petits blocs invisibles et leurs 8 émetteurs (vapeur, jet, rond), 4 émetteurs sur l'arme, 1 lumière de 1,4 stud sans ombre ; 2 bouches à feu communes à toutes les vues. À la première inspection : 12 barres (rails, traverses), gardées ensuite.
- Pendant un tir ou un kill : rien de créé, à part les sons de la banque commune.
- Au repos : 0 particule jusqu'à 4 kills, une petite bouffée toutes les 2,5 s à 5. Les roues ne sont reposées que si elles tournent ; la couleur du foyer et la carte émissive ne sont écrites que si elles changent.

## Réglages, en haut du module
| Constante | Ce qu'elle fait |
| --- | --- |
| `CONTINU = false` | `true` : les roues tournent sans arrêt au repos selon la série, comme celles du couteau. Laissé à `false` : ta consigne. |
| `FOUET`, `FOUET_V` | au kill : quarts de tour donnés et temps de freinage |
| `BOUFFEES`, `BRAISES` | au kill : moments et tailles des bouffées, nombre d'escarbilles |
| `PISTON` | au repos, à partir de 3 kills : toutes les … s, quarts de tour, bouffée (à 5 seulement) |
| `REFLET` | carte émissive de la carcasse, 0 à 0,55 |
| `LUMIERE` | petite lumière du foyer sur la main (1,4 stud) ; tout à 0 = coupée |
| `TAILLES`, `JETS` | taille et franchise des bouffées, force des jets |
| `RETICULE = 150` | la vapeur qui passerait plus près ne part pas |

Les gestes (inspection, deux attentes) sont **écrits par `banc/gestes.py`** entre les deux repères `<GESTES …>` : changer là-bas, relancer, pas dans le module.

## Écarts avec la direction artistique
1. **Vapeur à la soupape, pas à la cheminée, quand l'arme est à la hanche** : la cheminée y est à 68 px du réticule. À l'inspection et à « la gare », c'est bien la cheminée.
2. **Bouffées plus grandes que celles du couteau** (jusqu'à 0,50 stud de large au lieu de 0,35) : aux réglages du couteau on ne les voyait pas. Le trajet reste sous 0,35 stud, sauf trois effets voulus : couchée par la vitesse (inspection, 0,66), la purge (0,66) et le sifflet du 5e kill (0,80).
3. **Douilles et cartouches** : même horaire que les autres Sheriffs, mais leur trajet est refait (elles traversaient le barillet et la cabine).
4. Le 5e kill de la banque commune joue 15 % plus fort : retiré ici (la montée est dans les fichiers).

## À essayer en jeu, dans l'ordre
1. Le foyer à 4 et 5 kills : s'il tire vers le jaune citron, baisser le VERT des deux dernières lignes de `FEU` (98 → 88, 128 → 112).
2. La bouffée à chaque tir (taille 1, à droite de l'arme) : si elle lasse en tir rapide, enlever `bouffee(w, 1, t)` dans « TIR ».
3. Les rails de l'inspection : s'ils prennent le contour noir, monter 0,06 dans `voile`.
4. La lueur sur la main (`LUMIERE`) sur une carte sombre (GRIDLOCK, SNOWGLOBE).
5. Inspection relancée (V plusieurs fois), coupée par un tir, par la visée, par la recharge.

## Pas vérifié
- L'avant-bras : pendant le tour autour de l'index (3,05 → 3,15), le canon le traverse 2 ou 3 images. C'est le `tour` commun du jeu ; aucune pose de la main ne l'évite.
- **Planches** : rendues par `banc/apercu.py` (le modèle en semis de points, couleurs unies, bras = un bloc, particules dessinées par-dessus sans tenir compte de la profondeur). `banc/planches.py`, la version Blender, est écrite mais n'a JAMAIS tourné : la file des rendus était pleine, le pilote a demandé de s'en passer.
- Mes contrôles n'ont pas tourné dans Studio : tout vient du vrai module joué dans un faux moteur (`banc/`), avec la boucle de la vue en main recopiée d'ArenaJeu.
- Les sons : jamais écoutés, seulement calés sur `contacts.json` (35 contacts, 10 ms au plus).
- La carte émissive : le modèle n'était pas fini de peindre ; si la carcasse n'a pas de SurfaceAppearance, le module continue sans.
- Le rendu réel du néon, de la petite lumière et du flou des particules ; le coût sur téléphone.
- L'arme vue chez les autres joueurs : éclat du tir seulement, comme les autres Sheriffs.

## Le banc (`banc/`)
`banc.py` (preuves, écrit `controle.txt`) · `chocs.py` (collisions, écrit `chocs.txt`) · `apercu.py` (les planches livrées, sans Blender) · `planches.py` (la même chose dans Blender, jamais lancée) · `gestes.py` (chorégraphie) · `jeu.lua`, `moteur.lua`, `lua.py`, `scenes.py`, `maths.py`, `calques.py`, `pieces.py`, `poses_chocs.py`, `geometrie.py`.
