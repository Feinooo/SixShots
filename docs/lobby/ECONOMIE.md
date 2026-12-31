# Économie du lobby (Six Shots / SixShot Revolvers)

2026-12-12, mission LOBBY v2 (première version : 2026-12-11) ; **LOBBY v5 (2026-12-13) : raretés, couleurs à 10
Robux, luck, VIP, section « LOBBY v5 » juste en dessous** ; **mise à jour LOBBY v4 (2026-12-12, nuit) : ménage des
skins, section « LOBBY v4 » plus bas**. Tous les chiffres viennent de
`src/ReplicatedStorage/LobbyCommun.lua` (`C.ECO`, `C.RARETES`, `C.CAISSES`, `C.PASSE`, `C.CONNEXION`,
`C.PRODUITS`, `C.CLASSE`). Changer un chiffre là-bas change le jeu ET l'affichage des menus.

Les calculs de ce document sont refaits par un petit script (lit les deux versions du fichier : celle d'avant, dans
git, et celle d'après). Hypothèses de temps : **cycle = 4,6 min par partie** (4 min de match + vote + chargement), donc
13,04 parties par heure ; **partie typique** = 6 kills dont 2 à la tête, 4e place ; **bonne partie** = 12 kills dont
4 à la tête, 1er.

## 2026-12-31 (demande du user) : COUTEAUX, 4 modèles en caisse et 4 camouflages à 10 R$, à partir du 8 janvier 2027 à 18 h (Paris)

Avant la date, **rien ne change** : les tirages et les chances affichées restent ceux du tableau du 2026-12-23. Date réglable par
sortie : `C.SORTIES` dans `LobbyCommun`. Étude complète, abus et cas limites : `docs/couteaux/ECONOMIE_COUTEAUX.md`.

- **COUTEAUX** (`type = "couteau"`) : QUICKDRAW **RARE**, BIG CATCH **EPIC**, WINGBEAT (`K_Monarch`) **LEGENDARY**, LAST TRAIN **MYTHIC**.
  Revente d'un doublon, SKIN SHOP, échanges et liens : exactement ceux d'un Sheriff de la même rareté.
- **RÈGLE** : la part de chaque rareté ne bouge pas, les objets d'une rareté se la partagent. Le RGX (4,5 % BOUNTY, 10 % VAULT) et le
  HOLLYQUILL (0,2 % et 0,4 %) gardent leur chance. Pas de WINGBEAT dans l'OUTLAW, aucun couteau dans la STARTER ni la FIRST SHOT.

| Sans luck / luck x2 (%) | OUTLAW | BOUNTY | LEGEND VAULT | CHRISTMAS | CHRISTMAS X2 |
|---|---|---|---|---|---|
| QUICKDRAW | 3,5556 / 3,5556 | 5,3333 / 3,5556 | | | 5,4556 / 3,8 |
| BIG CATCH | 1 / 1 | 3,6 / 3,6 | 6,2 / 2,4 | 6,28 / 2,56 | 3,6 / 3,6 |
| WINGBEAT | | 2,25 / 4,5 | 5 / 10 | 6 / 12 | 2,4 / 4,8 |
| LAST TRAIN | | 0,4167 / 0,8333 | 1,6 / 3,2 | 1,1667 / 2,3333 | 0,4167 / 0,8333 |

- Ce que ça prend aux autres (sans luck) : Sheriffs EPIC 1,1111 -> 1 (OUTLAW), 4 -> 3,6 (BOUNTY), 6,8889 -> 6,2 (VAULT) ; RARE 4 -> 3,5556
  et 6 -> 5,3333 ; Gaia, Water Gun, Cursed Treasure 3 -> 2,25 et 6,6667 -> 5 ; MYTHIC 0,5 -> 0,4167 et 2 -> 1,6.
- **Revente** : au pire (tout possédé, luck x2) une caisse rend 42,8 % de son prix en moyenne.
- **CHANCES QUI CHANGENT PENDANT QU'ON JOUE** (sortie des couteaux, ou fin de la luck) : le client envoie avec chaque ouverture l'empreinte
  des chances qu'il a affichées (`ep`). Si elles ont changé depuis, une caisse payée en pièces ne s'ouvre pas (rien n'est débité, « The odds
  just changed ») ; payée en Robux, elle va dans son stock. Une caisse GAGNÉE (« OPEN IT » : passe, quêtes, cadeaux) n'envoie pas
  d'empreinte : elle s'ouvre toujours, aux chances du moment.
- **CAMOUFLAGES DU CLASSIC** (10 R$, sans luck ni hasard, une seule fois) : OIL SLICK 3756744324, DAZZLE 3756744355, DOODLE
  3756744380, WILDFLOWER 3756744401. Tout le monde a le Classic, donc tout le monde peut les acheter. Jamais en caisse, jamais
  revendus ; ils s'échangent comme les autres couleurs. Acheté avant la date (client modifié) : gardé, et caché jusqu'à la date.

## 2026-12-23 (demandes du user) : VIP de saison, luck à vie x2, caisses pleines de skins, couleurs, première caisse

**C'est cette section qui compte** (avec celle des couteaux, juste au-dessus) ; les chances, le VIP et la luck des sections plus bas sont l'histoire.

- **VIP DE SAISON** (« VIP - Season 1 », produit 3750276757, **149 R$**) : luck x2, pièces x2, XP x2, titre et tag VIP,
  pendant la saison (**60 jours** à partir du jour de sortie). À la fin, tout s'arrête et chacun de ceux qui l'ont eu reçoit
  le badge **« VIP SEASON 1 »** pour toujours (à mettre ou enlever dans l'inventaire). Jamais de x4 : le VIP et les autres
  bonus x2 ne se multiplient pas. **Date de sortie : `ReplicatedStorage.Saison`, champ `DEBUT`** (vide = pas en vente).
  L'ancien game pass VIP (2121941676) est hors vente.
- **LUCK À VIE** (« 2X Luck - Forever », 3744874803, 129 R$) : x2 au lieu de x1,5, pour les anciens acheteurs aussi.
- **PASSE** : les 6 skins sans source y sont. Gratuit : Frostwyrm EPIC au palier 30 (et Solaris 13, Eclipse 23...) ;
  premium : Crimsonite 8, Sovereign 18, Chronos 37, Wyrmfire 50. Ils ne sortent d'aucune caisse et ne s'échangent pas.
- **PASSE REMPLI DE CAISSES** (2026-12-23) : gratuit **4 600 pièces et 32 caisses** (17 STARTER, 10 OUTLAW, 4 BOUNTY,
  1 LEGEND VAULT au palier 50) ; premium **8 950 pièces et 26 caisses** (15 OUTLAW, 5 BOUNTY, 1 LEGEND VAULT au palier 48,
  5 CHRISTMAS CRATE aux paliers 5, 15, 25, 35 et 45). Les 150 pièces du palier 1 premium restent offertes à tous. Les
  CHRISTMAS CRATE du premium se réclament et s'ouvrent toute la saison, même après Noël. Le premium est donc un **objet
  aléatoire payant** : contenu et chances montrés avant l'achat (`fiche = true`) ; dans les pays où c'est interdit, chaque
  caisse premium devient son prix en pièces, écrit sur la case (`C.recompensePasse` : OUTLAW 1 250, BOUNTY 3 250, VAULT
  8 000, CHRISTMAS 12 500, soit 114 450 pièces pour toute la piste). Une caisse payée ne s'ouvre jamais dans un pays
  interdit (`d.caissesPay`). Sauvegardes : `versionPasse = 4` (un palier déjà réclamé qui donne maintenant une caisse
  redevient à réclamer, les pièces reçues restent). Palier par palier : `docs/economie_v7/tableau_passe.md`.
- **RARETÉS** (2026-12-23) : **Mosquito LEGENDARY -> MYTHIC**, **Water Gun MYTHIC -> LEGENDARY** (avec ses 4 couleurs) et
  nouveau Sheriff LEGENDARY **CURSED TREASURE** (`Pirate`). Dawnlotus et Reckoning (MYTHIC) sont dans BOUNTY, VAULT et
  Noël (plus « bientôt »). Les parts par rareté n'ont pas bougé, les skins se les partagent autrement : Gaia passe de
  4,5 à 3 % dans la BOUNTY et de 10 à 6,6667 % dans la VAULT.
- **FINISHER « 5 KILLS ET PLUS »** : réservé aux skins **MYTHIC, d'événement ou de saison**. Un LEGENDARY n'en a qu'un
  seul (`SERIE_SPECIAL = nil`) : le Water Gun a donc perdu son « GEYSER ».
- **CAISSES** : elles donnent des skins, presque plus de pièces. Tableau simple avant / après :
  `docs/economie_v6/TABLEAU_CAISSES.md` ; étude et contre-calcul : `docs/economie_v6/ETUDE.md`, puis
  `docs/economie_v7/PROPOSITION.md`. Chances en vigueur :

| Caisse | LIMITED | MYTHIC | LEGENDARY | EPIC | RARE | UNCOMMON | COMMON |
|---|---|---|---|---|---|---|---|
| STARTER (cadeau) | | | 0,5 | 3,5 | 12 | 64 | 20 |
| OUTLAW | | | 2 | 10 | 32 | 56 | |
| BOUNTY | | 2,5 | 13,5 (RGX 4,5 ; Gaia, Water Gun, Cursed Treasure 3 chacun) | 36 | 48 | | |
| LEGEND VAULT | | 8 | 30 (RGX 10 ; Gaia, Water Gun, Cursed Treasure 6,6667 chacun) | 62 | | | |
| CHRISTMAS | 0,2 | 7 | 30 (Gaia, Water Gun, Cursed Treasure, BOUNTY CRATE 7,5 chacun) | 62,8 | | | |
| CHRISTMAS X2 (cadeau) | 0,4 | 2,5 | 12 (Gaia, Water Gun, Cursed Treasure, BOUNTY CRATE 3 chacun) | 36 | 49,1 | | |
| FIRST SHOT (cadeau) | | | | 100 | | | |

  MYTHIC : Mosquito, Requiem, Dawnlotus et Reckoning à parts égales, avec la LEGEND VAULT quand la caisse en donne une
  (0,5 % chacun dans la BOUNTY et la X2, 2 % dans la VAULT, 1,4 % dans la CHRISTMAS).

  `fixe = { RGX_Green = 4.5 }` : la chance d'une entrée réglée à la main (décision du user), le reste de sa rareté se
  partage à parts égales. Luck x2 : LEGENDARY, MYTHIC et LIMITED doublent, la rareté la plus commune paie.
- **PREMIÈRE CAISSE** (« FIRST SHOT CRATE », `C.CAISSE.Premiere`) : une fois par compte, à la fin de la toute première partie.
  100 % EPIC, et son détail le dit (aucune fausse chance). Le skin reçu est lié au compte : ni échange, ni vente (`d.lies`).
- **MOSQUITO** : nouveau Sheriff MYTHIC (sorti LEGENDARY, passé MYTHIC le 2026-12-23), dans BOUNTY, VAULT et les deux
  caisses de Noël.
- **CURSED TREASURE** (`Pirate`) : nouveau Sheriff LEGENDARY, dans les mêmes quatre caisses ; finisher unique « THE
  CAPTAIN'S DUE » ; 4 couleurs à 10 R$ (Ghost Ship, Buccaneer, Old Map, Parrot).
- **COULEURS À 10 R$** : 76 de plus (4 par skin au-dessus de RARE : 10 EPIC, Gaia, Water Gun, Cursed Treasure, Mosquito,
  Requiem, Dawnlotus, Reckoning, Wyrmfire, Hollyquill). Mêmes règles que celles du RGX : il faut le skin de base, achat
  unique, jamais en caisse, kills à vie comptés avec la base. Celles du Hollyquill habillent aussi son couteau. Teintes,
  noms et numéros de produit : `docs/couleurs/palettes.json` et `docs/couleurs/produits.json` ->
  `ReplicatedStorage.PalettesCouleurs` ; `LobbyCommun` en tire tout seul les objets et les produits.
- **STAND « FREE CRATE » ET INVITATIONS** (2026-12-23 ; remplace « 1 OUTLAW CRATE par ami, 5 au plus ») : **une seule
  OUTLAW CRATE par compte** quand les étapes sont faites. Le menu en montre trois (LIKE, FAVORITE, INVITE A FRIEND), mais
  `C.SOUTIEN.LIKE_COMPTE = false` : le LIKE ne vérifie rien et ne paie rien, car les Roblox Terms of Use interdisent de
  manipuler les avis. Comptent donc FAVORITE (fenêtre officielle de Roblox ; sinon le joueur dit l'avoir fait, le serveur
  ne peut pas vérifier) et un ami **nouveau** qui finit sa première partie (`C.INVITATIONS.MAX = 1`). Un compte qui avait
  déjà reçu une caisse par ami est compté comme servi.
- **SÉRIE DE KILLS** (2026-12-23) : la série perdue (3 kills ou plus) ne se rachète (RESTORE_STREAK, 25 R$) que **pendant
  1 minute** après la mort (`C.SERIE.DUREE_RACHAT = 60`) : message à la mort et bouton sous la flamme ; en match, vivant,
  il faut maintenir le bouton (touche B sur PC, ou la première libre) une demi-seconde. Un paiement fait à temps mais
  confirmé plus tard rend quand même la série.
- **ÉCHANGES** : ouverts après 10 parties finies (contre les comptes créés à la chaîne).
- **ACHATS UNIQUES ET ÉVÉNEMENTS FINIS** (vérifiés par le serveur) : STARTER PACK déjà eu, CHRISTMAS CRATE payée après Noël, VIP
  payé plus de 3 jours après la fin de la saison -> le prix rendu en pièces (45 par Robux ; une caisse : son prix en pièces).
  VIP payé dans les 3 jours après la fin (reçu en retard) : le badge ET les pièces.

## 2026-12-22 (demandes du user) : raretés, HOLLYQUILL en double, numéros, série de kills

- **Raretés** : RGX Cyber et ses 4 couleurs MYTHIC -> **LEGENDARY** (prix direct et revente d'un LEGENDARY) ; Dawnlotus
  LEGENDARY -> **MYTHIC** (toujours « bientôt », dans aucune caisse). Le RGX prend la chance d'un légendaire (BOUNTY
  4,5 %, VAULT 10 %) ; les autres skins gardent la leur, ce sont les pièces les plus communes qui baissent.
- **HOLLYQUILL** : il reste dans la CHRISTMAS CRATE même si on l'a déjà (avant : un seul par compte, il disparaissait de
  la caisse). Chaque double a son propre numéro et compte dans les 100.
- **Numéros** : affichés « #37 » partout (plus « #37 / 100 »). Un **admin** reçoit toujours **#000**, hors des 100 (caisse,
  OUVRIR GRATUIT, don à un admin). Un don du panneau admin à un joueur = un **vrai numéro**, pris dans les 100.
- **Série de kills cumulée** (`C.SERIE`, `d.seriePersistante`) : elle continue de partie en partie, une mort en match
  l'arrête. La série perdue (3 kills ou plus) reste dans `d.seriePerdue` : le produit **RESTORE_STREAK** (« Restore Kill
  Streak », 25 R$, 3750151785) la remet, et les kills faits depuis s'ajoutent. Le mode classé n'y touche pas.
  Écran : `StarterPlayerScripts.FlammeSerie` (grosse flamme à gauche, 6 couleurs : 1, 5, 10, 25, 50, 100 kills).
  (2026-12-23) La série perdue ne se rachète plus que pendant 1 minute : voir la section du 2026-12-23 ci-dessus.

### Prix de lancement en Robux (2026-12-22, demande du user) — LA grille en vigueur

Demande : des prix plus bas partout pour le début du jeu, qui donnent envie. **Les prix en Robux des sections plus bas
sont anciens** ; le contenu des produits et les prix en pièces n'ont pas changé.

| Produit | avant | maintenant | | Produit | avant | maintenant |
|---|---|---|---|---|---|---|
| 800 pièces | 49 | **25** | | Outlaw Crate | 99 | **35** |
| 1 700 pièces | 99 | **49** | | Bounty Crate | 249 | **89** |
| 3 600 pièces | 199 | **99** | | Legend Vault | 599 | **179** |
| 8 500 pièces | 449 | **199** | | Christmas Crate | 799 | **249** |
| 18 000 pièces | 899 | **399** | | Starter Pack (une fois) | 99 | **25** |
| Premium Pass | 399 | **149** | | 2X Coins (game pass) | 299 | **129** |
| Premium + 10 Tiers | 649 | **229** | | VIP (game pass) | 199 | **79** |
| +1 Tier | 35 | **15** | | Luck 3 h / 1 j / 3 j | 25 / 49 / 99 | **9 / 19 / 39** |
| +10 Tiers | 279 | **99** | | Luck 1.5X à vie | 299 | **129** |

Inchangés : couleurs RGX 10, Restore Kill Streak 25 (validé par le user), chances du RGX (validées par le user).

- **Pourquoi** : Roblox compte les jours où un joueur dépense (« spend days per user ») en plus des Robux dépensés, donc
  mieux vaut de petits prix qu'on reprend souvent. Mais les signaux les plus forts restent le clic sur la page, le
  premier essai qui ne s'arrête pas tout de suite, le temps joué et le retour (create.roblox.com/docs/discovery).
- **Caisses** : leurs prix en pièces avaient été divisés par 2 le 2026-12-16, pas leurs prix en Robux. Maintenant une
  caisse en Robux coûte un peu moins que les mêmes pièces en packs.
- **Compensation en pièces** (achat impossible à livrer) : `PIECES_PAR_ROBUX` 15 -> **45**, pour ne jamais rendre moins
  que le meilleur pack. Revendre le contenu d'une caisse rapporte toujours moins que son prix (luck X2 comprise).
- **Étiquettes « +X% MORE »** des packs : arrondies vers le bas (+5, +10, +30 %). Pas de faux « ancien prix » barré.
- Roblox et le jeu ont les mêmes prix (mis à jour par Open Cloud, relus un par un le 2026-12-22).

## LOBBY v5 (2026-12-13) : raretés, couleurs à 10 Robux, luck, VIP — À VALIDER PAR LE USER

Agent ÉCONOMIE (le user ne suivait pas : choix faits à sa place, listés en v5.7). Code : patchs
`docs/lobby_v5/economie/patchs/` (LobbyCommun, Economie, Etat, ArenaServer, ClientChatBots, ClientLobby, AnimsSkins) +
`src/StarterPlayerScripts/ClientLobby/TitreVIP.lua`. API pour les autres agents : `docs/lobby_v5/economie/API.md`.
Produits à créer : `docs/lobby_v5/economie/PRODUITS.md`. **Là où les sections plus bas (v4, v2/v3) contredisent
celle-ci, c'est la v5 qui compte.** Gains en jouant, passe, connexion, prix des caisses, packs de pièces : inchangés.

### v5.1 Raretés (pilote, commit 86be80c)

> **Remplacé le 2026-12-15** (autre session, demande du user) : l'échelle en vigueur est COMMON (gris), UNCOMMON (vert),
> RARE (bleu), EPIC (violet), LEGENDARY (or), MYTHIC (rouge), + LIMITED (Hollyquill) et SEASON 1 (Wyrmfire). Voir
> `LobbyCommun.RARETES`. Le paragraphe ci-dessous décrit l'échelle du 12-13, plus utilisée.

Nouvelle échelle, mêmes rangs qu'avant (les chances des caisses ne bougent pas) : 1 COMMON (gris), 2 RARE (vert),
3 VERY RARE (bleu), 4 EPIC (violet), 5 LEGENDARY (or), 6 MYTHIC (rouge), 7 LIMITED (HOLLYQUILL seul), 8 SEASON 1
(WYRMFIRE seul, palier 50 premium). Ancien nom -> nouveau : STANDARD -> COMMON, UNCOMMON -> RARE, RARE -> VERY RARE.

### v5.2 Couleurs de skin à 10 Robux

- Une **couleur** = une variante d'un skin (aujourd'hui : RGX Crimson, Cobalt, Gold, Violet = couleurs du RGX Cyber).
  Elle ne sort plus d'aucune caisse (le pilote les a retirées de BOUNTY et LEGEND VAULT, chaque autre entrée garde sa
  chance au centième). Elle s'achète **10 Robux**, une fois, pour toujours, **seulement si on a le skin de base**
  (achat direct, rien d'aléatoire : permis dans tous les pays). Équiper une couleur exige aussi la base.
- Ceux qui avaient déjà une couleur la gardent ; s'ils l'ont **sans la base** (gagnée avant la v5), elle reste
  équipable (migration `versionCouleurs = 1`, `d.couleursAnciennes`).
- Les kills à vie d'une couleur comptent avec sa base (le RGX garde son compteur « RGX ») ; les bots n'ont jamais
  une couleur.
- **Ajouter une couleur plus tard** (ex. une couleur du Water Gun) :
  1. `LobbyCommun` `C.OBJETS` : `{ id = "WaterGun_Ice", type = "sheriff", nom = "Water Gun Ice", rarete = <celle de la
     base>, source = "couleur", base = "WaterGun", produit = "COULEUR_WaterGun_Ice", teinte = c3(...) }` (+ une
     `teinte` sur la base si elle n'en a pas : la couleur de sa pastille).
  2. `C.PRODUITS` : `{ cle = "COULEUR_WaterGun_Ice", nom = "Water Gun Ice", type = "couleur", objet = "WaterGun_Ice",
     robux = 10, unique = true, description = "..." }` et `C.ID_PRODUITS.COULEUR_WaterGun_Ice = 0`.
  3. Créer le developer product (10 R$) par Open Cloud et mettre son ID à la place du 0.
  4. Le modèle `ArenaModeles.Sheriff_WaterGun_Ice` (Studio) et sa ligne dans `SKINS` (ArenaServer) avec `camo = true`
     et la `famille` de la base. Rien d'autre : boutique, inventaire, achat, équipement et compteur suivent seuls.

### v5.3 La luck des caisses

- **Effet** : dans TOUTES les caisses et pour TOUTES les ouvertures (achetées, gagnées, OPEN ALL, admin), la part de
  chaque rareté **LEGENDARY et au-dessus** (LEGENDARY, MYTHIC, LIMITED) est multipliée par la luck. La rareté **la
  plus commune** de la caisse paie la différence (si un jour elle ne suffit pas : la suivante ; jamais de part
  négative) ; total toujours 100 %. Les raretés du milieu ne bougent pas.
- **Pas d'empilement** : la plus forte de la permanente et de la temporaire en cours s'applique. **Maximum x2**
  (`C.LUCK.MAX`) : au-delà, la formule « seule la plus commune paie » ne tient plus partout (plafonds : NOËL X2 2,45,
  LEGEND VAULT 2,59, CHRISTMAS 3,09, BOUNTY 5,74, OUTLAW 30, STARTER 105). Le serveur revérifie toutes les caisses au
  démarrage (avertissement dans la sortie si une caisse changée ne passe plus).
- **Temps réel** : une luck temporaire a une heure de fin, elle court aussi hors ligne. Rachetée pendant qu'elle
  court : la durée s'ajoute, jusqu'à **30 jours** de temps restant (le surplus éventuel est rendu en pièces au
  prorata, 15 pièces par Robux).
- **Règles Roblox** (objets aléatoires payants) : la luck est expliquée en chiffres avant l'achat (description et
  fiche DETAILS), les chances affichées sont celles du joueur quand elle est active (`E.cotes` : % avec luck + % sans
  luck), elle est **cachée et refusée dans les pays où c'est interdit** (reçu éventuel rendu en pièces) et une luck
  déjà possédée **ne s'y applique pas**.

| produit | effet | prix | pourquoi ce prix |
|---|---|---|---|
| 2X Luck - 3 Hours | x2 pendant 3 h | 25 R$ | essai pas cher (une soirée d'ouvertures) |
| 2X Luck - 1 Day | x2 pendant 24 h | 49 R$ | le prix d'un petit pack de pièces |
| 2X Luck - 3 Days | x2 pendant 72 h | 99 R$ | meilleure valeur (1,4 R$ l'heure contre 8,3 pour 3 h) |
| 1.5X Luck - Forever | x1,5 pour toujours | 299 R$ | même prix que 2X COINS (l'autre bonus permanent) |

**Chances de chaque caisse sans luck, avec 1.5X et avec 2X** (calculées par la même formule que `C.chances`, toutes
les entrées disponibles ; quand les 100 HOLLYQUILL sont partis, leur part revient aux autres comme avant) :

**Starter**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| BOUNTY CRATE | LEGENDARY | 0,5 % | 0,75 % | 1 % |
| OUTLAW CRATE | EPIC | 3,5 % | 3,5 % | 3,5 % |
| 600 COINS | VERY RARE | 6 % | 6 % | 6 % |
| 1,500 XP | VERY RARE | 6 % | 6 % | 6 % |
| 300 COINS | RARE | 16 % | 16 % | 16 % |
| 750 XP | RARE | 16 % | 16 % | 16 % |
| 100 COINS | COMMON | 26 % | 25,875 % | 25,75 % |
| 300 XP | COMMON | 26 % | 25,875 % | 25,75 % |

**Outlaw**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| Gaia | LEGENDARY | 1 % | 1,5 % | 2 % |
| BOUNTY CRATE | LEGENDARY | 1 % | 1,5 % | 2 % |
| 1,000 COINS | EPIC | 10 % | 10 % | 10 % |
| 600 COINS | VERY RARE | 30 % | 30 % | 30 % |
| 300 COINS | RARE | 58 % | 57 % | 56 % |

**Bounty**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| Water Gun | MYTHIC | 0,714 % | 1,071 % | 1,429 % |
| LEGEND VAULT | MYTHIC | 0,714 % | 1,071 % | 1,429 % |
| RGX Cyber | LEGENDARY (2026-12-22, avant MYTHIC 0,714 %) | 4,5 % | 6,75 % | 9 % |
| Gaia | LEGENDARY | 4,5 % | 6,75 % | 9 % |
| 2,500 COINS | LEGENDARY | 4,5 % | 6,75 % | 9 % |
| 1,500 COINS | EPIC | 36 % | 36 % | 36 % |
| 750 COINS | RARE | 49,071 % | 41,607 % | 34,143 % |

**Vault**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| Water Gun | MYTHIC | 2,857 % | 4,286 % | 5,714 % |
| 5,000 COINS | MYTHIC | 2,857 % | 4,286 % | 5,714 % |
| RGX Cyber | LEGENDARY (2026-12-22, avant MYTHIC 2,857 %) | 10 % | 15 % | 20 % |
| Gaia | LEGENDARY | 10 % | 15 % | 20 % |
| 4,000 COINS | LEGENDARY | 10 % | 15 % | 20 % |
| 2,500 COINS | LEGENDARY | 10 % | 15 % | 20 % |
| 2,000 COINS | EPIC | 27,143 % | 15,714 % | 4,286 % |
| 1,500 COINS | EPIC | 27,143 % | 15,714 % | 4,286 % |

**Noel**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| HOLLYQUILL | LIMITED | 0,2 % | 0,3 % | 0,4 % |
| LEGEND VAULT | MYTHIC | 4 % | 6 % | 8 % |
| BOUNTY CRATE | LEGENDARY | 12 % | 18 % | 24 % |
| OUTLAW CRATE | EPIC | 10 % | 10 % | 10 % |
| 1,500 COINS | EPIC | 10 % | 10 % | 10 % |
| 750 COINS | VERY RARE | 15 % | 15 % | 15 % |
| 600 COINS | VERY RARE | 15 % | 15 % | 15 % |
| 300 COINS | RARE | 33,8 % | 25,7 % | 17,6 % |

**NoelX2**

| entrée | rareté | sans luck | 1.5X | 2X |
|---|---|---|---|---|
| HOLLYQUILL | LIMITED | 0,4 % | 0,6 % | 0,8 % |
| LEGEND VAULT | MYTHIC | 8 % | 12 % | 16 % |
| BOUNTY CRATE | LEGENDARY | 12 % | 18 % | 24 % |
| OUTLAW CRATE | EPIC | 10 % | 10 % | 10 % |
| 1,500 COINS | EPIC | 10 % | 10 % | 10 % |
| 750 COINS | VERY RARE | 15 % | 15 % | 15 % |
| 600 COINS | VERY RARE | 15 % | 15 % | 15 % |
| 300 COINS | RARE | 29,6 % | 19,4 % | 9,2 % |

En clair : avec 2X, un skin MYTHIC sort deux fois plus souvent (BOUNTY : Water Gun 0,714 % -> 1,429 %), le HOLLYQUILL
aussi (0,2 % -> 0,4 %) ; ce sont les plus petits lots de pièces qui sortent moins. La valeur moyenne en pièces d'une
caisse bouge peu (LEGEND VAULT, lots seuls : 1 868 -> 1 986 pièces) : la luck sert surtout à chasser les skins.

### v5.4 Le VIP (game pass, 199 R$)

Purement visuel, **rien qui aide à gagner** : une plaque « VIP » en laiton champagne au-dessus du pseudo, au lobby,
vue par tout le monde (liseré où court une lumière, reflet qui passe, petits éclats ; cachée en match), et « [VIP] »
doré devant le pseudo dans le chat. Prix : sous 2X COINS (299), parce qu'il ne rapporte rien. Disponible partout.

**Autres avantages possibles (PAS activés, à décider par le user)** : une couleur de pseudo dorée au classement de fin
de match ; une petite zone VIP au lobby (banquette, cordon de velours) ; une traînée champagne en passant le portail ;
une émote de danse VIP au lobby ; un cadre doré autour de son portrait au tableau des scores ; un message « a VIP
joined » discret. À éviter : une caisse gratuite par jour pour les VIP (ce serait un objet aléatoire payant) et tout
bonus de combat.

### v5.5 Tous les prix ajoutés en v5

> Prix remplacés le 2026-12-22 : LUCK 9 / 19 / 39 / 129 R$, VIP 79 R$.

LUCK 25 / 49 / 99 / 299 R$ ; VIP 199 R$ (game pass) ; chaque couleur 10 R$. Rien d'autre ne change de prix.

### v5.6 Données du joueur ajoutées

`d.luck = { perm, temp, fin }`, `d.versionCouleurs`, `d.couleursAnciennes` (sauvegardés). Le VIP n'est pas
sauvegardé (le game pass est revérifié à chaque arrivée).

### v5.7 Choix faits à la place du user (à valider)

Luck x2 maximum ; formules 2X 3 h / 1 j / 3 j + 1.5X pour toujours, prix ci-dessus ; durées qui s'ajoutent jusqu'à
30 jours ; la luck ne touche que LEGENDARY et au-dessus ; luck en developer products (pas en game pass) ; VIP 199 R$,
titre + tag de chat seulement ; couleur gardée sans la base pour les anciens joueurs ; un reçu de couleur déjà
possédée rendu en 150 pièces.

## LOBBY v4 (2026-12-12, nuit) : ménage des skins, nouveau contenu des caisses et du passe — À VALIDER PAR LE USER

Agent MÉNAGE (le user dormait : choix faits à sa place, listés en v4.8). Code : patchs
`docs/lobby_v4/menage/patchs/LobbyCommun.lua.json` (+ Economie, ArenaServer...). Les sections 0 à 8 et l'annexe plus
bas décrivent la v2 / v3 : **là où elles contredisent cette section, c'est la v4 qui compte**. Gains en jouant,
coût des paliers, connexion, prix des caisses, packs de pièces, Skin Shop, classé : **inchangés**.

**Règle de départ (demande du user)** : restent les 10 revolvers + les 4 couleurs du RGX, le couteau Classic et celui
du bundle HOLLYQUILL. Supprimés : 15 camos (Stock, Desert Tan, Arctic, Carbon, Heritage, Gold, Cyber, Void, Sunset,
Sakura, Jade, Damascus, Obsidian Ember, Candy Cane, Frostbite), les 27 couteaux seuls, les couteaux assortis de Gaia,
du Water Gun et des RGX (ils prennent le Classic). **Aucun skin inventé** : les trous sont remplis par des **LOTS**
(pièces, XP, une autre caisse ; format : `docs/lobby_v4/menage/FORMAT_LOTS.md`). Les skins gardés gardent leur source
ET leurs chances d'avant, au centième près.

### v4.1 Méthode des calculs

Script du MÉNAGE (Python, mêmes formules que `C.chances`). **Pièces-équivalent** : pièces + XP x 0,36 (une partie
typique = 54 pièces pour 150 XP) + caisse gagnée comptée à son prix en pièces (STARTER : sa valeur moyenne, 286).
« Rendu en pièces » = pièces vraiment récupérées en moyenne (caisses gagnées ouvertes à leur tour, doublons compris
pour un joueur qui a déjà tout). Un lot n'est jamais indisponible ; un skin indisponible (HOLLYQUILL épuisé ou déjà
à soi) laisse sa part aux autres entrées (total toujours 100 %, vérifié pour chaque caisse, avec et sans skins).

**Règle des raretés des lots** (la même partout) : pièces < 200 STANDARD, < 500 UNCOMMON, < 1 000 RARE, < 2 500 EPIC,
< 5 000 LEGENDARY, sinon MYTHIC ; XP 300 / 750 / 1 500 = STANDARD / UNCOMMON / RARE ; OUTLAW CRATE = EPIC, BOUNTY
CRATE = LEGENDARY, LEGEND VAULT = MYTHIC. Une caisse ne donne jamais une caisse de Noël ni la STARTER, ni elle-même.

**Doublons** : LEGENDARY 900 -> **2 500**, MYTHIC 2 000 -> **5 000** (les autres raretés n'ont plus de skin dans les
caisses). Raison : un GAIA en double ne doit pas valoir moins que « 2,500 COINS », sa voisine de rareté dans la même
caisse, ni un RGX en double moins que « 5,000 COINS ». Toujours très loin du prix du Skin Shop (12 000 / 25 000).

### v4.2 Les caisses (chances affichées dans le jeu)

**STARTER CRATE — plus vendue** (ni pièces ni Robux) ; montrée dans le lobby et le menu des caisses ; gagnée au passe
gratuit (12 en tout) et au jour 3 de la connexion. Sans skin, la vendre aurait fait une loterie de pièces (et un moyen
d'acheter de l'XP du passe avec des pièces). Accroche : « Coins, XP and crates ».

| Rareté | Entrée | Chance |
|---|---|---|
| LEGENDARY | BOUNTY CRATE | 0,50 % |
| EPIC | OUTLAW CRATE | 3,5 % |
| RARE | 600 COINS / +1,500 XP | 6 % chacun |
| UNCOMMON | 300 COINS / +750 XP | 16 % chacun |
| STANDARD | 100 COINS / +300 XP | 26 % chacun |

En moyenne : 110 pièces + 288 XP + 4 % de vraie caisse = **286 pièces-équivalent** (avant : un camo ou un couteau
STANDARD à EPIC).

**OUTLAW CRATE (1 500 pièces / 99 R$)** — accroche « Chance of GAIA » (avant « Rare and Epic skins », plus vrai).

| Rareté | Entrée | Chance |
|---|---|---|
| LEGENDARY | GAIA / BOUNTY CRATE | 1,0 % chacun (GAIA : 1 % comme avant) |
| EPIC | 1,000 COINS | 10 % |
| RARE | 600 COINS | 30 % |
| UNCOMMON | 300 COINS | 58 % |

Moyenne : 454 pièces + 1 % de BOUNTY ; **rendu en pièces 33 %**, + 1 % de GAIA (12 000 au Skin Shop).

**BOUNTY CRATE (4 000 pièces / 249 R$)** — accroche « Chance of a Mythic » (gardée, toujours vraie).

| Rareté | Entrée | Chance |
|---|---|---|
| MYTHIC | RGX CYBER, RGX CRIMSON, RGX COBALT, RGX GOLD, RGX VIOLET, WATER GUN, LEGEND VAULT | 0,71 % chacun (comme avant) |
| LEGENDARY | GAIA / 2,500 COINS | 4,5 % chacun (GAIA comme avant) |
| EPIC | 1,500 COINS | 36 % |
| RARE | 750 COINS | 50 % |

Un skin 8,8 % des fois. Moyenne : 1 028 pièces + 0,7 % de VAULT = 1 099 pièces-équivalent (27 %) ; rendu en pièces pour
qui a déjà tout : **34 %**.

**LEGEND VAULT (10 000 pièces / 599 R$)** — accroche « Best Mythic odds » (avant « Epic or better, every time » : il
n'y a plus d'EPIC skin, la phrase aurait menti).

| Rareté | Entrée | Chance |
|---|---|---|
| MYTHIC | RGX CYBER, RGX CRIMSON, RGX COBALT, RGX GOLD, RGX VIOLET, WATER GUN, 5,000 COINS | 2,9 % chacun (2,86 %, comme avant) |
| LEGENDARY | GAIA / 4,000 COINS / 2,500 COINS | 10 % chacun (GAIA comme avant) |
| EPIC | 2,000 COINS / 1,500 COINS | 25 % chacun |

Un skin 27 % des fois. Moyenne : 1 668 pièces (17 %) ; rendu en pièces pour qui a déjà tout : **28 %**.

**CHRISTMAS CRATE (15 000 pièces / 799 R$, jusqu'au 6 janvier 2027)** — reste la plus précieuse : seule source du
HOLLYQUILL (100 exemplaires numérotés), et la seule caisse qui donne de vraies caisses une fois sur quatre.

| Rareté | Entrée | Chance |
|---|---|---|
| LIMITED | HOLLYQUILL | 0,20 % (comme avant) |
| MYTHIC | LEGEND VAULT | 4,0 % |
| LEGENDARY | BOUNTY CRATE | 12 % |
| EPIC | OUTLAW CRATE / 1,500 COINS | 10 % chacun |
| RARE | 750 COINS / 600 COINS | 15 % chacun |
| UNCOMMON | 300 COINS | 33,8 % |

Hors HOLLYQUILL : 1 484 pièces-équivalent (10 %), une vraie caisse 26 % des fois. HOLLYQUILL épuisé ou déjà à soi : sa
part revient aux autres (300 COINS 33,9 %, le reste ne bouge pas au dixième près).

**CHRISTMAS CRATE X2 (jamais achetable : 5 au jour 10 pendant Noël)** : mêmes entrées ; HOLLYQUILL **0,40 %**,
LEGEND VAULT **8 %**, BOUNTY 12 %, EPIC 20 %, RARE 30 %, 300 COINS 29,6 %. Mieux ou pareil que la normale sur chaque
ligne sauf la plus commune. 1 871 pièces-équivalent chacune : **les 5 du jour 10 ≈ 9 400** (jour 10 hors Noël :
BOUNTY + 250 = 4 250).

Récapitulatif (pièces-équivalent, nouveau joueur / rendu en pièces si on a tout) : STARTER 286 / 134 ;
OUTLAW 494 (33 %) / 33 % ; BOUNTY 1 099 (27 %) / 34 % ; VAULT 1 668 (17 %) + 27 % de skin / 28 % ; CHRISTMAS 1 484 (10 %)
/ 5 % + la loterie HOLLYQUILL. Aucune caisse ne rend plus que son prix (pas de « ferme à pièces »), plus la caisse est
chère plus la chance de skin est forte.

### v4.3 Passe de combat (SEASON 1)

Coût des paliers inchangé (79 800 XP, ~41 h de parties typiques). Les STARTER gratuites donnent ~288 XP chacune :
12 du passe + ~3 par mois de connexion ≈ 4 300 XP (5 %) : le passe se finit en ~39 h au lieu de ~41 h.

**Piste gratuite** : 5 paliers donnaient un skin supprimé.

| Palier | Avant | Après |
|---|---|---|
| 14 | couteau RANGER | 250 COINS |
| 20 | camo SUNSET | **BOUNTY CRATE** (une BOUNTY tous les 10 paliers : 20, 30, 40, puis la VAULT au 50) |
| 25 | couteau SANDSTORM | **2x STARTER CRATE** |
| 35 | couteau MIDNIGHT | **2x STARTER CRATE** |
| 44 | couteau EMBER | **2x STARTER CRATE** |

Total gratuit : **5 950 pièces, 12 STARTER, 5 OUTLAW, 3 BOUNTY, 1 LEGEND VAULT** + FRONTIER (3), MARSHAL (6),
IRONCLAD (10), TACTICAL (15) (avant : 5 700 pièces, 6 / 5 / 2 / 1 caisses + 5 objets supprimés). Plus long trou sans
caisse ni skin : 3 paliers (~3,5 h), comme avant.

**Piste premium (399 R$)** : 8 paliers donnaient un skin supprimé. Toujours **aucune caisse et aucune XP** (sinon le
Premium Pass deviendrait un achat aléatoire).

| Palier | Avant | Après |
|---|---|---|
| 5 | couteau SOVEREIGN | 300 COINS |
| 10 | camo SAKURA | 600 COINS |
| 15 | couteau VENOM | 400 COINS |
| 20 | camo JADE | 800 COINS |
| 30 | camo DAMASCUS | 1,000 COINS |
| 35 | couteau NEBULA | 500 COINS |
| 40 | camo OBSIDIAN EMBER | 1,200 COINS |
| 45 | couteau SOLAR FLARE | 600 COINS |
| 50 | WYRMFIRE | WYRMFIRE (inchangé, seulement ici) |

Total premium : **12 000 pièces + WYRMFIRE** (avant 6 600 pièces + 8 objets + WYRMFIRE). 12 000 pièces ≈ 735 R$ de
packs : le Premium Pass (399 R$) reste intéressant même sans les camos.

(2026-12-23) Ces totaux et ces tableaux sont anciens : le passe est maintenant rempli de caisses (gratuit 4 600 pièces et
32 caisses, premium 8 950 pièces et 26 caisses). Voir la section du 2026-12-23 en haut.

### v4.4 Offres et produits Robux

- **STARTER PACK (99 R$, une fois)** : 2 500 pièces + OUTLAW CRATE (avant 1 500 + OUTLAW + couteau ROOKIE) ; 40 pièces
  par Robux (packs : 16 à 20).
- **CAISSE_STARTER (20 R$)** : `retire = true` (plus proposé nulle part). Un achat qui arriverait quand même donne la
  caisse (dans un pays restreint : 300 pièces).
- Connexion : inchangée (la STARTER du jour 3 donne maintenant pièces / XP / caisse).

**FAIT le 2026-12-12 (pilote, Open Cloud, relu)** : STARTER_PACK, CAISSE_OUTLAW, CAISSE_BOUNTY, CAISSE_VAULT, CAISSE_NOEL
mises à jour (textes ci-dessous, légèrement retouchés : « Opens 1 ... »), CAISSE_STARTER **mise hors vente** (`isForSale = false`,
réversible) + texte « No longer sold ». PASS_PREMIUM / PASS_PREMIUM_PLUS : inchangés (ne citaient rien de supprimé).

**Descriptions Open Cloud à mettre à jour** (le texte actuel n'est écrit nulle part dans le dépôt : le lire d'abord,
ne changer que ceux qui citent un objet supprimé ; anglais simple) :

| Produit | Description proposée |
|---|---|
| CAISSE_STARTER | Mettre hors vente si l'API le permet ; sinon : « No longer sold. Earn Starter Crates in the Battle Pass and Daily Rewards. » |
| CAISSE_OUTLAW | « Open an Outlaw Crate: 1% chance of the GAIA revolver, coins, or a Bounty Crate. Odds are shown in the game before you buy. » |
| CAISSE_BOUNTY | « Open a Bounty Crate: chance of a Mythic revolver (RGX colors, Water Gun), GAIA, a Legend Vault or coins. Odds are shown in the game before you buy. » |
| CAISSE_VAULT | « Open a Legend Vault: the best odds for Mythic revolvers (RGX colors, Water Gun) and GAIA, or big coin prizes. Odds are shown in the game before you buy. » |
| CAISSE_NOEL | « Christmas Crate: only 100 numbered HOLLYQUILL in the whole game. Otherwise a Legend Vault, Bounty Crate, Outlaw Crate or coins. Odds are shown in the game before you buy. Until January 6, 2027. » |
| PASS_PREMIUM | « Unlock the Premium track of Season 1: 12,000 coins across the tiers and the WYRMFIRE revolver at tier 50. » |
| PASS_PREMIUM_PLUS | « The Premium track of Season 1 (12,000 coins and the WYRMFIRE revolver at tier 50) plus 10 tiers right away. » |
| STARTER_PACK | « One-time offer: 2,500 coins and an Outlaw Crate. » |

### v4.5 Règles Roblox (objets aléatoires payants)

Chances de CHAQUE entrée (skins et lots) montrées avant l'achat (action `Cotes` = `C.chances`, total 100 %) ;
produits `aleatoire` cachés dans les pays restreints (PolicyService) ; le Skin Shop de ces pays vend en pièces Gaia,
les RGX et le Water Gun (12 000 / 25 000), jamais un lot ni le HOLLYQUILL ; la piste premium n'a rien d'aléatoire ;
la STARTER n'est plus vendue ; le STARTER PACK reste marqué `aleatoire` (il contient une caisse).

(2026-12-23) La piste premium a maintenant des caisses (chances montrées avant l'achat, pièces à la place dans les pays
restreints). Le Skin Shop de ces pays suit les nouvelles raretés (Water Gun et Cursed Treasure 12 000, Mosquito 25 000)
et les skins qu'on y achète sont liés au compte.

### v4.6 Joueurs

Jeu pas encore sorti : un skin supprimé est simplement retiré (`Economie.migrer`, `versionSkins = 3`, une seule fois) ;
équipé -> Service / le Classic. Exemplaires HOLLYQUILL numérotés et kills à vie : intacts. Pas de compensation pour un
palier déjà réclamé qui donnait un skin supprimé (choix : jeu privé ; une compensation est facile à ajouter si le user
la veut).

### v4.7 Si le user préfère garder la STARTER en vente

Version prête (à mettre dans `C.CAISSES` + 3 lots `L_COINS_500` RARE, `L_COINS_200` UNCOMMON, `L_COINS_50` STANDARD) :
prix 300 / 20 R$, `produit = "CAISSE_STARTER"` (et enlever `retire`), **sans XP** (sinon on achète le passe avec des
pièces) : BOUNTY CRATE 0,5 %, OUTLAW CRATE 4,5 %, 500 COINS 10 %, 200 COINS 30 %, 50 COINS 55 % = 137 pièces + 5 % de
caisse (≈ 225 pièces-équivalent, 75 %). Moins généreuse, car une caisse bon marché ne doit pas rendre plus, par pièce
dépensée, que l'OUTLAW.

### v4.8 Choix faits à la place du user (à valider)

1. STARTER plus vendue (cadeau seulement), contenu pièces / XP / caisses (v4.2) ; alternative en v4.7.
2. Doublons LEGENDARY 2 500 et MYTHIC 5 000.
3. Chances par skin d'avant gardées partout ; lots choisis pour un rendu de 28 à 34 % dans OUTLAW, BOUNTY, VAULT.
4. CHRISTMAS : une vraie caisse 1 fois sur 4 ; X2 : LEGEND VAULT x2.
5. Passe : gratuit 14 / 20 / 25 / 35 / 44 et premium 5 ... 45 comme en v4.3.
6. STARTER PACK : +1 000 pièces à la place du couteau ROOKIE.
7. Accroches : « Coins, XP and crates », « Chance of GAIA », « Best Mythic odds ».
8. Pas de compensation des paliers déjà réclamés (v4.6).

## 0. Avant / après (2026-12-12)

### En un coup d'œil

| | Avant | Après |
|---|---|---|
| Partie typique (pièces / XP) | 95 / 150 | **54** / 150 |
| Bonne partie (pièces / XP) | 215 / 330 | **118** / 330 |
| Pièces par heure de jeu (partie typique) | 1 239 | **704** (-43 %) |
| Kills payés au maximum par partie | 25 | **20** |
| Duel classé perdu / gagné (pièces) | 30 / 90 | **20 / 55** |
| STARTER CRATE | 250 pièces (≈ 12 min de jeu) | **300** (≈ 26 min) |
| OUTLAW CRATE | 800 (≈ 39 min) | **1 500** (≈ 2 h 08) |
| BOUNTY CRATE | 2 000 (≈ 1 h 37) | **4 000** (≈ 5 h 41) |
| LEGEND VAULT | 5 000 (≈ 4 h 02) | **10 000** (≈ 14 h 12) |
| CHRISTMAS CRATE | 1 500 pièces ou 119 R$, HOLLYQUILL 0,5 % (≈ 1 h 13) | **15 000** pièces ou **799** R$, HOLLYQUILL **0,2 %** (≈ 21 h 18) |
| Doublons rendus (STANDARD ... MYTHIC) | 40 / 90 / 220 / 600 / 1 500 / 3 500 | **20 / 50 / 120 / 350 / 900 / 2 000** |
| Part du prix rendue en doublons (si on a tout) | 31 à 42 % (Noël : 21 %) | **9 à 19 %** (Noël : 1,1 %) |
| Passe : coût du palier n -> n+1 | 150 + 25 x (n-1) | **min(150 + 75 x (n-1), 2 250)** |
| Passe : XP pour tout finir | 36 750 | **79 800** |
| Passe : parties / heures de jeu | 245 parties, 18,8 h | **532 parties, 40,8 h** |
| Passe : jours à 1 h par jour (avec bonus du jour) | 15,3 | **33,2** |
| Passe : jours à 30 min par jour | 25,7 | **55,9** |
| Piste gratuite | 7 150 pièces, 20 caisses (7 Starter, 8 Outlaw, 4 Bounty, 1 Vault) | **5 700 pièces, 14 caisses** (6 Starter, 5 Outlaw, 2 Bounty, 1 Vault) |
| Piste premium | 8 450 pièces, 8 objets, le palier 50 = OBSIDIAN EMBER | **6 600 pièces, 9 objets, le palier 50 = WYRMFIRE** (toujours aucune caisse) |
| WYRMFIRE | dans les caisses BOUNTY et VAULT | **seulement au palier 50 de la piste premium** |
| Pièces de départ (palier 1, offert à tous) | 400 | **200** |
| 1re caisse d'un nouveau joueur | palier 4 (≈ 2 à 4 parties), ou achat tout de suite avec les 400 pièces de départ | **palier 2 (1 partie)** |
| Connexion, 10 jours | 1 650 pièces + 650 XP + 3 caisses | **800 pièces + 800 XP + 3 caisses** |
| Connexion, jour 10 pendant Noël | CHRISTMAS CRATE + 500 pièces | **5 CHRISTMAS CRATE X2, 0 pièce** (LOBBY v3, 2026-12-12 ; tant qu'il reste des HOLLYQUILL) |
| Après le palier 50 | 2 000 XP = 150 pièces | **2 250 XP = 100 pièces** |
| Packs de pièces (R$ : 49 / 99 / 199 / 449 / 899) | 500 / 1 200 / 2 800 / 7 500 / 17 000 | **800 / 1 700 / 3 600 / 8 500 / 18 000** |
| Caisses en Robux (Starter / Outlaw / Bounty / Vault / Christmas) | 20 / 65 / 160 / 399 / 119 | **20 / 99 / 249 / 599 / 799** |
| Pièces par Robux | 10 à 19 (caisses : 12,5) | **16 à 20** (caisses : 15 à 19 ; Christmas : 18,8) |
| Premium déjà possédé / palier en trop (rendu en pièces) | 4 000 / 400 | **6 000 / 500** |
| Skin shop (pays restreints), STANDARD ... MYTHIC | 150 / 400 / 1 000 / 2 500 / 6 000 / 14 000 | **300 / 750 / 2 000 / 5 000 / 12 000 / 25 000** |
| Mode classé | ouvert dès le palier 5 | **fermé jusqu'au 2027-01-07 17:00 UTC** (le user, 2026-12-23), puis palier 5 |

### Pourquoi ces choix

- **Les pièces étaient trop faciles** (retour du user). Deux leviers en même temps : les kills rapportent environ
  deux fois moins (partie typique 95 -> 54) ET les caisses du haut coûtent deux fois plus cher. Résultat : une
  OUTLAW CRATE demande 2 h au lieu de 39 min, une LEGEND VAULT 14 h au lieu de 4 h. L'XP ne bouge pas (seul le
  plafond de kills payés passe de 25 à 20) : le passe a son propre réglage, plus bas.
- **La progression du passe était trop rapide** (retour du user) : 19 h de jeu, 15 jours à 1 h par jour
  avant. Maintenant 41 h, **un peu plus d'un mois à 1 h par jour** (33 jours), 2 mois à 30 min par jour. Les premiers
  paliers restent rapides (le palier 2 en 1 partie, pour ne pas décourager un nouveau joueur) ; le coût monte de 75 XP
  par palier jusqu'à 2 250 XP (15 parties, 69 min) au palier 29, puis ne bouge plus : **à la fin, environ un palier
  par heure de jeu**, ce qui est lisible pour le joueur.
- **La 1re caisse arrive vite** : le palier 2 de la piste gratuite donne une STARTER CRATE. Un nouveau joueur ouvre
  donc sa première caisse après sa première partie (avec le bonus du jour, 2 kills suffisent pour monter au palier 2).
  La STARTER CRATE passe à 300 pièces pour que cette caisse offerte vaille le coup : avec les 200 pièces du départ, la
  2e caisse s'achète après 2 parties.
- **Piste gratuite : moins de caisses** (14 au lieu de 20) car chaque caisse vaut maintenant 1,2 à 2 fois plus cher.
  Valeur au prix des caisses : 27 300 pièces (avant 21 150).
- **WYRMFIRE = le grand objectif du passe premium** : il quitte les caisses (BOUNTY et VAULT) et ne s'obtient qu'au
  palier 50 de la piste premium. Les 4 autres camos cachés se décalent (Sakura 10, Jade 20, Damascus 30, Obsidian
  Ember 40). La piste premium n'a toujours aucune caisse (rien d'aléatoire acheté avec des Robux : règle d'origine, gardée le
  2026-12-12 ; une BOUNTY au palier 25 avait été essayée puis retirée, car le Premium Pass serait devenu un achat
  aléatoire). Le palier 25 donne **400 pièces**, le plus gros palier de pièces de la piste.
- **Doublons divisés par 1,7 à 2** (20 / 50 / 120 / 350 / 900 / 2 000) : les pièces étant plus rares, rendre autant
  qu'avant rendrait les caisses trop faciles à « rentabiliser ». Une caisse ne rend jamais plus de 19 % de son prix,
  même quand on possède tout.
- **Skin shop x2 environ** (pays où les caisses payantes sont interdites) : le prix suit l'inflation des pièces.
- **Robux : 16 à 20 pièces par Robux partout** : les packs sont plus gros et les caisses en Robux plus chères pour que
  « acheter des pièces puis ouvrir la caisse » et « acheter la caisse » coûtent à peu près pareil. Plus le pack est
  gros, meilleur est le taux.
- **CHRISTMAS CRATE très très rare** (demande du user) : HOLLYQUILL 0,2 % (avant 0,5 %), et un prix qui suit la
  LEGEND VAULT (10 000 pièces / 599 R$) : **15 000 pièces ou 799 R$**, soit ≈ 19 pièces par Robux (décidé le
  2026-12-12 ; au départ 25 000 / 249 R$, soit 100 pièces par Robux).
  Pour que les joueurs réguliers aient quand même une chance, le **cadeau du jour 10** devient **5 CHRISTMAS
  CRATE X2** (HOLLYQUILL 0,4 %, FROSTBITE doublé à 10 %), jamais achetables, sans pièces (demande du user, LOBBY v3,
  2026-12-12 ; on peut les ouvrir les 5 d'un coup : action serveur `OuvrirLot`).
- **Cadeaux de connexion recalés** sur la nouvelle économie (moins de pièces, plus d'XP) et le jour 10 reste la
  grosse récompense.
- **Classé fermé** jusqu'à une date réglable (`C.CLASSE.OUVERTURE`) avec un compte à rebours partout ; les admins
  peuvent y entrer avant pour tester.

## 1. Ce qu'on gagne en jouant

Mode normal :

| Action | Pièces (avant) | Pièces (après) | XP |
|---|---|---|---|
| Kill (bot ou joueur) | 10 | **5** | 15 |
| Kill à la tête (en plus) | +5 | **+2** | +5 |
| Partie finie (au moins 90 s de présence) | 25 | **20** | 50 |
| 1re / 2e / 3e place | +50 / +30 / +15 | **+30 / +20 / +10** | +80 / +40 / +20 |

Mode classé :

| Action | Pièces (avant) | Pièces (après) | XP |
|---|---|---|---|
| Duel fini | 30 | **20** | 60 |
| Duel gagné (en plus) | +60 | **+35** | +80 |

- **Bonus du jour** : les 3 premières parties finies de la journée (UTC) donnent l'XP x2 (kills compris, normal ou
  classé).
- **Game pass 2X COINS** : pièces x2, mais seulement celles gagnées en jouant (pas celles du passe, des cadeaux ni
  des doublons). Il ramène par exemple la VAULT à ≈ 7 h de jeu. Il se rembourse en ≈ 8 jours à 1 h par jour.
- **Après le palier 50** : toutes les 2 250 XP, 100 pièces (avant 2 000 XP / 150 pièces). Même rapport qu'avant :
  environ 12 % de ce que rapportent les mêmes parties en pièces de jeu.

**Rien de farmable** :
- Au-delà de **20 kills** dans une partie (avant 25), les kills ne rapportent plus rien (ni pièces ni XP).
- Les récompenses de fin demandent 90 s de présence dans le match et d'être en file (pas d'AFK au menu).
- Quitter puis revenir ne redonne rien : la présence et les kills payés sont comptés par match.
- Les mannequins d'admin ne comptent pas.
- En classé :
  - plus de 3 duels en 1 h contre le même joueur = plus de RP ni de récompenses ;
  - jamais de bots ;
  - quitter un duel commencé = défaite.

**Parties de référence** (cycle 4,6 min) :

| | Avant | Après |
|---|---|---|
| Partie typique (6 kills dont 2 têtes, 4e place) | 95 pièces, 150 XP | **54 pièces**, 150 XP |
| Bonne partie (12 kills dont 4 têtes, 1er) | 215 pièces, 330 XP | **118 pièces**, 330 XP |
| Partie au plafond (tous les kills payés à la tête, 1er) | 450 pièces, 630 XP (25 kills) | **190 pièces**, 530 XP (20 kills) |
| Par heure de jeu, parties typiques | 1 239 pièces, 1 957 XP | **704 pièces**, 1 957 XP |
| Par heure, bonnes parties | 2 804 pièces, 4 304 XP | **1 539 pièces**, 4 304 XP |
| Duel classé perdu / gagné | 30 pièces + 60 XP / 90 pièces + 140 XP | **20 pièces + 60 XP / 55 pièces + 140 XP** |

Détail de la partie typique : 6 x 5 + 2 x 2 + 20 = 54 pièces ; 6 x 15 + 2 x 5 + 50 = 150 XP.
Bonne partie : 12 x 5 + 4 x 2 + 20 + 30 = 118 pièces ; 12 x 15 + 4 x 5 + 50 + 80 = 330 XP.

## 2. Passe de combat (SEASON 1) = niveau du joueur

(2026-12-23) Cette section est l'histoire : les récompenses ont changé et la piste premium a maintenant des caisses. Voir
la section du 2026-12-23 en haut.

- 50 paliers, et le niveau du joueur = son palier.
- Le palier 1 est offert à tous (ses deux récompenses : 50 + 150 = **200 pièces** de départ).
- Coût du palier n -> n+1 : **`min(150 + 75 x (n - 1), 2 250)` XP** (avant `150 + 25 x (n - 1)`).
- Il n'y a pas de date de fin de saison dans le code.

| Palier n -> n+1 | Avant : XP (parties) | Après : XP | Après : parties typiques | Après : minutes |
|---|---|---|---|---|
| 1 -> 2 | 150 (1) | 150 | 1 | 4,6 |
| 2 -> 3 | 175 (1,2) | 225 | 1,5 | 6,9 |
| 5 -> 6 | 250 (1,7) | 450 | 3 | 13,8 |
| 10 -> 11 | 375 (2,5) | 825 | 5,5 | 25 |
| 15 -> 16 | 500 (3,3) | 1 200 | 8 | 37 |
| 20 -> 21 | 625 (4,2) | 1 575 | 10,5 | 48 |
| 25 -> 26 | 750 (5) | 1 950 | 13 | 60 |
| 29 -> 30 jusqu'à 49 -> 50 | 850 à 1 350 (5,7 à 9) | **2 250** (plafond) | **15** | **69** |

**Tout le passe (1 -> 50)** :
- Avant : 36 750 XP = 245 parties typiques = 18,8 h.
- **Après : 79 800 XP = 532 parties typiques = 40,8 h** (avec de bonnes parties à 330 XP : 242 parties, 18,5 h).

Temps de jeu cumulé pour atteindre un palier (parties typiques, sans bonus du jour) :

| Palier atteint | 2 | 5 | 10 | 20 | 30 | 40 | 50 |
|---|---|---|---|---|---|---|---|
| Avant | 5 min | 23 min | 1 h 09 | 3 h 38 | 7 h 25 | 12 h 28 | 18 h 47 |
| **Après** | 5 min | 32 min | 2 h 04 | 8 h 01 | 17 h 47 | 29 h 17 | **40 h 47** |

**Joueur régulier** (bonus du jour compris : les 3 premières parties de la journée valent 300 XP au lieu de 150) :

| | Avant | Après |
|---|---|---|
| 1 h par jour (13 parties, 2 407 XP par jour) | 15,3 jours | **33,2 jours** |
| 30 min par jour (6,5 parties, 1 428 XP par jour) | 25,7 jours | **55,9 jours** |
| Dernier palier (2 250 XP) à 1 h par jour | 0,56 jour | **0,93 jour** (≈ 1 palier par jour) |
| Dernier palier à 30 min par jour | 0,95 jour | **1,6 jour** |

**Une session d'une heure (13 parties typiques), combien de paliers ?** Paliers entiers, puis avancement dans le
suivant. « Bonus » = la 1re session de la journée (3 parties à XP x2, 2 407 XP) ; « sans bonus » = une session suivante
(1 957 XP).

| Début de session | Avant : bonus | Avant : sans bonus | Après : bonus | Après : sans bonus |
|---|---|---|---|---|
| Début du passe (palier 1) | 9 paliers (+42 %) | 8 (+16 %) | **6** (+64 %) | **5** (+87 %) |
| Milieu (palier 25) | 3 (+10 %) | 2 (+54 %) | **1** (+23 %) | **1** (+0 %) |
| Fin (palier 45) | 1 (+91 %) | 1 (+55 %) | **1** (+7 %) | **0** (+87 %) |

**Le mode classé se débloque au palier 5** : 1 050 XP cumulés, soit 7 parties typiques (32 min), ou 4 parties le
premier jour grâce au bonus du jour (avant : 750 XP, 5 parties).

### Piste gratuite (toujours accessible)

- **5 700 pièces** (avant 7 150) ;
- **14 caisses** : 6 STARTER (paliers 2, 8, 17, 22, 28, 37), 5 OUTLAW (12, 24, 33, 42, 47), 2 BOUNTY (30, 40) et la
  LEGEND VAULT au palier 50 ; valeur au prix des caisses : **27 300 pièces** (avant 21 150) ; avec les pièces, 33 000 ;
- les 4 skins de base **Frontier (3), Marshal (6), Ironclad (10), Tactical (15)** ;
- le camo caché **Sunset (20)** ;
- les couteaux **Ranger (14), Sandstorm (25), Midnight (35), Ember (44)** ;
- palier 50 = **LEGEND VAULT + 500 pièces**.
- Plus de grand trou : au plus ≈ 3,5 h entre deux caisses ou objets (30 -> 33, 37 -> 40, 44 -> 47, 47 -> 50). Le
  palier 47 (une OUTLAW CRATE) a bouché l'ancien trou 44 -> 50 (6,9 h).

### Piste premium (399 R$)

- **6 600 pièces** (avant 8 450), dont **400 au palier 25** ;
- les camos cachés **Sakura (10), Jade (20), Damascus (30), Obsidian Ember (40)** ;
- les couteaux **Sovereign (5), Venom (15), Nebula (35), Solar Flare (45)** ;
- **palier 50 = WYRMFIRE** (le grand objectif, mis en avant dans le menu du passe) ;
- **aucune caisse** : rien d'aléatoire n'est acheté avec des Robux via le passe ;
- le palier 1 (150 pièces) est offert à tous, même sans le pass.
- Le plus grand trou sans objet : 20 -> 30 (9,8 h ; Jade puis Damascus), compensé par les 400 pièces du palier 25.
  Les autres sont de 1,5 à 5,8 h.

Les 5 camos cachés sont donc tous dans le passe : Sunset en gratuit, Sakura / Jade / Damascus / Obsidian Ember en
premium. Le WYRMFIRE s'ajoute en palier 50 premium (ceux qui l'avaient déjà le gardent).

La liste complète des 50 paliers est en annexe (fin du document).

## 3. Caisses

Prix en pièces, et temps de jeu pour se les offrir (cycle 4,6 min ; « bonne » = parties à 118 pièces ; « 2X COINS » =
game pass) :

| Caisse | Prix avant -> après | Avant : parties, temps | Après : parties typiques | Après : temps | Après : bonnes parties | Après : avec 2X COINS |
|---|---|---|---|---|---|---|
| STARTER CRATE | 250 -> **300** | 2,6 ; 12 min | 5,6 | **26 min** | 11 min | 13 min |
| OUTLAW CRATE | 800 -> **1 500** | 8,4 ; 39 min | 27,8 | **2 h 08** | 58 min | 1 h 04 |
| BOUNTY CRATE | 2 000 -> **4 000** | 21 ; 1 h 37 | 74 | **5 h 41** | 2 h 36 | 2 h 50 |
| LEGEND VAULT | 5 000 -> **10 000** | 53 ; 4 h 02 | 185 | **14 h 12** | 6 h 30 | 7 h 06 |
| CHRISTMAS CRATE (événement) | 1 500 -> **15 000** | 16 ; 1 h 13 | 278 | **21 h 18** | 9 h 45 | 10 h 39 |
| CHRISTMAS CRATE X2 | (n'existait pas) | | jamais achetable | | | |

Tous les skins viennent des caisses, sauf :
- le passe (skins de base, camos cachés, couteaux du passe, **WYRMFIRE**) ;
- le skin de départ Service ;
- l'offre STARTER PACK (couteau Rookie).

Le WYRMFIRE n'est plus dans aucune caisse ni dans le skin shop.

**Doublons** : un objet déjà possédé est rendu en pièces, selon sa rareté.

| Rareté | Avant | Après | Skin shop (pays restreints) avant -> après |
|---|---|---|---|
| STANDARD | 40 | **20** | 150 -> 300 |
| UNCOMMON | 90 | **50** | 400 -> 750 |
| RARE | 220 | **120** | 1 000 -> 2 000 |
| EPIC | 600 | **350** | 2 500 -> 5 000 |
| LEGENDARY | 1 500 | **900** | 6 000 -> 12 000 |
| MYTHIC | 3 500 | **2 000** | 14 000 -> 25 000 |

Un HOLLYQUILL n'est jamais en double : un joueur qui l'a déjà ne peut plus le tirer, et sa part va aux autres objets.

**Une caisse n'est jamais rentable.** Pièces rendues en moyenne par une caisse **si on possède déjà tout**
(somme chance x doublon), comparées au prix :

| Caisse | Avant | Après |
|---|---|---|
| STARTER CRATE | 105 sur 250 (42 %) | **57 sur 300 (19,1 %)** |
| OUTLAW CRATE | 288 sur 800 (36 %) | **165 sur 1 500 (11,0 %)** |
| BOUNTY CRATE | 755 sur 2 000 (38 %) | **440 sur 4 000 (11,0 %)** |
| LEGEND VAULT | 1 540 sur 5 000 (31 %) | **900 sur 10 000 (9,0 %)** |
| CHRISTMAS CRATE | 319 sur 1 500 (21 %) | **162 sur 15 000 (1,1 %)** |
| CHRISTMAS CRATE X2 | - | **204 (1,4 % du prix de la CHRISTMAS CRATE)** |

**Skin shop** (seulement dans les pays où les caisses payantes sont interdites ; les skins source « caisse », et les
skins de Noël sauf HOLLYQUILL tant que l'événement dure) : le prix direct est 4 à 14 fois moins cher que le coût
moyen pour tomber sur CET objet par les caisses (par exemple EPIC 5 000 contre ≈ 33 000 en OUTLAW CRATE). C'est voulu :
ces joueurs ne peuvent pas acheter de caisse. Le WYRMFIRE n'y est pas.

**Chances** (affichées dans le jeu AVANT tout achat, et recalculées quand un objet devient impossible à obtenir :
HOLLYQUILL épuisé, ou pas encore installé). **Chaque objet d'une rareté a la même part** de la chance de cette
rareté. Chaque caisse fait bien 100 % (et la somme des chances par objet aussi).

### STARTER CRATE (300 pièces, 20 R$)

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **EPIC** (3 %) | Gold | 0,75 % |
|  | Cyber | 0,75 % |
|  | couteau Toxic | 0,75 % |
|  | couteau Royal | 0,75 % |
| **RARE** (17 %) | Carbon | 3,4 % |
|  | Heritage | 3,4 % |
|  | couteau Cobra | 3,4 % |
|  | couteau Ruby | 3,4 % |
|  | couteau Glacier | 3,4 % |
| **UNCOMMON** (35 %) | Desert Tan | 7 % |
|  | Arctic | 7 % |
|  | couteau Navy | 7 % |
|  | couteau Rustbelt | 7 % |
|  | couteau Bone | 7 % |
| **STANDARD** (45 %) | Stock | 15 % |
|  | couteau Graphite | 15 % |
|  | couteau Field Olive | 15 % |
| **Total** | 17 objets | **100 %** |

### OUTLAW CRATE (1 500 pièces, 99 R$)

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **LEGENDARY** (4 %) | Void | 1 % |
|  | Gaia | 1 % |
|  | couteau Inferno | 1 % |
|  | couteau Gilded Edge | 1 % |
| **EPIC** (18 %) | Gold | 4,5 % |
|  | Cyber | 4,5 % |
|  | couteau Toxic | 4,5 % |
|  | couteau Royal | 4,5 % |
| **RARE** (38 %) | Carbon | 7,6 % |
|  | Heritage | 7,6 % |
|  | couteau Cobra | 7,6 % |
|  | couteau Ruby | 7,6 % |
|  | couteau Glacier | 7,6 % |
| **UNCOMMON** (40 %) | Desert Tan | 8 % |
|  | Arctic | 8 % |
|  | couteau Navy | 8 % |
|  | couteau Rustbelt | 8 % |
|  | couteau Bone | 8 % |
| **Total** | 18 objets | **100 %** |

### BOUNTY CRATE (4 000 pièces, 249 R$)

(MYTHIC : 7 objets au lieu de 8 depuis que le WYRMFIRE n'y est plus.)

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **MYTHIC** (5 %) | RGX Cyber | 0,71 % |
|  | RGX Crimson | 0,71 % |
|  | RGX Cobalt | 0,71 % |
|  | RGX Gold | 0,71 % |
|  | RGX Violet | 0,71 % |
|  | Water Gun | 0,71 % |
|  | couteau Phantom | 0,71 % |
| **LEGENDARY** (18 %) | Void | 4,5 % |
|  | Gaia | 4,5 % |
|  | couteau Inferno | 4,5 % |
|  | couteau Gilded Edge | 4,5 % |
| **EPIC** (37 %) | Gold | 9,25 % |
|  | Cyber | 9,25 % |
|  | couteau Toxic | 9,25 % |
|  | couteau Royal | 9,25 % |
| **RARE** (40 %) | Carbon | 8 % |
|  | Heritage | 8 % |
|  | couteau Cobra | 8 % |
|  | couteau Ruby | 8 % |
|  | couteau Glacier | 8 % |
| **Total** | 20 objets | **100 %** |

### LEGEND VAULT (10 000 pièces, 599 R$)

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **MYTHIC** (20 %) | RGX Cyber | 2,86 % |
|  | RGX Crimson | 2,86 % |
|  | RGX Cobalt | 2,86 % |
|  | RGX Gold | 2,86 % |
|  | RGX Violet | 2,86 % |
|  | Water Gun | 2,86 % |
|  | couteau Phantom | 2,86 % |
| **LEGENDARY** (40 %) | Void | 10 % |
|  | Gaia | 10 % |
|  | couteau Inferno | 10 % |
|  | couteau Gilded Edge | 10 % |
| **EPIC** (40 %) | Gold | 10 % |
|  | Cyber | 10 % |
|  | couteau Toxic | 10 % |
|  | couteau Royal | 10 % |
| **Total** | 15 objets | **100 %** |

### CHRISTMAS CRATE (15 000 pièces, 799 R$, jusqu'au 6 janvier 2027)

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **LIMITED** (0,2 %) | Hollyquill | 0,2 % |
| **LEGENDARY** (5 %) | Frostbite | 5 % |
| **EPIC** (15 %) | Candy Cane | 7,5 % |
|  | couteau Aurora | 7,5 % |
| **RARE** (34,8 %) | couteau Tinsel | 17,4 % |
|  | couteau Evergreen | 17,4 % |
| **UNCOMMON** (45 %) | couteau Peppermint | 22,5 % |
|  | couteau Gingerbread | 22,5 % |
| **Total** | 8 objets | **100 %** |

### CHRISTMAS CRATE X2 (jamais achetable : cadeau du jour 10 pendant Noël)

Mêmes 8 objets. Le HOLLYQUILL passe à 0,4 % (x2) et le FROSTBITE à 10 % (x2) ; les EPIC ne changent pas ; il y a
moins de communs.

| Rareté (chance) | Objet | Chance de l'objet |
|---|---|---|
| **LIMITED** (0,4 %) | Hollyquill | 0,4 % |
| **LEGENDARY** (10 %) | Frostbite | 10 % |
| **EPIC** (15 %) | Candy Cane | 7,5 % |
|  | couteau Aurora | 7,5 % |
| **RARE** (34,6 %) | couteau Tinsel | 17,3 % |
|  | couteau Evergreen | 17,3 % |
| **UNCOMMON** (40 %) | couteau Peppermint | 20 % |
|  | couteau Gingerbread | 20 % |
| **Total** | 8 objets | **100 %** |

## 4. HOLLYQUILL : 100 exemplaires dans tout le jeu

- Sources : la CHRISTMAS CRATE (0,2 %, en moyenne 1 caisse sur 500) et la CHRISTMAS CRATE X2 du cadeau du jour 10
  (0,4 %, en moyenne 1 sur 250). Avant : 0,5 %, 1 sur 200.
- **Chance d'avoir au moins un HOLLYQUILL en ouvrant N caisses** :

| N caisses ouvertes | CHRISTMAS CRATE (0,2 %) | CHRISTMAS CRATE X2 (0,4 %) | (avant : 0,5 %) |
|---|---|---|---|
| 1 | 0,20 % | 0,40 % | 0,50 % |
| 10 | 1,98 % | 3,93 % | 4,89 % |
| 100 | 18,14 % | 33,02 % | 39,42 % |

- Un joueur connecté tous les jours reçoit 2 caisses X2 d'ici la fin de l'événement (jours 10 et 20) : environ
  **0,8 %** de chance d'avoir un HOLLYQUILL par ce chemin.
- Pour que les 100 exemplaires partent, il faudrait ouvrir ≈ 50 000 caisses normales (ou 25 000 X2) : en pratique ils
  ne partiront pas tous. C'est voulu (« très très rare »).
- Le compteur est commun à tous les serveurs (DataStore `SS_Limites_v1`) et réservé par UpdateAsync, donc **jamais
  de 101e**, même si deux joueurs ouvrent en même temps.
- Chaque exemplaire porte « CHRISTMAS 2026  #37 / 100 ».
- Quand les 100 sont partis, sa part de chance va aux autres objets de la caisse (affiché), et le cadeau du jour 10
  redevient la BOUNTY CRATE.
- **Date de fin** de l'événement : `C.NOEL.FIN` = 6 janvier 2027 à 00:00 UTC. À confirmer par le user.
- Après cette date, la caisse n'est plus vendue ni donnée ; celles déjà gagnées (normales ou X2) restent ouvrables.
- La CHRISTMAS CRATE en pièces : 15 000 pièces = 21 h 18 de jeu typique (10 h 39 avec 2X COINS). Un joueur à 1 h par
  jour atteint 15 000 pièces vers le **jour 17** (28 décembre ; jeu + pièces du passe gratuit + connexion, sans rien
  dépenser d'autre), vers le jour 10 avec 2X COINS : d'ici au 6 janvier (25 jours, ≈ 23 000 pièces) il peut s'en offrir
  **une**. Le chemin le plus courant reste la X2 du jour 10.

## 5. Récompenses de connexion (10 jours)

Une récompense par jour (UTC). Un jour raté ne remet rien à zéro (on reprend au jour suivant de la série). Après le
10e jour, on recommence au 1er.

| Jour | Avant | Après |
|---|---|---|
| 1 | 100 pièces | 50 pièces |
| 2 | 150 pièces | 75 pièces |
| 3 | STARTER CRATE | STARTER CRATE |
| 4 | 200 pièces | 100 pièces |
| 5 | +250 XP | +300 XP |
| 6 | OUTLAW CRATE | 125 pièces |
| 7 | 300 pièces | OUTLAW CRATE |
| 8 | +400 XP | +500 XP |
| 9 | 400 pièces | 200 pièces |
| **10** | **BOUNTY CRATE + 500 pièces** (pendant Noël : CHRISTMAS CRATE + 500) | **BOUNTY CRATE + 250 pièces** (pendant Noël, tant qu'il reste des HOLLYQUILL : **CHRISTMAS CRATE X2 + 250**) |

**Total sur 10 jours** : 800 pièces (avant 1 650) + 800 XP (avant 650) + STARTER + OUTLAW + BOUNTY (ou X2). En
comptant les caisses à leur prix : **6 600 pièces** (avant 4 700), soit 94 % de ce que rapporte 1 h de jeu par jour
pendant 10 jours (avant : 38 %). La BOUNTY CRATE du jour 10 pèse à elle seule 4 000 des 6 600.

## 5 bis. Quêtes (2026-12-23)

Catalogue et chiffres : `ReplicatedStorage.QuetesCommun`. Serveur : `ServerScriptService.Quetes`. Menu : `ClientLobby/Quetes`.

| | Quêtes | Récompenses | Bonus si les 3 sont faites |
|---|---|---|---|
| Jour (minuit UTC) | 3, les mêmes pour tous | 75 à 120 pièces + 100 à 150 XP chacune (≈ 290 pièces par jour) | 1 STARTER CRATE |
| Semaine (lundi, minuit UTC) | 3 | 350 à 450 pièces + 500 XP chacune (≈ 1 200 pièces) | 1 OUTLAW CRATE |
| Revolvers (sans limite de temps) | 4 : tous les COMMON sauf celui du départ | le Sheriff | |

- Revolvers : Service = finir 3 parties, Frontier = 40 kills, Marshal = 20 kills à la tête, Ironclad = 3 fois dans les 3 premiers,
  Tactical = 10 kills au couteau. Ils ne sont **plus dans le passe** : paliers gratuits 3, 6, 10 et 15 = 300 pièces, 2 STARTER,
  1 OUTLAW, 2 STARTER. Qui avait déjà réclamé un de ces paliers garde son Sheriff.
- Jamais multipliées par le VIP ni par 2X COINS. Podium et victoire : pas en classé (à deux, on est toujours dans les 3 premiers).
- Quêtes finies et pas réclamées au changement de jour ou de semaine : payées toutes seules.
- Tout faire rapporte environ 3 200 pièces par semaine, et 4 000 XP sur les 79 800 du passe : un coup de pouce, pas un raccourci.

## 6. Mode classé

- Duel 1 contre 1 entre vrais joueurs, premier à 7 kills (4 min au plus ; égalité = nul).
- Débloqué au palier 5 du passe (≈ 7 parties).
- **Fermé jusqu'à `C.CLASSE.OUVERTURE`** : **2027-01-07 à 17:00 UTC (18:00 en France)**, décidé par le user le 2026-12-23
  (« remets en ouverture dans 15 jours »). Compte à rebours partout (« RANKED OPENS IN 10 DAYS »). Les admins peuvent y entrer avant (tests).
- Récompenses : duel fini 20 pièces + 60 XP ; duel gagné +35 pièces + 80 XP (avant 30 / +60 pièces).
  Le bonus du jour (XP x2) et le game pass 2X COINS s'appliquent aussi.
- Points RP façon Elo :
  - départ 1 000 ;
  - K = 40, et 60 pour les 5 premiers duels ;
  - gagner contre plus fort rapporte plus, et perdre fait vraiment perdre des points.

| Rang | RP min |
|---|---|
| IRON | 0 |
| BRONZE | 700 |
| SILVER | 1 000 |
| GOLD | 1 300 |
| PLATINUM | 1 600 |
| DIAMOND | 1 900 |
| SIXSHOOTER | 2 200 |

Chaque rang sauf SIXSHOOTER a 3 divisions (III -> II -> I).

## 7. Produits Robux (cosmétiques seulement)

> **Prix en Robux remplacés le 2026-12-22** : voir « Prix de lancement en Robux » en haut du fichier.

| Produit | Contenu | Robux avant -> après | Pièces par Robux (avant -> après) |
|---|---|---|---|
| Pocket of Coins | 800 pièces (avant 500) | 49 | 10,2 -> **16,3** |
| Bag of Coins | 1 700 pièces (avant 1 200) | 99 | 12,1 -> **17,2** |
| Sack of Coins | 3 600 pièces (avant 2 800) | 199 | 14,1 -> **18,1** |
| Chest of Coins | 8 500 pièces (avant 7 500) | 449 | 16,7 -> **18,9** |
| Mountain of Coins | 18 000 pièces (avant 17 000) | 899 | 18,9 -> **20,0** |
| Premium Pass | piste premium du passe | 399 | |
| Premium Pass + 10 Tiers | premium + 10 paliers | 649 | |
| +1 Tier | 1 palier | 35 | |
| +10 Tiers | 10 paliers | 279 | |
| Starter Crate | 1 caisse (300 pièces) | 20 | 12,5 -> **15,0** |
| Outlaw Crate | 1 caisse (1 500 pièces) | 65 -> **99** | 12,3 -> **15,2** |
| Bounty Crate | 1 caisse (4 000 pièces) | 160 -> **249** | 12,5 -> **16,1** |
| Legend Vault | 1 caisse (10 000 pièces) | 399 -> **599** | 12,5 -> **16,7** |
| Christmas Crate | 1 caisse (15 000 pièces), pendant Noël | 119 -> **799** | 12,6 -> **18,8** |
| Starter Pack | 1 500 pièces + Outlaw Crate + couteau Rookie (une fois) | 99 | 23 -> **30** (valeur en pièces 3 000) |
| 2X Coins (game pass) | pièces gagnées en jouant x2 | 299 | |

Cohérence packs / caisses : pour s'offrir le prix en pièces d'une caisse avec les packs les moins chers, il faut
Starter 49 R$ (le plus petit pack, qui donne 2,7 caisses), Outlaw 98 R$, Bounty 245 R$, Vault 547 R$, Christmas 842 R$ ; les caisses en Robux coûtent 20 / 99 / 249 /
599 / 799 R$. Les deux chemins sont donc à moins de 10 % l'un de l'autre (avant, l'OUTLAW et la BOUNTY en Robux étaient 18 à 34 %
moins chères que les mêmes pièces en packs). La CHRISTMAS CRATE est maintenant dans la même ligne (799 R$ en caisse contre 842 R$ en packs ; au prix de départ
25 000 pièces / 249 R$, elle était 5 fois moins chère en Robux qu'en packs).

Passe en Robux : les 49 paliers à acheter coûtent 4 x « +10 Tiers » + 9 x « +1 Tier » = 1 431 R$, ou 5 x « +10 Tiers »
= 1 395 R$ (le palier en trop est rendu en 500 pièces) ; avec le Premium Pass : ≈ 1 794 R$ pour tout.

Règles :
- **Jamais payé sans recevoir, jamais reçu deux fois** : chaque reçu est noté dans la sauvegarde du joueur
  (`recus[PurchaseId]`) AVANT de répondre « accordé » à Roblox. Si l'écriture rate, Roblox reproposera le reçu plus
  tard.
- Premium déjà possédé -> **6 000 pièces** (`PIECES_PREMIUM_DOUBLE`, 15 pièces par Robux). Paliers au-delà de 50 -> **500 pièces** chacun
  (`PIECES_PALIER_EN_TROP`, 14 pièces par Robux).
- La CHRISTMAS CRATE X2 n'a pas de produit : elle ne s'achète jamais (`gagnable = true`, ni pièces ni Robux).
- **Objets aléatoires payants** (caisses, paliers, Starter Pack) : les chances sont affichées avant l'achat, et ces
  produits sont cachés aux joueurs des pays où c'est interdit (`PolicyService:GetPolicyInfoForPlayerAsync`,
  `ArePaidRandomItemsRestricted`). Ces joueurs ne peuvent pas acheter de caisse avec des pièces non plus, mais
  achètent certains skins directement en pièces (colonne `direct` de `C.RARETES`, voir section 3).
- Les prix en Robux du code (`C.PRODUITS`) doivent être les mêmes que ceux des produits côté Roblox : les 4 caisses
  (Outlaw 99, Bounty 249, Vault 599, Christmas 799) et les descriptions des 5 packs de pièces (800 / 1 700 / 3 600 /
  8 500 / 18 000) + des 2 Premium (Wyrmfire au palier 50) ont été **mis à jour par Open Cloud le 2026-12-12**
  (relu ensuite : les 15 produits collent au code).

## 8. Contrôles faits et points tranchés (2026-12-12)

**Contrôles passés** (script sur le fichier du dépôt) :
- les 6 caisses ont des chances qui font **100 %** par rareté (45+35+17+3 ; 40+38+18+4 ; 40+37+18+5 ; 40+40+20 ;
  0,2+5+15+34,8+45 ; 0,4+10+15+34,6+40) ET par objet ;
- chaque rareté d'une caisse a au moins un objet, et chaque objet d'une caisse a une rareté qui a une chance ;
- les deux pistes du passe ont **50 entrées** ; tous les objets cités existent dans `C.OBJETS` ; aucun objet en
  double dans le passe ; aucun objet à la fois en caisse et dans le passe ; aucune caisse dans la piste premium ;
- tous les objets « passe » sont dans une piste, tous les objets « caisse » ou « noel » sont dans une caisse, le
  WYRMFIRE n'est dans aucune caisse ;
- aucune caisse n'est rentable (retour maximal 19,1 %, STARTER) ;
- tous les produits Robux ont un ID ; les 5 caisses en Robux visent une caisse qui existe ;
- 56 objets dans le catalogue, avant comme après.

**Points tranchés le 2026-12-12** (aucun n'était une erreur de données) :
1. **CHRISTMAS CRATE, pièces contre Robux** : DÉCIDÉ, **15 000 pièces et 799 R$** (avant 25 000 pièces / 249 R$, soit
   100 pièces par Robux ; maintenant ≈ 19, comme les packs et la LEGEND VAULT 10 000 / 599). Le HOLLYQUILL reste à
   0,2 %, donc toujours « très très rare ». Un joueur à 1 h par jour peut s'en offrir une vers le jour 17.
2. **Cadeaux de connexion** (6 600 pièces par cycle de 10 jours, caisses au prix, soit 94 % de 1 h de jeu par jour ;
   avant 38 % ; le jour 10 en fait 61 %) : DÉCIDÉ, **gardés tels quels** (le jour 10 est le grand jour de la série).
3. **Trous dans les pistes** : DÉCIDÉ. Gratuite, trou bouché : **palier 47 = OUTLAW CRATE** (au lieu de 300 pièces ; le
   trou 44 -> 50 de 6,9 h n'existe plus). Premium : **palier 25 = 400 pièces** (au lieu de 200 ; pas de caisse, car le
   Premium Pass ne doit rien avoir d'aléatoire ; le trou d'objets 20 -> 30 de 9,8 h reste, avec ces 400 pièces au
   milieu).
4. **Paliers en Robux** (35 R$ / 279 R$) alors que le passe est 2,2 fois plus long : DÉCIDÉ, **inchangés exprès**.
5. **Remboursements en pièces** : DÉCIDÉ, **Premium déjà possédé = 6 000 pièces** (15 par Robux) et **palier en trop =
   500 pièces** (14 par Robux), proches de la valeur des packs (16 à 20).
6. **STARTER PACK = même prix que l'OUTLAW CRATE (99 R$)** : DÉCIDÉ, **gardé** (c'est l'offre de départ : 3 000
   pièces de valeur, 30 pièces par Robux contre 20 au mieux en packs).
7. **XP** : le plafond de kills payés passe de 25 à 20, donc l'XP d'une partie à plus de 20 kills baisse (630 -> 530
   au maximum). DÉCIDÉ : le commentaire de `C.ECO` le dit maintenant.

**Encore à surveiller** :
- **HOLLYQUILL** : à 0,2 % les 100 exemplaires ne partiront pas (voir section 4). Au mieux quelques-uns pour toute
  la durée de l'événement, selon le nombre de joueurs.

## Annexe : les 50 paliers du passe (SEASON 1)

(2026-12-23) Ce tableau est ancien. Les 50 paliers en vigueur : `docs/economie_v7/tableau_passe.md` (colonnes « après »), sauf les paliers
gratuits 3, 6, 10 et 15, changés le même jour (section 5 bis).

| Palier | Piste gratuite | Piste premium |
|---|---|---|
| 1 | 50 pièces | 150 pièces |
| 2 | STARTER CRATE | 50 pièces |
| 3 | skin Frontier | 50 pièces |
| 4 | 75 pièces | 75 pièces |
| 5 | 75 pièces | couteau Sovereign |
| 6 | skin Marshal | 75 pièces |
| 7 | 100 pièces | 75 pièces |
| 8 | STARTER CRATE | 100 pièces |
| 9 | 100 pièces | 100 pièces |
| 10 | skin Ironclad | skin Sakura |
| 11 | 100 pièces | 100 pièces |
| 12 | OUTLAW CRATE | 100 pièces |
| 13 | 125 pièces | 100 pièces |
| 14 | couteau Ranger | 125 pièces |
| 15 | skin Tactical | couteau Venom |
| 16 | 125 pièces | 125 pièces |
| 17 | STARTER CRATE | 125 pièces |
| 18 | 150 pièces | 125 pièces |
| 19 | 150 pièces | 150 pièces |
| 20 | skin Sunset | skin Jade |
| 21 | 150 pièces | 150 pièces |
| 22 | STARTER CRATE | 150 pièces |
| 23 | 175 pièces | 150 pièces |
| 24 | OUTLAW CRATE | 150 pièces |
| 25 | couteau Sandstorm | 400 pièces |
| 26 | 175 pièces | 150 pièces |
| 27 | 200 pièces | 150 pièces |
| 28 | STARTER CRATE | 175 pièces |
| 29 | 200 pièces | 175 pièces |
| 30 | BOUNTY CRATE | skin Damascus |
| 31 | 200 pièces | 175 pièces |
| 32 | 225 pièces | 175 pièces |
| 33 | OUTLAW CRATE | 175 pièces |
| 34 | 225 pièces | 175 pièces |
| 35 | couteau Midnight | couteau Nebula |
| 36 | 250 pièces | 200 pièces |
| 37 | STARTER CRATE | 200 pièces |
| 38 | 250 pièces | 200 pièces |
| 39 | 250 pièces | 200 pièces |
| 40 | BOUNTY CRATE | skin Obsidian Ember |
| 41 | 275 pièces | 200 pièces |
| 42 | OUTLAW CRATE | 200 pièces |
| 43 | 275 pièces | 225 pièces |
| 44 | couteau Ember | 225 pièces |
| 45 | 300 pièces | couteau Solar Flare |
| 46 | 300 pièces | 225 pièces |
| 47 | OUTLAW CRATE | 250 pièces |
| 48 | 350 pièces | 250 pièces |
| 49 | 350 pièces | 250 pièces |
| 50 | LEGEND VAULT + 500 pièces | skin Wyrmfire |
