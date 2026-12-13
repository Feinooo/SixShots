# LOBBY v5 : ce que tout sous-agent doit savoir (2026-12-13)

Le jeu : « SixShot Revolvers », FPS revolver + couteau sur Roblox, joué surtout par des ENFANTS (PC + téléphone tenu
à l'horizontale). Il a un lobby où l'on marche (v4, finie cette nuit). Le user (francophone, débutant) demande une v5.
Sa demande, mot pour mot, et ses décisions sont dans
`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_lobby_v5.md` : **lis-le EN ENTIER** (c'est la
mission complète ; toi, tu n'en fais qu'une partie, décrite dans ton contrat). État des lieux relevé avant la mission
(fichiers, lignes, pièges) : `C:\Users\User\Documents\SixShots_fichiers_prives\etat_des_lieux_lobby_v5.md`.
**Le user ne suit pas en direct** : ne pose aucune question, décide ce qui respecte le mieux sa demande, écris tes
choix dans ton compte rendu.

À lire aussi : `docs/lobby_v5/DA.md` (la nouvelle direction artistique du lobby) et `docs/lobby_v5/INTERFACES.md`
(raretés, couleurs à 10 Robux, luck, VIP, format des pièces du lobby : ce que tout le monde doit respecter).

## Qui fait quoi
- Le **pilote** (Opus) : plan, contrats, intégration dans les scripts partagés, Studio, envois sur Roblox (Open Cloud),
  tests en Play, git. **Lui seul** touche à Studio, à git, aux envois et aux fichiers partagés.
- **Toi** : tu écris SEULEMENT les fichiers que ton contrat te donne (« tes fichiers ») et ton dossier
  `docs/lobby_v5/<toi>/`. Lecture libre de tout le dépôt `C:\Users\User\Documents\SixShots`.
- Un changement dans un fichier qui n'est pas à toi = un **PATCH** dans `docs/lobby_v5/<toi>/patchs/<NomDuFichier>.json`
  = liste `[{ "old_string": "...", "new_string": "..." }, ...]`, appliquée dans l'ordre ; chaque `old_string` doit être
  présent UNE seule fois dans le fichier (tel qu'il est dans le dépôt quand tu écris, et après les blocs précédents).
  Blocs courts avec assez de contexte. D'autres agents patchent les mêmes fichiers ailleurs : ne réécris jamais une
  grande zone. Le pilote les applique (dépôt + Studio). Relis le fichier dans le dépôt juste avant d'écrire ton patch
  (le pilote y intègre des changements au fil de l'eau).
- Pas de Studio, pas d'upload, pas de git, pas de `git add`. Ne supprime aucun fichier qui n'est pas à toi.
- **Ton journal** : `docs/lobby_v5/<toi>/JOURNAL.md`, tenu à jour au fil de l'eau (ce qui est fait, décisions, où en
  est chaque étape). Si ta session s'arrête, un autre agent doit pouvoir reprendre en le lisant. Relis-le en premier
  si tu le trouves déjà rempli (c'est une reprise).

## Qui possède quoi (pendant cette mission)
| Fichiers | Propriétaire |
|---|---|
| `ArenaServer.server.lua` (« Script » dans Studio), `ArenaJeu.client.lua` (« ClientJeu »), `ArenaMenu.client.lua` (« ClientMenu »), `Finishers`, `PosesPersos`, `BarrePasse`, `ClientChatBots`, `ClientTraduction`, `ReplicatedStorage/LobbyCommun.lua`, `Traduction.lua`, `Traductions/*`, `Anims*`, `Finisher*`, `ServiceVitrine`, `ServerScriptService/Economie.lua`, `LobbyMonde.lua`, `Classe.lua`, `ChatBots`, `ClientLobby.client.lua` (chargeur), `ClientLobby/Etat.lua`, `Style.lua`, `Panneaux.lua`, `Hud.lua`, `Glisse.lua`, `SonsBoutons.lua`, `Passe.lua`, `Connexion.lua`, `Classements.lua`, `ClientLobby/Classe.lua`, `docs/traduction/*` | pilote (patchs des agents) |
| `blender/lobby/monde_v5/` + scène Blender `LV5_Lobby` | agent LOBBY 3D |
| `blender/lobby/v5_dome/` + scène `LV5_Dome` | agent DÔME |
| `blender/lobby/v5_fontaine/` + scène `LV5_Fontaine` + `ClientLobby/LobbyFontaine.lua` (nouveau) | agent FONTAINE |
| `blender/lobby/v5_podium/` + scène `LV5_Podium` + `ClientLobby/LobbyPodium.lua` (nouveau) | agent PODIUM |
| `blender/lobby/v5_boutique/` + scène `LV5_Boutique` + `ClientLobby/LobbyBoutique3D.lua` (nouveau) | agent BOUTIQUE 3D |
| `blender/lobby/v5_noel/` + scène `LV5_Noel` + `ClientLobby/LobbyNoel.lua` (nouveau) | agent NOËL |
| `ClientLobby/Monde.lua`, `Zones.lua`, `Lumiere.lua` | agent MONDE |
| `ClientLobby/Caisses.lua`, `Ouverture.lua` (+ nouveaux modules qu'il crée) | agent OUVERTURE |
| propositions et patchs : couleurs à 10 Robux, luck, VIP (serveur, données, produits), `docs/lobby/ECONOMIE.md` | agent ÉCONOMIE |
| `ClientLobby/Boutique.lua` (+ nouveaux modules qu'il crée) | agent BOUTIQUE (menu) |
| `ClientLobby/Inventaire.lua`, `Vitrine.lua` | agent INVENTAIRE |
| `ClientLobby/Admin.lua`, `ServerScriptService/AdminLobby.lua` | agent ADMIN |
| propositions et patchs : langue à l'entrée | agent LANGUE |

## Règles communes
- Textes du jeu en **anglais** simple (un enfant de 8 ans), commentaires en **français**. **Aucun emoji**, aucune
  icône-emoji. **Tout nouveau texte affiché** : liste-le dans ton compte rendu, texte anglais EXACT (le pilote l'ajoute
  aux 15 langues ; le user voit le jeu en français). Seule exception : le panneau admin, en français pour tout le monde.
- **Rien d'un autre jeu, d'un artiste ou d'un clip** (dépôt GitHub PUBLIC) : sons faits maison (synthèse) ou sous licence
  du Creator Store, images et modèles faits maison. Aucune clé, aucun secret, aucune adresse e-mail. On ne copie pas une
  interface à l'identique.
- **Luau** : pas plus de ~150 variables locales par fonction / bloc principal (limite de 200 registres ; ArenaJeu et
  ArenaServer sont déjà à la limite : n'y ajoute aucun `local` au niveau du script) ; pas d'API dépréciée ; aucune
  boucle sans `task.wait` ; nettoyer les connexions ; appels réseau protégés (`pcall`). Son NEUF = `AudioPlayer` ->
  `Wire` -> `AudioDeviceOutput` (ou `AudioEmitter` pour un son placé dans le monde, entendu par l'`AudioListener`) ;
  `Sound` reste accepté dans le code existant. Tactile / clavier : `UserInputService.PreferredInput`, pas `TouchEnabled`.
- **PC et téléphone** : tout se fait au doigt (cibles >= 44 px), écran le plus petit visé 800 x 400. Fluide sur mobile.
- **Ne touche pas au gameplay des matchs** : armes, couteau, gestes, finishers, bots (`CONFIG.BOT`), maps, kills
  instantanés (aucun décalage d'affichage au kill), tir jamais à travers les murs.
- **Décisions du user** (prompt §15) : contenu des caisses et du passe inchangé (sauf les couleurs RGX qui en sortent) ;
  skin de départ Service ; les bots n'ont jamais de skin de caisse, ni Hollyquill, ni Wyrmfire, ni couleur ; WYRMFIRE =
  SEASON 1, palier 50 premium seulement ; HOLLYQUILL = LIMITED (WINTER 2026), 100 exemplaires dans la Christmas crate.
  Règles de Roblox sur les objets aléatoires payants (chances justes et affichées, PolicyService, rien de trompeur).
- **Qualité** : le user a dit « focus-toi bien » et « je veux un bon travail ». Pas de « à peu près ». Relis-toi,
  vérifie tout ce que tu peux sans Studio (rendus Blender regardés pour de vrai avec Read, code relu ligne à ligne, cas
  limites), et dis franchement ce qui reste à vérifier en jeu.

## Blender (agents 3D)
- Règles OBLIGATOIRES : `docs/lobby_v2/REGLES_BLENDER.md` (une scène et un préfixe à toi, jamais `bpy.context.scene`,
  ne change jamais la scène affichée, pas de purge, appels MCP courts < 10 s, le lourd en arrière-plan, rendus Standard).
  Ici les préfixes sont `LV5_<Toi>_` (ex. `LV5_Fontaine_Bassin`). 6 agents travaillent en même temps dans LE Blender du
  user (le sien : ne le remets jamais à zéro, ne touche à aucune scène qui n'est pas la tienne).
- **Ta scène doit être SAUVÉE dans le dépôt** (en v4 la scène du lobby n'a jamais été sauvée : impossible de la
  reprendre). Sans toucher au fichier du user : `bpy.data.libraries.write(<ton dossier>/<toi>.blend, {ta_scene},
  path_remap="RELATIVE_ALL", compress=True)` à chaque étape importante (et ton script de construction relançable reste
  la vraie source). Garde aussi tes scripts de génération dans ton dossier.
- Skill de rendu : `C:\Users\User\.claude\skills\blender-armes\SKILL.md`.

## Livraison
- Un `COMPTE_RENDU.md` (40 lignes max, français simple) dans `docs/lobby_v5/<toi>/` : ce que tu as fait, tes fichiers,
  tes patchs (fichier -> but de chaque bloc), ce que le pilote doit envoyer (images, sons, modèles : chemins), les
  textes nouveaux, les choix faits à la place du user, et ce qui reste à vérifier en jeu (liste de contrôle précise,
  avec si possible un extrait Luau que le pilote peut lancer en Play pour tester).
- Si le pilote te renvoie un problème vu en jeu (avec capture), corrige-le dans tes fichiers.
