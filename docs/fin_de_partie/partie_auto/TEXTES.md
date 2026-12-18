# TEXTES — partie automatique + bots au lobby (agent partie_auto, 2026-12-18)

Clé = texte anglais affiché EXACT (voir docs/traduction/LISEZMOI.md). `{1}` = partie variable (ici un chrono « 0:32 »).
Les suggestions FR sont là pour aider l'agent traductions (ton familier, tutoiement, comme le reste du jeu).

## Nouveaux textes (8)

| Clé (anglais exact) | Où on le voit | Longueur conseillée | Suggestion FR |
|---|---|---|---|
| `PLAY NOW` | gros bouton vert du lobby (Hud), pendant le compte à rebours avant le match : « je suis prêt, partons » | ≤ 12 car. (bouton 300 px, texte 38) | `JOUER` ou `J'Y VAIS !` |
| `READY` | même bouton, grisé, après PLAY NOW (et pendant l'écran de fin / l'attente) : on part tout seul | ≤ 10 car. | `PRÊT` |
| `Next match in {1}` | pastille au-dessus du bouton PLAY (Hud) et pilule en haut au centre (menu ouvert) ; {1} = « 0:32 » | ≤ 28 car. | `Prochain match dans {1}` |
| `Waiting for players...` | pastille du Hud, pilule du haut, écran du portail PLAY : départ retenu (tout le monde occupé / absent) | ≤ 28 car. | `En attente des joueurs...` |
| `The match starts when you're done!` | pilule du haut, pour un joueur OCCUPÉ (ouverture de caisse, achat) quand on l'attend | ≤ 40 car. | `Le match part quand tu as fini !` |
| `Match started! You'll join when you're done.` | pilule du haut, pour un joueur resté occupé au départ (il rejoint dès qu'il a fini) | ≤ 50 car. | `Le match a commencé ! Tu le rejoins dès que tu as fini.` |
| `MATCH STARTS IN` | au-dessus du GROS 5-4-3-2-1 au milieu de l'écran, juste avant le départ | ≤ 24 car. (texte 32) | `LE MATCH COMMENCE DANS` |
| `NEXT MATCH` | titre de l'écran du portail PLAY pendant le compte à rebours | ≤ 16 car. | `PROCHAIN MATCH` |

## Textes déjà traduits, réutilisés (rien à faire)
- `Vote for the map! The portal opens when the match starts.` (message quand on fonce dans le portail fermé)
- `Next match starts soon...`, `Vote for the map!`, `NEXT MATCH SOON`, `GET READY!`
- `Match starts now (no vote)` (panneau admin, non traduit : `SansTraduction`)

## Pas des textes
- `...` (chrono du vote pendant un départ retenu), les chiffres `5` .. `1`, les chronos `0:32`.
