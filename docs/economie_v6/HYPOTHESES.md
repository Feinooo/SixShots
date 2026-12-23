# Hypothèses, données d'entrée et contraintes (sans aucun résultat)

Pour quelqu'un qui veut refaire les calculs lui-même. **N'ouvre ni `ETUDE.md`, ni `TABLEAU_CAISSES.md`, ni
`resultats.txt` avant d'avoir fini.**

- `proposition.json` contient les tables brutes : `avant` (le jeu aujourd'hui) et `apres` (la proposition à vérifier).
  Il n'y a aucun résultat dedans.
- La source de `avant` est `src/ReplicatedStorage/LobbyCommun.lua` (`C.CAISSES`, `C.LOTS`, `C.RARETES`, `C.PASSE`).
  En cas de doute, c'est le code qui a raison : plusieurs chiffres de `docs/lobby/ECONOMIE.md` sont périmés (voir §7).

## 1. Raretés et valeur d'un skin (pièces)

| Rareté | Rang | Vendre un doublon | Rendu d'office si le skin ne s'échange pas | Prix direct (pays sans caisses) |
|---|---|---|---|---|
| COMMON | 1 | ne se vend pas | 20 | 300 |
| UNCOMMON | 2 | 150 | 50 | 750 |
| RARE | 3 | 400 | 120 | 2 000 |
| EPIC | 4 | 1 000 | 350 | 5 000 |
| LEGENDARY | 5 | 2 500 | 2 500 | 12 000 |
| MYTHIC | 6 | 5 000 | 5 000 | 25 000 |
| LIMITED (Hollyquill) | 7 | ne se vend pas | 0 | pas en vente |

On ne vend qu'un exemplaire **en plus** (il en reste toujours un).

## 2. Prix des caisses (ne bougent pas)

| Caisse | Pièces | Robux |
|---|---|---|
| STARTER | jamais vendue | jamais vendue |
| OUTLAW | 1 250 | 35 |
| BOUNTY | 3 250 | 89 |
| LEGEND VAULT | 8 000 | 179 |
| CHRISTMAS (Noel) | 12 500 | 249 |
| CHRISTMAS X2 (NoelX2) | cadeau du 10e jour (5 d'un coup) | jamais vendue |

Packs de pièces : 800 / 1 700 / 3 600 / 8 500 / 18 000 pièces pour 25 / 49 / 99 / 199 / 399 R$.

## 3. Formule des chances (`C.chances`)

1. Chaque caisse a un % par rareté. Une rareté sans entrée disponible disparaît, et le reste est remis à 100 %.
2. **Luck** (1 ou 2) : chaque rareté de rang 5 et plus est multipliée par la luck. La rareté la plus commune paie la
   différence, puis la suivante si elle ne suffit pas.
3. Dans une rareté, chaque entrée disponible a la même part.
4. **Ajout proposé** : une table facultative `fixe` par caisse, `{ id = % exact }`. Une entrée fixe garde ce %
   (multiplié comme sa rareté par la luck) ; les autres entrées de la rareté se partagent le reste à parts égales.

Une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck.

## 4. Gains en jouant (`C.ECO`)

- Kill 5 pièces et 10 XP ; à la tête +2 pièces et +5 XP ; partie finie 20 pièces et 50 XP ; 1er / 2e / 3e : +30 / 20 / 10
  pièces et +80 / 40 / 20 XP. Pas de plafond de kills. Les 3 premières parties du jour : XP x2.
- Une partie = 4,6 min tout compris. 1 h par jour = 13 parties.

| Profil (hypothèse) | Kills (dont tête) | Place | Pièces | XP |
|---|---|---|---|---|
| débutant | 6 (2) | 4e | 54 | 120 |
| moyen | 18 (6) | 3e | 132 | 280 |
| fort | 45 (15) | 1er | 305 | 655 |

- Passe : passer du palier n au palier n+1 coûte `min(150 + 75 x (n - 1), 2250)` XP. Palier 1 offert (les deux
  pistes). Après le palier 50 : 100 pièces toutes les 2 250 XP.
- Connexion, 10 jours en boucle : 50 pièces, 75 pièces, STARTER, 100 pièces, 300 XP, 125 pièces, OUTLAW, 500 XP,
  200 pièces, BOUNTY + 250 pièces (pendant Noël : 5 NOEL X2 à la place du 10e jour ; ignoré dans les temps de jeu).

## 5. Joueur simulé (temps pour un premier skin)

- Ne paie rien, pas de VIP, pas de luck. Prend la piste gratuite et les cadeaux de connexion.
- Ouvre tout de suite ses caisses, met **toutes** ses pièces dans une seule sorte de caisse, vend ses doublons.
- « Après » seulement : à la fin de sa 1re partie, un EPIC au hasard parmi les 9 des caisses.
- Les Sheriffs de départ (COMMON) ne comptent pas comme premier skin.

## 6. Contraintes à vérifier sur `apres`

1. RGX : exactement 4,5 % dans la BOUNTY et 10 % dans la VAULT (sans luck).
2. Hollyquill : 0,2 % dans la CHRISTMAS, 0,4 % dans la X2 (sans luck).
3. Total 100 % sans luck et avec luck x2, aucune part négative.
4. Avec luck x2, chaque entrée LEGENDARY et plus est multipliée par exactement 2.
5. Possède-tout + luck x2 : la valeur de revente moyenne d'une caisse reste sous son prix.
6. Aucun de ces skins dans une caisse : Frostwyrm, Crimsonite, Sovereign, Solaris, Chronos, Eclipse, Wyrmfire.
7. Tous les skins suivants dans au moins une caisse qui reste après Noël : 7 UNCOMMON, 8 RARE, 9 EPIC, Gaia, RGX,
   Mosquito, Water Gun, Requiem, Dawnlotus, Reckoning (listes dans `groupes`).
8. Accroches affichées vraies : STARTER « Coins, XP and crates » ; OUTLAW « Chance of GAIA » ; BOUNTY « Chance of a
   Mythic » ; VAULT « Best Mythic odds » ; CHRISTMAS « Only 100 HOLLYQUILL in the whole game » ; X2 « 2X HOLLYQUILL CHANCE ».
9. Passe : piste gratuite, Frostwyrm au palier 30, + 1 UNCOMMON + 1 RARE ; piste premium, 2 UNCOMMON + 1 RARE, Wyrmfire
   seul au palier 50, aucune caisse ni XP. Le joueur gratuit ne perd ni pièce ni caisse, à aucun palier.
10. Le Mosquito n'est pas encore fini : `en_attendant_mosquito` donne les % de remplacement tant qu'il n'est pas là.
    Les contraintes 1 à 8 doivent aussi tenir dans ce cas (sauf la 7 pour lui).

## 7. Hypothèses prises pour les abus

- Un passage « connexion » d'un 2e compte : 1,5 min. Une 1re partie sur un compte neuf : 6 min en tout.
- Un robot qui bouge sans jouer : 20 pièces et 50 XP par partie (aucun kill).
- Les pièces et l'XP ne s'échangent pas, seuls les skins passent d'un compte à l'autre.
- Invitations : 1 OUTLAW par ami nouveau qui finit sa 1re partie, 5 au plus par compte.
- Périmé dans `ECONOMIE.md` : prix des caisses en pièces (1 500 / 4 000 / 10 000 / 15 000), XP par kill (15), plafond de
  20 kills payés. Le code dit 1 250 / 3 250 / 8 000 / 12 500, 10 XP, aucun plafond.
