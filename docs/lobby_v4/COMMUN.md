# LOBBY v4 : ce que tout sous-agent doit savoir (2026-12-12, nuit)

Le jeu : « SixShot Revolvers », FPS revolver + couteau sur Roblox, joué surtout par des ENFANTS (PC + téléphone tenu
à l'horizontale). Le lobby où l'on marche existe (v3, livré ce matin). Le user (francophone, débutant) demande une
v4. Sa demande, mot pour mot, est dans `C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_lobby_v4.md`
(lis-la EN ENTIER : c'est la mission complète ; toi, tu n'en fais qu'une partie, décrite dans ton contrat). L'état des
lieux relevé avant la mission : `C:\Users\User\Documents\SixShots_fichiers_prives\etat_des_lieux_lobby_v4.md`.
**Le user dort** : ne pose aucune question, décide ce qui respecte le mieux sa demande, écris tes choix dans ton
compte rendu.

## Qui fait quoi
- Le **pilote** (Opus) : plan, contrats, intégration dans les scripts partagés, Studio, envois sur Roblox (Open Cloud),
  tests en Play, git. **Lui seul** touche à Studio, à git, aux envois et aux fichiers partagés.
- **Toi** : tu écris SEULEMENT les fichiers que ton contrat te donne (« tes fichiers ») et ton dossier de notes.
  Lecture libre de tout le dépôt `C:\Users\User\Documents\SixShots`.
- Un changement dans un fichier qui n'est pas à toi = un **PATCH** dans ton dossier `docs/lobby_v4/<toi>/patchs/` :
  `<NomDuFichier>.json` = liste `[{ "old_string": "...", "new_string": "..." }, ...]`, appliquée dans l'ordre ; chaque
  `old_string` doit être présent UNE seule fois dans le fichier (tel qu'il est dans le dépôt au moment où tu écris, et
  après les blocs précédents). Garde des blocs courts avec assez de contexte. Le pilote les applique (dépôt + Studio).
  D'autres agents peuvent patcher le même fichier ailleurs : ne réécris jamais une grande zone.
- Pas de Studio, pas d'upload, pas de git, pas de `git add`. Ne supprime aucun fichier qui n'est pas à toi.

## Qui possède quoi (pendant cette mission)
| Fichiers | Propriétaire |
|---|---|
| `ArenaServer.server.lua` (« Script » dans Studio), `ArenaJeu.client.lua` (« ClientJeu »), `ArenaMenu.client.lua` (« ClientMenu »), `Finishers.client.lua`, `PosesPersos`, `BarrePasse`, `ReplicatedStorage/LobbyCommun.lua`, `Anims*`, `Finisher*`, `Traduction*`, `ServerScriptService/Economie.lua`, `AdminLobby.lua`, `LobbyMonde.lua`, `Classe.lua`, `ClientLobby.client.lua` (chargeur), `ClientLobby/Etat.lua`, `ClientLobby/Admin.lua`, `ClientLobby/Glisse.lua`, `docs/traduction/*` | pilote (patchs des agents) |
| `ClientLobby/Vitrine.lua` (nouveau) + nouveaux modules qu'il crée, `ClientLobby/Inventaire.lua` | agent VITRINE |
| propositions + patchs du ménage des skins, `docs/lobby/ECONOMIE.md` | agent MÉNAGE |
| `blender/lobby/caisses_v4/<Id>/` + scène Blender `CV4_<Id>` | agent CAISSE <Id> (un par caisse) |
| `blender/lobby/monde_v4/` + scène Blender `LV4_Lobby` | agent LOBBY 3D |
| `ClientLobby/Monde.lua`, `Zones.lua`, `Lumiere.lua` | agent MONDE (2e vague) |
| `ClientLobby/Style.lua`, `Panneaux.lua`, `Hud.lua`, `Passe.lua`, `Boutique.lua`, `Connexion.lua`, `Classements.lua`, `Classe.lua` (client), `SonsBoutons.lua` | agent MENUS (2e vague) |
| `ClientLobby/Caisses.lua`, `Ouverture.lua` | agent OUVERTURE (2e vague) |

## Les skins après le ménage (décision du user, ferme)
- **Sheriff, 14 entrées** : `Service`, `Frontier`, `Marshal`, `Ironclad`, `Tactical`, `RGX_Green` (« RGX Cyber »),
  `RGX_Crimson`, `RGX_Cobalt`, `RGX_Gold`, `RGX_Violet` (les 4 couleurs du RGX, des VARIANTES du RGX), `Gaia`,
  `WaterGun`, `Wyrmfire`, `Hollyquill`.
- **Couteaux, 2** : le **Classic** (tout le monde l'a ; c'est aujourd'hui `Knife_Service`, fabriqué depuis la fiche
  « Stock » : il ne doit PAS changer d'aspect) et le **couteau Hollyquill** (avec son Sheriff, bundle).
- **Supprimés** : camos Stock, Tan, Arctic, Carbon, Heritage, Gold, Cyber, Void, Sunset, Sakura, Jade, Damascus,
  Obsidian, CandyCane, Frostbite ; les 27 couteaux `K_*` ; les couteaux assortis de Gaia, Water Gun, RGX et ses couleurs
  (ils prennent le Classic). Aucun nouveau skin, aucun camo de remplacement. Les sources Blender restent dans le dépôt.

## Règles communes
- Textes du jeu en **anglais** simple (un enfant de 8 ans), commentaires en **français**. **Aucun emoji**, aucune
  icône-emoji. Tout nouveau texte affiché : liste-le dans ton compte rendu (le pilote l'ajoute aux 15 langues ; le user
  voit le jeu en français).
- **DA d'« Arène des revolvers »** pour tout ce qui est hors combat : cartoon épais et brillant, couleurs franches
  très saturées, gros contours sombres (ENCRE 30,22,34), police Fredoka One, clair et joyeux, « juste milieu » (pas trop
  de choses à l'écran). On s'inspire de leur STYLE (`SixShots_fichiers_prives\references_arene\`) et du PRINCIPE de la
  collection de Valorant ; on ne copie jamais leurs images, icônes, logo, sons, interface à l'identique.
- **Rien d'un autre jeu, d'un artiste ou d'un clip** (dépôt GitHub PUBLIC) : sons faits maison ou sous licence du
  Creator Store, images et modèles faits maison. Aucune clé, aucun secret, aucune adresse e-mail.
- **Luau** : pas plus de ~150 variables locales par fonction / bloc principal (limite de 200 registres ; ArenaJeu est
  déjà à la limite : y ajouter le moins de `local` possible au niveau du script) ; pas d'API dépréciée ; aucune boucle
  sans `task.wait` ; nettoyer les connexions ; appels réseau protégés. Règles Roblox à jour : son NEUF =
  `AudioPlayer` -> `Wire` -> `AudioDeviceOutput` (`Sound` accepté dans le code existant) ; mise en page tactile /
  clavier : `UserInputService.PreferredInput`, pas `TouchEnabled`.
- **PC et téléphone** : tout se fait au doigt (cibles >= 44 px), écran le plus petit visé 800 x 400.
- **Ne touche pas au gameplay des matchs** : armes, couteau, gestes, finishers, bots (`CONFIG.BOT`), maps, kills
  instantanés (aucun décalage d'affichage au kill), tir jamais à travers les murs.
- **Qualité** : le user a dit « concentre-toi bien » et « applique-toi ». Pas de « à peu près ». Relis-toi, vérifie
  ce que tu peux sans Studio (rendus Blender regardés pour de vrai avec Read, code relu ligne à ligne, cas limites),
  et dis franchement ce qui reste à vérifier en jeu.

## Livraison
- Un `COMPTE_RENDU.md` (30 lignes max, français simple) dans ton dossier : ce que tu as fait, tes fichiers, tes
  patchs (fichier -> but de chaque bloc), ce que le pilote doit envoyer (images, sons, modèles), les textes nouveaux,
  ce qui reste à vérifier en jeu (liste de contrôle précise, avec si possible un extrait Luau que le pilote peut
  lancer en Play pour tester).
- Si le pilote te renvoie un problème vu en jeu (avec capture), corrige-le dans tes fichiers.
