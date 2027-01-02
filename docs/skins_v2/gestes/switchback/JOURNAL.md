# JOURNAL : gestes du Sheriff SWITCHBACK

Dossier : `docs/skins_v2/gestes/switchback/`. Ordre : `banc/gestes.py` (écrit les clés de la main dans le module) -> `banc/scenes.py` (joue le vrai module) -> `banc/banc.py` et `banc/chocs.py` (preuves) -> `banc/planches.py` (planches, sans Blender).
Python de Blender seul, `-I -B`. La LuaJIT est celle d'OBS (simplement chargée).

## OÙ J'EN SUIS
- [x] 2027-01-02, lectures finies, module écrit, il tourne dans le banc.
- [x] trois tours d'autocritique  - [x] preuves  - [x] planches finales  - [x] NOTES.md  - [x] fiche.json relue (03:46, le repère `Bout` n'a pas bougé)  - [x] identifiants des 12 sons remplis

## Décisions
1. Les arcs et l'éventail sont accrochés à la poignée, pas à la caméra : l'arc est alors un vrai cercle autour du pivot, sans retard d'une image.
2. À la hanche, le bout des bras passe à 35 px (gauche) et 66 px (droit) du réticule pendant un tour complet. Au kill, le gauche ne fait donc pas le tour : il s'ouvre en éventail SOUS le canon et se referme ; le droit fait le tour.
3. Le rendu prend les triangles et la peinture de l'agent du modèle (`_cache/libre.npz`, `peindre_switchback.py`), lus seulement.
4. Le tour autour de l'index est fait par le module, dans un plan penché de 45 degrés. La clé `tour` du jeu faisait traverser l'avant-bras de 2,20 à 2,30 s, quelle que soit la pose de la main (16 poses essayées).

## Tour 1 : ça vit, mais on ne peut pas compter
- **Ça vit ?** Oui : la sortie se lit, les arcs sont propres, le 5e kill ressemble à un éventail.
- **Défauts** : kills 1 à 4, les premiers traits étaient cachés derrière le bras au repos ; une marche se voyait entre les trois morceaux d'un arc ; traits trop gros ; des grains du tir passaient sur le réticule ; aucune étincelle à la sortie.
- **Corrigé** : angle du premier trait et écart réglés par rang ; force différente à chaque bout d'un morceau ; traits plus minces, en pointe ; grains resserrés, poussière enlevée ; étincelle plus petite et plus basse.

## Tour 2 : la moitié des belles choses était cachée
- **Ça raconte ?** La pose « crosse » (nez en bas) montrait surtout l'avant-bras. Les bras, pendants pendant la recharge, disparaissaient derrière le barillet sorti. L'éventail s'éteignait avant qu'on ait compté.
- **Corrigé** : flanc droit tout près, puis l'arme est fouettée d'un flanc à l'autre et les bras partent avec l'élan ; recharge, les bras se dressent en V au-dessus du canon ; l'éventail tient plus longtemps et s'épaissit avec la série ; attente B, battements plus hauts.

## Tour 3 : les règles, mesurées
- **Ça gêne ?** Attente A : le bout du bras passait PILE sur le réticule (0,68 s). L'arme se cale maintenant à droite et plus bas, le bout passe à 100 px. Un arc passait à 54 px à la recharge : 65 maintenant.
- **Le tour de l'index** traversait l'avant-bras : plan penché, 0,15 stud de marge. En prime, on y voit la lame et les deux manches de la crosse en entier, et il s'arrête net dans la paume.
- **5e kill** : le septième trait naissait 19 ms en retard et restait à moitié éteint (trop près du réticule). Éventail resserré (15 degrés entre deux traits) : les sept se comptent.
- **Reflet du biseau** : sa tête était coupée net, elle est fondue.

## Preuves (`banc/controle.txt`, `banc/chocs.txt`)
Tout passe : quatre cadences d'image, retour exact à 0, 70 contacts à 10 ms au plus, aucune collision, rien de mobile au-dessus de la mire, geste coupé repris en 0,10 s.
