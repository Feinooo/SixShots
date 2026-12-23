# SixShot Revolvers

Jeu **Roblox** de combat en arène à la première personne (FPS) : chaque combattant dispose uniquement d'un **revolver à 6 balles** (le **Sheriff**) et d'un **couteau**. Précision, mouvement nerveux, finishers spectaculaires, lobby 3D interactif et progression saisonnière.

![SixShot Revolvers](page_jeu/images/vignette_1_duel.png)

---

## Sommaire

- [Gameplay & Modes](#gameplay--modes)
- [Les 6 Maps](#les-6-maps)
- [Entrée en jeu & Lobby 3D](#entrée-en-jeu--lobby-3d)
- [Arsenal, Skins & Finishers](#arsenal-skins--finishers)
- [Économie, Caisses & Passe de combat](#économie-caisses--passe-de-combat)
- [Langues & Réglages](#langues--réglages)
- [Architecture du dépôt](#architecture-du-dépôt)
- [Installation dans Roblox Studio](#installation-dans-roblox-studio)
- [Pipeline Blender & Audio](#pipeline-blender--audio)
- [Documentation](#documentation)

---

## Gameplay & Modes

- **Match à mort (FFA) — 8 combattants, 4 minutes** : les places libres sont complétées par des bots. À la fin du chrono, le joueur avec le plus de kills gagne (départage au moins de morts, puis au premier arrivé au score).
- **Mode Classé (1v1)** : duels 1 contre 1 sans bots, premier à **7 kills** (4 min max), système de points Elo (`RP`) réparti sur **7 rangs** (`IRON`, `BRONZE`, `SILVER`, `GOLD`, `PLATINUM`, `DIAMOND`, `SIXSHOOTER`, chacun en 3 divisions `III → I`, débloqué au palier 5).
- **Sheriff (revolver 6 coups)** :
  - **1 tir = 1 kill** (tête 667, corps/membres 100), rechargement balle par balle.
  - **Balistique physique** : vitesse, gravité, ricochets sur angles rasants (jusqu'à 2 rebonds) et traversée des matériaux selon leur dureté, avec lag compensation côté serveur.
  - **Compteur de kills à vie** intégré sur l'arme (suivi par famille de skin).
- **Couteau** : 50 dégâts, enchaînement de coups calé sur le balayage réel de la lame à l'écran, et *barrel-jump* sur les barils explosifs.
- **Mouvement & survie** :
  - Pas de régénération passive : chaque élimination rend **+20 PV**.
  - Glissade, *slide-jump*, *jump pads*, barils explosifs en chaîne, bouclier d'apparition de 2 s (annulé dès le premier tir).
  - À la mort : 10 s de spectateur (touche **Espace** pour réapparaître immédiatement).

### Contrôles par défaut (PC)

Toutes les touches sont modifiables en jeu (presets **QWERTY / AZERTY** sauvegardés).

| Action | Touche |
|---|---|
| Se déplacer | `W A S D` (ou `Z Q S D`) |
| Sauter / Réapparaître | `Espace` |
| Glissade | `Ctrl gauche` |
| Tirer / Coup de couteau | `Clic gauche` |
| Viser (ADS) | `Clic droit` |
| Recharger | `R` |
| Inspecter l'arme | `T` |
| Sheriff / Couteau | `1` / `2` |
| Changement rapide | `Q` |
| Tableau des scores | `Tab` |
| Menu pause | `M` |

---

## Les 6 Maps

Avant chaque partie, les joueurs votent entre **2 maps** tirées au hasard parmi **6 arènes** aux identités distinctes :

![Les 6 maps de SixShot Revolvers](page_jeu/images/vignette_6_maps.png)

| Map | Ambiance |
|---|---|
| **TOYBOX** | Forteresse rétro en briques colorées |
| **PORT CARGO** | Port maritime stylisé à conteneurs |
| **GRIDLOCK** | Arène quadrillée lumineuse |
| **SANDBAR** | Crique ensoleillée sur plage |
| **VERTEX** | Arène quadrillée autour d'une fosse centrale |
| **SNOWGLOBE** | Place de village de Noël |

---

## Entrée en jeu & Lobby 3D

- **Écran de chargement SixShot Revolvers** (`ReplicatedFirst`) : barillet animé à 6 chambres avec mire rotative, insertion progressive des balles (`0/6 → 6/6`), progression réelle du chargement (modèles, profil, langue, icônes), badge d'événement dynamique et astuces traduites.
- **Choix du Sheriff de départ** : dès la fin du premier chargement, écran cinématique plein écran proposant **5 cartes 3D rotatives** pour choisir gratuitement son premier Sheriff parmi **Service**, **Frontier**, **Marshal**, **Ironclad** ou **Tactical** (débloqué et équipé immédiatement ; les 4 autres restent obtenables via la piste gratuite du Passe de combat sans doublon).
- **Lobby 3D interactif (v5)** : salon 3D explorable avec ambiance musicale pop/funk joyeuse et dynamique dédiée au lobby (fondu doux à l'entrée en match, baisse automatique en vitrine/ouverture de caisses, réglable dans `SETTINGS > AUDIO`), portails **PLAY** et **RANKED**, fontaine centrale, podium des 3 meilleurs joueurs, tableaux de classements top 100 en direct, stands dédiés (Caisses, Inventaire, Passe, Boutique, Récompenses quotidiennes, Réglages) et décor saisonnier **Événement d'Hiver 2026** (désactivé automatiquement après la fin de l'événement).
- **Vitrine d'armes 3D** : inspection rapprochée de n'importe quel skin dans une salle dédiée, avec déclenchement interactif des animations (sortie, tir, recharge, inspection) et aperçu complet des **finishers** (y compris le ragdoll physique réel).

---

## Arsenal, Skins & Finishers

Le catalogue regroupe **125 Sheriffs** (45 skins distincts + 80 variantes couleur) et **2 couteaux** (**Classic** + couteau exclusif **Hollyquill**), répartis sur **6 niveaux de rareté** plus **2 catégories spéciales** (`SEASON 1` et `LIMITED`). Chaque élimination déclenche un **finisher local** visible par tous les joueurs.

![Skins et Finishers de SixShot Revolvers](page_jeu/images/vignette_4_skins.png)

| Rareté | Skins Sheriff | Effets & Finishers |
|---|---|---|
| **COMMON** (5) | `Service`, `Frontier`, `Marshal`, `Ironclad`, `Tactical` | Modèles dédiés (1 choisi au départ, 4 dans le Passe gratuit), finisher **Ragdoll** physique |
| **UNCOMMON** (10) | `Sovereign`, `Glacier`, `Venom`, `Solaris`, `Crimsonite`, `Sakura`, `Cobalt`, `Viper`, `Nebula`, `Aegis` | Modèles sculptés PBR dédiés, finisher **Ragdoll** physique |
| **RARE** (10) | `Valkyrie`, `Tempest`, `Phantom`, `Inferno`, `Chronos`, `Ronin`, `Pulse`, `Eclipse`, `Zenith`, `Vortex` | Pièces cinétiques animées, néons réactifs et **FinisherRare** (impulsion cinétique & éclats teintés) |
| **EPIC** (10) | `Astral`, `Obsidian`, `Seraph`, `Specter`, `Plasma`, `Kitsune`, `Kraken`, `Titan`, `Nova`, `Frostwyrm` | Double-cinétique, noyau gyroscopique, sons synthétisés sur mesure et **10 finishers uniques** (`FinisherEpic`) |
| **LEGENDARY** (4) | `Gaia`, `RGX Cyber` (+ 4 variantes : `Crimson`, `Cobalt`, `Gold`, `Violet`), `Water Gun`, `Cursed Treasure` | Un seul finisher chacun. **Gaia** : ailes cristallines animées et **Floraison de cristal** (éclatement rubis & cœur flottant) · **RGX** : écran OLED de killstreak & désintégration en voxels néon · **Water Gun** : réservoir d'eau physique clapotant, pompe & **FinisherEau** · **Cursed Treasure** : **FinisherPirate** (*The Captain's Due*) |
| **MYTHIC** (4) | `Mosquito`, `Requiem`, `Dawnlotus`, `Reckoning` | Un second finisher dès 5 kills de série : **FinisherMosquito** (*Last Bite* et **The Queen**) · **FinisherRequiem** (*Verdict des âmes* et **Cathédrale du Requiem**) · **FinisherDawnlotus** (*Mirror Pond* et **Koi Ascension**) · **FinisherReckoning** (*The Weighing* et **Day of Reckoning**) |
| **SEASON 1** (1) | `Wyrmfire` | Exclusif palier 50 Premium du Passe Saison 1 · **FinisherWyrmfire** (*Incinération* et **Wyrm's Maw** dès 5 kills de série) |
| **LIMITED** (1) | `Hollyquill` *(bundle Sheriff + couteau)* | Exclusif **Événement d'Hiver 2026**, limité à **100 exemplaires numérotés** (`WINTER 2026 #N`) · **FinisherHollyquill** (*Boule de piquants* et **Yule Storm** dès 5 kills de série) |

![Finishers de SixShot Revolvers](page_jeu/images/vignette_3_finishers.png)

> Tous les couteaux déclenchent également un finisher dédié (`FinisherCouteau` : ragdoll figé puis coupe horizontale).
>
> Un finisher spécial « 5 kills ou plus » est réservé aux skins **MYTHIC**, d'événement ou de saison (2026-12-23).

---

## Économie, Caisses & Passe de combat

Aucune mécanique pay-to-win : les achats sont strictement cosmétiques ou liés à la progression.

- **Gains en match** : `5 pièces` par kill (`+2` tir tête, sans plafond), `20 pièces` en fin de partie, bonus podium (`30 / 20 / 10`), `10 XP` par kill (`+5` tir tête) et **XP x2 sur les 3 premières parties de la journée (UTC)**.
- **Caisses** (ouverture 3D animée avec probabilités transparentes affichées avant ouverture) :
  - **STARTER CRATE** : gagnée dans le Passe gratuit et la connexion quotidienne (skins, pièces, XP, caisses).
  - **OUTLAW CRATE** (`1 250 pièces`) — chance de **Gaia**.
  - **BOUNTY CRATE** (`3 250 pièces`) — chance de **Mythic** (`Mosquito`, `Requiem`, `Dawnlotus`, `Reckoning`) et de **Legendary** (`RGX Cyber`, `Gaia`, `Water Gun`, `Cursed Treasure`).
  - **LEGEND VAULT** (`8 000 pièces`) — meilleures chances **Mythic**.
  - **CHRISTMAS CRATE** (`12 500 pièces`, événement Hiver 2026) — seule source du bundle **Hollyquill** (0,2 %, jusqu'au 6 janvier 2027 UTC ou épuisement des 100 exemplaires) ; **CHRISTMAS CRATE X2** (0,4 %) offerte au 10e jour de connexion pendant l'événement.
- **Passe de combat Saison 1** : **50 paliers** (piste gratuite : pièces, 32 caisses, les 4 autres Sheriffs basiques, `Solaris`, `Eclipse` et `Frostwyrm` ; piste Premium : pièces, 26 caisses dont 5 CHRISTMAS CRATE, `Crimsonite`, `Sovereign`, `Chronos` et **Wyrmfire** au palier 50). Les chances sont montrées avant l'achat du Premium ; dans les pays où les objets aléatoires payants sont interdits, ses caisses deviennent des pièces.
- **Récompenses quotidiennes** : cycle de **10 jours** qui ne repart jamais à zéro si un jour est manqué.
- **Boutique** : onglets dédiés (À la une, Caisses, Boosts `LUCK` conformes aux règles régionales Roblox, `VIP`, couleurs de skin à 10 Robux, Passe, Pièces, Offres, Game Pass `2X COINS`).

---

## Langues & Réglages

- **16 langues supportées** : anglais par défaut + **15 traductions complètes** (`fr`, `es`, `pt`, `de`, `it`, `pl`, `tr`, `ru`, `id`, `vi`, `th`, `ja`, `ko`, `zh-cn`, `zh-tw`). Détection automatique dès l'écran de chargement à partir de la langue du compte Roblox, avec sélecteur manuel dans `SETTINGS`.
- **Personnalisation complète** : réticule configurable (5 styles, 8 couleurs, taille, écart, épaisseur, contour, dynamique), FOV, sensibilité normale et visée, volumes musique/effets séparés, support tactile.

---

## Architecture du dépôt

```text
SixShots/
├── src/
│   ├── ReplicatedFirst/
│   │   └── ChargementLangue.client.lua     Écran de chargement SixShot + préchargement langue/assets
│   ├── ReplicatedStorage/
│   │   ├── LobbyCommun.lua                 Catalogue partagé (raretés, skins, caisses, passe, classé, économie)
│   │   ├── Traduction.lua                  Moteur de traduction dynamique
│   │   ├── Traductions/                    16 dictionnaires (en, fr, es, pt, de, it, pl, tr, ru, id, vi, th, ja, ko, zh-cn, zh-tw)
│   │   ├── AnimsSkins.lua                  Animations skins (Gaia, RGX, dispatchers)
│   │   ├── AnimsRare.lua, AnimsEpic.lua    Animations cinétiques Rare & Epic
│   │   ├── AnimsWaterGun.lua               Mécanique & eau du Water Gun
│   │   ├── AnimsWyrmfire.lua               Animations du Wyrmfire
│   │   ├── AnimsHollyquill.lua             Animations du Hollyquill
│   │   ├── FinisherRagdoll.lua             Finisher physique ragdoll (skins basiques & peu communs)
│   │   ├── FinisherRare.lua                Finisher cinétique Rare
│   │   ├── FinisherEpic.lua                10 finishers uniques Epic
│   │   ├── FinisherEau.lua                 Finisher Water Gun (Geyser x5 retiré du jeu)
│   │   ├── FinisherWyrmfire.lua            Finisher Wyrmfire (+ Wyrm's Maw x5)
│   │   ├── FinisherHollyquill.lua          Finisher Hollyquill (+ Yule Storm x5)
│   │   ├── FinisherCouteau.lua             Finisher couteau
│   │   ├── ExplosionBaril.lua              Prédiction & effets des barils explosifs
│   │   └── ServiceVitrine.lua              Rendu 3D & aperçus d'armes
│   ├── ServerScriptService/
│   │   ├── ArenaServer.server.lua          Serveur principal : matchs, maps, tirs, bots, scores, DataStore
│   │   ├── Economie.lua                    Inventaire, starter, pièces, XP, passe, caisses, limite Hollyquill, Robux
│   │   ├── Classe.lua                      Mode classé 1v1 (matchmaking MemoryStore, Elo/RP)
│   │   ├── LobbyMonde.lua                  Installation du lobby 3D v5, zones, enseignes, retrait auto de Noël
│   │   ├── LobbyPodiumServeur.lua          Podium serveur des meilleurs joueurs
│   │   ├── AdminLobby.lua                  Commandes & outils d'administration lobby
│   │   └── ChatBots.server.lua             Messages de chat des bots en arène
│   └── StarterPlayerScripts/
│       ├── ArenaJeu.client.lua             Client combat : caméra FPS, armes, mouvements, HUD, sons
│       ├── ArenaMenu.client.lua            Réglages, touches, menu pause, aide
│       ├── Finishers.client.lua            Orchestrateur des finishers (Gaia, RGX, modules dédiés)
│       ├── ClientLobby.client.lua          Point d'entrée du lobby client
│       ├── ClientLobby/                    Modules UI & 3D du lobby (ChoixDepart, Vitrine, Inventaire, Caisses,
│       │                                   Ouverture*, Boutique*, Passe, Connexion, Classe, Classements, Hud,
│       │                                   Monde, Zones, Glisse, Lumiere, LobbyBoutique3D, LobbyFontaine,
│       │                                   LobbyNoel, LobbyPodium, Admin, TitreVIP, Style, Etat...)
│       ├── BarrePasse.client.lua           Barre de progression du Passe
│       ├── ClientTraduction.client.lua     Traduction en direct des interfaces
│       ├── ClientChatBots.client.lua       Affichage du chat des bots
│       └── PosesPersos.client.lua          Poses des personnages
├── blender/                                Modélisation procédurale Python, FBX, textures PBR et rendus
│   ├── skins_basiques/, skins_rare/,       Skins Sheriff par palier de rareté
│   ├── skins_epic/, skins_epic_v2/
│   ├── gaia/, gaia_v3/, rgx/, watergun/,   Skins spéciaux & saisonniers
│   ├── wyrmfire/, hollyquill/
│   ├── maps/                               Maps Blender (Sandbar, Vertex, Snowglobe, Gridlock, Cargo, Arcade)
│   └── lobby/                              Lobby 3D (v4/v5 : dôme, fontaine, boutique, podium, Noël, caisses)
├── audio/                                  Synthèse Python (numpy) des sons maison (.wav + spectrogrammes)
├── sons/                                   Outils audio complémentaires
├── page_jeu/                               Vignettes, icônes et scripts de rendu de la page Roblox
├── images_ui/                              Éléments graphiques d'interface
└── docs/                                   Documentation technique, passation, économie et journaux
```

---

## Installation dans Roblox Studio

1. Ouvrir ou créer une place dans **Roblox Studio** et placer les scripts selon la hiérarchie de `src/` :
   - `src/ReplicatedFirst/ChargementLangue.client.lua` → `LocalScript` dans `ReplicatedFirst`
   - `src/ReplicatedStorage/*` → `ModuleScript` dans `ReplicatedStorage` (avec le dossier `Traductions/`)
   - `src/ServerScriptService/ArenaServer.server.lua` → `Script` nommé `Script` dans `ServerScriptService` (`ChatBots.server.lua` en `Script`, les autres `.lua` en `ModuleScript`)
   - `src/StarterPlayerScripts/*.client.lua` → `LocalScript` dans `StarterPlayer > StarterPlayerScripts` (`ArenaJeu` → `ClientJeu`, `ArenaMenu` → `ClientMenu`, `ClientLobby` avec ses `ModuleScript` enfants de `ClientLobby/`)
2. Importer les modèles 3D (`.fbx` depuis `blender/`) :
   - Armes et bras (`SheriffMesh`, `SheriffMesh_<Id>`, `KnifeMesh`, `KnifeMesh_Hollyquill`, `BrasMesh`) dans `ReplicatedStorage`
   - Maps et lobby (`MapLobby_v5`, `MapArcade`, `MapGridlock`, `MapSandbar`, `MapVertex`, `MapSnowglobe`, `MapCargo`, etc.) dans `ServerStorage`
3. Activer `Allow HTTP Requests` / `Studio Access to API Services` selon besoin pour tester les DataStores (en mode Solo Studio sans API, la sauvegarde fonctionne en mémoire).

### Outils d'administration (Studio & admins autorisés)

- **En match** : `F2` mode invincible (God Mode), `F3` / `Maj+F3` poser un mannequin (normal ou bouclier), `F4` retirer les mannequins, `F5` mettre les bots en pause, `F6` debug balistique, `F8` ralenti.
- **Au lobby** : panneau admin intégré (attribution de pièces/XP/caisses/skins, test `LUCK` et `VIP`, vue « joueur normal », réinitialisation du choix de starter et remise à zéro de progression).

---

## Pipeline Blender & Audio

Les armes, les caisses, le lobby 3D et les arènes sont générés **par script Python dans Blender**, puis exportés en `.fbx` avec leurs textures PBR :

```bash
blender --background --factory-startup --python blender/sheriff.py -- <dossier_rendus> <fichier.fbx>
```

Les effets sonores maison (`audio/`) sont générés par synthèse Python (`numpy` / `scipy`), avec un script dédié par famille d'arme (`basique_sons.py`, `watergun_sons.py`, `hollyquill_sons.py`, `epic_v2/`, `lobby_sons.py`, etc.).

---

## Documentation

- **Guide de reprise / architecture** : [docs/PASSATION_GEMINI.md](docs/PASSATION_GEMINI.md)
- **Économie, probabilités et équilibrage** : [docs/lobby/ECONOMIE.md](docs/lobby/ECONOMIE.md)
- **Système de traduction** : [docs/traduction/LISEZMOI.md](docs/traduction/LISEZMOI.md)

---

## Note

Le code source et les commentaires sont rédigés en **français** ; les textes du jeu sont écrits en **anglais** et traduits automatiquement dans **15 autres langues**. Les fichiers propriétaires tiers (sons/polices/modèles d'origine externe) sont exclus du dépôt via `.gitignore`.
