# FORMAT DES LOTS (récompenses non-skin qui sortent d'une caisse) — mission LOBBY v4, agent MÉNAGE, 2026-12-12

Après le ménage, les caisses n'ont presque plus de skins : on les complète avec des **LOTS** (pièces, XP, une autre
caisse). Ce format est STABLE : OUVERTURE, MENUS, VITRINE s'appuient dessus. Code : patch
`docs/lobby_v4/menage/patchs/LobbyCommun.lua.json` (catalogue + `C.chances`) et `Economie.lua.json` (tirage, envoi).

## 1. Catalogue (`ReplicatedStorage.LobbyCommun`)
```lua
C.LOTS = {   -- liste ; C.LOT[id] = l'entrée
  { id = "L_COINS_100",    rarete = "STANDARD", r = { t = "pieces", n = 100 } },
  { id = "L_XP_750",       rarete = "UNCOMMON", r = { t = "xp", n = 750 } },
  { id = "L_CRATE_Outlaw", rarete = "EPIC",     r = { t = "caisse", id = "Outlaw", n = 1 } },
  ...   -- les 16 lots réels : L_CRATE_Vault / Bounty / Outlaw, L_COINS_5000 / 4000 / 2500 / 2000 / 1500 / 1000 / 750 / 600 / 300 / 100, L_XP_1500 / 750 / 300
}
```
- `id` commence TOUJOURS par `L_` (jamais un id de skin). Les lots ne sont **jamais** sauvegardés chez le joueur (ils
  deviennent tout de suite des pièces / de l'XP / une caisse) : on peut renommer un lot sans migration.
- `r` = une récompense au **format déjà utilisé par le passe et la connexion** : `{ t = "pieces", n }`,
  `{ t = "xp", n }`, `{ t = "caisse", id, n }`. Jamais `objet` (un skin se met directement dans la caisse par son id),
  jamais `lot` (pas d'imbrication).
- Rempli au chargement du module : `type = "lot"`, `nom = C.texteRecompense(r)` (« 100 COINS », « +750 XP »,
  « OUTLAW CRATE »), `ordre = 1000 + i` (dans une même rareté, les skins passent avant les lots).
- Outils : `C.estLot(id)` -> true/false ; `C.entree(id)` -> `C.OBJET[id] or C.LOT[id]` (les deux ont `id`, `nom`,
  `rarete`, `ordre`) ; `C.nomEntree(id)` -> texte affiché en MAJUSCULES (skin : son nom ; lot : `C.texteRecompense`).

## 2. Caisses (`C.CAISSES[i].objets`)
- La liste mélange ids de skins et ids de lots. `chances` = % par rareté, comme avant ; **chaque entrée d'une rareté a
  la même part** (lot ou skin). Total toujours 100 %.
- Règles vérifiées : chaque rareté de `chances` a au moins une entrée ; chaque entrée a une rareté présente dans
  `chances` ; un lot « caisse » ne donne jamais une caisse d'événement (Noël) ni une caisse `gagnable`.

## 3. `C.chances(caisseId, indispo)`
- Renvoie `{ { id, rarete, pct, lot = true|nil }, ... }`, du plus rare au plus commun, puis par `ordre`.
- Un lot n'est jamais « indisponible » (il peut toujours sortir) ; seuls les skins le deviennent (pas installé,
  HOLLYQUILL épuisé ou déjà possédé) et leur part revient aux autres entrées de la caisse, lots compris.
- `E.cotes` (action `Cotes`) renvoie les mêmes champs + `possede` (toujours `false` pour un lot).

## 4. Ce que reçoit le client après une ouverture
Actions `Ouvrir`, `OuvrirLot` (liste), admin `ouvrir` (liste), événement `{ t = "ouverture", res }` (achat Robux) :
```lua
-- skin (inchangé)
res = { caisse = "Bounty", id = "RGX_Gold", rarete = "MYTHIC", doublon = true|nil, pieces = 2000|nil, numero = 37|nil }
-- lot (nouveau)
res = { caisse = "Starter", id = "L_COINS_100", rarete = "STANDARD", lot = { t = "pieces", n = 100 } }
```
- `res.lot` = copie de `r` : **présent = c'est un lot**. Pas de `doublon`, pas de `pieces` (le montant est dans
  `res.lot.n`). C'est déjà donné quand le client le reçoit : pièces et caisse ajoutées tout de suite ; l'XP passe par
  `E.donnerXp` juste après (si un palier est franchi : événement `{ t = "palier" }` habituel, à montrer APRÈS la
  révélation).

## 5. Affichage (cartes, liste du contenu, ouverture)
- **Nom** : `C.nomEntree(id)` (ou `C.texteRecompense(res.lot)`).
- **Rareté / couleur** : `C.LOT[id].rarete` -> `C.RARETE[...]` (même couleur, même rang, mêmes effets de révélation
  qu'un skin de cette rareté).
- **Icône** : `S.carteObjet(parent, C.LOT[id].r, props)` sait déjà dessiner `pieces` (images pieces_1..5 selon le
  montant), `xp` (carte cyan) et `caisse` (image `caisse_<id>`). Proposition pour MENUS : dans `decrireCarte`, si
  `type(id) == "string" and C.LOT[id]`, décrire `C.LOT[id].r` puis forcer `rarete`/`couleur` sur celles du lot
  (le contour de la carte reste à la couleur de la rareté, comme les skins).
- **Ouverture** : même suspense / même couleur de rareté ; à la révélation, l'icône du lot à la place de l'arme 3D,
  pas de badge NEW / DUPLICATE, pas de bouton EQUIP, pas de vitrine. Caisse gagnée : petit texte « Added to your
  crates! ».
- La vitrine façon Valorant ne s'ouvre que pour un skin (`not C.estLot(id)`).

## 6. Ce qui ne change pas
Skin Shop (pays restreints) : aucun lot en vente. Passe, connexion, offres : gardent leur format `{ t = ... }`.
Le Studio « forcer » (`E.forcer = id`) marche aussi avec un id de lot.
