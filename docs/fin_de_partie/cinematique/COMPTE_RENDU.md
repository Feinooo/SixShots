# COMPTE RENDU — cinématique de fin « le check des deux premiers » (2026-12-18)

Demande du user : à la fin d'une partie, la caméra sur les deux premiers, qui se font un check parfait, leurs stats
au-dessus de la tête et celles des autres à côté, sur la map où ils viennent de jouer.

## Ce que voit un joueur de la partie (~8 s, passable)
1. Fin du chrono : fondu au noir (0,3 s), bandes noires de cinéma ; HUD, menus, joystick, barre du passe éteints.
2. Le noir s'ouvre SUR LA MAP du match, à un endroit dégagé choisi pour cette map, caméra en léger travelling :
   le 1er (à gauche de l'écran) et le 2e (à droite) — leurs VRAIS avatars, bots compris — marchent l'un vers l'autre ;
   petites étiquettes « #1 pseudo » / « #2 pseudo » (couronne sur le 1er, « YOU » si c'est toi).
3. Élan : le bras droit monte et s'arme derrière l'épaule, le buste se tord ; la caméra se rapproche des mains.
4. LE CHECK (2,0 s après le début) : les deux paumes se touchent EXACTEMENT (IK sur les vrais rigs), ralenti x0,25
   autour du contact, flash blanc, boule de lumière, anneau doré dans le plan des mains, étincelles, éclair de lumière,
   petit tremblement, son du claquement (fait maison). Les mains rebondissent.
5. Réaction : le 1er fait un petit saut et des poings levés ; le 2e rigole et montre le 1er du doigt (égalité : les
   deux font la fête). Ils se tournent vers la caméra : 1er mains sur les hanches, 2e poing levé. Confettis.
6. Les étiquettes deviennent des CARTES de stats au-dessus des têtes : KILLS, DEATHS, BEST STREAK (chiffres qui
   défilent). À droite : « LEADERBOARD » = le reste de la partie (place, pseudo, kills, morts ; ta ligne en doré ; 8
   lignes au plus, la tienne toujours dedans). Bande du haut : « MATCH OVER | GRIDLOCK | TIE-BREAK: ... ». Bande du
   bas : « You finished #3 », « +35 COINS +120 XP », « LEVEL UP / LEVEL 14 » (mêmes textes que l'ancien écran).
7. Bouton SKIP (souris, doigt, manette) : vote ; « SKIP 1/3 » quand plusieurs joueurs regardent ; seul avec des bots =
   la scène s'arrête tout de suite. Sinon elle finit seule : fondu au noir, retour au lobby (partie_auto), le noir
   s'ouvre sur le lobby.
Les bots ne sont jamais présentés comme des bots. Les joueurs restés au lobby (pas EnArene) ne voient rien.

## Fichiers livrés (dossier `docs/fin_de_partie/cinematique/`) et installation (ORDRE EXACT)
| # | Fichier | Où dans Studio | Type | Chemin conseillé dans src/ |
|---|---|---|---|---|
| 1 | `Choregraphie.lua` | ReplicatedStorage.**CinematiqueChoregraphie** | ModuleScript | src/ReplicatedStorage/CinematiqueChoregraphie.lua |
| 2 | `CinematiqueFinServeur.lua` | ServerScriptService.**CinematiqueFinServeur** | ModuleScript | src/ServerScriptService/CinematiqueFinServeur.lua |
| 3 | `CinematiqueLieu.lua` | ServerScriptService.CinematiqueFinServeur.**CinematiqueLieu** (enfant du n°2) | ModuleScript | src/ServerScriptService/CinematiqueFinServeur/CinematiqueLieu.lua |
| 4 | `CinematiqueFinDemarrage.server.lua` | ServerScriptService.**CinematiqueFinDemarrage** | Script | src/ServerScriptService/CinematiqueFinDemarrage.server.lua |
| 5 | `CinematiqueFinClient.client.lua` | StarterPlayer.StarterPlayerScripts.**CinematiqueFinClient** | LocalScript | src/StarterPlayerScripts/CinematiqueFinClient.client.lua |
| 6 | `Ecran.lua` | StarterPlayerScripts.CinematiqueFinClient.**Ecran** (enfant du n°5) | ModuleScript | src/StarterPlayerScripts/CinematiqueFinClient/Ecran.lua |
| 7 | `Effets.lua` | StarterPlayerScripts.CinematiqueFinClient.**Effets** (enfant du n°5) | ModuleScript | src/StarterPlayerScripts/CinematiqueFinClient/Effets.lua |
| 8 | `PATCH.md` | ArenaJeu (StarterPlayerScripts.« ClientJeu ») : 1 changement (RE.Fin) | patch | — |
| 9 | `sons/FIN_Elan.wav`, `FIN_Check.wav`, `FIN_Cartes.wav`, `FIN_Pop.wav` | à ENVOYER (Open Cloud / Asset Manager) puis IDs dans `Effets.IDS` | sons | audio/fin_de_partie/ (+ `sons/cinematique_sons.py`) |
| 10 | `TEXTES.md` | 2 textes neufs (SKIP, SKIP {#1}/{#2}) pour l'agent traductions | — | — |

Remotes : rien à créer à la main. Le module serveur crée `ReplicatedStorage.CinematiqueFin` (Folder) > `Evenement`
(RemoteEvent) + `Acteurs` (Folder), et l'attribut `ReplicatedStorage.CinematiqueFinActive = true`.
À installer EN MÊME TEMPS que PartieAuto (c'est lui qui appelle `jouer` / `attendreFin`) : sans PartieAuto, rien ne
lance la cinématique et le patch d'ArenaJeu montre l'ancien écran de fin 1,5 s plus tard (pas cassé, juste en retard).
Sons : tant que `Effets.IDS` vaut 0, des sons DÉJÀ dans le jeu jouent à la place (niveauWhoosh, niveauImpact,
niveauFanfare, niveauPop) ; mesures : FIN_Elan 0,55 s sommet 0,376 s ; FIN_Check 1,6 s choc 0,000 ; FIN_Cartes 1,1 s ;
FIN_Pop 0,12 s (crêtes -6 / -1 / -4 / -8 dBFS). Upload = action publique : laissé au pilote.

## Interface avec partie_auto (INTERFACE_FIN.md respectée)
- `CinematiqueFinServeur.jouer(infos) -> duree` : prépare (≤ 2,5 s, ~0,1 s en général), envoie la scène, rend la durée
  restante exacte (~8,0 s). 0 = rien à jouer (aucun joueur EnArene, pas de lieu libre) -> l'ancien écran s'affiche.
- `CinematiqueFinServeur.attendreFin(duree)` : rend la main à la fin de la scène (fondu compris), ou 0,35 s après que
  tous les spectateurs ont passé, au plus tard `duree + 4 s` ; range ses copies 3 s après. Garde-fou interne si
  attendreFin n'est pas appelé.
- Lit : `infos.carte` (Folder, ou idCarte / nomCarte), `classement` (place, nom, estBot, joueur, userId, bot,
  modeleBase, kills, morts, meilleureSerie), `personnages`, `egalite` ("morts" / "premier"), `nomCarte`. Ne détruit
  rien de ce qui n'est pas à lui ; ne touche pas au gameplay.

## Comment c'est fait
- **Lieu** (`CinematiqueLieu`) : algorithme 100 % géométrique sur les pièces de la map (boîtes orientées, coins,
  boules ; les MeshParts visuelles des maps Blender comptent comme obstacles de vue, les boîtes de collision comme
  sol/murs ; murs invisibles et jump pads exclus). Grille de 6 studs x 8 orientations : sol plat (r 5,5, ±0,35),
  volume des acteurs vide (12 x 9 x 4,8), couloir caméra vide (8 à 15 studs), puis score (recul caméra, profondeur du
  fond, centre de la map derrière eux, près du centre, ciel ouvert, au sol). Calculé une fois par map au démarrage du
  serveur (tâche de fond, 1,3 à 2 s par map) ; à la fin, un des 3 meilleurs (≥ 92 % du meilleur, à 25 studs les uns
  des autres : un peu de variété) est revérifié par le moteur (GetPartBoundsInBox : barils, objets du match), sinon
  le suivant.
- **Acteurs** : copie propre des deux premiers (perso vivant cloné ; mort / figé par un finisher / parti : avatar
  refait depuis sa HumanoidDescription ou son userId ; bot : son modèle propre `modeleBase`) ; sans arme, script,
  ForceField, barre de vie, bulles, effets ; racine ancrée. Chaque client les copie EN LOCAL.
- **Chorégraphie** (`CinematiqueChoregraphie`, calcul pur, même résultat chez tous, horloge serveur) : poses écrites
  dans `AnimationConstraint.Transform` en `RunService.PreSimulation` (recommandation « Avatar Joint Upgrade » ; Motor6D
  aussi géré). IK à 2 os EXACTE sur le vrai rig (pivots lus dans les attachments) ; les positions des deux persos sont
  calculées pour que chacun atteigne le point de contact le coude plié à ~45° (93 % de l'allonge), quelle que soit leur
  taille. Marche sans glisser (phase = distance), armé, frappe accélérée (Bézier), rebond, réactions, poses finales en
  IK (mains sur les hanches). Contrôle de sécurité : si le moteur ne suit pas les Transform (main à > 0,35 stud de la
  pose prévue 8 images de suite), le client passe en mode « pièces ancrées placées directement » (BulkMoveTo).
- **Caméra** : `BindToRenderStep` priorité Last + 20 (après ArenaJeu et le couteau), clés en repère du lieu (raccourcies
  si moins de place devant, objectif élargi d'autant), mise au point (DepthOfField) sur les acteurs, couleurs un peu
  plus vives (ColorCorrection) ; souris libre.
- **Ce qui est caché** pendant la scène (et remis après) : tous les persos (joueurs, bots, corps), ArenaBots,
  ArenaFinishers, ArenaEffetsLocaux, armes figées (« ArmeFigee »), l'arme en main (enfants de la caméra), effets des
  skins accrochés au terrain, barres de vie / noms, bulles de chat ; tous les ScreenGui sauf CinematiqueFin,
  ArenaTransition, BarrePasseZoneSure, ChargementLangue, ArenaAdminPanneau, ArenaAdminAnnonce.

## Vérifications faites (Studio en mode Edit, lecture seule : rien n'a été écrit dans la place)
Les 6 maps du vote (liste prise dans ArenaServer `CARTES` + ServerStorage) ont été rebâties HORS du jeu (dossiers non
parentés) avec le code même d'ArenaServer (outilsCarte, matériaux, CARTES), puis le module de lieu a tourné dessus.

### Lieux retenus par map (les 3 entre lesquels le jeu tire au sort ; coordonnées par rapport à l'origine de la map)
| Map | Lieux valides | Lieu (x, y, z) / orientation | Recul caméra | Caméra dans un décor | Points des acteurs cachés | Sol |
|---|---|---|---|---|---|---|
| TOYBOX | 694 | (2,0,-10) 0° ; (2,0,20) 180° ; (32,0,-10) -90° | 15 | 0 / 65 images | 0 / 910 | ok (0,00) |
| PORT CARGO | 726 | (4,0,-8) -45° ; (-32,0,-2) 90° ; (-2,0,34) 180° | 15 | 0 | 0 / 910 | ok |
| GRIDLOCK | 386 | (-14,0,-14) 45° ; (16,0,-14) -45° ; (-14,0,16) 135° | 15 | 0 | 0 / 910 | ok |
| SANDBAR | 433 | (-2,0,-26) 0° ; (22,0,-14) -45° ; (-2,0,28) 180° | 15 | 0 | 0 / 910 | ok |
| VERTEX | 644 | (-42,0,0) 90° ; (0,0,-42) 0° ; (42,0,0) -90° | 15 | 0 | 0 / 910 | ok |
| SNOWGLOBE | 615 | (-30,0,-18) 45° ; (30,0,18) -135° ; (-12,0,30) 135° | 15 | 0 | 0 / 910 | ok |
Méthode du contrôle : pour chaque lieu, la scène entière (τ = 0 à 6,4 s par pas de 0,1) avec deux avatars de tailles
différentes ; à chaque image : la caméra est-elle dans une pièce visible ? rayons caméra -> 7 points de chaque acteur
(haut de la tête, tête, torse, deux mains, deux pieds) : un décor coupe-t-il la vue ? sol sous le milieu du lieu.
Résultat : 18 lieux sur 18 parfaits. Recherche : 1,3 à 2,0 s par map (faite au démarrage du serveur, pas à la fin).

### Check, cadrage, code
- Contact : |paume 1 - paume 2| = 0,0000 stud au moment du check (lieux et orientations quelconques, avatars 1,00 et
  1,12 x), paumes face à face (normales -1,000) ; coude ~45° ; torses jamais à moins de 3,56 studs ; poignet au contact
  = rotation de l'avant-bras ~95° + extension ~55° (geste naturel d'un high five) ; épaule jusqu'à 155° à l'armé.
- Cadrage (16:9) : fin de scène 1er à x 0,29, 2e à x 0,59 de l'écran, têtes à y 0,29-0,34 (place des cartes
  au-dessus), pieds à 0,87, moitié droite libre pour le classement ; 4:3 dans l'écran aussi ; gros plan du check :
  contact au centre (0,50 ; 0,44).
- Durées : scène 7,18 s réelles (contact à 2,005 s) + 0,35 s d'avance + 0,45 s de fondu = ~8,0 s (+ préparation).
- Les 7 fichiers Luau compilent (loadstring) ; Ecran construit et animé hors du jeu (130 objets, classement 8 lignes avec
  ta ligne gardée, « SKIP 1/2 ») ; Effets construit hors du jeu ; fonctions du serveur testées hors du jeu : copie
  propre d'un bot (ForceField, GUI, scripts enlevés, racine ancrée, rig valide), avatar refait depuis un userId (0,5 s),
  avatar par défaut, choix du lieu sur GRIDLOCK et PORT CARGO.
- PAS testé (interdit à ce chantier : pas de Play) : le rendu réel, le réseau, le son, le suivi des Transform par le
  moteur sur une racine ancrée (d'où le contrôle de sécurité plus haut). -> plan de test ci-dessous.

## Plan de test en Play (pilote)
Préparer : installer (tableau), appliquer PATCH.md, PartieAuto installé. Raccourcir une partie : panneau admin (F2),
onglet MATCH, « FINIR LE MATCH » (fin normale : scores et récompenses donnés). Regarder la sortie : `[CinematiqueFin] <map> : N lieux possibles`
pour les 6 maps ~15-25 s après le lancement.
1. **Cas normal, chaque map** (sélection admin des maps : TOYBOX, PORT CARGO, GRIDLOCK, SANDBAR, VERTEX, SNOWGLOBE) :
   jouer, finir. Voir : noir court, scène sur la map du match, aucun mur entre la caméra et les deux persos, aucun
   perso/corps/arme/effet du match visible, HUD caché ; les deux marchent, check au contact EXACT (les paumes se
   touchent, ni trou ni main dans la main), flash + anneau + étincelles + son, réactions, cartes de stats au-dessus des
   têtes (bons chiffres : KILLS / DEATHS / BEST STREAK du match), classement des autres à droite, tes gains en bas ;
   fondu ; lobby. Refaire 2-3 fois la même map : le lieu peut changer (3 lieux tirés au sort).
2. **Tu gagnes / tu es 2e / tu es 5e** : carte « YOU » sur toi si tu es dans les deux premiers, sinon ta ligne dorée
   dans le classement ; « You finished #N » et les pièces en bas ; ancien écran de fin JAMAIS affiché.
3. **Égalité en tête** (2 joueurs au même nombre de kills, ou admin) : bande du haut « TIE-BREAK: FEWER DEATHS » ou
   « REACHED IT FIRST », les deux font la fête (poings levés, mains sur les hanches).
4. **Mort à la fin** (se faire tuer juste avant la fin, finisher Ragdoll ou autre) : un perso DEBOUT et propre dans la
   scène (avatar refait), le corps du match caché.
5. **Un des deux premiers parti** (2 clients de test : le 2e quitte avant la fin) : son avatar est quand même là (refait
   depuis son userId), ses stats aussi.
6. **Joueur seul** (bots enlevés par l'admin, ou classé contre un adversaire parti) : 1 combattant -> scène solo (il
   avance, lève le poing avec l'éclat au même moment, mains sur les hanches), pas de classement à droite.
7. **SKIP** : seul avec des bots -> clic = fin immédiate (fondu 0,3 s, lobby). À 2 clients : « SKIP 1/2 » chez les deux,
   la scène continue jusqu'au 2e clic (ou la fin).
8. **Mobile / manette** (émulateur de Studio) : joystick caché pendant la scène et revenu au lobby ; bouton SKIP
   touchable / sélectionné à la manette ; cartes lisibles (plus petites mais dans l'écran).
9. **Après** : au lobby, HUD / barre du passe / menus / bulles de chat revenus, souris normale, champ de vision normal,
   rien qui traîne dans le Workspace (dossier CinematiqueFinScene disparu, ReplicatedStorage.CinematiqueFin.Acteurs
   vide 3 s après). Match suivant : tout marche (les armes, le HUD, la caméra FPS).
10. **Joueur arrivé pendant le match / resté au lobby** : il ne voit pas la scène, rien ne change pour lui.
Si les acteurs restent en « T » au lieu de bouger : regarder la sortie (« articulations non suivies » = le mode de
secours s'est enclenché, la scène doit quand même jouer).

## Risques connus
- Rendu non vu en vrai (pas de Play pour ce chantier) : réglages d'image (FOV, tailles des cartes) à ajuster à l'œil.
- Avatars très particuliers (Rthro géants, bundles aux mains énormes) : le contact est calculé sur les vraies tailles, mais
  une main en maillage spécial peut avoir sa paume ailleurs que la face intérieure de la pièce « RightHand ».
- Vêtements superposés (layered clothing) gardés sur les copies (avatar fidèle) : rien de connu, à vérifier en Play.
- Si un autre script force la caméra APRÈS Last + 20 ou rallume un ScreenGui à chaque image, il gagne (aucun connu).
- Sons de secours (en attendant l'envoi des 4 WAV) : moins bien calés sur le geste.
- Le patch d'ArenaJeu retarde l'ancien écran de 1,5 s si le module est installé mais que PartieAuto ne l'appelle pas.

## Choix faits (et pourquoi)
- « POV des deux premiers » = une caméra qui les cadre tous les deux, la même pour TOUS les joueurs de la partie.
- Lieu par algorithme (pas de points posés à la main) : marche pour toute map future, sans rien régler ; vérifié ici
  sur les 6 maps du vote.
- Copies locales des avatars plutôt que les vrais persos : rien du gameplay n'est touché, pas de physique ni de réseau
  pendant la scène, un mort / un absent / un bot passent par le même chemin.
- Animation 100 % procédurale (pas d'asset d'animation) : le contact exact ne peut venir que d'une IK calculée sur
  chaque rig ; aucun emprunt.
- Ancien écran de fin remplacé (pas affiché en plus) : ses infos utiles (place, pièces, XP, série, niveau) sont dans la
  bande du bas, avec ses textes déjà traduits.
- SKIP = vote (la scène est commune à tous ; seul avec des bots, c'est immédiat).
- Le 1er à gauche de l'écran, le classement des autres à droite (lecture gauche -> droite : le gagnant d'abord).

## Reste à faire (pilote)
1. Installer (tableau) + PATCH.md ; Play selon le plan ; ajuster à l'œil si besoin (`Choregraphie.lua` : table
   `CAM_DUO`, `T` ; `Ecran.lua` : tailles ; `Effets.lua` : effets).
2. Envoyer les 4 WAV (`sons/`) et mettre leurs IDs dans `Effets.IDS`.
3. TEXTES.md -> agent traductions (2 textes).
4. Ctrl+S / publier (décision du user).
