# Où la rareté du Mosquito, du Water Gun, un skin ou une caisse est écrit en dur

Lignes relevées le 2026-12-23 (dépôt au commit 1e83558, plus les fichiers en cours). Recherche par grep dans `src`, `docs`, `README.md`,
`page_jeu` ; les textes de Studio et de la page Roblox ne sont pas dans le dépôt et n'ont **pas** été vus.

## 1. Code à changer : raretés

| Endroit | Aujourd'hui | À mettre |
|---|---|---|
| `LobbyCommun.lua:148` | commentaire « le Water Gun, Requiem (MYTHIQUE) » | Water Gun LEGENDARY |
| `LobbyCommun.lua:159` | Mosquito `rarete = "LEGENDARY"` | `"MYTHIC"` |
| `LobbyCommun.lua:160` | WaterGun `rarete = "MYTHIC"` | `"LEGENDARY"` |
| `LobbyCommun.lua:320` | `MYTHIQUES` contient WaterGun | Mosquito à sa place + nouvelle liste `LEGENDAIRES` |
| `LobbyCommun.lua:348, 355, 363, 369` | `"Gaia", "Mosquito"` | `LEGENDAIRES` |
| `ArenaServer.server.lua:275` | WaterGun `prix = 12000` | `10000` (comme Gaia et RGX : LEGENDARY pour les vieux menus) |
| `ArenaServer.server.lua:298-300` | commentaire « LEGENDARY », `prix = 12000` | commentaire MYTHIC ; le prix est déjà bon |
| `AnimsMosquito.lua:2` | commentaire « revolver LEGENDARY » | MYTHIC |

Commentaires déjà faux, à corriger au passage : `ArenaServer:286` et `AnimsDawnlotus.lua:2` (Dawnlotus est MYTHIC), `AnimsSkins.lua:1929`
(Requiem est MYTHIC), `LobbyCommun.lua:307, 341-345` (anciennes chances du Water Gun).

## 2. Code à changer : finisher 5 kills du Water Gun

| Endroit | À faire |
|---|---|
| `FinisherEau.lua:64` | `M.SERIE_SPECIAL = nil` |
| `FinisherEau.lua:232-234` | `estSpecial` renvoie toujours `false` (sinon comparaison avec nil : erreur) |
| `FinisherEau.lua:19-22` | en-tête : GEYSER retiré le 2026-12-23 |
| `Vitrine.lua:80` | enlever `Eau = "FinisherEau"` de `MODULE_SPECIAL` (le bouton FINISHER 5+ disparaît) |
| `Finishers.client.lua:17, 1260`, `ArenaJeu.client.lua:7069`, `ArenaServer.server.lua:5077` | commentaires seulement |

Ne pas toucher : les sons de série du Water Gun (`AnimsSkins.lua:1128`, `ArenaJeu.client.lua:1168`), ils ne dépendent pas du finisher.

## 3. Code à changer : le nouveau skin Pirate

| Endroit | À ajouter |
|---|---|
| `LobbyCommun.lua` après 160 | sa ligne dans `C.OBJETS` (PROPOSITION §1) |
| `PalettesCouleurs.lua:17-28` (`BASES`) et `LISTE` | sa pastille et ses 4 couleurs, avec leur numéro de produit |
| `SkinsPremium.lua:20-24` (`FICHES`) | `Pirate = { anims, finisher, ... }`, **sans** `SERIE_SPECIAL` dans son finisher |
| `ArenaServer.server.lua` après 302 (`SKINS`) | sa ligne, `prix = 10000`, `couteauBase = true` |
| `CouleursSkins.lua:74-91, 222-236, 388` | ses couleurs d'effets, ses réglages, son nom dans la liste `EFFETS` |
| `docs/couleurs/palettes.json`, `produits.json`, `textures.json`, `PALETTES.md` | ses 4 couleurs (`produits.json` ne contient aucune rareté) |

## 4. Code à changer : le passe et ses caisses

| Endroit | Pourquoi |
|---|---|
| `LobbyCommun.lua:629, 645-667` | commentaires « PISTE PREMIUM : aucune caisse », totaux 5 950 / 12 000 |
| `LobbyCommun.lua:383-384` | commentaire de Noël : exception des CHRISTMAS CRATE du premium |
| `LobbyCommun.lua:677` | `recompensePasse` : remplacement par pays |
| `LobbyCommun.lua:730` | PASS_PREMIUM : `fiche = true` |
| `LobbyCommun.lua:619` | `formaterPct` : assez de décimales |
| `Economie.lua:582-603` | vieille migration qui lit les tables **actuelles** : à figer |
| `Economie.lua:1126, 1426, 1452, 1671, 1708, 1722, 1748, 2079` | PROPOSITION §4 |
| `Passe.lua:202, 458, 484, 793` | nombre de caisses « x2 », remplacement, fiche avant l'achat |
| `BarrePasse.client.lua:351` | lit `C.PASSE` directement : passer par `recompensePasse` |
| `Boutique.lua:697-725, 882, 990-996, 1682-1692` | contenu de la fiche, achat, texte « + n COINS » de la carte premium |
| `BoutiquePages.lua:84` | la fiche de la luck cache la CHRISTMAS après Noël |
| `Caisses.lua:865, 965` ; `Inventaire.lua:613-616` ; `Vitrine.lua:237` | textes de Noël (PROPOSITION §5) |

## 5. Docs à changer

- `docs/lobby/ECONOMIE.md` : 26-36 (tableau des chances), 43 (MOSQUITO LEGENDARY), 49 (invitations, 5 au plus, « un like n'est jamais payé »),
  394-413 (totaux du passe, histoire), **435-440 (descriptions des produits Roblox)**, 446 (« la piste premium n'a rien d'aléatoire »).
- `docs/PASSATION_GEMINI.md` : 36 (GEYSER), 79-89 (Water Gun), 151 (pas de caisse dans le premium), 216 (MOSQUITO LEGENDARY).
- `docs/economie_v6/TABLEAU_CAISSES.md` : 45-46, 53-54, 62, 74, 81. Le reste de `economie_v6` est une étude datée : ne pas la réécrire.
- `docs/couleurs/CONTRAT_PALETTES.md:9-10` (Water Gun MYTHIC, Mosquito absent).
- `docs/moustique/CONTRAT_SHERIFF.md:1`, `DIRECTION_ARTISTIQUE.md:1` et `:124` (« un cran sous les MYTHIC » : ses effets ont été pensés comme
  ceux d'un LEGENDARY, à regarder maintenant qu'il est MYTHIC).
- `README.md:96-97` (RGX et Water Gun en MYTHIC, Mosquito, Requiem, Dawnlotus et Reckoning absents), `:115` (BOUNTY), `:118` (« sans aucune
  caisse aléatoire »), `:150` (Geyser).

## 6. Produits Roblox (texte sur Roblox, à relire avant de changer)

Les descriptions de CAISSE_BOUNTY et CAISSE_VAULT, telles que le dépôt les note, disent « Mythic revolver (RGX colors, Water Gun) » : faux
depuis le 22 (RGX LEGENDARY) et encore plus maintenant. PASS_PREMIUM et PASS_PREMIUM_PLUS annoncent « 12,000 coins ». Textes proposés dans
PROPOSITION §7. `docs/lobby_v5/economie/PRODUITS.md:44` décrit encore LUCK_PERM en 1.5X (c'est x2) : vérifier aussi sur Roblox.

## 7. Se déduit tout seul de LobbyCommun (rien à faire)

- Rareté et produit des couleurs (`LobbyCommun:185-191`, `788-797`) ; prix de vente, prix direct, échanges, doublons.
- Chances affichées et tirage (`C.chances`), fiche de la luck, ouverture des caisses (sons et effets par rang), vitrine et couleurs de carte.
- Panneau admin (`Admin.lua:116, 288`), « où l'avoir » (`Inventaire.lua:540, 552`), prix du HUD (`ArenaServer:471`, par `prixEq`),
  `ArenaMenu.client.lua:266-272` (seuils de prix), écran de la boutique 3D (`LobbyBoutique3D.lua:60-61`, par caisse et par rareté).
- Paliers dans la frise, la fiche d'achat et la barre du haut : lus dans `C.PASSE`.
- Accroches « Chance of a Mythic » (BOUNTY) et « Best Mythic odds » (VAULT) : toujours vraies. Leurs traductions restent bonnes.
- `Economie.lua:376, 383` (WaterGun dans le profil de test) : une possession, pas une rareté.
- `src/ReplicatedStorage/Traductions/*` : aucune rareté attachée à un skin.
