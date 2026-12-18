# Contrat commun — mission FIN DE PARTIE (tous les sous-agents)

Projet Roblox « SixShot Revolvers » : `C:\Users\User\Documents\SixShots` (dépôt public GitHub). Le pilote (Opus 5.5) est le SEUL à
toucher à `src/`, à Studio (écriture, Play) et à git. Toi, tu livres dans `docs/fin_de_partie/<ton chantier>/`.

## Règles
- Studio (MCP Roblox Studio, studio_id `a8f4daad-787c-4fe7-9ef8-d351c1d1ab06`) : LECTURE SEULE, et seulement en mode Edit :
  script_read, script_grep, search_game_tree, inspect_instance, execute_luau qui ne fait QUE lire (aucune écriture, aucun
  Instance.new parenté, aucun Play, aucun start_stop_play). Si Studio est en Play (le pilote teste), attends ou lis le dépôt.
- Le dépôt `src/` = le code des scripts. Dans Studio : ArenaServer = ServerScriptService.« Script », ArenaJeu = StarterPlayerScripts.« ClientJeu »,
  ArenaMenu = « ClientMenu ». Fichiers modifiés NON commités par une autre session (skin « Requiem ») : AnimsSkins.lua,
  LobbyCommun.lua, ArenaServer.server.lua, ArenaJeu.client.lua, ClientLobby/Vitrine.lua, Finishers.client.lua : ce n'est pas à
  toi, n'y touche pas. Tes modifs des scripts existants : livre-les sous forme de PATCH (fichier `.md` avec, pour chaque
  changement, le fichier, l'ancre EXACTE (texte unique à remplacer) et le nouveau texte, contre la version actuelle de la
  copie de travail). Les nouveaux modules : fichiers complets `.lua` dans ton dossier, avec où les installer (chemin dans Studio,
  type Script / LocalScript / ModuleScript).
- Ne modifie PAS `src/`, ne fais pas de git. N'écris que dans ton dossier.
- Code et commentaires en français ; jeu en anglais par défaut ; pas d'emoji dans les menus. Tout nouveau texte affiché : liste-le
  dans `TEXTES.md` de ton dossier (texte anglais exact, contexte) ; un agent traductions l'ajoutera aux 15 langues
  (voir `docs/traduction/LISEZMOI.md` : la clé = le texte anglais affiché exact, `{1}` variable).
- Règles Roblox à jour : appelle `mcp__Roblox_Studio__get_best_practices` et les skills utiles (`list_roblox_skills`,
  `get_roblox_skill`). AnimationConstraint (pas Motor6D) pour les rigs ; Player.Presence pour attendre les joueurs chargés.
- Sons / animations : uniquement faits maison (procéduraux en code) ou sous licence du Creator Store. Rien copié d'un autre jeu.
- Décisions du user à respecter : kills INSTANTANÉS (jamais de retard volontaire d'affichage), ne pas toucher au gameplay
  (armes, dégâts, couteau, finishers, CONFIG.BOT des bots en match, maps), lobby v5 gardé tel quel, bots jamais de skin de caisse /
  Hollyquill / Wyrmfire / couleur, classé sans bots et fermé jusqu'à sa date, sélection admin des maps et MODE_TESTEUR gardent
  leur rôle, parties de 4 min.
- Contexte utile : `docs/PASSATION_GEMINI.md` (section 22 surtout), `docs/lobby_v5/installation/COMPTE_RENDU.md`,
  `C:\Users\User\Documents\SixShots_fichiers_prives\journal_mission_lobby_v5.md` (fin).

## À tenir dans ton dossier
- `JOURNAL.md` : mis à jour à chaque étape (ce que tu as lu, décidé, livré, ce qui reste). Si tu es coupé, un autre reprend avec.
- `COMPTE_RENDU.md` à la fin : ce qui est livré, comment l'installer (ordre exact), comment le tester en Play (étapes + ce qu'on
  doit voir), risques, choix faits. Ton message final au pilote = ce résumé, court.
