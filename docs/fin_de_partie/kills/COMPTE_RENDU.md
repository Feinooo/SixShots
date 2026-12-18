# COMPTE RENDU - décalage au kill en ligne (mission FIN DE PARTIE / kills, 2026-12-18)

Fichiers : `PATCH.md` (6 morceaux, 3 fichiers), `MesureKills.client.lua` + `MesureKillsServeur.server.lua` (mesures
TEMPORAIRES), ce compte rendu, `JOURNAL.md`. Mesure du clip du user : `analyse_clip/COMPTE_RENDU.md` (autre agent).
Aucun nouveau texte affiché (pas de TEXTES.md). Rien n'a été écrit dans `src/` ni dans Studio. Aucune commande git.

## 1. En bref
- **Cause 1 (certaine)** : en ligne, TOUT le retour du kill attend la réponse du serveur. Le client ne montre au tir
  que le touché (croix, son, chiffre). Le son du kill, la croix de kill, le coup d'arme et la touche de kill du skin
  arrivent par RE.Touche ; le finisher, « Eliminated », les pièces, le fil des kills et le classement arrivent par
  RE.Finisher / RE.Kill / RE.KillFeed / l'attribut Scores. Cela fait un aller-retour réseau : 150 à 184 ms à l'écran
  sur le clip, tout dans la même image. Au couteau, il n'y a même pas de retour local du touché.
- **Cause 2 (certaine sur le clip, détail à mesurer)** : cette image du kill est longue (33 à 50 ms au lieu de 17) parce
  que tout tombe dedans. Le coup de caméra du kill tombe aussi sur cette image longue, d'où l'à-coup. Ce qu'elle
  contient de superflu (certain) : la remise à jour des ~45 cartes du LOADOUT caché, à chaque attribut qui change
  (3 à 6 par kill), avec les traductions de leurs textes. Ce qu'elle contient de lourd (probable, à chiffrer) :
  - le finisher, construit pièce par pièce, avec un Highlight ;
  - de nouveaux CanvasGroup (ligne du fil des kills, ligne « Eliminated ») ;
  - les traductions des nouveaux textes.
- **Cause 3 (quasi certaine, hors clip)** : quand la victime est un JOUEUR, surMort (finisher, Eliminated, pièces, fil)
  ne part qu'à `Humanoid.Died`. Côté serveur, Died arrive après le ping de la victime, plus encore si son jeu rame. Au-delà
  de 1 s, le finisher est même sauté. Les 6 victimes du clip sont des bots, donc ce retard n'y apparaît pas.
- **Le patch** :
  - **côté tireur**, le kill est joué au moment du coup quand l'écran SAIT que le coup tue (son du kill selon la série,
    croix de kill, coup d'arme, touche de kill du skin ; au couteau aussi : croix, morsure de la lame, son, chiffre) ;
  - **côté serveur**, le coup qui tue lance surMort tout de suite, sans attendre Died ;
  - **dans ClientMenu**, le LOADOUT caché n'est plus refait à chaque kill.

  Rien n'est retardé. Le serveur reste seul juge du score, des pièces, de « Eliminated », du fil et du finisher.

## 2. La chaîne d'un tir qui tue (avant le patch)

| # | Où | Ce qui se passe | Attend quoi |
|---|---|---|---|
| 1 | ClientJeu `tirer()` (~5031-5037) | `testerTir` décide du touché sur NOTRE écran, `RE.Tir:FireServer`, puis `afficherToucheLocal` : croix NON kill + son de touché + chiffre | rien (image du clic) |
| 2 | Script, `R.Tir` (~4612-4659) | contrôles (cadence, balles), `verifierTir` (hitbox remontées dans le temps, murs), puis `infliger` | 1/2 aller-retour du tireur + l'image serveur |
| 3 | Script, `infliger` (~3744-3765) | `Health = 0`, `R.Touche:FireClient(tireur, tete, tue=true, ...)` | rien |
| 4 | Serveur | **`hum.Died` -> `surMort`** (branché en ~3739, seul déclencheur) | bot : l'étape suivante du Humanoid ; JOUEUR : son client doit recevoir PV=0, passer « Dead » et le renvoyer (**+ 1 aller-retour de la victime**) |
| 5 | Script, `surMort` (~4886-4994) | `lancerFinisher` (ancre le corps + `R.Finisher:FireAllClients`), scores, attributs (Serie, KillStreakPersistant, KillsArmes), `recompenserKill` -> `Economie.donnerXp` -> `publier` (~14 attributs + JSON « Lobby »), `R.Kill`, soin +20, `R.KillFeed:FireAllClients`, `R.Mort` (victime), `publierScores` (attribut Scores) | rien (pas de yield : `sauvegarderAsync` fait un task.spawn) |
| 6 | ClientJeu `RE.Touche` -> `S.reactionTouche` (~6519) | croix de kill, `jouerSonKill` (série, Hollyquill / Wyrmfire / Requiem / RGX), `animsSkins.kill`, killPunch / recul | **1 aller-retour du tireur** |
| 7 | Finishers `lancerFinisher` (~1572) | finisher du skin (Hollyquill, Rare, Epic_*, Wyrmfire, Requiem, Eau, RGX, Gaia, Ragdoll, Couteau...) | idem 6 (+ étape 4) |
| 8 | ClientJeu `RE.Kill` (~6563) | « Eliminated NOM » + pièces qui jaillissent (`gainPieces` -> réserve) | idem 6 (+ étape 4) |
| 9 | ClientJeu `RE.KillFeed` (~6571), `lireScores` (~4182) | ligne du fil (nouveau CanvasGroup), classement | idem 6 (+ étape 4) |
| 10 | Attributs du joueur | ClientMenu (~2085) : `majProfil` + **`majSkins` (LOADOUT caché)** à chaque attribut ; BarrePasse (XP) ; ClientLobby (JSON « Lobby » -> ~14 abonnés, presque tous gardés « si ouvert ») ; ClientTraduction sur chaque texte changé | idem 6 |
| 11 | Couteau : ClientJeu `envoyer(trouve)` (~5245) | `RE.CouteauTouche:FireServer` et **rien à l'écran** ; tout vient de RE.Touche (croix, son, chiffre, gel de la lame, kill) | 1 aller-retour |

Allers-retours : touché = 0 ; kill du tireur = 1 ; finisher / Eliminated / pièces / fil / classement = 1 (victime bot)
ou 1 + celui de la victime (victime joueur). Aucune attente volontaire dans la chaîne. Le seul `task.delay` est la
coupe du finisher du couteau, 0,30 s après RE.Finisher (`ArenaJeu ~6610`) : c'est la synchronisation voulue avec
l'animation, inchangée. Sons préchargés (`ArenaJeu ~766-772`, modules Anims*/Finisher*). Pas de LoadAnimation ni de
WaitForChild dans la chaîne. Depuis 783af81, rien n'a changé dans la chaîne serveur (`infliger` / `surMort` / `R.Kill`).
Côté client, les ajouts (finishers Rare/Epic/Requiem, abonnés du lobby v5, traductions, musique) alourdissent
l'image du kill mais n'ajoutent aucune attente.

## 3. Causes classées, avec preuves

### 3.1 CERTAINE - le retour du kill attend un aller-retour serveur
- `ArenaJeu ~6508-6531` : `afficherToucheLocal` appelle `hitmarker(tete, false)` (jamais « kill »). Le kill n'est joué
  que dans `S.reactionTouche`, appelé par `RE.Touche.OnClientEvent` (~6552).
- `ArenaJeu ~5245-5250` : au couteau, `envoyer` ne fait que `FireServer`. Aucun retour local.
- Clip du user : son du tir -> son du kill = 129 ms (108-144). Tir -> image du kill = 164 ms (150-184), très régulier.
  Tout le bloc arrive dans une seule image.

### 3.2 CERTAINE (mesurée) / CONTENU PROBABLE - l'image du kill est longue
Le clip montre une image longue à chaque kill (6 sur 6, 33-50 ms). Hors kills, seulement 4,3 % des images sont longues.
- **Superflu certain** : `ArenaMenu ~2085-2091`. Pour « Pieces », « Xp », « Niveau », « XpMax », « KillsTotal »,
  « MeilleureSerie »... la fonction `majSkins` (~1207-1281) refait ~45 cartes du LOADOUT même fermé, soit 3 à 6 fois
  par kill (pièces + XP + kills + meilleure série, + niveau). Les textes « Need N more » changent à chaque gain de
  pièces, et chacun est un texte nouveau pour ClientTraduction : `Traduction.morceau` essaie alors ~186 modèles
  (`Traduction.lua ~193-212`, cache `~256-271`), le jeu du user étant en français.
- **Lourd probable** (à chiffrer avec la mesure du § 5) :
  - finisher : `FinisherHollyquill.demarrer` (~559-700) met le dossier dans workspace PUIS crée un par un Highlight,
    ~40-60 Parts (+ SpecialMesh), 5 ParticleEmitters, lumières et Beams. Les autres finishers font pareil (Epic/Rare :
    GetDescendants + Highlight) ;
  - nouveaux **CanvasGroup** à chaque kill : ligne du fil (`ArenaJeu ~2546`, pour CHAQUE kill du serveur, ce qui peut
    expliquer une partie des 4,3 % d'images longues hors de nos kills) et ligne « Eliminated » (`~2639`). Un
    CanvasGroup est rendu dans une texture à part, donc coûteux à créer ;
  - traduction des nouveaux textes (noms des bots inconnus du cache : tous les modèles sont essayés).
- Le coup d'arme / de caméra du kill (`S.killPunch`, `S.recul`) tombait sur cette image longue (clip § 6) : c'est
  l'« à-coup » perçu.

### 3.3 QUASI CERTAINE pour les victimes JOUEURS (pas visible dans le clip : victimes = bots)
- `ArenaServer ~3739` : `hum.Died:Connect(function() surMort(fiche) end)` est le SEUL déclencheur de surMort. Le
  Humanoid d'un perso de joueur est piloté par le client de ce joueur (doc Roblox : `Died` suit la transition vers
  l'état `Dead`, et l'état appartient au propriétaire réseau). Died arrive donc au serveur après le ping de la victime,
  davantage si son jeu rame ou est en arrière-plan.
- `ArenaServer ~4835` : `if ... os.clock() - att.t > 1 then return end` dans `lancerFinisher`. Si Died arrive plus de
  1 s après le coup, il n'y a PAS de finisher.
- `ArenaServer ~6231-6233` : le commentaire de fin de match le dit (« l'événement Died arrive juste après le coup »),
  et un `task.wait(0.15)` y laisse passer ces morts en retard.
- Les 6 victimes du clip (aiden620, Txss, xMarcox6, Sxfia, OliveKoala, kiwinina00) sont des pseudos de bots, générés
  par `genererPseudo` (`ArenaServer ~5105-5150`). C'est pourquoi tout arrivait d'un bloc.
- À confirmer en Play avec `MesureKillsServeur` (ligne « PV a 0 -> Died », bot contre joueur).

### 3.4 Vérifié, pas une cause
Pas de yield côté serveur dans `infliger` / `surMort`. La charge serveur ne change pas avec le kill : bots pilotés à
chaque Heartbeat, IA toutes les 0,15 s (`~5881-5901`), `publier` à chaque kill (~14 SetAttribute + 3 JSON, petit). À
surveiller avec la ligne « 10 s : moyenne / pire image » de `MesureKillsServeur`.

## 4. Ce que change le patch (détail des morceaux dans PATCH.md)

| Retour (tireur, ping P) | Avant | Après |
|---|---|---|
| Son du kill (selon la série, skins compris), croix de kill, coup d'arme, touche de kill du skin (Sheriff de base, Hollyquill, Uncommon / Rare / Epic, Wyrmfire, Water Gun, Requiem) | 1 aller-retour (150-184 ms à l'écran) | **dans l'image du tir** (`task.defer` : juste après le recul du tir, même image) |
| Couteau : croix, morsure de la lame, son du touché ou du kill, chiffre, coup d'arme | 1 aller-retour | **dans l'image du coup** |
| Petit boost de vitesse du kill au couteau | à la réponse | à la réponse (inchangé : c'est du jeu) |
| Finisher, « Eliminated », pièces, fil des kills, classement | 1 aller-retour (bot) ; 1 + celui de la victime (joueur) | 1 aller-retour dans tous les cas |
| Image du kill | tout dedans + LOADOUT caché refait 3 à 6 fois | sans son / anim / coup d'arme du kill (partis au tir) ni LOADOUT caché |

- **S1** : `Config.degats` = {tete, corps, membre, couteau}. L'écran utilise les vrais dégâts du serveur.
- **S2** : RE.Touche donne le modèle touché (6e valeur côté client), pour relier la réponse au coup déjà joué.
- **S3** : dans `infliger`, `if tue then task.spawn(surMort, cible) end`. Le Died qui suit ne fait plus rien (garde
  `if fiche.mort then return end`). La réapparition du joueur reste branchée sur Died (inchangée).
- **J1 + J2** : `S.killProbable` vaut vrai seulement si :
  - on est en match, hors vitrine ;
  - la cible est vivante, sans ArenaProtection, et son joueur n'est pas « Invincible » ;
  - ses PV moins les dégâts sont <= 0 ;
  - le chrono n'est pas dans son dernier instant (ping + 0,15 s).

  Dans ce cas, le kill est joué tout de suite. `S.confirmerKill` ne le rejoue pas à la réponse. S'il n'y a pas de
  confirmation (attente : max(1 s, 3 x ping + 0,5 s)), la série de sons de kill revient d'un cran. Une confirmation
  tardive la remet, sans rejouer le son. `S.annulerKill` gère le cas « touché, pas tué ». Toutes les nouvelles
  variables sont des champs de `S` : aucun nouveau `local` au niveau 0, ClientJeu en a déjà 255.
- **M1** : `majSkins` seulement si le LOADOUT est ouvert. Il se remet à jour à son ouverture (`ouvrirPanneau`).

**Inchangé** : dégâts, armes, décision du touché (l'écran décide, le serveur vérifie comme avant), collatéraux, barils,
finishers (aucun n'est joué d'avance : ils animent le vrai corps figé par le serveur), pièces, XP, scores, réapparition,
bots, vitrine du lobby, MODE_TESTEUR.

**Fiabilité de la prédiction, cas par cas** :

| Cas | Comportement |
|---|---|
| Protection de réapparition, mode Invincible, fin de chrono | Exclus : pas de prédiction, le kill vient de la réponse comme avant |
| Couteau sur une cible à plus de 50 PV | Prédit « touché », pas kill |
| Collatéral, baril | Jamais prédits : ils arrivent à la réponse |
| Cible tuée par un autre dans le même instant, ou tir refusé par `verifierTir` | Impossible à savoir d'avance. Le son de kill a été joué sans kill, mais rien d'autre ne suit : ni Eliminated, ni pièces, ni fil, ni finisher, et la série revient d'un cran |

Pour le dernier cas : aujourd'hui déjà, un tir refusé montre la croix, le chiffre et le son de touché. Fréquence à
surveiller : avertissements serveur `[Tir] refusé ...` pendant les tests.

**Effets de bord à connaître** :
1. Le soin +20 PV du tueur et l'écran de mort de la victime (RE.Mort) arrivent au moment du kill, et plus au Died de
   la victime. Le compte à rebours de la victime part donc ~son ping plus tôt que sa vraie réapparition (qui reste sur
   Died) : « RESPAWNING... » peut rester affiché ~1 ping de plus.
2. Un joueur dont les PV sont à 0 sur le serveur ne peut plus toucher pendant le délai de son Died. Avant, ses tirs
   arrivés dans ce délai (~son ping) comptaient encore : c'était un « tir posthume » au hasard du ping. C'est la règle
   qu'ont déjà les bots. Si le user tient aux échanges de tirs posthumes, le dire avant de publier.
3. Le son du touché et celui du kill partent dans la même image (comme en Studio sans ping).
4. Le finisher n'est plus sauté pour une victime qui rame (le délai de plus de 1 s disparaît).

## 5. Mesurer en Play (pilote)
1. Installer les 2 scripts TEMPORAIRES (PATCH.md, § MESURES) : `MesureKills` (LocalScript, StarterPlayerScripts) et
   `MesureKillsServeur` (Script, ServerScriptService). En option, l'enveloppe temporaire du finisher (coût en ms par
   finisher).
2. Latence simulée : skill `rbx-network-simulator` (préréglage 4G ~45/55 ms, puis 3G ~150/180 ms).
3. **AVANT le patch** (mesure de référence) : Play avec bots, 5 kills au Sheriff, 3 au couteau, avec 2 skins (base +
   Hollyquill, ou un Epic). Dans la Sortie :
   - `son <id>` : deux sons, le touché à ~+0 ms et le kill à ~+RTT ;
   - `RE.Touche`, `RE.Finisher`, `RE.Kill` à ~+RTT ;
   - lignes `IMAGE LONGUE` près de `RE.Kill`. Rendu CPU / GPU en secondes : un GPU élevé pointe vers les
     CanvasGroup, Highlight ou particules ;
   - côté serveur : `bot : PV a 0 -> Died = ~0-17 ms`.
4. **Victimes joueurs** : Test > Clients et serveurs, 2 joueurs, A tue B. Côté serveur : `B (joueur, ping N) : PV a 0 ->
   Died = X ms` (attendu ~N ms et plus). Côté A : `RE.Finisher` / `RE.Kill` arrivent ~X ms après `RE.Touche`. Côté B :
   `VICTIME : mes PV a 0`, puis `Died local`, puis `RE.Mort`.
5. **APRÈS le patch**, mêmes gestes. Attendu :
   - le son du kill à +0-20 ms après le clic, dans la même image que le son du touché ;
   - `RE.Touche` / `RE.Finisher` / `RE.Kill` toujours à ~+RTT, mais avec une victime joueur `RE.Finisher` n'attend plus
     son Died : même temps que `RE.Touche` ;
   - moins d'`IMAGE LONGUE`, et plus courtes, près de `RE.Kill` ;
   - aucun double son de kill ;
   - série de sons correcte sur 5 kills d'affilée (Hollyquill 1 à 5, Wyrmfire, RGX) ;
   - au couteau : croix et son à +0 ms, et le 2e coup sur une cible à 50 PV joue le kill tout de suite.
6. **MicroProfiler** (skill `rbx-perf-profiling`, Ctrl+F6) : figer sur une image de kill et regarder les étiquettes de
   scripts (`ClientMenu` doit avoir disparu de l'image du kill, `Finishers`, `ClientJeu`, `ClientTraduction`,
   `BarrePasse`, ClientLobby) et le rendu (CanvasGroup, Highlight). Choisir ensuite la suite du § 6 selon le plus gros
   poste.
7. Retirer les 2 scripts et l'éventuelle enveloppe du finisher.

## 6. Si l'image du kill reste longue après le patch (prêt à faire, sans rien retarder)
Ces étapes ne sont pas dans le patch : leur gain doit d'abord être mesuré, et elles touchent les finishers et le HUD,
dont le rendu doit rester identique.
- **Finisher le plus lourd** :
  - construire le dossier d'effets HORS de workspace et le parenter une seule fois à la fin de `demarrer` (ex.
    `FinisherHollyquill ~605-607` : `f.dossier.Parent = ...` déplacé juste avant `return f`, après vérification
    qu'aucune recherche ou rayon n'a besoin du dossier pendant la construction) ;
  - créer une fois par module, au chargement, un Highlight réutilisé (Adornee = victime) au lieu d'un `Instance.new` par
    kill ;
  - même méthode pour Epic / Rare / Wyrmfire / Requiem.
- **Fil des kills et « Eliminated »** : une réserve de lignes CanvasGroup créées au début du match et réutilisées
  (`ArenaJeu ~2546`, `~2639`), au lieu d'un nouveau CanvasGroup par kill. Même rendu.
- **Traduction** : ne pas essayer les ~186 modèles pour un texte d'un seul mot sans espace (pseudos, nombres) dans
  `Traduction.morceau`.
- **Barre de vie de la cible** (clip § 5 : elle reste pleine ~150 ms après « 667 ») et **ligne « Eliminated »** : elles
  pourraient aussi partir au tir, comme le son (même `S.killProbable`). Ce n'est pas fait ici : les pièces gagnées et
  la série viennent du serveur.

## 7. Risques
- **Faux kill rare** (cible tuée par un autre dans le même instant, tir refusé) : le son de kill a été entendu, sans
  rien d'autre. La série de sons est corrigée. À surveiller en test multi-joueurs : avertissements `[Tir] refusé`.
- **surMort lancé depuis `infliger`** : il est maintenant appelé pendant la boucle `pairs(combattants)` de
  `exploserBaril` (~4189). Il ne fait que retirer la victime de la table (permis en Lua pendant un `pairs`). Il n'ajoute
  rien de synchrone : bots et mannequins réapparaissent par `task.delay`, et `finirMatch` part par `task.defer`.
- **Ordre côté victime** : RE.Mort peut maintenant arriver avant son Died local. Le gestionnaire RE.Mort (~6824) ne
  dépend pas du Died local, mais c'est à vérifier à l'œil en Play à 2 joueurs (écran de mort, spectateur, série
  remise à 0).
- **Finishers** : le corps est ancré par le serveur au moment du coup, et non plus au Died. Même suite pour tous les
  clients. À vérifier à l'œil : un kill Hollyquill, un Epic, un Ragdoll de bot, un couteau.
- **M1** : si un autre script montre le LOADOUT sans passer par `ouvrirPanneau`, il ne serait pas à jour. Seule la
  ligne ~1988 le rend visible : vérifié.
