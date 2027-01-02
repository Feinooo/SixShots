# BLACKTHORN, les gestes : notes pour le pilote

## À brancher
| Fichier | Où |
| --- | --- |
| `couteau/AnimsBlackthorn.lua` | ReplicatedStorage, ModuleScript `AnimsBlackthorn` (fiche `Couteaux.M.FICHES.Blackthorn` : déjà là) |
| `sheriff/AnimsSheriffBlackthorn.lua` | ReplicatedStorage, ModuleScript `AnimsSheriffBlackthorn` (fiche `SkinsPremium.M.FICHES.Blackthorn` : déjà là) |

- **Recopier aussi le couteau** s'il est déjà dans `src/` : depuis, `FORGE.sombre` est passé de 0,45 à 0,75 (le biseau rouge tournait au rose). Rien d'autre n'a changé.
- **Identifiants** : `docs/skins_v3/outils/poser_ids.py` les remplit (les 12 `ST_*` sont encore à 0 ici ; les `KT_*` sont repris de `src/`). Volumes : ceux de `audio/skins_v3/SONS.md`.
- **Modèles** : couteau, l'attribut `AxePivot` (repère `Marqueur_AxePivot`, 0,0,0). Sheriff, la pièce `Baionnette` et le repère `Marqueur_AxeBaionnette` (sinon le module prend les valeurs de la fiche).
- **Carte de braise** : `Blackthorn_Emissif_Gris.png` sur `Teinte_Lame` (couteau), `Corps_Canon` et `Baionnette` (Sheriff) ; `EmissiveTint` (255, 96, 28), `EmissiveStrength` **0** au repos. Sans carte, rien ne casse : pas de rouge à 5 kills, c'est tout.
- **Couleurs** : les cinq teintes des modules sont déjà dans `ANCRES`, rôle « garde » : étincelles et braise restent orange dans les quatre couleurs.

| Teinte | Rôle |
| --- | --- |
| 255, 236, 190 | le point chaud de la meule, le cœur du tir |
| 255, 158, 62 | l'étincelle, la flamme du tir, la traînée de la balle |
| 226, 84, 30 | l'étincelle qui meurt |
| 236, 240, 244 | la lumière qui file sur un biseau (Sheriff) |
| 206, 200, 188 | fumée des douilles, souffle du tir (Sheriff) |

## Ce qu'on voit : le couteau
- **Sortie (0,67 s, on frappe dès 0,16)** : la main monte, couteau tête en bas ; la paume se retourne, la lame jaillit et se couche. Vitesse de la vidéo.
- **Inspection (3,00 s)** : prise inversée, le plat le long de l'avant-bras, la main monte et montre le fil, retour. Chaque pose une seule fois.
- **Coups (0,78 s, imposé)** : 1, la lame traverse l'écran de haut en bas ; 2, l'estoc, le poing s'arrête au centre.
- **Attentes** : A (1,20 s), un tour dans la paume ; B (1,30 s), le pouce essaie quatre dents.
- **Kills** : un trait de feu court sur le fil (0,24 à 0,55 s selon la série) et jette des étincelles ; à 5 et plus, le biseau rougit une seconde.

## Ce qu'on voit : le Sheriff
- **Sortie (0,60 s, on tire dès 0,40 comme tous les Sheriffs)** : la baïonnette claque ouverte à 0,30, se recouche à 0,50. Jusqu'à 0,40 s, la main fait le trajet des autres Sheriffs, au même moment.
- **Inspection (2,80 s)** : flanc, baïonnette ouverte ; la lumière file sur le canon ; l'arme dressée comme un couteau ; le dos, le barillet passe six crans ; un coup de poignet la recouche.
- **Recharge (2,00 s, imposée)** : main et barillet mot pour mot ceux des autres premium ; le barillet se ferme, la baïonnette claque (1,50) et se recouche (1,70).
- **Attentes (1,20 s)** : A, un tour autour de l'index, elle claque ; B, elle s'ouvre cran par cran.
- **Tir** : à la hanche, elle saute de 12 degrés au plus et retombe à 0,055 s. **En visée, elle ne bouge jamais** : son angle est à 0 dès la moitié de la visée, même si on vise en plein geste.
- **Kills** : la meule du couteau sur le canon (0,18 à 0,40 s) ; elle tombe de 42, 62, 80, 96, 112 degrés et se recouche d'un CLAC ; à 5 et plus, les deux biseaux rougissent une seconde. En visée, rien.

## Réglages, en haut de chaque module
| Constante | Ce qu'elle fait |
| --- | --- |
| `MEULE`, `DEBIT` | durée du passage, étincelles par seconde, selon la série |
| `FORGE` | la braise : montée, tenue, descente ; `force` = la lueur, `sombre` = l'acier qui s'assombrit autour (1 = noir) |
| `RETICULE` | distance (px) sous laquelle aucune étincelle ne vit |
| `TOMBE`, `REFERME`, `GERBE` (Sheriff) | angle de la baïonnette, moment du CLAC, étincelles du CLAC |

Gestes : **écrits par script**. Couteau : `couteau/choregraphie.py`, puis `bash py.sh gestes.py`, `controler.py`, `verif_moteur.py`. Sheriff : `sheriff/banc/gestes.py`, puis `banc.py` (preuves → `controle.txt`), `chocs.py` (collisions → `chocs.txt`), `planches.py`.
Si le FBX du couteau change : `points_modele.py` d'abord.

## Écarts assumés
1. **Coup 2** : pointe relevée de 10 degrés par rapport à la vidéo, main reculée sur le manche. Sans ça, le poing en bloc cachait toute la lame.
2. **Coups 1 et 2** décalés de 110 à 150 px vers la droite : dans la vidéo ils passent à gauche du centre, chez nous ils passent par le réticule.
3. **Inspection** : la vidéo montre chaque pose deux fois, nous une seule (3,00 s demandées) ; les poses tenues sont raccourcies, les passages gardent la vitesse de la vidéo.
4. **Point chaud de la meule du Sheriff** : à 77 px du réticule au plus près, parce qu'il est posé sur l'arme. Les étincelles restent à plus de 150 px.

## À essayer en jeu, dans l'ordre
1. Couteau : sortie dix fois, puis les deux coups enchaînés. Trop rapide ou trop lent par rapport à la vidéo ?
2. Inspection du couteau, puis V plusieurs fois de suite et coupée par un coup.
3. Sheriff : sortie dix fois ; la baïonnette se voit-elle claquer, et le son tombe-t-il pile ?
4. Kills 1 à 5 avec les deux armes, au soleil et à l'ombre. Rouge trop pâle : monter `force`, puis `sombre`.
5. Viser en plein milieu de l'inspection et d'un 5e kill : la baïonnette doit être couchée avant que la mire soit en ligne.
6. Une couleur à 10 R$.

## Pas vérifié
- Rien n'a tourné dans Studio : les vrais modules ont été joués dans la LuaJIT, avec le vrai `Couteaux.lua` et la boucle de la vue en main d'ArenaJeu recopiée.
- Planches et films : vrais triangles et vraies textures, mais lumière, braise et étincelles imitées. La force du rouge est à régler en jeu.
- Les sons avec les gestes : jamais écoutés, seulement calés sur `contacts.json`.
- Le coût sur téléphone. L'avant-bras est un bloc : pas de doigts.
