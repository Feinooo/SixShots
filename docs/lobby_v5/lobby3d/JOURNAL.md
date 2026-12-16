# Journal de l'agent LOBBY 3D (mission LOBBY v5)

## OÙ J'EN SUIS
- Phase 1 (planche DA + PLAN.md) : FAITE et VALIDÉE par le pilote le 2026-12-13
- Phase 2 (lobby complet) : EN COURS. Étapes : [x] lobby_v5.py (direct + headless) [x] construction en direct
  [x] export FBX + lobby_donnees.json [x] verifs.txt (verifs_v5.py) [ ] lobby_installer_gen.py -> lobby_installer.lua
  [ ] rendus + 3 tours d'autocritique [ ] PLAN.md v3 [ ] COMPTE_RENDU.md.
  Si reprise : relire « Décisions phase 2 » plus bas, puis l'état des fichiers.
- Fichiers : blender/lobby/monde_v5/{planche_v5.py, textures_v5.py, textures/LV5_*.png, LV5_Lobby.blend,
  rendus/planche_{oeil,ensemble,detail}.png} ; docs/lobby_v5/lobby3d/PLAN.md (v2)

## Journal daté
### 2026-12-13
- Démarrage. Lu : CONTRAT_LOBBY3D, COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt v5, état des lieux.
- Dossiers créés : docs/lobby_v5/lobby3d/, blender/lobby/monde_v5/ (+ rendus/).
- PLAN.md v1 écrit (emprises, murs 20, règle de fermeture « dessus <= 7 ou >= 16 », marqueurs). Décisions :
  plan v4 gardé (14 pans), Socle_Caisse_Noel abaissé à 2,3, Rond_Boutique à w = 10,5, Deco_Caisse_1..6 en vitrines
  murales (5 et 6 quittent la boutique), écrans et enseignes sous 20, Lumiere_Toit_* + Puits_Lumiere au DÔME.
- Étape suivante : planche DA (script blender/lobby/monde_v5/planche_v5.py, direct + headless).
- Textures neuves (textures_v5.py, numpy, raccordables) : textures/LV5_terrazzo_couleur.png + _rugosite (1024, tuile
  16 studs), LV5_bois_couleur.png (512), LV5_champagne_couleur.png + _rugosite (512). Terrazzo adouci au 2e essai
  (1er trop chargé et trop coloré).
- planche_v5.py : morceau du lobby à sa vraie place (coin des caisses, 14 pans en mur « nu »), direct + headless.
  Test basse déf OK (3 vues). Construit EN DIRECT dans la scène LV5_Lobby (186 objets, préfixe LV5_Lobby_ ; scène
  affichée du user inchangée : Wyrmfire_Sheriff). PIÈGE : l'étape « dome+lumiere+cameras » a pris 33 s en direct
  (900 icosphères) -> neige en octaèdres faits main, et une étape par appel.
- LV5_Lobby.blend sauvé (libraries.write, 0,8 Mo).
- Rendus finaux 1600x900 / 128 éch. lancés en arrière-plan -> rendus/planche_{oeil,ensemble,detail}.png
- 2e tour d'autocritique : murs trop uniformes -> PILASTRES graphite à filet LED vertical à chaque coin (travées) ;
  ronds plus francs (anneau lumineux 0,85 de large, émission 3,5, cœur teinté) ; verre sans reflets fantômes ;
  étoiles presque effacées. 3e tour : vue d'ensemble propre et cohérente. Rendus finaux 1600x900 / 128 éch. relus.
- Scène LV5_Lobby remise à jour en direct (étapes pilastres + ronds + lumiere, < 1 s chacune), .blend ressauvé.
- PLAN.md v2 : portail PLAY repensé (lames dans un parement, plus de barillet géant ; enseignes au-dessus ; écran
  d'état à droite à hauteur d'yeux), écrans 11 x 6,2 dans la frise, linteaux RANKED / PASSE, pilastres d'angle,
  murs libres pour le NOËL précisés, palette finale (§7), police Montserrat.
- À FAIRE en phase 2 (notes de la planche) : joints des socles orientés vers la place (aujourd'hui un joint pile au
  milieu de la face), cœur de la place moins éblouissant (médaillon champagne ?), bleu INVENTAIRE qui vire au cyan
  (baisser l'émission), longs murs nus entre stands (lattes / vitrines / Noël), sapin = NOËL.

### 2026-12-13 (phase 2)
- Pilote : phase 1 validée ; en plus : hall plus chaud et en relief (niches rétroéclairées, vitrines, appliques,
  bois, banquettes / jardinières basses), enseignes plus grandes (lisibles à 30-40 studs, rétroéclairées, tailles dans
  le JSON), règle de sortie retenue, collisions entre joueurs inchangées, installeur vers ServerStorage.MapLobby_v5.
- Une session a été coupée (limite d'usage) avant tout fichier de phase 2 : rien de moitié écrit (vérifié).
- Décisions phase 2 :
  - Diaphragme PLAY : balayage des 6 lames calculé (rayon max 14,76 autour du centre (0 ; 4,6), |u| <= 14,4,
    z <= 18,7). => la façade PLAY = un PANNEAU-PORTAIL graphite pleine hauteur (u -16..16, w 0..1,4, z 0..20) troué
    d'un rond r 7,2 : les lames (w 0,12..0,93) y sont toujours cachées. Dessus : anneau champagne + anneau lumineux
    (Portail_Jouer_Voyant), Enseigne_Jouer « PLAY » 16 x 3,0 (z 13..16), Enseigne_Titre 28 x 2,6 (z 16,6..19,2),
    Portail_Jouer_Ecran 6,8 x 3,8 à hauteur d'yeux à droite de l'anneau (sur le panneau).
  - RANKED : même langage (panneau graphite pleine hauteur u_mil +-8, rond r 5, grille secteur Grille, enseigne
    RANKED sur le panneau, Ecran_Classe dans le haut du panneau).
  - Enseignes : 3,0 de haut dans la frise (z 14,35..17,35), panneau graphite décollé du mur + halo LED chaud derrière
    (rétroéclairé) ; PASSE : enseigne en linteau (z 9,75..12,55) car l'écran est dans la frise.
  - Écrans : 10,4 x 5,85 (16:9) dans la frise (z 12,95..18,8).
  - Inventaire : les 3 présentoirs passent DANS l'alcôve derrière une vitre (plus de scène ronde où grimper).
  - Deco_Caisse_1..6 : 3 vitrines hautes (2 caisses empilées, échelle 0,85) : 2 sur Caisses_O, 1 sur Caisses_N.
  - Sapin (NOËL) = pan Caisses_O u 9,25 / pan Caisses_N u -9,25, w 6,5 : rien de moi derrière.
  - Socle Noël : secteur Noel (comme en v4). Collisions socle + caisse : cylindres jusqu'à 6,7 (Noël 7,0).
  - Chaleur : lattes de chêne en bas des murs PLAY, PASSE, 5 tableaux, CAISSES_N, fonds d'alcôves ; filet LED chaud
    sous le liseré ; appliques champagne ; niches rétroéclairées (cartouches champagne) sur le flanc de l'inventaire ;
    banquettes chêne (dessus 1,5) et jardinières basses (dessus 1,6, plantes sans collision).
  - ivoire un peu plus chaud : 236, 228, 214 ; joint 138, 130, 120 (PLAN §7 à mettre à jour).
- (reprise après la coupure) lobby_v5.py assemblé (2 300 lignes : tête, outils de la planche, murs, secteurs
  Centre/Nord/Est/Sud/Ouest, données, export, rendus). Test en arrière-plan : 65 MeshParts, 60 728 triangles,
  95 collisions, 70 marqueurs. Construit EN DIRECT dans LV5_Lobby (étapes nettoyer / centre / nord / est / sud / ouest
  / textes / lumiere / cameras, chacune < 2 s sauf est+sud+ouest groupés 2,7 s), scène affichée inchangée.
- PIÈGE trouvé au 1er rendu : bmesh.ops.triangulate remplit mal les polygones concaves (le trou du panneau PLAY était
  BOUCHÉ, aire 804 au lieu de 508 ; les lames débordaient aussi). -> découpe en oreilles maison (trianguler()),
  aires vérifiées exactes (panneau, classé, 6 lames). Terrazzo : tuile 16 -> 10 studs (éclats plus fins).
- verifs_v5.py -> verifs.txt : marqueurs v4 tous là sauf Lumiere_Toit_7..12 (DÔME n'en pose que 6) et
  Marqueur_Pivot_Coupe_Podium (supprimé exprès par PODIUM) ; budget OK ; fermeture OK (163 collisions, on tient au plus
  à 7,0) ; étanchéité 57 456 rayons 0 fuite (avec le dôme) ; aucun chevauchement (sapin à 0,05 de mon socle de Noël).
- LV5_Lobby.blend sauvé (1,4 Mo).
