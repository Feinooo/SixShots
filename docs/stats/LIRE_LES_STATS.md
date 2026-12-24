# Lire les statistiques de SixShot Revolvers (2026-12-24)

But (demande du user) : savoir **où et pourquoi les joueurs quittent**, et lui faire des retours.

- Code : `ServerScriptService/Statistiques.lua` (serveur) et `ClientLobby/Stats.lua` (ce que seul le client voit).
- Rien ne part de Studio : il faut le jeu **publié** et des serveurs redémarrés. Le OWNER et les ADMIN ne sont pas comptés.
- Tester dans Studio : attribut `TestStats` = true sur ServerStorage, tout s'affiche dans la Sortie avec `[STATS]`
  (`TestPasAdmin` = true pour jouer comme un joueur normal). Retirer les deux après.

## Ce qui est envoyé

**Funnel de départ** (Creator Hub > Analytics > Funnels, onboarding), une fois par joueur :

| n° | étape | si on en perd beaucoup ICI (entre l'étape d'avant et celle-ci) |
|---|---|---|
| 1 | Arrivee | |
| 2 | Chargement fini | écran de chargement trop long |
| 3 | Sheriff choisi | écran de choix pas compris |
| 4 | Veut jouer | lobby pas clair : il ne sait pas qu'il doit voter / appuyer sur PLAY |
| 5 | Dans le match | attente du départ ou chargement de la map |
| 6 | Premier tir | il ne comprend pas les commandes |
| 7 | Premier kill | trop dur (bots, visée) |
| 8 | Premier match fini | il s'ennuie ou meurt trop |
| 9 | Deuxieme match | rien ne lui donne envie de rejouer |
| 10 | Trois matchs finis | |

**Funnel « Match »** (à chaque match) : Entre dans le match > Premier kill > Match fini > Rejoue. Champs : `Map - ...`,
`Match no - 1 / 2-3 / 4-9 / 10+`. (Roblox complète les étapes sautées : un joueur sans kill qui finit compte à « Premier kill ».)

**Funnel « Achat Robux »** : Boutique ouverte > Fenetre achat vue > Achete. Champ : `Produit - ...`.
La fenêtre d'achat n'est vue que si elle est refermée sans acheter, ou complétée par l'achat.

**Événements** :

| nom | valeur | champs |
|---|---|---|
| `Depart` | secondes passées dans le jeu | `Ou - ...`, `Matchs finis - ...`, `Derniere place - ...` |
| `Resultat du match` | kills | `Place - ...`, `Map - ...`, `Match no - ...` |
| `Duree du chargement` | secondes | |
| `Attente avant 1er match` | secondes, de la fin du chargement à l'arène | |

`Ou` = Ecran de chargement, Choix du Sheriff, Lobby - pas encore vote, Lobby - attend le depart, Chargement de la map,
En match - vivant, En match - mort, Fin du match, Lobby - sorti du match avant la fin, Lobby - apres un match,
Parti en duel classe, Serveur plein (envoyé vers un autre serveur), Serveur ferme (ces trois-là ne sont pas de vrais départs).

L'appareil, le pays, la langue, nouveau / ancien joueur : Roblox les ajoute tout seul (filtres des graphiques).

## Lire par Open Cloud (`open_cloud_invoke`, univers 10780163284)

`POST /analytics-query-api/v1/universes/10780163284/metrics` (droit `universe.analytics:read`, déjà accordé) :

```json
{"metric":"DailyActiveUsers","granularity":"OneDay","startTime":"2026-12-24T00:00:00Z","endTime":"2026-12-31T00:00:00Z"}
{"metric":"FunnelUserTotalCount","granularity":"None","breakdown":["FunnelStep"],"filter":[{"dimension":"FunnelName","values":["..."],"operation":"In"}],"startTime":"...","endTime":"..."}
{"metric":"CustomEventCount","granularity":"None","breakdown":["CustomField1"],"filter":[{"dimension":"CustomEventName","values":["Depart"],"operation":"In"}],"startTime":"...","endTime":"..."}
```

- Noms exacts des funnels / événements reçus : `POST .../dimension-values` (dimensions `FunnelName`, `FunnelStep`, `CustomEventName`).
- Sessions une par une (anonymes : appareil, durée, images par seconde, étape atteinte) :
  `POST /universe-session-metadata-service/v1/universes/10780163284/play-sessions/query` avec `{"startTime":"...","endTime":"..."}`.
- Aussi utiles : `TotalSessionsEndedInBucket` (durée de la 1re visite), `ForwardD1Retention`, `RFYPlayThroughRate` (clic sur
  l'icône), `ClientCrashRate15m`, `ClientFpsP10`.

Les graphiques ont jusqu'à ~24 h de retard. Ne rien conclure sous ~100 nouveaux joueurs : en dessous, c'est du hasard.

## Règles

- Ne jamais changer le numéro ou le sens d'une étape déjà en ligne : en ajouter une à la fin.
- Limites Roblox : 10 funnels, 100 noms d'événements, 3 champs par événement.
