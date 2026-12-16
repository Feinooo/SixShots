# Journal de l'agent FONTAINE (mission LOBBY v5)

Contrat : `docs/lobby_v5/CONTRAT_FONTAINE.md`. Fichiers : `blender/lobby/v5_fontaine/`, `docs/lobby_v5/fontaine/`,
scène Blender `LV5_Fontaine` (préfixe `LV5_Fontaine_`), module client NEUF
`src/StarterPlayerScripts/ClientLobby/LobbyFontaine.lua`.
Si tu reprends : lis ce journal en entier, puis « OÙ J'EN SUIS », relis `docs/lobby_v5/lobby3d/PLAN.md` s'il existe.

## OÙ J'EN SUIS
| Étape | État |
|---|---|
| 1. Lecture (contrat, COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt, état des lieux, fontaine v4) | fait |
| 2. Conception (dessin, dimensions, ce qui est FBX / ce que le code crée) | fait (voir plus bas) |
| 3. Textures d'eau maison (numpy) + son d'eau maison (synthèse) | fait (textures_eau.py, son_eau.py) |
| 4. fontaine.py (direct + headless) : géométrie, matériaux, marqueurs, JSON, FBX, .blend | fait (v2 du dessin) |
| 5. Construction en direct dans LV5_Fontaine | fait (42 objets, .blend sauvé) |
| 6. Rendus (face, trois_quarts, detail_eau, nuit) + 3 tours d'auto-critique | fait (96 spp, débruitage CPU) |
| 7. LobbyFontaine.lua (eau qui vit dans Roblox) | fait (relu ligne à ligne, équilibre des blocs vérifié) |
| 8. COMPTE_RENDU.md | fait |

## Conception (2026-12-13) : « la Source des six coups »
- Place : pan cap 230, apothème 48 (plan v4, en attendant PLAN.md). Repère du pan : u = vers la droite vu de la place,
  w = vers la place (0 = face du mur), z = haut ; centre u = u_mil du pan. Emprise : 17,2 le long du mur x 10,7 vers la
  place, haut 15,9 (max autorisé 18 x 11 x 18).
- Un MUR D'EAU : stèle de graphite poli encadrée de deux lames d'ivoire (légèrement effilées) qui sortent de l'eau ;
  en haut, un bec en laiton champagne dont la fente lumineuse (LED chaude) lâche une lame d'eau de 12,5 de haut.
- Un BASSIN À DÉBORDEMENT rectangulaire (pierre claire, margelles ivoire à liseré champagne) : l'eau passe par-dessus
  un fil de laiton à l'avant, glisse sur une face graphite et tombe dans une rigole éclairée (LED glacée).
- Au fond du bassin, sous l'eau, un médaillon en BARILLET (anneau champagne cannelé, 6 chambres lumineuses) : les
  6 chambres lancent 6 JETS LAMINAIRES en arc qui forment une couronne (« six coups »). Toutes les ~14 s, une SALVE :
  les jets s'éteignent puis repartent un par un dans l'ordre du barillet (la chambre s'allume, l'eau part, gerbe à
  l'arrivée), puis bouquet des 6 ensemble (plus haut, brume).
- Collisions : rien de haut où monter. Margelles basses (1,32), rigole et bordure (0,42) ; on peut entrer dans le bassin
  (eau aux mollets, éclaboussures sous les pieds) ; la stèle = une colonne de collision jusqu'à z = 20 (aucun dessus).
- Ce qui est dans le FBX : l'architecture (6-7 MeshParts fusionnées par famille). Ce que le CODE crée (eau vivante, d'après
  les marqueurs `Marqueur_Fontaine_*`) : surface du bassin et de la rigole (texture d'ondes qui défile, 2 couches), reflets
  de caustiques au fond, lame du mur d'eau et nappe du débordement (Parts transparentes + textures qui défilent vers le
  bas), 6 jets (Beam FaceCamera à texture qui défile, arcs de Bézier), 6 chambres lumineuses (Neon), particules
  (écume, brume, gerbes, gouttes, pas dans l'eau), 4 lumières qui ondulent, son d'eau en boucle (AudioEmitter).
- Choix technique : PAS de Beam « à plat » (FaceCamera = false) pour les lames d'eau (orientation non documentée) :
  des Parts transparentes avec Textures sur la face avant, orientation sûre. Pas de Glass sur la surface de l'eau
  (le Glass cache les objets transparents derrière lui : on perdrait les caustiques du fond) : SmoothPlastic
  transparent + Reflectance.

## Journal daté
### 2026-12-13
- Démarrage. Lu tout. Pas encore de PLAN.md (LOBBY 3D en phase 1) : je pars sur le pan v4 (cap 230, apothème 48),
  dessin paramétré par le pan (facile à déplacer).
- Blender du user connecté (5.3, scène affichée : Wyrmfire_Sheriff ; je n'y touche pas).
- Textures maison générées (planche vérifiée sur fond sombre ; corrigé : filets de la lame horizontaux -> verticaux,
  goutte pleine, brume sans traînées). Son maison 16 s (spectre vérifié : doux, 150 Hz - 2,5 kHz, raccord invisible ;
  PAS écouté : à écouter par le pilote).
- fontaine.py écrit ; 1er rendu (tour 1) : décor surexposé, jets = tubes de plastique, stèle ivoire perdue dans le
  mur ivoire, ensemble trop « salle de bain ». -> v2 : stèle plus large (lame 7,2 x 13,4) et plus haute (17), lames
  galbées en voile, HALO de LED chaude sur le mur autour de la stèle, bancs en lattes de chêne (famille bois) sur les
  côtés, jets plus fins et vitreux, couronne en spirale (TORSION 35°, comme un barillet qui tourne) qui retombe sur un
  cercle de laiton au fond. Tour 2 : beaucoup mieux ; ajout de 15 cannelures verticales sur la dalle derrière l'eau.
- Construit en direct dans LV5_Fontaine (étapes < 1 s), .blend sauvé : blender/lobby/v5_fontaine/LV5_Fontaine.blend.
- Choix : on peut ENTRER dans le bassin (eau aux mollets, fond à 0,25 ; éclaboussures sous les pieds par le code) ;
  bancs de 1,42 de haut sur les côtés (on s'y assoit / y monte, c'est bas) ; stèle = colonne de collision jusqu'à 20.
- Tour 3 (rendus 96 spp) : jets enfin vitreux (coeur 0,55, bords qui s'effacent), gouttes lisses ; ensemble validé.
  Débruitage passé sur le CPU (OIDN GPU « out of memory » : la carte est partagée avec les autres agents).
- Reprise après coupure (pilote) : PLAN v2 lu. Emprise u -8,3..10 / w -4..11 / z -1..19 : la fontaine occupe
  u -8,02..9,78 (centrée sur u = 0,88), w 0..10,7, z 0..17,33 -> OK, sans niche ni trou au sol. Lobby fermé (§4) :
  colonne de la stèle ramenée de 20 à 16,4 (jamais plus haute que le visuel), face à w = 1,25 (devant la lame d'eau),
  + 2 boîtes « pied de lame » dessus 7,0 ; tous les autres dessus <= 1,42. JSON : `emprise_plan_v2`, `rendu_roblox`.
- Module relu : corrigé `-def.rotation or 0` (plantait), séquence de transparence des jets (toujours 0 -> 1),
  regard de secours (lame -> barillet) et tailles de secours si les attributs manquent, nettoyage du son si la chaîne
  Audio* échoue, type de lumière borné, halo des jets plus discret.
- Rebâti en direct (archi, eau, marqueurs, contexte < 2 s chacun), .blend sauvé ; FBX + JSON + 4 rendus refaits.
