# LOBBY v3 : ce que tout sous-agent doit savoir (2026-12-12)

Le jeu : « SixShot Revolvers », FPS revolver + couteau sur Roblox, joué surtout par des ENFANTS (PC + téléphone
tenu à l'horizontale). Le lobby où l'on marche existe (v2 « façon Arène », livré ce matin). Le user (francophone,
débutant) demande une v3. Sa demande, mot pour mot, est dans
`C:\Users\User\Documents\SixShots_fichiers_prives\prompt_agent_lobby_v3.md` (lis-la en entier : c'est la mission
complète ; toi, tu n'en fais qu'une partie, décrite dans ton contrat).

## Qui fait quoi
- Le **pilote** (Opus) : plan, contrats, intégration dans les scripts partagés, Studio, envois sur Roblox, tests en
  Play, git. **Lui seul** touche à Studio, à git, aux envois (Open Cloud) et aux fichiers partagés.
- **Toi** : tu écris SEULEMENT les fichiers que ton contrat te donne (« tes fichiers »). Lecture libre de tout le
  dépôt `C:\Users\User\Documents\SixShots`. Si tu as besoin d'un changement ailleurs (Style, Etat, LobbyCommun,
  Economie, ArenaServer, ArenaJeu, ArenaMenu, Hud...), DÉCRIS-LE précisément dans ton compte rendu (fichier, endroit,
  code proposé) : le pilote l'appliquera.
- Pas de Studio, pas d'upload, pas de git, pas de `git add`. Pas de suppression de fichiers qui ne sont pas à toi.

## Fichiers partagés (lecture seule pour toi)
- `src/ReplicatedStorage/LobbyCommun.lua` : catalogue (raretés, objets, caisses + chances, passe, connexion...).
- `src/StarterPlayerScripts/ClientLobby.client.lua` (chargeur des modules, `ctx`) et ses modules
  `ClientLobby/Style.lua` (DA, outils, sons `S.son`, images `S.img`, aperçus 3D), `Etat.lua` (état du joueur
  `Et.etat`, `Et.global`, actions `Et.action`, événements `Et.surEvt`), `Panneaux.lua`, `Hud.lua` (barre du bas, PLAY).
- Serveur : `src/ServerScriptService/ArenaServer.server.lua` (= « Script » dans Studio), `Economie.lua`,
  `Classe.lua`, `LobbyMonde.lua`. Client du combat : `src/StarterPlayerScripts/ArenaJeu.client.lua` (= « ClientJeu »),
  menus réglages/vote : `ArenaMenu.client.lua` (= « ClientMenu »).
- Contrats et notes des missions d'avant : `docs/lobby/CONTRAT_UI.md` (format de `Et.etat`, actions, événements),
  `docs/lobby_v2/*.md`, `docs/lobby/ECONOMIE.md`, `docs/PASSATION_GEMINI.md` (règles et pièges Roblox).

## Règles communes
- Textes du jeu en **anglais** simple (un enfant de 8 ans), commentaires en **français**. **Aucun emoji**, aucune
  icône-emoji. Tout nouveau texte affiché : liste-le dans ton compte rendu (le pilote l'ajoute aux 15 langues).
- **DA d'« Arène des revolvers »** pour tout ce qui est hors combat : cartoon épais et brillant, couleurs franches
  très saturées, gros contours sombres (ENCRE 30,22,34), police Fredoka One, clair et joyeux. On s'inspire de leur
  STYLE (références : `C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\`), on ne copie jamais leurs
  images, icônes, logo, sons, ni le plan de leur bâtiment.
- **Rien d'un autre jeu, d'un artiste ou d'un clip** (dépôt GitHub PUBLIC) : sons faits maison ou sous licence du
  Creator Store, images et modèles faits maison. Aucune clé, aucun secret, aucune adresse e-mail.
- **Luau** : pas plus de ~150 variables locales par fonction (limite de 200 registres) ; pas d'API dépréciée ;
  aucune boucle sans `task.wait` ; nettoyer les connexions ; tout appel réseau protégé (`Et.action` l'est). Les règles
  Roblox à jour passent avant tes habitudes (ex. pour un son NEUF : `AudioPlayer` -> `Wire` -> `AudioDeviceOutput`
  est le système recommandé ; `Sound` reste accepté pour du code existant ; pour choisir la mise en page tactile /
  clavier : `UserInputService.PreferredInput`, pas `TouchEnabled`).
- **PC et téléphone** : tout se fait au doigt (cibles >= 44 px), écran le plus petit visé 800 x 400.
- **Ne touche pas au gameplay des matchs** (armes, couteau, gestes, bots, maps, dégâts).
- **Qualité** : le user a dit « applique-toi ». Pas de « à peu près ». Relis-toi, vérifie ce que tu peux sans Studio
  (rendus Blender regardés pour de vrai, code relu ligne à ligne, cas limites), et dis franchement ce qui reste à
  vérifier en jeu.

## Livraison
- Un `COMPTE_RENDU.md` (20 lignes max, français simple) dans ton dossier : ce que tu as fait, tes fichiers, ce que
  le pilote doit brancher ou envoyer (IDs à créer, changements demandés ailleurs), les textes nouveaux, ce qui reste à
  vérifier en jeu.
- Si le pilote te renvoie un problème vu en jeu (avec capture), corrige-le dans tes fichiers.
