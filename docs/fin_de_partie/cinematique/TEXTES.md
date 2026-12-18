# TEXTES — cinématique de fin (à ajouter aux 15 langues)

Règle du jeu (docs/traduction/LISEZMOI.md) : la clé = le texte anglais affiché exact ; `{#1}` = partie variable qui
n'accepte qu'un nombre. Ajouter chaque ligne dans CHAQUE `src/ReplicatedStorage/Traductions/<code>.lua` (table
`textes`) et dans `docs/traduction/textes_source.lua`.

## Nouveaux textes (2)

| Texte anglais exact (clé) | Où on le voit | Longueur conseillée |
|---|---|---|
| `SKIP` | bouton en bas à droite de la cinématique de fin (passer la scène) | court (bouton ~120 px, s'élargit un peu) |
| `SKIP {#1}/{#2}` | le même bouton quand plusieurs joueurs regardent : votes / spectateurs, ex. « SKIP 1/3 » | court |

Exemples : fr « PASSER » / « PASSER {#1}/{#2} » ; es « SALTAR » / « SALTAR {#1}/{#2} ».

## Textes déjà traduits, réutilisés tels quels (rien à faire)
`MATCH OVER`, `TIE-BREAK: FEWER DEATHS`, `TIE-BREAK: REACHED IT FIRST`, `KILLS`, `DEATHS`, `BEST STREAK`, `YOU`,
`LEADERBOARD`, `You finished #{1}`, `You finished #{1}   -   WIN STREAK {2}`, `+{1} COINS     +{2} XP`,
`MATCH COMPLETE`, `LEVEL UP`, `LEVEL {1}`.

## Jamais traduits
Noms des maps (bande du haut), pseudos (cartes et classement), « #1 », « #2 »... (places), chiffres.
