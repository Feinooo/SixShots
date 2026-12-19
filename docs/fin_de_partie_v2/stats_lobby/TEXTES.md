# TEXTES — chantier « stats_lobby » (panneau MATCH RESULTS du lobby)

Clé = texte anglais EXACT affiché (ClientTraduction remplace le texte entier). Pseudos, noms de maps, chiffres,
« # », « X » (croix), « x3 », « 2X » et « #2 » (place sur la pilule) sont marqués `SansTraduction` : rien à traduire.

## Nouveaux textes (à ajouter aux 15 dictionnaires)

| Texte anglais exact | Où | Proposition FR |
|---|---|---|
| `MATCH RESULTS` | titre du panneau + pilule qui le rouvre (à droite de l'écran) | `RÉSULTATS DU MATCH` |
| `BEST K/D` | encart en bas à gauche : le meilleur ratio kills / morts du match | `MEILLEUR K/D` |
| `Play the next match to earn rewards!` | bas à droite, pour un joueur resté au lobby (pas de gains) | `Joue le prochain match pour gagner des récompenses !` |

Le titre et la pilule rétrécissent tout seuls si la traduction est longue (AutomaticSize / une ligne) ; garder
`MATCH RESULTS` en MAJUSCULES dans toutes les langues qui en ont.

## Textes déjà traduits, réutilisés tels quels (rien à faire)

`KILLS`, `DEATHS`, `K/D`, `STREAK`, `PLAYER`, `YOU`, `BEST STREAK`, `COINS`, `XP`, `MATCH COMPLETE`, `NO WINNER`,
`TIE-BREAK: FEWER DEATHS`, `TIE-BREAK: REACHED IT FIRST`, `You finished #{1}`,
`You finished #{1}   -   WIN STREAK {2}` (mêmes espaces que l'écran de fin d'ArenaJeu).
