# Entrées brutes pour refaire les calculs (aucun résultat ici)

Pour un contre-calcul honnête : **n'ouvre ni `PROPOSITION.md`, ni `resultats.txt`, ni `tableau_passe.md`, ni `calculs.py` avant d'avoir fini.**

| Fichier | Contenu |
|---|---|
| `entrees_avant.json` | le jeu avant le changement, extrait du code par `extraire.py` : raretés, skins, lots, caisses, passe, prix |
| `proposition.json` | tables de caisses à vérifier : `B` et `A` (deux variantes), nouvelles raretés, groupes de skins |
| `passe_propose.lua` | les 50 + 50 paliers à vérifier (`P` pièces, `O` skin, `K` caisse et nombre) |

En cas de doute, c'est le code qui a raison : `src/ReplicatedStorage/LobbyCommun.lua`, `src/ServerScriptService/Economie.lua`.

## 1. Valeurs (pièces)

| Rareté | Rang | Vente d'un doublon | Prix direct (skin shop, pays sans caisses) |
|---|---|---|---|
| COMMON | 1 | non | 300 |
| UNCOMMON | 2 | 150 | 750 |
| RARE | 3 | 400 | 2 000 |
| EPIC | 4 | 1 000 | 5 000 |
| LEGENDARY | 5 | 2 500 | 12 000 |
| MYTHIC | 6 | 5 000 | 25 000 |
| LIMITED (Hollyquill) | 7 | non | non |
| SEASON 1 (Wyrmfire) | 8 | non | non |

On ne vend qu'un exemplaire en plus. Les skins du passe et de départ ne se vendent pas et ne s'échangent pas.

| Caisse | Pièces | R$ |
|---|---|---|
| STARTER, CHRISTMAS X2, FIRST SHOT | jamais vendues | jamais vendues |
| OUTLAW | 1 250 | 35 |
| BOUNTY | 3 250 | 89 |
| LEGEND VAULT | 8 000 | 179 |
| CHRISTMAS (`Noel`) | 12 500 | 249 |

R$ : premium 149 ; premium + 10 paliers 229 ; 1 palier 15 ; 10 paliers 99 ; packs 800 / 1 700 / 3 600 / 8 500 / 18 000 pièces pour
25 / 49 / 99 / 199 / 399 ; luck 3 h 9, 1 j 19, 3 j 39, à vie 129. Palier acheté au-delà du 50 : 500 pièces. Premium racheté : 6 000 pièces.

## 2. Formule des chances (`C.chances`)

1. Une rareté sans entrée disponible disparaît ; le reste est remis à 100 % (`total` = somme des raretés présentes).
2. `fixe = { id = % }` : l'entrée garde son % (x 100 / total) ; les autres de sa rareté se partagent le reste à parts égales. S'il ne
   reste que des entrées fixes, le surplus va à la rareté la plus commune.
3. Luck (1 à 2) : LEGENDARY, MYTHIC et LIMITED sont multipliés ; la rareté la plus commune paie, puis la suivante. Une entrée fixe
   est multipliée comme sa rareté.
4. Une caisse gagnée dans une caisse est ouverte à son tour, avec la même luck.

Un skin pas installé, ou le HOLLYQUILL quand les 100 sont partis, compte comme indisponible.

## 3. Contraintes à vérifier

1. RGX : exactement 4,5 % dans BOUNTY et 10 % dans VAULT ; HOLLYQUILL : 0,2 % (CHRISTMAS) et 0,4 % (X2). Sans luck.
2. Chaque caisse fait 100 %, sans part négative : sans luck, avec luck x2, sans le Pirate, sans HOLLYQUILL.
3. Un MYTHIC n'est jamais plus fréquent qu'un LEGENDARY (par skin et par rareté).
4. Revendre tout le contenu (joueur qui possède déjà tout) rapporte moins que le prix de la caisse, luck x1 et x2.
5. Passe : 50 + 50 paliers ; 50 gratuit = 1 LEGEND VAULT seule ; premium = 5 CHRISTMAS, une par palier, aucune dans le gratuit, aucune
   X2 ; skins du passe et Sheriffs de départ aux mêmes paliers qu'avant ; palier 1 premium (offert à tous) sans caisse.
6. Aucun palier ne vaut moins qu'avant, sauf les 500 pièces du 50 gratuit. Aucune caisse d'avant ne disparaît.

## 4. Jouer (hypothèses v6)

Joueur moyen : 132 pièces et 280 XP par partie de 4,6 min, 13 parties par heure et par jour, XP x2 sur les 3 premières du jour. Palier n
vers n+1 : `min(150 + 75 x (n - 1), 2250)` XP.

## 5. Migration à vérifier

`d.passe.rf["12"] = true` veut dire « palier 12 gratuit réclamé » (`rp` : premium). Rien n'enregistre ce qui a été donné. Règle proposée :
un palier réclamé qui passe de pièces à caisse redevient à réclamer, les pièces reçues restent ; un palier qui donne plus de pièces verse la
différence ; palier 50 atteint mais pas réclamé : 500 pièces. À prouver : personne n'a moins qu'avant, rien n'est donné deux fois.
