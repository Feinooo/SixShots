# Étude économie v6 : caisses et passe

2026-12-23. Proposition chiffrée, à valider avant de toucher au jeu. Rien n'a été modifié en dehors de ce dossier.

| Fichier | Contenu |
|---|---|
| `TABLEAU_CAISSES.md` | les caisses avant / après, pour quelqu'un qui n'y connaît rien |
| `proposition.json` | les tables brutes, avant et après |
| `simulation.py`, `resultats.txt` | calcul exact + simulation (2 millions d'ouvertures par caisse, avec et sans luck) |
| `HYPOTHESES.md` | données et contraintes seules, pour un contre-calcul |

## 1. Les caisses proposées

Chances en %, sans luck. Entre parenthèses, avec la luck x2.

| Caisse | UNCOMMON | RARE | EPIC | LEGENDARY | MYTHIC | LIMITED |
|---|---|---|---|---|---|---|
| OUTLAW | 56 (54) | 32 (32) | 10 (10) | 2 (4) | | |
| BOUNTY | | 48 (32) | 36 (36) | 13,5 (27) | 2,5 (5) | |
| VAULT | | | 62 (24) | 30 (60) | 8 (16) | |
| CHRISTMAS | | | 62,8 (25,6) | 30 (60) | 7 (14) | 0,2 (0,4) |
| CHRISTMAS X2 | | 49,1 (34,2) | 36 (36) | 12 (24) | 2,5 (5) | 0,4 (0,8) |

STARTER : COMMON 20 (100 pièces, 300 XP), UNCOMMON 64 (7 skins et 750 XP), RARE 12 (600 pièces, 1 500 XP), EPIC 3,5
(OUTLAW CRATE), LEGENDARY 0,5 (BOUNTY CRATE).

Ce qu'il y a dedans :

- **UNCOMMON** : Glacier, Venom, Sakura, Cobalt, Viper, Nebula, Aegis.
- **RARE** : Valkyrie, Tempest, Phantom, Inferno, Ronin, Pulse, Zenith, Vortex.
- **EPIC** : Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova.
- **LEGENDARY** : OUTLAW = Gaia et BOUNTY CRATE ; BOUNTY et VAULT = RGX, Gaia, Mosquito ; CHRISTMAS et X2 = Gaia,
  Mosquito, BOUNTY CRATE (pas de RGX : ses chances sont fixées par le user dans deux caisses, je n'en ajoute pas une 3e).
- **MYTHIC** : Water Gun, Requiem, Dawnlotus, Reckoning ; + LEGEND VAULT dans BOUNTY, CHRISTMAS et X2.

### Pourquoi ouvrir chacune

| Caisse | Sa raison d'être | Pour 10 000 pièces dépensées |
|---|---|---|
| STARTER | découvrir : le premier skin d'un nouveau, plus un coup de pouce en XP | (cadeau) |
| OUTLAW | un skin pour presque rien, la meilleure pour les RARE | 2,6 RARE (BOUNTY : 1,5) |
| BOUNTY | la meilleure pour les EPIC et les LEGENDARY en pièces | 1,1 EPIC et 0,42 LEGENDARY (VAULT : 0,8 et 0,38) |
| VAULT | EPIC ou mieux à chaque fois, la meilleure pour les MYTHIC | 0,10 MYTHIC (BOUNTY : 0,06) |
| CHRISTMAS | la seule à vendre avec un HOLLYQUILL | sinon, moins bonne affaire que la VAULT |

En Robux, la VAULT passe devant la BOUNTY pour les LEGENDARY aussi (0,168 contre 0,153 pour 100 R$).

### Mes choix

1. **Des skins à la place des pièces.** 28 skins n'étaient nulle part, et une caisse qui rend 300 pièces ne fait pas rêver.
   Un doublon n'est jamais perdu : il se vend ou s'échange.
2. **MYTHIC à 8 % dans la VAULT.** Un joueur moyen, 1 h par jour, qui met tout dans la VAULT en a en moyenne 1,4 différent
   en 60 jours. Il vaut mieux monter une chance plus tard que la baisser.
3. **Le Water Gun baisse** : 0,71 -> 0,5 % dans la BOUNTY et 2,86 -> 2 % dans la VAULT, parce qu'il partage maintenant avec
   3 autres MYTHIC. Un MYTHIC, n'importe lequel, sort 2,8 fois plus souvent dans ces deux caisses.
4. **La X2 est plus modeste que la CHRISTMAS payante.** Cinq caisses gratuites aussi riches vaudraient presque cinq VAULT, et
   la VAULT du palier 50 ne ferait plus envie. Avec ma version, le cadeau du 10e jour donne en moyenne 2,6 RARE,
   1,9 EPIC et 0,4 LEGENDARY. Point à montrer au user : le nom « X2 » ne concerne que le Hollyquill.
5. **La CHRISTMAS reste chère pour ce qu'elle donne** (hors Hollyquill, 60 % de son prix en valeur de skins, contre 109 %
   pour la VAULT ; aujourd'hui : 8 %). Son prix ne bouge pas, c'est une décision du user.
6. **La STARTER donne moins de pièces et d'XP** : 46 pièces et 180 XP en moyenne (avant 110 et 288), contre 0,56 skin. Sur les
   12 du passe : -768 pièces et -1 300 XP (environ 5 parties), + 6 à 7 skins UNCOMMON.

Les 6 accroches affichées restent vraies sans rien changer. Celle de la VAULT, « Best Mythic odds », est
discutable aujourd'hui (la X2 affiche 8 % de MYTHIC, une LEGEND VAULT, contre 5,7 %) et devient vraie : 8 contre 7 et 2,5.

## 2. Faut-il des poids par skin ?

**Non pour les chiffres, oui pour la sécurité du RGX.** Avec des parts égales, 3 LEGENDARY dans 13,5 % font bien 4,5 %
chacun, et 3 dans 30 % font 10 %. Mais c'est fragile :

- si le modèle du Mosquito manque (pas fini, pas chargé), le RGX monte à **6,75 %** et **15 %** ;
- si on ajoute un 4e LEGENDARY, le RGX baisse.

**Structure conseillée : une seule table facultative par caisse, `fixe`, avec directement le % affiché.**

```lua
{ id = "Bounty", ..., chances = { MYTHIC = 2.5, LEGENDARY = 13.5, EPIC = 36, RARE = 48 }, fixe = { RGX_Green = 4.5 }, objets = { ... } }
{ id = "Vault",  ..., chances = { MYTHIC = 8, LEGENDARY = 30, EPIC = 62 },                fixe = { RGX_Green = 10 },  objets = { ... } }
```

- Règle : `k = part finale de la rareté / part écrite` (k = 2 avec la luck x2). Une entrée fixe a `fixe x k` ; les autres
  entrées de la rareté se partagent le reste à parts égales. Seule la dernière boucle de `C.chances` change.
- Sans `fixe`, une caisse marche exactement comme aujourd'hui. Pourquoi pas un « poids » : 4,5 se lit et se vérifie tout de
  suite, un poids oblige à recalculer.
- Cas limite : s'il ne reste **que** des entrées fixes dans la rareté, le surplus doit aller à la rareté la plus commune.
- Au démarrage du serveur, ajouter au contrôle existant : RGX = 4,5 et 10, Hollyquill = 0,2 et 0,4.

**Tant que le Mosquito n'est pas prêt**, ne pas le mettre dans les caisses et utiliser : BOUNTY LEGENDARY 9 / RARE 52,5 ; VAULT
LEGENDARY 20 / EPIC 72 ; CHRISTMAS LEGENDARY 20 / EPIC 72,8 ; X2 LEGENDARY 8 / RARE 53,1. Sinon Gaia prendrait sa part puis
la reperdrait.

À changer en même temps dans le catalogue :

- `source = "passe"` pour les 6 skins du passe : plus en vente, ni échange, ni revente, tout suit seul ;
- `source = "caisse"` pour Dawnlotus, Reckoning et le Mosquito : les pays sans caisses pourront les acheter en pièces ;
- les descriptions Roblox des 4 caisses vendues, qui parlent de pièces qu'on ne gagne plus.

## 3. Revendre n'est jamais rentable

Le pire cas : le joueur possède déjà tout, donc il revend **chaque** skin, avec la luck x2 en permanence.

| Caisse | Prix | Rendu sans luck | Rendu avec luck x2 | Avant, luck x2 |
|---|---|---|---|---|
| OUTLAW | 1 250 | 347 (28 %) | 387 (31 %) | 42 % |
| BOUNTY | 3 250 | 998 (31 %) | **1 388 (43 %)** | 49 % |
| VAULT | 8 000 | 1 770 (22 %) | 2 540 (32 %) | 38 % |
| CHRISTMAS | 12 500 | 1 533 (12 %) | 2 165 (17 %) | 9 % |

En moyenne, on perd toujours au moins 57 % de sa mise. Une caisse payée en Robux rend au mieux 15,6 pièces par Robux, contre 32 à 45
pour les packs de pièces.

## 4. Le passe

| Palier | Piste | Skin | Rareté | Temps de jeu (joueur moyen) |
|---|---|---|---|---|
| 8 | premium | Crimsonite | UNCOMMON | 0,5 h |
| 13 | gratuite | Solaris | UNCOMMON | 1,5 h |
| 18 | premium | Sovereign | UNCOMMON | 2,8 h |
| 23 | gratuite | Eclipse | RARE | 4,4 h |
| **30** | **gratuite** | **Frostwyrm** | **EPIC** | 7,5 h |
| 37 | premium | Chronos | RARE | 11 h |
| 50 | premium | Wyrmfire | SEASON 1 | 17,3 h |

- Les écarts : 5, 5, 5, 7, 7, 13 paliers. Sur chaque piste, la rareté monte toujours. Solaris (soleil) mène à Eclipse, puis
  à la glace du Frostwyrm.
- **La BOUNTY CRATE du palier 30 va au palier 27**, donc plus tôt. Les pièces déplacées aussi sont remises plus tôt.
  Résultat vérifié : **à chaque palier, le joueur gratuit a au moins autant de pièces et de caisses de chaque sorte
  qu'avant**, même s'il s'arrête en route. Pareil pour le Premium.
- Rien ne change sur la piste gratuite après le palier 30.

| Valeur totale (en pièces) | Avant | Après |
|---|---|---|
| Gratuite : pièces | 5 950 | 5 950 |
| Gratuite : caisses | 12 STARTER, 5 OUTLAW, 3 BOUNTY, 1 VAULT | pareil |
| Gratuite : total (caisses au prix, skins au prix direct, hors STARTER) | 29 950 | **37 700** |
| Premium : pièces | 12 000 | 12 000 |
| Premium : total hors Wyrmfire | 12 000 | **15 500** |

Le Premium (149 R$) reste une bonne affaire : ses 12 000 pièces seules coûteraient au moins 266 R$ en packs.

### Les 50 paliers

En gras : ce qui change.

| Palier | Gratuite avant | Gratuite après | Premium avant | Premium après |
|---|---|---|---|---|
| 1 | 50 | 50 | 150 | 150 |
| 2 | STARTER | STARTER | 50 | 50 |
| 3 | Frontier | Frontier | 50 | 50 |
| 4 | 75 | **100** | 75 | **100** |
| 5 | 75 | **100** | 300 | 300 |
| 6 | Marshal | Marshal | 75 | **100** |
| 7 | 100 | **150** | 75 | **125** |
| 8 | STARTER | STARTER | 100 | **Crimsonite** |
| 9 | 100 | **150** | 100 | 100 |
| 10 | Ironclad | Ironclad | 600 | 600 |
| 11 | 100 | **150** | 100 | 100 |
| 12 | OUTLAW | OUTLAW | 100 | 100 |
| 13 | 125 | **Solaris** | 100 | 100 |
| 14 | 250 | **300** | 125 | **150** |
| 15 | Tactical | Tactical | 400 | 400 |
| 16 | 125 | **150** | 125 | **175** |
| 17 | STARTER | STARTER | 125 | **175** |
| 18 | 150 | **200** | 125 | **Sovereign** |
| 19 | 150 | **200** | 150 | 150 |
| 20 | BOUNTY | BOUNTY | 800 | 800 |
| 21 | 150 | **225** | 150 | 150 |
| 22 | STARTER | STARTER | 150 | 150 |
| 23 | 175 | **Eclipse** | 150 | 150 |
| 24 | OUTLAW | OUTLAW | 150 | 150 |
| 25 | 2 STARTER | 2 STARTER | 400 | 400 |
| 26 | 175 | **225** | 150 | 150 |
| 27 | 200 | **BOUNTY** | 150 | 150 |
| 28 | STARTER | STARTER | 175 | 175 |
| 29 | 200 | 200 | 175 | 175 |
| 30 | BOUNTY | **Frostwyrm** | 1 000 | 1 000 |
| 31 | 200 | 200 | 175 | 175 |
| 32 | 225 | 225 | 175 | **225** |
| 33 | OUTLAW | OUTLAW | 175 | **225** |
| 34 | 225 | 225 | 175 | **225** |
| 35 | 2 STARTER | 2 STARTER | 500 | 500 |
| 36 | 250 | 250 | 200 | **250** |
| 37 | STARTER | STARTER | 200 | **Chronos** |
| 38 | 250 | 250 | 200 | 200 |
| 39 | 250 | 250 | 200 | 200 |
| 40 | BOUNTY | BOUNTY | 1 200 | 1 200 |
| 41 | 275 | 275 | 200 | 200 |
| 42 | OUTLAW | OUTLAW | 200 | 200 |
| 43 | 275 | 275 | 225 | 225 |
| 44 | 2 STARTER | 2 STARTER | 225 | 225 |
| 45 | 300 | 300 | 600 | 600 |
| 46 | 300 | 300 | 225 | 225 |
| 47 | OUTLAW | OUTLAW | 250 | 250 |
| 48 | 350 | 350 | 250 | 250 |
| 49 | 350 | 350 | 250 | 250 |
| 50 | LEGEND VAULT + 500 | LEGEND VAULT + 500 | Wyrmfire | Wyrmfire |

Un nombre seul = des pièces.

**Joueurs déjà passés par là** (testeurs) : donner le skin de chaque palier déjà réclamé s'il ne l'a pas. Et pour la BOUNTY :
palier 27 réclamé mais pas le 30 = lui en donner une ; palier 30 réclamé mais pas le 27 = le 27 ne doit plus donner de BOUNTY.

## 5. Les abus

Repère : un joueur moyen gagne **1 720 pièces par heure** en jouant.

**Le changement important : avant, les caisses donnaient des pièces, qui ne s'échangent pas. Maintenant elles donnent des
skins, qui s'échangent.** Une BOUNTY gratuite sur un 2e compte passait 265 pièces de skins au compte principal ; elle en
passera 998. Il faut donc un verrou sur les échanges.

| # | Combine | Possible ? | Chiffre | Parade |
|---|---|---|---|---|
| 1 | Ouvrir pour revendre | non | au mieux 43 % du prix | rien à faire |
| 2 | 2e comptes qui se connectent 10 jours puis donnent leurs skins | **oui** | 1 550 pièces de skins par compte pour 15 min, 3,6 fois le jeu ; 5 075 pendant Noël | **verrou** : échanges ouverts au palier 10 **et** après 10 parties finies ; et, pour fermer tout à fait, voir dessous |
| 3 | Chaîne d'invitations entre ses propres comptes | **oui** | 3 470 pièces par heure, 2 fois le jeu, sans fin | même verrou : tombe à 1 220, moins que jouer |
| 4 | Comptes neufs pour l'EPIC de la 1re caisse | oui si échangeable | 10 000 pièces par heure | exemplaire **lié** : ni échange, ni vente (déjà demandé) |
| 5 | Vendre une couleur à 10 R$ comme un vrai skin | **oui** | une couleur « MYTHIC » contre un vrai MYTHIC = 500 pièces par Robux, 11 fois le meilleur pack ; elle se rachète après l'échange | dans l'échange : étiquette « COLOR, 10 R$ » et « needs the base skin », pas la rareté en gros |
| 6 | Robots qui bougent sans jouer | **oui** | 260 pièces par heure et par compte ; 10 comptes jour et nuit = 19 BOUNTY par jour | récompense de fin seulement avec au moins 1 kill |
| 7 | Deux complices qui se tuent en boucle | oui | s'ils arrivent à 100 kills en 4 min : 1 500 pièces avec x2, 2,4 VAULT par heure (plus aucun plafond depuis le 12-16) | au-delà de 15 kills sur le **même joueur** dans une partie, plus de gain |
| 8 | Luck à vie + temporaire + VIP | non | plafonnée à x2 dans le code | prendre la plus forte, ne jamais multiplier |
| 9 | Pièces x2 + VIP | seulement si on code mal | x4 | un seul « x2 si l'un OU l'autre » |
| 10 | Garder ses caisses et acheter 3 h de luck (9 R$) | oui, sans danger | passe gratuit : 0,9 -> 1,8 LEGENDARY ou mieux | rien, c'est l'usage normal de la luck |
| 11 | Réclamer deux fois un palier | non | le palier est noté avant de donner | attention au déplacement de la BOUNTY (§4) |
| 12 | Beaucoup de comptes pour un HOLLYQUILL | oui, lent | 5 X2 = 2 % par compte, environ 50 comptes pendant 10 jours | même verrou |
| 13 | Se faire passer pour un pays sans caisses (VPN) | peut-être | MYTHIC **au choix** à 25 000 pièces, contre 100 000 en moyenne pour un au hasard en VAULT | à surveiller ; si besoin, 50 000 |
| 14 | Acheter +10 paliers au palier 49 | oui, sans gain réel | 45,5 pièces par Robux (meilleur pack : 45,1) | rien |

**Le verrou ne règle pas tout pour les comptes patients (n° 2).** Un compte qui ne fait que se connecter atteint le palier 10 en
38 jours environ, d'où les 10 parties. Une fois débloqué, il rapporte encore 1 550 pièces de skins tous les 10 jours : c'est limité
(9 300 par compte sur la saison), mais plus rapide que jouer (4 100 pièces par heure). La vraie fermeture : **le cadeau du jour se
réclame après 1 partie finie**. Le gain tombe à 1 520 pièces par heure, moins que jouer. C'est un choix pour le user, car il touche
aux cadeaux de connexion.

**Exemplaire lié, le plus simple** : `d.lies[id] = 1`. Exemplaires qu'on peut échanger = possédés - liés. Pour vendre : au moins 2
exemplaires, dont 1 non lié. Tirer la 1re caisse parmi les EPIC **pas encore possédés** (sinon le cadeau est un doublon
invendable).

## 6. Temps de jeu pour un premier skin, sans payer

Joueur moyen (18 kills par partie), 1 h par jour, toutes ses pièces dans la BOUNTY (dans la VAULT pour le MYTHIC).

| Premier... | Avant | Après |
|---|---|---|
| RARE | jamais | **1,9 h** (1,2 h avec des OUTLAW) |
| EPIC | jamais | **5 min** (1re caisse), puis un 2e à 2,8 h |
| LEGENDARY | 7,3 h | **7,0 h** |
| MYTHIC | 79 h | **34 h** |

Moyennes. La moitié des joueurs va plus vite : pour le MYTHIC, 21 h au lieu de 51 h.

| Après, selon le joueur | RARE | 2e EPIC | LEGENDARY | MYTHIC |
|---|---|---|---|---|
| débutant (6 kills) | 4,0 h | 5,8 h | 14 h | 66 h (avant 162 h) |
| moyen (18 kills) | 1,9 h | 2,8 h | 7,0 h | 34 h (avant 79 h) |
| fort (45 kills) | 47 min | 1,2 h | 3,4 h | 17 h (avant 39 h) |

Skins différents d'un joueur moyen qui n'ouvre que des BOUNTY :

| | UNCOMMON /10 | RARE /10 | EPIC /10 | LEGENDARY /3 | MYTHIC /4 |
|---|---|---|---|---|---|
| après 5 jours | 4,3 | 3,3 | 2,4 | 0,5 | 0,1 |
| après 10 jours | 5,8 | 5,4 | 5,0 | 1,1 | 0,2 |
| après 60 jours | 7,4 | 8,9 | 9,5 | 2,8 | 1,1 |

## 7. Ce dont je ne suis pas sûr

1. **Le nombre de kills d'un vrai joueur.** Les profils viennent des commentaires du code, pas de mesures. Si les joueurs font
   6 kills, tout prend environ 2 fois plus de temps. À revoir avec les vraies données de la première semaine.
2. **La saison de 60 jours est longue pour ce passe.** À 1 h par jour, un joueur moyen le finit en 18 jours, et en 10 jours
   avec l'XP x2 du VIP. Je n'ai pas touché au coût des paliers : à décider par le user.
3. **Un joueur très régulier a presque tous les EPIC en 60 jours.** C'est généreux exprès (chaque EPIC possédé, c'est 4
   couleurs à 10 R$ possibles), mais il faudra de nouveaux skins pour la saison 2.
4. **L'écran des chances** passe de 7 lignes à 25 dans la BOUNTY, et chaque skin y est affiché en 3D
   (`ClientLobby/Caisses.lua`). À mesurer sur un petit téléphone.
5. **Le verrou des échanges** (palier 10 et 10 parties) est une règle nouvelle, que le user n'a pas demandée. Sans elle, les
   combines 2, 3 et 12 restent ouvertes.
6. **Les échanges dans les pays sans caisses** : je n'ai pas vérifié si Roblox les y autorise (combine 13).
7. Les temps du §6 ne comptent pas les cadeaux de Noël ni l'effet du Mosquito absent.
