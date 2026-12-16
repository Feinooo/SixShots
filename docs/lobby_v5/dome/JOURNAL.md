# Journal de l'agent DÔME (LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_DOME.md`. Fichiers : `blender/lobby/v5_dome/`, scène Blender `LV5_Dome`, préfixe
`LV5_Dome_`. Si tu reprends : lis ce journal en entier, puis « OÙ J'EN SUIS ».

## OÙ J'EN SUIS
| Étape | État |
|---|---|
| 1. Lecture contrat, COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt, état des lieux, toit v4, PLAN.md v1 + v2 | fait |
| 2. Conception (forme, hauteurs, raccord murs z = 20) | fait (voir « Choix ») |
| 3. dome.py (direct + headless : bilan, verifs, export, rendus) | fait |
| 4. Construction en direct dans LV5_Dome | fait (23 644 triangles, 14 MeshParts, 18 marqueurs, 15 collisions en fil de fer) |
| 5. Ciel (6 faces + ciel.json) | fait (contrôle de convention OK, écart 0,002) |
| 6. Collisions + verifs.txt (étanchéité, triangles) | fait (60 000 rayons : 0 fuite) |
| 7. Rendus + 3 tours d'auto-critique | fait (rendus finaux en arrière-plan) |
| 8. FBX + dome_donnees.json + .blend sauvé | fait |
| 9. COMPTE_RENDU.md | fait |

## Choix (décidés seul, le user ne suit pas en direct)
- Contraintes de PLAN.md (LOBBY 3D v1) : rien du dôme sous z = 20 dans le polygone des murs ; face intérieure du dôme
  >= 24 partout (r <= 45 : sapin jusqu'à 22) ; suspensions >= 23 ; collision qui démarre <= 19,8 DANS l'épaisseur des
  murs et monte sans trou jusqu'à fermer le dessus. Gorge lumineuse chaude des murs (18,8 -> 20) = à lui.
- Forme (de bas en haut) : bandeau vitré continu z 20 -> 26 (meneaux graphite <= 6,5, givre en bas) ; couronne plate
  z 26 -> 27,4 (dessous bois, bord champagne, 2 filets lumineux) ; coupole de verre ronde r 42,8 / z 27,6 -> oculus
  r 7,5 / z 50 (profil elliptique, 68° au pied, plat en haut) ; résille de losanges (2 x 24 nervures en spirale, 15 rangs
  de nœuds, losanges qui rétrécissent vers l'oculus) ; lanterne de verre au-dessus de l'oculus (sommet z 53,5).
  Pourquoi : le v4 était « cartoon » (anneau orange, poutres bleues) ; ici = verrière d'hiver moderne, claire, on voit le
  ciel partout ; le bandeau vitré fait « flotter » la coupole et montre les montagnes à hauteur d'œil vers le haut.
- Sculpture « astrolabe d'hiver » (centre z 37,5) : halo fixe r 10,5 pendu à l'oculus par 6 câbles + 2 anneaux inclinés
  qui tournent lentement en sens contraires (70 s et 52 s par tour) + cristal de glace qui pivote (36 s), tous pivots au
  même point (0, 37,5, 0) Roblox, axe vertical, attribut Axe = "0,1,0".
- 6 grappes de 3 globes givrés lumineux (r 27,5, caps 30 + 60k, bas des globes >= 30,9). Marqueurs Lumiere_Toit_1..6
  (Portee 24, Eclat 0,9) : 6 lampes = le budget (<= 6). Pas de 7..12 : Lumiere.lua fait la cascade avec ce qu'il trouve.
  `lumieres` du JSON = vide (sinon lumières en double avec Lumiere.lua).
- Puits_Lumiere gardé (sous le cristal, z 34,8, 6 x 6) : rayon doux + poussière qui brille (Lumiere.lua).
- Neige posée DEHORS : congère sur la couronne, petites congères dans le bas des losanges peu pentus (< 40°), neige
  autour de la lanterne. Famille « neige » (la même que l'agent NOËL).
- Neige qui tombe : 5 zones d'émetteurs (marqueurs Marqueur_Dome_Neige_*) dans `effets` du JSON ; ~150 particules/s
  au total, durée de vie réglée pour s'effacer avant le verre ; texture flocon maison.
- Fermeture : 14 boîtes invisibles (une par pan, w -7,5 -> -0,2 = dans l'épaisseur des murs, chevauchées aux coins,
  z 19,5 -> 58) + couvercle z 55 -> 58 au-dessus de tout. Aucun visuel n'a de collision. La caméra (zoom max 20) ne
  les touche jamais en jeu normal ; les clics des vitrines non plus (elles sont plus bas que la caméra).
- Ciel : « heure bleue » d'hiver procédurale (ciel.py, Cycles) : dégradé marine -> bleu clair, lueur pêche au sud-ouest
  par un col bas, aurore discrète au nord (au-dessus du portail PLAY), étoiles fines, montagnes enneigées (champ de
  hauteur en anneau 420 -> 2400 studs). Convention des faces Roblox vérifiée par 2 sources + contrôle par reprojection
  (3 vues, écart moyen 0,002). Ft = nord (portail PLAY), Lf = est, Bk = sud, Rt = ouest.

## Journal daté
- 2026-12-13 : début. Pas de PLAN.md de l'agent LOBBY 3D encore -> enceinte v4 (14 pans, `PANS`), haut des murs z = 20.
- 2026-12-13 : PLAN.md v1 lu (murs 0 -> 20, gorge 18,8 -> 20, hauteurs libres, raccord de la collision). Conception.
- 2026-12-13 : ciel.py écrit ; 3 tours d'aperçus (montagnes en « rideaux » -> vrai relief ; trop pointu -> adouci ;
  vallée orange -> brume bleue). 6 faces 1024 rendues, contrôle de convention OK, panorama rendus/ciel.png.
- 2026-12-13 : dome.py écrit ; 34 788 triangles au 1er bilan -> allégé (filets lumineux en 1 face, globes moins
  découpés, neige plus simple) -> 25 016. Construit en direct dans LV5_Dome en 5 appels courts (scène affichée
  inchangée : Wyrmfire_Sheriff).
- 2026-12-13 (reprise après coupure du pilote) : fichiers relus, rien à moitié écrit. PLAN.md v2 relu (pilastres
  d'angle, gorge en saillie 0,55, texture bois LV5_bois_couleur tuile 4 studs) : UV du bois en studs / 4, le fil suit le
  cercle. Collision du dôme passée à w -7,5 -> -1,2 (r >= 45,2 partout : gabarit du sapin respecté à la lettre, même
  sur le pan Jouer à 44). Bavette extérieure de la couronne refaite (ne pend plus derrière le verre).
- verifs.txt : 23 644 triangles, 14 MeshParts (max 5 760), 6 lampes, 5 émetteurs (~710 flocons au plus), rien sous
  z = 20, suspensions dès 30,7, raccord OK, 60 000 rayons + tour complet : 0 fuite.
- Auto-critique 1 (rendus rapides) : verre blanc laiteux, on ne voit pas le ciel -> Cycles voyait les 2 peaux du verre
  (Roblox n'en montre qu'une) : faces de dos rendues invisibles, opacité = 1 - Transparency. Montagnes géantes en vue
  extérieure (ce sont des objets à 420 studs) -> vue extérieure sans montagnes (dans Roblox le ciel est à l'infini).
- Auto-critique 2 : verre 0,62 -> 0,70 (plus de ciel, étoiles, aurore) ; congères sur le verre = petits triangles blancs
  trop réguliers -> une case sur deux, pente < 34°, tailles variées ; globes trop petits vus du sol -> + 30 %.
- Auto-critique 3 : vue « ensemble » avec la planche de LOBBY 3D (copiée en arrière-plan, son dôme provisoire
  retiré) : bandeau vitré, couronne champagne, gorge des murs et pilastres se répondent ; la salle reste claire et
  chaude ; fermé (collisions vérifiées). Rendus finaux 1600 x 900.
- Scène LV5_Dome remise à jour en direct (3 appels < 7 s) + LV5_Dome.blend sauvé (libraries.write, 0,57 Mo, relu en
  arrière-plan : 1 scène, 14 maillages du dôme).
- FBX exporté et relu (14 objets aux bons noms, à la bonne place, UV partout).
- Rendus finaux relus (plafond, plafond_zenith, plafond_bord, ensemble, exterieur) ; aperçus effacés. COMPTE_RENDU.md écrit. Mission du DÔME finie.
