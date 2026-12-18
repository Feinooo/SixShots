# COMPTE RENDU — PARTIE AUTOMATIQUE + BOTS AU LOBBY (agent partie_auto, 2026-12-18)

Demande du user : « J'aimerais aussi que, quand on est au lobby, il y ait aussi les bots qui spawn avec moi dans le
lobby. Puis je veux aussi que la game se lance toute seule, avec le choix de la map. »

Rien n'a été écrit dans `src/`, dans Studio (lecture seule, mode Edit seulement) ni dans git.

## 1. Livré (dossier `docs/fin_de_partie/partie_auto/`)
| Fichier | Quoi |
|---|---|
| `PartieAuto.lua` | **ModuleScript serveur** (nouveau) : partie automatique, bots du lobby, appel de la cinématique de fin |
| `ClientLobby_PartieAuto.lua` | **ModuleScript client** (nouveau) : compte à rebours, gros 5-4-3-2-1, « joueur occupé » |
| `PATCH.md` | 26 patchs courts (ancres exactes vérifiées, voir §2) |
| `TEXTES.md` | 8 nouveaux textes anglais (+ suggestions FR) pour l'agent traductions |
| `INTERFACE_FIN.md` | interface avec la cinématique de fin (lu par l'agent cinematique, déjà aligné avec son module) |
| `JOURNAL.md`, `CONTRAT.md` | journal, copie de la demande |

## 2. Installation (dans cet ordre)
1. **ServerScriptService** > nouveau **ModuleScript** nommé **`PartieAuto`** = contenu de `PartieAuto.lua`
   (Rojo : `src/ServerScriptService/PartieAuto.lua`).
2. **StarterPlayer.StarterPlayerScripts.ClientLobby** (le LocalScript) > nouveau **ModuleScript** ENFANT nommé
   **`PartieAuto`** = contenu de `ClientLobby_PartieAuto.lua` (Rojo : `src/StarterPlayerScripts/ClientLobby/PartieAuto.lua`).
3. `PATCH.md` dans l'ordre : **A1..A14** (ArenaServer = ServerScriptService.« Script »), **H1..H4** (ClientLobby/Hud),
   **Z1** (ClientLobby/Zones), **M1..M2** (ArenaMenu = « ClientMenu »), **C1** (ClientLobby.client : ORDRE),
   **G1** (ClientLobby/Glisse, recommandé), **B1..B3** (ChatBots / ClientChatBots, facultatif).
   - Vérification faite : les 26 ancres appliquées à une copie de la copie de travail actuelle (avec le Requiem et la
     caméra du lobby) : chacune trouvée **exactement 1 fois** ; fichiers patchés : blocs `function/if/do … end` et
     parenthèses équilibrés. A1..A14 ne touchent pas aux morceaux Requiem d'ArenaServer (SKINS, construireArmeMesh).
   - **Aucune nouvelle locale** au niveau haut d'ArenaServer (limite des 200) : `LOBBY.PA = (function() … end)()` comme
     `LOBBY.P` ; A14 passe une table, sans locale.
   - Les patchs `kills` (autre agent) touchent surMort / la réapparition : A2 (ligne `sk.serie = tueur.serie`) et A12
     (délai de réapparition après la mort) sont dans ces coins-là. Si leur patch a déjà changé ces lignes, garder les 2
     idées : `sk.meilleure = math.max(sk.meilleure or 0, tueur.serie)` après la série, et « pas de réapparition si
     `manche.etat == "Fin"` et EnArene » dans le `task.delay(CONFIG.REAPPARITION, …)` du joueur.
4. Rien à créer à la main : le module crée `ArenaRemotes.PartieAuto` (RemoteEvent), `workspace.LobbyBots` (Folder), les
   groupes de collision `LobbyBots` / `LobbyJoueurs`, les attributs. La cinématique (`CinematiqueFinServeur`, autre agent)
   est trouvée toute seule si elle est installée ; sinon l'écran de fin actuel (10 s), comme avant.
5. Couper la partie automatique sans rien désinstaller : `PartieAuto.REGLAGES.ACTIF = false` (retour exact à PLAY + vote,
   sans bots au lobby). Bots au lobby seuls : `BOTS_LOBBY = false`.

## 3. Le déroulé (serveur normal ; le serveur de duel classé garde l'ancien)
`Attente` (≤ 1 s, le temps qu'un joueur soit **vraiment chargé** : `Player.Presence == Connected` + un perso)
→ **`Vote` = 45 s au lobby** : compte à rebours + vote de la map pour TOUT le monde (cartes avec images de l'ArenaMenu),
bots qui se promènent → **départ automatique** de tout le monde (joueurs + bots) sur la map gagnante → `Match` 4 min
(inchangé) → `Fin` : **cinématique de fin** (autre agent) puis retour au lobby → on recommence.
Cycle ≈ 45 s + 4 min + ~8-10 s.

### Choix et pourquoi
- **45 s au lobby** : ouvrir une caisse (~8 s d'animation) + marcher jusqu'aux caisses / à la boutique (~5-8 s) + voter,
  sans ennui. Raccourci : **PLAY NOW** (le gros bouton vert) = « je suis prêt » ; quand TOUS les joueurs présents l'ont
  pressé, départ dans **5 s** (joueur seul : un clic et c'est parti en 5 s). Pas d'« annuler » : le départ est
  automatique, après PLAY NOW le bouton devient **READY** grisé.
- **Les 5 dernières secondes** : gros « MATCH STARTS IN 5..1 » au centre (avec le tic de la roulette), sauf pour un
  joueur occupé. Avant : pilule « Next match in 0:32 » en haut (cachée quand le panneau du vote est à l'écran, qui a
  déjà son chrono) + la même ligne au-dessus du bouton PLAY + l'écran du portail (« NEXT MATCH », « Vote for the map! »).
- **Joueur dans un menu au départ** :
  - inventaire, boutique (sans achat en cours), vitrine, passe : il part ; les panneaux se ferment comme avant quand
    `Pret` passe à vrai (rien ne se perd : ces menus n'ont rien « en cours ») ;
  - **occupé** = caisse en cours d'ouverture, fenêtre « Are you sure? » d'un achat en pièces, choix du 1er Sheriff :
    il n'est **pas** arraché (le client le signale au serveur) : il **rejoint le match tout seul dès qu'il a fini**
    (s'il reste ≥ 20 s de match), sinon il reste au lobby et part au match suivant. Son bot est réservé (un bot de
    moins au départ). Il voit « Match started! You'll join when you're done. ».
  - Achat Robux (fenêtre Roblox) : non détecté comme « occupé » (fenêtre du moteur), mais sans risque : l'achat est
    traité par le serveur (ProcessReceipt) même si le joueur vient de partir dans le match.
- **Tout le monde occupé à la fin du compte à rebours** : départ **retenu** (« Waiting for players... » ; pour
  l'occupé : « The match starts when you're done! ») ; dès que quelqu'un est libre : 3 s puis départ ; occupés depuis
  20 s : départ quand même (ils suivent dès qu'ils ont fini).
- **Absent** (rien touché ni marché depuis 90 s) : pas envoyé (pas de match de bots seuls pour un AFK, pas d'aller-retour
  AFK lobby ↔ match). Tout le monde absent : départ retenu jusqu'au retour de quelqu'un. L'AFK du match (30 s → lobby)
  est inchangé, mais plus pendant la fin (cinématique).
- **Joueur qui arrive pendant une partie** : il apparaît au lobby comme aujourd'hui ; **JOIN MATCH** et le **portail
  PLAY** (ouvert pendant le match) le font entrer tout de suite. Sinon il part au match suivant avec tout le monde.
- **Bouton PLAY** (partie auto) : compte à rebours → **PLAY NOW** (vert) puis **READY** (gris) ; écran de fin / attente →
  READY (« Next match starts soon... ») ; match en cours → **JOIN MATCH** (inchangé). **Portail PLAY** : ouvert pendant le
  match (inchangé), fermé au lobby avec « Vote for the map! The portal opens when the match starts. ». Plus aucun
  « PRESS PLAY » ni « CANCEL » en partie auto. **Anti-AFK du lobby** : le seul anti-AFK est celui du match (inchangé) ; au
  lobby il n'y a que la règle « absent = pas envoyé ».
- **Plusieurs vrais joueurs** : tout le monde vote, le départ attend que chacun soit chargé (Presence) ; chacun peut
  PLAY NOW (départ en 5 s quand tous l'ont fait). Bots du lobby = `REMPLIR_AVEC_BOTS (8) − nombre de joueurs` (comme au
  match).
- **Admin / testeurs** : la map choisie (rangée admin du vote, panneau F2, MODE_TESTEUR qui ouvre ce choix à tous)
  lance le départ après 2 s de lobby au moins ; « START NOW » (F2) pendant l'attente = départ sans vote ; « map suivante »
  = prochaine map imposée (inchangé) ; END MATCH passe par la même fin (cinématique comprise).
- **Classé** : sur le serveur de duel, `PartieAuto` est éteint (attribut faux) : l'ancien déroulé, sans bots, intact.
  La file du classé n'est pas touchée (un joueur en file joue les matchs normaux en attendant, comme avant).
- **Podium du lobby** : il ne montre plus que les vrais joueurs (filtre `PA.sansBots`) — sinon on verrait le même bot
  deux fois (statue sur le podium + le même qui se promène). Si aucun vrai joueur n'a tué : le podium garde l'affichage
  précédent (même comportement qu'aujourd'hui sans kills).

## 4. Les bots au lobby
- Ce sont **les mêmes bots** que ceux du match : une liste d'identités (pseudo + avatar) gardée d'un match à l'autre ;
  au départ ils disparaissent du lobby et `demarrerMatch` reprend ces identités dans l'ordre (patch A7) ; à la fin ils
  réapparaissent au lobby **avec les joueurs** (autour des apparitions, puis s'en vont marcher). Apparence = celle du
  match (même modèle construit par `creerIdentiteBot`) ; **skin de base** retiré au sort à chaque match (comme avant :
  jamais de skin de caisse, Hollyquill, Wyrmfire, couleur). Un joueur arrive : le bot le plus loin des joueurs s'en va en
  fondu (et ne reviendra pas : un bot de moins au match) ; un joueur part : un nouveau bot arrive.
- **Marche naturelle** : PathfindingService (pas de saut, pas d'escalade), vitesse 8-11 (plus lents qu'un joueur), arrêt
  2-7 s sur un des **245 points libres** du lobby (calculés au démarrage : couronne 13-46 studs autour du centre, sol plat,
  place libre, loin des murs) en regardant un joueur proche (petit coucou 30 % du temps) ou la chose la plus proche
  (caisses, fontaine, tableaux, portail...). Deux bots ne s'arrêtent pas à moins de 9 studs l'un de l'autre, ni à moins de
  6 d'un joueur. Bloqué 2,5 s → nouveau chemin ; 3 fois → téléporté sur un point libre ; sorti du lobby → ramené.
- **Ne gênent pas** : groupes de collision `LobbyBots` (ne touchent ni les joueurs du lobby ni les autres bots ; tout le
  reste comme « Default ») ; zones interdites à l'arrêt : ronds (inventaire, caisses, passe, boutique), portails PLAY /
  RANKED, boutique, socles, podium ; zones interdites même au passage : **fontaine, vitrines**, podium, sapin, portails.
  Ils ralentissent / s'écartent si un joueur est juste devant eux. Les rayons de la glissade les ignorent (G1).
- **Fluide PC + mobile** : 7 bots max (1 joueur), serveur seul propriétaire de leur physique, un tick de 0,2 s pour tous,
  chemins calculés seulement à chaque départ (toutes les ~5-10 s par bot), modèles en streaming « Atomic » ; pas
  d'arrivée / départ de bot dans les 6 dernières secondes avant le départ.
- **Ce sont des bots** : jamais dans les classements (rien n'est sauvegardé pour eux), pas de titre VIP (TitreVIP ne
  regarde que les joueurs), pas sur le podium ; ils répondent à « hi » / « gg » dans le chat si B1..B3 sont posés.

## 5. Données de fin pour la cinématique (détail : `INTERFACE_FIN.md`)
Appel (patch A11) : `finirMatch()` → `LOBBY.PA.finDeMatch(manche)` → `CinematiqueFinServeur.jouer(infos)` → `duree` →
attribut `Fin` = maintenant + duree → `CinematiqueFinServeur.attendreFin(duree)` (garde-fou duree + 5 s) → `retourMenu()`.
Sans module de cinématique, ou `duree = 0` : `task.wait(CONFIG.DUREE_FIN)` comme avant.
`infos` : `carte` (Folder `workspace.ArenaCartes.<id>`), `nomCarte`, `idCarte`, `origine`, `demi`, `spawns`,
`classement` trié (place, cle, nom, estBot, joueur, userId, bot, modeleBase, kills, morts, **meilleureSerie** (nouveau, A2),
serieEnCours), `personnages` (nom → Model encore dans le monde), `egalite`, `duel`.
Pendant « Fin » : personne n'est renvoyé au lobby (réapparition après la mort, Espace, AFK, bouton LOBBY, PLAY : tous
neutralisés, A3/A4/A5/A12) ; les persos restent jusqu'à `retourMenu()`. Le module de l'agent cinematique
(`cinematique/CinematiqueFinServeur.lua`) lit déjà exactement ces champs.

## 6. Plan de test en Play (Studio)
Repères : `require(game.ServerScriptService.PartieAuto).etat()` (barre de commande, côté serveur) donne actif, état,
bots au lobby, roster, cible, candidats (≈ 245), zones (≈ 43), occupés, différés. Sortie : `[PARTIE AUTO]` en cas d'erreur.
1. **Démarrage solo** : on apparaît au lobby, 7 bots arrivent autour de soi puis se dispersent ; pilule / statut
   « Next match in 0:4x », panneau du vote visible sans rien cliquer, écran du portail « NEXT MATCH ». Les bots ne
   restent pas figés, ne s'empilent pas, ne passent pas dans la fontaine ni les vitrines, ne s'arrêtent pas sur les ronds
   ni devant le portail ; on les traverse (pas de blocage), glissade dedans sans « bonk ».
2. **3 cycles de suite sans rien toucher sauf bouger** : à 5 s, le gros 5-4-3-2-1 ; départ sur la map la plus votée avec
   les MÊMES pseudos de bots (comparer le tableau des scores au lobby / match) ; 4 min ; cinématique (ou écran de fin
   10 s) ; retour au lobby, les bots reviennent avec nous ; recommence. Vérifier : pas de doublon de bot, pas de bot
   resté au lobby pendant le match, `roster` = 7 stable.
3. **PLAY NOW** seul : départ 5 s après le clic, bouton READY grisé.
4. **Ouverture de caisse au départ** : lancer une ouverture vers 0:03 → pas de 5-4-3-2-1, pas d'arrachement ; l'ouverture
   finit, la récompense est bien là, puis entrée dans le match ~1 s après (si ≥ 20 s restantes). Même test avec la fenêtre
   « Are you sure? » d'un achat en pièces ouverte (répondre ensuite : l'achat doit marcher), et avec l'inventaire /
   la boutique / la vitrine ouverts (fermés proprement au départ, rien de perdu).
5. **Occupé longtemps** (rester sur la confirmation) : « Waiting for players... » / « The match starts when you're
   done! », puis départ forcé à 20 s ; le joueur rejoint dès qu'il ferme.
6. **AFK** : ne rien toucher pendant un lobby entier + 90 s → pas envoyé, départ retenu (« Waiting for players... »,
   chrono « ... ») ; toucher une touche → départ 3 s après.
7. **Arrivée pendant un match** (2e client ou `Players` > rejoindre plus tard, ou se renvoyer au lobby avec LOBBY) :
   JOIN MATCH et le portail font entrer tout de suite ; sinon départ au match suivant.
8. **2 vrais joueurs** (Test > Clients and Servers, 2 joueurs) : 6 bots au lobby ; les deux votent ; un seul PLAY NOW ne
   raccourcit pas, les deux oui ; l'un ouvre une caisse au départ → l'autre part, le premier suit ; podium du lobby sans
   bots ; 2e cycle OK.
9. **Admin** : F2 > choisir une map pendant le compte à rebours → départ ~2 s après ; START NOW pendant l'attente ;
   END MATCH → même fin (cinématique) puis lobby ; MODE_TESTEUR : un non-admin choisit la map dans le vote → idem.
10. **Mort pendant les dernières secondes** : mourir à ~0:03 du match → pas de réapparition pendant la fin, retour au
    lobby après la cinématique ; Espace / bouton LOBBY sans effet pendant la fin.
11. **Classé** (`ServerStorage` attribut `TestClasse = true` en Studio) : attribut `PartieAuto` faux, pas de bots au
    lobby, déroulé du duel inchangé.

## 7. Risques / à surveiller
- **Studio était en Play pendant ma vérification finale** : les modules n'ont pas pu être compilés dans Studio (règle :
  lecture seule, et pas pendant tes tests) ; vérifié hors Studio : identifiants, blocs, parenthèses, ancres. Si
  `require` échoue, `LOBBY.PA = {}` + un `warn` et le jeu tourne comme avant (rien ne casse).
- Collision : les persos du lobby passent dans le groupe `LobbyJoueurs` (miroir exact de « Default » sauf contre les bots
  du lobby). Un autre script qui testerait `CollisionGroup == "Default"` sur un perso du LOBBY le verrait autrement (aucun
  trouvé). Les persos du match ne sont jamais touchés.
- Pathfinding : si un jour le lobby change de forme, les points sont recalculés au démarrage (marqueurs lus par motif :
  `Rond_*`, `Presentoir_*`, `Marqueur_Fontaine_*`, `Portail_*`, `Socle_*`...). Moins de 6 points libres = pas de bots
  au lobby (sécurité).
- Animations des bots du lobby : celles de l'Animate R15 de base de Roblox (idle 507766666, marche 507777826, salut
  507770239), déjà de la même famille que les bots du match.
- `LobbyPodiumServeur` : son en-tête dit « bots compris » ; c'est maintenant filtré à l'appel (A8). Aucun changement
  dans le module.
- Chiffres réglables en haut de `PartieAuto.lua` (`PA.REGLAGES`) : DUREE_LOBBY 45, DUREE_RACCOURCI 5, ABSENT_APRES 90,
  ATTENTE_OCCUPES_MAX 20, REJOINDRE_FIN_MIN 20, vitesses / pauses / écarts des bots.
- Textes : 8 nouveaux (TEXTES.md) à traduire ; tant qu'ils ne le sont pas, ils s'affichent en anglais.
