# API de l'agent ÉCONOMIE (LOBBY v5) : couleurs à 10 Robux, luck, VIP

Ce que mes patchs ajoutent (LobbyCommun, Economie, Etat, ArenaServer, ClientChatBots, AnimsSkins, ClientLobby) et un
module à moi (`ClientLobby/TitreVIP.lua`). **Codez contre ce fichier** (BOUTIQUE, INVENTAIRE, OUVERTURE, ADMIN). Tant
que le pilote n'a pas appliqué mes patchs, testez l'existence (`if C.luckActive then ...`, `if E.donnerLuck then ...`).
Tout est rétro-compatible : rien d'existant ne change de nom ni de format. Mis à jour au fil de l'eau (date en bas).

## 1. Couleurs de skin à 10 Robux (INTERFACES §2)

### Catalogue (`LobbyCommun`)
- Une couleur = un objet de `C.OBJETS` avec `source = "couleur"`, `base = "<id du skin de base>"`,
  `produit = "COULEUR_<id>"`, même `rarete` que sa base, `teinte = Color3` (couleur de sa pastille).
  Aujourd'hui : `RGX_Crimson`, `RGX_Cobalt`, `RGX_Gold`, `RGX_Violet` (base `RGX_Green` = « RGX Cyber »).
- Le skin de base qui a des couleurs a aussi une `teinte` (RGX_Green : vert 43, 255, 110) ; RGX_Green a
  `compteur = "RGX"` (clé historique du compteur de kills à vie, voir `C.familleKills`).
- Produits : `C.PRODUITS` `{ cle = "COULEUR_<id>", nom = "<nom du skin>", type = "couleur", objet = "<id>", robux = 10,
  unique = true, description = "..." }` ; ID dans `C.ID_PRODUITS["COULEUR_<id>"]` (0 tant que le pilote ne l'a pas créé).
- Aides :
  - `C.estCouleur(id)` -> bool
  - `C.baseDe(id)` -> id du skin de base, ou nil (pas une couleur)
  - `C.couleursDe(baseId)` -> liste ordonnée des ids de couleurs de ce skin (SANS la base ; `{}` s'il n'en a pas)
  - `C.gammeDe(id)` -> `{ base, couleur1, couleur2, ... }` pour un id de base OU de couleur (les pastilles à
    afficher ; `{ id }` pour un skin sans couleur)
  - `C.peutAcheterCouleur(possede, id)` -> bool, raison : `possede(id) -> bool` ; vrai seulement si c'est une couleur
    avec un produit, que l'on a la base et pas déjà la couleur. raison (si faux) : `"inconnu"`, `"possede"`, `"base"`.
  - `C.familleKills(id)` -> clé du compteur de kills à vie (une couleur compte avec sa base ; le RGX garde « RGX »).

### Client (`Etat.lua`)
- `Et.produitVisible("COULEUR_<id>")` : vrai si la couleur est installée et pas encore à lui (dans TOUS les pays :
  achat direct, pas aléatoire). Il reste vrai sans la base : c'est à l'UI d'afficher « GET <BASE> FIRST ».
- `Et.etatCouleur(id)` -> `"equipable"` (à lui et équipable), `"sansBase"` (à lui mais il lui manque la base : ne
  devrait arriver que par un cadeau de l'admin), `"achetable"` (pas à lui, il a la base), `"base"` (pas à lui, il
  lui manque la base), `"indispo"` (pas installée ou pas de produit).
- `Et.peutAcheterCouleur(id)` -> bool, raison (= `C.peutAcheterCouleur(Et.possede, id)`).
- `Et.acheter("COULEUR_<id>")` -> passe par le SERVEUR (action `AcheterCouleur`) qui vérifie la base et lance
  lui-même la fenêtre d'achat Roblox. Renvoie `false, message` si impossible (`"Get {1} first"` avec le nom du skin
  de base, `"Already owned"`, `"Coming soon"` si l'ID vaut 0).
- `Et.equipable(id)` tient compte de la règle « couleur = il faut la base » (sauf mode testeur / admin tout débloqué,
  et les couleurs gardées d'avant la v5, voir plus bas).

### Serveur (`Economie`)
- Équiper une couleur exige la base (`E.peutEquiperSheriff`) ; refus : `false, "Get {1} first"` (le nom de la base).
  MODE_TESTEUR / ADMIN.TOUT_DEBLOQUE : tout reste équipable (comme avant). Pour tester le refus, utilisez
  l'interrupteur « joueur normal » de l'agent ADMIN (je ne touche PAS à `E.estTesteur`).
- **Couleurs gardées d'avant la v5** : une couleur possédée SANS la base au moment de la migration (`versionCouleurs`
  = 1) reste équipable (`d.couleursAnciennes = { [id] = true }`, publié dans `Lobby.ca` = liste d'ids). Raison : ces
  joueurs l'avaient gagnée comme un skin entier dans une caisse ; on ne leur retire pas.
- Reçu `COULEUR_<id>` : la couleur est livrée même sans la base (on ne vole jamais un achat) ; déjà possédée ->
  `10 x C.ECO.PIECES_PAR_ROBUX` pièces. Pas de `d.offres` pour les couleurs (la possession `d.skins[id]` fait foi).
- Ligne de l'écran d'achat (événement `achat`) : `{ t = "objet", id = "<id>" }` (comme un skin).
- `E.verifierEquipement(joueur, d)` : remet Service / le Classic si l'arme équipée n'est plus équipable (ex. après un
  retrait de la BASE par l'admin alors qu'une de ses couleurs est équipée). Renvoie true si ça a changé (publier
  ensuite).

## 2. La luck (INTERFACES §3)

### Règles (choisies par moi, à valider par le user)
- `C.LUCK = { MAX = 2, RANG_MIN = 5, DUREE_MAX = 30 * 86400 }`.
- Luck active = la PLUS FORTE de la permanente et de la temporaire en cours ; jamais d'empilement.
- Effet (`C.chances(caisseId, indispo, luck)`) : la part de chaque rareté de rang >= 5 (LEGENDARY, MYTHIC, LIMITED,
  SEASON 1) est multipliée par la luck ; la rareté la PLUS COMMUNE de la caisse paie la différence (si un jour elle
  ne suffit pas : la suivante, puis la suivante ; jamais de part négative) ; total 100 %. MAX = 2 vérifié sur toutes
  les caisses (la plus petite part restante : 9,2 % dans la CHRISTMAS CRATE X2).
- Produits (`type = "luck"`, `aleatoire = true` : cachés et refusés dans les pays restreints) :

| cle | nom | effet | prix |
|---|---|---|---|
| `LUCK_3H` | 2X Luck - 3 Hours | x2 pendant 3 h (temps réel) | 25 R$ |
| `LUCK_1D` | 2X Luck - 1 Day | x2 pendant 24 h | 49 R$ |
| `LUCK_3D` | 2X Luck - 3 Days | x2 pendant 72 h | 99 R$ |
| `LUCK_PERM` | 1.5X Luck - Forever | x1,5 pour toujours | 299 R$ |

  Champs : `mult`, `duree` (secondes) ou `perm = true`, `description`.
- Une luck temporaire rachetée pendant qu'elle court : la durée S'AJOUTE (plafond 30 jours de temps restant ; ce qui
  dépasse est rendu en pièces au prorata). Le minuteur court même hors ligne (heure de fin, temps réel).
- Pays restreint (PolicyService) : produits cachés, reçu éventuel rendu en pièces (`robux x 15`), et une luck déjà
  possédée NE S'APPLIQUE PAS (chances de base affichées et tirées ; `Lobby.luck.bloque = true`).

### Données publiées (attribut `Lobby`, JSON)
`luck = { m = <luck active, 1 si aucune>, perm = <x permanent ou nil>, temp = <x temporaire ou nil>,
fin = <heure unix de fin du temporaire ou nil>, bloque = true|nil }` (champ absent = pas encore mon patch).
`temp`/`fin` ne sont publiés que si le temporaire court encore ; à sa fin le serveur republie (moins d'1 s après) et
envoie l'événement `luck` (ci-dessous).

### Client (`Etat.lua`)
- `Et.luck()` -> `{ m, perm, temp, fin, bloque }` (m = 1 si aucune ; jamais nil).
- `Et.luckActive()` -> nombre, recalculé avec l'heure du serveur (`workspace:GetServerTimeNow()`) : passe à la
  valeur suivante pile à la fin du minuteur, sans attendre le serveur.
- `Et.luckRestante()` -> secondes restantes du temporaire (0 s'il n'y en a pas).
- `Et.indispo()` -> fonction `indispo(id)` (même règle que le serveur : pas installé, HOLLYQUILL épuisé ou à lui).
- `Et.chances(caisseId, luck)` -> `C.chances` côté client avec ce qui est indisponible pour lui (HOLLYQUILL épuisé ou
  à lui, objets pas installés) et la luck donnée (défaut : `Et.luckActive()`). Pour la fiche « DETAILS » de la
  boutique (sans / avec). **Les chances du menu des caisses restent celles du serveur (action `Cotes`).**
- `Et.produitVisible("LUCK_*")` : caché dans les pays restreints ; `LUCK_PERM` caché s'il a déjà une permanente >= 1,5.
- `Et.acheter("LUCK_*")` : refuse `"You already have the most luck time (30 days)"` si le temps restant + la durée
  dépasserait 30 jours.
- Événement serveur `Et.surEvt("luck", f)` : `{ t = "luck", raison = "achat" | "fin" | "admin", m, perm, temp, fin }`
  (« fin » = la luck temporaire vient de s'arrêter : redemandez les `Cotes`, petit message « Your luck has ended »).

### Serveur (`Economie`)
- `C.chances(caisseId, indispo, luck)` (3e paramètre optionnel, défaut 1) ; `C.chancesParRarete(caisseId, indispo,
  luck)` -> `{ { rarete, pct, n }, ... }` de la plus rare à la plus commune.
- `C.luckActive(luck, maintenant)` (luck = `d.luck` OU la table publiée ; maintenant = `os.time()` serveur ou
  `workspace:GetServerTimeNow()` client).
- `C.texteLuck(m)` -> « 2X LUCK » / « 1.5X LUCK » ; `C.texteRecompense({ t = "luck", m = 2 })` idem ;
  `C.formaterDuree(s)` -> « 71:59:12 » (heures:minutes:secondes, sans lettres : rien à traduire).
- `E.luckDe(joueur, d)` -> luck appliquée (1 si pays restreint).
- `E.cotes(joueur, caisseId)` : chaque entrée a `pct` (AVEC la luck du joueur) et, si la luck > 1, `base` (le % sans
  luck, pour afficher « 0.71% -> 1.43% »).
- `E.ouvrir(...)` : tirage avec la luck du joueur, pour TOUTES les ouvertures (achetées, gagnées, OPEN FREE, OPEN ALL,
  admin) ; le résultat a `luck = <x>` si elle était > 1.
- Données : `d.luck = { perm = x|nil, temp = x|nil, fin = unix|nil }`.
- Test (Studio) : `Et.action("Test", "luck", "2|60")` (x2 pendant 60 s), `"1.5|perm"` (permanente), `"0"` (tout
  retirer) ; `Et.action("Test", "restreint")` bascule le pays restreint (la luck ne s'applique plus, `bloque`).
- Ligne de l'écran d'achat : `{ t = "luck", m = 2, duree = <secondes ajoutées>, fin = <unix> }` ou
  `{ t = "luck", m = 1.5, perm = true }` (+ éventuellement `{ t = "pieces", n }` si une partie est rendue).

### Pour l'agent ADMIN
- `E.donnerLuck(joueur, d, mult, duree | "perm")` -> `ok, texte`. mult borné à [1, C.LUCK.MAX] ; duree en secondes
  (> 0) = luck temporaire qui REMPLACE la temporaire en cours (commence maintenant : pratique pour tester la fin avec
  30 s) ; `"perm"` = luck permanente (remplace). Publie, sauvegarde, envoie l'événement `luck` (raison « admin »).
- `E.retirerLuck(joueur, d, quoi)` -> `ok, texte` ; quoi = nil (tout), `"perm"` ou `"temp"`.
- Remise à zéro de la progression : `d.luck = {}` si tu la remets à zéro (ton contrat le dit) ; pense aussi à
  `d.couleursAnciennes = nil` (garde `d.versionCouleurs`), sinon une couleur redonnée sans la base resterait
  équipable.
- VIP de test : `E.basculerVIPTest(joueur, oui)` (true = VIP forcé, false = non-VIP forcé, nil = le vrai game pass) ;
  `E.estVIP(joueur)`. Le vrai game pass n'est jamais touché. Remet l'attribut `VIP` et publie.
- Après un retrait d'objet : `E.verifierEquipement(joueur, d)` (voir §1).

## 3. Le VIP (INTERFACES §4)
- Game pass `{ cle = "VIP", nom = "VIP", type = "gamepass", robux = 199, description = "..." }`, ID
  `C.ID_PRODUITS.VIP` (0 tant qu'il n'est pas créé). Disponible dans tous les pays (rien d'aléatoire).
- Serveur : possession vérifiée à l'arrivée (UserOwnsGamePassAsync, 3 essais) et à l'achat
  (PromptGamePassPurchaseFinished). Attribut joueur **`VIP`** (true/false, lu par TOUS les clients) + `vip = true`
  dans `Lobby`. Achat : événement `achat` `{ cle = "VIP", lignes = { { t = "vip" } } }`.
- Studio : attribut `ServerStorage.TestVIP` = true (tout le monde VIP), false (personne), ou un UserId (ce joueur
  seulement, ex. -1 = Player1 dans un test à 2 joueurs) ; lu à l'arrivée du joueur. Action Test (Studio)
  `Et.action("Test", "vip", true | false | nil)`.
- Client : `Et.vip()` -> bool (le joueur local) ; `Et.estVIP(player)` -> bool (n'importe quel joueur, attribut VIP).
  `Et.produitVisible("VIP")` = faux s'il l'a déjà (afficher « OWNED » avec `Et.vip()`). Corrige au passage un bug :
  avant, avoir 2X COINS cachait TOUS les game pass.
- Au lobby : `ClientLobby/TitreVIP.lua` (à moi) dessine au-dessus de chaque joueur VIP une plaque « VIP » champagne
  (liseré qui brille, reflet qui passe) au-dessus de son pseudo ; cachée en match (`EnArene`). Chat : « [VIP] » doré
  devant le pseudo (fusionné dans `ClientChatBots`, la seule fonction OnIncomingMessage possible).
- Rien qui aide à gagner.

## 4. Textes nouveaux (anglais exact)
Voir `COMPTE_RENDU.md` (liste complète). Les noms de produits ci-dessus en font partie.

_Mis à jour : 2026-12-13 (patchs écrits et vérifiés : tout ce qui est décrit ici y est)._
