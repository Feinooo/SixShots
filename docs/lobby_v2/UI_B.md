# UI-B : INVENTORY, BATTLE PASS, DAILY REWARDS, SHOP (LOBBY v2 « façon Arène »)

2026-12-12. Fichiers : `src/StarterPlayerScripts/ClientLobby/Inventaire.lua`, `Passe.lua`, `Connexion.lua`,
`Boutique.lua` (réécrits en entier). Contrat : `docs/lobby_v2/CONTRAT_UI_V2.md` §4 (UI-B) et §5.
Rien d'autre n'a été touché (pas de Studio, pas de git, pas d'upload).

## Ce que fait chaque écran (juste milieu : une chose principale, de l'air, le détail au clic)

- **INVENTORY** (1180 x 720) : onglets SHERIFF / KNIFE / CRATES (`S.onglets`, pastille rouge = caisses à ouvrir).
  À gauche le héros : l'arme choisie en grand qui tourne (glisser pour la faire tourner), son nom, sa rareté, UN
  bouton (EQUIP vert / EQUIPPED gris / bouton bleu « où l'avoir » : SEE CRATES, OPEN BATTLE PASS, OPEN SKIN SHOP...
  / LOCKED). Le détail n'existe que pour la carte choisie : « HOW TO GET: » + d'où ça vient, ou la marque
  d'exemplaire « CHRISTMAS 2026  #37 / 100 ». HOLLYQUILL : « BUNDLE: SHERIFF + KNIFE » + EQUIP + **EQUIP BOTH** (or).
  À droite la grille `S.carteObjet` : équipée, possédées (de la plus rare à la plus commune), puis verrouillées ;
  pastille EQUIPPED en haut à droite ; carte choisie = `selection = true`. Onglet KNIFE : `genre = "Knife"` (couteau
  assorti d'un skin et Classic). Onglet CRATES : héros = la caisse choisie (image, badge X2 pour `NoelX2`, YOU HAVE n,
  OPEN -> panneau « caisses ») ; rien à ouvrir = message + BATTLE PASS / SEE CRATES.
- **BATTLE PASS** (1180 x 720) : en haut le palier en gros, SEASON 1 (+ PREMIUM), la barre d'XP, deux chiffres qui
  rassurent (« 1,016 » XP TO NEXT TIER, « +150 » XP PER MATCH = fin de partie + 6 kills + 2 têtes d'après `C.ECO`,
  doublé pendant le DOUBLE XP), la ligne DOUBLE XP, CLAIM ALL. Au milieu la frise des 50 paliers (premium en haut sur
  bande dorée, gratuit en bas, trait de progression et ronds numérotés ; flèches < >), centrée sur le palier actuel à
  l'ouverture. Clic sur une carte : réclamer ; sinon une caisse -> ses chances ; sinon un message.
  **À droite, fixe, la carte OBJECTIF** (cadre doré) : « TIER 50 », « PREMIUM », le WYRMFIRE 3D qui tourne, son nom,
  MYTHIC, « ONLY IN THE BATTLE PASS » ; un clic dessus fait défiler la frise jusqu'au 50 (petit flash sur la case).
  En bas de cette carte, discret : GET PREMIUM R$ + PREMIUM + 10 TIERS (plus petit) si pas premium ; +1 TIER /
  +10 TIERS si premium ; CLAIM au palier 50 ; CLAIMED ensuite (+ pastille OWNED). Le palier 50 premium a aussi un
  anneau doré dans la frise. Gardés : bandeau « TIER 13 UNLOCKED - claim your reward! », message du bonus, écran des
  gains (`Boutique.ecranGains`), achats aléatoires par la fiche (`Boutique.ficheAchat`).
- **DAILY REWARDS** (1100 x 680) : phrase + pilule « DAY 3 OF 10 ». Les 10 jours en 2 rangées de 5 (passés cochés et
  assombris, TODAY doré, NEXT bleu, le 10e doré). À droite **le jour 10 en grand** : pendant Noël et tant qu'il
  reste des HOLLYQUILL, la CHRISTMAS CRATE X2 (image de la caisse de Noël + badge X2, « 2X HOLLYQUILL CHANCE »,
  +250 pièces, bouton ODDS -> `ctx.ouvrir("caisses", { caisse = "NoelX2", cotes = true })`, cadre rouge/or/vert) ;
  sinon la BOUNTY CRATE (cadre or). Lu dans `C.CONNEXION[10]` (`.noel`). En bas : NEXT GIFT IN + compte à rebours
  (`S.compteARebours`), la ligne « Miss a day? ... », OPEN CRATE (si une caisse vient d'être reçue), COLLECT! / OK.
  Ouverture automatique (cx.vu == false), action Jour, case qui saute + étincelles + son, VuJour à la fermeture.
- **SHOP** (1180 x 720) : 4 onglets COINS / PASS / CRATES / OFFERS (CRATES -> SKIN SHOP si `Et.restreint()` ; la
  barre est refaite si ça change), solde en haut à droite. COINS : 5 grosses cartes (tas de pièces, montant, R$ en
  vert, « +10% MORE » / BEST VALUE calculés depuis `C.PRODUITS`). PASS : grande carte PREMIUM PASS (le Wyrmfire en
  héros, TIER 50, ONLY IN THE BATTLE PASS, les 4 autres skins premium en petit, « + 4 knives and ... coins! », GET
  PREMIUM ou PREMIUM ACTIVE) + PREMIUM + 10 TIERS / +1 TIER / +10 TIERS + OPEN BATTLE PASS. CRATES : une carte par
  caisse en Robux, prix + **ODDS côte à côte** ; la CHRISTMAS CRATE d'abord, plus large, cadre festif, VERY RARE,
  HOLLYQUILL LEFT x / 100. OFFERS : STARTER PACK (une fois) et 2X COINS. SKIN SHOP : `S.carteObjet` + prix en
  pièces + BUY / NEED x / OWNED (action AcheterDirect, confirmation). Tous les prix viennent de `C`.
  Règle Roblox : tout produit `aleatoire` passe par la fiche d'achat (contenu + chances de chaque caisse, BUY grisé
  tant que les chances ne sont pas chargées). Le palier « en trop » de la fiche lit `C.ECO.PIECES_PALIER_EN_TROP`.
  Gardés : `M.ecranGains`, `M.ficheAchat`, les alias d'onglets (`{ onglet = "COINS" }` du HUD), l'écran THANK YOU
  (événement « achat », mis de côté pendant un match) et la fin d'achat du game pass 2X COINS.

## Style utilisé (Style.lua de UI-A, vérifié dans le fichier)

S.titre, S.panneauSombre, S.boutonVert/Bleu/Or/Gris, S.desactiver, S.onglets, S.carteObjet (props Size, Position,
etat, surClic + `genre = "Knife"` et `selection` que UI-A a ajoutés), S.badge, S.compteARebours, S.pastilleRarete,
S.apercuArme, S.icPiece, S.img. Chaque module garde un petit secours si une fonction manquait. Les boutons sont posés
dans un cadre « support » (c'est lui qu'on déplace / cache) ; leur texte change seulement par `S.desactiver` ; il
rétrécit tout seul s'il est trop long (traductions). Les cartes « à réclamer » pulsent avec l'état `areclamer`
de `S.carteObjet`.

## À vérifier en Play

1. Passe : la frise s'ouvre centrée sur le palier actuel, les flèches et le clic sur la carte OBJECTIF défilent au
   bon endroit (conversion CanvasPosition / UIScale reprise de la v1), aussi au doigt.
2. Petit écran (téléphone 800 x 360, UIScale 0,62) : le Wyrmfire de la carte OBJECTIF reste lisible (il a le moins de
   place quand PREMIUM + 10 TIERS est affiché), la grille 2 x 5 des jours, les cartes de la boutique.
3. Cartes : pastille EQUIPPED (inventaire), « +500 » (palier 50 gratuit), anneau doré du palier 50 premium : bien
   au-dessus de la carte, et le cadenas de `S.carteObjet` pas caché.
4. Inventaire : onglet KNIFE montre bien les couteaux (et « Classic ») ; EQUIP BOTH équipe le Sheriff ET le couteau
   HOLLYQUILL ; le glisser fait tourner l'arme.
5. Jours : arrivée avec un cadeau pas vu -> le panneau s'ouvre seul, la case saute, COLLECT! ; à la fermeture le
   cadeau est marqué vu. Pendant Noël le jour 10 = CHRISTMAS CRATE X2 et ODDS ouvre ses chances.
6. Boutique : ODDS de chaque caisse, fiche d'achat des paliers / Starter Pack (BUY grisé puis actif), THANK YOU après
   un achat, SKIN SHOP en forçant `restr`.

## Remarques pour le pilote

- `S.carteObjet` écrit la marque d'exemplaire du HOLLYQUILL sur la carte elle-même (choix de UI-A) ; le contrat
  voulait cette marque seulement dans le détail de la carte choisie (c'est le cas dans le héros de l'inventaire).
- Le HUD (pilule des pièces) ouvre la boutique avec `{ onglet = "COINS" }` : toujours reconnu.

## Nouveaux textes anglais (à ajouter aux 16 dictionnaires + `docs/traduction/textes_source.lua`)

| Texte | Où |
|---|---|
| `XP TO NEXT TIER` | passe, sous le chiffre de gauche |
| `XP PER MATCH` | passe, sous le chiffre de droite |
| `ONLY IN THE BATTLE PASS` | passe (carte OBJECTIF), boutique (carte PREMIUM PASS) |
| `EQUIP BOTH` | inventaire, bouton du HOLLYQUILL |
| `BUNDLE: SHERIFF + KNIFE` | inventaire, détail du HOLLYQUILL (même texte que UI-C) |
| `NEXT GIFT IN` | récompenses de connexion, devant le compte à rebours |
| `VERY RARE` | boutique, ruban de la CHRISTMAS CRATE |
| `CHRISTMAS CRATE X2` | nom de la caisse `NoelX2` (LobbyCommun), affiché au jour 10 et dans l'inventaire |
| `2X HOLLYQUILL CHANCE` | accroche de `NoelX2` (LobbyCommun), affichée au jour 10 et dans l'inventaire |

Tous les autres textes de ces 4 écrans existent déjà dans les dictionnaires (vérifié sur `fr.lua`). Les chiffres
seuls (« 1,016 », « +150 », « +500 », « R$ 399 ») n'ont rien à traduire.
