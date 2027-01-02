# SWITCHBACK, le Sheriff : notes pour le pilote

`AnimsSheriffSwitchback.lua` → ReplicatedStorage, ModuleScript `AnimsSheriffSwitchback`. Rien d'autre à installer : le registre (`SkinsPremium`), le tir (`TirsSkins`) et les repères de couleur (`CouleursSkins`) ont déjà leur ligne.

- **Modèle** : `SheriffMesh_Switchback`, pièces `Manche_G`, `Manche_D`, `Barillet`, `Barillet_Cartouche_1` à `_6`, `Grue`, `Chien`, `Detente`. Il faut les repères `Marqueur_AxeManche_G` et `_D` (sinon le module prend les valeurs de la fiche).
- **Sons** : les 12 `SS_...` sont remplis d'après `identifiants.json`. `SS_Tir` passe par TirsSkins ; s'il ne répond pas, la détonation commune part à 3,0.
- **Images** : aucune nouvelle (l'étincelle est celle du couteau, `sparkles_main.dds` ; le tir prend `PI_Fumee`, `PI_Eclair`, `PI_Flamme`, `PI_Lueur`).

## Teintes repères (3)
| Teinte | Rôle |
| --- | --- |
| 214, 226, 232 | l'argent : arcs, traits de l'éventail, traînée de la balle, bord de l'éclat du tir ; identique au couteau |
| 240, 246, 248 | l'éclat : étincelle du « clac », reflet du biseau, cœur du tir ; identique au couteau |
| 190, 200, 206 | fumée des douilles, souffle du tir (neutre) |

`ANCRES` a déjà `{ 214, 226, 232, "arc" }` : c'est le seul repère nécessaire. À regarder avec une couleur à 10 R$ : la fumée (190, 200, 206) est tout près de « vis » (190, 196, 202), elle pourrait en prendre la teinte. Si ça se voit : `{ 190, 200, 206, "garde" }`.

## Ce qu'on voit
- **Sortie (0,85 s)** : les deux bras plongent, passent par l'avant, par-dessus le canon, et claquent à 0,400 s, pile quand l'arme se cale. Main : même trajet que les autres Sheriffs.
- **Inspection (V, 4,40 s)** : flanc lame ; flip du bras gauche (clac 0,78), du droit (1,06) ; la lumière file sur le grand biseau (1,50) ; tour autour de l'index, où l'on voit la lame et les deux manches de la crosse en entier, arrêté net dans la paume (2,55) ; flanc droit tout près, le barillet passe six crans ; les deux bras décalés, CLAC ensemble (3,74).
- **Recharge (2,00 s)** : les bras se dressent en V quand le barillet sort, tressaillent à chaque cartouche, finissent leur tour par l'avant et claquent à 1,56.
- **Tir** : clac gauche à 0,045, clac droit à 0,095 (10 et 13 degrés à la hanche, 5 au plus en visée).
- **Kills 1 à 5** : le bras gauche s'ouvre sous le canon et laisse 1, 2, 3, 5, 7 traits, le droit fait son tour. Kill en visée : rien, sauf si on baisse l'arme dans les 0,35 s. Après 5 : comme le 5e, rien de spécial.
- **Attentes** : A, un bras fait un tour tout seul ; B, les deux battent la mesure, puis le biseau brille.

## Réglages, en haut du module
| Constante | Ce qu'elle fait |
| --- | --- |
| `ARRET = 0.45` | vitesse qui reste au bras quand il claque : plus haut = plus sec |
| `rebond` (5,5 puis 1,6 degrés) | le petit rebond |
| `LARGE`, `FORCE` | largeur et force des arcs |
| `LARGE_TRAIT`, `LARGEUR`, `LONGUEUR`, `TENUE` | les traits de l'éventail, selon la série |
| `PREMIER`, `ECART` | angle du premier trait, angle entre deux |
| `RETICULE`, `RETICULE_TRAIT` | distances (px) où les arcs et les traits s'effacent |
| `OUVERT` | angle des deux bras pendant la recharge |
| `INSP.tour.penche = 45` | le plan du tour autour de l'index : à moins de 20, le canon retraverse l'avant-bras |

Inspection et attentes : **écrites par `banc/gestes.py`** entre les deux repères `<GESTES …>`. Changer là-bas, relancer.

## Écarts avec la consigne
1. **Éventail sous le canon** : au-dessus, le bras gauche passerait à 35 px du réticule. Les arcs et les traits restent à 65 px au moins ; ce ne sont pas des particules, elles, elles restent à 150 px.
2. **Tour autour de l'index fait par le module**, pas par la clé `tour` du jeu : celle-ci fait passer le canon dans l'avant-bras (vrai pour LAST TRAIN et le Pirate).
3. **À la sortie et à la recharge**, un bras passe près du réticule une ou deux images : c'est toute l'arme qui y passe, le trajet de la main étant imposé.

## À essayer en jeu, dans l'ordre
1. La sortie, dix fois : le flip se lit-il, et le clac tombe-t-il pile ?
2. Kills 1 à 5 à la hanche : compter les traits. Trop pâles au soleil : `LARGE_TRAIT` x 1,3, puis `LightEmission` (0,35) dans `fabriquer`.
3. Les arcs (des Beam) : si leurs trois morceaux se voient, mettre `LARGE` à une seule largeur.
4. Tir rapide en visée : les bras ne doivent pas distraire.
5. V plusieurs fois de suite, et coupé par un tir, la visée, la recharge.
6. Une couleur à 10 R$.
7. Le tir et le kill ensemble, puis avec le finisher : au casque, est-ce que ça sature ?

## Pas vérifié
- Rien n'a tourné dans Studio : tout vient du vrai module joué dans un faux moteur, avec la boucle de la vue en main recopiée d'ArenaJeu.
- Planches : vrais triangles et vraie peinture du modèle, mais lumière, arcs et particules imités. Les petits points clairs aux raccords des arcs viennent sans doute du rendu d'essai (bouts ronds) : à regarder en jeu.
- Les sons : jamais écoutés, seulement calés sur `contacts.json`.
- Le coût sur téléphone (14 Beam éteints au repos, 13 allumés au plus pendant un 5e kill).
- L'avant-bras est un bloc : les doigts n'existent pas dans le banc.

## Le banc (`banc/`)
`banc.py` (preuves → `controle.txt`) · `chocs.py` (collisions → `chocs.txt`) · `planches.py` (toutes les planches, ~2 min) · `rendu.py` (une scène à la demande) · `gestes.py` (chorégraphie) · `scenes.py`, `lua.py`, `jeu.lua`, `moteur.lua`, `maths.py`, `calques.py`.
