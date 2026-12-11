# Contrat : les MENUS du lobby (interfaces Roblox, Luau) — 2026-12-11

Le jeu « SixShot Revolvers » (FPS revolver + couteau sur Roblox, joué surtout par des enfants, PC + téléphone)
reçoit un **lobby où l'on marche** avec économie : pièces, passe de combat 50 paliers, caisses de skins, récompenses
de connexion, boutique Robux, mode classé, classements. Le serveur et le catalogue sont écrits. **Toi, tu écris des
menus** : des ModuleScripts clients, enfants du LocalScript `ClientLobby`.

## 1. Lis d'abord (dans cet ordre)
1. `src/ReplicatedStorage/LobbyCommun.lua` : LE catalogue (raretés, objets, caisses + chances, passe, connexion,
   produits Robux, rangs, fonctions `chances`, `rangDe`, `texteRecompense`, `formater`, `formaterPct`...).
2. `src/StarterPlayerScripts/ClientLobby.client.lua` (le chargeur, `ctx`), puis ses modules
   `ClientLobby/Style.lua` (DA, outils, raretés, sons, images, aperçu 3D des armes), `ClientLobby/Etat.lua`
   (état du joueur, actions, événements, achats), `ClientLobby/Panneaux.lua` (panneaux, toast, confirmation).
3. `src/ServerScriptService/Economie.lua` (ce que fait chaque action côté serveur, `E.publier` = le JSON d'état) et
   `src/ServerScriptService/Classe.lua` (mode classé).
4. Pour la DA : `src/StarterPlayerScripts/ArenaMenu.client.lua` (menus actuels : LOADOUT, classements, réglages)
   et la carte d'arme du HUD dans `ArenaJeu.client.lua` (`majCarteArme`, ~ligne 1980). Même style.

## 2. Règles (toutes obligatoires)
- Textes du jeu en **anglais**, simples, lisibles par un enfant de 8 ans. Commentaires du code en **français**.
- **Aucun emoji**, aucune icône-emoji, aucun caractère spécial décoratif dans les textes.
- **PC et téléphone** : tout se fait au doigt (boutons >= 44 px de haut sur tactile, `S.tactile()`), rien de caché
  derrière un survol, listes qui défilent (`S.defilante`), panneaux en échelle (pas de positions en pixels qui
  sortent de l'écran : utilise Scale + UISizeConstraint / AutomaticSize). L'écran le plus petit visé : 800 x 400
  (téléphone en paysage, après l'UIScale de 0,62).
- Utilise les outils de `Style` (S.cadre, S.texte, S.bouton, S.boutonAction, S.arrondi, S.contour, S.contourTexte,
  S.liste, S.grille, S.defilante, S.peindreRarete, S.pastilleRarete, S.icPiece, S.img, S.apercuArme, S.son...),
  `Panneaux` (P.enregistrer, P.ouvrir, P.fermer, P.toast, P.confirmer) et `Etat` (Et.surChange, Et.surEvt,
  Et.action, Et.acheter, Et.produitVisible, Et.possede, Et.equipable, Et.installe...). Tu peux AJOUTER des outils
  dans TON module ; ne modifie pas Style/Etat/Panneaux (demande au pilote dans ton compte rendu si besoin).
- **Luau** : pas plus de ~150 variables locales au niveau d'une même fonction (limite de 200 registres) — range le
  code en fonctions ; pas d'API dépréciée ; tout appel réseau via `Et.action` (déjà protégé) ; aucune boucle sans
  `task.wait`. Les connexions créées à chaque rafraîchissement doivent être nettoyées (détruire les anciens
  boutons avant d'en recréer).
- Le serveur décide de TOUT (prix, possession, chances) : le menu n'affiche que ce que disent `Et.etat` /
  `Et.global` / les réponses des actions. Toujours afficher la réponse d'erreur (`P.toast(msg, false)`).
- **Règles Roblox (objets aléatoires payants)** : avant tout achat d'une caisse (en pièces OU en Robux), et pour
  tout produit `aleatoire` de `LobbyCommun.PRODUITS`, les **chances en % de chaque objet** doivent être visibles
  (action `Cotes` du serveur : déjà recalculées pour ce joueur). `Et.restreint()` = true : AUCUN achat de caisse ni
  de produit `aleatoire` n'est proposé (`Et.produitVisible` le fait pour les produits) ; à la place la boutique a un
  « SKIN SHOP » (achat direct, action `AcheterDirect`), et les caisses GAGNÉES (passe, connexion) s'ouvrent quand même.
- Sons : `S.son("<nom>")` avec les noms de `S.SONS` (clic, Ouvrir, Fermer, Achat, Refus, Reclamer, Palier, Jour,
  Jour10, Caisse_Secousse, Caisse_Ouverture, Revele_<Rareté>, Doublon, Roulette_Tic, Classe_*, Manche, Portail).
- Images : `S.img("<nom>")` (noms de `S.IMAGES` : caisses, rangs, pièces, passe, cadeaux...) peut renvoyer nil (pas
  encore envoyée) : prévois toujours un secours propre (bloc de couleur + texte, aperçu 3D...).
- Le nom d'un HOLLYQUILL possédé s'affiche TOUJOURS avec sa marque : `C.texteExemplaire(Et.exemplaire("Hollyquill"))`
  (« CHRISTMAS 2026  #37 / 100 ») — inventaire, cartes, écran d'ouverture.

## 3. Interface de chaque module
```lua
local M = {}
function M.init(ctx)
	-- ctx.C = LobbyCommun, ctx.S = Style, ctx.Et = Etat, ctx.P = Panneaux, ctx.gui = ScreenGui « ArenaLobby »
	-- ctx.surMode(function(enLobby) end) : false pendant un match (les menus sont alors fermés)
	-- ctx.ouvrir(nom, args) : ouvre un panneau (le tien ou celui d'un autre module)
	-- ctx.modules.<Nom> : les autres modules (ex. ctx.modules.Ouverture.jouer(res))
	ctx.P.enregistrer("inventaire", { titre = "INVENTORY", largeur = 1150, hauteur = 740,
		construire = function(contenu, cadre) ... end,  -- une seule fois, à la 1re ouverture
		ouvrir = function(args) ... end,                -- à chaque ouverture (rafraîchir)
		fermer = function() end })
	ctx.Et.surChange(function(etat, global) ... end)  -- rafraîchir si le panneau est ouvert
end
return M
```

## 4. Données
**`Et.etat`** (attribut « Lobby » du joueur, JSON) : `p` pièces ; `niv` palier (= niveau, 1..50) ; `xp` / `xpMax`
(XP dans le palier / coût du palier ; au palier 50 : barre de bonus, `xpMax` = 2000 -> +150 pièces) ; `prem` passe
premium ; `rf` / `rp` paliers réclamés (gratuit / premium, tableaux de nombres) ; `inv` objets possédés (ids) ;
`couteaux` couteaux choisissables (ids, `C.COUTEAU_CLASSIC` = « Service » = le couteau « Classic ») ; `tout` = mode
testeur / admin (tout est équipable sans être possédé) ; `eqS` Sheriff équipé ; `eqK` couteau équipé ; `ex` numéros
d'exemplaires `{ Hollyquill = 37 }` ; `cai` caisses gagnées pas ouvertes `{ Starter = 2 }` ; `cx` connexion
`{ j = dernier jour donné (1..10), vu, prochain = heure unix du prochain cadeau }` ; `cl` classé `{ rp, n, v, d, nul,
best, ok = débloqué, file = en file }` ; `off` offres uniques prises `{ STARTER_PACK = true }` ; `x2` game pass
2X COINS ; `restr` pays « objets aléatoires payants interdits » ; `bj` parties restantes aujourd'hui avec XP x2.

**`Et.global`** (attribut « LobbyGlobal ») : `noel = { actif, fin (unix), restants, limite }` ; `manquants` = ids pas
installés (à cacher) ; `file` = joueurs en file classée (tous serveurs) ; `classeServeur` = ce serveur est un duel.

**Actions** (`Et.action(nom, ...)` -> `ok, resultat`) :
| Action | Arguments | Résultat si ok |
|---|---|---|
| `Equiper` | `"sheriff"` ou `"couteau"`, id | message |
| `Cotes` | id de caisse | `{ { id, rarete, pct, possede }, ... }` (triées, total 100) |
| `Ouvrir` | id de caisse, `"pieces"` (achat) ou `"gratuite"` (une gagnée) | `res = { caisse, id, rarete, doublon, pieces, numero }` |
| `Reclamer` | `"F"` ou `"P"`, palier | `lignes` |
| `ReclamerTout` | | `lignes` |
| `Jour` / `VuJour` | | `{ jour, lignes, vu }` / true |
| `AcheterDirect` | id (seulement si `restr`) | ligne |
| `Classe` | `"rejoindre"` / `"quitter"` | message |
`lignes` = liste de `{ t = "pieces", n }`, `{ t = "xp", n }`, `{ t = "caisse", id, n }`, `{ t = "objet", id,
doublon, pieces }`, `{ t = "premium" }`, `{ t = "paliers", n, niv }`.

**Événements** (`Et.surEvt(type, f)`) : `ouverture { res }` (caisse achetée en Robux : jouer l'ouverture) ;
`palier { niv, n }` ; `bonus { pieces }` ; `achat { cle, lignes }` ; `annonce { nom, id, numero }` (quelqu'un a eu
un HOLLYQUILL : bandeau pour tout le serveur) ; `message { texte }` ; `classeTrouve { dans }` (adversaire trouvé,
téléportation dans N s) ; `classeFin { res = { avant, apres, delta, score (1/0,5/0), rang, rangAvant, bloque,
abandon } }`.

**Classements** : RemoteFunction existante `ArenaRemotes.Classements:InvokeServer(type)` -> `{ dispo, liste = { { r,
n, v, u }, ... } }` (top 100 ; `u` = UserId). Types : `"classe"` (RP du classé), `"kills"`, `"serie"` (meilleure
série de kills), `"victoiresTotal"` (victoires), `"victoires"` (meilleure suite de victoires). Valeurs du joueur :
attributs `KillsTotal`, `MeilleureSerie`, `Victoires`, `MeilleureSuite` et `Et.etat.cl.rp`.

## 5. Agent E1 : `Inventaire.lua`, `Passe.lua`, `Connexion.lua`, `Boutique.lua`
- **INVENTORY** (`"inventaire"`) : remplace l'ancien LOADOUT. Deux onglets SHERIFF / KNIFE (+ un 3e CRATES = les
  caisses gagnées pas ouvertes, bouton OPEN -> `ctx.ouvrir("caisses", { caisse = id })`). Grille de cartes (aperçu 3D
  `S.apercuArme`, nom, pastille de rareté, barre de couleur de rareté) : possédés d'abord (triés par rareté), puis
  les autres en grisé avec « HOW TO GET » (source : `"caisse"` -> le nom des caisses qui le contiennent ;
  `"passe"` -> « Battle Pass tier N » (cherche dans `C.PASSE`) ; `"noel"` -> « Christmas Crate » ; `"offre"` ->
  « Starter Pack »). Ne montre pas les objets `manquants`. Un grand aperçu à gauche (ou en haut sur téléphone) de
  l'arme sélectionnée qui tourne doucement, son nom, sa rareté, sa marque d'exemplaire, et EQUIP / EQUIPPED.
  Couteau : `Et.etat.couteaux` ; un couteau d'un skin de Sheriff a le nom du skin ; `C.COUTEAU_CLASSIC` = « Classic ».
  Le Sheriff + couteau équipés en haut de l'écran (« YOUR LOADOUT »). Mode testeur (`tout`) : tout est équipable,
  une petite mention « TESTER MODE: everything unlocked ».
- **BATTLE PASS** (`"passe"`) : en haut, le palier actuel en grand, la barre d'XP (`xp / xpMax`), « Tier 12 -> 13 »,
  `bj` (« 2 matches left today with DOUBLE XP »), et « SEASON 1 ». Une frise horizontale qui défile des 50 paliers :
  par palier, case GRATUITE (en bas) et case PREMIUM (en haut, dorée), chacune = icône (aperçu 3D d'un objet, caisse,
  pièces) + texte court (`C.texteRecompense`) ; états clairs : verrouillé (gris + cadenas dessiné), à réclamer (qui
  brille + bouton CLAIM), réclamé (coche dessinée, assombri). Palier 1 offert (premium compris). Bouton CLAIM ALL.
  La frise s'ouvre centrée sur le palier actuel. Si pas premium : bannière « PREMIUM PASS » avec ce qu'il débloque
  (Sakura, Jade, Damascus, Obsidian Ember, 4 couteaux, des pièces) et le bouton d'achat (`Et.acheter("PASS_PREMIUM")`,
  prix en Robux), + PREMIUM + 10 TIERS. Boutons +1 TIER / +10 TIERS (`PALIER_1`, `PALIER_10`, si
  `Et.produitVisible`). Une caisse en récompense a un lien « odds » qui ouvre ses chances (`ctx.ouvrir("caisses",
  { caisse = id, cotes = true })`). Au palier 50 : « MAX TIER » + barre de bonus. Écoute `Et.surEvt("palier")`
  (petit bandeau « TIER 13 UNLOCKED - claim your reward! » si on est dans le lobby, `S.son("Palier")`).
- **DAILY REWARDS** (`"connexion"`) : 10 cases (jour 1 à 10) ; jours passés cochés, jour actuel mis en avant, le
  10e en GROS (cadeau doré ; pendant Noël c'est la Christmas Crate : `C.CONNEXION[10].noel`). « Come back in
  5h 12m for day 4! » (compte à rebours vers `cx.prochain`). « Miss a day? No problem, your streak keeps going. ».
  S'ouvre TOUT SEUL à l'arrivée si `cx.vu == false` (avec `S.son("Jour")`, `Jour10` le 10e jour), montre ce qui vient
  d'être reçu (action `Jour` -> `lignes`) puis appelle `VuJour` à la fermeture.
- **SHOP** (`"boutique"`) : onglets COINS (5 packs, `pieces_1..5`, « +20% », « BEST VALUE »), PASS (premium, +10
  tiers, +1 / +10 tiers), OFFERS (STARTER PACK une seule fois, 2X COINS game pass), CRATES (les caisses en Robux,
  avec un bouton « ODDS » obligatoire à côté de chaque prix qui ouvre `ctx.ouvrir("caisses", { caisse = id,
  cotes = true })`). Prix en Robux écrits « R$ 99 ». Tout produit pas `Et.produitVisible` est caché ou marqué
  OWNED. Si `Et.restreint()` : onglet SKIN SHOP (achat direct en pièces des objets `source == "caisse"` et de Noël
  sauf le Hollyquill, prix = `C.RARETE[r].direct`). Écoute `Et.surEvt("achat")` : écran « THANK YOU! » avec ce qui a
  été reçu (`lignes`).

## 6. Agent E2 : `Caisses.lua`, `Ouverture.lua`, `Classements.lua`, `Classe.lua`
- **CRATES** (`"caisses"`, args `{ caisse = id, cotes = bool }`) : les 5 caisses (la CHRISTMAS CRATE en premier et en
  grand tant que `Et.noelActif()`, avec « HOLLYQUILL LEFT: 37 / 100 » en direct, la date de fin, puis « SOLD OUT »
  quand `restants == 0`). Pour chaque caisse : image (`S.img("caisse_<id>")`, secours = bloc de sa couleur),
  nom, accroche, prix en pièces (OPEN - 800 COINS), prix Robux (si visible), « YOU HAVE 2 » + OPEN FREE si elle en
  a, et les **CHANCES** (liste : aperçu / nom / rareté / %, possédés marqués « OWNED - duplicate gives X coins »,
  issue de l'action `Cotes`, rechargée à chaque ouverture du panneau). Les chances sont visibles AVANT tout bouton
  d'achat (dans la même vue ou un clic « ODDS » obligatoire au même endroit). Confirmation avant de dépenser des
  pièces (`P.confirmer`). Pas assez de pièces : bouton grisé + « Need 300 more coins ». `Et.restreint()` : pas de
  bouton d'achat, message « Crates can't be bought in your country. Earn them in the Battle Pass and Daily
  Rewards! » (OPEN FREE reste).
- **OUVERTURE** (`Ouverture.lua`, pas un panneau : un plein écran par-dessus tout) : `M.jouer(res)` (appelée par
  Caisses après `Ouvrir`, et sur `Et.surEvt("ouverture")`). Le grand moment : la caisse (modèle 3D si
  `ReplicatedStorage.LobbyCaisses.<id>` existe — modèle avec `Corps`, `Couvercle`, `Neon_*`, marqueurs de charnière,
  voir `docs/lobby/CONTRAT_CAISSES_ICONES.md` ; sinon l'image ou un bloc) dans un ViewportFrame plein écran, fond
  sombre ; 3 secousses de plus en plus fortes (`Caisse_Secousse`), les néons prennent la couleur de la rareté qui va
  sortir (suspense : d'abord blanc, puis la vraie couleur au dernier moment), le couvercle saute
  (`Caisse_Ouverture`), éclat de lumière de la couleur de rareté, puis l'objet apparaît en gros (aperçu 3D qui
  tourne), son nom, sa rareté (`Revele_<Rareté>`, plus c'est rare plus c'est grand : rayons, particules 2D,
  tremblement), « NEW! » ou « DUPLICATE +220 COINS » (`Doublon`), et pour un HOLLYQUILL : écran spécial LIMITED
  (dégradé rouge/or/vert, `Revele_Limited`, « CHRISTMAS 2026  #37 / 100 », la plus belle mise en scène). Boutons
  EQUIP (si c'est une arme), OPEN ANOTHER (même caisse, si possible), CLOSE. On peut passer l'animation en
  touchant l'écran (SKIP) après la 1re seconde. Durée totale 4 à 7 s selon la rareté. Écoute
  `Et.surEvt("annonce")` : bandeau doré en haut pour tous « maya2093 unboxed HOLLYQUILL #37 / 100! ».
- **LEADERBOARDS** (`"classements"`) : onglets RANKED, KILLS, BEST STREAK, WINS, WIN STREAK ; top 100 (rang, nom,
  valeur ; 1-2-3 en or/argent/bronze ; avatar en tête : `Players:GetUserThumbnailAsync` en pcall) ; la ligne du
  joueur toujours visible en bas (« YOU #57 » ou « YOU 100+ » avec sa valeur) ; RANKED montre aussi le rang
  (`C.rangDe(v).texte` + couleur). « Ranked and normal stats are separate. »
- **RANKED** (`"classe"` + petits affichages hors panneau) : emblème du rang (`S.img("rang_<id>")`, secours =
  écusson dessiné avec la couleur du rang), « GOLD II », RP, barre jusqu'à la division suivante, victoires /
  défaites / nuls, meilleur RP ; explication en 3 lignes (« 1 vs 1 duel against a real player. First to 7 kills
  wins. Win to climb, lose and you drop. ») ; la liste des rangs ; bouton FIND A DUEL / LEAVE QUEUE (action
  `Classe`), verrouillé avant le palier 5 (« Reach tier 5 to unlock Ranked »). Hors panneau : un petit bandeau en
  haut quand on est en file (« SEARCHING FOR AN OPPONENT  1:23  -  3 players in queue  -  You can keep playing,
  we'll pull you in », bouton X pour quitter), visible même en match ; sur `classeTrouve` : gros bandeau « OPPONENT
  FOUND! » + compte à rebours (`Classe_Trouve`) ; sur `classeFin` : écran de résultat (VICTORY / DEFEAT / DRAW, RP
  +23 / -18 qui défilent, rang avant -> après, montée `Classe_Monte` / descente `Classe_Descend`, `bloque` -> « No
  RP: too many duels against the same player », `abandon` -> « Your opponent left: you win »). Dans un serveur de
  duel (`Et.global.classeServeur`) : bandeau « RANKED DUEL  -  first to 7 kills ».

## 7. Livrables et tests
- Tes fichiers dans `src/StarterPlayerScripts/ClientLobby/` (UNIQUEMENT ceux de ton lot), en UTF-8, fins de ligne LF.
- Tu ne peux PAS lancer Roblox Studio (seul le pilote y touche) : relis ton code deux fois comme un compilateur
  (noms, `end`, appels, types, nil possibles, `ipairs` sur des tables JSON qui peuvent être vides), et vérifie que
  chaque panneau marche avec un état vide (`Et.etat = {}` tant que le serveur n'a rien publié).
- `docs/lobby/UI_<tes modules>.md` (court) : ce que fait chaque panneau, ce qui reste à vérifier à l'écran.
- Pas de git, pas de Studio, ne touche à aucun autre fichier.
