# Passation : Six Shots → Gemini NEON

Ce document résume tout ce qui a été fait sur le projet depuis le 2026-11-30, comment on travaille, et les règles à respecter. Lis-le en entier avant de toucher à quoi que ce soit. Mis à jour le 2026-12-10.

## 1. Le projet en 30 secondes

**Six Shots** est un jeu Roblox de combat en arène à la première personne. Chaque joueur a un **revolver (le « Sheriff », 6 balles)** et un **couteau**. Match à mort jusqu'à 40 kills, 8 combattants (les places libres sont prises par des bots).

Il est **inspiré des mécaniques** du jeu « Arène des revolvers », mais on garde **notre nom, nos maps, nos skins et nos sons**. On ne recopie ni les assets, ni les sons, ni les modèles d'un autre jeu. Les clips d'autres jeux servent de **référence de ressenti** (mouvement, hitbox, HUD, couleurs), jamais de matière à extraire.

- Dépôt GitHub **public** : `Feinooo/SixShots` (branche `main`). Pousser après chaque commit.
- Dossier local : `C:\Users\User\Documents\SixShots`.
- Le code et les commentaires sont en **français**. Le texte affiché dans le jeu est en **anglais**. Pas d'emoji ni d'icônes dans les menus.

## 2. Qui est le user et comment il travaille

- Francophone, débutant en Roblox, ton familier : **réponds en français, simplement**.
- Il veut qu'on **agisse sans demander** et qu'on **commite après chaque modif**.
- Il envoie ses idées par **captures d'écran** (`C:\Users\User\Pictures\Screenshots`), par **clips Medal** (`C:\Medal\Clips\Roblox`), et par **schémas Excalidraw** (.svg). Un schéma se lit en le rendant avec `msedge --headless --screenshot`, puis en mesurant les positions en % de l'écran. Flèches orange = profondeur.
- Il rejette vite ce qui « fait IA » ou trop chargé. Quand sa demande est ambiguë, propose 2-3 croquis ASCII au choix plutôt que de deviner.
- Il fait tourner plusieurs IA en parallèle : **une session = une zone**. Ne sors pas de ta zone (scripts de jeu, modèles 3D, ou maps) sans qu'il le demande, sinon tu écrases le travail d'une autre session. Avant de modifier un fichier, regarde `git status` : s'il a des modifs non commitées, ne les mélange pas aux tiennes.
- Après chaque changement, **rappelle-lui de sauvegarder/publier la place dans Studio**.
- Vocabulaire : pour lui, **« bumpers » = les jump pads** (les ronds lumineux qui font rebondir), pas les murs.

## 3. Architecture du code

Dans le dépôt :

| Fichier | Dans Studio | Rôle |
|---|---|---|
| `src/ServerScriptService/ArenaServer.server.lua` | `ServerScriptService.Script` | Serveur : matchs, maps, tirs, bots, scores, sauvegardes, lumière |
| `src/StarterPlayerScripts/ArenaJeu.client.lua` | `StarterPlayerScripts.ClientJeu` | Client en jeu : caméra FPS, armes, gestes, HUD, sons |
| `src/StarterPlayerScripts/ArenaMenu.client.lua` | `StarterPlayerScripts.ClientMenu` | Menu 3D, loadout, classements, réglages |
| `src/ReplicatedStorage/AnimsSkins.lua` | `ReplicatedStorage.AnimsSkins` | Animations propres aux skins (Gaia, RGX) ; passe la main à `AnimsWaterGun` pour le Water Gun |
| `src/ReplicatedStorage/AnimsWaterGun.lua` | `ReplicatedStorage.AnimsWaterGun` | Tout ce qui bouge et sonne sur le Sheriff « Water Gun » : eau de la boule, piston + ressort, canal lumineux, pompe, sons, giclée de tir |
| `src/ReplicatedStorage/FinisherEau.lua` | `ReplicatedStorage.FinisherEau` | Finisher du Water Gun : la boule d’eau qui éclate (normal) et le « GEYSER » (série de 5 kills et plus) |
| `src/ReplicatedStorage/FinisherRagdoll.lua` | `ReplicatedStorage.FinisherRagdoll` | Finisher « Ragdoll » des skins simples : vrai ragdoll physique sur une copie du corps (appelé par `StarterPlayerScripts.Finishers`) |
| `blender/skins_simples/` + `docs/skins_simples/` | `ReplicatedStorage.SkinsSA` | Skins simples du Sheriff (textures PBR sur le RGX) : contrat, marche à suivre, un dossier par skin |
| `blender/skins_basiques/` + `docs/skins_basiques/` | `ReplicatedStorage.SheriffMesh_<Id>` | Les 5 skins de base du Sheriff (Service, Frontier, Marshal, Ironclad, Tactical) : un vrai modèle par skin, profil « Basique » commun |
| `src/ReplicatedStorage/LobbyCommun.lua` | `ReplicatedStorage.LobbyCommun` | Catalogue du LOBBY lu par serveur ET client : raretés, caisses et chances, passe 50 paliers, 10 jours de connexion, produits Robux (`PRODUITS`, `ID_PRODUITS`), rangs du classé, Noël (`NOEL.FIN`, `NOEL.LIMITE`) |
| `src/ServerScriptService/Economie.lua` | `ServerScriptService.Economie` | Sauvegarde à verrou de session, pièces, passe, caisses, limite des 100 Hollyquill, reçus Robux, pays restreints |
| `src/ServerScriptService/Classe.lua` | `ServerScriptService.Classe` | Mode classé (duels 1 contre 1, file MemoryStore, RP) |
| `src/ServerScriptService/LobbyMonde.lua` | `ServerScriptService.LobbyMonde` | Pose le lobby où l'on marche (`ServerStorage.MapLobby`), zones, portails |
| `src/StarterPlayerScripts/ClientLobby*` | `StarterPlayerScripts.ClientLobby` (+ modules) | Menus du lobby : HUD, Inventaire, Passe, Caisses, Ouverture, Boutique, Connexion, Classements, Classe, Zones, Monde |
| `blender/*.py` | — | Scripts qui modélisent armes, bras, maps (voir §8) |

Notions clés :

- **Remotes** dans `ReplicatedStorage.ArenaRemotes` : `Jouer`, `Tir`, `Touche`, `Kill`, `Niveau`, `Actif`, `Admin`, `AdminTest`, etc.
- **CONFIG** en haut du serveur : réglages (vitesses, bots, balles, hitbox, surfaces…). Le client lit une copie via l'attribut `Config`.
- **ClientJeu est à la limite des 200 variables locales** du chunk principal (erreur « Out of local registers »). Tout code neuf va dans un bloc `do ... end` ou dans une fonction.
- Les maps sont construites par le serveur. L'**Arcade** vient d'un modèle Blender importé (`ServerStorage.MapArcade`), les 6 autres (DUNES, DOCKS, WAREHOUSE, ROOFTOP, OUTPOST, TEMPLE) sont générées par code.
- `ServerStorage` garde les anciennes versions des modèles (`*_ancien`) : ne les supprime pas.

## 4. Ce qui a été fait, dans l'ordre

1. **2026-11-30 / 12-01 : base du jeu.** Match à mort, vote de maps, menu 3D (PLAY / LOADOUT / LEADERBOARDS / SETTINGS), top 100 en OrderedDataStore, réglages sauvegardés, caméra FPS faite main, touches modifiables. Vol de vie : +20 PV par kill, **pas de régénération**. Mort = 10 s de spectateur (3e personne), Espace pour réapparaître.
2. **12-01 → 12-03 : armes et bras dans Blender.** Sheriff (plusieurs versions), couteau (baïonnette), bras bloc style Roblox R6. Gestes humains (sortie lancée du couteau, coups, inspections), copiés au pixel depuis des clips de référence ou depuis des schémas du user. 4 coups de couteau enchaînés, extraits d'une animation FBX qu'il a fournie.
3. **12-01 → 12-03 : map Arcade** faite en Blender (v1 à v3e) : grille de 4 studs, rampes, jump pads, murs modernisés. Plusieurs allers-retours de DA (nuit annulée, ombres retirées).
4. **12-03 : tirs et hitbox.** Lag compensation (historique 30 Hz), balles physiques (vitesse, gravité, ricochets, pénétration), mode admin (F2 invincible, F3 mannequin, F4 les retirer, F5 bots en pause, F6 debug balle, F8 ralenti).
5. **12-04 : skins du Sheriff.** Neo-Cyber puis **Gaia** (principal, avec animations dans `AnimsSkins`). Hitbox finale = celle d'« Arène des revolvers » : le **client décide** du touché, le serveur vérifie. Tête = 667, corps = 100 (un kill en un tir au corps).
6. **12-04 : mouvement nerveux.** Marche 21, saut, glissade (48 → 24), slide-jump enchaîné, bumpers.
7. **12-06 / 12-07 : bots, sons, fluidité.** Bots déguisés en joueurs (pseudos et skins de départ Roblox), réglage de difficulté **validé par le user** (voir §6). Sons 3D des tirs adverses. Collision désactivée entre persos.
8. **12-07 : HUD refait** d'après ses clips : barre de vie en 2 parallélogrammes (bleu / orange / rouge, **jamais de vert**), cartes d'armes avec le modèle 3D, fil des kills en couleur, flamme de série animée, compteur de pièces avec récolte 3D, touche Q (arme rapide), couteau en continu en restant appuyé.
9. **12-07 soir / 12-08 : DA « full saturée »** (commits 6c46604, 8e1026e, a7d299e) :
   - lumière plein jour, ciel cyan, ombres bleutées, saturation 0.45 sur toutes les maps (`saturer()` dans `appliquerLumiere`, `STYLE_SATURE`) ;
   - LEVEL UP refait : un seul bandeau penché (style HUD), un son par geste, sons montés deux fois à sa demande ;
   - **map Arcade façon Arène** : surfaces classiques de Roblox (studs sur les dessus, treillis en losanges sur les côtés) en calques `Texture` transparents (`CONFIG.SURFACES`, `poserSurfaces`), sol vert menthe, murs bleu lavande, plateformes crème ;
   - sons des pièces baissés d'environ 25 %.
10. **12-08 : Sheriff RGX** (sessions Antigravity, commits c9555bf et 15ec274) : modèle Blender `blender/rgx/` (script `build_sheriff_rgx.py`, anims `build_rgx_anims_chromas.py`), 5 chromas mythiques, sons dédiés (`RGX_CUSTOM` dans `AnimsSkins`), écran OLED avec compteur de kill streak **persistant** (`seriePersistante` sauvegardé, attribut `KillStreakPersistant`, remis à 0 à la mort), bandeau du haut. Attention : ce travail était resté **seulement dans Studio** : il a été reporté dans le dépôt le 12-09 en rejouant les `multi_edit` des transcripts.
11. **12-09 : sons et murs** (commit 86ba4a9) :
   - crescendo de kills RGX remis en **V1** (la V2 « carillon » lui plaisait moins ; ids V2 notés en commentaire dans `RGX_CUSTOM`) ;
   - **un perso collé derrière un mur n'est plus ni visible ni touchable** (voir la règle « Murs » en §5).
12. **12-09 : kills, finisher, couteau** :
   - **série de kills RGX** : tous les kills la font monter (Sheriff **et** couteau), paliers 1 → 5 (5 = son « Ace ») puis variantes au-delà (6-9 un peu plus aigus, retour au son normal tous les 5 kills). Remise à 0 à la mort (règle de `KillStreakPersistant`). `jouerKillRGX` dans `AnimsSkins`, `jouerSonKill` dans ClientJeu ;
   - **finisher « RGX » à chaque kill** (Sheriff non Gaia et couteau) : désintégration en voxels néon à la couleur du skin du tueur, 0,85 s, purement visuel, ne bloque rien (`demarrerRGX` / `majRGX` dans `Finishers`). Le Gaia garde son finisher. Le tueur n'entend pas les petits sons du finisher (il a déjà le son de kill) ;
   - **prise en main du Gaia** (`sortieSheriff`) inchangée, et **reprise par tous les Sheriff RGX** (à sa demande). `sortieSheriffRGX` reste dans `GESTES` pour revenir en arrière ;
   - **couteau plus rapide** : sortie ×1,4 (`vitessePiste`), utilisable après 0,16 s ; rangement 0,10 s et départ 0,05 s (le Sheriff garde 0,15 s et 0,08 s) ; inspection (T) 3,2 s → 2,0 s ; T pendant la sortie enchaîne l'inspection à 0,75 s au lieu d'être ignoré ; T en pleine inspection ne la relance plus (pas de saut).
13. **12-09 : Sheriff « Water Gun »** (pistolet à eau, skin `WaterGun`, 12 000 pièces) :
   - **modèle** : `blender/build_watergun.py` part du pistolet d'un tiers (fichiers dans `blender/watergun/original/`, **non publiés** : voir `.gitignore`) et le transforme ; `blender/export_watergun.py` produit le FBX du jeu + 3 textures cuites ; `blender/watergun_installer.lua` (barre de commande de Studio) pose les matières sur `ReplicatedStorage.SheriffMesh_WaterGun`. Le modèle a l'attribut **`CouleursFixes`** : `construireArmeMesh` garde alors couleurs, matières et transparences telles quelles ;
   - **réservoirs d'eau dans Roblox** (ce qui marche, vérifié par captures) : coque `Glass` (transparence 0,74) + volume d'eau **opaque** (`SmoothPlastic` blanc, dégradé peint dans les **couleurs de sommet**) + bulles `Neon` posées **entre** l'eau et le verre (noyées dans l'eau, elles sont invisibles) + fond bleu profond décollé du flanc (sinon les deux faces se battent). 7 calottes d'eau par réservoir (`Eau_G_0..6`), une seule visible = le nombre de balles ;
   - **animations** (`AnimsWaterGun.offsets`) : la calotte d'eau tourne autour du centre de la boule pour rester à l'horizontale du monde, avec un ressort (elle clapote au tir, à la pompe, quand on court) ; le niveau baisse à chaque tir et remonte en 3 coups de pompe à la recharge ; tambour à 6 capsules (+60° par tir, les vides s'éteignent) ; inspection propre (`GESTES.inspectionSheriffEau`) ; prise en main = `sortieSheriff` (celle du Gaia) ;
   - **tir** : giclée d'eau au lieu de la flamme (`AnimsSkins.tirEau`), traînée bleu clair, pas de douilles à la recharge ; **finisher « Eau »** (`demarrerEau` / `majEau` dans `Finishers`) : bulle d'eau qui enveloppe le corps puis éclate, 1,05 s, purement visuel ;
   - test sans acheter le skin : en Play, côté serveur, remplacer les outils du joueur par des clones de `ArenaModeles.Sheriff_WaterGun` / `Knife_WaterGun` renommés `Sheriff` / `Knife`. L'anti-AFK (30 s) renvoie au menu pendant les captures : envoyer `ArenaRemotes.Actif` en boucle. Ralenti de l'effet de tir : attribut `TestRalenti` sur le ModuleScript `AnimsWaterGun`.
   - **REWORK du 12-09 (fin de journée)**, le user n'aimait pas les points blancs, les deux zones d'eau et les sons trop faibles. Ce qui remplace les points ci-dessus :
     - **une seule zone d'eau : la boule**. Bulles supprimées, intérieur de la boule **clair** (`Cuve` nacré : c'est ce qui fait lire « verre + eau »), niveaux de 10 à 73 % (il reste toujours de l'air, la ligne d'eau claire se voit). Le tambour à capsules d'eau est remplacé par une **mécanique sans eau** : piston blanc sur tige chromée + **ressort** (pièce `Ressort`, étirée par sa `Size`), témoin `Lueur_Piston`. Crête du canon **opaque**. Le canal lumineux de la culasse est coupé en `Flux_1` (boule) … `Flux_6` (buse) : à chaque tir une impulsion court de la boule à la buse (on comprend d'où vient l'eau). Modèle v5 = asset 117095440611070 (v4 rangé dans `ServerStorage.SheriffMesh_WaterGun_v4_ancien`) ;
     - **sons faits pour l'arme** (`audio/watergun_sons.py`, synthèse numpy : bulles physiques, jets filtrés, clics, cloches FM ; aucun son d'autrui) : un **fichier par animation**, calé sur elle (tir, vide, recharge 2 s, sortie, inspection 3,4 s), kills 1 → 5 + série 6+, finisher normal et spécial. Les moments sont dans le script ET dans `AnimsWaterGun` (`RECH`, `INSP`) / `FinisherEau` (`NORMAL`, `SPECIAL`) : **changer les deux ensemble**. Volumes 0,8-1,0 × réglage effets (le RGX tire à 0,94). Si un fichier n'est pas jouable, des sons Pro Sound Effects prennent le relais ;
     - **recharge** : valve qui s'ouvre (le piston avance), l'eau remonte en **tourbillon**, valve fermée, **2 coups de pompe** (le piston recule par crans), verrou + petit jet à la buse + le canal se rallume de l'arrière vers l'avant ;
     - **sons de kill** : `AnimsSkins.killEau(rang)` depuis `jouerSonKill` (Water Gun en main ou dans le sac), même série que le RGX (`S.serieKillsRGX`) ; au-delà de 5, le son « série » monte d'un cran par kill (palier tous les 5) ;
     - **finisher** : module `ReplicatedStorage.FinisherEau` (appelé par `demarrerEau`, l'ancienne bulle reste en secours). Normal 2,6 s : la boule d'eau se forme autour du corps, tremble, **se fissure**, **éclate** (dôme d'eau, grosses gouttes, éclats de verre, couronne, flaque, pluie). **Spécial à partir de 5 kills de série** (3,4 s, « GEYSER ») : tourbillon, colonne d'eau, boule géante à 2 anneaux, explosion plus grosse + vague au sol ; plus gros à chaque kill jusqu'à 10. Le serveur envoie la série du tueur en **8e argument** de `R.Finisher` ;
     - tir d'un **autre** joueur au Water Gun : `AnimsSkins.tirEauDistant` (le même son de pression, en 3D).
14. **12-09 (soir) : parties de 4 min, classement du haut, compteur à vie, finisher « prestige »** :
   - **parties de 4 minutes** (`CONFIG.DUREE_MATCH = 240`, `KILLS_VICTOIRE = 0` = plus de fin à 40 kills). Le chrono part au vrai début du match (attribut `Fin`, heure serveur, la même pour tous). À la fin : `manche.verrou` (plus aucun dégât) + 0,15 s de grâce pour que les morts déjà en route comptent. Gagnant = le plus de kills, puis **le moins de morts**, puis **le premier arrivé à ce score** (`tKill`). L'écran de fin l'écrit (`TIE-BREAK: FEWER DEATHS` / `TIE-BREAK: REACHED IT FIRST`) ;
   - **fil des kills** : un kill au baril affiche l'icône **baril**. Avant, il affichait le couteau quand le baril avait été déclenché au couteau. La cause réelle est retenue au moment du coup mortel (`derniereAttaque.tue`) ; une mort dans le vide après un coup = icône « Vide » ;
   - **sons de kill RGX** : la série (1 → 5+) repart de 1 à chaque partie (`S.serieKillsRGX`, remise à 0 à l'apparition, à la mort et à `R.Fin`). Elle n'est plus liée à `KillStreakPersistant` ;
   - **compteur de l'arme = kills À VIE** : `donnees.killsArmes[famille]` (sauvegardé), attribut joueur `KillsArmes` (JSON). Famille = id du skin, sauf les chromas RGX qui partagent « RGX » (`familleSkin`, côté serveur et `AnimsSkins`). Seuls les kills **à la balle du Sheriff** comptent (ni couteau ni baril). Les joueurs existants partent de 0. Affichage `formaterCompteur` (`AnimsSkins`) : 0-999 en entier, puis 1k, 1k1, 1k6, 25k, 100k, 1M, 2.5M, 1B… arrondi vers le bas. Les lettres sont en traits néon ; tout rétrécit ensemble pour ne jamais sortir du cadre, toujours centré (le « 1 » a une case étroite) ;
   - **bandeau du haut refait** (bloc `TOP_HUD` de ClientJeu, état dans la table `H`) : chrono au centre (rouge et pulsé les 30 dernières secondes, « tic » les 10 dernières) ; carte du **1er** à gauche (or, couronne, « +N » d'avance) ; à droite **toi** (cyan, « -N » de retard ou « TIED »), ou ton poursuivant si tu es 1er ; les suivants en petites tuiles. Rang affiché : mêmes kills et mêmes morts = même rang. Rubans : « YOU TOOK THE LEAD » (+ son), « LEAD LOST », « NEW LEADER », « FIRST BLOOD », « 1 MINUTE LEFT », « 30 SECONDS LEFT ». **ClientJeu est à la limite de 200 variables locales** de son bloc principal : n'y ajoute aucune `local` de premier niveau (range l'état dans une table) ;
   - **finisher RGX « prestige »** (1,05 s, `demarrerRGX` / `majRGX`) : verrouillage (crochets de visée, losange RGX au-dessus de la tête, flash) ; scan à double anneau qui passe le corps en hologramme néon ; désintégration en voxels en tourbillon (flash, 2 ondes au sol, rayon vertical, étincelles) ; une partie des voxels file ensuite vers le tueur. Tout est caché derrière les murs. 56 voxels au plus, 4 finishers en même temps au plus.

15. **12-10 : portraits en buste, finisher Ragdoll, 5 skins simples** (commits 3dab899, 714830e, dd4780c, 9c5d623) :
   - **classement du haut** : chaque tuile montre la tête de face avec le cou, les épaules et le haut du torse (pose de repos reconstruite, chemise, accessoires du haut du corps), même cadrage pour tous, réglé sur `TailleTete` (`copieTeteBot` / `vueTeteBot`, bloc `TOP_HUD` de ClientJeu) ;
   - **finisher « Ragdoll »** (`ReplicatedStorage.FinisherRagdoll`) : copie locale du corps qui tombe vraiment (BallSocket limités, groupe `ArenaRagdoll` qui touche le décor mais ni les persos ni les tirs, gravité allégée de 40 % car `workspace.Gravity` = 196), poussée dans le sens du tir, tête en arrière en headshot, radiale après un baril (le serveur envoie l'arme du coup en 9e valeur de `R.Finisher`), poussière à la couleur `accent`, son de chute fait maison (`audio/ragdoll_sons.py`, asset 83556972324149), fondu à 2,4 s, 6 au plus. Le serveur lit d'abord l'attribut `Finisher` de l'outil Sheriff (champ `finisher` de SKINS) ;
   - **skins simples** (`docs/skins_simples/CONTRAT.md` et `AJOUTER_UN_SKIN.md`) : le modèle RGX avec ses propres textures PBR, cuites dans Blender (`blender/skins_simples/commun_skin.py` + un script par skin), envoyées comme images, rangées en mode Edit dans `ReplicatedStorage.SkinsSA.<Id>` par `installer_skins_sa.lua` ; nouveaux champs SKINS : `textures`, `finisher`, `neonMat`, `verre`/`transVerre`, `couteau = {...}` ;
   - **5 skins** : Sunset (1 800), Sakura (3 200), Jade (4 500), Damascus (6 500), Obsidian Ember (9 000, carte émissive + lame assortie). Tous au finisher Ragdoll ; les skins de base gardent le leur.
16. **12-10 (suite) : camos cachés, 5 vrais skins de base, sons « revolver classique », portraits tête + épaules** :
   - **décisions du user** : les 5 skins simples ci-dessus deviennent des **camos cachés** (futur passe de combat, `provenance = "passe"`). Le **LOADOUT ne montre qu'un camo de base par skin** : sur les 18 entrées du modèle RGX, seul « RGX Cyber » (`RGX_Green`) reste visible. Les 17 autres (Stock → Void, les 4 chromas RGX, les 5 skins simples) ont `camo = true` : cachés du LOADOUT (même en admin « tout débloqué »), achat refusé (« Not available »), mais un camo déjà possédé reste possédé et marche s'il est équipé. **Rien n'a été supprimé** (lignes SKINS, `SkinsSA`, fichiers Blender, assets) ;
   - **LOADOUT = 8** : Service (0, **skin de départ**), Frontier (250), Marshal (450), Ironclad (700), Tactical (1 000), Gaia, RGX Cyber, Water Gun (prix des 5 à faire confirmer par le user) ;
   - **skin de départ = `CONFIG.SKIN_DEPART`** (« Service », premier de SKINS, prix 0), exporté dans l'attribut `ReplicatedStorage.SkinDepart` pour le menu et `AnimsSkins`. Plus aucun « Stock » codé en dur. Les bots l'utilisent. **Migration** une seule fois (`versionSkins = 2` dans la sauvegarde) : un ancien joueur garde Stock (camo caché) ; s'il l'avait équipé, il passe sur Service ;
   - **champs SKINS** (documentés en tête de la table) : `famille` (ce qui partage le compteur de kills), `camo`, `provenance`, `profil`, `modele` ;
   - **5 vrais modèles 3D** (`blender/skins_basiques/<Id>/`, contrat `docs/skins_basiques/CONTRAT_MODELE.md`, outil commun `commun_basique.py`), un par skin, installés dans `ReplicatedStorage.SheriffMesh_<Id>` (attribut `CouleursFixes`, SurfaceAppearance posées en mode Edit). Le serveur les trouve par le champ `modele` de la fiche ;
   - **profil « Basique »** (champ `profil` → attribut `Profil` de l'outil ; jamais d'après les noms de pièces) : `AnimsSkins.offsetsBasique` anime barillet (cran de 60° par tir, tourne en recharge/inspection), détente, chien, grue (bascule autour de `Marqueur_AxeGrue` → attribut `AxeGrue`), cartouches cachées pendant la recharge (remplacé le soir même, voir 17). Pas de LED, d'écran ni de compteur. **Sons communs aux 5** : détonation Audioscape sous licence (128598607431847) + 6 pistes faites maison (`audio/basique_sons.py` → `audio/basique/`, `SONS_BASIQUE` dans AnimsSkins), un seul son de kill (remplacé le soir même par une série 1 → 5, voir 17). Le couteau des skins de base garde l'apparence du couteau de base (`CONFIG.COUTEAU_BASE`), le HUD affiche « KNIFE » seul ;
   - **ajouter un 6e skin de base** : `docs/skins_basiques/AJOUTER_UN_SKIN_BASIQUE.md` (un modèle + une ligne SKINS, rien à coder) ;
   - **portraits du classement** : tête + haut des épaules seulement (la tête occupe 60 % de la tuile), avec les vrais habits du joueur (Shirt, Pants, ShirtGraphic, BodyColors et les **vêtements 3D WrapLayer**, qui s'affichent bien dans un ViewportFrame). Couronne, tuile « toi », cache et repli HeadShot gardés.
   - **testé en jeu (Studio, 12-10)** : une partie complète de 4 min avec Service, sans erreur de script ; bots tous en Service ; les 5 skins jouent exactement les mêmes sons (tir, mécanique, recharge, sortie, kill) et le RGX, Gaia et Water Gun gardent les leurs ; visée (guidon dans le cran), recharge, inspection et kill Ragdoll vérifiés pour chaque skin ; LOADOUT = 8 cartes. IDs des assets : modèles Service 136453324370738, Frontier 125139966906623, Marshal 70940722941230, Ironclad 85361140720237, Tactical 120356364109030.
17. **12-10 (soir) : balles du barillet, série de kills des skins de base, bots, classement** (demandes du user) :
   - **balles visibles** : chaque modèle de base a 6 cartouches entières séparées (`Barillet_Cartouche_1..6` : culot + corps de douille + pointe ; découpe et corps ajoutés tout seuls à l'export par `blender/skins_basiques/separer_cartouches.py`). `AnimsSkins` (`preparerCartouches` / `cartouchesBasique`, constantes `CARTOUCHES_BASIQUE`) : la balle tirée disparaît de sa chambre à chaque tir ; à la recharge les 6 sont poussées puis tombent en tournoyant (p 0,18 → 0,38 de la recharge de 2 s), puis les 6 nouvelles rentrent une par une (p 0,40 → 0,68, calées sur les 6 clics de `Basique_Recharge` v2 = 98269161113408). Frontier n'a pas de pointe de balle : ses douilles tombent vides. Les douilles « génériques » du ClientJeu ne sont plus créées pour ces modèles (`vue.cartouchesModele`). Modèles v3 : Service 107018324568201, Frontier 78833777364360, Marshal 114566828071266, Ironclad 111049211902828, Tactical 105149397721634 (les versions d'avant sont dans `ServerStorage.SheriffMesh_<Id>_cartouchesBloc_ancien` et `_sansCorps_ancien`) ;
   - **série de kills 1 → 5 des skins de base** (`SONS_BASIQUE.kill.serie`, `AnimsSkins.killBasique`, même compteur `S.serieKillsRGX` et même montée d'aigu après 5 que le RGX) : `Basique_Kill_1..5` faits maison (138356951982818, 115427401611639, 114121044742102, 113301510869130, 117606746407196), ~3 dB plus forts que l'ancien kill, Volume 1,3 ;
   - **bots un poil meilleurs** : `CONFIG.BOT` CADENCE 3.0 → 2.8, PRECISION 0.09 → 0.10, REACTION 1.5 → 1.4 ;
   - **un bot qui tue = toujours le finisher Ragdoll** (au Sheriff, au couteau ou au baril) ; un vrai joueur garde le finisher de son arme (`lancerFinisher`) ;
   - **bots : un skin de base tiré au sort** à chaque apparition (`creerIdentiteBot`, parmi les SKINS `profil = "Basique"` non camo) ;
   - **portraits du classement** : les habits se voient enfin (le Humanoid de la copie est en R15 comme le perso : un Humanoid neuf est en R6 et ne plaquait pas la chemise sur UpperTorso) ; la tête est sortie du modèle du Humanoid (sous-modèle `TeteSeule`), sinon le visage était recollé de travers sur les têtes dynamiques ; moins d'épaules (tête à 68 % de la tuile) ;
   - **couronne du 1er** : une image plate faite maison (`images_ui/couronne/couronne.py` → `couronne.png`, asset 72809835422975), 3 pointes à boule + bandeau, or + contour sombre ; elle ne bouge plus (elle tombe toujours sur la tuile quand on prend la 1re place) ; rétrécie un poil ensuite (27 x 20, avant 30 x 22) ;
   - **portée du couteau des joueurs** : `CONFIG.COUTEAU.JOUEUR.PORTEE` 9 -> 10,5 studs (œil -> corps ; le serveur l'envoie au client dans `Config.couteauZone.portee`, secours du client aligné). Les bots gardent 8. Testé : touché à 10,3 studs, raté à 12 ;
   - **testé en jeu (Studio, 12-10 soir)** : balles qui disparaissent une par une, chute et rechargement filmés sur Service et Frontier, série 1 → 5 puis 5 de plus en plus aigu, bots tués par des bots = Ragdoll, skins des bots variés, classement (habits, visages, couronne), sans erreur de script.

18. **12-10 (nuit) : bundle de Noël HOLLYQUILL + 3 nouvelles maps + images au vote** (mission `prompt_agent_bundle_noel_maps.md`, faite pendant que le user dormait ; journal dans `SixShots_fichiers_prives/journal_mission_noel.md`) :
   - **HOLLYQUILL** (Sheriff + couteau, thème « hérisson de Noël ») : skin `Hollyquill`, rareté écrite au-dessus de tout (`rarete` → barre en dégradé rouge / or / vert sapin dans le LOADOUT), `exclusif` puis `gratuit` (voir plus bas ; **prix et obtention décidés plus tard par le user**), `bundle` (il a son propre couteau). Jamais donné aux bots (ils ne prennent que les `profil = "Basique"`). Code : `AnimsHollyquill` (animations du Sheriff : sortie à lui, tir, recharge, inspection T, attente AFK, 6 crêtes de piquants qui se dressent, 6 ampoules = compteur de balles ; et du couteau), `FinisherHollyquill` (finisher unique, palier 5 spécial), série de kills 1-4 + 5. Le couteau garde le finisher du couteau de base, le même touché et la même portée. `sortieSheriff`, le couteau de base, `CONFIG.BOT` et le Ragdoll n'ont pas bougé ;
   - **fichiers** : `blender/hollyquill/sheriff` (FBX + 4 textures + `fiche.json` : axes et angles des crêtes, couleurs des ampoules), `blender/hollyquill/couteau` (FBX + 4 textures), `audio/hollyquill` (21 sons faits maison), contrats dans `docs/hollyquill`. Détonation = « AS_gun_shot-03 » Audioscape sous licence (86036041526253), seulement pour ce skin ;
   - **3 maps** (modèles Blender, comme GRIDLOCK) : **SANDBAR** (4e, crique de plage), **VERTEX** (5e, même DA que GRIDLOCK, plan concentrique autour d'une fosse), **SNOWGLOBE** (6e, village de Noël, neige qui tombe). Fichiers dans `blender/maps/<map>/` (script, FBX, `*_donnees.json`, `*_installer.lua`, vérifs, rendus), contrat `docs/maps_finales/CONTRAT_MAPS.md`. Côté serveur : `construireCarteModele(t, nomModele, demi, barils)` clone `ServerStorage.Map<Nom>` ; **modèle absent = map indisponible, jamais au vote** (un avertissement dans la sortie) ;
   - **images au vote** : champ `image` des CARTES (vue aérienne en plongée, même cadrage : caméra au centre + (0,38 ; 0,86 ; 0,70) × demi, visée centre − 0,08 × demi en Y, FOV 50, lumière de la map via l'action admin `lumiereCarte`) ; TOYBOX, PORT CARGO et GRIDLOCK ont la leur ;
   - **FINI le 12-10 au soir** (le user a approuvé le dossier `Documents\SixShots` pour les envois) : les 2 FBX + 8 textures du bundle, les 21 sons, les 3 FBX de maps + textures sont envoyés et installés dans Studio (`SheriffMesh_Hollyquill` / `KnifeMesh_Hollyquill` dans ReplicatedStorage, `MapSandbar` / `MapVertex` / `MapSnowglobe` dans ServerStorage) ; tous les IDs sont dans le code (et la liste complète dans `SixShots_fichiers_prives/ids_noel.txt`). Images au vote des 3 nouvelles maps faites (même cadrage). Testé en Play : 6 maps construites, bots qui circulent sur chacune, les 21 sons chargent, sortie / tir / recharge (piquants dressés) / inspection / couteau / finisher du Hollyquill OK ;
   - **demandes du user (12-10 au soir)** : (1) **GRIDLOCK n'est plus forcée au vote** (`CONFIG.CARTE_TEST = nil`) ; (2) **sélection admin des maps** : pendant le vote, une rangée de boutons (une par map jouable, attribut `CartesAdmin` de ReplicatedStorage) apparaît au-dessus du vote pour les admins seulement ; un clic = action admin `choisirCarte` : la partie démarre tout de suite sur cette map ; (3) **HOLLYQUILL offert à tous pour l'instant** : champ `gratuit = true` (remplace `exclusif`) = possédé d'office par chaque joueur, bouton EQUIP direct, achat impossible. Le prix et l'obtention restent à décider par le user.

19. **12-11 : LE LOBBY** (mission `prompt_agent_lobby.md`, journal `SixShots_fichiers_prives/journal_mission_lobby.md`, docs `docs/lobby/`, commits b3fd98e → 00aef8a) :
   - **lobby où l'on marche** (modèle Blender `blender/lobby/monde`, `ServerStorage.MapLobby`) : panneaux en anglais simple, zones INVENTORY / SETTINGS / BATTLE PASS / CRATES / PLAY (normal) / RANKED / LEADERBOARDS / SHOP / DAILY REWARDS. Hors match, ArenaMenu ne fait plus que le vote (pour ceux qui ont choisi de jouer), les réglages (attribut local `DemandeReglages`) et la pause ;
   - **même DataStore** que avant (sauvegarde à verrou de session dans `Economie`). Migration `E.migrer` : rien n'est perdu ; un ancien niveau au-dessus de 50 donne le palier 50 (récompenses à réclamer) ;
   - **économie** (`docs/lobby/ECONOMIE.md`) : pièces seulement en jouant (présence d'au moins 90 s, place, bonus du jour), jamais farmables ; niveau = palier du passe ;
   - **5 caisses** (`LobbyCommun.CAISSES`) : STARTER 250, OUTLAW 800, BOUNTY 2 000, LEGEND VAULT 5 000 + CHRISTMAS CRATE 1 500. Chances affichées avant tout achat ; caisses payantes refusées dans les pays où c'est interdit (PolicyService, refus par défaut tant qu'il n'a pas répondu) ; doublons convertis en pièces ;
   - **HOLLYQUILL** : plus `gratuit`, seulement dans la CHRISTMAS CRATE, **100 exemplaires numérotés dans tout le jeu** (compteur partagé en UpdateAsync, jamais un 101e), « CHRISTMAS 2026 #N / 100 ». Fin réglable : `LobbyCommun.NOEL.FIN` ;
   - **Robux** : `LobbyCommun.PRODUITS` (15 produits + game pass 2X COINS). `ID_PRODUITS` à remplir quand les produits sont créés. Un reçu n'est accordé qu'une fois écrit (jamais payé sans recevoir, jamais deux fois) ;
   - **classé** : duels 1 contre 1 entre vrais joueurs (premier à 7 kills, pas de bots), rangs nommés, RP gagnés ET perdus, stats à part. Matchmaking et téléportation testables seulement sur un serveur publié ;
   - **classements** normal + classé (kills, meilleure série, victoires, meilleure suite de victoires) + RP, avec sa propre place ;
   - **tests Studio** : action `Test` de `ArenaRemotes.Lobby` (pièces, palier, jour, caisse, recu, limiteTest, forcer…), attributs `ServerStorage.TestAncien` / `TestClassements` / `TestClasse` (à ne pas laisser) ;
   - **vieux camos RGX** (Tan, Arctic, Carbon, Heritage, Gold, Cyber, Void) : ils avaient tous la même texture en match ; ils ont reçu leurs propres cartes PBR (chaîne des skins simples).
   - **téléphone toujours à l'horizontale** (12-12, décision du user) : `StarterGui.ScreenOrientation = LandscapeSensor` (avant : `Sensor`, le jeu tournait en vertical). C'est une propriété de la place, **pas dans le dépôt**. Le lobby sait quand même s'afficher en vertical, mais les matchs n'ont jamais été adaptés au vertical.

20. **12-12 : LOBBY v2 « façon Arène »** (mission `prompt_agent_lobby_v2_arene.md`, journal `SixShots_fichiers_prives/journal_mission_lobby_v2.md`, captures `SixShots_fichiers_prives/captures_lobby_v2/`, contrats et listes de textes dans `docs/lobby_v2/`) :
   - **menus hors combat refaits** dans une DA « juste milieu » inspirée d'Arène (sans rien copier) : `ClientLobby/Style.lua` (couleurs, cartes par rareté, gros boutons, police ronde, compte à rebours `S.compteARebours`), HUD (pièces + palier en haut, rangée de 8 icônes en bas, JOUER / CLASSÉ, carte d'objectif du passe), inventaire, caisses (chances en % à droite), ouverture (modèle 3D de la caisse, animations `Anim_*` lues dans l'attribut `Animations`), passe, cadeaux du jour, boutique, classé, classements, réglages et vote. **Le HUD de match n'a pas bougé** ;
   - **5 caisses remodelées** une par une dans Blender (`blender/lobby/caisses_v2/<Id>/` : FBX, 4 textures, icône, `fiche.json`, rendus ; les .blend ne sont pas dans le dépôt). Modèles dans `ReplicatedStorage.LobbyCaisses.<Id>`, anciens gardés dans `ServerStorage.LobbyCaisses_v1`. Outlaw = barillet qui tourne, Vault = cadran, Noël = flocon ;
   - **économie plus lente** (`docs/lobby/ECONOMIE.md`, tout est dans `LobbyCommun.ECO / RARETES / CAISSE / PRODUITS`) : 5 pièces par kill (20 kills payés max), fin 20, podium 30/20/10 ; caisses 300 / 1 500 / 4 000 / 10 000, Noël 15 000 ou 799 R$ ; packs de pièces 800 → 18 000 ;
   - **passe** : `coutPalier(n) = min(150 + 75 (n-1), 2250)` ; **palier 50 premium = WYRMFIRE**, et c'est le seul moyen de l'avoir (`source = "passe"`). Pas de caisse dans la piste premium (sinon le passe payant deviendrait un objet aléatoire payant). Migration `versionPasse = 2` : un palier déjà réclamé dont la nouvelle récompense est un objet le donne tout de suite ;
   - **CHRISTMAS CRATE très rare** : Hollyquill 0,2 % (bundle Sheriff + couteau, 100 exemplaires « NOËL 2026 #n / 100 », fin `NOEL.FIN` = 2027-01-06). **Jour 10 des cadeaux du jour = CHRISTMAS CRATE X2** (`NoelX2`, gagnable seulement, Hollyquill 0,4 %) tant qu'il en reste et que Noël dure ;
   - **classé fermé jusqu'à une date** : `LobbyCommun.CLASSE.OUVERTURE` (UTC, un seul endroit), compte à rebours partout, entrée refusée avant (les admins peuvent entrer). Essai dans Studio : action Test `ouvertureClasse` (secondes à partir de maintenant ; nil = retour au vrai réglage) ;
   - **classements** : top 100 partout + ta place toujours visible en bas ; les tableaux du lobby sont dessinés par le client (`LobbyMonde.TABLEAUX_CLIENT`) ; `ServerStorage.TestClassements` = 100 lignes factices (Studio) ;
   - **traductions** : 30 nouveaux textes dans les 15 langues ; `ClientTraduction` ne rétrécit plus un label `AutomaticSize` (il coupait « AUJOURD'HUI » en deux lignes) ;
   - **dans Studio, le Script principal s'appelle `ServerScriptService.Script`** (fichier `ArenaServer.server.lua`).
21. **12-12 (nuit) : LOBBY v4** (mission `prompt_agent_lobby_v4.md`, journal `SixShots_fichiers_prives/journal_mission_lobby_v4.md`, captures `SixShots_fichiers_prives/captures_lobby_v4/`, contrats et comptes rendus dans `docs/lobby_v4/`, commits cbfea3b → d52dff3) :
   - **texte admin jaune supprimé** (lobby et match) : ses outils sont dans le panneau admin **F2** (rubrique TEST TOOLS : GOD MODE, debug, ralenti, mannequins). Les touches F3-F8 n'existent plus. Le bouton ADMIN est sous les menus (`DisplayOrder` 4) et se cache quand la vitrine est ouverte ;
   - **portail PLAY** : fermé hors match (6 lames en diaphragme, voyants rouges, barrière, message « PRESS PLAY! »), ouvert pendant un match (vortex vert) ; le traverser fait rejoindre la partie. Le bouton JOUER garde ses rôles. Essai sans match : attribut local `EssaiPortail` = `"ouvert"` / `"ferme"` / `"choc"` ;
   - **ménage des skins** : 10 revolvers (Service, Frontier, Marshal, Ironclad, Tactical, RGX Cyber, Gaia, Water Gun, Wyrmfire, Hollyquill) + RGX Crimson / Cobalt / Gold / Violet ; couteaux **Classic** (`CONFIG.COUTEAU_BASE`, inchangé) + Hollyquill. Camos et couteaux assortis supprimés, `ReplicatedStorage.SkinsSA` aussi. Migration `versionSkins = 3` : un skin supprimé équipé redevient Service / Classic, les numéros Hollyquill sont gardés. Les caisses contiennent aussi des **lots** (`L_*` : pièces, XP du passe, caisse). Le produit Robux CAISSE_STARTER n'est plus en vente. Tout est dans `docs/lobby/ECONOMIE.md` §v4 ;
   - **vitrine façon Valorant** (`ClientLobby/Vitrine.lua`) : clic sur une arme (inventaire, chances d'une caisse, passe, boutique) = grande arme qui tourne et se zoome, avec les boutons d'aperçu (sortir, inspecter, tirer, recharger, repos, kills 1-5, finisher, finisher 5+ ; coup pour les couteaux). **Elle appelle le code du match, elle ne le recopie pas** : ArenaJeu et Finishers s'enregistrent dans `ReplicatedStorage.ServiceVitrine` (`.jeu`, `.finishers`, `.vitrine`). Les finishers se jouent sur `ReplicatedStorage.MannequinVitrine` (construit par le serveur). Attribut local `VitrineOuverte`. Une partie qui démarre la ferme d'abord ;
   - **lobby 3D v4** (`blender/lobby/monde_v4/`) : `ServerStorage.MapLobby` = v4, l'ancien est `MapLobby_v3`. **Caisses v4** (`blender/lobby/caisses_v4/<Id>/`) : `ReplicatedStorage.LobbyCaisses.<Id>`, anciennes dans `ServerStorage.LobbyCaisses_v3`. Pour cuire les textures d'un atlas partagé, **marge 0 puis dilatation** : une marge > 0 bave sur les pièces voisines (taches de la Vault v3) ;
   - **menus et ouverture** refaits (barre de rareté, TOP PRIZE, OPEN ALL, 5 sons maison) ; **traductions** : 696 textes par langue ;
   - **pièges** : un `require()` lancé depuis `execute_luau` donne une **copie à part** du module (ses tables sont vides) : pour tester un menu, passe par l'interface. Avec le simulateur de téléphone, les clics souris simulés ne passent pas : `GuiService.SelectedObject = bouton` puis touche Entrée. Pour modifier un produit Robux par Open Cloud, il faut un corps **multipart** (un JSON donne 415).

L'historique complet est dans `git log` (plus de 200 commits). La mémoire détaillée de Claude (plus de 100 Ko, commit par commit) existe côté Claude : demande au user ou à Claude de t'en extraire un passage précis si tu en as besoin.

## 5. Règles à ne JAMAIS enfreindre

- **Ne touche pas à la difficulté des bots** (`CONFIG.BOT`) sauf demande explicite. Valeurs validées (12-10 soir, « un poil meilleurs ») : `CADENCE 2.8, PRECISION 0.10, VUE 120, TETE 0.01, REACTION 1.4, PORTEE 60` (avant 3.0 / 0.09 / 1.5). S'il demande de les changer, fais de **petits pas** : il les trouve souvent trop forts.
- **Sons** : uniquement des sons **sous licence** du Creator Store / Toolbox. On n'extrait **jamais** un son d'un clip ou d'un autre jeu. Pour imiter un timbre, on mesure une empreinte et on cherche un son libre équivalent.
- **Dépôt public** : ne commite jamais un fichier qui n'est pas à lui (photos du web, sons d'artistes, clips). Les `*.mp3 *.mp4 *.webp` sont ignorés. Pas d'adresse e-mail ni d'identifiant personnel dans le code ou les docs.
- **Ne repropose pas** ce qu'il a refusé : spectateur à la 1re personne, HUD « verre fumé + barillet », vert sur la barre de vie, panneaux sombres derrière le HUD, mode nuit sur l'Arcade.
- **Ne recrée pas** un jeu existant (noms, personnages, art, musique, niveaux). On s'inspire des mécaniques seulement.
- **Ne supprime pas** ses fichiers (il dit « déplace, ne supprime pas »). Les médias non libres sont dans `C:\Users\User\Documents\SixShots_fichiers_prives`.
- **Murs** (12-09) : ne réintroduis pas le tir à travers les murs. Les murs des containers de Port Cargo ne font que **0,5 stud** et les bras R15 dépassent d'~1 stud du perso. Les marges des hitbox (client `testerTir`, serveur `verifierTir` / `verifierParVue` / `toucheModele`) ne comptent que si la **vraie pièce** est visible depuis l'œil du tireur. Une pièce enfoncée dans un mur est cachée chez le client (`LocalTransparencyModifier`) et refusée par le serveur quand le cœur du perso (bassin, tête, 2 côtés du torse) est caché. Une balle qui a traversé un mur (`b.traverse`) ne blesse plus. Les grillages (groupe `ArenaGrillage`) restent traversables, c'est voulu.
- Commits : compte `Feinooo`, e-mail noreply `352295476+Feinooo@users.noreply.github.com`. Termine le message par la ligne de co-auteur demandée par ton outil.

## 6. Réglages de référence à connaître

- **Bots** : voir §5.
- **Partie** : 4 minutes (`CONFIG.DUREE_MATCH = 240`), plus d'objectif de kills (`KILLS_VICTOIRE = 0`).
- **Mouvement** : marche 21 ; visée 12 ; glissade 48 → 24 en ~0,85 s ; saut ~6,6 studs ; slide-jump 44-48 tenu sur plusieurs enchaînements.
- **Dégâts** : Sheriff tête 667, corps/membre 100 ; couteau 50 par coup (la barre de vie = 2 moitiés).
- **Pièces et niveau** : sons `piece` 0.4, `pieceTic` 0.2, `pieceDing` 0.18, `piecePop` 0.38 ; LEVEL UP : whoosh 0.65, impact 0.85, fanfare 0.78, tic 0.42, ding 0.5, pop 0.72, éclat 0.4 (table `SONS` dans ClientJeu).
- **Arcade** (`THEME_ARCADE`) : sol 40,200,80 ; murs 105,118,235 ; pilastres 50,75,215 ; plateformes 240,235,215 ; structures orange 255,132,0 ; pads jaunes 255,214,0. Un vert plus bleu tourne au cyan sous la lumière bleutée.
- **Retours en arrière faciles** : `STYLE_SATURE = false` (lumière), `CONFIG.SURFACES = nil` (retour au quadrillage), `THEME_ARCADE = nil` (couleurs par nom).

## 7. Comment travailler concrètement

### Avec Roblox Studio (via MCP)

- Les scripts sont modifiés **directement dans Studio** (`multi_edit`, en mode **Edit**, jamais pendant un Play) **et** dans les fichiers du dépôt. Les deux doivent rester **identiques**. Vérifie avec une somme Adler-32 des deux côtés (en retirant les `\r` et le BOM) : même taille, même somme.
- Studio **ne peut pas lire GitHub ni localhost** (liste d'autorisation HTTP) : on reporte les modifs par blocs de remplacement exacts.
- Le script serveur s'appelle `game.ServerScriptService.Script`.
- **Tester en Play** : côté client, `ReplicatedStorage.ArenaRemotes.Jouer:FireServer(true)` lance un match. Envoie `RE.Actif:FireServer()` toutes les 2 s dans un `task.spawn`, sinon l'anti-AFK (30 s) te renvoie au menu. Les attributs posés par le client ne remontent pas au serveur : lis-les côté client. Test du LEVEL UP : côté serveur, `ArenaRemotes.Niveau:FireClient(joueur, niveau, 25)`.
- **Captures** : `screen_capture` marche si la fenêtre Studio est au premier plan. Hors focus, Studio tourne à ~15 i/s : inutile pour mesurer des fps ou un geste rapide.
- Toujours lire la **Sortie** après un test. Une erreur de script serveur peut bloquer tout le menu.

### Pièges Roblox rencontrés

- Un script en jeu ne peut **pas** régler un `MaterialVariant` (capacité manquante, plante le serveur). `MaterialService.ArenaMat` est créé en mode Edit, le serveur vérifie juste qu'il existe.
- `Lighting.Technology` est illisible depuis `execute_luau`.
- Les `SurfaceType` ne marchent pas sur les MeshParts : d'où les `Texture` par face.
- Les `BillboardGui` en `AlwaysOnTop` n'apparaissent pas dans les captures Studio.
- En Play, la caméra du jeu reprend la main : les paramètres de caméra de `screen_capture` ne servent à rien. Pour photographier un objet, pose-le devant la caméra du joueur.
- Un bot mort est supprimé au bout de 3 s (`REAPPARITION_BOT`), un mannequin au bout de 2 s : un finisher figé plus longtemps (`TestFinisherFige`) perd son corps. C'est un artefact de test, pas un bug.
- Les captures arrivent avec plusieurs secondes de retard : pour vérifier un ruban ou un effet bref, lis l'état de l'interface par code au bon moment.
- Une `SurfaceAppearance` ne se règle qu'en mode **Edit** : pour des textures de skin, on prépare des SA « modèles » (`ReplicatedStorage.SkinsSA`) que le serveur **clone**.
- Un perso copié avec son Humanoid (pour garder les vêtements) : en entrant dans le workspace, le Humanoid remet bras et jambes R15 **sans collision**. Régler `CanCollide` **après** le parentage (sinon un ragdoll a les jambes sous le sol).
- Nos persos n'ont **aucun Motor6D** (AnimationConstraint + BallSocketConstraint) : pour reconstruire une pose de repos, utiliser les paires de repères `...RigAttachment`.

### Importer une image ou un modèle (Open Cloud)

1. Copier le fichier dans `C:\Users\User\Documents\RobloxImports` (dossier approuvé).
2. `open_cloud_invoke` : `POST /assets/v1/assets` (type `Decal` pour une image), avec le fichier ; scopes `asset:read` et `asset:write`.
3. **Attendre la modération** (1 à 3 min) : l'opération renvoie d'abord un identifiant de *decal*, mais l'identifiant de l'**image** utilisable est dans les `childOperations` (`ModerationPending ids`). Vérifier avec `GET /assets/v1/assets/<id>?readMask=moderationResult,state`.
4. Un modèle FBX : `insert_asset` dans `ReplicatedStorage`, puis renommer (`SheriffMesh`, `KnifeMesh`, `BrasMesh`, `MapArcade` dans `ServerStorage`). Après un réimport, remettre à la main les `SurfaceAppearance` (PBR) et la `CollisionFidelity`.

### Outils sur la machine

- Pas de Python ni de Node. Utiliser **PowerShell**, **Git Bash**, **ffmpeg** (celui de Medal : `C:\Users\User\AppData\Local\Medal\recorder-2649.4062.1\ffmpeg7.exe`) et le **Python de Blender**.
- Extraire des images d'un clip : ffmpeg (`-ss <temps> -frames:v 1`), puis comparer côte à côte avec une capture du jeu (`vstack`/`hstack`). C'est la méthode qui marche le mieux pour coller à une référence.

## 8. Blender

- Blender 5.3 : `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Il y a un **MCP Blender** : travaille **dans le Blender ouvert du user** (en direct), pas en arrière-plan, sauf pour exporter.
- Scripts : `sheriff.py`, `couteau.py` (couteau + bras), `map_arcade.py`, `build_sheriff.py` (Neo-Cyber), `build_sheriff_gaia.py` (Gaia). Les armes sont modélisées **par script** : modifie le script, ne bidouille pas le .blend à la main.
- Lancer en headless : `blender --background --factory-startup --python <script> -- <dossier_rendus> <fichier.fbx>` avec des **chemins absolus**.
- Une skill locale `blender-armes` existe côté Claude (studio de rendu, goûts du user). Si tu as accès à des règles équivalentes, utilise-les.
- **Zone 3D** : modèles d'armes, bras et maps. Ne touche au serveur que pour brancher une map (palette, marqueurs), jamais au gameplay.

## 9. Idées en attente / à vérifier

- Le user doit tester la nouvelle DA et les sons (pièces, LEVEL UP) et donner son avis.
- Les murs de bord de DOCKS (et peut-être d'autres maps) ne font que 7 studs : un slide-jump peut sortir de la map.
- Les 6 autres maps sont encore générées par code ; la suite logique est de les refaire dans la même DA que l'Arcade (une couleur de map, 60 % neutre / 30 % couleur / 10 % accents).
- Les skins des bots : il fera modéliser un skin dédié plus tard.
- Le user doit écouter le retour aux sons de kill RGX V1 et tester les murs en vraie partie (Port Cargo surtout).
- Le user doit tester en vraie partie le finisher RGX, la série de kills 1 → 5+ et le couteau plus rapide (12-09).
- Mode admin : tuer un mannequin fait monter la série RGX côté client sans la compter côté serveur (sans gravité, remis à 0 à la mort).
- Le user doit jouer une vraie partie de 4 min (chrono, rubans, classement du haut, finisher « prestige ») et dire si le finisher est assez « dopamine ».
- À confirmer avec le user : le compteur à vie ne compte que les kills à la balle du Sheriff (pas le couteau ni le baril).
- (Réglé le 12-10 : Stock → Void sont devenus des camos cachés et 5 vrais skins de base les remplacent.) Ancienne question : depuis les sessions Antigravity, les skins de base (Stock → Void) utilisent le modèle RGX (donc ses sons, son écran et son finisher). Est-ce voulu, alors que le RGX doit devenir rare ?
- À confirmer avec le user (12-10) : les prix des 5 skins simples, et s'il veut passer aussi les skins de base (Stock → Void) au finisher Ragdoll.
- Le user doit tester le finisher Ragdoll et les 5 skins en vraie partie (surtout Damascus et Sakura sur GRIDLOCK).
- À confirmer avec le user (12-10 suite) : les prix des 5 skins de base (Service 0, Frontier 250, Marshal 450, Ironclad 700, Tactical 1 000), et l'écoute des sons « revolver classique » et de la série de kills 1 → 5 (faits par synthèse, jamais écoutés par Claude). Tactical (acier bleu nuit) paraît assez sombre sur Port Cargo : à éclaircir si le user le trouve trop noir.
- Le passe de combat, le matchmaking, les caisses et l'échange sont des **idées du user pour plus tard** : ne pas les construire sans demande. Les données des skins sont déjà rangées pour (`famille`, `camo`, `provenance`).
- À décider par le user (12-10 nuit) : prix et obtention du bundle HOLLYQUILL (aujourd'hui « EXCLUSIVE », pas en vente) ; écouter ses 21 sons (surtout `HQ_Kill_5` et le finisher) ; GRIDLOCK reste forcée au vote (`CONFIG.CARTE_TEST`) : la garder ou mettre une des 3 nouvelles maps à la place.
- 3 maps à tester en vraie partie une fois installées : teintes (GRIDLOCK avait dû être éclaircie de ~15 %), perchoirs de SANDBAR (8 de haut), toits de SNOWGLOBE (les bots y montent), longues vues de tour à tour sur VERTEX.
- **Avant la sortie publique** : remettre `CONFIG.MODE_TESTEUR = false` (ArenaServer, ligne ~154 ; à `true`, tout le monde a tous les skins et choisit la map). Date d'ouverture du classé à confirmer avec le user (`LobbyCommun.CLASSE.OUVERTURE`, aujourd'hui le 23/12/2026 à 17 h UTC). La miniature « FREE CHRISTMAS SKIN » de la page du jeu est fausse depuis le lobby (le Hollyquill n'est plus gratuit).
- `ClientJeu` est à la limite de **200 variables locales** du chunk principal : n'ajoute plus de `local` au niveau du fichier, utilise un bloc `do ... end` ou des locales dans une fonction. (ArenaServer aussi.)
- **LOBBY v3 (2026-12-12)** :
  - F5 (pause des bots) est AUSSI la touche Play de Studio : la pause restait pour tous les matchs suivants (« les bots ne bougent plus »). Elle est remise à zéro au début de chaque match et un bandeau jaune « BOTS PAUSED » s'affiche. F7 est pris par Roblox.
  - Nouveaux modules : `ClientLobby/SonsBoutons` (survol / clic de tous les boutons du lobby), `BarrePasse` (LocalScript, barre du passe en match), `ClientLobby/Glisse` (glissade « pingouin » du lobby, remote `GlisseLobby`), `AdminLobby` + `ClientLobby/Admin` (panneau admin, RemoteFunction `AdminPanneau` ; ouvert avec la touche F2 ou le bouton ADMIN ; l'invincibilité, avant sur F2, est le bouton GOD MODE de l'onglet MATCH, via le RemoteEvent `Admin`).
  - Caisses v3 dans `ReplicatedStorage.LobbyCaisses` (attributs `Animations`, `Effets`, `Version` = 3) ; les v2 sont dans `ServerStorage.LobbyCaisses_v2`. Rareté `SEASON1` (Wyrmfire) en 8e position de `C.RARETES`.
  - Rejoindre un match en cours : PLAY (« JOIN MATCH ») ou le portail ; côté serveur, `R.Jouer` fait apparaître un joueur déjà inscrit qui est encore au lobby pendant un match.

## 10. Avant de commencer (checklist)

1. `git pull` puis `git status` : y a-t-il des modifs non commitées d'une autre session ?
2. Relis §5 (règles) et §6 (réglages).
3. Demande-toi dans quelle zone tu es (scripts / 3D / maps) et reste dedans.
4. Modifie Studio **et** le dépôt, compare les sommes, teste en Play, lis la Sortie.
5. Commite, pousse, rappelle au user de **sauvegarder la place**.
