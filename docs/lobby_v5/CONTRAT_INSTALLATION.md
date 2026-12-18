# CONTRAT : agent INSTALLATION (mission LOBBY v5, reprise du 2026-12-18)

Tu es l'agent INSTALLATION (Opus 5.5). Le pilote (la session qui t'a lancé) t'écrit ce contrat. Ta mission : **installer
dans Studio le nouveau lobby v5 déjà fabriqué par les agents 3D, et le vérifier à fond en Play.** Tout a été construit le
2026-12-13 mais rien n'a été installé (la session pilote d'alors a été coupée par la limite d'usage). Studio a encore le
lobby v4.

Le user (francophone, débutant) a demandé un lobby **moderne** (plus la DA cartoon des maps), **fermé** (impossible de
grimper puis de s'échapper dans le vide), avec une **fontaine** et un **podium** vraiment beaux, un **dôme** beau quand
on lève la tête, **plus de Noël**, une **boutique 3D** attractive. Il a dit « focus-toi bien, je veux un bon travail » :
tout se vérifie en Play avec captures, jamais « à peu près ».

## À lire avant de commencer
- `C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_lobby_v5.md` : §2 à §6 (ce que veut le user pour le lobby),
  §15 (décisions), §17 (vérification).
- `C:\Users\User\Documents\SixShots_fichiers_prives\journal_mission_lobby_v5.md` : section « REPRISE DU 2026-12-18 » en
  haut, puis le journal daté (méthode, IDs, pièges, outils du pilote : packs PNG + `ServerStorage.PiloteV5_Decodeur`,
  coordonnées de `user_mouse_input`).
- `docs/lobby_v5/lobby3d/PLAN.md` + `JOURNAL.md` (le plan, les règles de fermeture, l'installeur) ; `docs/lobby_v5/DA.md`,
  `INTERFACES.md`, `COMMUN.md`.
- Les comptes rendus `docs/lobby_v5/{dome,fontaine,noel,boutique3d,podium,monde}/COMPTE_RENDU.md` : chacun dit ce que le
  pilote doit envoyer et poser. Fais tout ce qu'ils demandent.
- Méthode d'envoi et d'installation des missions précédentes : `SixShots_fichiers_prives/journal_mission_lobby_v4.md`
  (« LOBBY 3D livré : FBX = modèle ... ; installeur passé par pack ») et `docs/PASSATION_GEMINI.md` sections 19-21
  (Open Cloud `open_cloud_invoke`, univers 10780163284, user 1582569757, multipart, `insert_asset`, pièges).
- Outils de l'ancien pilote (à recopier dans ton scratchpad) : `C:\Users\User\AppData\Local\Temp\claude\s\821122063646\scratchpad`
  (`png_pack.py`, `decodeur_module.luau`, `adler_repo.py`, `patch_vers_luau.py`, `apply_patch.py`, `luau_check.py`...).
  Python : `C:\Users\User\AppData\Roaming\uv\python\cpython-3.15-windows-x86_64-none\python.exe` (lancer avec `-I`), ou
  celui de Blender.
- Skills Roblox : `list_roblox_skills` / `get_best_practices` pour ce que tu touches (audio : AudioPlayer etc.).

## Ce qui est à installer
- **6 FBX** -> modèles (Open Cloud), insérés dans `ServerStorage` sous les noms `Import_<Piece>` :
  Lobby = `blender/lobby/monde_v5/Map_Lobby_v5.fbx`, Dome = `blender/lobby/v5_dome/LV5_Dome.fbx`,
  Fontaine = `blender/lobby/v5_fontaine/LV5_Fontaine.fbx`, Noel = `blender/lobby/v5_noel/LV5_Noel.fbx`,
  Boutique = `blender/lobby/v5_boutique/LV5_Boutique.fbx`, Podium = `blender/lobby/v5_podium/LV5_Podium.fbx`.
- **Images** : les 6 textures LV5_* (`monde_v5/textures`), `Noel_Sapin_couleur.png` et `Noel_Eclat.png` (v5_noel/textures),
  les 6 faces du ciel (`v5_dome/ciel/Ciel_*.png`) + `flocon.png`, les 7 PNG de la fontaine (`v5_fontaine/textures`), et
  tout autre fichier que les comptes rendus demandent.
- **Sons** (faits maison) : `v5_fontaine/son/fontaine_eau.wav`, `v5_noel/sons/Noel_Clochettes.wav`. Vérifie aussi que les
  11 sons OV5_* de l'ouverture (IDs dans le journal) sont passés en modération ; sinon dis-le.
- **Installeur commun** : `blender/lobby/monde_v5/lobby_installer.lua` (remplir IMAGES / CIEL / TEXTURE_NEIGE, le lancer
  en Edit : il crée `ServerStorage.MapLobby_v5`). Garde les IDs aussi dans le dépôt (là où le générateur ou les modules les
  lisent) pour qu'une réinstallation ne les perde pas.
- **Modules client** déjà dans le dépôt mais absents de Studio : `ClientLobby/LobbyFontaine`, `LobbyNoel`, `LobbyPodium`,
  `LobbyBoutique3D` (ModuleScripts enfants du LocalScript ClientLobby, comme les autres). Remplis leurs tables d'IDs.
- `Lumiere.lua` : `CIEL_V5` / `NEIGE_TEXTURE` (ou attributs sur MapLobby_v5, au choix, mais pas de ciel vide).
- Patch `docs/lobby_v5/boutique3d/patchs/Monde.json` (clic sur l'écran de la boutique) s'il n'est pas déjà dans le dépôt.
- **Avant de toucher Studio** : compare Studio et dépôt (empreintes) pour les scripts du lobby (Monde, Zones, Lumiere,
  LobbyMonde, LobbyPodiumServeur, ClientLobby.client, Glisse, Hud...). Installe la version du dépôt là où ils diffèrent,
  sauf les fichiers de la session « Requiem » (ci-dessous).
- `ServerStorage.MapLobby` (le v4) reste en place comme secours (le code prend MapLobby_v5 d'abord) : ne le supprime pas.

## Vérification en Play (captures dans `SixShots_fichiers_prives/captures_lobby_v5/`, préfixe `install_`)
1. **Nouvelle DA** : vue d'ensemble depuis plusieurs apparitions, gros plans avant (v4) / après (v5). Lumière, ciel du
   lobby (plus celui de la dernière map), neige, matières (rien de gris uni ni de texture manquante).
2. **Fontaine** (eau qui vit, jets, son doux), **podium** (les 3 champions avec avatars, étiquettes ; et sans match :
   top 3 kills ou statues), **dôme** (lever la tête), **Noël** (sapin, lumières, carillon), **boutique 3D** (écran des vraies
   offres, vedette, étagères ; clic -> la boutique s'ouvre).
3. **Tout ce qui marchait marche encore** : apparitions, portail JOUER (fermé hors match, ouvert pendant le match, on
   rejoint en le passant), portail CLASSÉ, 4 ronds au sol (ouvrent leur menu), caisses sur leurs socles (dont Noël),
   vitrines / présentoirs cliquables, 5 tableaux du top 100, écran du passe, glissade du lobby, titre VIP.
4. **LOBBY FERMÉ** : essaie VRAIMENT de grimper partout (chaque objet haut, chaque coin, fontaine, podium, socles,
   sapin, boutique, portails, banquettes, jardinières ; saut, saut d'élan, glissade puis saut). Personne ne doit atteindre
   le haut des murs ni le dôme. Et si on se retrouve dehors (téléporte-toi dehors pour tester), retour immédiat au lobby.
5. **Perfs** : PC et mobile (simulateur Galaxy A06 comme en v4) : ms/image au lobby vs en match, nombre de pièces /
   lumières / émetteurs. Pas plus lourd qu'une partie.
6. Une partie lancée puis le retour au lobby (les pièces s'arrêtent en match et repartent au retour). Sortie de Studio
   sans erreur de script.
Corrige ce qui ne va pas (dans le périmètre du lobby : installeur, Monde / Zones / Lumiere / LobbyMonde / Lobby*.lua,
modèles si besoin). Pour une correction de modèle 3D : dans SON Blender (voir mémoire `blender-en-direct.md`), dans la
scène LV5_* de la pièce, jamais de remise à zéro ; .blend resauvé dans le dépôt. Chaque fichier corrigé : dans Studio ET
dans le dépôt, identiques.

## Interdits
- **Ne committe pas, ne pousse pas** (le pilote le fait). Ne sauve pas et ne publie pas la place.
- **Session « Requiem » (pas à toi)** : modifs non commitées dans AnimsSkins, LobbyCommun, ArenaServer, ArenaJeu,
  Vitrine, Finishers + dans Studio AnimsRequiem, FinisherRequiem, SheriffMesh_Requiem, RequiemCloche. N'y touche pas.
- Ne touche pas au gameplay des matchs, ni à l'ouverture des caisses (un autre agent s'en occupe après toi), ni aux
  traductions (un autre agent), ni au contenu des caisses et du passe.
- Sons : seulement faits maison ou sous licence du Creator Store. Pas d'emoji dans les textes.
- Tu es **seul sur Studio** pendant ta mission.

## Livraison
- Tiens `docs/lobby_v5/installation/JOURNAL.md` à jour **après chaque étape** (et chaque ID dès sa création) : si tu es
  coupé, quelqu'un doit pouvoir reprendre exactement où tu en étais.
- À la fin : `docs/lobby_v5/installation/COMPTE_RENDU.md` (court) : IDs de tout ce qui a été envoyé, fichiers du dépôt
  modifiés (liste exacte, pour le commit du pilote), résultat de chaque vérification avec les captures clés, problèmes
  restants, ce que tu as choisi toi-même.
