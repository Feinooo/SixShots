# Journal de l'agent PODIUM (LOBBY v5)

## OÙ J'EN SUIS
- [fait] Lecture du contrat et des docs (2026-12-13).
- [fait] Étude du code (podium v4, fin de match ArenaServer, classements, Monde.lua).
- [fait] Décision : ce que montre le podium + format des données.
- [fait] Script Blender `blender/lobby/v5_podium/podium.py` (construire(nom_scene)) ; JSON + contrôles OK.
- [fait] Rendus headless (face, trois_quarts, avec_joueurs, detail, joueur_proche) + auto-critique tours 1 et 2.
- [fait] Scène LV5_Podium en direct dans le Blender du user (par étapes, scène affichée jamais changée).
- [fait] Export FBX + JSON + .blend sauvé (depuis la scène en direct) + rendus finaux 96 échantillons.
- [fait] Module serveur (docs/lobby_v5/podium/serveur/LobbyPodiumServeur.lua) + patch ArenaServer (4 blocs).
- [fait] Module client src/StarterPlayerScripts/ClientLobby/LobbyPodium.lua (compile + luau-analyze propres).
- [fait] Auto-critique tour 3 (fiabilité).
- [fait] COMPTE_RENDU.md.

## Journal daté
### 2026-12-13
- Démarrage. Dossiers créés : `blender/lobby/v5_podium/{rendus,textures}`, `docs/lobby_v5/podium/patchs`.
- Lu : contrat, COMMUN, DA, INTERFACES, REGLES_BLENDER, prompt §4/§5, état des lieux §C, PLAN.md v1 du LOBBY 3D
  (emprise podium u -10..8.3 / w -4..11 / z 0..19, centre u = -0.88, niche permise jusqu'à w = -4 (clé `niche`),
  règle de fermeture : dessus de collision <= 7 ou >= 16).
- Code lu : ArenaServer finirMatch (l.~6016 : `liste` triée kills/morts/temps, `scores[cle]` = {nom, kills, morts,
  bot (bool), userId}), creerIdentiteBot / apparaitreBot (bots = HumanoidDescription de départ, `id.modeleBase` gardé
  sans Animate), enregistrer (l.3661), majClassements (cache `kills` avec `u` = userId), LobbyMonde.majTableaux,
  Monde.lua (pièces Anim_* génériques : animées seulement si un Marqueur_Pivot_* a Angle/Deplacement),
  ClientTraduction (traduit les Gui du workspace sauf persos joueurs ; PlayerGui aussi), PosesPersos (poses par
  `.Transform` des articulations, Motor6D OU AnimationConstraint, mêmes noms).
- DÉCISIONS :
  1. Le podium MONTRE les 3 meilleurs du DERNIER MATCH de ce serveur (avatars en pose de victoire, nom + kills).
     Repli 1 : top 3 du classement KILLS (tous serveurs) si pas encore de match. Repli 2 (Studio, classements
     vides, avatar qui ne charge pas) : STATUES champagne / argent / bronze (mannequin R15) + « PLAY A MATCH TO BE
     HERE ». Avatars construits CÔTÉ SERVEUR (une fois par fin de match, API *Async*, pcall), rangés dans
     ReplicatedStorage.PodiumAvatars ; chaque client en fait une copie locale ancrée par la racine, sans collision,
     sans script, posée par `.Transform` (pas d'asset d'animation). Bots : copie de `id.modeleBase` (aucune arme
     => jamais de skin interdit).
  2. Plus de coupe qui tourne (les champions sont le héros) : `Anim_Coupe_Podium` et
     `Marqueur_Pivot_Coupe_Podium` disparaissent (Monde.lua ne fait rien sans eux).
  3. Dessin : grande dalle-portail ivoire percée d'une ARCHE (filet de lumière + liseré champagne), ALCÔVE creusée
     dans le mur (niche 3,2 de profondeur) tapissée de lattes de chêne, grand HALO champagne lumineux derrière le
     n°1, plaque « CHAMPIONS » (texte par le code, traduit), 3 marches ivoire « flottantes » (socle graphite + LED)
     à chiffres champagne dessinés à la main, estrade en pierre.
- podium.py écrit ; contrôles : 9 MeshParts, 7 284 triangles, 4 lumières, 28 collisions. Correction : les joues de
  l'alcôve montaient à 10,4 (zone interdite 7..16) -> colonnes jusqu'à 16 (cachées derrière la voûte).
- Soubassement graphite de la dalle remis EN RETRAIT de 0,15 (comme la plinthe des murs, PLAN §3), corps ivoire
  au-dessus (z 0,6) : plus de faces confondues ; bord arrière de l'estrade collé au soubassement.
- Vue « Standard » imposée par try/except (la liste d'énumération lue renvoyait « NONE » en arrière-plan).
- AUTO-CRITIQUE tour 1 (rendus 24 éch.) : beau et lisible, mais (a) traits noirs qui pendaient dans l'alcôve (joints
  et liseré du mur de CONTEXTE dessinés à travers le trou de la niche) ; (b) lattes coupées en escalier sous la
  voûte ; (c) drapeau du « 1 » qui chevauchait le fût (facette visible) ; (d) tapis rouge = planche rose plate qui
  fait bon marché ; (e) plaque de verre givré blanche sur bois = pas d'accord avec les enseignes du lobby.
  -> (a) contexte coupé derrière la dalle ; (b) dessus des lattes qui suit l'arche ; (c) « 1 » en 2 polygones
  jointifs ; (d) TAPIS SUPPRIMÉ (famille Velours partie) ; (e) ENSEIGNE graphite + cadre champagne + lettres
  champagne clair (même langage que les enseignes du LOBBY 3D, police Montserrat côté code). Restent 7 MeshParts.
- AUTO-CRITIQUE tour 2 (rendus 32 éch. + textes d'aperçu) : propre, moderne, le n°1 se lit tout de suite (centre,
  plus haut, halo, gros « 1 »). Étiquettes nom + kills au-dessus des têtes : lisibles. OK pour le dessin.
- UV des MeshParts alignées sur le LOBBY 3D (planche_v5.uv_monde) : 1 tuile = 16 studs (pierre), 4 studs (reste).
- Construction en direct (scène LV5_Podium, 84 objets : pièces par groupe, marqueurs vides, mannequins) ; la scène
  affichée du user (Wyrmfire_Sheriff) jamais changée ; .blend écrit par libraries.write depuis le direct.
- COUPURE (limite de session, ~09:25 -> 12:00) : le rendu « tout 96 » en arrière-plan était mort (FBX + JSON déjà
  écrits). Reprise : scène vérifiée intacte, .blend sauvé, rendus 96 refaits (rendus/*.png, 12:02-12:04).
- Marqueurs Lumiere_Voute et Confettis : regard HORIZONTAL vers la place (un regard vertical rend CFrame.lookAt
  instable) ; la SurfaceLight sort par la face Bottom ; les étincelles aussi.
- Serveur : module LobbyPodiumServeur (livré dans docs/lobby_v5/podium/serveur/, à copier par le pilote dans
  ServerScriptService) ; avatars par GetAppliedDescription (joueur encore là) ou GetHumanoidDescriptionFromUserIdAsync,
  puis CreateHumanoidModelFromDescriptionAsync(R15) ; 2 essais, 20 s max, cache 12 avatars ; bots = id.modeleBase.
  Patch ArenaServer : LOBBY.P (pas de local), idBot dans scores, finirMatch -> finMatch, boucle des classements ->
  classement. Patch vérifié : chaque old_string unique, le fichier patché compile.
- Client LobbyPodium : copies locales (racine ancrée, AnimationConstraint IsKinematic), taille normalisée 5,8
  (x0,8..1,3), pieds sur le marqueur, poses = POSES de podium.py, respiration / salut / tête qui regarde autour si
  la caméra est à < 110, étiquette rang + pseudo + kills (+ YOU), enseigne CHAMPIONS + sous-titre, pluie
  d'étincelles quand les champions changent, halo qui respire, champion transparent si un perso est sur sa place,
  tout coupé en match, mise à jour gardée pour le retour.
- AUTO-CRITIQUE tour 3 (fiabilité) : joueur parti = il reste (copie) ; avatar en échec = statue + son pseudo ;
  aucun match = top 3 KILLS puis statues ; bots = avatar de départ sans arme ; streaming = réessai à l'arrivée des
  marqueurs ; mises à jour rapprochées = jeton (la plus récente gagne) ; pas de StatueBase = mannequin de la vitrine.
