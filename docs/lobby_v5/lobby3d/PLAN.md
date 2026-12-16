# LOBBY v5 : le PLAN (agent LOBBY 3D, gardien de la DA et de l'assemblage)

Version 3 (2026-12-13, fin de phase 2 : lobby construit, chiffres exacts au §8 ; v2 = fin de phase 1). Ce qui est
écrit ici est FIXÉ pour les autres agents 3D (DÔME, FONTAINE, PODIUM,
BOUTIQUE 3D, NOËL) sauf mention « provisoire ». Si tu as besoin de plus de place, écris-le dans ton compte rendu :
le pilote arbitre. Les détails de MES stands (enseignes, écrans, ronds) peuvent bouger de +-1 stud en phase 2.

## 0. Repère et outil commun
- Repère : celui de la v4 (INTERFACES §5) : Blender x = est, y = nord, z = haut, origine = centre de la place, z = 0 =
  le sol, 1 unité = 1 stud. Roblox = (x, z, -y). Au jeu le lobby est posé à PARC = (0, 400, -3000).
- **Repère d'un pan de mur** (même code que `blender/lobby/monde_v4/lobby_v4.py`, classe `Pan`) : `n = (sin cap,
  cos cap)` (normale vers le mur), `U = (n.y, -n.x)` (vers la DROITE vu de la place), `F = apothème * n` (pied du pan) ;
  un point (u, w, z) du pan = `F + u U - w n` (w > 0 = devant le mur, vers la place ; w < 0 = dans l'épaisseur du mur).
- **L'enceinte garde le plan v4** : 14 pans, mêmes caps et apothèmes (`PANS` de lobby_v4.py), donc mêmes coins.
  Épaisseur EP = 8 (polygone extérieur = `polygone(8)`). Coins intérieurs (x, y), dans le sens des aiguilles d'une
  montre à partir du coin nord-est du pan PLAY :
  (22.24, 44.0) (41.4, 27.92) (49.9, 1.74) (43.89, -22.36) (30.77, -38.0) (17.33, -45.15) (5.89, -48.0)
  (-5.89, -48.0) (-17.33, -45.15) (-30.77, -38.0) (-43.89, -22.36) (-50.99, 6.1) (-43.35, 27.09) (-27.02, 44.0)

| Pan | cap | apothème | u de gauche .. u de droite (vu de la place) | stand v5 | propriétaire |
|---|---|---|---|---|---|
| Jouer | 0 | 44 | -27.02 .. 22.24 | portail PLAY (u = 0) | LOBBY 3D |
| Classe | 40 | 48 | -11.25 .. 13.76 | portail RANKED (u = 1.26) | LOBBY 3D |
| Passe | 72 | 48 | -13.76 .. 13.76 | BATTLE PASS + socle Wyrmfire | LOBBY 3D |
| Boutique | 104 | 48 | -13.76 .. 11.08 | SHOP | **BOUTIQUE 3D** (enseigne : LOBBY 3D) |
| Podium | 130 | 48 | -11.08 .. 9.33 | podium | **PODIUM** |
| T_Classe .. T_SuiteVictoires | 152 .. 208 | 48 | (5 pans) | 5 tableaux du top 100 + LEADERBOARDS | LOBBY 3D |
| Fontaine | 230 | 48 | -9.33 .. 11.08 | fontaine | **FONTAINE** |
| Inventaire | 256 | 48 | -11.08 .. 18.25 | vitrine de l'inventaire | LOBBY 3D |
| Caisses_O | 290 | 50 | -11.71 .. 10.63 | caisses (socles en arc) | LOBBY 3D |
| Caisses_N | 314 | 50 | -10.63 .. 12.88 | caisses + écran de Noël | LOBBY 3D (+ **NOËL** : sapin dans le coin 302) |

## 1. Ce qui reste de la v4, ce qui bouge
**Reste** : le polygone des 14 pans, l'ordre des stands, la place centrale et ses 12 apparitions (mêmes positions,
z = 1), les 4 ronds au sol (Passe, Boutique, Inventaire, Caisses), les 5 socles de caisses en arc (mêmes x, y), le
portail PLAY à 6 lames (même diaphragme, mêmes pivots, même course de 50°), le portail RANKED et sa grille, la vitrine
de l'inventaire et ses 3 présentoirs, les 5 tableaux, le tableau du passe, le socle du Wyrmfire. **Tous les marqueurs
v4 gardent leur nom et leur rôle** (contrôle par script en phase 2 : liste v4 incluse dans la liste v5).

**Bouge** (le code lit les positions, il suit tout seul ; l'agent MONDE et le pilote le vérifient en Play) :
- **Murs : z = 0 -> 20** (la v4 : 18 + corniche 1,2 + tambour + toit). Plus de tambour, plus de toit conique, plus
  de tour PLAY qui traverse le toit : au-dessus de 20, c'est le DÔME.
- Ce qui était au-dessus de 19,2 descend sur les murs, sous 20 : `Enseigne_Titre`, `Enseigne_Jouer`,
  `Portail_Jouer_Ecran` (pan PLAY), `Enseigne_Classements` (pan T_Serie), les 3 grands écrans `Ecran_Noel`,
  `Ecran_Classe`, `Ecran_Passe` (posés à plat sur leur pan, plus inclinés, 10,4 x 5,85 au lieu de 20 x 11,25, dans
  la frise). Les tableaux du top 100 : 9,0 x 12,2, z 1,55 -> 13,75, sur un fond de chêne. Tailles exactes : §8.
- **Portail PLAY** (fait) : même diaphragme (6 lames, mêmes pivots, même course), plus de barillet géant en saillie :
  un **panneau-portail graphite pleine hauteur** (u -16 .. 16, face à w = 1,4, z 0 -> 20) troué du rond r 7,2
  (centre z 4,6) ; les lames (w 0,12 -> 0,93) restent cachées dedans même ouvertes (rayon balayé <= 14,8). Anneaux :
  champagne, `Portail_Jouer_Voyant` (r 7,7 -> 8,0 : rouge / vert par le code), champagne fin. Derrière : passage
  (niche u +-7,6, 6 de profondeur, 12 de haut) au fond lumineux vert. Au-dessus : `Enseigne_Jouer` 16 x 3 (centre
  z 14,55), `Enseigne_Titre` 28 x 2,6 (centre z 17,95) ; à droite `Portail_Jouer_Ecran` 6,4 x 3,6 (u 12,2, z 4,9) ;
  à gauche un emblème « barillet » (6 chambres lumineuses). Chêne de part et d'autre, 2 jardinières.
- Portail RANKED : même principe (ouverture ronde cerclée, grille d'or `Grille` derrière) ; `Enseigne_Classe` en linteau
  (z ~10,2 -> 12,4), `Ecran_Classe` dans la frise au-dessus. Pan Passe : `Tableau_Passe` ~15 x 8,4 (z 2 -> 10,4),
  `Enseigne_Passe` en linteau (z ~10,4 -> 12,6), `Ecran_Passe` dans la frise.
- `Socle_Caisse_Noel` : mêmes x, y, **dessus à z = 2,3** (au lieu de 3,8) : la caisse de Noël (4,67 de haut) finit
  à 6,97, comme les autres (fermeture, §4). Les 4 autres socles : dessus à 3,2 comme en v4.
- `Rond_Boutique` (+ `Marqueur_Zone_Boutique`) : recule vers la place, w = 10,5 au lieu de 6,8 (la boutique avance
  jusqu'à w = 6) : centre ~(36.4, -9.1) au lieu de (40.3, -8.7) (u = -1,34 comme avant).
- `Deco_Caisse_1..6` (caisses de décor posées par Monde.lua) : plus de piles contre les murs (marches pour grimper) :
  elles passent dans **3 vitrines murales** vitrées (z 0,9 -> 7,7, 4,4 de profondeur, fond de chêne, plafond
  lumineux) : V1 et V2 sur Caisses_O (u -9,6 .. -4,4 et -3,2 .. 2,0), V3 sur Caisses_N (u 6,6 .. 11,8) ; 2 caisses
  par vitrine (échelle 0,85, celle du haut tournée de 7°). `Deco_Caisse_5` et `_6` sont dans V3 (plus à la boutique).
- **Inventaire** : alcôve vitrée (u -10,1 .. 4,9, z 0 -> 10,4, 7,2 de profondeur, fond de chêne, plafond lumineux,
  verre à w -0,26) ; les 3 `Presentoir_*` sont DEDANS sur des colonnes givrées (Arme au centre w -4, Couteau et
  Collection +-5,1, w -2,9) ; `Anim_Soleil_Inventaire` = halo champagne (anneau + 12 rayons) derrière le Sheriff,
  il tourne (pivot `Marqueur_Pivot_Soleil_Inventaire`, 360° en 40 s). Flanc droit : 2 niches rétroéclairées,
  banquette, jardinière.
- `Lumiere_Toit_1..12` et `Puits_Lumiere` (lus par Lumiere.lua) : **ils appartiennent au DÔME** (son JSON), même nom,
  même rôle (lampes douces qui se rallument en cascade, rayon de lumière sous l'oculus).
- Pièces d'anim v4 : `Anim_Soleil_Inventaire` (+ pivot) : à moi (fait) ; `Anim_Coupe_Podium` /
  `Marqueur_Pivot_Coupe_Podium` : SUPPRIMÉS par le PODIUM (son JSON, `anciens_marqueurs_supprimes`) ;
  `Anim_Etoile_Sapin` / `Marqueur_Pivot_Etoile_Sapin` : au NOËL (fait). `Lumiere_Toit_7..12` : le DÔME n'en pose que 6.

## 2. Les emprises réservées aux pièces maîtresses (rien de moi dedans, sauf le sol et le mur derrière)
Coordonnées dans le repère du pan (§0). Chaque pièce reste aussi **de son côté de la bissectrice des coins** de son
pan (jamais sur le pan voisin). Le sol (terrazzo, z = 0) passe sous tout : pose dessus (ou creuse : je fais un trou
dans ma dalle si tu me donnes le contour dans ton JSON, clé `trou_sol`, polygone en (x, y) Blender).
Le mur derrière toi est à moi (w <= 0) : tu peux y entrer (niche) jusqu'à la profondeur dite ; donne-moi le contour de
ta niche dans ton JSON (clé `niche` : { "u0", "u1", "z0", "z1", "prof" }) et je la creuse dans mon mur et dans sa
collision (le fond de la niche reste fermé par du mur : jamais de trou vers dehors).

| Pièce | Pan | u | w (vers la place) | z | Remarques |
|---|---|---|---|---|---|
| FONTAINE | Fontaine (230, 48) | -8.3 .. 10.0 | -4.0 .. 11.0 | -1 .. 19 | niche possible jusqu'à w = -4 ; centre du pan u = 0.88 |
| PODIUM | Podium (130, 48) | -10.0 .. 8.3 | -4.0 .. 11.0 | 0 .. 19 | niche possible jusqu'à w = -4 ; centre u = -0.88 |
| BOUTIQUE 3D | Boutique (104, 48) | -12.5 .. 9.8 | -7.0 .. 6.0 | 0 .. 15.0 | `Enseigne_Boutique` (à moi) au-dessus : z 15,4 .. 18,4, u = -1,34 ; `Rond_Boutique` à w = 10,5 |
| NOËL : sapin | coin des pans Caisses (cap 302) | centre (x, y) = (-37.74, 23.58) (cap 302, R = 44,5) | | 0 .. 22 | rayon <= 4,5 sous z = 3 (pot / pied), <= 6,0 au-dessus |
| NOËL : habillage du socle de Noël | autour de `Socle_Caisse_Noel` (-29.68, 18.55) | anneau r 3,8 .. 6,0 | | 0 .. 1,5 | le socle (r <= 3,8, dessus 2,3) et la caisse = moi / Monde.lua ; ne cache pas la face avant (vers `Rond_Caisses`) |
| NOËL : murs | voir §3 | | <= 0,8 devant le mur | | guirlandes, couronnes, rideaux lumineux |
| DÔME | tout au-dessus de z = 20 | | | >= 20 | raccord §4 |

Hauteur libre sous le dôme (gabarit que le DÔME respecte, nervures et suspensions comprises) : rien du dôme sous
z = 20 à l'intérieur du polygone des murs ; la face intérieure du dôme (et sa collision) >= 24 partout où r <= 45
(le sapin monte à 22 en R = 44,5) ; suspensions (sans collision) : bas >= 23.

## 3. Les murs (hauteur 20) : le rythme commun (pour que les pièces des autres s'y raccordent)
De bas en haut, sur tous les pans (sauf là où une niche ou une pièce maîtresse les interrompt) :
- z 0 -> 0,6 : **plinthe en retrait** graphite (0,15 en retrait de la face du mur), filet de lumière chaude au sol ;
- z 0,6 -> 12,6 : **panneaux ivoire** satinés à **joints creux** verticaux (tous les 4 studs), et autour des stands
  des panneaux de **lattes de chêne clair** ;
- z 12,6 -> 12,9 : **liseré champagne** brossé (le fil conducteur, tout le tour) ;
- z 12,9 -> 18,8 : **frise haute** ivoire (panneaux de 8) : enseignes et écrans y sont posés ;
- z 18,8 -> 20 : **gorge lumineuse** (bandeau graphite en saillie de 0,55, LED blanc chaud cachée derrière sa lèvre,
  qui éclaire le haut du mur et le pied du dôme) ;
- à **chaque coin** du polygone : un **pilastre graphite** (1,3 de large, en saillie de 0,3) avec un **filet de
  lumière chaude vertical** au milieu (z 0,9 -> 18,5) : les murs se lisent en travées (pas de rien dans un coin :
  1 stud de part et d'autre de la bissectrice).
La face du mur (et sa collision) est le plan w = 0 ; les reliefs (cadres, liserés) sortent de 0,05 à 0,6 et n'ont
PAS de collision. Les enseignes (v3) : **plaques rétroéclairées** graphite (2,6 à 3,0 de haut, décollées du mur de 0,25, halo de
lumière qui déborde de 0,3 tout autour, tranche champagne), lettres écrites par le code (Part-marqueur du même nom
posée 0,15 devant la plaque, taille = la plaque) ; tailles au §8.
Murs libres pour le NOËL (guirlandes en festons sous la gorge : de z 18,7 jusqu'à z >= 16,6 ; couronnes ; rideaux
lumineux) : tout le haut des pans (z 16,6 -> 18,7) SAUF devant les enseignes, les écrans et les tableaux (rectangles
exacts en phase 2 dans `lobby_donnees.json` ; en attendant, réservés : u_milieu +- 8 sur les pans Classe, Passe,
Boutique, Inventaire, Caisses_O ; pan Caisses_N u = -2 .. 11 ; les 5 pans T_* en entier (tableaux jusqu'à 16,4,
LEADERBOARDS au-dessus du pan T_Serie) ; pan Jouer u = -16 .. 21 en entier) ; pan Jouer : côté gauche du portail
u = -26 .. -12, z 0,6 -> 16,6 libre (rideau lumineux, couronne). Pas de déco sur les pilastres d'angle.

## 4. Le lobby FERMÉ (règle pour TOUS les agents 3D)
Valeurs Roblox : saut JumpHeight 7,2 (+ ~1,5 de marge pour les persos géants qui « enjambent ») = **8,7**, WalkSpeed
16, glissade du lobby jusqu'à 44 studs/s puis saut (portée horizontale ~12 : elle n'ajoute pas de hauteur).
- **Une collision de décor a son dessus soit <= 7,0, soit >= 16,0** (rien entre les deux), ou alors son dessus est
  « fermé » (un plafond à moins de 4 studs au-dessus : linteau de niche, plafond de vitrine). Conséquence : on tient au
  plus à 7,0 ; de là on monte au plus à 15,7 ; rien n'est atteignable entre 7,0 et 16 ; le haut des murs (20) et le
  dôme ne sont jamais atteints.
- Pas de collision plus HAUTE que le visuel (marche invisible) ; collision plus basse que le visuel : permise (statue,
  sapin : le visuel au-dessus de 7,0 n'a pas de collision) ; colonne de collision jusqu'à z >= 16 : permise.
- **Murs** : ma collision d'enceinte = boîtes pleines par pan, w de -8 à 0, z de -2 à **20,0**, qui se chevauchent aux
  coins (aucune fente). **Raccord du DÔME** : sa collision commence à z <= 19,8 DANS l'épaisseur du mur (entre
  `polygone(0.2)` et `polygone(EP - 0.5)`) et monte de là, continue, sans trou, jusqu'à se refermer au-dessus de tout
  le lobby (oculus compris : un verre de collision). Je vérifie le raccord avec son JSON (`verifs.txt`).
- Les empilements de joueurs (un joueur sur la tête d'un autre) ne passent pas : murs + dôme étanches. (Idée pour le
  pilote : pas de collision entre joueurs au lobby.)
- **Retour au lobby (agent MONDE)** : intérieur jouable, repère Roblox relatif à l'origine du lobby (PARC) :
  polygone des coins du §0 en (x, -y) Roblox, niches jusqu'à 7 de profondeur (couloir PLAY jusqu'à z_Roblox = -50,5).
  Test simple et sûr : **dehors si distance horizontale au centre > 57, ou y < -8, ou y > 80** -> remettre le joueur
  sur une apparition (`Marqueur_Spawn_*`).

## 5. Les marqueurs (liste complète v4, tous gardés ; v5 = même nom, position mise à jour en phase 2)
- à moi : `Marqueur_Spawn_1..12` (inchangés), `Marqueur_Zone_{Jouer, Classe, Passe, Boutique, Classements, Inventaire,
  Caisses}`, `Rond_{Passe, Boutique, Inventaire, Caisses}`, `Portail_Jouer`, `Portail_Jouer_Vortex`,
  `Portail_Jouer_Barriere`, `Marqueur_Pivot_Lame_1..6` (+ pièces `Portail_Jouer_Lame_1..6`, `Portail_Jouer_Voyant`),
  `Lumiere_Portail_Jouer`, `Portail_Jouer_Ecran`, `Portail_Classe`, `Portail_Classe_Vortex` (+ pièces du secteur
  `Grille`), `Socle_Caisse_{Starter, Outlaw, Noel, Bounty, Vault}`, `Socle_Wyrmfire`, `Deco_Caisse_1..6`,
  `Presentoir_{Arme, Couteau, Collection}`, `Marqueur_Pivot_Soleil_Inventaire`, `Tableau_{Passe, Classe, Kills, Serie,
  Victoires, SuiteVictoires}`, `Enseigne_{Jouer, Titre, Classe, Passe, Boutique, Classements, Inventaire, Caisses}`,
  `Ecran_{Noel, Classe, Passe}` ;
- au DÔME : `Lumiere_Toit_1..6` (7..12 abandonnés : budget de 6 lumières), `Puits_Lumiere` ;
- au PODIUM : `Marqueur_Pivot_Coupe_Podium` (+ `Anim_Coupe_Podium`) : supprimés par le PODIUM ;
- nouveau chez moi : `Marqueur_Lobby_Lumiere_Vitrine` (PointLight de l'alcôve de l'inventaire) ;
- au NOËL : `Marqueur_Pivot_Etoile_Sapin` (+ `Anim_Etoile_Sapin`).
Les nouveaux marqueurs des autres suivent INTERFACES §5 (`Marqueur_<Piece>_*`, `Marqueur_Pivot_<Piece>_*`).

## 6. La DA (planche : `blender/lobby/monde_v5/rendus/planche_oeil.png`, `planche_ensemble.png`, `planche_detail.png`)
« Salon d'hiver » (`docs/lobby_v5/DA.md`) : hall clair et chaud sous une coupole de verre, dehors l'heure bleue et la
neige. Ce que la planche fixe : sol terrazzo clair (grain fin), murs ivoire à joints creux en travées (pilastres
graphite à filet de lumière), liseré champagne à 12,6, gorge lumineuse en haut, lattes de chêne pour réchauffer
certains fonds de stand, enseignes = bandeau graphite + cadre champagne + lettres champagne clair, écrans cadrés
graphite + filet de la couleur du stand, socles = fût ivoire à 6 joints (le barillet, en discret) sur pied graphite
en retrait, couronne champagne, plateau givré lumineux teinté et 2 filets de la couleur de la caisse ; ronds au sol =
cercle champagne + large anneau lumineux de la couleur du stand (CRATES : 5 arcs aux couleurs des 5 caisses) + cœur
clair teinté ; filets de lumière dans le sol de la place jusqu'à chaque rond ; place centrale = médaillon terrazzo à
anneaux et 6 rayons champagne, anneau lumineux chaud, bord en pente douce en marbre. Aucune texture GRIDLOCK, aucun
contour noir, aucune étoile de shérif.

## 7. Palette finale (valeurs pour Roblox ; les autres agents s'y tiennent)
| Famille | RGB | Rendu Roblox | Usage |
|---|---|---|---|
| `ivoire` | 236, 228, 214 (v3 : un peu plus chaud ; les pièces des autres en 236, 232, 224 restent bien) | SmoothPlastic | panneaux, fûts des socles, grandes surfaces claires |
| `joint` | 138, 130, 120 | SmoothPlastic | fond des joints creux (le cœur du mur) |
| `graphite` | 40, 44, 54 | SmoothPlastic (Metal pour les petites pièces) | plinthes, gorges, pilastres, cadres, nervures |
| `pierre` | 200, 200, 204 | SurfaceAppearance `LV5_terrazzo_couleur` + `_rugosite` (tuile 10 studs) | sol, dessus de la place |
| `marbre` | 244, 242, 238 | SmoothPlastic, Reflectance 0,05 | bord de la place, cœurs des ronds |
| `champagne` | 205, 175, 125 | Metal (+ SurfaceAppearance `LV5_champagne_couleur` / `_rugosite` / `_metal`, tuile 4) | liserés, cadres, anneaux, lettres |
| `bois` | 196, 156, 112 | SurfaceAppearance `LV5_bois_couleur` (tuile 4 studs) | lattes, assises, comptoirs |
| `verre` | 205, 228, 245 | Glass, Transparency 0,6 | coupole, vitrines |
| `givre` | 228, 240, 250 | Glass Transparency 0,2 ou Neon pâle | diffuseurs, plateaux lumineux |
| `led_chaud` | 255, 214, 170 | Neon | gorges, filets sous les panneaux, pilastres, anneau de la place |
| `led_glace` | 140, 220, 255 | Neon | réservé aux détails froids (neige, givre) |
| `lettres` | 238, 214, 170 | texte du code (SurfaceGui) / Neon | lettres des enseignes, sur graphite |
| `noel_rouge` / `noel_vert` / `or` | 165, 22, 38 / 22, 86, 56 / 255, 200, 90 | SmoothPlastic (velours) / Metal | touches de Noël seulement |
Filets de couleur des stands (Neon, jamais en aplat) : JOUER 80, 230, 120 ; CLASSÉ 160, 110, 255 ; BOUTIQUE 255, 196,
80 ; INVENTAIRE 90, 160, 255 ; PASSE 60, 220, 255 ; caisses Starter 80, 230, 120 / Outlaw 70, 150, 255 / Noël 255, 60,
80 / Bounty 185, 100, 255 / Vault 255, 165, 40. Neon en Roblox : rester sous ~0,9 de luminosité perçue (sinon le bleu
INVENTAIRE vire au cyan du PASSE : à vérifier en Play). Proportions : ~60 % ivoire / pierre, ~25 % graphite + bois,
~10 % verre, ~5 % lumière + champagne.
Police des enseignes (SurfaceGui du code) : **Montserrat** SemiBold / Bold en CAPITALES (repli : GothamSSm Medium),
lettres champagne clair sur graphite, sans contour.
Ciel (intention ; le vrai ciel = DÔME) : heure bleue, zénith ~(18, 30, 72) -> bleu (50, 82, 156) -> bleu clair
(118, 152, 212) -> lueur chaude pâle à l'horizon (250, 206, 170), montagnes enneigées bleutées, étoiles rares, neige
dehors. Intérieur : clair et chaud (lumière générale blanc chaud, reflets doux sur le sol, bloom léger).

## 8. Phase 2 : ce qui est posé (chiffres exacts : `blender/lobby/monde_v5/lobby_donnees.json`)
**Surfaces où le code écrit** (Part-marqueur du même nom, largeur x hauteur, face vers la place ; repère du pan §0) :
| Marqueur | Pan | u centre | z centre | taille | lisible à 35 studs (lettres ~1,5) |
|---|---|---|---|---|---|
| `Enseigne_Titre` | Jouer | 0 | 17,95 | 28 x 2,6 | « SIXSHOT REVOLVERS » |
| `Enseigne_Jouer` | Jouer | 0 | 14,55 | 16 x 3,0 | « PLAY » (halo vert) |
| `Portail_Jouer_Ecran` | Jouer | 12,2 | 4,9 | 6,4 x 3,6 | état du match |
| `Enseigne_Classe` | Classe | 1,26 | 11,0 | 13 x 2,8 | « RANKED » (halo violet) |
| `Ecran_Classe` | Classe | 1,26 | 15,95 | 10,4 x 5,85 | compte à rebours |
| `Tableau_Passe` | Passe | 0 | 5,2 | 15 x 7,6 | paliers du passe |
| `Enseigne_Passe` | Passe | 0 | 11,0 | 18 x 2,7 | « BATTLE PASS » (halo cyan) |
| `Ecran_Passe` | Passe | 0 | 15,875 | 10,4 x 5,85 | passe premium |
| `Enseigne_Boutique` | Boutique | -1,34 | 16,9 | 14 x 3,0 | « SHOP » (halo or) |
| `Tableau_{Classe..SuiteVictoires}` | T_* | 0 | 7,65 | 9,0 x 12,2 | top 100 |
| `Enseigne_Classements` | T_Serie (w 1,4 -> 2,0, sur 2 consoles) | 0 | 16,6 | 23 x 3,0 | « LEADERBOARDS » |
| `Enseigne_Inventaire` | Inventaire | -2,6 | 15,85 | 15 x 3,0 | « INVENTORY » (halo bleu) |
| `Enseigne_Caisses` | Caisses_O | -3,0 | 15,85 | 15 x 3,0 | « CRATES » |
| `Ecran_Noel` | Caisses_N | 6,5 | 15,875 | 10,4 x 5,85 | caisse de Noël (attribut `Secteur = Noel` : le code l'éteint après) |

**Secteurs** : `Noel` = socle de la caisse de Noël (pièces `*_Noel`, collision zone `Noel`), son anneau et l'arc rouge
du rond CRATES ; `Grille` = `Champagne_Grille`, `Neon_Grille` + la collision zone `Grille` ; `Portail` = lames +
voyant ; `Anim` = `Anim_Soleil_Inventaire`.
**Mobilier bas** (collisions, dessus <= 1,6) : banquettes de chêne (dessus 1,5) devant T_Kills, T_Victoires et à
droite de l'inventaire ; jardinières (dessus 1,6, sapins sans collision) de part et d'autre de PLAY et du passe, à
droite de l'inventaire. Socles : collisions cylindres jusqu'à 6,7 (Noël 7,0), socle du Wyrmfire jusqu'à 6,9.
**Fermeture** : vérifiée par script (`verifs_v5.py` -> `verifs.txt`) sur les 163 collisions de toutes les pièces :
on tient au plus à 7,0 ; 57 456 rayons tirés de l'intérieur, murs + dôme : 0 fuite.
