# JOURNAL — sous-agent « cinématique de fin »

## 2026-12-18
- 19:35 Lu CONTRAT_COMMUN.md, écrit CONTRAT.md (copie de la demande). Lu PASSATION_GEMINI.md (§3, §5, §7, §22).
- Lu dans le dépôt (lecture seule) : ArenaServer (finirMatch ~6086, definirEtat ~5909, boucle Attente/Vote/Match/Fin
  ~6173, surMort ~4900, bots ~5208, CARTES 1096-2986 : 6 maps TOYBOX, PORT CARGO, GRIDLOCK, SANDBAR, VERTEX, SNOWGLOBE,
  bâties au démarrage du serveur dans workspace.ArenaCartes.<id> à l'origine (i-1)*1200), ArenaJeu (écran de fin
  RE.Fin ~6866, boucle caméra BindToRenderStep "ArenaJeu" Camera+1, ScreenGui "ArenaHUD"), PosesPersos (Transform dans
  PreSimulation), LobbyPodiumServeur (construction d'avatars propres), Ouverture (liste des ScreenGui cachés).
- Studio (Edit, lecture seule) : StreamingEnabled = true (rayon 1024), CharacterBreakJointsOnDeath = false ; dans
  ServerStorage : MapGridlock / MapSandbar / MapVertex / MapSnowglobe ; TOYBOX et PORT CARGO sont faites par code.
  execute_luau : loadstring marche, Script.Source lisible -> on peut rebâtir une map dans un dossier NON parenté (rien
  n'est écrit dans la place) ; un WorldModel non parenté ne répond pas aux rayons -> simulation géométrique maison.
- get_best_practices « Avatar Joint Upgrade » : poses = joint.Transform écrit dans RunService.PreSimulation, jamais les
  RigAttachments ; ragdolls : CharacterBreakJointsOnDeath = false.
- DÉCISIONS (v1) :
  * Spectateurs = les joueurs qui sont dans l'arène (EnArene) à la fin ; ceux du lobby ne sont pas dérangés.
  * Acteurs = COPIES propres des deux premiers (clone du perso vivant, sinon avatar refait depuis sa HumanoidDescription,
    sinon depuis le userId ; bot = même chose) rangées par le serveur dans ReplicatedStorage.CinematiqueFin ; chaque
    client les clone EN LOCAL et les anime (racine ancrée + Transform dans PreSimulation + IK à 2 os pour la tape).
  * Lieu = algorithme (module CinematiqueLieu) : sol plat, volume des acteurs dégagé, couloir caméra libre, vue
    dégagée ; calculé une fois par map en tâche de fond au démarrage du serveur (cache), vérifié map par map en
    simulation dans Studio (Edit, lecture seule).
  * Écran de fin actuel (ArenaJeu RE.Fin) : remplacé par la cinématique (PATCH : il ne s'affiche que si la cinématique
    n'a pas démarré dans les 1,5 s) ; gains (pièces, XP) montrés dans la cinématique.
  * SKIP = vote : la scène s'arrête pour tous quand tous les spectateurs ont passé (seul avec des bots = tout de suite).
- EN COURS : écriture de CinematiqueLieu.lua + simulation par map.
- 19:53 CinematiqueLieu.lua écrit. Simulation dans Studio (Edit, lecture seule) : les 6 maps rebâties dans des dossiers
  NON parentés à partir des morceaux de ArenaServer (outilsCarte, matériaux, CARTES) : Toybox 695 pièces, Cargo 1551,
  Gridlock 295, Sandbar 368, Vertex 183, Snowglobe 386. Recherche du lieu : 1,3 à 2,0 s par map, 386 à 726 lieux
  valides par map (détail par map dans COMPTE_RENDU). Bug corrigé : « pad is not a valid member » (fiche d'une pièce).
- 19:58 Rig R15 mesuré (modèle CreateHumanoidModelFromDescription hors du jeu, détruit après) : 15 AnimationConstraint
  (Part0/Part1/C0/C1 lisibles, IsKinematic = true), racine à 3,19 studs du sol, haut de la tête 5,46.
- 20:00 Choregraphie.lua écrit (IK à 2 os exacte, marche, armé, tape, rebond, réactions, poses finales, caméra,
  ralenti). TEST dans Studio (2 rigs : taille 1,00 et 1,12 x largeur 0,85) : au contact |paume1 - paume2| = 0,0000,
  normales opposées (-1,000), coude à 45° (ALLONGE 0,93), torses jamais à moins de 3,56 studs ; cadrage final (16:9) :
  1er à x 0,29, 2e à x 0,59 de l'écran, têtes à y 0,29-0,34 (place pour les cartes au-dessus), pieds à 0,87 ; moitié
  droite libre pour le classement des autres ; 4:3 aussi dans l'écran. Durée réelle 7,2 s (contact à 2,0 s).
- INTERFACE_FIN.md de partie_auto lu (19:44) : infos.carte = Folder workspace.ArenaCartes.<id>, idCarte, origine, demi,
  spawns, classement { place, nom, estBot, joueur, userId, bot, modeleBase, kills, morts, meilleureSerie, serieEnCours },
  personnages, egalite, duel ; ils appellent jouer() puis attendreFin() AVANT retourMenu ; pendant "Fin" personne n'est
  renvoyé au lobby (leurs patchs). -> Mon PATCH ne touche plus que l'écran de fin d'ArenaJeu.
- 20:10 Sons faits maison (sons/cinematique_sons.py, outils audio/lobby_sons.py lus tels quels) : FIN_Elan (sommet
  0,376 s), FIN_Check (choc 0,000), FIN_Cartes, FIN_Pop. À envoyer par le pilote (IDs à 0 = sons de secours du jeu).
- Choix : la chorégraphie va dans ReplicatedStorage (« CinematiqueChoregraphie ») : le serveur y lit la durée exacte.
- 20:15 CinematiqueFinServeur.lua (+ CinematiqueFinDemarrage) écrit : lieux calculés au démarrage, revérifiés à la fin
  (GetPartBoundsInBox), copies propres des acteurs (perso vivant / HumanoidDescription / userId / modeleBase des bots /
  avatar par défaut), remotes CinematiqueFin.Evenement + Acteurs, attribut joueur CinematiqueFin (prep/oui), vote SKIP.
  TEST hors du jeu : copies valides en 0,5 s (bot, userId, rien), sans ForceField/GUI/script ; lieu GRIDLOCK et CARGO ok.
- 20:20 CinematiqueFinClient.client.lua + Ecran.lua + Effets.lua écrits (caméra Last+20, poses en PreSimulation avec
  mode de secours « pièces », masquage persos/corps/armes/effets/HUD, cartes de stats, classement, gains, SKIP, sons,
  éclat du check, confettis). Effets construit hors du jeu ; Ecran construit et animé hors du jeu (130 objets, 8 lignes,
  ta ligne gardée, « SKIP 1/2 ») ; client : compile OK.
- 20:25 Contrôle final des lieux : 6 maps x 3 lieux tirés au sort = 18 lieux, scène entière image par image avec deux
  avatars : caméra jamais dans un décor, 0 / 910 points des acteurs cachés par un décor, sol à niveau -> 18 / 18.
- 20:30 PATCH.md (1 changement dans ArenaJeu, RE.Fin, ancre unique vérifiée), TEXTES.md (2 textes neufs : SKIP,
  SKIP {#1}/{#2}), COMPTE_RENDU.md (installation, vérifications, plan de test en Play, risques, choix). FINI.
