# JOURNAL — agent INSTALLATION (mission LOBBY v5, reprise du 2026-12-18)

Contrat : `docs/lobby_v5/CONTRAT_INSTALLATION.md`. Si je suis coupé : relire ce journal, la section « OÙ J'EN SUIS »
dit exactement l'étape suivante.

## OÙ J'EN SUIS

| Étape | État |
|---|---|
| 0. Lecture contrat + docs | fait |
| 1. Outils copiés dans mon scratchpad | fait (C:\Users\User\AppData\Local\Temp\claude\s\799915764391\scratchpad) |
| 2. Comparaison Studio / dépôt (empreintes) | fait : scripts du lobby IDENTIQUES (voir journal) |
| 3. Uploads (FBX, images, sons) | FAIT (IDs dans le journal) ; 6 modèles insérés en ServerStorage.Import_<Piece> |
| 4. Installeur + modules client + Lumiere + patch Monde | FAIT : pack 87959666350024 installé (7 fichiers OK), installeur lancé -> MapLobby_v5 (0 alerte) |
| 5. Vérifications Play 1-6 | FAIT (4 Play ; 4 problèmes trouvés et corrigés, packs 02/03/04 ; tout revérifié) |
| 6. COMPTE_RENDU.md | FAIT (installation terminée, rien à reprendre) |

## Journal daté

### 2026-12-18
- Démarrage. Dossier docs/lobby_v5/installation créé. Pas de journal précédent : départ à zéro.
- git : origin/main = 3fd8b03 ; modifs non commitées = session Requiem (AnimsSkins, LobbyCommun, ArenaServer, ArenaJeu,
  Vitrine, Finishers + AnimsRequiem/FinisherRequiem non suivis) : PAS À MOI.
- Studio (id 5eb5b1e2-aa1b-4942-a991-33583a3d21be, Edit, user 1582569757, place à un User) : ServerStorage.MapLobby
  = v4 (328 descendants), pas de MapLobby_v5, pas d'Import_*, ClientLobby SANS LobbyFontaine/Noel/Podium/Boutique3D,
  ServerStorage.PiloteV5_Decodeur présent (outil de l'ancien pilote, à supprimer en fin de mission LOBBY v5).
- Empreintes Adler-32 Studio vs dépôt (sans \r ni BOM) : IDENTIQUES pour Monde, Zones, Lumiere, LobbyMonde,
  LobbyPodiumServeur, ClientLobby (LocalScript), Glisse, Hud, Etat, Style, Panneaux, Inventaire, Boutique*, Caisses,
  Ouverture*, Admin, AdminLobby, TitreVIP, Classe(s), Connexion, SonsBoutons, ChoixDepart, Traductions/*, LobbyCommun,
  Vitrine, Finishers, ClientMenu, Traduction... -> rien à réinstaller pour le lobby.
  DIFFÉRENTS mais PAS À MOI (laissés tels quels, signalés au pilote) :
  * Script (ArenaServer), ClientJeu (ArenaJeu), AnimsRequiem, FinisherRequiem : session Requiem.
  * Economie (Studio l.517-524 : XP_KILL / plus de plafond KILLS_PAYES_MAX côté Studio), Passe (l.177 : XP_KILL
    par défaut 10 dans Studio, 15 dans le dépôt), BarrePasse (Studio 1152 lignes, dépôt 1071 : +81 lignes dans
    Studio dès la l.251), ChargementLangue (Studio 950 lignes, dépôt 949 : 3 zones), AnimsRare / FinisherRare
    (une ligne de fin de fichier). Ces écarts viennent d'autres sessions (économie / langue / skins) : pas du lobby.
- PIÈGE : l'id du Studio a changé en cours (reconnexion MCP, MÊME place, état identique vérifié) :
  NOUVEL id = 60dfdb04-c119-4ccb-a3d0-f454c5d2d957 (refaire list_roblox_studios si un appel dit « not connected »).
- UPLOADS (Open Cloud, user 1582569757, fichiers lus directement dans le dépôt : dossier approuvé). Opérations :
  LV5_bois_couleur op 3b3043c7-a094-4cc3-a961-1464434c357e ; LV5_champagne_couleur op 262349b9-dd4e-442a-a4ef-2cc6567f78e7
  LV5_champagne_rugosite op d4fb0061-3f1f-40e5-8029-c8322f00f262 ; LV5_terrazzo_couleur op f002b5d9-0cc2-4228-9592-284fb62f7994
  LV5_terrazzo_rugosite op 2c132557-6927-4eb9-b200-56f99632a218
  LV5_champagne_metal op 690cb052-d324-4de2-a8c1-b5803b873b8e ; Noel_Sapin_couleur op b91b712f-bb3c-42ef-8d95-2f111bac87ff
  Noel_Eclat op 0c686058-3d04-41ba-b04b-ae84ff21cae0 ; flocon op c4f5a8ba-04e3-4032-8994-6535c44e06d6
  Ciel_Ft op 93a8018a-8b0f-4282-9269-20d5f1a07f0f ; Ciel_Bk op fbd49564-f5ff-43df-b926-5f0bf11b017f
  Ciel_Lf op 97aff5de-0b5c-410f-93a1-1fef56ce16fb ; Ciel_Rt op df1d0caf-7daa-4569-bd4d-44fbc57b089c
  Ciel_Up op 89694b09-cb86-4fd2-bebd-8032a2e38ea5 ; Ciel_Dn op e58ce522-fe9b-48bd-98e2-4fe05c59c470
  eau_ondes op 8dfd5f0b-55bf-4e0f-b5fb-da9b9be63028 ; eau_caustiques op 2bcab22e-927b-4cd4-9ca8-12c051288cf8
  eau_lame op a25e4928-d065-4880-80da-97140ea49bb3 ; eau_jet op 55c37a6d-cec2-43ee-82f7-79e77497f304
  goutte op e6168282-1bbd-4a6d-a0bb-fef56a7e11b9 ; ecume op 449e4860-bbf6-42b2-80c1-697b1688a008
  brume op c37dc826-5cb0-41ff-8954-6eab3b76ddc8
  SON fontaine_eau.wav op cd3abf87-c8de-4cff-8323-b6ee4a86cbc4 ; SON Noel_Clochettes.wav op 30715558-49a1-4484-84c5-157e8bccdfb0
  MODÈLES : Map_Lobby_v5 op 95f30626-5fb1-415f-a227-12a0e1020546 ; LV5_Dome op 099974d9-2394-4a6d-b79f-38fd8d20ac60
  LV5_Fontaine op 4bb9fadf-7415-46c6-8d5b-13255ed81d1c ; LV5_Noel op 92596d5d-5e31-4bcf-b8db-f6a49ae220eb
  LV5_Boutique op 86e749fd-ae2f-4bcb-9536-201ba35d21f7 ; LV5_Podium op 5f24e8c4-cdf9-4995-bad7-e14cfd390b68
  (GET /assets/v1/operations/<op> -> response.assetId ; NE PAS RE-ENVOYER si coupé : relire les opérations)
- IDs (Approved) : LV5_bois_couleur 90926561269110 ; LV5_champagne_couleur 123119118948826 ;
  LV5_champagne_rugosite 118502048114391 ; LV5_terrazzo_couleur 100966189164888 ; LV5_terrazzo_rugosite 114204248483363 ;
  LV5_champagne_metal 100650242433606 ; Noel_Sapin_couleur 112105440940458 ; Noel_Eclat 121186810971506
  flocon 106226094323017 ; Ciel_Ft 115029159718882 ; Ciel_Bk 89182986058722 ; Ciel_Lf 77952189782978 ;
  Ciel_Rt 78107389681345 ; Ciel_Up 96013800934661 ; Ciel_Dn 117740612226937
  eau_ondes 76409803382275 ; eau_caustiques 74933504361349 ; eau_lame 105784939415686 ; eau_jet 109096178459833 ;
  goutte 76375155087684 ; ecume 125320960969095 ; brume 81515222917728
  SONS (Reviewing à 00:50 UTC) : fontaine_eau 73228481779035 ; Noel_Clochettes 110945945161361
  MODÈLES (Approved) : Map_Lobby_v5 109234282002712 ; LV5_Dome 77931955845962 ; LV5_Fontaine 138793191137421 ;
  LV5_Noel 94240725638578 ; LV5_Boutique 113734761386948 ; LV5_Podium 135074845949969
- Insérés dans Studio (Edit) : ServerStorage.Import_Lobby (69 MeshParts dont 4 cubes), Import_Dome (14),
  Import_Fontaine (11 dont 4 cubes), Import_Noel (13), Import_Boutique (10), Import_Podium (7) ; arrivés en PACKAGES
  (l'installeur retire les PackageLink des copies).
- DÉPÔT modifié : blender/lobby/monde_v5/lobby_installer_gen.py (IDS_IMAGES / IDS_CIEL / ID_NEIGE gardés dans le
  générateur) -> lobby_installer.lua régénéré (sans Blender, refs_pieces.json ; diff = seulement les IDs) ;
  Lumiere.lua (CIEL_V5 + NEIGE_TEXTURE, en secours des attributs de MapLobby_v5) ; LobbyFontaine.lua (7 images + son) ;
  LobbyNoel.lua (éclat + clochettes) ; Monde.lua (patch boutique3d/patchs/Monde.json : outils.ouvrir).
- Pack scripts : RobloxImports/packs_v5/pack_install_01.png (7 fichiers : installeur -> ServerStorage.InstalleurLobbyV5
  (ModuleScript temporaire), LobbyFontaine/Noel/Podium/Boutique3D (nouveaux), Monde, Lumiere) ; op 5ca05b67-3821-4994-b87b-9e6603a114c9
- Pack 87959666350024 installé (PiloteV5_Decodeur, empreintes OK) : LobbyFontaine/Noel/Podium/Boutique3D créés sous
  ClientLobby ; Monde + Lumiere mis à jour ; ServerStorage.InstalleurLobbyV5 (ModuleScript, À SUPPRIMER à la fin).
- Installeur lancé (require d'une copie) : « MapLobby_v5 : 6 pièces, 116 MeshParts, 163 collisions, 122 marqueurs,
  16 lumières ; images 7 posées ; ciel 6/6 ; écarts 0.000 partout ; 0 alerte ». ServerStorage.MapLobby (v4) gardé.
- Étape suivante : Play (vérifications 1 à 6 du contrat).

## 2026-12-18 — Play (vérifications)
- Captures AVANT (v4 forcé par ServerStorage.LobbyVersion=4, attribut retiré ensuite) : install_AVANT_v4_ensemble_play.jpg,
  install_AVANT_v4_ensemble_sud.jpg, install_AVANT_v4_dome.jpg, install_AVANT_v4_fontaine_classements.jpg.
- Play v5 : sortie « [LOBBY] Lobby v5 installé (12 apparitions) », workspace.Lobby VersionLobby=5, ciel v5 posé (SkyboxUp OK),
  LobbyFontaineClient 60 / LobbyNoelClient 12 / LobbyBoutique3DClient 189 / LobbyPodiumLocal ; 401 parts, 16 lumières.
- Sortie : avertissements « ContentId ... No asset content representation found while do_not_fallback_to_baseline » sur les
  images envoyées aujourd'hui (eau_*, flocon, Noel_Eclat) + 4 IDs qui ne sont pas à moi (86256720336071, 99208853433382,
  117384010488746, 135361877707695 : introuvables dans les scripts et l'arbre) ; les textures s'affichent quand même.
- PROBLÈME 1 (fontaine) : test réel (Part + texture face.png, OffsetStudsV 0 puis 2) : OffsetStudsV qui AUGMENTE fait
  MONTER l'image sur une face Front droite -> la lame d'eau montait. Correction : SENS_CHUTE = -1 (LobbyFontaine.lua).
- Astuce caméra : c'est l'outil execute_luau (MCP) qui remet CameraType après chaque appel ; pour les captures,
  BindToRenderStep « VueForcee » (Last+10) qui repose la caméra à chaque image.

- Vérifs vues OK (captures install_APRES_v5_*.jpg) : vue d'ensemble (2 côtés), fontaine (lame, jets, bassin, son
  AudioPlayer en lecture), podium statues puis champions (test finMatch serveur : 3 avatars + étiquettes, n°3 userId 0
  = statue bronze), Noël (sapin, étoile, guirlandes, cadeaux, couronnes), boutique 3D (écran qui tourne les vraies
  offres, vedette, étagères), dôme (verre, anneaux, cristal, suspensions).
- PROBLÈME 2 (boutique 3D) : le clic sur l'écran n'ouvrait rien. Causes vues en Play : le marqueur de l'écran a
  CanQuery=false (la SurfaceGui ne reçoit rien) ET la collision « vitre_invisible » (CanCollide=true, donc CanQuery
  forcé) arrête le rayon (CanQuery=false sur elle ne change rien). Les 2 levés à la main -> la boutique s'ouvre
  (capture install_APRES_v5_clic_ecran_ouvre_boutique.jpg). Correction : LobbyBoutique3D.lua teste lui-même
  rayon caméra -> plan de l'écran (clic/toucher franc, pas un glissé, pas un clic de menu), sans toucher à la vitre.
- PROBLÈME 3 (fermeture) : les copies d'avatars du podium ont UpperTorso/LowerTorso en CanCollide=true (le Humanoid
  les remet à l'entrée dans le jeu) : on tient sur les épaules du n°2 (pieds 6,3 mesurés) -> la voûte du podium
  (13,3) et la vitre de la boutique (13,0) deviennent atteignables. Correction : LobbyPodium.lua recoupe CanCollide
  4 fois/s (test : remis à false, ça tient).
- Sortie (serveur) : (70,5,0), (0,-20,0), (0,90,0) -> remis sur une apparition en 0,11-0,13 s. MAIS un perso posé à
  (-40,30,40) reste debout sur le haut des murs (y 20) : dedans au sens de la règle (Y_HAUT=80). Joueurs collés entre
  eux au lobby (groupe Default) -> empilement possible. Garde-fou ajouté : LobbyMonde.lua Y_HAUT_V5 = 21 (v5 seulement).
- Sons : fontaine_eau 73228481779035 et Noel_Clochettes 110945945161361 -> Approved ; les 11 OV5_* -> tous Approved.
- Pack 129456134927695 (pack_install_02.png) installé en Edit (empreintes OK) : LobbyFontaine (SENS_CHUTE -1),
  LobbyBoutique3D (clic écran), LobbyPodium (champions sans collision), ServerScriptService.LobbyMonde (Y_HAUT_V5 21).
- Autres vérifs OK : rond au sol Caisses -> menu Caisses ; clic vitrine (présentoir arme) -> Inventaire (le
  ClickDetector passe la vitre invisible, la SurfaceGui non) ; portail PLAY fermé hors match (barrière CanCollide),
  barrière ouverte dès Etat=Match ; en match : Fontaine/Podium/Boutique3D/Lumiere/Decor/Zones retirés, Noël éteint.
- Perf PC (Studio) MATCH : moy 18,7 ms, médiane 17,2, p95 26,8 ; 667 parts dans workspace.
- Portail PLAY ouvert pendant le match (vortex vert, « REJOINS ! ») : en marchant dedans -> EnArene=true (rejoint).
  Bouton JOUER du HUD -> vote puis match (le joueur part direct). Titre VIP au-dessus du pseudo : OK (capture).
- Fin de match -> retour au lobby : Fontaine/Podium/Boutique3D/Lumiere/Decor/Zones revenus, Noël rallumé ; Podium
  publié en mode match (3 bots, VERTEX). Le match suivant démarre tout seul (le joueur repart : jeu, pas lobby).
- Sortie : pas d'erreur de script du lobby ; seuls avertissements : DataStore Studio, « Infinite yield PlayerModule »
  (ClientJeu l.728 et Glisse l.1389 : PlayerModule absent de PlayerScripts dans ce Studio ; déjà là avant moi).
- Play arrêté pour vérifier les corrections (pack 02 déjà en Edit).

## 2026-12-18 — 2e Play (code corrigé du pack 02)
- Fontaine : OffsetStudsV de la lame 5,431 -> 4,633 en 0,1 s (descend) = l'eau TOMBE maintenant. OK.
- Podium : finMatch serveur forcé (3 champions) -> 0 part avec collision dans LobbyPodiumLocal ; perso posé sur
  les épaules du n°2 (dessus 6,65) -> retombe au sol (pieds 1,80 = marche du podium). OK.
- Boutique 3D : clic souris sur l'écran (vitre invisible toujours CanCollide=true) -> la boutique s'ouvre (onglet de la
  diapo en cours, ici Passe). Capture install_CORRIGE_clic_ecran_boutique_onglet_passe.jpg. Clic ailleurs : rien. OK.
- Sortie (serveur, PivotTo) : (70,5,0) 0,07 s ; (0,-20,0) 0,05 s ; (0,90,0) 0,23 s ; (-40,30,40) 0,22 s (avant : restait
  sur le mur) ; (0,24,54) 0,18 s ; (30,25,-30) 0,18 s -> tous remis au spawn. Contrôle : saut à (5,17,5) au centre ->
  pas renvoyé. OK.
- Grimper au clavier (W + espace, avec élan, glissade Ctrl puis sauts) : cadre du portail classé -> pieds max 7,11 puis
  7,82, retombe au sol ; vitres Col_verre (-47,-17) -> max 7,83, retombe (posé exprès sur l'arête 7,70 : glisse et tombe) ;
  marches du podium -> max 10,13 (saut depuis la marche 5,9), retombe sur la marche. Personne ne reste en hauteur.
  Scan des collisions dont le dessus est entre 7 et 16 : Col_verre 10,40 / Col_graphite 8,9 et 12,0 / Col_champagne 8,6 /
  Col_Boutique 13,0 / Col_Podium 13,31 et 15,76 -> aucune n'est atteignable depuis le sol (saut 7,2) ni depuis une
  marche (podium 5,9 + 7,2 = 13,1 < 13,31) ; de toute façon le filet Y_HAUT_V5 renvoie au-dessus de 21.
- Glissade au lobby : vitesse horizontale max 41,3 studs/s (marche 21). OK.
- Perf PC au lobby : 16,69 ms moy / 16,48 médiane / 18,94 p95 (vsync 60) ; 2318 Mo ; workspace 1192 parts (750 MeshParts),
  40 lumières allumées, 74 émetteurs actifs, 16 beams. En match (1er Play) : 18,7 / 17,24 / 26,83, 667 parts.
- Mobile (Device Simulator Samsung Galaxy A06, 800x360, viewport 705x338, PreferredInput Touch) : 16,99 ms moy /
  16,56 médiane / 20,56 p95 ; HUD lisible, joystick + saut. Capture install_APRES_v5_galaxy_a06_lobby.jpg. Simulateur
  remis sur « default » (Edit Automatic / Play Level21 / Saved 10 / graphics Manual = comme au départ).
- Animations (Monde.lua) : anneaux du dôme, cristal, étoile du sapin, halo boutique tournent (près de la caméra).
- Classements (5 tableaux, « font une pause » = Studio sans DataStore), écran du passe (PALIER 1 / 50) et portail
  classé fermé (« OUVRE DANS 5J 15H », grille + cadenas) : OK. Captures install_APRES_v5_5_classements.jpg,
  install_APRES_v5_ecran_passe.jpg, install_APRES_v5_portail_classe_ferme.jpg.
- Amélioration (mon choix) : le clic de l'écran boutique ne compte que si rien de VISIBLE n'est entre la caméra et
  l'écran (rayon qui ignore les parts à Transparency >= 0,9 : la vitre invisible) -> pas d'ouverture en cliquant le
  podium ou un mur devant. Rayons testés depuis 4 points : seule la vitre invisible (T 1) est traversée.
  Pack 03 (RobloxImports/packs_v5/pack_install_03.png) = image 90080258423097 (Approved), installé en Edit : LobbyBoutique3D
  ec2c4430 = dépôt.
- Console du 2e Play : aucune erreur de script (DataStore Studio + PlayerModule seulement). Play arrêté.

## 2026-12-18 — 3e Play (pack 03) + PROBLÈME 4 (Noël)
- Boutique 3D (pack 03) : clic sur l'écran -> boutique ouverte ; mur rouge de test posé entre caméra et écran -> clic
  ne fait rien (attendu) ; mur retiré. OK.
- Match aller-retour (code final sauf Noël) : JOUER -> EnArene=true en 14 s, barrière du portail CanCollide=false ;
  en match : dossiers Fontaine / Podium / Boutique3D retirés, écran boutique coupé, aucun AudioPlayer du lobby,
  perf match PC 19,02 / 17,36 / 28,50 ms ; retour au bout de 231 s : Fontaine 60, Podium 685 (3 champions du vrai match,
  PORT CARGO, 0 collision), Boutique3D 189, écran rallumé, son de la fontaine. Puis le match suivant reprend le joueur
  tout seul (comportement du jeu, pas du lobby). Console : aucune erreur de script (client + serveur).
- PROBLÈME 4 (Noël, vu en Play) : le jeu est en StreamingEnabled. LobbyNoel se construisait UNE fois dès que
  Anim_Noel_Lumieres_1 OU le marqueur du sapin était là : dans ce Play les marqueurs sont arrivés après -> dossier
  LobbyNoelClient VIDE (pas d'éclats sur le sapin / l'étoile, pas de carillon), jamais refait ; et après un match les
  lumières des marqueurs (revenues en nouvelles instances) ne respiraient plus. Les LED (groupes) étaient déjà
  retrouvées toutes les 5 s.
  Correction dans src/StarterPlayerScripts/ClientLobby/LobbyNoel.lua : completer() appelée dans la vérif des 5 s
  (éclats refaits tant qu'ils ne sont pas complets, carillon créé quand le marqueur du sapin arrive, lumières
  retrouvées quand une est partie ou qu'un marqueur arrive) ; creerEclats/trouverLumieres retirent d'abord ce qu'ils
  avaient fait (pas de doublon) ; luminosité d'origine retenue par lumière (pas de dérive).
  Pack 04 (RobloxImports/packs_v5/pack_install_04.png) = image 132324107137107 (Approved), installé en Edit : LobbyNoel
  0a73616b = dépôt. Copie d'avant : scratchpad LobbyNoel_avant_fix.lua. À vérifier au 4e Play.

## 2026-12-18 — 4e Play (code final) + fin
- LobbyNoel (pack 04) : au démarrage dossier LobbyNoelClient = 12 (construit normalement). Test DÉTERMINISTE de la
  course : copie du module (require depuis l'outil = copie séparée) démarrée sur un faux lobby avec SEULEMENT
  Anim_Noel_Lumieres_1 -> dossier vide (bug reproduit) ; on ajoute les 3 marqueurs -> 6 s après : 12 desc (4 éclats
  actifs + Noel_Son avec AudioPlayer), lumière de l'étoile qui respire ; marqueur de l'étoile retiré puis remis
  (nouvelle instance) -> respire de nouveau, toujours 12 desc (pas de doublon) ; arreter() -> dossier détruit. OK.
- Vrai match aller-retour : en match LobbyNoelClient 12 desc / 0 émetteur actif ; retour (247 s) -> 4 émetteurs actifs,
  lumière de l'étoile 1,476 -> 1,289 (respire), LED qui changent. Console : aucune erreur ; un seul avertissement
  nouveau : ContentId 81504106 introuvable = TextureID d'un accessoire d'avatar d'un bot du podium
  (ReplicatedStorage.PodiumAvatars.Place_2.Hat1), pas du lobby.
- Studio = dépôt (Adler-32 du code dans l'éditeur) : LobbyMonde, LobbyBoutique3D, LobbyFontaine, LobbyNoel,
  LobbyPodium, Lumiere, Monde, InstalleurLobbyV5 -> tous IDENTIQUES.
- Ménage Edit : ServerStorage.InstalleurLobbyV5 supprimé. Restent pour le pilote : PiloteV5_Decodeur et
  Import_Lobby / Import_Dome / Import_Fontaine / Import_Noel / Import_Boutique / Import_Podium (modèles insérés,
  inutiles en jeu, à supprimer quand il veut) ; MapLobby (v4) gardé ; aucun objet TEST* dans workspace.
  Simulateur d'appareil remis sur « default ». Place NON sauvée, rien commité.
