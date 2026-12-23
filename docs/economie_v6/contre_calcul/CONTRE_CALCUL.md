# Contre-calcul de l'économie v6 (23/12/2026)

Calcul refait à part, avec `contre_calcul.py` (même dossier). Sources lues : `HYPOTHESES.md`, `proposition.json`,
`LobbyCommun.lua`, `Economie.lua`, `Echanges.lua`. Ni l'étude, ni ses résultats n'ont été ouverts.

Parties du script : `chances`, `revente`, `passe`, `abus`, `mois`, `remedes`,
`temps <table> <caisse> <profil> <parties/j> <essais> [scénario] [bienvenue 0/1]`.

## Résumé

| Point | Résultat | Verdict |
|---|---|---|
| Total 100 %, luck x2, aucune part négative | Bon pour les 6 caisses, avec et sans Mosquito, Hollyquill épuisé | D'accord |
| RGX et Hollyquill | RGX 4,5 % et 10 % (9 / 20 avec luck) ; Hollyquill 0,2 / 0,4 % (0,4 / 0,8 avec luck) | D'accord |
| Skins absents | Bon dans les cas prévus. Gaia + Mosquito absents : total faux | D'accord, avec réserve |
| Revente des doublons | Jamais rentable. Pire cas 42,7 % du prix (BOUNTY, luck x2) | D'accord |
| Passe gratuit, récompenses directes | Jamais moins en cumul | D'accord |
| Passe gratuit, ce qu'il rapporte vraiment | Pièces tirées des caisses : 8 740 -> 552 | Pas d'accord avec « ne perd rien » |
| Premier LEGENDARY aujourd'hui (sans Mosquito) | Plus lent qu'avant | À signaler |
| Multi-comptes | Fortement aggravé | Pas d'accord en l'état |

## Revente (on possède tout), pièces par ouverture

| Caisse | Avant, sans luck | Avant, x2 | Après, sans luck | Après, x2 | Après sans Mosquito, sans / x2 |
|---|---|---|---|---|---|
| OUTLAW | 492 (39,4 %) | 530 (42,4 %) | 347 (27,8 %) | 387 (30,9 %) | 346 / 383 |
| BOUNTY | 1 298 (40,0 %) | 1 586 (48,8 %) | 998 (30,7 %) | 1 388 (42,7 %) | 903 / 1 196 |
| LEGEND VAULT | 2 386 (29,8 %) | 3 021 (37,8 %) | 1 770 (22,1 %) | 2 540 (31,8 %) | 1 620 / 2 240 |
| CHRISTMAS | 754 (6,0 %) | 1 081 (8,6 %) | 1 533 (12,3 %) | 2 165 (17,3 %) | 1 371 / 1 818 |

Monte-Carlo (4 millions d'ouvertures par case) : mêmes valeurs à moins de 2 pièces près.

## Passe gratuit

- Récompenses directes : 5 950 pièces, 12 STARTER, 5 OUTLAW, 3 BOUNTY, 1 VAULT avant et après.
- Au palier même, moins qu'avant aux paliers 13, 23, 27 et 30 ; en cumul, jamais.
- Contenu moyen de ces caisses : pièces 8 740 -> 552 ; skins (valeur de revente si doubles) 1 605 -> 7 714 ; XP 3 456 -> 2 160.
- Pièces directes + pièces des caisses : 14 690 -> 6 502. Même en revendant tout : 16 295 -> 14 216.
- Skins en plus : Solaris (13), Eclipse (23), Frostwyrm (30), 7 750 au prix direct.
- Premium : 12 000 pièces avant et après, + Crimsonite, Sovereign, Chronos (3 500 au prix direct).
- 30 jours à 13 parties, caisses ouvertes : OUTLAW 130 -> 98, BOUNTY 67 -> 55, VAULT 43 -> 39.
  Skins différents (hors communs) : environ 2 -> 22 à 26.

## Temps du premier skin (joueur moyen, 13 parties = 1 h par jour, une seule sorte de caisse, sans luck ni Noël)

Heures de jeu, moyenne (médiane entre parenthèses). Simulation.

| Achète | Table | RARE | EPIC | LEGENDARY | MYTHIC |
|---|---|---|---|---|---|
| OUTLAW | avant | jamais | jamais | 16,3 (9,7) | plus de 830 (697), 6 % jamais obtenu |
| OUTLAW | après sans Mosquito | 1,2 (1,0) | 0,08 | 20,0 (12,3) | 327 (208) |
| BOUNTY | avant | jamais | jamais | 7,4 (5,6) | 106 (70) |
| BOUNTY | après sans Mosquito | 1,8 (1,3) | 0,08 | 10,4 (7,4) | 47 (29) |
| BOUNTY | après avec Mosquito | 1,8 (1,3) | 0,08 | 7,0 (5,5) | 46 (29) |
| VAULT | avant | jamais | jamais | 9,2 (7,1) | 79 (52) |
| VAULT | après sans Mosquito | 2,8 (3,2) | 0,08 | 11,7 (8,7) | 34 (21) |
| VAULT | après avec Mosquito | 2,9 (3,2) | 0,08 | 8,2 (6,6) | 34 (21) |

Sans le cadeau de bienvenue : premier EPIC en 3,5 h (VAULT). BOUNTY, après sans Mosquito : débutant 4,0 / 19,9 / 92 h
(RARE / LEGENDARY / MYTHIC), fort 0,8 / 4,9 / 23 h, moyen à 6 parties par jour 1,6 / 8,5 / 37 h.

## Abus (pièces que le compte principal tire en revendant ; il doit déjà avoir le skin)

Repère : joueur moyen honnête, 1 716 pièces par heure de parties.

| Abus | Avant | Après |
|---|---|---|
| Compte neuf, 1 partie (6 min), skins seuls | 3 (26 / h) | 1 101 (11 000 / h) |
| Invitations en chaîne, par compte neuf de 6 min | n'existe pas | 1 447 (14 500 / h) |
| Ferme de connexion, 1 compte, 10 jours (15 min) | 650 | 1 800 |
| La même pendant Noël (5 X2 au 10e jour) | 1 100 | 4 900 |
| Robot 24 h/24, par jour | 990 | 2 350 |

- Le plafond de 5 invitations ne tient pas : chaque compte neuf peut en inviter un autre.
- Les 9 EPIC : 25,5 comptes neufs en moyenne, environ 2,5 h.
- Hollyquill : 1,98 % par compte secondaire au 10e jour de Noël, soit 50 comptes (12,5 h) pour 1. Existe déjà avant.
- Remèdes chiffrés (valeur par heure, pièces restantes comprises) : sans remède 12 300 ; EPIC de bienvenue non
  échangeable 2 300 ; échange ouvert seulement au palier 10 : 2 200.
- Aucune boucle de caisses : OUTLAW -> BOUNTY -> VAULT, la VAULT ne contient pas de caisse.

## À corriger avant de coder

1. `fixe` et `en_attendant_mosquito` n'existent pas dans `C.chances`. Sans la table d'attente, GAIA passerait à 9 %
   (BOUNTY) et 20 % (VAULT).
2. Gaia + Mosquito absents : BOUNTY 95,5 %, VAULT 90 % (91 / 80 avec luck). Il faut redistribuer le reste.
3. Solaris, Eclipse, Frostwyrm, Crimsonite, Sovereign, Chronos ont `source = "caisse"`. Passer à `"passe"`, sinon ils
   s'échangent, se vendent et restent achetables dans la boutique des pays sans caisses.
4. Dawnlotus et Reckoning ont `source = "bientot"` (le code dit que leur place n'est pas décidée).
5. Mosquito n'est pas dans `C.OBJETS`.
6. CHRISTMAS X2 : MYTHIC 2,5 % (avant 8 %), contre 7 % dans la CHRISTMAS normale. Seul le Hollyquill est doublé.

## Limites

- Le Lua n'a pas été exécuté : `C.chances` est réécrit en Python.
- Invitations et cadeau de bienvenue ne sont pas codés : leurs règles exactes sont supposées.
- La récompense de fin demande 90 s de présence : si le cadeau suit la même règle, un compte neuf irait plus vite
  que 6 min.
- Les pièces restantes d'un compte secondaire sont converties au meilleur taux, même sous le prix d'une caisse dans
  les lignes de connexion (approximation).
