# ANDROMEDA, le Sheriff : notes pour le pilote

`AnimsSheriffAndromeda.lua` → ReplicatedStorage, ModuleScript `AnimsSheriffAndromeda`. La fiche `Andromeda` de `SkinsPremium` et la ligne `EFFETS` de `CouleursSkins` existent déjà.

- **Sons** : tous remplis (`SA_...` d'`identifiants.json`, plus la détonation commune en secours). Le tir passe par `TirsSkins.jouer("Andromeda", vol)`. Rien à remplir.
- **Images** : toutes remplies. `M.IMAGES.etoile` = `AN_Etoile` (101736572569301, déjà envoyée pour le finisher). Remise à 0, l'étoile devient un losange (`PI_Poussiere`) : lisible, moins « ciel ».
- **Carte émissive** : à l'installation, `emissif = { force = 0, teinte = (255, 255, 255) }` avec `Andromeda_Emissif_Gris.png` (c'est elle que montrent mes planches). Le module écrit ensuite `EmissiveStrength`
  (0,10 à 1,90) et `SurfaceAppearance.Color`. Si les galaxies brillent en blanc au lieu de leurs couleurs, prendre `Andromeda_Emissif.png` (en couleurs), teinte blanche aussi.
- **Attributs attendus** sur l'arme : `AxeGalaxie_G`, `AxeGalaxie_D`, `AxePlanete` (repères de la fiche). S'ils manquent, le module prend les valeurs de la fiche, à l'échelle 8,389.

## Teintes repères (5), toutes déjà couvertes par la ligne `ANCRES.Andromeda`
| Teinte | Rôle |
| --- | --- |
| 96, 168, 226 | bras de la galaxie ; traînée de la balle, éclat du tir (`bras`) |
| 232, 118, 150 | nébuleuse : une étoile sur trois des bras (`nebuleuse`) |
| 255, 226, 178 | noyau des galaxies, étoiles du cœur (`noyau`) |
| 244, 206, 128 | nœuds des constellations, reflets d'or (`or_clair`) |
| 176, 206, 235 | étoiles lointaines ; pas de repère à elle, suit le plus proche (`bras`, pas essayé) |

Les quatre premières et la dernière sont celles du karambit et du finisher. Rien à ajouter.

## Réglages, en haut du module
| Constante | Ce qu'elle fait |
| --- | --- |
| `FORCES`, `CLARTE` | par kill (0 à 5) : force émissive et clarté de la peinture, par groupe de pièces |
| `VITESSES`, `GALAXIE` | par kill : degrés par seconde des anneaux, de la planète, de la galaxie |
| `ELAN_TIR`, `ELAN`, `TOURBILLON` | l'élan donné par un tir, par un kill, et le temps pour se calmer |
| `SPIRALES` | par kill : les étoiles qui s'ouvrent en deux bras autour de la galaxie de la hanche |
| `NOTES`, `CONSTELLATION` | moments des battements et des constellations : ceux de `contacts.json`, ne pas changer seuls |
| `DERIVE` | à 5 kills, une étoile toutes les 0,75 s |
| `LUMIERE` | petite lumière du gyroscope (1,3 stud, sans ombre) ; tout à 0 = coupée |

L'inspection et les deux attentes sont **écrites par `banc/gestes.py`** entre les repères `<GESTES …>` : changer là-bas, relancer, puis `banc/banc.py`.

## Coût (arme en main seulement)
- Avec la vue : 18 petits porteurs d'étoiles réutilisés (un émetteur chacun), 4 noyaux, 20 nœuds (branchés au 4e kill seulement), 1 lumière.
- Pendant un tir, un kill, une inspection : rien de créé, à part les sons de la banque commune. Au repos : 0 étoile jusqu'à 4 kills, 3 au plus à 5.

## Choix à connaître
1. **La planète tirée s'éteint, elle ne disparaît pas** : le joueur voit surtout les chambres qui viennent de tirer, les vider ne montrait que des trous.
2. **Les deux anneaux tournent chacun sur son axe** et se calent dans le même plan aux temps forts (sortie 0,40 ; inspection 1,32 ; ronde 1,95 ; alignement 1,38 ; recharge 1,36).
3. **Le tour de barillet de l'inspection est mené par le module**, pas par `def.barillet` : relancée au milieu, l'inspection faisait sauter le barillet.
4. **En visée** : ni étoile ni constellation qui bouge, seulement l'éclat de la bouche ; vu de derrière, le gyroscope est caché par l'arme, on lit les galaxies des hanches et le chien.
5. Le 5e kill de la banque commune joue 15 % plus fort : retiré ici (la montée est dans les fichiers).

## À essayer en jeu, dans l'ordre
1. Série 0 → 5 au repos, sur une carte claire (SANDBAR) puis sombre (GRIDLOCK, SNOWGLOBE). Si les galaxies virent au blanc avec le halo de l'écran, baisser `FORCES.Hanches` et `FORCES.Croissant` de 2 à 5 kills (essayer 1,1).
2. Le kill 4 : les nœuds d'or doivent suivre les traits peints, sans contour noir. Sinon monter 0,06 dans `voile`.
3. Six tirs d'affilée : une planète s'éteint à chaque coup ; puis la recharge, une note par planète.
4. Inspection : V plusieurs fois, coupée par un tir, par la visée, par la recharge.
5. Les sons : calage, et volumes `VOL` (je ne les ai pas écoutés).
6. Une couleur à 10 Robux (Red Giant) : étoiles et noyau doivent prendre ses teintes.

## Pas vérifié
- Rien n'a été vu dans Roblox : lumière, halo, contour, particules et flou viennent de mon rendu de contrôle.
- Les couleurs à 10 Robux : aucune essayée avec ce module.
- Que `EmissiveStrength` et `SurfaceAppearance.Color` s'écrivent bien en cours de partie (les écritures sont protégées : en cas de refus, le ciel reste comme à l'installation).
- Le téléphone : aucune mesure d'images par seconde.

## Le banc (`banc/`, Python de Blender, `-I -B`, sans ouvrir Blender)
`banc.py` → `controle.txt` (2 minutes) ; `bash planches.sh <enveloppe python> <dossier>` → toutes les planches ; `apercu.py <dossier> scène:t1,t2` → une seule. Si le modèle ou sa peinture change : `points.py` dit
de combien chaque dessin s'est déplacé (au-delà de 0,5 mm, recopier la ligne dans `GRANDE`, `PETITE` ou `NOYAUX`), puis `banc.py`.

État du modèle utilisé : maillage de 4 h 23, cartes de 4 h 25, fiche et FBX de 4 h 10 (2 janvier). L'agent du modèle y travaillait encore : si un FBX plus récent arrive, relancer `points.py` et `banc.py` (3 minutes).
