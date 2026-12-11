# Économie du lobby (Six Shots / SixShot Revolvers)

2026-12-11, mission LOBBY. Tous les chiffres viennent de `src/ReplicatedStorage/LobbyCommun.lua` (`C.ECO`,
`C.RARETES`, `C.CAISSES`, `C.PASSE`, `C.CONNEXION`, `C.PRODUITS`, `C.CLASSE`). Changer un chiffre là-bas change
le jeu ET l'affichage des menus.

## 1. Ce qu'on gagne en jouant

Mode normal :

| Action | Pièces | XP |
|---|---|---|
| Kill (bot ou joueur) | 10 | 15 |
| Kill à la tête (en plus) | +5 | +5 |
| Partie finie (au moins 90 s de présence) | 25 | 50 |
| 1re / 2e / 3e place | +50 / +30 / +15 | +80 / +40 / +20 |

Mode classé :

| Action | Pièces | XP |
|---|---|---|
| Duel fini | 30 | 60 |
| Duel gagné | +60 | +80 |

- **Bonus du jour** : les 3 premières parties finies de la journée (UTC) donnent l'XP x2.
- **Game pass 2X COINS** : pièces x2, mais seulement celles gagnées en jouant (pas celles du passe, des cadeaux ni
  des doublons).
- **Après le palier 50** : toutes les 2 000 XP, 150 pièces.

**Rien de farmable** :
- Au-delà de 25 kills dans une partie, les kills ne rapportent plus rien.
- Les récompenses de fin demandent 90 s de présence dans le match et d'être en file (pas d'AFK au menu).
- Quitter puis revenir ne redonne rien : la présence et les kills payés sont comptés par match.
- Les mannequins d'admin ne comptent pas.
- En classé :
  - plus de 3 duels en 1 h contre le même joueur = plus de RP ni de récompenses ;
  - jamais de bots ;
  - quitter un duel commencé = défaite.

**Partie typique** (6 kills dont 2 à la tête, 4e place) = **95 pièces et 150 XP**, pour environ 4,6 min (4 min de
match + vote + chargement).

## 2. Passe de combat (SEASON 1) = niveau du joueur

- 50 paliers, et le niveau du joueur = son palier.
- Le palier 1 est offert à tous (ses deux récompenses).
- Coût du palier n -> n+1 : `150 + 25 x (n - 1)` XP.

| Palier | XP pour monter | Parties typiques |
|---|---|---|
| 2 | 175 | 1,2 |
| 10 | 375 | 2,5 |
| 25 | 750 | 5 |
| 40 | 1 125 | 7,5 |
| 49 -> 50 | 1 350 | 9 |

**Tout le passe (1 -> 50) = 36 750 XP = 245 parties typiques ≈ 18,8 h de jeu.** À 1 h par jour avec le bonus du
jour : ≈ 2 400 XP par jour, donc **≈ 15 jours (≈ 15 h)**.

**Piste gratuite** :
- 7 150 pièces ;
- 20 caisses : 7 Starter, 8 Outlaw, 4 Bounty, 1 Legend Vault ;
- les 4 skins de base Frontier, Marshal, Ironclad, Tactical (paliers 2 / 6 / 10 / 15) ;
- le camo Sunset (palier 20) ;
- les couteaux Ranger, Sandstorm, Midnight, Ember.
- Palier 50 = Legend Vault + 1 000 pièces.

**Piste premium** (399 R$) :
- 8 450 pièces ;
- les camos cachés Sakura (10), Jade (25), Damascus (40) ;
- les couteaux Sovereign, Venom, Nebula, Solar Flare.
- **Palier 50 = OBSIDIAN EMBER + 1 500 pièces** (gros palier final).
- **Aucune caisse** : rien d'aléatoire n'est acheté avec des Robux via le passe.

Les 5 camos cachés sont donc tous dans le passe : Sunset en gratuit, Sakura / Jade / Damascus / Obsidian Ember en
premium.

## 3. Caisses

Prix en pièces, et temps de jeu pour se les offrir (partie typique de 95 pièces) :

| Caisse | Prix | Parties | Temps de jeu |
|---|---|---|---|
| STARTER CRATE | 250 | ≈ 3 | ≈ 12 min |
| OUTLAW CRATE | 800 | ≈ 8,5 | ≈ 40 min |
| BOUNTY CRATE | 2 000 | ≈ 21 | ≈ 1 h 40 |
| LEGEND VAULT | 5 000 | ≈ 53 | ≈ 4 h |
| CHRISTMAS CRATE (événement) | 1 500 | ≈ 16 | ≈ 1 h 15 |

Tous les skins viennent des caisses, sauf :
- le passe (skins de base, camos cachés, couteaux du passe) ;
- le skin de départ Service ;
- l'offre STARTER PACK (couteau Rookie).

**Doublons** : un objet déjà possédé est rendu en pièces, selon sa rareté.

| Rareté | Pièces rendues |
|---|---|
| STANDARD | 40 |
| UNCOMMON | 90 |
| RARE | 220 |
| EPIC | 600 |
| LEGENDARY | 1 500 |
| MYTHIC | 3 500 |

Un HOLLYQUILL n'est jamais en double : un joueur qui l'a déjà ne peut plus le tirer, et sa part va aux autres objets.

**Chances** (affichées dans le jeu AVANT tout achat, et recalculées quand un objet devient impossible à obtenir :
HOLLYQUILL épuisé, ou pas encore installé). Chaque objet d'une rareté a la même part :

### STARTER CRATE (250 pièces)

| Rareté | Chance de la rareté | Objets (chance de chacun) |
|---|---|---|
| EPIC | 3.0 % | Gold, Cyber, couteau Toxic, couteau Royal (0.75 % chacun) |
| RARE | 17.0 % | Carbon, Heritage, couteau Cobra, couteau Ruby, couteau Glacier (3.4 % chacun) |
| UNCOMMON | 35.0 % | Desert Tan, Arctic, couteau Navy, couteau Rustbelt, couteau Bone (7.0 % chacun) |
| STANDARD | 45.0 % | Stock, couteau Graphite, couteau Field Olive (15.0 % chacun) |

### OUTLAW CRATE (800 pièces)

| Rareté | Chance de la rareté | Objets (chance de chacun) |
|---|---|---|
| LEGENDARY | 4.0 % | Void, Gaia, couteau Inferno, couteau Gilded Edge (1.0 % chacun) |
| EPIC | 18.0 % | Gold, Cyber, couteau Toxic, couteau Royal (4.5 % chacun) |
| RARE | 38.0 % | Carbon, Heritage, couteau Cobra, couteau Ruby, couteau Glacier (7.6 % chacun) |
| UNCOMMON | 40.0 % | Desert Tan, Arctic, couteau Navy, couteau Rustbelt, couteau Bone (8.0 % chacun) |

### BOUNTY CRATE (2000 pièces)

| Rareté | Chance de la rareté | Objets (chance de chacun) |
|---|---|---|
| MYTHIC | 5.0 % | RGX Cyber, RGX Crimson, RGX Cobalt, RGX Gold, RGX Violet, Water Gun, Wyrmfire, couteau Phantom (0.62 % chacun) |
| LEGENDARY | 18.0 % | Void, Gaia, couteau Inferno, couteau Gilded Edge (4.5 % chacun) |
| EPIC | 37.0 % | Gold, Cyber, couteau Toxic, couteau Royal (9.2 % chacun) |
| RARE | 40.0 % | Carbon, Heritage, couteau Cobra, couteau Ruby, couteau Glacier (8.0 % chacun) |

### LEGEND VAULT (5000 pièces)

| Rareté | Chance de la rareté | Objets (chance de chacun) |
|---|---|---|
| MYTHIC | 20.0 % | RGX Cyber, RGX Crimson, RGX Cobalt, RGX Gold, RGX Violet, Water Gun, Wyrmfire, couteau Phantom (2.5 % chacun) |
| LEGENDARY | 40.0 % | Void, Gaia, couteau Inferno, couteau Gilded Edge (10.0 % chacun) |
| EPIC | 40.0 % | Gold, Cyber, couteau Toxic, couteau Royal (10.0 % chacun) |

### CHRISTMAS CRATE (1500 pièces)

| Rareté | Chance de la rareté | Objets (chance de chacun) |
|---|---|---|
| LIMITED | 0.50 % | Hollyquill (0.50 % chacun) |
| LEGENDARY | 6.5 % | Frostbite (6.5 % chacun) |
| EPIC | 18.0 % | Candy Cane, couteau Aurora (9.0 % chacun) |
| RARE | 35.0 % | couteau Tinsel, couteau Evergreen (17.5 % chacun) |
| UNCOMMON | 40.0 % | couteau Peppermint, couteau Gingerbread (20.0 % chacun) |


## 4. HOLLYQUILL : 100 exemplaires dans tout le jeu

- Seule source : la CHRISTMAS CRATE (0,5 %, soit en moyenne 1 caisse sur 200).
- Le compteur est commun à tous les serveurs (DataStore `SS_Limites_v1`) et réservé par UpdateAsync, donc **jamais
  de 101e**, même si deux joueurs ouvrent en même temps.
- Chaque exemplaire porte « CHRISTMAS 2026  #37 / 100 ».
- Quand les 100 sont partis, sa part de chance va aux autres objets de la caisse (affiché).
- **Date de fin** de l'événement : `C.NOEL.FIN` = 6 janvier 2027 à 00:00 UTC. À confirmer par le user.
- Après cette date, la caisse n'est plus vendue ni donnée ; celles déjà gagnées restent ouvrables.

## 5. Récompenses de connexion (10 jours)

Une récompense par jour (UTC). Un jour raté ne remet rien à zéro.

| Jour | Récompense |
|---|---|
| 1 | 100 pièces |
| 2 | 150 pièces |
| 3 | STARTER CRATE |
| 4 | 200 pièces |
| 5 | +250 XP |
| 6 | OUTLAW CRATE |
| 7 | 300 pièces |
| 8 | +400 XP |
| 9 | 400 pièces |
| **10** | **BOUNTY CRATE + 500 pièces** (pendant Noël : CHRISTMAS CRATE + 500) |

## 6. Mode classé

- Duel 1 contre 1 entre vrais joueurs, premier à 7 kills (4 min au plus ; égalité = nul).
- Débloqué au palier 5.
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

| Produit | Contenu | Robux |
|---|---|---|
| Pocket of Coins | 500 pièces | 49 |
| Bag of Coins | 1 200 pièces | 99 |
| Sack of Coins | 2 800 pièces | 199 |
| Chest of Coins | 7 500 pièces | 449 |
| Mountain of Coins | 17 000 pièces | 899 |
| Premium Pass | piste premium du passe | 399 |
| Premium Pass + 10 Tiers | premium + 10 paliers | 649 |
| +1 Tier | 1 palier | 35 |
| +10 Tiers | 10 paliers | 279 |
| Starter Crate | 1 caisse | 20 |
| Outlaw Crate | 1 caisse | 65 |
| Bounty Crate | 1 caisse | 160 |
| Legend Vault | 1 caisse | 399 |
| Christmas Crate | 1 caisse (pendant Noël) | 119 |
| Starter Pack | 1 500 pièces + Outlaw Crate + couteau Rookie (une fois) | 99 |
| 2X Coins (game pass) | pièces gagnées en jouant x2 | 299 |

Règles :
- **Jamais payé sans recevoir, jamais reçu deux fois** : chaque reçu est noté dans la sauvegarde du joueur
  (`recus[PurchaseId]`) AVANT de répondre « accordé » à Roblox. Si l'écriture rate, Roblox reproposera le reçu plus
  tard.
- Premium déjà possédé -> 4 000 pièces. Paliers au-delà de 50 -> 400 pièces chacun.
- **Objets aléatoires payants** (caisses, paliers, Starter Pack) : les chances sont affichées avant l'achat, et ces
  produits sont cachés aux joueurs des pays où c'est interdit (`PolicyService:GetPolicyInfoForPlayerAsync`,
  `ArePaidRandomItemsRestricted`). Ces joueurs peuvent acheter les caisses avec des pièces, et certains skins
  directement en pièces (colonne `direct` de `C.RARETES`).
