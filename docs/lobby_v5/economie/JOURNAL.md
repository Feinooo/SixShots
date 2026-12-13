# Journal de l'agent ÉCONOMIE (LOBBY v5) — couleurs à 10 Robux, luck, VIP

Reprise : lire ce journal, puis `API.md` (le format promis aux autres agents), puis les patchs déjà écrits dans
`patchs/`. Chaque patch est relu contre le dépôt avant d'être considéré comme fini (colonne « relu »).

## Où j'en suis
| Étape | État |
|---|---|
| Lecture (contrat, COMMUN, INTERFACES, prompt, état des lieux D/E, ECONOMIE.md v4, fichiers source) | fait |
| Règle Roblox des objets aléatoires payants relue (page officielle) | fait |
| Décisions (luck, prix, VIP, couleurs) | fait (voir plus bas) |
| API.md (publié tôt pour BOUTIQUE / INVENTAIRE / OUVERTURE / ADMIN) | fait |
| Patchs écrits (sources : `gen/p_*.py`, fabriqués + vérifiés par `gen/gen_patchs.py`) | fait : LobbyCommun 13 blocs, Economie 20, ArenaServer 2, Etat 4, ClientChatBots 1, ClientLobby 1, AnimsSkins 1 ; tous trouvés 1 fois, équilibre des blocs Lua identique avant/après ; dry-run de apply_patch.py OK |
| Module TitreVIP.lua (`src/StarterPlayerScripts/ClientLobby/TitreVIP.lua`, à moi) | fait |
| Vérification des chances avec la luck sur toutes les caisses (script `scratchpad/eco_luck.py`) | fait : 100 % partout, aucune part négative (luck 1 / 1,5 / 2, avec et sans HOLLYQUILL) |
| Relecture ligne à ligne des fichiers patchés (dossier d'essai) + essai combiné avec les patchs ADMIN | fait |
| PRODUITS.md, ECONOMIE.md v5 (section en haut + tableaux des chances par caisse) | fait |
| COMPTE_RENDU.md | fait |

## Journal daté
### 2026-12-13
- Démarrage (pas de reprise : dossier vide). Lu : contrat, COMMUN, INTERFACES, prompt v5 en entier, état des lieux,
  ECONOMIE.md (v4), LobbyCommun, Economie, ArenaServer (SKINS, familleSkin, charger, publier, bots, init), AdminLobby,
  Etat, ClientChatBots, ClientLobby.client, contrats BOUTIQUE / OUVERTURE / ADMIN / INVENTAIRE (pour coller à ce qu'ils
  attendent). Page Roblox « paid random items » relue : un objet qui modifie une probabilité = objet aléatoire payant,
  effet expliqué EN CHIFFRES avant l'achat, chances affichées mises à jour quand il est actif.
- Constat : avec la formule d'INTERFACES (seule la rareté la plus commune absorbe), le plafond est 2,45 (CHRISTMAS
  CRATE X2 : LIMITED+MYTHIC+LEGENDARY = 20,4 % contre 29,6 % pour la plus commune) et 2,59 pour la LEGEND VAULT.
  -> C.LUCK.MAX = 2 (passe partout, la plus petite part restante = 9,2 % dans la X2). Affinage : si un jour la plus
  commune ne suffit pas, la différence est prise sur la suivante, puis la suivante (jamais de part négative) ; tout en
  dernier recours on renormalise. Le serveur vérifie toutes les caisses au démarrage (warn si problème).
- Décisions : voir API.md §« Choix » et COMPTE_RENDU.md.
- Patchs écrits par des générateurs (`gen/p_lobbycommun.py`, `gen/p_economie.py`, `gen/p_autres.py`, 4 espaces = 1
  tabulation) ; `gen/gen_patchs.py <racine> <dossier d'essai>` refait les JSON, vérifie chaque old_string (1 fois,
  dans l'ordre), écrit les fichiers patchés dans le dossier d'essai et compare l'équilibre des blocs Lua avant/après.
  Résultat : TOUT OK, et `apply_patch.py --dry` du pilote OK sur les 7 fichiers.
- Relu dans le dossier d'essai : peutEquiperSheriff (2e valeur "base"), migration des couleurs AVANT la remise à
  Service, publier (luck/vip/ca), cotes (pct + base), tirer (luck), ouvrir (res.luck), reçus luck/couleur, VIP.
  Toutes les fonctions appelées existent (ctx.CONFIG, ctx.publier, ctx.sauvegarderAsync, ctx.donnees, liste, evt,
  STUDIO, MarketplaceService ; E.luckPubliee / E.nettoyerLuck / E.estVIP sont des champs lus à l'appel : ordre OK).
- Essai combiné : patch ADMIN (Economie : estTesteur ; ArenaServer : publier + ctx) appliqué d'abord, puis les miens :
  OK (aucun chevauchement). Je ne touche pas à E.estTesteur.
- AnimsSkins : LobbyCommun ne requiert rien (pas de boucle de require) ; tous les ids « RGX_ » de SKINS sont dans
  C.OBJETS, donc familleKills donne exactement l'ancien résultat.
- PRODUITS.md (9 produits, descriptions exactes, icônes proposées), ECONOMIE.md v5 (tableaux sans / 1.5X / 2X
  générés par `scratchpad/eco_tables.py`), COMPTE_RENDU.md.
