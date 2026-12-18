# LOBBY v5 — INSTALLATION : compte rendu (2026-12-18)

Le lobby v5 est installé dans Studio (place 74278297522896) et vérifié en Play, en 4 sessions de Play.
La place n'est PAS sauvée et rien n'est commité. Le détail est dans JOURNAL.md (même dossier).

## IDs envoyés (tous Approved, créateur user 1582569757)

### Images

| Groupe | Nom | ID |
|---|---|---|
| Lobby | LV5_bois_couleur | 90926561269110 |
| Lobby | LV5_champagne_couleur | 123119118948826 |
| Lobby | LV5_champagne_rugosite | 118502048114391 |
| Lobby | LV5_champagne_metal | 100650242433606 |
| Lobby | LV5_terrazzo_couleur | 100966189164888 |
| Lobby | LV5_terrazzo_rugosite | 114204248483363 |
| Noël | Noel_Sapin_couleur | 112105440940458 |
| Noël | Noel_Eclat | 121186810971506 |
| Neige | flocon | 106226094323017 |
| Ciel | Ft | 115029159718882 |
| Ciel | Bk | 89182986058722 |
| Ciel | Lf | 77952189782978 |
| Ciel | Rt | 78107389681345 |
| Ciel | Up | 96013800934661 |
| Ciel | Dn | 117740612226937 |
| Fontaine | eau_ondes | 76409803382275 |
| Fontaine | eau_caustiques | 74933504361349 |
| Fontaine | eau_lame | 105784939415686 |
| Fontaine | eau_jet | 109096178459833 |
| Fontaine | goutte | 76375155087684 |
| Fontaine | ecume | 125320960969095 |
| Fontaine | brume | 81515222917728 |

### Sons (faits maison)

| Nom | ID |
|---|---|
| fontaine_eau | 73228481779035 |
| Noel_Clochettes | 110945945161361 |

Les 11 sons OV5_* ont été revérifiés : tous Approved.

### Modèles

Ils sont insérés en ServerStorage.Import_*.

| Nom | ID |
|---|---|
| Map_Lobby_v5 | 109234282002712 |
| LV5_Dome | 77931955845962 |
| LV5_Fontaine | 138793191137421 |
| LV5_Noel | 94240725638578 |
| LV5_Boutique | 113734761386948 |
| LV5_Podium | 135074845949969 |

### Packs de scripts

Ce sont des images de données, rangées dans RobloxImports/packs_v5.

| Pack | ID |
|---|---|
| pack_install_01 | 87959666350024 |
| pack_install_02 | 129456134927695 |
| pack_install_03 | 90080258423097 |
| pack_install_04 | 132324107137107 |

### Résultat de l'installeur

Il a créé ServerStorage.MapLobby_v5 :
- 6 pièces, 116 MeshParts, 163 collisions, 122 marqueurs, 16 lumières ;
- 7 images, ciel 6/6, décalages 0,000 ;
- 0 alerte.

## Fichiers du dépôt modifiés (liste exacte)

1. blender/lobby/monde_v5/lobby_installer_gen.py : tables IDS_IMAGES / IDS_CIEL / ID_NEIGE, qui gardent les IDs si on régénère.
2. blender/lobby/monde_v5/lobby_installer.lua : régénéré. Seuls les IDs changent (IMAGES, CIEL, TEXTURE_NEIGE).
3. src/StarterPlayerScripts/ClientLobby/Lumiere.lua : CIEL_V5 (6 faces) + NEIGE_TEXTURE.
4. src/StarterPlayerScripts/ClientLobby/LobbyFontaine.lua : 7 images + son ; SENS_CHUTE = -1 (l'eau montait).
5. src/StarterPlayerScripts/ClientLobby/LobbyNoel.lua : image + son ; completer(), pour reconstruire après le streaming (voir le problème 4).
6. src/StarterPlayerScripts/ClientLobby/Monde.lua : patch boutique3d/patchs/Monde.json (outils.ouvrir).
7. src/StarterPlayerScripts/ClientLobby/LobbyBoutique3D.lua : clic de l'écran par rayon caméra -> écran, avec un test « rien de visible devant ».
8. src/StarterPlayerScripts/ClientLobby/LobbyPodium.lua : les champions sans collision (forcé 4 fois par seconde).
9. src/ServerScriptService/LobbyMonde.lua : Y_HAUT_V5 = 21 (filet en hauteur, lobby v5 seulement).
10. docs/lobby_v5/installation/JOURNAL.md et COMPTE_RENDU.md (créés).

Studio et le dépôt sont identiques pour 1 à 9 (Adler-32 vérifié dans l'éditeur).

## Vérifications

Les captures sont dans C:\Users\User\Documents\SixShots_fichiers_prives\captures_lobby_v5\.

### 1. Nouvelle DA

Verdict : OK.
- Le lobby est moderne : dôme de verre, terrazzo, lames de bois, métal champagne, néons, ciel et neige.
- Captures :
  - avant : install_AVANT_v4_ensemble_play.jpg, install_AVANT_v4_ensemble_sud.jpg, install_AVANT_v4_dome.jpg, install_AVANT_v4_fontaine_classements.jpg ;
  - après : install_APRES_v5_ensemble_play.jpg, install_APRES_v5_ensemble_sud.jpg, install_APRES_v5_arrivee_hud.jpg.

### 2. Pièces

Verdict : OK.
- **Fontaine** : la lame d'eau, les 6 jets, les caustiques et le son en boucle fonctionnent. L'eau descend depuis la correction (problème 1). Capture : install_APRES_v5_fontaine.jpg.
- **Podium** :
  - sans match, les statues avec « jouer pour être ici » (install_APRES_v5_podium_statues.jpg) ;
  - avec un résultat, 3 avatars et leurs étiquettes (install_APRES_v5_podium_champions.jpg) ;
  - après un vrai match, le top 3 réel (PORT CARGO).
- **Dôme** : verre, anneaux qui tournent, cristal, suspensions. Capture : install_APRES_v5_dome.jpg.
- **Noël** : sapin, étoile qui tourne, LED qui respirent, éclats, carillon (AudioPlayer présent). Capture : install_APRES_v5_noel_caisses.jpg.
- **Boutique 3D** :
  - l'écran fait défiler les vraies offres, avec la vedette et les étagères (install_APRES_v5_boutique3d.jpg) ;
  - un clic sur l'écran ouvre la boutique au bon onglet (install_CORRIGE_clic_ecran_boutique_onglet_passe.jpg) ;
  - un clic ailleurs, ou un clic quand quelque chose cache l'écran : rien ne s'ouvre.

### 3. Ce qui marchait marche toujours

Verdict : OK.
- 12 apparitions.
- **Portail JOUER** :
  - fermé hors match (install_APRES_v5_portail_ferme.jpg) ;
  - ouvert en match, on le traverse et on rejoint le match (install_APRES_v5_portail_ouvert_vip.jpg).
- **Portail CLASSÉ** fermé, « OUVRE DANS 5J 15H » (install_APRES_v5_portail_classe_ferme.jpg).
- **4 ronds au sol** : le rond Caisses ouvre le menu (install_APRES_v5_rond_caisses_menu.jpg).
- **Caisses** sur leurs socles, Noël compris.
- **Vitrine** : un clic ouvre l'inventaire (install_APRES_v5_vitrine_clic_inventaire.jpg).
- **5 classements** (install_APRES_v5_5_classements.jpg).
- **Écran du passe** (install_APRES_v5_ecran_passe.jpg).
- **Glissade** au lobby : 41 studs/s.
- **Titre VIP** au-dessus du pseudo.

### 4. Lobby fermé

Verdict : OK.
- **Escalade au clavier** (saut, saut avec élan, glissade puis sauts) sur le cadre du portail classé, les vitres et les marches du podium : la hauteur max atteinte est de 7,1 à 10,1, puis on retombe toujours.
- **Collisions accessibles** : aucune collision au dessus entre 7 et 16 n'est atteignable. Les épaules des champions l'étaient : c'est corrigé (problème 3).
- **Renvoi au spawn** : un joueur posé dehors revient en 0,05 à 0,23 s. Points testés :
  - (70,5,0) ;
  - (0,-20,0) ;
  - (0,90,0) ;
  - (-40,30,40), où il restait debout sur le haut du mur avant le filet Y_HAUT_V5 ;
  - (0,24,54) ;
  - (30,25,-30).
- **Saut normal au centre** : pas renvoyé.

### 5. Performance

Ce sont des mesures dans Studio, plafonnées à 60 i/s.

| Situation | ms/image (moyenne / médiane / p95) | Détails |
|---|---|---|
| PC, lobby | 16,7 / 16,5 / 18,9 | workspace 1192 parts (750 MeshParts), 40 lumières, 74 émetteurs, 16 beams |
| PC, match | 18,7-19,0 / 17,3 / 26,8-28,5 | 667 parts |
| Galaxy A06 (simulateur, 705x338, tactile), lobby | 17,0 / 16,6 / 20,6 | capture install_APRES_v5_galaxy_a06_lobby.jpg |

Le simulateur a été remis sur « default ».

### 6. Match et retour

Verdict : OK.
- **En match** : la fontaine, le podium et la boutique 3D sont retirés, l'écran est coupé, les éclats de Noël sont coupés et aucun son du lobby ne joue.
- **Au retour** : tout est reconstruit et reprend.
- **Console** : aucune erreur de script dans les 4 Play.

## Problèmes trouvés et corrigés

1. **Fontaine** : l'eau montait. SENS_CHUTE vaut maintenant -1.
2. **Boutique 3D** : un clic sur l'écran n'ouvrait rien.
   - Causes : le marqueur a CanQuery = false, et la vitre invisible (collision) arrête le rayon.
   - Correction : test du rayon fait à la main, avec un contrôle d'occlusion.
3. **Podium** : les torses des champions avaient une collision. Debout sur leurs épaules, on atteignait des hauteurs interdites. La correction force CanCollide = false.
4. **Noël** : le jeu est en StreamingEnabled.
   - Problème au démarrage : la construction pouvait se faire avant l'arrivée des marqueurs, et n'était jamais refaite. Résultat : ni éclats ni carillon (vu au 3e Play).
   - Problème après un match : les lumières des marqueurs ne respiraient plus.
   - Correction : completer(), lancée toutes les 5 s au lobby. Vérifié par un test reproductible puis par un vrai match.

## Problèmes restants (pas réglés par moi)

1. **Textes en anglais** :
   - sur le podium (« LAST MATCH », « KILLS », « PLAY A MATCH TO BE HERE ») ;
   - sur l'écran de la boutique 3D ;
   - dans le menu de la boutique (FEATURED, LUCK, COLORS).
   
   Cela relève de l'agent traductions : son commit a3f5efc est dans le dépôt, mais je n'ai pas vérifié s'il est installé dans Studio.
2. **Avertissements « ContentId … No asset content representation found »** :
   - ils concernent les nouvelles images, qui s'affichent pourtant, et 4 IDs qui ne sont pas à moi : 86256720336071, 99208853433382, 117384010488746, 135361877707695 ;
   - autre avertissement, 81504106 introuvable : c'est un accessoire d'avatar d'un bot du podium.
3. **PlayerModule absent dans ce Studio** : on voit « Infinite yield » dans ClientJeu l.728 et Glisse l.1389. Ce n'est pas lié à l'installation ; les déplacements marchent.
4. **Attribut SortieHaut = 80 de MapLobby_v5** : il est seulement informatif. Le code utilise Y_HAUT_V5 = 21.
5. **Enchaînement des matchs** : après un match, le jeu relance tout seul le match suivant et y reprend les joueurs. On voit donc peu le podium après un match (c'est le comportement du jeu).
6. **Galaxy A06** : la barre du bas et le bouton JOUER prennent une grande part de l'écran. C'est l'interface, hors de mon périmètre.
7. **Carillon de Noël** : il joue toutes les 45 à 90 s, à moins de 60 studs. Je l'ai vérifié par l'objet AudioPlayer, je ne l'ai pas entendu.
8. **Écarts Studio / dépôt venant d'autres sessions** (pas touchés) :
   - Economie : les kills paient sans plafond KILLS_PAYES_MAX côté Studio ;
   - Passe : XP_KILL vaut 10 dans Studio et 15 dans le dépôt ;
   - BarrePasse : 1152 lignes dans Studio contre 1071 dans le dépôt ;
   - ChargementLangue : changé depuis dans le dépôt par a3f5efc ;
   - AnimsRare / FinisherRare : une ligne ;
   - scripts Requiem.
9. **ID du Studio changé en cours de route** : 5eb5b1e2… est devenu 60dfdb04-c119-4ccb-a3d0-f454c5d2d957, pour la même place.

## Pour le pilote

1. Supprimer ServerStorage.PiloteV5_Decodeur et, quand il veut, les 6 modèles Import_* : ils ne servent plus. MapLobby (v4) est gardé.
2. Committer les fichiers listés plus haut.
3. Le user : Ctrl+S, puis Publier.

## Mes choix

1. Les IDs sont rangés dans le générateur, pour ne pas être perdus si on régénère.
2. Le clic de l'écran se fait par un test de rayon, plutôt que d'enlever la collision de la vitre (qui empêche de monter).
3. Un filet Y_HAUT_V5 = 21 en hauteur, pour la v5 seulement.
4. Les champions du podium sont forcés sans collision.
5. completer() dans LobbyNoel.
