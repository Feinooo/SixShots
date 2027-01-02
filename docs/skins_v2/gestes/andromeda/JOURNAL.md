# JOURNAL : gestes du Sheriff ANDROMEDA (`AnimsSheriffAndromeda.lua`)

Relançable depuis ce seul fichier. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`, `docs/bundles/CONTRAT_GESTES.md`. Forme suivie : `src/ReplicatedStorage/AnimsSheriffLastTrain.lua`.

## OÙ J'EN SUIS

- [x] lectures
- [x] banc : rendu sans Blender avec le vrai maillage et les vraies cartes (`maillage.py`, `rendu.py`), places des dessins (`points.py`)
- [x] banc : vrai module dans LuaJIT (`lua.py`, `jeu.lua`, `scenes.py`), preuves (`banc.py` → `controle.txt`)
- [x] module, gestes (`gestes.py`), critique (5 tours), planches, NOTES.md
- [ ] au pilote : installer, essayer en jeu (liste dans NOTES.md)

## Décisions

- Gyroscope : trois angles indépendants, chaque anneau sur son axe de la fiche. (Une vraie suspension, l'un porté par l'autre, empêchait de les caler exactement dans le même plan.) Aux temps forts, `saut` les amène
  dans leur plan commun. Pièces posées par `piece.o`, pas par les extras, que le jeu fond en 0,08 s quand on relance.
- La planète tirée reste dans sa chambre mais s'éteint (émissif 0, carte assombrie).
- Les constellations d'or ne sont pas dans la carte émissive : au 4e kill, de petites pièces néon se posent sur leurs nœuds.
- Un ciel éteint est aussi assombri (`CLARTE`) : en plein jour, l'émissif seul ne montrait pas la progression.
- Le tour de barillet de l'inspection est mené par le module (`tournerBarillet`) : celui du jeu sautait de 0,22 stud quand on relançait.
- `M.tirDistant` rend `false` : le tir entendu chez les autres reste le tir commun (règle d'équité écrite dans `TirsSkins`).

## Pièges

- `_cache/geo.npz` du modèle ne garde que les faces dessinées : flancs droits et cartouches 2 à 6 refaits par `maillage.py`.
- Une pièce néon à transparence 0 reçoit le contour noir de l'arme : jamais sous 0,06.
- Une pose suivie d'un retour au repos file au-delà (courbe du jeu) : deux clés égales à l'arrivée pour un arrêt net (inspection, 4,25).
- Le tour autour de l'index passait dans le bras : il se fait de biais (lacet −0,62 → −0,84). Mesuré : 0 image sur 301.
- Le dépliage du modèle a changé à 4 h 23 : `points.py` part maintenant des places en trois dimensions, plus des pixels de la carte. Écarts trouvés : 0,4 mm au plus, recopiés ; la vis dorée du pontet dépasse de 1,1 mm,
  le nœud posé dessus était caché, remonté.
- Une étoile près du gyroscope est à moins de 150 px du réticule, donc refusée : les reflets des attentes et de la sortie sont posés en dessous.

## Tours de critique (sur les planches)

1. La série ne se voyait presque pas → émissif plus fort, peinture assombrie tant que c'est éteint. Inspection vue de dessus, croissant écrasé → arme plus haute, plus près, roulis inverse. Étoiles trop petites → agrandies.
   Canon dans le bras pendant le tour → tour de biais.
2. Les anneaux calés n'étaient pas dans le même plan → angles indépendants et plan commun. Les six planètes de l'inspection passaient trop vite → un tour de barillet qui ralentit, une planète par note.
3. Kill : des paillettes éparses, pas une galaxie → deux bras, grosses étoiles dorées dedans, petites et bleues dehors ; au 5e, une seconde spirale plus large à 0,33 s. Éclat de bouche blanc-jaune → bleu des bras.
   Étincelles du tir invisibles (refusées par la règle des 150 px) → posées sur le croissant, le barillet, la hanche.
4. (preuves) Anneaux trop brusques à la sortie → élan réduit ; barillet qui sautait à la relance → mené par le module ; arme calée 42 ms après le son → arrêt net ; éclats de l'alignement absents → déplacés.
5. (gros plans, ombre, sans l'image de l'étoile) Nœuds du flanc droit en pointillé sur la silhouette → enfoncés d'un demi-millimètre (encore un peu visibles). Ombre et remplaçant de l'étoile : lisibles, rien changé.
